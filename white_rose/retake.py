"""بوابة تجميع أفضل لقطة لكل كلمة (film.retake).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``retake splice`` في القلم الحي (هبطت على main بعد
``e5f290f`` حتى ``90e8439``): إصلاح تعليق صوتي من عدة
لقطات بلا إعادة تسجيل السطر كله — لكل كلمة في النص
تُختار أعلى نسخة ثقة عبر اللقطات، ويُقطع في منتصف
الصمت بين الكلمات لا عبر كلمة، وتُوازَن جهارة كل مقطع
(RMS) نحو وسيط المقاطع بكسب مسقوف، وتُلحم المقاطع
بتلاشٍ متقاطع متساوي القدرة وتُقاس الوصلات. الفكرة
والعتبات مدروسة من مرجع القلم (نموذج retake-vo عنده
نموذج فقط بلا كود منسوخ)؛ الكود هنا من الصفر بمكتبة
قياسية فقط.

الفرق عن القدرات القريبة: ``film.handtime`` يدمج
توقيتات كلمات يدوية/آلية ولا يمس عينات صوت،
و``film.wordcaps`` مستند ترجمة قابل للتحرير، وقياس
الجهارة عند التصدير يضبط مستوى ملف كامل. هذه تختار
وتقطع وتلحم عينات حقيقية وتحكم على الوصلات والثقة
قبل الشحن.

- :func:`retake_splice` حقائق اللحام: مقاطع مختارة
  ووصلات مقيسة وذروة/RMS وهاش PCM وهاش إثبات.
- :func:`retake_wav_bytes` بايتات WAV ‏16-bit mono
  للسطر الملحوم نفسه.
- البوابة ``retake_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source, script, takes,
  sample_rate, crossfade_ms, rendered, status,
  accepted} بست ضمانات: إعلان، تغطية، ثقة، قطع،
  وصلات، ومخرج معاد اشتقاقه بهاش مثبّت. الإعفاءات
  ``accepted`` بكود دقيق + سبب مكتوب؛ التحذير وحده
  يسحب ``retake_verified`` وبالتالي الجاهزية، حتى لو
  أُعفي.

حد صريح: أن يبدو السطر أداءً واحدًا متصلًا يبقى حكمًا
بشريًا؛ البوابة تثبت أن الصوت المشحون هو لحام أفضل
لقطة لكل كلمة بقطع في الصمت ووصلات مقيسة، لا أنه
مقنع تمثيليًا.
"""

import hashlib
import io
import json
import math
import struct
import wave

CAPABILITY = "film.retake"

RETAKE_GUARANTEES = (
    ("declared", "film, source, script, takes declared"),
    ("coverage", "every script word found in some take"),
    ("confidence", "chosen words clear the confidence floor"),
    ("cuts", "cuts snap to pauses, never through a word"),
    ("joins", "crossfaded joins measured, no click/clip"),
    ("output", "output re-derived, sha pinned, done"),
)
RETAKE_STATUSES = ("completed", "failed")
RETAKE_MAX_TAKES = 8
RETAKE_MAX_WORDS = 512
RETAKE_MAX_SAMPLES = 48000 * 120
RETAKE_MIN_WORDS = 3
RETAKE_CONF_FLOOR = 0.50
RETAKE_CONF_WARN = 0.75
RETAKE_JOIN_JUMP_MAX = 0.35
RETAKE_JOIN_JUMP_WARN = 0.18
RETAKE_PEAK_MAX = 0.99
RETAKE_GAIN_MAX = 2.0


