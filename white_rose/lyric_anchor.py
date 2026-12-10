"""بوابة مرساة الكلمات المعروفة على توقيتات ASR (film.lyric_anchor).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``lyric_anchor_*`` في القلم الحي (هبطت على main بعد ``e9e2f35``
حتى ``4712709``): المالك يعرف كلمات الدعاء/الأغنية حرفيًا،
والتعرف الصوتي ASR يعرف متى قيل شيء لكنه كثيرًا ما يسمع
الكلمة نفسها خطأ. فتُحاذى الكلمات المعروفة تسلسليًا إلى
كلمات ASR المؤقّتة بتشابه مُطبَّع عربيًا (حذف التشكيل وطيّ
الهمزة والتاء المربوطة والألف المقصورة)، والكلمات المرساة
(تشابه >= 0.6) تحتفظ بتوقيت ASR، والكلمات التي فاتت ASR أو
سمعها خطأ تُستوفى بين جيرانها المرساة بوزن طول الكلمة،
وتُستكمل كلمات الحواف بمعدل ثواني/حرف المرساة محصورة في
[0, duration]. النص المشحون دائمًا كلمات المالك حرفيًا،
والتوقيت من كلام حقيقي، والناتج يغذّي ``film.word_caption``
مباشرة. الفكرة والعتبات مدروسة (نموذج lyrics-transcriber
MIT في القلم)؛ الكود هنا من الصفر بمكتبة قياسية فقط، بلا
استيراد من القلم وبلا نسخ حرفي.

الفرق عن القائم: ``film.word_caption`` يجمّع توقيتات كلمات
جاهزة في ترجمة ويبرهن الـround-trip، و``film.caption_qa``
يفحص ملف ترجمة قائمًا؛ هذه الوحدة تصنع التوقيتات نفسها من
نص معروف + توقيتات ASR خام وتصحّح أخطاء السمع قبل التجميع.

- :func:`lyric_anchor_align` محاذاة تسلسلية (Needleman-Wunsch
  على التشابه المُطبَّع) + استيفاء/استكمال + حقائق مقاسة
  (عدد المرساة ونسبتها وأطول سلسلة غير مرساة ومتوسط التشابه)
  وهاش sha256 مثبّت لقائمة التوقيتات.
- البوابة ``lyric_anchor_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source{words,audio}, measured,
  accepted} بست ضمانات: إعلان، مرساة كافية، لا سلسلة طويلة
  غير مرساة، توقيت مرتب داخل الصوت وبطول سليم، حرفية الكلمات
  المعروفة، ومخرج مكتمل بهاش. الإعفاءات ``accepted`` بكود
  دقيق + سبب مكتوب؛ التحذير وحده يسحب
  ``lyric_anchor_verified`` وبالتالي الجاهزية، حتى لو أُعفي.

حد صريح: الوحدة تحاذي وتحكم؛ تشغيل ASR نفسه وكتابة الترجمة
خطوتان خارجها (قبلها وبعدها)، والكلمات المستوفاة تقدير
موزون يجب سماعه عند انخفاض نسبة المرساة.
"""

import hashlib
import json
import math

CAPABILITY = "film.lyric_anchor"

LYRIC_ANCHOR_GUARANTEES = (
    ("declared", "الفيلم ومصدر الكلمات والصوت مُعلنة"),
    ("anchors", "كلمات معروفة كافية مرساة على ASR"),
    ("coverage", "لا سلسلة طويلة غير مرساة"),
    ("timing", "التوقيتات مرتبة داخل الصوت وبطول سليم"),
    ("verbatim", "الكلمات المؤقّتة هي المعروفة حرفيًا"),
    ("output", "المحاذاة اكتملت وهاش التوقيتات مثبّت"),
)
LYRIC_ANCHOR_STATUSES = ("completed", "failed")
MIN_ANCHORED = 3
RATIO_MIN = 0.5
RATIO_WARN = 0.75
RUN_MAX = 4
RUN_WARN = 2
SIM_MIN = 0.6
WORD_MIN_S = 0.05
WORD_MAX_S = 3.0

_FOLD = {"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ة": "ه",
         "ى": "ي", "ؤ": "و", "ئ": "ي", "ـ": ""}


def _num(value):
    return isinstance(value, (int, float)) \
        and not isinstance(value, bool) \
        and math.isfinite(value)


