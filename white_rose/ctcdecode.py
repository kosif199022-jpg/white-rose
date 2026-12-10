"""بوابة فكّ CTC بمرور واحد وتوقيت الكلمات (film.ctc).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
فكّ ``ctc`` في القلم الحي: مرور مشفّر واحد يكفي —
احتمالات الرموز لكل إطار تُفكّ جشعًا بقواعد CTC
الحقيقية: التكرارات المتتالية تنهار، والفراغات تفصل
(فتكرار عبر فراغ يُصدَر مرتين). كل رمز مُصدَر يحتفظ
بامتداد إطاراته، والرموز تتجمّع كلماتٍ ببداية ونهاية
من مدة الإطار (80ms افتراضيًا). ثقتان تسافران لكل
كلمة ولا تُدمجان أبدًا: درجة CTC المقيسة هنا واحتمال
المفكّك المعلن من المستدعي؛ نصّ مفكّك معلن يخالف نصّ
CTC يُظهَر، وحصة البديل التناسبي الزمني معلنة لا
مخفية داخل التوقيتات. فكرة رأس CTC+المفكّك مدروسة
من نموذج rumblex (Apache-2.0 حسب القائمة كما دوّنها
القلم) — نموذج فقط، لا كود ولا أوزان منسوخة.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل —
لا ``film.ctc`` ولا فكّ CTC في النواة):
``film.phonepost`` ينهار جريانات فونيم argmax داخل
كلام VAD، و``film.fusealign`` يحكم على كلمات نص
مسموعة، و``film.subalign`` يعيد محاذاة ترجمة قائمة.
هذه وحدها تفكّ تيار رموز CTC إلى كلمات مؤقّتة.

- :func:`ctc_decode_compile` فكّ الإطارات إلى كلمات
  مؤقّتة وحقائقها المقيسة وهاش الإثبات.
- :func:`ctc_png_bytes` ورقة فكّ PNG (شريط argmax).
- البوابة ``ctc_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source, frames,
  frame_seconds, blank, token_kind, decoder_words,
  rendered, status, accepted} بست ضمانات: إعلان،
  فكّ، توقيت، ثقة، صدق، ومخرج معاد اشتقاقه بهاش
  مثبّت. الإعفاءات ``accepted`` بكود دقيق + سبب
  مكتوب؛ التحذير وحده يسحب ``ctc_verified`` وبالتالي
  الجاهزية، حتى لو أُعفي.

حد صريح: صدق الاحتمالات نفسها يبقى عمل المشفّر،
محصورًا بـWER المعلن؛ البوابة لا تسمع الصوت.
"""

import hashlib
import io
import json
import math

CAPABILITY = "film.ctc"

CTC_GUARANTEES = (
    ("declared", "film, CTC source, licence and WER declared"),
    ("decode", "greedy CTC: repeats collapse, blanks "
     "separate, budgets refuse"),
    ("timing", "word start/end from real frame spans, "
     "ordered, inside the audio"),
    ("confidence", "CTC score + decoder probability kept "
     "apart; low-confidence share measured"),
    ("honesty", "decoder/CTC disagreement and "
     "proportional fallback surfaced, never hidden"),
    ("output", "decode re-derived, sha pinned, done"),
)
CTC_STATUSES = ("completed", "failed")
CTC_MIN_WORDS = 3
CTC_MAX_FRAMES = 7500
CTC_MAX_TOKENS_PER_FRAME = 64
CTC_LOW_CONF = 0.50
CTC_LOW_SHARE_MAX = 0.40
CTC_LOW_SHARE_WARN = 0.20
CTC_WER_MAX = 30.0
CTC_WER_WARN = 20.0
CTC_BLANK_SHARE_WARN = 0.85
CTC_FALLBACK_MAX = 0.25
CTC_AGREE_MIN = 0.80

_OK_LICENCES = (
    "mit", "apache-2.0", "apache 2.0", "bsd", "bsd-2-clause",
    "bsd-3-clause", "isc", "ofl", "sil ofl", "cc0",
    "public domain", "own", "own code", "living pen",
    "none-used", "no-weights")


def _licence_ok(value):
    text = str(value or "").strip().lower()
    return bool(text) and any(
        text == ok or text.startswith(ok + " ")
        or text.startswith(ok + "(")
        for ok in _OK_LICENCES)


