"""خريطة الإيقاع: BPM + شبكة ضربات + خريطة توقيت القصة.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذج
القلم الحي (``beat_sync.py`` — دروس librosa عن غلاف الـ onset
وتمييز الإيقاع بالارتباط الذاتي وتتبع الضربات بطريقة Ellis،
ونموذج AMV بأربع منحنيات): الفكرة العامة — غلاف طاقة
للبدايات، تقدير الـ tempo من أول قمّة بارزة في الارتباط
الذاتي، شبكة ضربات مثبتة على أقرب بداية، وتوزيع مشاهد
القصة وكلماتها على الضربات.

التنفيذ هنا من الصفر، بكود الوردة وحدها: لا numpy ولا
scipy ولا librosa ولا نسخ حرفي. غلاف الطاقة RMS بإطارات
قصيرة بدل flux الطيف (لا FFT في المكتبة القياسية)،
والارتباط الذاتي بحلقات Python على إطارات 16 مللي
ثانية، وفك الصوت عبر ffmpeg فقط. لا شبكة، لا خدمات
مدفوعة، لا GPU.

ما يضيفه فوق ``audio_pulse`` الموجود أصلًا: ذاك يكشف
نبض طاقة بلا BPM؛ هنا تقدير BPM وشبكة ضربات منتظمة
وخريطة توقيت تربط كل ضربة بمشهدها وكلماتها.
"""

import math
import struct
import subprocess
import wave
from array import array

RATE = 16000          # معدّل فك الصوت الداخلي
HOP = 256             # خطوة الإطار بالعيّنات (16 مللي ثانية)
WINDOW = 512          # طول نافذة RMS بالعيّنات (32 مللي ثانية)
MIN_BPM = 40.0
MAX_BPM = 240.0
DEFAULT_BPM = 120.0
MIN_ONSET_DISTANCE_S = 0.08   # أقل فصل بين بدايتين
ONSET_HEIGHT_RATIO = 0.25     # قمّة البداية ≥ 25٪ من أعلى قمّة
BEAT_SNAP_S = 0.4             # تثبيت الضربة: أقرب بداية في 40٪ من الدورة
WORD_OFF_BEAT_S = 0.08        # الكلمة أبعد من 80 مللي ثانية عن ضربتها
GRID_TOLERANCE = 0.20         # فجوة الشبكة تتجاوز 20٪ من الدورة = غير منتظمة
BEATS_PER_BAR = 4
_FFMPEG_TIMEOUT_S = 60


def _run(cmd, timeout):
    try:
        done = subprocess.run(cmd, capture_output=True, timeout=timeout)
    except FileNotFoundError as exc:
        raise ValueError("beat_map: %s is not on PATH" % cmd[0]) from exc
    except subprocess.TimeoutExpired as exc:
        raise ValueError("beat_map: %s timed out" % cmd[0]) from exc
    return done


def decode_mono(path, rate=RATE):
    """فك ملف صوتي إلى عيّنات float أحادية في [-1, 1] عبر ffmpeg."""
    done = _run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(path),
                 "-vn", "-sn", "-dn", "-ac", "1", "-ar", str(rate),
                 "-f", "s16le", "-"], _FFMPEG_TIMEOUT_S)
    if done.returncode != 0:
        raise ValueError("beat_map: ffmpeg failed on %s: %s"
                         % (path, done.stderr.decode("utf-8", "replace")
                            .strip()[:200]))
    samples = array("h")
    samples.frombytes(done.stdout)
    if not samples:
        raise ValueError("beat_map: no decodable audio samples in %s"
                         % path)
    return [n / 32768.0 for n in samples], int(rate)


