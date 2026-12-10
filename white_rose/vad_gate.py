"""بوابة كشف النشاط الصوتي وتقسيم الكلام والصمت (film.vad_gate).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``vad_*`` في القلم الحي (هبطت على main بعد ``8a93abf`` حتى
``38bc4c0``): صوت الدعاء/الأغنية يجب أن يُقصّ على كلام حقيقي
لا على تخمين، فتُقسَّم عينات PCM أحادية إلى إطارات قصيرة،
ويُقاس RMS كل إطار بالديسيبل، ويُقدَّر مستوى الضوضاء من
أهدأ عُشر الإطارات، وتُشتق عتبة تكيّفية، ثم تُدمج الفجوات
القصيرة (hangover)، وتُسقَط النقرات القصيرة، وتُحشى حواف
المقاطع قليلًا، ويُثبَّت قائمة المقاطع بهاش sha256. الفكرة
والعتبات مدروسة؛ الكود هنا من الصفر بمكتبة قياسية فقط، بلا
استيراد من القلم وبلا نسخ حرفي وبلا أي نموذج خارجي.

الفرق عن القائم: ``delivery_check`` يفحص أطول صمت في ملف
مُسلَّم بـffmpeg، و``gates_media`` يقيس أطول صمت ضمن فحص
وسائط عام؛ هذه الوحدة تنتج تقسيم كلام/صمت فعليًا من
العينات نفسها (مقاطع ببداية/نهاية وذروة وRMS لكل مقطع،
وفترات الصمت بينها) ليُبنى عليه القصّ والمزامنة، وتحكم
على التقسيم بست ضمانات قبل الشحن.

- :func:`vad_segment` تقسيم عينات PCM إلى مقاطع كلام
  وفترات صمت مع حقائق مقاسة وهاش مثبّت.
- البوابة ``vad_plan/check/report/text/coverage`` تحكم على
  الحزمة {film, source, measured, accepted} بست ضمانات:
  إعلان، مقاطع حقيقية، تغطية كلام معقولة وفجوات محدودة،
  حدود مرتبة داخل الصوت وبطول أدنى، مستويات صادقة
  (ذروة لا تقصّ وأرضية ضوضاء منخفضة)، ومخرج مكتمل بهاش.
  الإعفاءات ``accepted`` بكود دقيق + سبب مكتوب؛ التحذير
  وحده يسحب ``vad_verified`` وبالتالي الجاهزية، حتى لو أُعفي.

حد صريح: الوحدة تقسّم وتحكم؛ قصّ الصوت فعليًا بـffmpeg
خطوة إنتاج لاحقة، وكشف النشاط بالطاقة لا يميّز الكلام عن
موسيقى عالية بنفس المستوى — مصدر الصوت المُعلن مسؤولية
المُعلن.
"""

import hashlib
import json
import math

CAPABILITY = "film.vad_gate"

VAD_GUARANTEES = (
    ("declared", "الفيلم ومصدر الصوت مُعلنان"),
    ("segments", "مقاطع كلام حقيقية مكتشفة فعلًا"),
    ("coverage", "نسبة الكلام معقولة والفجوات محدودة"),
    ("bounds", "المقاطع مرتبة داخل الصوت وبطول كافٍ"),
    ("levels", "الذروة وأرضية الضوضاء صادقتان"),
    ("output", "التقسيم اكتمل وهاش المقاطع مثبّت"),
)
VAD_STATUSES = ("completed", "failed")
MIN_SEGMENTS = 1
SPEECH_RATIO_MIN = 0.03
SPEECH_RATIO_WARN = 0.08
SPEECH_RATIO_MAX = 0.98
MIN_SEGMENT_S = 0.12
GAP_WARN_S = 4.0
PEAK_MAX_DBFS = 0.0
FLOOR_MAX_DBFS = -25.0
SILENCE_DBFS = -120.0


def _num(value):
    return isinstance(value, (int, float)) \
        and not isinstance(value, bool) \
        and math.isfinite(value)


def _dbfs(level):
    return round(20.0 * math.log10(level), 2) \
        if level > 0 else SILENCE_DBFS