def _number(value):
    return isinstance(value, (int, float)) \
        and not isinstance(value, bool) \
        and math.isfinite(float(value))


def ctc_decode_compile(frames, frame_seconds=0.08,
                       blank="<blank>", token_kind="word",
                       decoder_words=None, source=None):
    """فكّ احتمالات إطارات CTC جشعًا إلى كلمات مؤقّتة.

    ``frames`` قائمة قواميس {token: prob} (الكتلة ≤ 1).
    argmax لكل إطار (التعادل يُكسَر باسم الرمز، حتمي)،
    التكرارات المتتالية تنهار، الفراغات تُزال لكن
    تكرارًا عبر فراغ يُصدَر مرتين — عقد CTC.
    ``token_kind="word"``: كل رمز مُصدَر كلمة.
    ``"subword"``: رمز يبدأ بـU+2581 يبدأ كلمة جديدة
    وغيره يُلحَق. بداية/نهاية الكلمة من امتدادات
    إطارات رموزها × ``frame_seconds``. ``decoder_words``
    يعلن اختياريًا [{word, prob}] من رأس المفكّك؛ حصة
    الاتفاق واحتمال المفكّك لكل كلمة يُبلَّغان بجانب
    درجة CTC لا مدموجين فيها. الميزانيات ترفض."""
    if not isinstance(frames, (list, tuple)) or not frames:
        raise ValueError("frames must be a non-empty list")
    if len(frames) > CTC_MAX_FRAMES:
        raise ValueError("frames %d over the %d budget"
                         % (len(frames), CTC_MAX_FRAMES))
    if not _number(frame_seconds) \
            or not 0.001 <= float(frame_seconds) <= 1.0:
        raise ValueError("frame_seconds must be 0.001..1.0")
    frame_seconds = float(frame_seconds)
    if not isinstance(blank, str) or not blank:
        raise ValueError(
            "blank token must be a non-empty string")
    if token_kind not in ("word", "subword"):
        raise ValueError("token_kind must be word or subword")
    argmax = []
    for i, frame in enumerate(frames):
        if not isinstance(frame, dict) or not frame:
            raise ValueError(
                "frame %d must be a non-empty dict" % i)
        if len(frame) > CTC_MAX_TOKENS_PER_FRAME:
            raise ValueError(
                "frame %d has %d tokens over the %d budget"
                % (i, len(frame), CTC_MAX_TOKENS_PER_FRAME))
        mass = 0.0
        for token, prob in frame.items():
            if not isinstance(token, str) or not token:
                raise ValueError(
                    "frame %d token must be text" % i)
            if not _number(prob) \
                    or not 0.0 <= float(prob) <= 1.0:
                raise ValueError(
                    "frame %d prob for %r outside 0..1"
                    % (i, token))
            mass += float(prob)
        if mass > 1.0 + 1e-6:
            raise ValueError(
                "frame %d posterior mass %.4f > 1" % (i, mass))
        ranked = sorted(frame.items(),
                        key=lambda kv: (-float(kv[1]), kv[0]))
        top_token, top_prob = ranked[0]
        second = float(ranked[1][1]) if len(ranked) > 1 else 0.0
        entropy = -sum(float(p) * math.log(float(p))
                       for _t, p in ranked if float(p) > 0)
        argmax.append({"token": top_token,
                       "prob": float(top_prob),
                       "margin": float(top_prob) - second,
                       "entropy": entropy})
    emitted, blank_frames, i = [], 0, 0
    while i < len(argmax):
        token = argmax[i]["token"]
        j = i
        while j + 1 < len(argmax) \
                and argmax[j + 1]["token"] == token:
            j += 1
        if token == blank:
            blank_frames += j - i + 1
        else:
            run = argmax[i:j + 1]
            emitted.append({
                "token": token,
                "start_frame": i, "end_frame": j,
                "start_s": round(i * frame_seconds, 6),
                "end_s": round((j + 1) * frame_seconds, 6),
                "prob": round(sum(r["prob"] for r in run)
                              / len(run), 6),
                "min_margin": round(
                    min(r["margin"] for r in run), 6)})
        i = j + 1
    words = []
    for tok in emitted:
        text = tok["token"]
        starts = token_kind == "word" \
            or text.startswith("▁") or not words
        piece = text[1:] if text.startswith("▁") else text
        if starts:
            words.append({"word": piece, "tokens": [tok],
                          "start_s": tok["start_s"],
                          "end_s": tok["end_s"]})
        else:
            words[-1]["word"] += piece
            words[-1]["tokens"].append(tok)
            words[-1]["end_s"] = tok["end_s"]
    decoder = []
    if decoder_words is not None:
        if not isinstance(decoder_words, (list, tuple)):
            raise ValueError("decoder_words must be a list")
        for entry in decoder_words:
            if isinstance(entry, str):
                decoder.append({"word": entry, "prob": None})
            elif isinstance(entry, dict) \
                    and isinstance(entry.get("word"), str):
                prob = entry.get("prob")
                if prob is not None and (
                        not _number(prob)
                        or not 0.0 <= float(prob) <= 1.0):
                    raise ValueError(
                        "decoder prob outside 0..1")
                decoder.append({
                    "word": entry["word"],
                    "prob": (round(float(prob), 6)
                             if prob is not None else None)})
            else:
                raise ValueError(
                    "decoder_words entries need a word")
    agree = None
    if decoder:
        pairs = min(len(decoder), len(words))
        same = sum(1 for k in range(pairs)
                   if decoder[k]["word"] == words[k]["word"])
        agree = round(same / max(len(decoder), len(words)), 6) \
            if max(len(decoder), len(words)) else 0.0
    out_words = []
    for idx, word in enumerate(words):
        ctc_score = round(
            sum(t["prob"] for t in word["tokens"])
            / len(word["tokens"]), 6)
        out_words.append({
            "word": word["word"],
            "start_s": word["start_s"], "end_s": word["end_s"],
            "token_count": len(word["tokens"]),
            "ctc_score": ctc_score,
            "decoder_prob": (decoder[idx]["prob"]
                             if idx < len(decoder) else None),
            "low_confidence": bool(ctc_score < CTC_LOW_CONF)})
    count = len(out_words)
    low = sum(1 for w in out_words if w["low_confidence"])
    out = {
        "status": "completed",
        "frame_count": len(frames),
        "frame_seconds": frame_seconds,
        "duration_s": round(len(frames) * frame_seconds, 6),
        "blank": blank,
        "token_kind": token_kind,
        "blank_frames": blank_frames,
        "blank_share": round(blank_frames / len(frames), 6),
        "emitted_tokens": emitted,
        "words": out_words,
        "word_count": count,
        "text": " ".join(w["word"] for w in out_words),
        "mean_ctc_score": round(
            sum(w["ctc_score"] for w in out_words) / count, 6)
        if count else 0.0,
        "low_confidence_words": low,
        "low_confidence_share": round(low / count, 6)
        if count else 0.0,
        "mean_entropy": round(
            sum(a["entropy"] for a in argmax) / len(argmax), 6),
        "decoder_word_count": len(decoder),
        "decoder_agreement": agree,
        "source": source,
    }
    canonical = json.dumps(out, ensure_ascii=False,
                           sort_keys=True)
    out["sha256"] = hashlib.sha256(
        canonical.encode("utf-8")).hexdigest()
    return out