def write_click_wav(path, bpm=120.0, seconds=8.0, sr=RATE,
                    first_beat=0.5, click_hz=1000.0, click_ms=40):
    """ولّد ملف WAV بنقرات منتظمة (أرضية اختبار معلومة مسبقًا).

    يعيد قائمة أزمنة النقرات الحقيقية. النقرة جيب بنافذة
    جيبية قصيرة، فلا يبقى لها ذيل يربك كشف البدايات.
    """
    if float(bpm) <= 0:
        raise ValueError("beat_map: bpm must be positive")
    if float(seconds) <= 0:
        raise ValueError("beat_map: seconds must be positive")
    n = int(float(seconds) * sr)
    y = [0.0] * n
    period = 60.0 / float(bpm)
    click_len = max(1, int(click_ms / 1000.0 * sr))
    times = []
    t = float(first_beat)
    while t < float(seconds) - 0.05:
        start = int(t * sr)
        for i in range(click_len):
            env = 0.5 - 0.5 * math.cos(2.0 * math.pi * i / click_len)
            y[start + i] += (math.sin(2.0 * math.pi * click_hz * i / sr)
                             * env)
        times.append(round(t, 4))
        t += period
    frames = b"".join(struct.pack("<h", max(-32767, min(32767,
                       int(round(v * 32767))))) for v in y)
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(int(sr))
        out.writeframes(frames)
    return times


def _rms_envelope(samples, sr, hop=HOP, window=WINDOW):
    """طاقة RMS لكل إطار: جذر متوسط مربعات نافذة 32 مللي ثانية."""
    env = []
    n = len(samples)
    for start in range(0, n - window + 1, hop):
        seg = samples[start:start + window]
        env.append(math.sqrt(sum(v * v for v in seg) / len(seg)))
    if not env:
        env.append(math.sqrt(sum(v * v for v in samples) / n) if n else 0.0)
    return env


def _onset_flux(env):
    """غلاف البدايات: الزيادة الموجبة بين إطارين متتاليين فقط."""
    return [max(0.0, env[i] - env[i - 1]) for i in range(len(env))]


def detect_onsets(flux, sr, hop=HOP, min_distance_s=MIN_ONSET_DISTANCE_S,
                  height_ratio=ONSET_HEIGHT_RATIO):
    """قمم غلاف البدايات → أزمنة بالثواني.

    قمّة محلية مرتفعة بما يكفي عن أعلى قمّة، ومفصولة زمنيًا
    عن سابقتها. زمن الإطار بدايته، فالبداية تُقاس عند أول
    إطار ترتفع فيه الطاقة لا في منتصف النافذة.
    """
    if not flux:
        return []
    top = max(flux)
    if top <= 0:
        return []
    threshold = top * height_ratio
    min_dist = max(1, int(min_distance_s * sr / hop))
    out = []
    for i, value in enumerate(flux):
        if value < threshold:
            continue
        if i > 0 and value < flux[i - 1]:
            continue
        if i + 1 < len(flux) and value < flux[i + 1]:
            continue
        if out and i - out[-1] < min_dist:
            if value > flux[out[-1]]:
                out[-1] = i
            continue
        out.append(i)
    hop_s = hop / sr
    return [round(i * hop_s, 4) for i in out]


def _autocorr(env):
    """ارتباط ذاتي مطبَّع لغلاف منزوع المتوسط (حلقات خالصة)."""
    n = len(env)
    mean = sum(env) / n
    centred = [v - mean for v in env]
    base = sum(v * v for v in centred)
    if base <= 0:
        return []
    corr = []
    for lag in range(n):
        total = 0.0
        for i in range(n - lag):
            total += centred[i] * centred[i + lag]
        corr.append(total / base)
    return corr


