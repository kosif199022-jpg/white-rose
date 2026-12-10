"""بوابة محوّل ASR العربي ولهجته وتشكيله (film.jais).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
فكرة محوّل ``jais`` في القلم الحي: قائمة مقاطع ASR
عربية تصبح نصًا مفرّغًا مفحوصًا — رمز لهجة مطلوب
(MSA + 19 لهجة قطرية)، ووسوم لغة/لهجة لكل مقطع مع
قياس عدم التطابق (MSA متوافقة مع أي لهجة مطلوبة)،
وحصة تبديل لغوي عبر ar/en/fr/es/it، وتغطية تشكيل
مقيسة من العلامات الفعلية حين يُطلب التشكيل،
ومقاطع بلا كلام تُسقَط من النص لكن تُدرَج، لا
تُبتلع صامتة أبدًا — ومقطع مسقَط ما يزال يحمل نصًا
تعارضٌ يُظهَر. فكرة محوّل Jais-ASR مدروسة منه
(Apache-2.0 حسب بطاقة HF كما دوّنها القلم) — نموذج
فقط، لا أوزان ولا كود منسوخ، ومجموعات تقييم
CC BY-NC مستبعَدة.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل —
لا ``film.jais`` ولا محوّل ASR عربي في النواة):
``film.rawi`` يثبّت لهجة نموذج TTS/STT،
و``film.darija`` يوجّه كلمات مؤقّتة لكل لغة،
و``film.fusealign`` يحكم على كلمات نص مسموعة،
و``film.ctc`` يفكّ تيار رموز CTC. هذه وحدها تجمّع
نتيجة ASR عربية بوسم لهجتها وتشكيلها وإشارة
اللاكلام وتحكم عليها.

- :func:`jais_asr_compile` تجميع المقاطع إلى نص
  مفرّغ مفحوص وحقائقه المقيسة وهاش الإثبات.
- :func:`jais_png_bytes` ورقة محوّل PNG (مقاطع).
- البوابة ``jais_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source, segments,
  dialect_code, diacritize, duration_s, rendered,
  status, accepted} بست ضمانات: إعلان، لهجة،
  تشكيل، لاكلام، توقيت، ومخرج معاد اشتقاقه بهاش
  مثبّت. الإعفاءات ``accepted`` بكود دقيق + سبب
  مكتوب؛ التحذير وحده يسحب ``jais_verified``
  وبالتالي الجاهزية، حتى لو أُعفي.

حد صريح: أن النموذج سمع الكلمات صوابًا يبقى محصورًا
بـWER المعلن وحكم الأذن؛ البوابة لا تسمع الصوت.
"""

import hashlib
import io
import json
import math

CAPABILITY = "film.jais"

JAIS_GUARANTEES = (
    ("declared", "film, ASR source, licence and WER declared"),
    ("dialect", "requested dialect code + per-segment "
     "labels; mismatch measured"),
    ("diacritize", "diacritic coverage measured from real "
     "marks when requested"),
    ("nospeech", "no-speech segments dropped from "
     "transcript but listed; text conflict surfaced"),
    ("timing", "segments ordered, inside the audio, word "
     "timing share measured"),
    ("output", "transcript re-derived, sha pinned, done"),
)
JAIS_STATUSES = ("completed", "failed")
JAIS_DIALECTS = ("MSA", "EG", "SA", "AE", "KW", "QA", "BH",
                 "OM", "YE", "IQ", "SY", "LB", "JO", "PS",
                 "MA", "DZ", "TN", "LY", "SD", "MR")
JAIS_LANGS = ("ar", "en", "fr", "es", "it")
JAIS_MIN_SEGMENTS = 2
JAIS_MIN_WORDS = 3
JAIS_MAX_SEGMENTS = 500
JAIS_MAX_WORDS = 5000
JAIS_NO_SPEECH = 0.80
JAIS_NO_SPEECH_SHARE_MAX = 0.40
JAIS_WER_MAX = 30.0
JAIS_WER_WARN = 20.0
JAIS_DIALECT_MISMATCH_MAX = 0.50
JAIS_DIALECT_MISMATCH_WARN = 0.25
JAIS_DIACRITIC_MIN = 0.30
JAIS_DIACRITIC_WARN = 0.60
JAIS_CODESWITCH_WARN = 0.30
JAIS_CPS_MAX = 30.0
JAIS_CPS_WARN = 22.0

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