def _validated(takes, script):
    """تحقق من اللقطات والنص وطبّعهما.

    أي غموض أو تجاوز ميزانية يُرفض بـ ValueError؛
    الميزانيات ترفض ولا تقتطع أبدًا."""
    if not isinstance(script, list) or not script \
            or len(script) > RETAKE_MAX_WORDS:
        raise ValueError("script must be 1..%d words"
                         % RETAKE_MAX_WORDS)
    words = [str(w).strip() for w in script]
    if any(not w for w in words):
        raise ValueError("script words must be non-empty")
    if not isinstance(takes, list) or not takes \
            or len(takes) > RETAKE_MAX_TAKES:
        raise ValueError("takes must be 1..%d takes"
                         % RETAKE_MAX_TAKES)
    normalised = []
    for i, take in enumerate(takes):
        if not isinstance(take, dict):
            raise ValueError("take %d must be a dict" % i)
        raw_samples = take.get("samples")
        if not isinstance(raw_samples, list) \
                or not raw_samples \
                or len(raw_samples) > RETAKE_MAX_SAMPLES:
            raise ValueError(
                "take %d samples must be 1..%d floats"
                % (i, RETAKE_MAX_SAMPLES))
        samples = []
        for value in raw_samples:
            try:
                number = float(value)
            except (TypeError, ValueError):
                raise ValueError(
                    "take %d sample not a number" % i)
            if not -1.5 <= number <= 1.5:
                raise ValueError(
                    "take %d sample out of range" % i)
            samples.append(number)
        raw_words = take.get("words")
        if not isinstance(raw_words, list) or not raw_words:
            raise ValueError("take %d words required" % i)
        timed = []
        for j, entry in enumerate(raw_words):
            if not isinstance(entry, dict):
                raise ValueError(
                    "take %d word %d must be a dict" % (i, j))
            try:
                start = float(entry["start"])
                end = float(entry["end"])
                conf = float(entry.get("confidence", 1.0))
            except (KeyError, TypeError, ValueError):
                raise ValueError(
                    "take %d word %d timing invalid" % (i, j))
            if start < 0 or end <= start \
                    or not 0 <= conf <= 1:
                raise ValueError(
                    "take %d word %d timing/confidence "
                    "out of range" % (i, j))
            timed.append({
                "word": str(entry.get("word", "")).strip(),
                "start": start, "end": end,
                "confidence": conf})
        timed.sort(key=lambda e: e["start"])
        for earlier, later in zip(timed, timed[1:]):
            if later["start"] < earlier["end"]:
                raise ValueError("take %d words overlap" % i)
        normalised.append({
            "id": str(take.get("id") or "take-%d" % (i + 1)),
            "samples": samples, "words": timed})
    if len({t["id"] for t in normalised}) != len(normalised):
        raise ValueError("take ids must be unique")
    return words, normalised


def _choose(words, takes, sample_rate):
    """أفضل نسخة لكل كلمة + نافذة قطع [cut_start,
    cut_end) بالثواني داخل لقطتها: منتصف الصمت قبل
    الكلمة وبعدها، وحافة 30ms عند طرفي اللقطة."""
    chosen = []
    for word in words:
        best = None
        for take in takes:
            for idx, entry in enumerate(take["words"]):
                if entry["word"] != word:
                    continue
                if best is None \
                        or entry["confidence"] > best[0]:
                    best = (entry["confidence"], take, idx,
                            entry)
        if best is None:
            chosen.append({"word": word, "missing": True})
            continue
        _conf, take, idx, entry = best
        duration = len(take["samples"]) / float(sample_rate)
        if idx > 0:
            cut_start = (take["words"][idx - 1]["end"]
                         + entry["start"]) / 2.0
        else:
            cut_start = max(0.0, entry["start"] - 0.03)
        if idx + 1 < len(take["words"]):
            cut_end = (entry["end"]
                       + take["words"][idx + 1]["start"]) / 2.0
        else:
            cut_end = min(duration, entry["end"] + 0.03)
        chosen.append({
            "word": word, "missing": False,
            "take": take["id"],
            "confidence": round(entry["confidence"], 4),
            "word_start": round(entry["start"], 4),
            "word_end": round(entry["end"], 4),
            "cut_start": round(cut_start, 4),
            "cut_end": round(cut_end, 4)})
    return chosen


def _rms(values):
    if not values:
        return 0.0
    return math.sqrt(sum(v * v for v in values) / len(values))