def _normalise_word(word):
    """صورة مطابقة فقط: بلا تشكيل/ترقيم، وطيّ عربي. الكلمة
    المشحونة لا تكون هذه الصورة أبدًا."""
    chars = []
    for ch in str(word or ""):
        if "ً" <= ch <= "ٟ" or ch == "ٰ":
            continue
        ch = _FOLD.get(ch, ch)
        if ch.isalnum():
            chars.append(ch.lower())
    return "".join(chars)


def _similarity(a, b):
    """تشابه 0..1 بين كلمتين مُطبَّعتين (نسبة مسافة تحرير)."""
    if not a or not b:
        return 0.0
    if a == b:
        return 1.0
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1,
                           prev[j - 1] + (ca != cb)))
        prev = cur
    return 1.0 - prev[-1] / max(len(a), len(b))


def _timings_hash(timings):
    canonical = json.dumps(timings, sort_keys=True,
                           separators=(",", ":"),
                           ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _parse_asr(asr_words):
    parsed = []
    for item in asr_words or []:
        if isinstance(item, dict):
            word = item.get("word", "")
            start, end = item.get("start_s"), item.get("end_s")
        else:
            try:
                seq = list(item)
                word, start, end = seq[0], seq[1], seq[2]
            except (TypeError, IndexError):
                raise ValueError(
                    "asr_words entries need word/start_s/end_s")
        if not _num(start) or not _num(end):
            raise ValueError(
                "asr_words timings must be finite numbers")
        parsed.append((str(word), float(start), float(end)))
    return parsed


def lyric_anchor_align(known_words, asr_words, duration_s=None):
    """حاذِ الكلمات المعروفة إلى توقيتات كلمات ASR.

    ``known_words`` قائمة كلمات أو نص واحد؛ ``asr_words``
    قائمة {word, start_s, end_s} أو ثلاثيات. المحاذاة
    Needleman-Wunsch على التشابه المُطبَّع عربيًا؛ الأزواج
    بتشابه >= SIM_MIN ترسو وتحتفظ بتوقيت ASR، وغير المرساة
    تُستوفى بين الجيران بوزن الطول وتُستكمل عند الحواف
    بمعدل ثواني/حرف المرساة محصورة في [0, duration_s].
    يعيد حقائق مقاسة + توقيتات {word, start_s, end_s, source,
    asr_word, sim} مثبّتة بهاش sha256. بلا كلمات/بلا ASR/بلا
    أي مرساة: status=failed وتوقيتات فارغة.
    """
    if duration_s is not None and not _num(duration_s):
        raise ValueError("duration_s must be a finite number")
    if isinstance(known_words, str):
        known = known_words.split()
    else:
        known = [str(w) for w in (known_words or [])]
    asr = _parse_asr(asr_words)
    failed = {"status": "failed", "word_count": len(known),
              "anchored_count": 0, "anchor_ratio": 0.0,
              "interpolated_count": 0,
              "max_unanchored_run": len(known) if asr else 0,
              "mean_anchor_sim": 0.0, "duration_s": duration_s,
              "timings": [], "sha256": _timings_hash([])}
    if not known or not asr:
        failed["max_unanchored_run"] = 0
        return failed
    known_norm = [_normalise_word(w) for w in known]
    asr_norm = [_normalise_word(w) for w, _a, _b in asr]
    n, m = len(known), len(asr)
    sim = [[_similarity(known_norm[i], asr_norm[j])
            for j in range(m)] for i in range(n)]
    gap = -0.6
    score = [[0.0] * (m + 1) for _ in range(n + 1)]
    move = [[""] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        score[i][0], move[i][0] = i * gap, "up"
    for j in range(1, m + 1):
        score[0][j], move[0][j] = j * gap, "left"
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            pair = sim[i - 1][j - 1]
            diag = score[i - 1][j - 1] + (
                pair if pair >= SIM_MIN else -0.5)
            up = score[i - 1][j] + gap
            left = score[i][j - 1] + gap
            best = max(diag, up, left)
            score[i][j] = best
            move[i][j] = ("diag" if best == diag else
                          "up" if best == up else "left")
    anchor = {}
    i, j = n, m
    while i > 0 or j > 0:
        step = move[i][j] if i and j else ("up" if i else "left")
        if step == "diag":
            if sim[i - 1][j - 1] >= SIM_MIN:
                anchor[i - 1] = j - 1
            i, j = i - 1, j - 1
        elif step == "up":
            i -= 1
        else:
            j -= 1
    if not anchor:
        return failed
    timings = [None] * n
    for idx, jdx in anchor.items():
        word, start, end = asr[jdx]
        timings[idx] = {"word": known[idx],
                        "start_s": round(start, 3),
                        "end_s": round(end, 3),
                        "source": "anchor", "asr_word": word,
                        "sim": round(sim[idx][jdx], 3)}
    anchored_idx = sorted(anchor)
    total_chars = sum(max(1, len(known_norm[i]))
                      for i in anchored_idx)
    total_time = sum(asr[anchor[i]][2] - asr[anchor[i]][1]
                     for i in anchored_idx)
    sec_per_char = total_time / total_chars if total_chars else 0.08

    def fill(run, span_start, span_end, source):
        weights = [max(1, len(known_norm[i])) for i in run]
        total = float(sum(weights))
        cursor = span_start
        for k, idx in enumerate(run):
            width = (span_end - span_start) * weights[k] / total
            end = span_end if k == len(run) - 1 else cursor + width
            timings[idx] = {"word": known[idx],
                            "start_s": round(cursor, 3),
                            "end_s": round(end, 3),
                            "source": source, "asr_word": None,
                            "sim": None}
            cursor = end

    first = anchored_idx[0]
    if first:
        run = list(range(first))
        width = sum(max(1, len(known_norm[i])) for i in run) \
            * sec_per_char
        start = max(0.0, timings[first]["start_s"] - width)
        fill(run, start, timings[first]["start_s"], "extrapolated")
    for a_idx, b_idx in zip(anchored_idx, anchored_idx[1:]):
        if b_idx - a_idx > 1:
            fill(list(range(a_idx + 1, b_idx)),
                 timings[a_idx]["end_s"],
                 timings[b_idx]["start_s"], "interpolated")
    last = anchored_idx[-1]
    if last < n - 1:
        run = list(range(last + 1, n))
        width = sum(max(1, len(known_norm[i])) for i in run) \
            * sec_per_char
        end = timings[last]["end_s"] + width
        if duration_s:
            end = min(end, float(duration_s))
        fill(run, timings[last]["end_s"], end, "extrapolated")
    run_len = max_run = 0
    for idx in range(n):
        run_len = 0 if idx in anchor else run_len + 1
        max_run = max(max_run, run_len)
    return {"status": "completed", "word_count": n,
            "anchored_count": len(anchor),
            "anchor_ratio": round(len(anchor) / n, 4),
            "interpolated_count": n - len(anchor),
            "max_unanchored_run": max_run,
            "mean_anchor_sim": round(
                sum(sim[i][anchor[i]] for i in anchored_idx)
                / len(anchored_idx), 4),
            "duration_s": duration_s,
            "timings": timings,
            "sha256": _timings_hash(timings)}


def _findings(bundle):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    film = bundle.get("film") if isinstance(bundle, dict) else {}
    film = film if isinstance(film, dict) else {}
    source = bundle.get("source") \
        if isinstance(bundle, dict) else {}
    source = source if isinstance(source, dict) else {}
    measured = bundle.get("measured") \
        if isinstance(bundle, dict) else {}
    measured = measured if isinstance(measured, dict) else {}
    facts = {key: measured.get(key) for key in (
        "word_count", "anchored_count", "anchor_ratio",
        "interpolated_count", "max_unanchored_run",
        "mean_anchor_sim", "duration_s", "sha256")}
    complete = True
    if not str(film.get("name", "") or "").strip():
        add("lyric-anchor-film-undeclared", "error",
            "film name not declared", "declare film.name",
            "declared")
        complete = False
    if not str(source.get("audio", "") or "").strip():
        add("lyric-anchor-audio-undeclared", "error",
            "audio source not declared",
            "declare source.audio", "declared")
        complete = False
    known = source.get("words")
    known = known if isinstance(known, list) else []
    if not known:
        add("lyric-anchor-source-undeclared", "error",
            "known lyric words not declared",
            "declare source.words (the verbatim text)",
            "declared")
        complete = False
    anchored = measured.get("anchored_count")
    ratio = measured.get("anchor_ratio")
    if not isinstance(anchored, int) \
            or isinstance(anchored, bool) \
            or anchored < MIN_ANCHORED \
            or not _num(ratio) or ratio < RATIO_MIN:
        add("lyric-anchor-anchors-insufficient", "error",
            "only %r anchored (ratio %r); need >= %d and "
            ">= %.2f" % (anchored, ratio, MIN_ANCHORED, RATIO_MIN),
            "ASR must hear most of the known words", "anchors")
        complete = False
    elif ratio < RATIO_WARN:
        add("lyric-anchor-ratio-low", "warning",
            "anchor ratio %.3f is low" % ratio,
            "check the interpolated words by ear", "anchors")
    run = measured.get("max_unanchored_run")
    if isinstance(run, int) and not isinstance(run, bool) \
            and run > RUN_MAX:
        add("lyric-anchor-run-long", "error",
            "%d known words in a row unanchored" % run,
            "a long gap is a guess, not a timing", "coverage")
    elif isinstance(run, int) and not isinstance(run, bool) \
            and run > RUN_WARN:
        add("lyric-anchor-run", "warning",
            "%d known words in a row unanchored" % run,
            "check that stretch by ear", "coverage")
    timings = measured.get("timings")
    timings = timings if isinstance(timings, list) else []
    duration = measured.get("duration_s")
    prev_end = None
    timing_bad = None
    for entry in timings:
        entry = entry if isinstance(entry, dict) else {}
        start, end = entry.get("start_s"), entry.get("end_s")
        if not _num(start) or not _num(end) or end <= start \
                or start < 0 or end - start < WORD_MIN_S \
                or end - start > WORD_MAX_S \
                or (_num(duration) and end > duration + 0.001) \
                or (prev_end is not None
                    and start < prev_end - 0.001):
            timing_bad = (entry.get("word"), start, end)
            break
        prev_end = end
    if timing_bad is not None:
        add("lyric-anchor-timing-invalid", "error",
            "timing %r %r..%r is unordered/outside/sane-length"
            % timing_bad,
            "timings must tile in order inside the audio",
            "timing")
    if known and [t.get("word") for t in timings
                  if isinstance(t, dict)] != list(known):
        add("lyric-anchor-verbatim-mismatch", "error",
            "timed words are not the known words exactly",
            "ship the owner's words, never the ASR mishearing",
            "verbatim")
        complete = False
    if _timings_hash(timings) != str(
            measured.get("sha256", "") or ""):
        add("lyric-anchor-sha-mismatch", "error",
            "sha256 does not pin the timing list",
            "pin the exact timings shipped", "output")
        complete = False
    status = measured.get("status")
    if status not in LYRIC_ANCHOR_STATUSES:
        add("lyric-anchor-status-unknown", "error",
            "job status %r is not completed/failed" % (status,),
            "report the job status honestly", "output")
        complete = False
    elif status == "failed":
        add("lyric-anchor-output-failed", "error",
            "the lyric-anchor alignment failed",
            "fix the alignment before shipping", "output")
    errors = sum(1 for f in findings if f["severity"] == "error")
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
                "code": "lyric-anchor-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with no "
                           "reason" % (code,),
                "hint": "accept only with exact code + reason",
                "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "lyric-anchor-accept-unknown-code",
                "severity": "error",
                "message": "accepted code %r matches no finding"
                           % (code,),
                "hint": "accept only a finding actually raised",
                "guarantee": "accepted"})
        elif code not in waived:
            waived.append(code)
    final = [f for f in raw if f["code"] not in waived]
    return final + extra, waived