def estimate_bpm(flux, sr, hop=HOP, min_bpm=MIN_BPM, max_bpm=MAX_BPM):
    """قدّر الـ tempo من أول قمّة بارزة في الارتباط الذاتي للغلاف.

    الدورة في نطاق [60/max_bpm, 60/min_bpm]؛ أول قمّة بارزة
    (≥ 60٪ من أعلى قمّة في النطاق) هي دورة النبضة لا أعلى
    قمّة مطلقًا، لأن مضاعفات الدورة (2×، 3×) أعلى أحيانًا.
    استيفاء قطعي مكافئ حول القمّة يصحّح موقعها إلى ما بين
    إطارين، فالدورة 0.5 ث ليست مضاعفًا صحيحًا لخطوة الإطار.
    يعيد (bpm, period_seconds).
    """
    if len(flux) < 8 or max(flux) <= 0:
        return DEFAULT_BPM, round(60.0 / DEFAULT_BPM, 4)
    corr = _autocorr(flux)
    if not corr:
        return DEFAULT_BPM, round(60.0 / DEFAULT_BPM, 4)
    hop_s = hop / sr
    min_lag = max(1, int((60.0 / max_bpm) / hop_s))
    max_lag = min(int((60.0 / min_bpm) / hop_s), len(corr) - 1)
    if max_lag <= min_lag:
        return DEFAULT_BPM, round(60.0 / DEFAULT_BPM, 4)
    seg = corr[min_lag:max_lag + 1]
    peaks = [i for i in range(len(seg))
             if seg[i] > 0
             and (i == 0 or seg[i] >= seg[i - 1])
             and (i + 1 >= len(seg) or seg[i] >= seg[i + 1])]
    if not peaks:
        lag = min_lag + seg.index(max(seg))
    else:
        best = max(seg[p] for p in peaks)
        first = next(p for p in peaks if seg[p] >= 0.6 * best)
        lag = min_lag + first
    if 0 < lag < len(corr) - 1:
        a, b, c = corr[lag - 1], corr[lag], corr[lag + 1]
        denom = a - 2.0 * b + c
        if denom != 0:
            shift = 0.5 * (a - c) / denom
            if -1.0 < shift < 1.0:
                lag = lag + shift
    period = lag * hop_s
    return round(60.0 / period, 2), round(period, 4)


def track_beats(samples, sr, bpm=None):
    """أزمنة الضربات: شبكة tempo مثبتة على أقرب بداية.

    1) غلاف RMS + قمم البدايات.
    2) تقدير tempo (أو استخدام المعطى).
    3) التثبيت: أول بداية قوية هي الضربة الأولى، ثم كل
       ضربة تُسحب إلى أقرب بداية في حدود 40٪ من الدورة.
    يعيد (beat_times, tempo_bpm, onset_times).
    """
    env = _rms_envelope(samples, sr)
    flux = _onset_flux(env)
    onsets = detect_onsets(flux, sr)
    if bpm is None:
        bpm, period = estimate_bpm(flux, sr)
    else:
        if float(bpm) <= 0:
            raise ValueError("beat_map: bpm must be positive")
        period = 60.0 / float(bpm)
        bpm = round(float(bpm), 2)
    duration = len(samples) / sr
    if not onsets:
        return [], bpm, onsets
    anchor = onsets[0]
    beats = []
    t = anchor
    # لا تمتد الشبكة بعد آخر بداية مكتشفة بأكثر من نصف دورة،
    # وإلا وُلدت ضربة شبحية في ذيل الصوت بلا صوت يقابلها.
    last_allowed = onsets[-1] + period * 0.5
    while t < duration and t <= last_allowed:
        near = [o for o in onsets if abs(o - t) <= period * BEAT_SNAP_S]
        beats.append(round(min(near, key=lambda o: abs(o - t)), 4)
                     if near else round(t, 4))
        t += period
    dedup = []
    for b in beats:
        if not dedup or b - dedup[-1] > period * 0.5:
            dedup.append(b)
    return dedup, bpm, onsets


def analyze_audio(path, bpm=None):
    """حلّل ملفًا صوتيًا: tempo + ضربات + بدايات + بارات."""
    samples, sr = decode_mono(path)
    beats, tempo, onsets = track_beats(samples, sr, bpm=bpm)
    duration = len(samples) / sr
    bars = [i for i in range(0, len(beats), BEATS_PER_BAR)]
    return {"tempo_bpm": tempo,
            "period_s": round(60.0 / tempo, 4) if tempo else 0.5,
            "beats": beats, "bars": bars, "onsets": onsets,
            "duration_s": round(duration, 3)}