def _render(takes, script, sample_rate, crossfade_ms):
    """الحم المقاطع المختارة؛ يرجع (حقائق، PCM int16)."""
    words, norm = _validated(takes, script)
    sample_rate = int(sample_rate)
    if not 8000 <= sample_rate <= 48000:
        raise ValueError("sample_rate out of range")
    crossfade_ms = float(crossfade_ms)
    if not 0 <= crossfade_ms <= 100:
        raise ValueError("crossfade_ms out of range")
    chosen = _choose(words, norm, sample_rate)
    missing = [c["word"] for c in chosen if c["missing"]]
    if missing:
        raise ValueError("script words in no take: %s"
                         % ", ".join(missing))
    by_id = {t["id"]: t for t in norm}
    segments = []
    for pick in chosen:
        source = by_id[pick["take"]]["samples"]
        a = max(0, min(int(round(pick["cut_start"]
                                 * sample_rate)),
                       len(source)))
        b = max(a + 1, min(int(round(pick["cut_end"]
                                     * sample_rate)),
                           len(source)))
        piece = list(source[a:b])
        segments.append({"meta": pick, "samples": piece,
                         "rms": _rms(piece)})
    voiced = sorted(s["rms"] for s in segments if s["rms"] > 0)
    target_rms = voiced[len(voiced) // 2] if voiced else 0.0
    fade = int(round(crossfade_ms * sample_rate / 1000.0))
    out = []
    joins = []
    for i, segment in enumerate(segments):
        gain = 1.0
        if target_rms > 0 and segment["rms"] > 0:
            gain = min(RETAKE_GAIN_MAX,
                       max(1.0 / RETAKE_GAIN_MAX,
                           target_rms / segment["rms"]))
        segment["gain"] = round(gain, 4)
        scaled = [v * gain for v in segment["samples"]]
        if i == 0 or fade == 0 or not out:
            if out:
                joins.append({
                    "after_word":
                        segments[i - 1]["meta"]["word"],
                    "before_word": segment["meta"]["word"],
                    "at_s": round(len(out) / sample_rate, 4),
                    "jump": round(abs(scaled[0] - out[-1]), 4),
                    "crossfade_ms": 0.0})
            out.extend(scaled)
            continue
        overlap = min(fade, len(out), len(scaled))
        start = len(out) - overlap
        for k in range(overlap):
            t = (k + 1) / (overlap + 1)
            out[start + k] = (
                out[start + k] * math.cos(t * math.pi / 2)
                + scaled[k] * math.sin(t * math.pi / 2))
        joins.append({
            "after_word": segments[i - 1]["meta"]["word"],
            "before_word": segment["meta"]["word"],
            "at_s": round(start / sample_rate, 4),
            "jump": round(max(
                (abs(out[j] - out[j - 1])
                 for j in range(max(1, start),
                                min(len(out),
                                    start + overlap))),
                default=0.0), 4),
            "crossfade_ms": round(
                overlap * 1000.0 / sample_rate, 3)})
        out.extend(scaled[overlap:])
    peak = max((abs(v) for v in out), default=0.0)
    pcm = b"".join(struct.pack(
        "<h", int(max(-1.0, min(1.0, v)) * 32767))
        for v in out)
    facts = {
        "sample_rate": sample_rate,
        "crossfade_ms": crossfade_ms,
        "words": len(words),
        "takes_used": sorted({c["take"] for c in chosen}),
        "segments": [dict(s["meta"], gain=s["gain"],
                          rms=round(s["rms"], 4))
                     for s in segments],
        "joins": joins,
        "duration_s": round(len(out) / sample_rate, 4),
        "samples": len(out),
        "peak": round(peak, 4),
        "rms": round(_rms(out), 4),
        "clipped_samples": sum(
            1 for v in out if abs(v) > RETAKE_PEAK_MAX),
        "min_confidence": min(c["confidence"] for c in chosen),
        "max_join_jump": max((j["jump"] for j in joins),
                             default=0.0),
        "pcm_sha256": hashlib.sha256(pcm).hexdigest(),
        "status": "completed"}
    canon = {"script": words,
             "segments": facts["segments"],
             "pcm_sha256": facts["pcm_sha256"],
             "sample_rate": sample_rate,
             "crossfade_ms": crossfade_ms}
    facts["sha256"] = hashlib.sha256(json.dumps(
        canon, ensure_ascii=False,
        sort_keys=True).encode("utf-8")).hexdigest()
    return facts, pcm


def retake_splice(takes, script, sample_rate=16000,
                  crossfade_ms=12.0):
    """الحم أفضل لقطة لكل كلمة في سطر واحد: قطع في
    منتصف الصمت، موازنة جهارة RMS (كسب مسقوف x2)،
    تلاشٍ متقاطع متساوي القدرة، وصلات مقيسة. حقائق
    فقط؛ الصوت نفسه في :func:`retake_wav_bytes`.
    يرفع ValueError لو كلمة ليست في أي لقطة أو
    المدخل غير صالح."""
    facts, _pcm = _render(takes, script, sample_rate,
                          crossfade_ms)
    return facts


def retake_wav_bytes(takes, script, sample_rate=16000,
                     crossfade_ms=12.0):
    """بايتات WAV ‏16-bit mono للسطر الملحوم؛ PCM
    الخاص بها يهاش إلى ``retake_splice(...)``
    ‏["pcm_sha256"]."""
    facts, pcm = _render(takes, script, sample_rate,
                         crossfade_ms)
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(facts["sample_rate"])
        wav.writeframes(pcm)
    return buffer.getvalue()


def _raw_findings(bundle):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code,
                         "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    film = bundle.get("film") \
        if isinstance(bundle, dict) else {}
    film = film if isinstance(film, dict) else {}
    source = bundle.get("source") \
        if isinstance(bundle, dict) else None
    script = bundle.get("script") \
        if isinstance(bundle, dict) else None
    takes = bundle.get("takes") \
        if isinstance(bundle, dict) else None
    rendered = bundle.get("rendered") \
        if isinstance(bundle, dict) else {}
    rendered = rendered if isinstance(rendered, dict) else {}
    sample_rate = bundle.get("sample_rate", 16000) \
        if isinstance(bundle, dict) else 16000
    crossfade_ms = bundle.get("crossfade_ms", 12.0) \
        if isinstance(bundle, dict) else 12.0
    complete = True
    facts = {"words": len(script)
             if isinstance(script, list) else 0,
             "takes_used": rendered.get("takes_used"),
             "duration_s": rendered.get("duration_s"),
             "peak": rendered.get("peak"),
             "max_join_jump": rendered.get("max_join_jump"),
             "min_confidence": rendered.get("min_confidence"),
             "sha256": rendered.get("sha256")}
    if not str(film.get("name", "") or "").strip():
        add("retake-film-undeclared", "error",
            "film not declared", "declare film.name",
            "declared")
        complete = False
    label = source.get("label") or source.get("name") \
        if isinstance(source, dict) else source
    if not str(label or "").strip():
        add("retake-source-undeclared", "error",
            "takes source not declared",
            "declare source (takes origin + date)", "declared")
        complete = False
    if not script:
        add("retake-script-undeclared", "error",
            "no script declared",
            "declare script words in order", "declared")
        complete = False
    elif len(script) < RETAKE_MIN_WORDS:
        add("retake-too-few-words", "error",
            "only %d script word(s); not a line yet"
            % len(script),
            "declare at least %d words" % RETAKE_MIN_WORDS,
            "coverage")
    if not takes:
        add("retake-takes-undeclared", "error",
            "no takes declared",
            "declare takes with samples + word timings",
            "declared")
        complete = False
    if script and takes:
        try:
            proof = retake_splice(takes, script, sample_rate,
                                  crossfade_ms)
        except (ValueError, TypeError) as exc:
            proof = None
            add("retake-invalid-input", "error",
                "takes/script invalid or a word is in no "
                "take: %s" % exc,
                "fix takes/script inside budgets", "coverage")
            complete = False
        if proof is not None:
            if rendered.get("sha256") != proof["sha256"] \
                    or rendered.get("pcm_sha256") \
                    != proof["pcm_sha256"]:
                add("retake-rendered-mismatch", "error",
                    "shipped audio is not the re-derived "
                    "best-take splice",
                    "ship retake_splice(...) verbatim",
                    "output")
                complete = False
            if proof["min_confidence"] < RETAKE_CONF_FLOOR:
                add("retake-confidence-low", "error",
                    "a chosen word is only %.2f confident; "
                    "re-voice it" % proof["min_confidence"],
                    "every word >= %.2f" % RETAKE_CONF_FLOOR,
                    "confidence")
            elif proof["min_confidence"] < RETAKE_CONF_WARN:
                add("retake-confidence-thin", "warning",
                    "weakest chosen word %.2f confident"
                    % proof["min_confidence"],
                    "prefer takes >= %.2f" % RETAKE_CONF_WARN,
                    "confidence")
            if proof["peak"] > RETAKE_PEAK_MAX:
                add("retake-clipping", "error",
                    "spliced peak %.3f clips (%d samples)"
                    % (proof["peak"],
                       proof["clipped_samples"]),
                    "lower take levels before splicing",
                    "joins")
            if proof["max_join_jump"] > RETAKE_JOIN_JUMP_MAX:
                add("retake-join-click", "error",
                    "join jump %.3f will click"
                    % proof["max_join_jump"],
                    "widen crossfade or cut deeper in pause",
                    "joins")
            elif proof["max_join_jump"] \
                    > RETAKE_JOIN_JUMP_WARN:
                add("retake-join-audible", "warning",
                    "join jump %.3f may be audible"
                    % proof["max_join_jump"],
                    "widen crossfade", "joins")
            if len(proof["takes_used"]) == 1 and len(takes) > 1:
                add("retake-single-take", "warning",
                    "every word came from one take; the "
                    "other takes bought nothing",
                    "check confidences are honest", "coverage")
    statuses = []
    for status in (bundle.get("status")
                   if isinstance(bundle, dict) else None,
                   rendered.get("status")):
        if status is not None and status not in statuses:
            statuses.append(status)
    if not statuses:
        statuses = [None]
    for status in statuses:
        if status not in RETAKE_STATUSES:
            add("retake-status-unknown", "error",
                "job status %r is not completed/failed"
                % (status,),
                "report the job status honestly", "output")
            complete = False
        elif status == "failed":
            add("retake-output-failed", "error",
                "the retake splice job failed",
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
                "code": "retake-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with "
                           "no reason" % (code,),
                "hint": "accept only with exact code + "
                        "reason",
                "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "retake-accept-unknown-code",
                "severity": "error",
                "message": "accepted code %r matches no "
                           "finding" % (code,),
                "hint": "accept only a finding actually "
                        "raised",
                "guarantee": "accepted"})
        elif code not in waived:
            waived.append(code)
    final = [f for f in raw if f["code"] not in waived]
    return final + extra, waived


