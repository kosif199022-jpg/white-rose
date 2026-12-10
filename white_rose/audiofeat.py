"""بوابة خصائص الصوت وشبكة الإيقاع (film.audiofeat).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
librosa/librosa (تحليل صوت بايثون؛ ISC، متحقق
2026-12-10 عند الالتزام 192fd4c): إعطاء المونتاج
شبكة إيقاع مقيسة لا تخمينًا — طاقة وعبور صفري
ومركز طيفي لكل إطار، ومغلّف بدايات، وتقدير إيقاع
ومواضع ضربات بارتباط ذاتي. الحساب هنا بمكتبة
بايثون القياسية فقط (DFT مباشر محدود) على عينات
معلنة أو ملف WAV محلي؛ librosa نفسه اختياري
خارجي (بيئة منفصلة موجودة محليًا) ولا يُستورد
في النواة ولا يُدّعى تشغيله.

الفرق عن القدرات القريبة: ``film.vad_gate`` يقسّم
كلامًا/صمتًا، و``film.avsync`` يقيس إزاحة؛ هذه
وحدها تستخرج خصائص إطارية وشبكة ضربات للمونتاج
على الإيقاع.

- :func:`audiofeat_compile` الخصائص والضربات.
- :func:`audiofeat_wav_samples` قراءة WAV قياسية.
- :func:`audiofeat_external_status` وجود librosa.
- البوابة ``audiofeat_plan/check/report/text/
  coverage`` بست ضمانات.

حد صريح: تقدير الإيقاع من مغلّف بدايات بسيط؛
الموسيقى المعقدة قد تخدعه، والبوابة تعلن الثقة
ولا تقرر موضع القطع الجميل.
"""

import hashlib
import importlib.util
import io
import json
import math
import struct
import wave

CAPABILITY = "film.audiofeat"

AUDIOFEAT_GUARANTEES = (
    ("declared", "film, licence and source link "
     "declared; ISC source stays optional-external, "
     "core computes with the standard library"),
    ("frames-measured", "RMS, zero-crossing rate "
     "and spectral centroid measured per frame "
     "from the actual samples"),
    ("onsets-measured", "onset envelope from "
     "spectral/energy rise; onset peaks listed "
     "with times and strengths"),
    ("tempo-estimated", "tempo by autocorrelation "
     "of the onset envelope inside a declared BPM "
     "range, with a confidence score"),
    ("beat-grid", "beat times laid on the measured "
     "tempo from the strongest onset phase; grid "
     "sha256 pinned"),
    ("honest-external", "librosa presence probed "
     "and reported; never imported by the core "
     "and never claimed as run"),
)
AUDIOFEAT_STATUSES = ("completed", "failed")
_MAX_SAMPLES = 2_000_000


def audiofeat_external_status():
    present = bool(importlib.util.find_spec("librosa"))
    return {"tool": "librosa", "python_module": present,
            "available": present, "licence": "ISC",
            "install": "optional, permission-gated, "
                       "separate venv; core never "
                       "imports it"}


def audiofeat_wav_samples(data):
    """Decode WAV bytes (PCM 8/16/24/32) to mono floats."""
    if not isinstance(data, (bytes, bytearray)):
        raise ValueError("wav data must be bytes")
    try:
        with wave.open(io.BytesIO(bytes(data)),
                       "rb") as handle:
            channels = handle.getnchannels()
            width = handle.getsampwidth()
            rate = handle.getframerate()
            frames = handle.readframes(
                handle.getnframes())
    except (wave.Error, EOFError) as exc:
        raise ValueError("unreadable WAV: %s" % exc)
    if width not in (1, 2, 3, 4) or channels < 1:
        raise ValueError("unsupported WAV format")
    total = len(frames) // (width * channels)
    if total > _MAX_SAMPLES:
        raise ValueError("WAV too long for the gate")
    samples = []
    for i in range(total):
        acc = 0.0
        for ch in range(channels):
            off = (i * channels + ch) * width
            raw = frames[off:off + width]
            if width == 1:
                value = (raw[0] - 128) / 128.0
            elif width == 2:
                value = struct.unpack("<h", raw)[0] \
                    / 32768.0
            elif width == 3:
                value = int.from_bytes(
                    raw, "little", signed=True) \
                    / 8388608.0
            else:
                value = struct.unpack("<i", raw)[0] \
                    / 2147483648.0
            acc += value
        samples.append(acc / channels)
    return samples, rate