def _evaluate(bundle):
    raw, complete, verified, facts = _findings(bundle)
    accepted = bundle.get("accepted") \
        if isinstance(bundle, dict) else []
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(bundle):
    if not isinstance(bundle, dict):
        raise ValueError("lyric_anchor bundle must be a dict")
    film = bundle.get("film") \
        if isinstance(bundle.get("film"), dict) else {}
    source = bundle.get("source") \
        if isinstance(bundle.get("source"), dict) else {}
    accepted = []
    for entry in bundle.get("accepted", []) or []:
        entry = entry if isinstance(entry, dict) else {}
        accepted.append({"code": entry.get("code"),
                         "reason": entry.get("reason")})
    measured = dict(bundle.get("measured") or {})
    return {"film": {"name": film.get("name")},
            "source": {"words": source.get("words"),
                       "audio": source.get("audio")},
            "measured": measured, "accepted": accepted}


def lyric_anchor_plan(bundle):
    """خطط لبوابة مرساة الكلمات.

    ``bundle`` هو {film{name}, source{words[], audio},
    measured: ناتج lyric_anchor_align, accepted[]}.
    ``lyric_anchor_ready`` يحتاج صفر أخطاء واكتمالًا وتحققًا
    (مرساة كافية وكلمات حرفية وهاش مثبّت).
    """
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "lyric_anchor", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "lyric_anchor_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "lyric_anchor_verified": verified,
        "facts": facts})
    return normalised