def _evaluate(bundle):
    raw, complete, verified, facts = _raw_findings(bundle)
    accepted = bundle.get("accepted") \
        if isinstance(bundle, dict) else []
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(bundle):
    if not isinstance(bundle, dict):
        raise ValueError("retake bundle must be a dict")
    film = bundle.get("film") \
        if isinstance(bundle.get("film"), dict) else {}
    rendered = dict(bundle.get("rendered") or {})
    accepted = []
    for entry in bundle.get("accepted", []) or []:
        entry = entry if isinstance(entry, dict) else {}
        accepted.append({"code": entry.get("code"),
                         "reason": entry.get("reason")})
    return {"film": {"name": film.get("name")},
            "source": bundle.get("source"),
            "script": bundle.get("script"),
            "takes": bundle.get("takes"),
            "sample_rate": bundle.get("sample_rate", 16000),
            "crossfade_ms": bundle.get("crossfade_ms", 12.0),
            "rendered": rendered,
            "status": bundle.get("status",
                                 rendered.get("status")),
            "accepted": accepted}


def retake_plan(bundle):
    """خطّط بوابة retake. ``bundle`` هو ``{"film":
    {name}, "source": <label>, "script": [words],
    "takes": [{id, samples, words[{word, start, end,
    confidence}]}], "sample_rate", "crossfade_ms",
    "rendered": <مخرج retake_splice>, "status",
    "accepted": [...]}``. الجاهزية تحتاج صفر أخطاء
    واكتمالًا وتحققًا (لحام ووصلات وهاش معاد
    اشتقاقها)."""
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "retake", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "retake_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "retake_verified": verified,
        "facts": facts})
    return normalised