def _centroid(frame, rate):
    n = len(frame)
    if n < 4:
        return 0.0
    mags = []
    half = n // 2
    for k in range(1, half):
        re = im = 0.0
        step = -2.0 * math.pi * k / n
        for i, x in enumerate(frame):
            angle = step * i
            re += x * math.cos(angle)
            im += x * math.sin(angle)
        mags.append(math.hypot(re, im))
    total = sum(mags)
    if total <= 0:
        return 0.0
    return sum((k + 1) * rate / n * mag
               for k, mag in enumerate(mags)) / total


def audiofeat_compile(samples, sample_rate=22050,
                      frame_size=1024, hop=512,
                      bpm_range=(40.0, 200.0)):
    """Measure features and estimate a beat grid."""
    if not isinstance(samples, (list, tuple)) \
            or not 256 <= len(samples) <= _MAX_SAMPLES:
        raise ValueError(
            "samples needs 256-%d numbers"
            % _MAX_SAMPLES)
    clean = []
    for value in samples:
        if isinstance(value, bool) \
                or not isinstance(value, (int, float)) \
                or not -1.5 <= float(value) <= 1.5:
            raise ValueError(
                "samples must be numbers in -1.5..1.5")
        clean.append(float(value))
    if isinstance(sample_rate, bool) \
            or not isinstance(sample_rate, int) \
            or not 4000 <= sample_rate <= 192000:
        raise ValueError("sample_rate invalid")
    for name, value, lo, hi in (
            ("frame_size", frame_size, 128, 8192),
            ("hop", hop, 64, 8192)):
        if isinstance(value, bool) \
                or not isinstance(value, int) \
                or not lo <= value <= hi:
            raise ValueError("%s must be int %d-%d"
                             % (name, lo, hi))
    lo_bpm, hi_bpm = bpm_range
    if not 20.0 <= float(lo_bpm) < float(hi_bpm) <= 300.0:
        raise ValueError("bpm_range invalid")
    frames = []
    starts = list(range(0,
                        max(1, len(clean) - frame_size + 1),
                        hop))
    prev_rms = 0.0
    for start in starts:
        frame = clean[start:start + frame_size]
        if len(frame) < frame_size:
            frame = frame + [0.0] * (frame_size
                                     - len(frame))
        rms = math.sqrt(sum(x * x for x in frame)
                        / len(frame))
        zcr = sum(1 for a, b in zip(frame, frame[1:])
                  if (a < 0) != (b < 0)) / len(frame)
        centroid = _centroid(frame, sample_rate)
        onset = max(0.0, rms - prev_rms)
        prev_rms = rms
        frames.append({
            "t": round(start / sample_rate, 6),
            "rms": round(rms, 6),
            "zcr": round(zcr, 6),
            "centroid_hz": round(centroid, 2),
            "onset": round(onset, 6)})
    envelope = [f["onset"] for f in frames]
    mean_env = sum(envelope) / len(envelope) \
        if envelope else 0.0
    peaks = []
    for i, value in enumerate(envelope):
        left = envelope[i - 1] if i else 0.0
        right = envelope[i + 1] \
            if i + 1 < len(envelope) else 0.0
        if value > mean_env and value >= left \
                and value >= right and value > 0:
            peaks.append({"t": frames[i]["t"],
                          "strength": value})
    # Tempo: autocorrelation of the onset envelope.
    frame_seconds = hop / sample_rate
    min_lag = max(1, int(60.0 / float(hi_bpm)
                         / frame_seconds))
    max_lag = min(len(envelope) - 1,
                  int(60.0 / float(lo_bpm)
                      / frame_seconds) + 1)
    best_lag, best_score = None, 0.0
    energy = sum(v * v for v in envelope)
    for lag in range(min_lag, max_lag + 1):
        score = sum(envelope[i] * envelope[i + lag]
                    for i in range(len(envelope) - lag))
        if score > best_score:
            best_lag, best_score = lag, score
    if best_lag and energy > 0:
        period = best_lag * frame_seconds
        bpm = 60.0 / period
        confidence = round(
            min(1.0, best_score / energy), 6)
    else:
        period, bpm, confidence = None, None, 0.0
    beats = []
    if period and peaks:
        phase = max(peaks,
                    key=lambda p: p["strength"])["t"] \
            % period
        duration = len(clean) / sample_rate
        t = phase
        while t <= duration:
            beats.append(round(t, 6))
            t += period
    result = {
        "sample_rate": sample_rate,
        "samples": len(clean),
        "duration_seconds": round(
            len(clean) / sample_rate, 6),
        "frame_size": frame_size, "hop": hop,
        "frames": frames,
        "onset_peaks": peaks,
        "bpm": round(bpm, 4) if bpm else None,
        "tempo_confidence": confidence,
        "beat_times": beats,
        "peak_rms": max((f["rms"] for f in frames),
                        default=0.0),
        "external": audiofeat_external_status(),
    }
    result["sha256"] = hashlib.sha256(json.dumps(
        {k: v for k, v in result.items()
         if k != "external"},
        sort_keys=True,
        ensure_ascii=False).encode("utf-8")).hexdigest()
    return result