def _map_scenes(beats, scenes):
    """قسّم مشاهد القصة على الضربات: كل مشهد ضربات متتالية."""
    if not scenes:
        return []
    if not beats:
        return [{"scene": s, "start_beat": None, "end_beat": None,
                 "start_time": None, "end_time": None, "n_beats": 0}
                for s in scenes]
    n = len(beats)
    per, rem = divmod(n, len(scenes))
    out, idx = [], 0
    for i, scene in enumerate(scenes):
        count = per + (1 if i < rem else 0)
        chunk = beats[idx:idx + count]
        idx += count
        out.append({"scene": scene,
                    "start_beat": chunk[0] if chunk else None,
                    "end_beat": chunk[-1] if chunk else None,
                    "start_time": chunk[0] if chunk else None,
                    "end_time": chunk[-1] if chunk else None,
                    "n_beats": len(chunk)})
    return out


def _map_words(beats, words):
    """اربط كل كلمة بأقرب ضربة لها، مع بعدها عنها بالثواني."""
    if not words:
        return []
    out = []
    for word in words:
        start = float(word["start"])
        if not beats:
            out.append({"w": str(word.get("w", "")), "start": round(start, 3),
                        "end": round(float(word["end"]), 3),
                        "beat": None, "beat_time": None,
                        "off_beat_s": None})
            continue
        nearest = min(beats, key=lambda b: abs(b - start))
        out.append({"w": str(word.get("w", "")), "start": round(start, 3),
                    "end": round(float(word["end"]), 3),
                    "beat": beats.index(nearest),
                    "beat_time": nearest,
                    "off_beat_s": round(start - nearest, 3)})
    return out


def beat_plan(audio, fps=30, bpm=None, scenes=None, words=None):
    """خطة إيقاع كاملة: BPM + شبكة ضربات + خريطة توقيت القصة.

    ``audio`` مسار ملف صوتي محلي. ``scenes`` أسماء مشاهد
    القصة بالترتيب؛ ``words`` كلمات موقّتة
    ``{"w", "start", "end"}``. ``bpm`` المعطى يثبّت الشبكة
    عليه بدل تقديره. الأخطاء ترفع ``ValueError`` وتسمّي
    البديل؛ مشاكل الجودة نتائج في :func:`beat_check`.
    """
    if not isinstance(audio, str) or not audio:
        raise ValueError("beat_map: audio must be a file path")
    if int(fps) <= 0:
        raise ValueError("beat_map: fps must be positive")
    if bpm is not None and float(bpm) <= 0:
        raise ValueError("beat_map: bpm must be positive")
    if scenes is not None and (not isinstance(scenes, list)
                               or any(not isinstance(s, str) or not s
                                      for s in scenes)):
        raise ValueError("beat_map: scenes must be a list of names")
    if words is not None:
        if not isinstance(words, list):
            raise ValueError("beat_map: words must be a list")
        prev_end = -1.0
        for i, word in enumerate(words):
            if not isinstance(word, dict) or not str(word.get("w", "")):
                raise ValueError("beat_map: word %d needs text" % i)
            try:
                start = float(word["start"])
                end = float(word["end"])
            except (KeyError, TypeError, ValueError):
                raise ValueError("beat_map: word %r needs numeric "
                                 "start/end" % word.get("w", ""))
            if start < 0 or end <= start or start < prev_end - 0.001:
                raise ValueError("beat_map: word %r must sit in time "
                                 "order" % word.get("w", ""))
            prev_end = end
    analysis = analyze_audio(audio, bpm=bpm)
    beats = analysis["beats"]
    scene_rows = _map_scenes(beats, scenes or [])
    word_rows = _map_words(beats, words or [])
    timing_map = []
    for i, beat in enumerate(beats):
        scene = next((s["scene"] for s in scene_rows
                      if s["n_beats"] and s["start_beat"] is not None
                      and s["start_beat"] <= beat <= s["end_beat"]), None)
        timing_map.append({"beat": i, "time": beat, "scene": scene,
                           "words": [w["w"] for w in word_rows
                                     if w["beat"] == i]})
    return {"capability": "audio.beat_map", "audio": str(audio),
            "fps": int(fps), "tempo_bpm": analysis["tempo_bpm"],
            "period_s": analysis["period_s"],
            "duration_s": analysis["duration_s"],
            "beats": beats, "bars": analysis["bars"],
            "onsets": analysis["onsets"],
            "scenes": scene_rows, "words": word_rows,
            "timing_map": timing_map}