def _segment_hash(segments):
    canonical = json.dumps(segments, sort_keys=True,
                           separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def vad_segment(samples, sample_rate=16000, frame_ms=20,
                threshold_db=None, min_speech_s=0.15,
                min_silence_s=0.35, pad_s=0.08):
    """اكتشف مقاطع الكلام في عينات PCM أحادية في [-1, 1].

    إطارات ``frame_ms`` تُقاس RMS بالديسيبل؛ أرضية الضوضاء
    هي المئوي العاشر للإطارات؛ العتبة افتراضيًا الأرضية
    +12 dB محصورة في [-55, -30]. الفجوات الأقصر من
    ``min_silence_s`` تُدمج، والدفعات الأقصر من
    ``min_speech_s`` تُسقَط كنقرات، والحواف تُحشى
    ``pad_s`` محصورة في الصوت وفي الجيران. يعيد حقائق
    مقاسة + مقاطع {start_s, end_s, duration_s, peak_dbfs,
    rms_dbfs} + فترات صمت بينها، مثبّتة بهاش sha256.
    """
    if not _num(sample_rate) or sample_rate <= 0:
        raise ValueError("sample_rate must be positive")
    if frame_ms <= 0 or min_speech_s < 0 \
            or min_silence_s < 0 or pad_s < 0:
        raise ValueError(
            "frame_ms>0, min_speech_s/min_silence_s/pad_s>=0")
    data = []
    for value in samples or []:
        if not _num(value):
            raise ValueError("samples must be finite numbers")
        data.append(float(value))
    rate = int(sample_rate)
    frame = max(1, int(round(rate * frame_ms / 1000.0)))
    levels = []
    for at in range(0, len(data), frame):
        chunk = data[at:at + frame]
        rms = math.sqrt(
            sum(x * x for x in chunk) / len(chunk))
        levels.append(_dbfs(rms) if rms > 0 else SILENCE_DBFS)
    duration = len(data) / rate
    if not levels:
        return {"status": "failed", "sample_rate": rate,
                "duration_s": 0.0, "frame_count": 0,
                "noise_floor_dbfs": None,
                "threshold_dbfs": None, "segments": [],
                "silences": [], "segment_count": 0,
                "speech_s": 0.0, "speech_ratio": 0.0,
                "max_gap_s": 0.0, "min_segment_s": 0.0,
                "peak_dbfs": None,
                "sha256": _segment_hash([])}
    ordered = sorted(levels)
    floor = ordered[max(0, int(0.10 * len(ordered)) - 1)] \
        if len(ordered) > 1 else ordered[0]
    threshold = min(-30.0, max(-55.0, floor + 12.0)) \
        if threshold_db is None else float(threshold_db)
    frame_s = frame / rate
    runs, opened = [], None
    for index, level in enumerate(levels):
        if level >= threshold and opened is None:
            opened = index
        elif level < threshold and opened is not None:
            runs.append([opened * frame_s, index * frame_s])
            opened = None
    if opened is not None:
        runs.append([opened * frame_s, len(levels) * frame_s])
    merged = []
    for run in runs:
        if merged and run[0] - merged[-1][1] < min_silence_s:
            merged[-1][1] = run[1]
        else:
            merged.append(list(run))
    kept = [r for r in merged if r[1] - r[0] >= min_speech_s]
    segments = []
    for index, (start, end) in enumerate(kept):
        low = segments[-1]["end_s"] if segments else 0.0
        high = kept[index + 1][0] \
            if index + 1 < len(kept) else duration
        start = max(low, start - pad_s)
        end = min(high, end + pad_s, duration)
        chunk = data[int(start * rate):int(end * rate)]
        peak = max((abs(x) for x in chunk), default=0.0)
        rms = math.sqrt(sum(x * x for x in chunk) / len(chunk)) \
            if chunk else 0.0
        segments.append({
            "start_s": round(start, 3),
            "end_s": round(end, 3),
            "duration_s": round(end - start, 3),
            "peak_dbfs": _dbfs(peak),
            "rms_dbfs": _dbfs(rms)})
    silences = []
    cursor = 0.0
    for seg in segments:
        if seg["start_s"] > cursor:
            silences.append({
                "start_s": round(cursor, 3),
                "end_s": seg["start_s"],
                "duration_s": round(
                    seg["start_s"] - cursor, 3)})
        cursor = max(cursor, seg["end_s"])
    if duration > cursor:
        silences.append({
            "start_s": round(cursor, 3),
            "end_s": round(duration, 3),
            "duration_s": round(duration - cursor, 3)})
    speech = sum(seg["duration_s"] for seg in segments)
    gaps = [segments[i + 1]["start_s"] - segments[i]["end_s"]
            for i in range(len(segments) - 1)]
    peak_all = max((abs(x) for x in data), default=0.0)
    return {"status": "completed", "sample_rate": rate,
            "duration_s": round(duration, 3),
            "frame_count": len(levels),
            "noise_floor_dbfs": round(floor, 2),
            "threshold_dbfs": round(threshold, 2),
            "segments": segments, "silences": silences,
            "segment_count": len(segments),
            "speech_s": round(speech, 3),
            "speech_ratio": round(speech / duration, 4)
            if duration else 0.0,
            "max_gap_s": round(max(gaps), 3) if gaps else 0.0,
            "min_segment_s": round(min(
                (seg["duration_s"] for seg in segments),
                default=0.0), 3),
            "peak_dbfs": _dbfs(peak_all),
            "sha256": _segment_hash(segments)}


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
        "duration_s", "segment_count", "speech_ratio",
        "max_gap_s", "min_segment_s", "peak_dbfs",
        "noise_floor_dbfs", "threshold_dbfs", "sha256")}
    complete = True
    if not str(film.get("name", "") or "").strip():
        add("vad-film-undeclared", "error",
            "film name not declared", "declare film.name",
            "declared")
        complete = False
    if not str(source.get("audio", "") or "").strip():
        add("vad-source-undeclared", "error",
            "audio source not declared",
            "declare source.audio", "declared")
        complete = False
    count = measured.get("segment_count")
    if not isinstance(count, int) or isinstance(count, bool) \
            or count < MIN_SEGMENTS:
        add("vad-no-segments", "error",
            "only %r speech segments detected" % (count,),
            "segment real speech audio", "segments")
        complete = False
    ratio = measured.get("speech_ratio")
    if not _num(ratio) or ratio < SPEECH_RATIO_MIN:
        add("vad-speech-too-little", "error",
            "speech ratio %r under %.2f"
            % (ratio, SPEECH_RATIO_MIN),
            "mostly silence is not a dua track", "coverage")
    elif ratio > SPEECH_RATIO_MAX:
        add("vad-speech-everything", "error",
            "speech ratio %.3f over %.2f - threshold too low"
            % (ratio, SPEECH_RATIO_MAX),
            "raise the VAD threshold", "coverage")
    elif ratio < SPEECH_RATIO_WARN:
        add("vad-speech-sparse", "warning",
            "speech ratio %.3f is sparse" % ratio,
            "check for missed quiet phrases", "coverage")
    gap = measured.get("max_gap_s")
    if _num(gap) and gap > GAP_WARN_S:
        add("vad-gap-long", "warning",
            "longest silence gap %.2fs" % gap,
            "a long gap may be a missed phrase", "coverage")
    segments = measured.get("segments")
    segments = segments if isinstance(segments, list) else []
    if isinstance(count, int) and not isinstance(count, bool) \
            and count != len(segments):
        add("vad-segment-count-mismatch", "error",
            "segment_count %r but %d segments listed"
            % (count, len(segments)),
            "count the segments actually shipped", "segments")
        complete = False
    duration = measured.get("duration_s")
    prev_end = None
    for seg in segments:
        seg = seg if isinstance(seg, dict) else {}
        start, end = seg.get("start_s"), seg.get("end_s")
        if not _num(start) or not _num(end) or end <= start \
                or start < 0 or (_num(duration)
                                 and end > duration + 0.001):
            add("vad-segment-out-of-bounds", "error",
                "segment %r..%r outside 0..%r"
                % (start, end, duration),
                "segments must sit inside the audio", "bounds")
            break
        if prev_end is not None and start < prev_end:
            add("vad-segments-overlap", "error",
                "segment at %.3fs overlaps previous end %.3fs"
                % (start, prev_end),
                "segments must be ordered, non-overlapping",
                "bounds")
            break
        prev_end = end
    min_seg = measured.get("min_segment_s")
    if _num(min_seg) and segments \
            and min_seg < MIN_SEGMENT_S:
        add("vad-segment-too-short", "error",
            "shortest segment %.3fs (min %.2f)"
            % (min_seg, MIN_SEGMENT_S),
            "clicks are not speech", "bounds")
    peak = measured.get("peak_dbfs")
    if not _num(peak) or peak > PEAK_MAX_DBFS:
        add("vad-peak-clipping", "error",
            "peak %r dBFS clips" % (peak,),
            "normalise before segmenting", "levels")
    floor = measured.get("noise_floor_dbfs")
    if not _num(floor) or floor > FLOOR_MAX_DBFS:
        add("vad-noise-floor-high", "error",
            "noise floor %r dBFS too high to trust VAD"
            % (floor,),
            "denoise or re-record", "levels")
    if _segment_hash(segments) != str(
            measured.get("sha256", "") or ""):
        add("vad-sha-mismatch", "error",
            "sha256 does not pin the segment list",
            "pin the exact segments shipped", "output")
        complete = False
    status = measured.get("status")
    if status not in VAD_STATUSES:
        add("vad-status-unknown", "error",
            "job status %r is not completed/failed" % (status,),
            "report the job status honestly", "output")
        complete = False
    elif status == "failed":
        add("vad-output-failed", "error",
            "the VAD segmentation failed",
            "fix the segmentation before shipping", "output")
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
                "code": "vad-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with no "
                           "reason" % (code,),
                "hint": "accept only with exact code + reason",
                "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "vad-accept-unknown-code",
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
        raise ValueError("vad bundle must be a dict")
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
            "source": {"audio": source.get("audio")},
            "measured": measured, "accepted": accepted}


