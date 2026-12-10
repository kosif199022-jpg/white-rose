"""بوابة تجميع ترجمة الكلمات المؤقّتة (film.word_caption).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``word_caption_*`` في القلم الحي (هبطت على main بعد ``4665e19``
حتى ``09ed1ee`` مؤقتًا): توقيتات كلمات ASR (شكل faster-whisper)
يجب أن تنجو من التصدير، فتُجمَّع الكلمات في إشارات قصيرة
قابلة للقراءة، ويُكتب WebVTT حقيقي بطوابع زمنية داخل الإشارة
لكل كلمة مع توأم SRT، ثم يُعاد تحليل الـVTT ويُقاس انحراف
بدايات الكلمات وبقاء النص حرفيًا — قياس لا ادعاء. الفكرة
والعتبات مدروسة؛ الكود هنا من الصفر بمكتبة قياسية فقط، بلا
استيراد من القلم وبلا نسخ حرفي وبلا أي مسار مدفوع.

الفرق عن ``film.caption_qa``: تلك تفحص ملف SRT/VTT قائمًا
مقابل الفيلم والنص المنطوق؛ هذه تبني الملف من توقيتات
الكلمات نفسها وتبرهن أن التصدير لم يحرّك كلمة ولا غيّرها
(round-trip)، فهي خطوة الإنتاج قبل فحص الملف المشحون.

- :func:`word_caption_group` تجميع الكلمات في إشارات بحدود
  عدد/مدة/فجوة تنفّس.
- :func:`word_caption_compile` تجميع + كتابة VTT/SRT + إعادة
  تحليل وقياس الانحراف والحرفية وسرعة القراءة ومدد الكلمات،
  مع هاش sha256 للـVTT (وللـSRT).
- :func:`word_caption_parse_vtt` إعادة تحليل VTT بطوابع داخلية
  إلى كلمات؛ الطوابع المعطوبة تُسجَّل ولا تُسقَط بصمت.
- البوابة ``word_caption_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source, measured, accepted} بست
  ضمانات: إعلان، كلمات كافية، إشارات مقروءة، توقيت سليم،
  round-trip أمين، ومخرج مكتمل بهاش مثبّت. الإعفاءات
  ``accepted`` بكود دقيق + سبب مكتوب؛ التحذير وحده يسحب
  ``word_caption_verified`` وبالتالي الجاهزية، حتى لو أُعفي.

حد صريح: الوحدة تجمّع وتكتب وتبرهن؛ تمييز الكلمة النشطة في
المشغّل/الرندر خطوة لاحقة، ودقة توقيتات ASR نفسها مسؤولية
المصدر المُعلن لا هذه البوابة.
"""

import hashlib
import re

CAPABILITY = "film.word_caption"

WORD_CAPTION_GUARANTEES = (
    ("declared", "الفيلم ومصدر توقيتات الكلمات مُعلنان"),
    ("words", "كلمات حقيقية كافية جُمّعت فعلًا"),
    ("cues", "الإشارات قصيرة وبسرعة قراءة إنسانية"),
    ("timing", "مدد الكلمات وترتيبها سليمة بلا وميض ولا تثبيت"),
    ("roundtrip", "إعادة تحليل VTT بانحراف ضئيل ونص حرفي"),
    ("output", "التجميع اكتمل وهاش VTT مثبّت"),
)
WORD_CAPTION_STATUSES = ("completed", "failed")
MIN_WORDS = 3
MAX_WORDS_PER_CUE = 6
MAX_CUE_S = 3.5
CPS_WARN = 17.0
CPS_MAX = 25.0
WORD_MIN_S = 0.08
WORD_WARN_S = 0.12
WORD_MAX_S = 2.0
DRIFT_MAX_S = 0.005

_STAMP_RE = re.compile(
    r"^(?:(\d+):)?([0-5]?\d):([0-5]?\d)[.,](\d{1,3})$")


def _num(value):
    return isinstance(value, (int, float)) \
        and not isinstance(value, bool)