def ctc_png_bytes(frames, **kwargs):
    """ورقة فكّ: شريط argmax لكل إطار (الفراغ رمادي،
    الرمز أخضر بالثقة) فوق الكلمات المؤقّتة."""
    from PIL import Image, ImageDraw
    compiled = ctc_decode_compile(frames, **kwargs)
    width, height = 960, 420
    img = Image.new("RGB", (width, height), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((40, 12),
              "ctc decode: %d frame(s) x %.0fms, %d word(s), "
              "blank %.0f%%, mean score %.2f"
              % (compiled["frame_count"],
                 1000 * compiled["frame_seconds"],
                 compiled["word_count"],
                 100 * compiled["blank_share"],
                 compiled["mean_ctc_score"]),
              fill=(235, 235, 240))
    blank = compiled["blank"]
    slot = (width - 80) / max(1, compiled["frame_count"])
    emitted_at = {}
    for tok in compiled["emitted_tokens"]:
        for f in range(tok["start_frame"],
                       tok["end_frame"] + 1):
            emitted_at[f] = tok["prob"]
    for f in range(compiled["frame_count"]):
        x = 40 + f * slot
        if f in emitted_at:
            p = emitted_at[f]
            colour = (90, 200, 140) if p >= CTC_LOW_CONF \
                else (220, 90, 90)
            h = 40 + 160 * p
        else:
            colour, h = (90, 90, 105), 40
        draw.rectangle([x, 260 - h, x + max(2, slot - 1), 260],
                       fill=colour)
    draw.text((40, 276),
              "frame argmax (grey = blank %s, red = low "
              "confidence)" % blank, fill=(180, 180, 195))
    y = 306
    for word in compiled["words"][:8]:
        draw.text((40, y),
                  "%.2f-%.2fs  ctc %.2f  decoder %s"
                  % (word["start_s"], word["end_s"],
                     word["ctc_score"],
                     ("%.2f" % word["decoder_prob"])
                     if word["decoder_prob"] is not None
                     else "n/a"),
                  fill=(235, 235, 240))
        y += 14
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def _raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    film = d.get("film") if isinstance(d, dict) else {}
    film = film if isinstance(film, dict) else {}
    source = d.get("source") if isinstance(d, dict) else None
    source = source if isinstance(source, dict) else {}
    rendered = d.get("rendered") if isinstance(d, dict) else {}
    rendered = rendered if isinstance(rendered, dict) else {}
    complete = True
    facts = {k: rendered.get(k) for k in (
        "frame_count", "word_count", "blank_share",
        "mean_ctc_score", "low_confidence_share",
        "decoder_agreement", "sha256")}
    if not str(film.get("name", "") or "").strip():
        add("ctc-film-undeclared", "error",
            "film not declared", "declare film.name",
            "declared")
        complete = False
    if not str(source.get("engine", "") or "").strip():
        add("ctc-source-undeclared", "error",
            "CTC source engine not declared",
            "declare source.engine", "declared")
        complete = False
    if not _licence_ok(source.get("licence")):
        add("ctc-licence-unknown", "error",
            "CTC licence %r unknown/unlicensed"
            % (source.get("licence"),),
            "declare a known licence for the CTC head",
            "declared")
        complete = False
    wer = source.get("wer_percent")
    if wer is None:
        add("ctc-wer-undeclared", "warning",
            "word error rate not declared; accuracy caveat "
            "is missing",
            "declare source.wer_percent from the benchmark",
            "declared")
    elif _number(wer):
        if float(wer) > CTC_WER_MAX:
            add("ctc-wer-high", "error",
                "declared WER %.1f%% over the %.0f%% ceiling"
                % (float(wer), CTC_WER_MAX),
                "this head mishears too much to time captions",
                "declared")
            complete = False
        elif float(wer) > CTC_WER_WARN:
            add("ctc-wer-elevated", "warning",
                "declared WER %.1f%% is elevated" % float(wer),
                "check the words against the audio",
                "declared")
    fallback = source.get("fallback_share")
    if _number(fallback):
        if float(fallback) > CTC_FALLBACK_MAX:
            add("ctc-fallback-high", "error",
                "%.0f%% of chunks used proportional-time "
                "fallback (max %.0f%%)"
                % (100 * float(fallback),
                   100 * CTC_FALLBACK_MAX),
                "re-run the failed chunks; estimated "
                "timings must stay the exception", "honesty")
            complete = False
        elif float(fallback) > 0:
            add("ctc-fallback-used", "warning",
                "%.0f%% of chunks used proportional-time "
                "fallback; those timings are estimates"
                % (100 * float(fallback),),
                "mark estimated words before shipping",
                "honesty")
    try:
        proof = ctc_decode_compile(
            d.get("frames"),
            frame_seconds=d.get("frame_seconds", 0.08),
            blank=d.get("blank", "<blank>"),
            token_kind=d.get("token_kind", "word"),
            decoder_words=d.get("decoder_words"),
            source=source)
    except (ValueError, TypeError, ImportError) as exc:
        proof = None
        add("ctc-invalid-input", "error", str(exc),
            "fix the frames inside the CTC contract",
            "decode")
        complete = False
    if proof is not None:
        if proof["word_count"] < CTC_MIN_WORDS:
            add("ctc-too-few-words", "error",
                "only %d word(s) decoded; need at least %d"
                % (proof["word_count"], CTC_MIN_WORDS),
                "decode a real line, not a fragment",
                "decode")
            complete = False
        if rendered.get("sha256") != proof["sha256"]:
            add("ctc-rendered-mismatch", "error",
                "shipped decode is not the re-derived "
                "ctc_decode_compile output",
                "ship ctc_decode_compile(...) verbatim",
                "output")
            complete = False
        elif any(rendered.get(key) != proof[key]
                 for key in ("word_count", "text", "words",
                             "blank_share",
                             "low_confidence_share")):
            add("ctc-measured-mismatch", "error",
                "shipped decode facts differ from the "
                "re-derived measurements",
                "ship the measured facts verbatim",
                "output")
            complete = False
        if proof["low_confidence_share"] > CTC_LOW_SHARE_MAX:
            add("ctc-low-confidence-high", "error",
                "%.0f%% of words score under %.2f "
                "(max %.0f%%)"
                % (100 * proof["low_confidence_share"],
                   CTC_LOW_CONF, 100 * CTC_LOW_SHARE_MAX),
                "the head is guessing; do not time "
                "captions from it", "confidence")
            complete = False
        elif proof["low_confidence_share"] \
                > CTC_LOW_SHARE_WARN:
            add("ctc-low-confidence-many", "warning",
                "%.0f%% of words score under %.2f"
                % (100 * proof["low_confidence_share"],
                   CTC_LOW_CONF),
                "listen to the weak words", "confidence")
        if proof["blank_share"] > CTC_BLANK_SHARE_WARN:
            add("ctc-blank-heavy", "warning",
                "%.0f%% of frames are blank; timings rest "
                "on very few emissions"
                % (100 * proof["blank_share"],),
                "check the audio level / VAD trim",
                "timing")
        agree = proof["decoder_agreement"]
        if agree is not None and agree < CTC_AGREE_MIN:
            add("ctc-decoder-disagrees", "error",
                "decoder and CTC texts agree only %.0f%% "
                "(min %.0f%%)"
                % (100 * agree, 100 * CTC_AGREE_MIN),
                "one head misheard; resolve before "
                "captioning", "honesty")
            complete = False
    statuses = []
    for status in (d.get("status") if isinstance(d, dict)
                   else None, rendered.get("status")):
        if status is not None and status not in statuses:
            statuses.append(status)
    if not statuses:
        statuses = [None]
    for status in statuses:
        if status not in CTC_STATUSES:
            add("ctc-status-unknown", "error",
                "job status %r is not completed/failed"
                % (status,), "report the job status honestly",
                "output")
            complete = False
        elif status == "failed":
            add("ctc-output-failed", "error",
                "the CTC decode job failed",
                "fix the job before shipping", "output")
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    verified = complete and errors == 0 and warnings == 0
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    raw_codes = {f["code"] for f in raw}
    waived, extra = [], []
    for entry in accepted or []:
        entry = entry if isinstance(entry, dict) else {}
        code = entry.get("code")
        reason = str(entry.get("reason", "") or "").strip()
        if not reason:
            extra.append({
                "code": "ctc-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with "
                           "no reason" % (code,),
                "hint": "accept only with exact code + "
                        "reason", "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "ctc-accept-unknown-code",
                "severity": "error",
                "message": "accepted code %r matches no "
                           "finding" % (code,),
                "hint": "accept only a finding actually "
                        "raised", "guarantee": "accepted"})
        elif code not in waived:
            waived.append(code)
    final = [f for f in raw if f["code"] not in waived]
    return final + extra, waived


def _evaluate(d):
    raw, complete, verified, facts = _raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError("ctc bundle must be a dict")
    film = d.get("film") if isinstance(d.get("film"), dict) \
        else {}
    rendered = dict(d.get("rendered") or {})
    accepted = []
    for a in d.get("accepted", []) or []:
        a = a if isinstance(a, dict) else {}
        accepted.append({"code": a.get("code"),
                         "reason": a.get("reason")})
    return {"film": {"name": film.get("name")},
            "source": d.get("source"),
            "frames": d.get("frames"),
            "frame_seconds": d.get("frame_seconds", 0.08),
            "blank": d.get("blank", "<blank>"),
            "token_kind": d.get("token_kind", "word"),
            "decoder_words": d.get("decoder_words"),
            "rendered": rendered,
            "status": d.get("status",
                            rendered.get("status")),
            "accepted": accepted}


def ctc_plan(d):
    """خطّط بوابة فكّ CTC بمرور واحد (نموذج rumblex —
    نموذج فقط). ``d`` هي {"film": {"name"}, "source":
    {"engine", "licence", "wer_percent",
    "fallback_share"}, "frames": [{token: prob}],
    "frame_seconds", "blank", "token_kind",
    "decoder_words", "rendered": <مخرج
    ctc_decode_compile>, "status", "accepted": [...]}.
    الجاهزية تحتاج صفر أخطاء واكتمالًا وتحققًا (الفكّ
    والتوقيتات والهاش معاد اشتقاقها)."""
    normalised = _normalise(d)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "ctc", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "ctc_ready": errors == 0 and complete and verified,
        "complete": complete,
        "ctc_verified": verified,
        "facts": facts})
    return normalised