def vad_plan(bundle):
    """خطط لبوابة كشف النشاط الصوتي.

    ``bundle`` هو {film{name}, source{audio},
    measured: ناتج vad_segment, accepted[]}.
    ``vad_ready`` يحتاج صفر أخطاء واكتمالًا وتحققًا
    (مقاطع حقيقية مرتبة داخل الصوت وهاش مثبّت).
    """
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "vad_gate", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "vad_ready": errors == 0 and complete and verified,
        "complete": complete,
        "vad_verified": verified,
        "facts": facts})
    return normalised


def vad_check(plan):
    """تحقق من قاموس vad_plan؛ النتائج تُشتق من جديد."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "vad_gate":
        raise ValueError("not a vad_plan dict")
    findings, waived, complete, verified, facts = _evaluate(plan)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "vad_ready": errors == 0 and complete and verified,
            "complete": complete,
            "vad_verified": verified,
            "facts": facts,
            "coverage": vad_coverage()}


def vad_report(plan):
    """نتيجة البوابة + عدّ لكل كود لشغل تقسيم واحد."""
    result = vad_check(plan)
    by_code = {}
    for finding in result["findings"]:
        by_code[finding["code"]] = \
            by_code.get(finding["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = vad_text(plan)
    return result


def vad_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = vad_check(plan)
    lines = ["vad_gate: %d error(s), %d warning(s), "
             "vad_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["vad_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for finding in result["findings"]:
        lines.append("[%s] %s"
                     % (finding["code"], finding["message"]))
    return "\n".join(lines)


def vad_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة."""
    pipeline = [
        ("declared", "covered", "الفيلم ومصدر الصوت مُعلنان"),
        ("segments", "covered", "تقسيم VAD بعتبة تكيّفية على إطارات"),
        ("coverage", "covered", "نسبة الكلام وحدود الفجوات"),
        ("bounds", "covered", "مرتبة داخل الصوت وبطول أدنى"),
        ("levels", "covered", "صدق الذروة وأرضية الضوضاء"),
        ("output", "covered", "هاش المقاطع مثبّت"),
        ("cut", "new", "قصّ ffmpeg الفعلي خطوة لاحقة"),
    ]
    return {"total": len(VAD_GUARANTEES),
            "enforced": len(VAD_GUARANTEES),
            "guarantees": [g[0] for g in VAD_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {samples[], sample_rate?, film, source,
    threshold_db?, min_speech_s?, min_silence_s?, pad_s?}
    فيُقسَّم الصوت هنا فعلًا (mode: "segment")؛ بلا قياس
    وبلا عينات تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("vad_gate needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("measured"), dict):
        samples = bundle.get("samples")
        if not isinstance(samples, list) or not samples:
            raise ValueError(
                "vad_gate needs measured, or samples")
        bundle["measured"] = vad_segment(
            samples,
            sample_rate=bundle.get("sample_rate") or 16000,
            frame_ms=bundle.get("frame_ms") or 20,
            threshold_db=bundle.get("threshold_db"),
            min_speech_s=bundle.get("min_speech_s")
            if _num(bundle.get("min_speech_s")) else 0.15,
            min_silence_s=bundle.get("min_silence_s")
            if _num(bundle.get("min_silence_s")) else 0.35,
            pad_s=bundle.get("pad_s")
            if _num(bundle.get("pad_s")) else 0.08)
        mode = "segment"
    report = vad_report(vad_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "segment":
        report["segments"] = bundle["measured"]["segments"]
        report["silences"] = bundle["measured"]["silences"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة كشف النشاط الصوتي: قسّم عينات PCM إلى مقاطع "
        "كلام وفترات صمت بعتبة تكيّفية من أرضية الضوضاء، مع "
        "دمج فجوات قصيرة وإسقاط نقرات وحشو حواف وهاش مثبّت، "
        "واحكم على الإعلان والمقاطع والتغطية والحدود "
        "والمستويات والمخرج — بخلاف فحص أطول صمت في ملف "
        "مُسلَّم، هذه تنتج التقسيم نفسه للقصّ والمزامنة",
        "film{name}, source{audio}, measured? | "
        "samples[] + sample_rate? + threshold_db? + "
        "min_speech_s? + min_silence_s? + pad_s?, accepted?"),
}