def _diacritic_stats(text):
    letters = marks = 0
    for ch in text:
        code = ord(ch)
        if 0x0621 <= code <= 0x064A \
                or 0x066E <= code <= 0x06D3:
            letters += 1
        elif 0x064B <= code <= 0x0652 or code == 0x0670:
            marks += 1
    coverage = round(min(marks, letters) / letters, 6) \
        if letters else 0.0
    return letters, marks, coverage


def jais_asr_compile(segments, dialect_code="EG",
                     diacritize=False, duration_s=None,
                     source=None):
    """جمّع مقاطع ASR عربية إلى نص مفرّغ مفحوص.

    ``segments`` قائمة {"start_s", "end_s", "text",
    "lang" (ar/en/fr/es/it، افتراضي ar)، "dialect"
    (وسم أو None)، "no_speech_prob" (0..1)، "words"
    (اختياري [{word, start_s, end_s, prob}])}. المقاطع
    عند عتبة اللاكلام أو فوقها تغادر النص لكن تُدرَج
    في ``dropped_segments`` بنصها، فلا شيء يختفي
    صامتًا. عدم تطابق اللهجة يعدّ المقاطع المحفوظة
    الموسومة التي وسمها ليس الرمز المطلوب ولا MSA.
    تغطية التشكيل علامات لكل حرف عربي في النص
    المحفوظ. الميزانيات ترفض؛ الأشكال السيئة ترفع
    ValueError."""
    if not isinstance(segments, (list, tuple)) \
            or not segments:
        raise ValueError("segments must be a non-empty list")
    if len(segments) > JAIS_MAX_SEGMENTS:
        raise ValueError("segments %d over the %d budget"
                         % (len(segments),
                            JAIS_MAX_SEGMENTS))
    dialect_code = str(dialect_code or "").strip().upper()
    if dialect_code not in JAIS_DIALECTS:
        raise ValueError("dialect_code %r not in %s"
                         % (dialect_code,
                            "/".join(JAIS_DIALECTS)))
    if not isinstance(diacritize, bool):
        raise ValueError("diacritize must be a bool")
    if duration_s is not None:
        if not _number(duration_s) \
                or float(duration_s) <= 0:
            raise ValueError("duration_s must be positive")
        duration_s = float(duration_s)
    kept, dropped = [], []
    prev_end = 0.0
    total_words = 0
    for i, seg in enumerate(segments):
        if not isinstance(seg, dict):
            raise ValueError("segment %d must be a dict" % i)
        start, end = seg.get("start_s"), seg.get("end_s")
        for name, value in (("start_s", start),
                            ("end_s", end)):
            if not _number(value) or float(value) < 0:
                raise ValueError(
                    "segment %d %s must be >= 0" % (i, name))
        start, end = float(start), float(end)
        if end <= start:
            raise ValueError("segment %d end <= start" % i)
        if start < prev_end - 1e-9:
            raise ValueError(
                "segment %d overlaps or is out of order" % i)
        if duration_s is not None \
                and end > duration_s + 1e-9:
            raise ValueError(
                "segment %d ends past the audio" % i)
        prev_end = end
        text = seg.get("text")
        if not isinstance(text, str):
            raise ValueError(
                "segment %d text must be text" % i)
        lang = str(seg.get("lang", "ar") or "ar") \
            .strip().lower()
        if lang not in JAIS_LANGS:
            raise ValueError("segment %d lang %r not in %s"
                             % (i, lang,
                                "/".join(JAIS_LANGS)))
        label = seg.get("dialect")
        if label is not None:
            label = str(label).strip().upper()
            if label not in JAIS_DIALECTS:
                raise ValueError(
                    "segment %d dialect %r unknown"
                    % (i, label))
        no_speech = seg.get("no_speech_prob", 0.0)
        if not _number(no_speech) \
                or not 0.0 <= float(no_speech) <= 1.0:
            raise ValueError(
                "segment %d no_speech_prob outside 0..1" % i)
        no_speech = float(no_speech)
        words = seg.get("words")
        clean_words = []
        if words is not None:
            if not isinstance(words, (list, tuple)):
                raise ValueError(
                    "segment %d words must be a list" % i)
            w_prev = start
            for w in words:
                if not isinstance(w, dict) \
                        or not isinstance(w.get("word"), str) \
                        or not w["word"]:
                    raise ValueError(
                        "segment %d word needs text" % i)
                ws, we = w.get("start_s"), w.get("end_s")
                if not _number(ws) or not _number(we) \
                        or not start - 1e-9 <= float(ws) \
                        < float(we) <= end + 1e-9 \
                        or float(ws) < w_prev - 1e-9:
                    raise ValueError(
                        "segment %d word timing outside "
                        "the segment or out of order" % i)
                prob = w.get("prob")
                if prob is not None and (
                        not _number(prob)
                        or not 0.0 <= float(prob) <= 1.0):
                    raise ValueError(
                        "segment %d word prob outside 0..1"
                        % i)
                w_prev = float(we)
                clean_words.append({
                    "word": w["word"],
                    "start_s": round(float(ws), 6),
                    "end_s": round(float(we), 6),
                    "prob": (round(float(prob), 6)
                             if prob is not None else None)})
        entry = {"index": i,
                 "start_s": round(start, 6),
                 "end_s": round(end, 6),
                 "duration_s": round(end - start, 6),
                 "text": text, "lang": lang,
                 "dialect": label,
                 "no_speech_prob": round(no_speech, 6),
                 "words": clean_words}
        if no_speech >= JAIS_NO_SPEECH:
            entry["conflict"] = bool(text.strip())
            dropped.append(entry)
            continue
        if not text.strip():
            raise ValueError(
                "segment %d is speech but has no text" % i)
        entry["word_count"] = len(clean_words) \
            if clean_words else len(text.split())
        total_words += entry["word_count"]
        if total_words > JAIS_MAX_WORDS:
            raise ValueError("words over the %d budget"
                             % JAIS_MAX_WORDS)
        entry["chars_per_second"] = round(
            len(text) / (end - start), 6)
        kept.append(entry)
    transcript = " ".join(s["text"].strip() for s in kept)
    letters, marks, coverage = _diacritic_stats(transcript)
    labelled = [s for s in kept if s["dialect"] is not None]
    compatible = {dialect_code} if dialect_code == "MSA" \
        else {dialect_code, "MSA"}
    mismatched = [s for s in labelled
                  if s["dialect"] not in compatible]
    lang_words = {}
    for s in kept:
        lang_words[s["lang"]] = \
            lang_words.get(s["lang"], 0) + s["word_count"]
    word_total = sum(s["word_count"] for s in kept)
    switches = sum(1 for a, b in zip(kept, kept[1:])
                   if a["lang"] != b["lang"])
    speech_s = round(sum(s["duration_s"] for s in kept), 6)
    dropped_s = round(
        sum(s["duration_s"] for s in dropped), 6)
    span_s = round(prev_end, 6)
    timed = sum(1 for s in kept if s["words"])
    probs = [w["prob"] for s in kept for w in s["words"]
             if w["prob"] is not None]
    out = {
        "status": "completed",
        "dialect_code": dialect_code,
        "diacritize": diacritize,
        "duration_s": duration_s,
        "segment_count": len(segments),
        "kept_segments": kept,
        "dropped_segments": dropped,
        "kept_count": len(kept),
        "dropped_count": len(dropped),
        "dropped_conflicts": sum(
            1 for s in dropped if s["conflict"]),
        "transcript": transcript,
        "word_count": word_total,
        "speech_s": speech_s,
        "dropped_s": dropped_s,
        "no_speech_share": round(
            dropped_s / span_s, 6) if span_s else 0.0,
        "speech_share": round(speech_s / duration_s, 6)
        if duration_s else None,
        "lang_word_shares": {
            lang: round(count / word_total, 6)
            if word_total else 0.0
            for lang, count in sorted(lang_words.items())},
        "code_switches": switches,
        "non_arabic_share": round(
            1.0 - lang_words.get("ar", 0) / word_total, 6)
        if word_total else 0.0,
        "labelled_segments": len(labelled),
        "dialect_mismatch_share": round(
            len(mismatched) / len(labelled), 6)
        if labelled else None,
        "arabic_letters": letters,
        "diacritic_marks": marks,
        "diacritic_coverage": coverage,
        "max_chars_per_second": max(
            (s["chars_per_second"] for s in kept),
            default=0.0),
        "word_timed_share": round(timed / len(kept), 6)
        if kept else 0.0,
        "mean_word_prob": round(sum(probs) / len(probs), 6)
        if probs else None,
        "source": source,
    }
    canonical = json.dumps(out, ensure_ascii=False,
                           sort_keys=True)
    out["sha256"] = hashlib.sha256(
        canonical.encode("utf-8")).hexdigest()
    return out