def lyric_anchor_check(plan):
    """تحقق من قاموس lyric_anchor_plan؛ النتائج تُشتق من جديد."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "lyric_anchor":
        raise ValueError("not a lyric_anchor_plan dict")
    findings, waived, complete, verified, facts = _evaluate(plan)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "lyric_anchor_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "lyric_anchor_verified": verified,
            "facts": facts,
            "coverage": lyric_anchor_coverage()}


def lyric_anchor_report(plan):
    """نتيجة البوابة + عدّ لكل كود لشغل محاذاة واحد."""
    result = lyric_anchor_check(plan)
    by_code = {}
    for finding in result["findings"]:
        by_code[finding["code"]] = \
            by_code.get(finding["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = lyric_anchor_text(plan)
    return result


def lyric_anchor_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = lyric_anchor_check(plan)
    lines = ["lyric_anchor: %d error(s), %d warning(s), "
             "lyric_anchor_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["lyric_anchor_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for finding in result["findings"]:
        lines.append("[%s] %s"
                     % (finding["code"], finding["message"]))
    return "\n".join(lines)


def lyric_anchor_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة."""
    pipeline = [
        ("declared", "covered", "الفيلم والكلمات المعروفة مُعلنة"),
        ("anchors", "covered", "محاذاة تسلسلية على توقيتات ASR"),
        ("coverage", "covered", "حدود السلسلة غير المرساة"),
        ("timing", "covered", "مرتبة داخل الصوت وبطول سليم"),
        ("verbatim", "covered", "كلمات المالك لا أخطاء سمع ASR"),
        ("output", "covered", "هاش التوقيتات مثبّت"),
        ("caption", "covered", "يغذّي film.word_caption"),
    ]
    return {"total": len(LYRIC_ANCHOR_GUARANTEES),
            "enforced": len(LYRIC_ANCHOR_GUARANTEES),
            "guarantees": [g[0] for g in LYRIC_ANCHOR_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {words[]/known_words, asr_words[],
    duration_s?, film, source} فتُحاذى الكلمات هنا فعلًا
    (mode: "align")؛ بلا قياس وبلا ASR تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("lyric_anchor needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("measured"), dict):
        source = bundle.get("source") \
            if isinstance(bundle.get("source"), dict) else {}
        known = bundle.get("known_words") or bundle.get("words") \
            or source.get("words")
        asr = bundle.get("asr_words") or bundle.get("asr")
        if not known or not isinstance(asr, list) or not asr:
            raise ValueError(
                "lyric_anchor needs measured, or known words "
                "+ asr_words")
        bundle["measured"] = lyric_anchor_align(
            known, asr, duration_s=bundle.get("duration_s"))
        if not source.get("words"):
            bundle["source"] = dict(
                source,
                words=known.split()
                if isinstance(known, str) else list(known))
        mode = "align"
    report = lyric_anchor_report(lyric_anchor_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "align":
        report["timings"] = bundle["measured"]["timings"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة مرساة الكلمات المعروفة: حاذِ كلمات الدعاء/الأغنية "
        "الحرفية تسلسليًا إلى توقيتات ASR بتشابه مُطبَّع عربيًا، "
        "وثبّت المرساة على توقيتها واستوفِ ما فات ASR أو سمعه "
        "خطأ بين الجيران، مع هاش مثبّت، واحكم على الإعلان "
        "والمرساة والتغطية والتوقيت والحرفية والمخرج — بخلاف "
        "word_caption التي تجمّع توقيتات جاهزة، هذه تصنع "
        "التوقيتات من نص معروف وتوقيتات خام",
        "film{name}, source{words[], audio}, measured? | "
        "known_words/words + asr_words[] + duration_s?, "
        "accepted?"),
}