def ctc_check(plan):
    """تحقق من قاموس :func:`ctc_plan`؛ النتائج معاد
    اشتقاقها ولا تُؤخذ من الخطة."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "ctc":
        raise ValueError("not a ctc_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "ctc_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "ctc_verified": verified,
            "facts": facts,
            "coverage": ctc_coverage()}


def ctc_report(plan):
    """نتيجة البوابة + عدّ لكل كود لشغل واحد."""
    result = ctc_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = ctc_text(plan)
    return result


def ctc_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = ctc_check(plan)
    lines = ["ctc: %d error(s), %d warning(s), "
             "ctc_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["ctc_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def ctc_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج
    صريحة: ctc_decode_compile يفكّ جشعًا حقًا بانهيار
    التكرار وفصل الفراغ، ويؤقّت الكلمات من امتدادات
    الإطارات ويبقي ثقتي CTC/المفكّك منفصلتين؛ صدق
    الاحتمالات نفسها يبقى عمل المشفّر، محصورًا بـWER
    المعلن."""
    pipeline = [
        ("declared", "covered",
         "film, engine, licence, WER declared"),
        ("decode", "covered",
         "greedy CTC, repeats collapse, blanks "
         "separate, budgets refuse"),
        ("timing", "covered",
         "word spans from real frames"),
        ("confidence", "covered",
         "CTC score + decoder prob apart, low share "
         "measured"),
        ("honesty", "covered",
         "disagreement + fallback surfaced"),
        ("output", "covered", "decode re-derived, sha "
         "pinned"),
    ]
    return {"total": len(CTC_GUARANTEES),
            "enforced": len(CTC_GUARANTEES),
            "guarantees": [g[0] for g in CTC_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {film, source, frames, ...}
    فيُفكّ هنا (mode: "measure")؛ بلا مخرج وبلا
    إطارات تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("ctc needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("frames"):
            raise ValueError(
                "ctc needs rendered, or frames")
        bundle["rendered"] = ctc_decode_compile(
            bundle["frames"],
            frame_seconds=bundle.get("frame_seconds", 0.08),
            blank=bundle.get("blank", "<blank>"),
            token_kind=bundle.get("token_kind", "word"),
            decoder_words=bundle.get("decoder_words"),
            source=bundle.get("source"))
        bundle.setdefault("status",
                          bundle["rendered"]["status"])
        mode = "measure"
    report = ctc_report(ctc_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة فكّ CTC بمرور واحد وتوقيت الكلمات: "
        "احتمالات رموز لكل إطار تُفكّ جشعًا بانهيار "
        "التكرار وفصل الفراغ (تكرار عبر فراغ يُصدَر "
        "مرتين) وكلمات ببداية/نهاية من امتدادات "
        "الإطارات، ودرجة CTC واحتمال المفكّك منفصلتان "
        "أبدًا لا تُدمجان، وخلاف المفكّك وحصة البديل "
        "التناسبي يُظهَران — بخلاف جريانات الفونيمات، "
        "هذه تفكّ تيار رموز CTC نفسه وتحكم عليه",
        "film{name}, source{engine,licence,"
        "wer_percent,fallback_share}, frames[], "
        "frame_seconds?, blank?, token_kind?, "
        "decoder_words?, rendered? | frames, accepted?"),
}