def jais_png_bytes(segments, **kwargs):
    """ورقة محوّل: مقاطع محفوظة خضراء باللغة، ومسقَطة
    بلا كلام رمادية/حمراء، مع حقائق اللهجة والتشكيل."""
    from PIL import Image, ImageDraw
    compiled = jais_asr_compile(segments, **kwargs)
    width, height = 960, 420
    img = Image.new("RGB", (width, height), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((40, 12),
              "jais asr: dialect %s, diacritize %s, %d kept "
              "/ %d dropped, %d word(s)"
              % (compiled["dialect_code"],
                 compiled["diacritize"],
                 compiled["kept_count"],
                 compiled["dropped_count"],
                 compiled["word_count"]),
              fill=(235, 235, 240))
    span = max([s["end_s"] for s in
                compiled["kept_segments"]
                + compiled["dropped_segments"]] or [1.0])
    colours = {"ar": (90, 200, 140), "en": (90, 160, 230),
               "fr": (200, 160, 90), "es": (220, 120, 180),
               "it": (160, 220, 220)}
    y = 60
    rows = sorted(compiled["kept_segments"]
                  + compiled["dropped_segments"],
                  key=lambda s: s["start_s"])
    for seg in rows[:10]:
        x0 = 40 + (width - 80) * seg["start_s"] / span
        x1 = 40 + (width - 80) * seg["end_s"] / span
        dropped = seg in compiled["dropped_segments"]
        colour = (220, 90, 90) if dropped \
            and seg["conflict"] \
            else (90, 90, 105) if dropped \
            else colours.get(seg["lang"], (200, 200, 200))
        draw.rectangle([x0, y, max(x0 + 3, x1), y + 18],
                       fill=colour)
        draw.text((40, y + 22),
                  "%.2f-%.2fs %s/%s no-speech %.2f%s"
                  % (seg["start_s"], seg["end_s"],
                     seg["lang"], seg["dialect"] or "-",
                     seg["no_speech_prob"],
                     " DROPPED" if dropped else ""),
                  fill=(180, 180, 195))
        y += 44
    draw.text((40, height - 44),
              "diacritic coverage %.2f, mismatch %s, "
              "code-switches %d, non-arabic %.0f%%"
              % (compiled["diacritic_coverage"],
                 compiled["dialect_mismatch_share"],
                 compiled["code_switches"],
                 100 * compiled["non_arabic_share"]),
              fill=(235, 235, 240))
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
        "dialect_code", "kept_count", "dropped_count",
        "word_count", "diacritic_coverage",
        "dialect_mismatch_share", "sha256")}
    if not str(film.get("name", "") or "").strip():
        add("jais-film-undeclared", "error",
            "film not declared", "declare film.name",
            "declared")
        complete = False
    if not str(source.get("engine", "") or "").strip():
        add("jais-source-undeclared", "error",
            "ASR source engine not declared",
            "declare source.engine", "declared")
        complete = False
    if not _licence_ok(source.get("licence")):
        add("jais-licence-unknown", "error",
            "ASR licence %r unknown/unlicensed"
            % (source.get("licence"),),
            "declare a known licence for the ASR model",
            "declared")
        complete = False
    wer = source.get("wer_percent")
    if wer is None:
        add("jais-wer-undeclared", "warning",
            "word error rate not declared; accuracy caveat "
            "is missing",
            "declare source.wer_percent from the benchmark",
            "declared")
    elif _number(wer):
        if float(wer) > JAIS_WER_MAX:
            add("jais-wer-high", "error",
                "declared WER %.1f%% over the %.0f%% ceiling"
                % (float(wer), JAIS_WER_MAX),
                "this model mishears too much to caption "
                "from", "declared")
            complete = False
        elif float(wer) > JAIS_WER_WARN:
            add("jais-wer-elevated", "warning",
                "declared WER %.1f%% is elevated"
                % float(wer),
                "check the transcript against the audio",
                "declared")
    try:
        proof = jais_asr_compile(
            d.get("segments"),
            dialect_code=d.get("dialect_code", "EG"),
            diacritize=d.get("diacritize", False),
            duration_s=d.get("duration_s"),
            source=source)
    except (ValueError, TypeError, ImportError) as exc:
        proof = None
        add("jais-invalid-input", "error", str(exc),
            "fix the segments inside the adapter contract",
            "timing")
        complete = False
    if proof is not None:
        if proof["kept_count"] < JAIS_MIN_SEGMENTS \
                or proof["word_count"] < JAIS_MIN_WORDS:
            add("jais-too-few-words", "error",
                "only %d kept segment(s) / %d word(s); "
                "need at least %d / %d"
                % (proof["kept_count"], proof["word_count"],
                   JAIS_MIN_SEGMENTS, JAIS_MIN_WORDS),
                "transcribe a real line, not a fragment",
                "timing")
            complete = False
        if rendered.get("sha256") != proof["sha256"]:
            add("jais-rendered-mismatch", "error",
                "shipped transcript is not the re-derived "
                "jais_asr_compile output",
                "ship jais_asr_compile(...) verbatim",
                "output")
            complete = False
        elif any(rendered.get(key) != proof[key]
                 for key in ("transcript", "word_count",
                             "kept_count", "dropped_count",
                             "diacritic_coverage")):
            add("jais-measured-mismatch", "error",
                "shipped transcript facts differ from the "
                "re-derived measurements",
                "ship the measured facts verbatim",
                "output")
            complete = False
        mismatch = proof["dialect_mismatch_share"]
        if mismatch is not None \
                and mismatch > JAIS_DIALECT_MISMATCH_MAX:
            add("jais-dialect-mismatch-high", "error",
                "%.0f%% of labelled segments are not "
                "%s/MSA (max %.0f%%)"
                % (100 * mismatch, proof["dialect_code"],
                   100 * JAIS_DIALECT_MISMATCH_MAX),
                "the audio is not the declared dialect; "
                "re-declare or re-record", "dialect")
            complete = False
        elif mismatch is not None \
                and mismatch > JAIS_DIALECT_MISMATCH_WARN:
            add("jais-dialect-mismatch-many", "warning",
                "%.0f%% of labelled segments are not %s/MSA"
                % (100 * mismatch, proof["dialect_code"]),
                "check the odd-dialect segments",
                "dialect")
        if proof["diacritize"]:
            if proof["diacritic_coverage"] \
                    < JAIS_DIACRITIC_MIN:
                add("jais-diacritize-missing", "error",
                    "diacritization requested but coverage "
                    "is %.2f (min %.2f)"
                    % (proof["diacritic_coverage"],
                       JAIS_DIACRITIC_MIN),
                    "the model returned bare text; do not "
                    "ship it as vocalised", "diacritize")
                complete = False
            elif proof["diacritic_coverage"] \
                    < JAIS_DIACRITIC_WARN:
                add("jais-diacritize-thin", "warning",
                    "diacritic coverage %.2f is thin"
                    % proof["diacritic_coverage"],
                    "spot-check the unmarked words",
                    "diacritize")
        if proof["no_speech_share"] \
                > JAIS_NO_SPEECH_SHARE_MAX:
            add("jais-nospeech-heavy", "error",
                "%.0f%% of the span is no-speech "
                "(max %.0f%%)"
                % (100 * proof["no_speech_share"],
                   100 * JAIS_NO_SPEECH_SHARE_MAX),
                "mostly silence; trim before transcribing",
                "nospeech")
            complete = False
        if proof["dropped_conflicts"]:
            add("jais-nospeech-conflict", "warning",
                "%d dropped no-speech segment(s) still "
                "carry text" % proof["dropped_conflicts"],
                "listen: either speech was dropped or "
                "text was hallucinated", "nospeech")
        if proof["non_arabic_share"] \
                > JAIS_CODESWITCH_WARN:
            add("jais-codeswitch-heavy", "warning",
                "%.0f%% of words are not Arabic"
                % (100 * proof["non_arabic_share"],),
                "route foreign spans to their own aligner",
                "dialect")
        if proof["word_timed_share"] < 1.0:
            add("jais-word-timing-missing", "warning",
                "only %.0f%% of kept segments carry word "
                "timings"
                % (100 * proof["word_timed_share"],),
                "run a forced aligner before captioning",
                "timing")
        if proof["max_chars_per_second"] > JAIS_CPS_MAX:
            add("jais-too-fast", "error",
                "a segment runs at %.1f chars/s (max %.0f); "
                "timings or text are wrong"
                % (proof["max_chars_per_second"],
                   JAIS_CPS_MAX),
                "re-check segment boundaries", "timing")
            complete = False
        elif proof["max_chars_per_second"] > JAIS_CPS_WARN:
            add("jais-fast", "warning",
                "a segment runs at %.1f chars/s"
                % proof["max_chars_per_second"],
                "fast speech; verify the words", "timing")
    statuses = []
    for status in (d.get("status") if isinstance(d, dict)
                   else None, rendered.get("status")):
        if status is not None and status not in statuses:
            statuses.append(status)
    if not statuses:
        statuses = [None]
    for status in statuses:
        if status not in JAIS_STATUSES:
            add("jais-status-unknown", "error",
                "job status %r is not completed/failed"
                % (status,), "report the job status honestly",
                "output")
            complete = False
        elif status == "failed":
            add("jais-output-failed", "error",
                "the ASR job failed",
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
                "code": "jais-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with "
                           "no reason" % (code,),
                "hint": "accept only with exact code + "
                        "reason", "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "jais-accept-unknown-code",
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
        raise ValueError("jais bundle must be a dict")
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
            "segments": d.get("segments"),
            "dialect_code": d.get("dialect_code", "EG"),
            "diacritize": d.get("diacritize", False),
            "duration_s": d.get("duration_s"),
            "rendered": rendered,
            "status": d.get("status",
                            rendered.get("status")),
            "accepted": accepted}