def retake_check(plan):
    """تحقق من قاموس :func:`retake_plan`؛ النتائج يعاد
    اشتقاقها ولا تُؤخذ من الخطة أبدًا."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "retake":
        raise ValueError("not a retake_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "retake_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "retake_verified": verified,
            "facts": facts,
            "coverage": retake_coverage()}


def retake_report(plan):
    """نتيجة البوابة + عدّ لكل كود لتشكيل واحد."""
    result = retake_check(plan)
    by_code = {}
    for finding in result["findings"]:
        by_code[finding["code"]] = \
            by_code.get(finding["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = retake_text(plan)
    return result


def retake_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = retake_check(plan)
    lines = ["retake: %d error(s), %d warning(s), "
             "retake_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["retake_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for finding in result["findings"]:
        lines.append("[%s] %s"
                     % (finding["code"], finding["message"]))
    return "\n".join(lines)


def retake_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج
    صريحة: retake_splice/wav_bytes يختاران ويقطعان
    ويوازنان ويلحمان العينات الحقيقية؛ أن يبدو السطر
    أداءً واحدًا يبقى عملًا بشريًا."""
    pipeline = [
        ("declared", "covered",
         "film, source, script, takes"),
        ("coverage", "covered",
         "every script word in some take"),
        ("confidence", "covered",
         "best take per word, floor gated"),
        ("cuts", "covered",
         "pause-midpoint cuts, RMS match"),
        ("joins", "covered",
         "equal-power crossfade, jump/clip"),
        ("output", "covered", "output re-derived, sha"),
    ]
    return {"total": len(RETAKE_GUARANTEES),
            "enforced": len(RETAKE_GUARANTEES),
            "guarantees": [g[0] for g in RETAKE_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {script, takes, sample_rate?,
    crossfade_ms?, film, source} فيُبنى اللحام هنا
    (mode: "measure")؛ بلا مخرج وبلا لقطات تُحكم
    الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("retake needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("takes") or not bundle.get("script"):
            raise ValueError(
                "retake needs rendered, or script + takes")
        bundle["rendered"] = retake_splice(
            bundle["takes"], bundle["script"],
            bundle.get("sample_rate", 16000),
            bundle.get("crossfade_ms", 12.0))
        bundle.setdefault("status",
                          bundle["rendered"]["status"])
        mode = "measure"
    report = retake_report(retake_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة تجميع أفضل لقطة لكل كلمة: لكل كلمة في "
        "النص تُختار أعلى نسخة ثقة عبر اللقطات، ويُقطع "
        "في منتصف الصمت لا عبر كلمة، وتُوازَن جهارة "
        "المقاطع RMS بكسب مسقوف وتُلحم بتلاشٍ متقاطع "
        "متساوي القدرة مع قياس الوصلات والذروة وهاش "
        "مثبّت — بخلاف دمج التوقيتات، هذه تلحم عينات "
        "حقيقية وتحكم عليها قبل الشحن",
        "film{name}, source, script[words], "
        "takes[{id?,samples,words[{word,start,end,"
        "confidence?}]}], sample_rate?, crossfade_ms?, "
        "rendered? | script + takes, accepted?"),
}