def beat_check(plan):
    """افحص خطة إيقاع؛ الأخطاء تمنع التسليم."""
    findings = []
    beats = plan["beats"]
    period = plan["period_s"]
    if not beats:
        findings.append({"code": "no-beats", "severity": "error",
                         "message": "لا ضربات في الصوت — صمت أو إيقاع "
                                    "أضعف من عتبة الكشف"})
    else:
        gaps = [round(beats[i + 1] - beats[i], 4)
                for i in range(len(beats) - 1)]
        for i, gap in enumerate(gaps):
            if abs(gap - period) > GRID_TOLERANCE * period:
                findings.append(
                    {"code": "irregular-grid", "severity": "warning",
                     "time": beats[i],
                     "message": "الفجوة بين الضربتين %d و%d هي %.3f ث "
                                "لا %.3f ث" % (i, i + 1, gap, period)})
    for scene in plan["scenes"]:
        if scene["n_beats"] == 0:
            findings.append({"code": "scene-no-beats", "severity": "error",
                             "scene": scene["scene"],
                             "message": "المشهد %r بلا ضربات — مشاهد "
                                        "أكثر من الضربات"
                                        % scene["scene"]})
    for word in plan["words"]:
        if word["off_beat_s"] is not None \
                and abs(word["off_beat_s"]) > WORD_OFF_BEAT_S:
            findings.append({"code": "word-off-beat", "severity": "warning",
                             "word": word["w"],
                             "message": "الكلمة %r تبدأ بعد ضربتها "
                                        "بـ%.3f ثانية"
                                        % (word["w"], word["off_beat_s"])})
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    return {"ok": errors == 0, "errors": errors, "warnings": warnings,
            "findings": findings, "beats": len(beats),
            "scenes": len(plan["scenes"]), "words": len(plan["words"])}


def beat_report(plan):
    """تقرير كامل: فحص + نص."""
    check = beat_check(plan)
    result = {"capability": "audio.beat_map",
              "audio": plan["audio"],
              "tempo_bpm": plan["tempo_bpm"],
              "period_s": plan["period_s"],
              "duration_s": plan["duration_s"],
              "beats": plan["beats"], "bars": plan["bars"],
              "onsets": plan["onsets"],
              "scenes": plan["scenes"], "words": plan["words"],
              "timing_map": plan["timing_map"],
              "errors": check["errors"], "warnings": check["warnings"],
              "findings": check["findings"],
              "ok": check["ok"]}
    result["text"] = beat_text(plan)
    return result


def beat_text(plan):
    """سطر ملخص + سطر لكل ملاحظة."""
    check = beat_check(plan)
    lines = ["خريطة الإيقاع: %.2f BPM (دورة %.3f ث)، %d ضربة في %.2f ث، "
             "%d مشهد، %d كلمة — %s"
             % (plan["tempo_bpm"], plan["period_s"], len(plan["beats"]),
                plan["duration_s"], len(plan["scenes"]),
                len(plan["words"]),
                "تُسلَّم" if check["ok"] else "ممنوعة التسليم")]
    for scene in plan["scenes"]:
        if scene["n_beats"]:
            lines.append("المشهد %r: الضربات %s–%s (%.2f–%.2f ث)"
                         % (scene["scene"], scene["start_beat"],
                            scene["end_beat"], scene["start_time"],
                            scene["end_time"]))
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _beat_handler(payload):
    if not isinstance(payload, dict) or "audio" not in payload:
        raise ValueError("beat_map needs {'audio': ...}")
    return beat_report(beat_plan(
        payload["audio"], payload.get("fps", 30), payload.get("bpm"),
        payload.get("scenes"), payload.get("words")))


HANDLERS = {"audio.beat_map": _beat_handler}
INFO = {
    "audio.beat_map": ("احسب BPM وشبكة الضربات وخريطة توقيت القصة",
                       "audio, fps?, bpm?, scenes[]?, words[]?"),
}