def _stamp(seconds, comma=False):
    total_ms = int(round(max(0.0, float(seconds)) * 1000))
    hours, rem = divmod(total_ms, 3600000)
    minutes, rem = divmod(rem, 60000)
    secs, ms = divmod(rem, 1000)
    sep = "," if comma else "."
    return "%02d:%02d:%02d%s%03d" % (hours, minutes, secs, sep, ms)


def _parse_stamp(text):
    match = _STAMP_RE.match(str(text).strip())
    if not match:
        raise ValueError("bad timestamp %r" % (text,))
    hours = int(match.group(1) or 0)
    return (hours * 3600 + int(match.group(2)) * 60
            + int(match.group(3))
            + int(match.group(4).ljust(3, "0")) / 1000.0)


def _clean_timings(word_timings):
    words = []
    for item in word_timings or []:
        if isinstance(item, dict):
            word = item.get("word")
            start = item.get("start_s", item.get("start"))
            end = item.get("end_s", item.get("end"))
        else:
            word, start, end = item
        word = str(word).strip()
        start, end = float(start), float(end)
        if not word or start < 0 or end < start:
            raise ValueError(
                "each word needs text and 0<=start<=end")
        if "<" in word or ">" in word:
            raise ValueError(
                "word text must not carry VTT markup: %r" % word)
        if words and start < words[-1]["start_s"]:
            raise ValueError("word timings must be in start order")
        words.append({"word": word, "start_s": start,
                      "end_s": end})
    return words


def word_caption_group(word_timings, max_words=6,
                       max_duration_s=3.0, max_gap_s=0.8):
    """جمّع توقيتات الكلمات في إشارات ترجمة قصيرة.

    إشارة جديدة تبدأ عند بلوغ ``max_words``، أو تجاوز
    ``max_duration_s``، أو فجوة تنفّس أكبر من ``max_gap_s``
    بعد الكلمة السابقة. كل إشارة {start_s, end_s, text,
    words[{word, start_s, end_s}]}.
    """
    if max_words < 1 or max_duration_s <= 0 or max_gap_s < 0:
        raise ValueError(
            "max_words>=1, max_duration_s>0, max_gap_s>=0")
    cues, current = [], []
    for word in _clean_timings(word_timings):
        if current and (
                len(current) >= max_words
                or word["end_s"] - current[0]["start_s"]
                > max_duration_s
                or word["start_s"] - current[-1]["end_s"]
                > max_gap_s):
            cues.append(current)
            current = []
        current.append(word)
    if current:
        cues.append(current)
    return [{"start_s": cue[0]["start_s"],
             "end_s": cue[-1]["end_s"],
             "text": " ".join(w["word"] for w in cue),
             "words": cue} for cue in cues]


def word_caption_parse_vtt(text):
    """أعد تحليل WebVTT بطوابع كلمات داخلية إلى كلمات.

    يعيد {status, cues, words, parse_errors}؛ كل كلمة
    {word, start_s} من طابعها الداخلي (بداية الإشارة تطبع
    الكلمة الأولى). الطوابع المعطوبة تُسجَّل في
    ``parse_errors`` ولا تُسقَط بصمت.
    """
    raw = str(text or "").replace("\r\n", "\n")
    errors, cues, words = [], [], []
    if not raw.lstrip().startswith("WEBVTT"):
        errors.append("missing WEBVTT header")
    for block in raw.split("\n\n"):
        lines = [ln.rstrip() for ln in block.split("\n")
                 if ln.strip()]
        timing_at = next(
            (i for i, ln in enumerate(lines) if "-->" in ln), None)
        if timing_at is None:
            continue
        timing = lines[timing_at]
        try:
            start = _parse_stamp(timing.split("-->")[0])
            end = _parse_stamp(timing.split("-->")[1].split()[0])
        except (ValueError, IndexError):
            errors.append("bad timing line: %r" % timing[:60])
            continue
        body = " ".join(lines[timing_at + 1:])
        cue_words, cursor = [], start
        for token in re.split(r"(<[^>]+>)", body):
            if not token:
                continue
            if token.startswith("<"):
                stamp = token[1:-1].strip()
                try:
                    cursor = _parse_stamp(stamp)
                except ValueError:
                    errors.append("bad inline stamp %r" % stamp)
                continue
            for word in token.split():
                entry = {"word": word,
                         "start_s": round(cursor, 3)}
                cue_words.append(entry)
                words.append(entry)
        cues.append({"start_s": round(start, 3),
                     "end_s": round(end, 3),
                     "text": " ".join(w["word"]
                                       for w in cue_words),
                     "words": cue_words})
    return {"status": "completed", "cues": cues, "words": words,
            "parse_errors": errors}