def jais_plan(d):
    """خطّط بوابة محوّل ASR العربي (نموذج Jais-ASR —
    نموذج فقط). ``d`` هي {"film": {"name"}, "source":
    {"engine", "licence", "wer_percent"}, "segments":
    [...], "dialect_code", "diacritize", "duration_s",
    "rendered": <مخرج jais_asr_compile>, "status",
    "accepted": [...]}. الجاهزية تحتاج صفر أخطاء
    واكتمالًا وتحققًا (النص والتغطية والهاش معاد
    اشتقاقها)."""
    normalised = _normalise(d)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "jais", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "jais_ready": errors == 0 and complete and verified,
        "complete": complete,
        "jais_verified": verified,
        "facts": facts})
    return normalised


def jais_check(plan):
    """تحقق من قاموس :func:`jais_plan`؛ النتائج معاد
    اشتقاقها ولا تُؤخذ من الخطة."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "jais":
        raise ValueError("not a jais_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "jais_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "jais_verified": verified,
            "facts": facts,
            "coverage": jais_coverage()}


def jais_report(plan):
    """نتيجة البوابة + عدّ لكل كود لشغل واحد."""
    result = jais_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = jais_text(plan)
    return result


def jais_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = jais_check(plan)
    lines = ["jais: %d error(s), %d warning(s), "
             "jais_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["jais_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def jais_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج
    صريحة: jais_asr_compile يجمّع المقاطع حقًا ويقيس
    عدم تطابق اللهجة وتغطية التشكيل وحصص التبديل
    اللغوي واللاكلام؛ أن النموذج سمع الكلمات صوابًا
    يبقى محصورًا بـWER المعلن وحكم الأذن."""
    pipeline = [
        ("declared", "covered",
         "film, engine, licence, WER declared"),
        ("dialect", "covered",
         "requested code + labels, mismatch measured"),
        ("diacritize", "covered",
         "coverage from real marks"),
        ("nospeech", "covered",
         "dropped listed, conflicts surfaced"),
        ("timing", "covered",
         "ordered, in-audio, word-timing share"),
        ("output", "covered", "transcript re-derived, "
         "sha pinned"),
    ]
    return {"total": len(JAIS_GUARANTEES),
            "enforced": len(JAIS_GUARANTEES),
            "guarantees": [g[0] for g in JAIS_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {film, source, segments, ...}
    فيُجمَّع هنا (mode: "measure")؛ بلا مخرج وبلا
    مقاطع تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("jais needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("segments"):
            raise ValueError(
                "jais needs rendered, or segments")
        bundle["rendered"] = jais_asr_compile(
            bundle["segments"],
            dialect_code=bundle.get("dialect_code", "EG"),
            diacritize=bundle.get("diacritize", False),
            duration_s=bundle.get("duration_s"),
            source=bundle.get("source"))
        bundle.setdefault("status",
                          bundle["rendered"]["status"])
        mode = "measure"
    report = jais_report(jais_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة محوّل ASR العربي: مقاطع ASR تُجمَّع "
        "نصًا مفرّغًا مفحوصًا برمز لهجة مطلوب "
        "(MSA + 19 لهجة) ووسوم لهجة لكل مقطع وعدم "
        "تطابق مقيس (MSA متوافقة دائمًا) وتغطية تشكيل "
        "من العلامات الفعلية ومقاطع لاكلام مسقَطة "
        "لكن مدرجة أبدًا لا تُبتلع صامتة، وتعـارض "
        "نصها يُظهَر — بخلاف تثبيت نموذج الكلام، هذه "
        "تحكم على نتيجة ASR العربية نفسها",
        "film{name}, source{engine,licence,"
        "wer_percent}, segments[], dialect_code?, "
        "diacritize?, duration_s?, rendered? | "
        "segments, accepted?"),
}