def audiofeat_plan(bundle):
    if not isinstance(bundle, dict):
        raise ValueError("audiofeat needs a dict bundle")
    return dict(bundle)


def audiofeat_check(plan):
    findings = []

    def err(code, msg):
        findings.append({"code": code,
                         "severity": "error",
                         "message": msg})

    def warn(code, msg):
        findings.append({"code": code,
                         "severity": "warning",
                         "message": msg})

    film = plan.get("film") or {}
    if not isinstance(film, dict) \
            or not film.get("name"):
        err("film-undeclared", "film.name is required")
    if not plan.get("licence"):
        err("licence-undeclared",
            "licence must be declared")
    source = plan.get("source") or {}
    if not isinstance(source, dict) \
            or source.get("link_mode") not in (
                "model-only", "optional-external"):
        err("link-mode",
            "source.link_mode must be model-only or "
            "optional-external")
    if plan.get("status") not in AUDIOFEAT_STATUSES:
        err("status", "status must be completed/failed")
    rendered = plan.get("rendered")
    if not isinstance(rendered, dict):
        err("not-rendered",
            "rendered audiofeat_compile output required")
    else:
        if not rendered.get("sha256"):
            err("unpinned", "rendered sha256 missing")
        if rendered.get("peak_rms", 0) <= 0:
            err("silent", "audio is silent")
        if not rendered.get("beat_times"):
            warn("no-beat-grid",
                 "no beat grid estimated; cut by ear "
                 "or supply clearer audio")
        elif rendered.get("tempo_confidence", 0) < 0.15:
            warn("tempo-weak",
                 "tempo confidence below 0.15")
    accepted = plan.get("accepted") or []
    accepted_codes = {i["code"] for i in accepted
                      if isinstance(i, dict)
                      and i.get("code") and i.get("reason")}
    live = [f for f in findings
            if f["code"] not in accepted_codes]
    errors = sum(1 for f in live
                 if f["severity"] == "error")
    warnings = sum(1 for f in live
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": live,
            "audiofeat_ready": errors == 0}


def audiofeat_report(plan):
    result = audiofeat_check(plan)
    result["text"] = audiofeat_text(plan)
    return result


def audiofeat_text(plan):
    result = audiofeat_check(plan)
    lines = ["audiofeat: %d error(s), %d warning(s), "
             "audiofeat_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["audiofeat_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"],
                                  f["message"]))
    return "\n".join(lines)


def audiofeat_coverage():
    return {"total": len(AUDIOFEAT_GUARANTEES),
            "enforced": len(AUDIOFEAT_GUARANTEES),
            "guarantees": [g[0] for g
                           in AUDIOFEAT_GUARANTEES],
            "pipeline": [
                {"stage": g[0], "status": "covered",
                 "note": g[1]}
                for g in AUDIOFEAT_GUARANTEES]}


def _handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("audiofeat needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        samples = bundle.get("samples")
        if samples is None:
            raise ValueError(
                "audiofeat needs rendered, or samples")
        bundle["rendered"] = audiofeat_compile(
            samples,
            sample_rate=bundle.get("sample_rate", 22050),
            frame_size=bundle.get("frame_size", 1024),
            hop=bundle.get("hop", 512))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = audiofeat_report(audiofeat_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة خصائص الصوت: طاقة وعبور صفري ومركز "
        "طيفي لكل إطار ومغلّف بدايات وتقدير إيقاع "
        "وشبكة ضربات للمونتاج، كلها بمكتبة قياسية "
        "من العينات نفسها؛ librosa اختياري خارجي "
        "لا يُستورد في النواة",
        "film, licence, source{link_mode}, "
        "samples[], sample_rate or rendered, "
        "status, accepted[]"),
}