def word_caption_compile(word_timings, max_words=6,
                         max_duration_s=3.0, max_gap_s=0.8):
    """جمّع توقيتات كلمات إلى VTT مؤقّت الكلمات + SRT.

    الإثبات بإعادة التحليل: أقصى انحراف لبداية كلمة وبقاء
    النص حرفيًا يُقاسان من الـVTT المكتوب نفسه، مع سرعة
    قراءة كل إشارة ومدد الكلمات وهاش sha256 للمخرجين.
    """
    cues = word_caption_group(word_timings, max_words=max_words,
                              max_duration_s=max_duration_s,
                              max_gap_s=max_gap_s)
    vtt_blocks, srt_blocks = ["WEBVTT"], []
    for index, cue in enumerate(cues, 1):
        parts = []
        for pos, word in enumerate(cue["words"]):
            if pos:
                parts.append("<%s>" % _stamp(word["start_s"]))
            parts.append(word["word"])
        vtt_blocks.append("%s --> %s\n%s" % (
            _stamp(cue["start_s"]), _stamp(cue["end_s"]),
            " ".join(parts)))
        srt_blocks.append("%d\n%s --> %s\n%s" % (
            index, _stamp(cue["start_s"], comma=True),
            _stamp(cue["end_s"], comma=True), cue["text"]))
    vtt = "\n\n".join(vtt_blocks) + "\n"
    srt = "\n\n".join(srt_blocks) + ("\n" if srt_blocks else "")
    parsed = word_caption_parse_vtt(vtt)
    source = [w for cue in cues for w in cue["words"]]
    drift = 0.0
    for want, got in zip(source, parsed["words"]):
        drift = max(drift, abs(want["start_s"] - got["start_s"]))
    verbatim = ([w["word"] for w in source]
                == [w["word"] for w in parsed["words"]]
                and not parsed["parse_errors"])
    durations = [w["end_s"] - w["start_s"] for w in source]
    speeds = [len(cue["text"]) / max(
        0.001, cue["end_s"] - cue["start_s"]) for cue in cues]
    return {"status": "completed" if source else "failed",
            "word_count": len(source), "cue_count": len(cues),
            "max_words_per_cue": max(
                (len(c["words"]) for c in cues), default=0),
            "max_cue_s": round(max(
                (c["end_s"] - c["start_s"] for c in cues),
                default=0.0), 6),
            "max_cps": round(max(speeds, default=0.0), 6),
            "min_word_s": round(min(durations, default=0.0), 6),
            "max_word_s": round(max(durations, default=0.0), 6),
            "max_drift_s": round(drift, 6),
            "verbatim": verbatim, "cues": cues,
            "vtt": vtt, "srt": srt,
            "sha256": hashlib.sha256(
                vtt.encode("utf-8")).hexdigest(),
            "srt_sha256": hashlib.sha256(
                srt.encode("utf-8")).hexdigest()}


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
        "word_count", "cue_count", "max_words_per_cue",
        "max_cue_s", "max_cps", "min_word_s", "max_word_s",
        "max_drift_s", "verbatim", "sha256", "srt_sha256")}
    complete = True
    if not str(film.get("name", "") or "").strip():
        add("word-caption-film-undeclared", "error",
            "film name not declared", "declare film.name",
            "declared")
        complete = False
    if not str(source.get("timings", "") or "").strip():
        add("word-caption-source-undeclared", "error",
            "word-timing source not declared",
            "declare source.timings", "declared")
        complete = False
    words = measured.get("word_count")
    if not isinstance(words, int) or isinstance(words, bool) \
            or words < MIN_WORDS:
        add("word-caption-too-few-words", "error",
            "only %r words compiled (min %d)" % (words, MIN_WORDS),
            "compile real word timings", "words")
        complete = False
    cues = measured.get("cue_count")
    if not isinstance(cues, int) or isinstance(cues, bool) \
            or cues < 1:
        add("word-caption-no-cues", "error",
            "no caption cues compiled",
            "group words into cues", "cues")
        complete = False
    per_cue = measured.get("max_words_per_cue")
    if isinstance(per_cue, int) and not isinstance(per_cue, bool) \
            and per_cue > MAX_WORDS_PER_CUE:
        add("word-caption-cue-too-many-words", "error",
            "%d words in one cue (max %d)"
            % (per_cue, MAX_WORDS_PER_CUE),
            "split the cue", "cues")
    if _num(measured.get("max_cue_s")) \
            and measured["max_cue_s"] > MAX_CUE_S:
        add("word-caption-cue-too-long", "error",
            "cue lasts %.2fs (max %.1fs)"
            % (measured["max_cue_s"], MAX_CUE_S),
            "split long cues", "cues")
    cps = measured.get("max_cps")
    if _num(cps) and cps > CPS_MAX:
        add("word-caption-reading-too-fast", "error",
            "%.1f chars/s (max %.0f)" % (cps, CPS_MAX),
            "slow the cue or shorten the line", "cues")
    elif _num(cps) and cps > CPS_WARN:
        add("word-caption-reading-fast", "warning",
            "%.1f chars/s is fast to read" % cps,
            "check the line on a phone", "cues")
    shortest = measured.get("min_word_s")
    if _num(shortest) and shortest < WORD_MIN_S:
        add("word-caption-word-flash", "error",
            "shortest word %.3fs flashes by" % shortest,
            "merge or retime flashing words", "timing")
    elif _num(shortest) and shortest < WORD_WARN_S:
        add("word-caption-word-short", "warning",
            "shortest word %.3fs is brief" % shortest,
            "check highlight legibility", "timing")
    if _num(measured.get("max_word_s")) \
            and measured["max_word_s"] > WORD_MAX_S:
        add("word-caption-word-held", "error",
            "longest word held %.2fs" % measured["max_word_s"],
            "a held word is a timing error", "timing")
    drift = measured.get("max_drift_s")
    if not _num(drift) or drift > DRIFT_MAX_S:
        add("word-caption-drift-high", "error",
            "round-trip drift %r s (max %.3f)"
            % (drift, DRIFT_MAX_S),
            "export must not move word times", "roundtrip")
    if measured.get("verbatim") is not True:
        add("word-caption-not-verbatim", "error",
            "re-parsed text differs from the source words",
            "captions must carry the exact words", "roundtrip")
    vtt = measured.get("vtt")
    sha = str(measured.get("sha256", "") or "")
    if not sha or not isinstance(vtt, str) or hashlib.sha256(
            vtt.encode("utf-8")).hexdigest() != sha:
        add("word-caption-sha-mismatch", "error",
            "sha256 does not pin the shipped VTT",
            "pin the exact exported file", "output")
        complete = False
    status = measured.get("status")
    if status not in WORD_CAPTION_STATUSES:
        add("word-caption-status-unknown", "error",
            "job status %r is not completed/failed" % (status,),
            "report the job status honestly", "output")
        complete = False
    elif status == "failed":
        add("word-caption-output-failed", "error",
            "the word-caption compile failed",
            "fix the compile before shipping", "output")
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
                "code": "word-caption-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with no "
                           "reason" % (code,),
                "hint": "accept only with exact code + reason",
                "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "word-caption-accept-unknown-code",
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
        raise ValueError("word caption bundle must be a dict")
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
            "source": {"timings": source.get("timings")},
            "measured": measured, "accepted": accepted}


def word_caption_plan(bundle):
    """خطط لبوابة تجميع ترجمة الكلمات المؤقّتة.

    ``bundle`` هو {film{name}, source{timings},
    measured: ناتج word_caption_compile, accepted[]}.
    ``word_caption_ready`` يحتاج صفر أخطاء واكتمالًا وتحققًا
    (round-trip أمين: انحراف ضئيل ونص حرفي وهاش مثبّت).
    """
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "word_caption", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "word_caption_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "word_caption_verified": verified,
        "facts": facts})
    return normalised


def word_caption_check(plan):
    """تحقق من قاموس word_caption_plan؛ النتائج تُشتق من جديد."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "word_caption":
        raise ValueError("not a word_caption_plan dict")
    findings, waived, complete, verified, facts = _evaluate(plan)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "word_caption_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "word_caption_verified": verified,
            "facts": facts,
            "coverage": word_caption_coverage()}


def word_caption_report(plan):
    """نتيجة البوابة + عدّ لكل كود لشغل تجميع واحد."""
    result = word_caption_check(plan)
    by_code = {}
    for finding in result["findings"]:
        by_code[finding["code"]] = \
            by_code.get(finding["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = word_caption_text(plan)
    return result


def word_caption_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = word_caption_check(plan)
    lines = ["word_caption: %d error(s), %d warning(s), "
             "word_caption_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["word_caption_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for finding in result["findings"]:
        lines.append("[%s] %s"
                     % (finding["code"], finding["message"]))
    return "\n".join(lines)


def word_caption_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة."""
    pipeline = [
        ("declared", "covered", "الفيلم ومصدر التوقيتات مُعلنان"),
        ("words", "covered", "تجميع توقيتات كلمات حقيقية"),
        ("cues", "covered", "حجم الإشارة ومدتها وسرعة قراءتها"),
        ("timing", "covered", "حدود مدد الكلمات"),
        ("roundtrip", "covered", "إعادة تحليل VTT: انحراف وحرفية"),
        ("output", "covered", "هاش VTT مثبّت"),
        ("render", "new", "تمييز الكلمة النشطة في المشغّل لاحقًا"),
    ]
    return {"total": len(WORD_CAPTION_GUARANTEES),
            "enforced": len(WORD_CAPTION_GUARANTEES),
            "guarantees": [g[0] for g in WORD_CAPTION_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {words[]/timings[], film, source,
    max_words?, max_duration_s?, max_gap_s?} فيُجمَّع ويُكتب
    ويُبرهن هنا (mode: "compile")؛ بلا قياس وبلا كلمات تُحكم
    الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("word_caption needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("measured"), dict):
        timings = bundle.get("words") or bundle.get("timings")
        if not isinstance(timings, list) or not timings:
            raise ValueError(
                "word_caption needs measured, or words")
        bundle["measured"] = word_caption_compile(
            timings,
            max_words=bundle.get("max_words") or 6,
            max_duration_s=bundle.get("max_duration_s") or 3.0,
            max_gap_s=bundle.get("max_gap_s")
            if _num(bundle.get("max_gap_s")) else 0.8)
        mode = "compile"
    report = word_caption_report(word_caption_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "compile":
        report["vtt"] = bundle["measured"]["vtt"]
        report["srt"] = bundle["measured"]["srt"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة تجميع ترجمة الكلمات المؤقّتة: جمّع توقيتات "
        "كلمات ASR في إشارات قصيرة، واكتب WebVTT بطوابع كلمات "
        "داخلية وتوأم SRT، وأعد التحليل لقياس الانحراف "
        "والحرفية، واحكم على الإعلان والكلمات والإشارات "
        "والتوقيت والـround-trip والهاش — بخلاف caption_qa "
        "التي تفحص ملفًا قائمًا",
        "film{name}, source{timings}, measured? | "
        "words[] + max_words? + max_duration_s? + max_gap_s?, "
        "accepted?"),
}
