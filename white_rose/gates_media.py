"""بوابات الوسائط مع حلّالات حقيقية — شريحة C.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة عائلات
``film_check.py`` في القلم الحي عند نقطة التثبيت HEAD 3a9a48c:
``audio_health`` و``word_alignment`` و``loudnorm_job`` و
``tiled_upscale`` و``palette`` و``stitch`` و``svg_export`` و
``texture_atlas`` (+ ``texture_atlas_pack``) و``arap``
(+ ``arap_deform``). العتبات والعقود مأخوذة كحقائق مدروسة؛
الكود هنا من الصفر، stdlib فقط، لا استيراد من القلم ولا نسخ
حرفي ولا copyleft.

ليست فحوصًا على سجلات مُعلنة فقط — فيها حلّالات فعلية:
رصّ MaxRects (best-area-fit مع تقسيم وتقليم وrotation اختياري)،
تحسين SVG حقيقي يُصغّر البايتات مع إثبات بقاء viewBox والمعرّفات
والنصوص، استخراج لوحة ألوان من بكسلات مدخلة بتكميم median-cut
ثم حكم OKLab/تباين WCAG، وحلّال ARAP مبسّط حقيقي (شبكة مثلثات
+ مقابض مثبتة + دوران محلي/حلّ عالمي متناوب + قياس strain
وانقلاب المثلثات ونسب المساحة). وبقية البوابات تحسب مشتقاتها
بنفسها: صحة الصوت من عيّنات، قرار loudnorm وكسبه وفلتره،
شبكة بلاطات التكبير وتغطيتها، وضع مصادر البانوراما واتحاد
تغطيتها، وإحصاءات محاذاة الكلمات.

العقد الموحّد: كل معالج يأخذ ``dict`` ويعيد تقريرًا فيه
``capability`` و``ok`` (لا أخطاء) و``errors``/``warnings`` و
``findings`` (``code``/``severity``/``message``) و``text``.
المدخل المشوّه بنيويًا يرفع ``ValueError`` يسمّي البديل؛
مشاكل الجودة نتائج في ``findings`` لا استثناءات.
"""

import math
import re
from collections import Counter

# ------------------------------------------------------------ أدوات عامة


def _num(value):
    """رقم JSON كـ float، أو None لغيره (bool ليس قياسًا)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    value = float(value)
    return value if math.isfinite(value) else None


def _finding(findings, code, severity, message):
    findings.append({"code": code, "severity": severity,
                     "message": message})


def _report(capability, findings, extra, summary):
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    lines = ["%s — %s" % (summary,
                           "تُسلَّم" if errors == 0 else "ممنوعة التسليم")]
    lines += ["[%s] %s" % (f["code"], f["message"]) for f in findings]
    result = {"capability": capability, "ok": errors == 0,
              "errors": errors, "warnings": warnings,
              "findings": findings, "text": "\n".join(lines)}
    result.update(extra)
    return result


def _require_dict(payload, name):
    if not isinstance(payload, dict):
        raise ValueError("%s needs a dict payload" % name)
    return payload


def _sub(payload, key):
    value = payload.get(key)
    return value if isinstance(value, dict) else {}


# ------------------------------------------------------- 1) صحة الصوت

AUDIO_LUFS_BAND = (-16.0, -14.0)
AUDIO_TRUE_PEAK_MAX_DB = -1.5
AUDIO_SAMPLE_RATES = (44100, 48000, 96000)
AUDIO_DC_MAX = 0.01
AUDIO_SILENCE_WARN_S = 2.0
AUDIO_SILENCE_MAX_S = 5.0
AUDIO_BALANCE_MAX_DB = 3.0
AUDIO_BOUNCE_TOL_LU = 0.5
_SILENCE_FLOOR = 0.001          # ‎-60 dBFS


def measure_samples(samples, sample_rate):
    """قِس عيّنات خام: ذروة، RMS، DC، قصّ، أطول صمت، توازن.

    ``samples`` قائمة float أحادية، أو قائمة أزواج [L, R]
    للستيريو. القيم في [-1, 1] تقريبًا؛ ما تجاوزها قصٌّ فعلي.
    """
    if not isinstance(samples, list) or not samples:
        raise ValueError("audio.health: samples must be a non-empty list")
    if _num(sample_rate) is None or float(sample_rate) <= 0:
        raise ValueError("audio.health: sample_rate must be positive")
    stereo = isinstance(samples[0], (list, tuple))
    left, right = [], []
    for i, item in enumerate(samples):
        if stereo:
            if not isinstance(item, (list, tuple)) or len(item) != 2 \
                    or _num(item[0]) is None or _num(item[1]) is None:
                raise ValueError(
                    "audio.health: sample %d must be [left, right]" % i)
            left.append(float(item[0]))
            right.append(float(item[1]))
        else:
            if _num(item) is None:
                raise ValueError(
                    "audio.health: sample %d must be a number" % i)
            left.append(float(item))
    channels = [left, right] if stereo else [left]
    flat = [v for ch in channels for v in ch]
    peak = max(abs(v) for v in flat)
    rms = math.sqrt(sum(v * v for v in flat) / len(flat))
    clipped = sum(1 for v in flat if abs(v) >= 1.0)
    dc = sum(flat) / len(flat)
    # أطول صمت: كل القنوات تحت الأرضية معًا
    longest = run = 0
    for i in range(len(left)):
        quiet = abs(left[i]) < _SILENCE_FLOOR and (
            not stereo or abs(right[i]) < _SILENCE_FLOOR)
        run = run + 1 if quiet else 0
        longest = max(longest, run)
    balance = None
    if stereo:
        rms_l = math.sqrt(sum(v * v for v in left) / len(left))
        rms_r = math.sqrt(sum(v * v for v in right) / len(right))
        if rms_l > 0 and rms_r > 0:
            balance = abs(20.0 * math.log10(rms_l / rms_r))
    return {
        "duration_s": round(len(left) / float(sample_rate), 4),
        "channels": 2 if stereo else 1,
        "peak_dbfs": round(20.0 * math.log10(peak), 3) if peak > 0
        else None,
        "rms_dbfs": round(20.0 * math.log10(rms), 3) if rms > 0
        else None,
        "clipped_samples": clipped,
        "dc_offset": round(dc, 6),
        "longest_silence_s": round(longest / float(sample_rate), 4),
        "channel_balance_db": round(balance, 3)
        if balance is not None else None,
    }


def audio_health(payload):
    """بوابة صحة المكس: جهارة/ذروة/قصّ/DC/صمت/توازن/نسخة التسليم.

    إما ``samples`` خام تُقاس هنا، أو قياسات مُعلنة
    (``loudness_lufs``، ``true_peak_db``...). الجهارة من العيّنات
    وحدها تقريب RMS لا LUFS حقيقي، فيُعلَّم كتحذير صريح.
    """
    _require_dict(payload, "audio.health")
    findings = []
    measured = {}
    if payload.get("samples") is not None:
        measured = measure_samples(payload["samples"],
                                   payload.get("sample_rate", 48000))
    duration = _num(payload.get("duration_s")) \
        or measured.get("duration_s")
    rate = _num(payload.get("sample_rate"))
    channels = _num(payload.get("channels")) or measured.get("channels")
    if not str(payload.get("film", "") or "").strip() \
            and not str(payload.get("name", "") or "").strip():
        _finding(findings, "audio-no-film", "error",
                 "لا فيلم ولا اسم مكس مُعلن — سمِّ ما يُفحص")
    if duration is None or duration <= 0:
        _finding(findings, "audio-no-duration", "error",
                 "مدة المكس غير مُعلنة أو غير موجبة")
    if rate is None or int(rate) not in AUDIO_SAMPLE_RATES:
        _finding(findings, "audio-sample-rate", "error",
                 "معدل العيّنة %r ليس من %s" % (payload.get("sample_rate"),
                                                 AUDIO_SAMPLE_RATES))
    if channels not in (1, 2):
        _finding(findings, "audio-channels", "error",
                 "عدد القنوات %r ليس 1 أو 2" % channels)
    loudness = _num(payload.get("loudness_lufs"))
    loudness_is_proxy = False
    if loudness is None and measured.get("rms_dbfs") is not None:
        loudness = measured["rms_dbfs"]
        loudness_is_proxy = True
        _finding(findings, "audio-loudness-proxy", "warning",
                 "الجهارة تقريب RMS من العيّنات لا LUFS مقاس "
                 "ببوابات EBU — قِسها قبل التسليم النهائي")
    if loudness is None:
        _finding(findings, "audio-no-loudness", "error",
                 "الجهارة المدمجة غير مقاسة")
    elif not AUDIO_LUFS_BAND[0] <= loudness <= AUDIO_LUFS_BAND[1]:
        _finding(findings, "audio-loudness-band", "error",
                 "الجهارة %.2f خارج نطاق النشر %.0f..%.0f LUFS"
                 % (loudness, AUDIO_LUFS_BAND[0], AUDIO_LUFS_BAND[1]))
    peak = _num(payload.get("true_peak_db"))
    if peak is None:
        peak = measured.get("peak_dbfs")
    if peak is None:
        _finding(findings, "audio-no-peak", "error",
                 "الذروة الحقيقية غير مقاسة")
    elif peak > AUDIO_TRUE_PEAK_MAX_DB:
        _finding(findings, "audio-peak-high", "error",
                 "الذروة %.2f dB فوق سقف %.1f dBTP"
                 % (peak, AUDIO_TRUE_PEAK_MAX_DB))
    clipped = _num(payload.get("clipped_samples"))
    if clipped is None:
        clipped = measured.get("clipped_samples")
    if clipped:
        _finding(findings, "audio-clipping", "error",
                 "%d عيّنة مقصوصة عند الحد الأقصى" % int(clipped))
    dc = _num(payload.get("dc_offset"))
    if dc is None:
        dc = measured.get("dc_offset")
    if dc is not None and abs(dc) > AUDIO_DC_MAX:
        _finding(findings, "audio-dc-offset", "error",
                 "إزاحة DC قدرها %.4f فوق حد %.2f" % (dc, AUDIO_DC_MAX))
    silence = _num(payload.get("longest_silence_s"))
    if silence is None:
        silence = measured.get("longest_silence_s")
    if silence is not None and silence > AUDIO_SILENCE_MAX_S:
        _finding(findings, "audio-silence-long", "error",
                 "صمت داخلي %.2f ث فوق حد %.0f ث"
                 % (silence, AUDIO_SILENCE_MAX_S))
    elif silence is not None and silence > AUDIO_SILENCE_WARN_S:
        _finding(findings, "audio-silence", "warning",
                 "صمت داخلي %.2f ث — تأكد أنه مقصود" % silence)
    balance = _num(payload.get("channel_balance_db"))
    if balance is None:
        balance = measured.get("channel_balance_db")
    if channels == 2 and balance is not None \
            and balance > AUDIO_BALANCE_MAX_DB:
        _finding(findings, "audio-balance", "error",
                 "اختلال القناتين %.2f dB فوق حد %.0f dB"
                 % (balance, AUDIO_BALANCE_MAX_DB))
    bounce = _sub(payload, "bounce")
    if bounce:
        b_loud = _num(bounce.get("loudness_lufs"))
        b_peak = _num(bounce.get("true_peak_db"))
        if b_loud is None or b_peak is None:
            _finding(findings, "audio-bounce-unmeasured", "error",
                     "نسخة التسليم مُعلنة بلا قياس جهارة وذروة")
        else:
            if loudness is not None and not loudness_is_proxy \
                    and abs(b_loud - loudness) > AUDIO_BOUNCE_TOL_LU:
                _finding(findings, "audio-bounce-mismatch", "error",
                         "جهارة النسخة %.2f تختلف عن المكس %.2f "
                         "بأكثر من %.1f LU"
                         % (b_loud, loudness, AUDIO_BOUNCE_TOL_LU))
            if b_peak > AUDIO_TRUE_PEAK_MAX_DB:
                _finding(findings, "audio-bounce-peak", "error",
                         "ذروة النسخة %.2f dB فوق السقف" % b_peak)
    extra = {"measured": measured, "loudness_lufs": loudness,
             "loudness_is_rms_proxy": loudness_is_proxy,
             "true_peak_db": peak, "duration_s": duration}
    return _report("audio.health", findings, extra,
                   "صحة الصوت: جهارة %s، ذروة %s"
                   % (loudness, peak))


# -------------------------------------------------- 2) محاذاة الكلمات

WORD_SAMPLE_RATES = (16000, 44100, 48000)
WORD_CONF_MEAN_MIN = 0.80
WORD_CONF_READY = 0.90
WORD_CONF_TOKEN_WARN = 0.50
WORD_GAP_WARN_S = 2.0
WORD_GAP_MAX_S = 5.0
WORD_MIN_S = 0.04
WORD_MAX_S = 3.0
WORD_EDGE_WARN_S = 2.0
WORD_SPAN_MIN = 0.25
WORD_END_TOL_S = 0.05


def word_alignment(payload):
    """بوابة محاذاة قسرية: كل كلمة نص مرة واحدة، بالترتيب، بثقة.

    ``transcript`` نص أو قائمة كلمات؛ ``tokens`` قائمة
    ``{w, start_s, end_s, confidence}``؛ ``duration_s`` مدة الصوت.
    تُحسب الإحصاءات هنا: متوسط الثقة، الفجوات، امتداد الكلام.
    """
    _require_dict(payload, "text.word_alignment")
    transcript = payload.get("transcript")
    if isinstance(transcript, str):
        words = transcript.split()
    elif isinstance(transcript, list) \
            and all(isinstance(w, str) for w in transcript):
        words = list(transcript)
    else:
        raise ValueError("text.word_alignment: transcript must be text "
                         "or a list of words")
    tokens = payload.get("tokens")
    if not isinstance(tokens, list) \
            or any(not isinstance(t, dict) for t in tokens):
        raise ValueError("text.word_alignment: tokens must be a list "
                         "of {w, start_s, end_s, confidence}")
    duration = _num(payload.get("duration_s"))
    findings = []
    if not words:
        _finding(findings, "words-no-transcript", "error",
                 "النص فارغ — لا شيء يُحاذى")
    if duration is None or duration <= 0:
        _finding(findings, "words-no-duration", "error",
                 "مدة الصوت غير مُعلنة")
    rate = _num(payload.get("sample_rate"))
    if rate is not None and int(rate) not in WORD_SAMPLE_RATES:
        _finding(findings, "words-sample-rate", "error",
                 "معدل عيّنة المحاذي %r ليس من %s"
                 % (payload.get("sample_rate"), WORD_SAMPLE_RATES))
    texts = [str(t.get("w", t.get("text", "")) or "") for t in tokens]
    if texts != words:
        _finding(findings, "words-mismatch", "error",
                 "كلمات المحاذاة (%d) لا تطابق النص (%d) نصًا وترتيبًا"
                 % (len(texts), len(words)))
    confs, gaps = [], []
    prev_end = None
    for i, tok in enumerate(tokens):
        start = _num(tok.get("start_s", tok.get("start")))
        end = _num(tok.get("end_s", tok.get("end")))
        conf = _num(tok.get("confidence"))
        if start is None or end is None or end <= start:
            _finding(findings, "words-bad-span", "error",
                     "الكلمة %d (%r) بلا امتداد زمني صالح"
                     % (i, texts[i]))
            continue
        if start < 0 or (duration is not None
                         and end > duration + WORD_END_TOL_S):
            _finding(findings, "words-outside-audio", "error",
                     "الكلمة %r خارج الصوت (%.2f..%.2f)"
                     % (texts[i], start, end))
        if prev_end is not None:
            if start < prev_end - 0.001:
                _finding(findings, "words-overlap", "error",
                         "الكلمة %r تتداخل مع سابقتها" % texts[i])
            gaps.append(round(start - prev_end, 4))
        length = end - start
        if length < WORD_MIN_S:
            _finding(findings, "words-too-short", "error",
                     "الكلمة %r طولها %.3f ث — نقرة لا كلمة"
                     % (texts[i], length))
        elif length > WORD_MAX_S:
            _finding(findings, "words-too-long", "warning",
                     "الكلمة %r طولها %.2f ث — غالبًا ابتلعت وقفة"
                     % (texts[i], length))
        if conf is None or not 0.0 <= conf <= 1.0:
            _finding(findings, "words-no-confidence", "error",
                     "الكلمة %r بلا ثقة صالحة في [0,1]" % texts[i])
        else:
            confs.append(conf)
            if conf < WORD_CONF_TOKEN_WARN:
                _finding(findings, "words-low-confidence", "warning",
                         "ثقة الكلمة %r هي %.2f — تخمين"
                         % (texts[i], conf))
        prev_end = end
    mean_conf = round(sum(confs) / len(confs), 4) if confs else None
    if mean_conf is not None and mean_conf < WORD_CONF_MEAN_MIN:
        _finding(findings, "words-mean-confidence", "error",
                 "متوسط الثقة %.2f تحت حد النشر %.2f"
                 % (mean_conf, WORD_CONF_MEAN_MIN))
    elif mean_conf is not None and mean_conf < WORD_CONF_READY:
        _finding(findings, "words-not-ready-confidence", "warning",
                 "متوسط الثقة %.2f يجتاز لكنه تحت خط الجاهزية %.2f"
                 % (mean_conf, WORD_CONF_READY))
    max_gap = max(gaps) if gaps else 0.0
    if max_gap > WORD_GAP_MAX_S:
        _finding(findings, "words-gap-long", "error",
                 "فجوة صمت %.2f ث داخل الكلام فوق حد %.0f ث"
                 % (max_gap, WORD_GAP_MAX_S))
    elif max_gap > WORD_GAP_WARN_S:
        _finding(findings, "words-gap", "warning",
                 "فجوة صمت %.2f ث داخل الكلام" % max_gap)
    span = None
    if tokens and duration:
        first = _num(tokens[0].get("start_s", tokens[0].get("start")))
        last = _num(tokens[-1].get("end_s", tokens[-1].get("end")))
        if first is not None and last is not None:
            span = round((last - first) / duration, 4)
            if first > WORD_EDGE_WARN_S \
                    or duration - last > WORD_EDGE_WARN_S:
                _finding(findings, "words-edge-silence", "warning",
                         "صمت طرفي طويل (بداية %.2f ث، نهاية %.2f ث)"
                         % (first, duration - last))
            if span < WORD_SPAN_MIN:
                _finding(findings, "words-span-small", "warning",
                         "الكلام يغطي %.0f%% فقط من الصوت"
                         % (span * 100))
    extra = {"words": len(words), "tokens": len(tokens),
             "mean_confidence": mean_conf, "max_gap_s": max_gap,
             "speech_span": span, "duration_s": duration}
    return _report("text.word_alignment", findings, extra,
                   "محاذاة الكلمات: %d كلمة، متوسط ثقة %s"
                   % (len(tokens), mean_conf))


# ----------------------------------------------------- 3) مهمة loudnorm

LOUDNORM_TARGET_LUFS = (-23.0, -9.0)
LOUDNORM_PUBLISH_LUFS = (-16.0, -14.0)
LOUDNORM_TRUE_PEAK_MAX_DB = -1.0
LOUDNORM_LRA = (1.0, 20.0)
LOUDNORM_SKIP_TOL_LU = 0.5
LOUDNORM_OUTPUT_TOL_LU = 0.5
LOUDNORM_OUTPUT_WARN_LU = 1.0
LOUDNORM_GAIN_TOL_DB = 0.5
LOUDNORM_GAIN_WARN_DB = 24.0
LOUDNORM_PEAK_TOL_DB = 0.1


def loudnorm_decision(measured_i, measured_tp, target_lufs,
                      target_tp):
    """القرار الصادق: تخطٍّ/خطي/ديناميكي + الكسب + الذروة المتوقعة."""
    gain = round(target_lufs - measured_i, 3)
    predicted_peak = round(measured_tp + gain, 3)
    if abs(gain) <= LOUDNORM_SKIP_TOL_LU \
            and measured_tp <= target_tp + LOUDNORM_PEAK_TOL_DB:
        mode = "skip"
    elif predicted_peak <= target_tp + LOUDNORM_PEAK_TOL_DB:
        mode = "linear"
    else:
        mode = "dynamic"
    return mode, gain, predicted_peak


def loudnorm_job(payload):
    """بوابة تطبيع جهارة بمرحلتين (EBU R128): قياس ثم قرار ثم تحقق.

    المدخل: ``measured`` بقيم المرور الأول (``input_i``،
    ``input_tp``، ``input_lra``، ``input_thresh``) و``target``
    (``lufs``، ``true_peak_db``، ``lra``). القرار والكسب وفلتر
    ffmpeg يُحسبون هنا؛ أي ``declared``/``output`` مُعلن يُقارن
    بالحساب، فلا يمر كسب مُخمَّن ولا وضع كاذب.
    """
    _require_dict(payload, "audio.loudnorm_job")
    measured = _sub(payload, "measured")
    target = _sub(payload, "target")
    declared = _sub(payload, "declared")
    output = _sub(payload, "output")
    findings = []
    input_i = _num(measured.get("input_i"))
    input_tp = _num(measured.get("input_tp"))
    input_lra = _num(measured.get("input_lra"))
    input_thresh = _num(measured.get("input_thresh"))
    if None in (input_i, input_tp, input_lra, input_thresh):
        _finding(findings, "loudnorm-unmeasured", "error",
                 "المرور الأول ناقص: يلزم input_i/input_tp/"
                 "input_lra/input_thresh كلها مقاسة")
    target_lufs = _num(target.get("lufs"))
    if target_lufs is None:
        target_lufs = -14.0
    target_tp = _num(target.get("true_peak_db"))
    if target_tp is None:
        target_tp = -1.5
    target_lra = _num(target.get("lra"))
    if target_lra is None:
        target_lra = 11.0
    if not LOUDNORM_TARGET_LUFS[0] <= target_lufs \
            <= LOUDNORM_TARGET_LUFS[1]:
        _finding(findings, "loudnorm-target-band", "error",
                 "هدف الجهارة %.1f خارج نطاق EBU %.0f..%.0f"
                 % (target_lufs, LOUDNORM_TARGET_LUFS[0],
                    LOUDNORM_TARGET_LUFS[1]))
    elif not LOUDNORM_PUBLISH_LUFS[0] <= target_lufs \
            <= LOUDNORM_PUBLISH_LUFS[1]:
        _finding(findings, "loudnorm-target-publish", "warning",
                 "الهدف %.1f LUFS خارج نطاق نشر الوردة %.0f..%.0f"
                 % (target_lufs, LOUDNORM_PUBLISH_LUFS[0],
                    LOUDNORM_PUBLISH_LUFS[1]))
    if target_tp > LOUDNORM_TRUE_PEAK_MAX_DB:
        _finding(findings, "loudnorm-target-peak", "error",
                 "سقف الذروة %.1f dBTP لا يترك هامش ترميز" % target_tp)
    if not LOUDNORM_LRA[0] <= target_lra <= LOUDNORM_LRA[1]:
        _finding(findings, "loudnorm-target-lra", "error",
                 "هدف LRA %.1f خارج %.0f..%.0f"
                 % (target_lra, LOUDNORM_LRA[0], LOUDNORM_LRA[1]))
    mode = gain = predicted_peak = filter_str = None
    if input_i is not None and input_tp is not None:
        mode, gain, predicted_peak = loudnorm_decision(
            input_i, input_tp, target_lufs, target_tp)
        if abs(gain) > LOUDNORM_GAIN_WARN_DB:
            _finding(findings, "loudnorm-gain-huge", "warning",
                     "كسب %.1f dB — المصدر غالبًا مكسور لا هادئ" % gain)
        if mode != "skip":
            linear = "true" if mode == "linear" else "false"
            filter_str = (
                "loudnorm=I=%.2f:TP=%.2f:LRA=%.2f:measured_I=%.2f:"
                "measured_TP=%.2f:measured_LRA=%.2f:"
                "measured_thresh=%.2f:offset=%.2f:linear=%s"
                % (target_lufs, target_tp, target_lra, input_i,
                   input_tp, input_lra or 0.0, input_thresh or 0.0,
                   _num(measured.get("target_offset")) or 0.0, linear))
    declared_mode = declared.get("mode")
    if declared_mode is not None and mode is not None \
            and declared_mode != mode:
        severity = "warning" if declared_mode == "dynamic" \
            and mode == "linear" else "error"
        _finding(findings, "loudnorm-mode-mismatch", severity,
                 "الوضع المُعلن %r والحساب يقول %r"
                 % (declared_mode, mode))
    declared_gain = _num(declared.get("gain_db"))
    if declared_gain is not None and gain is not None \
            and abs(declared_gain - gain) > LOUDNORM_GAIN_TOL_DB:
        _finding(findings, "loudnorm-gain-mismatch", "error",
                 "الكسب المُعلن %.2f dB والحساب %.2f dB "
                 "(الهدف ناقص المقاس)" % (declared_gain, gain))
    status = declared.get("status", payload.get("status"))
    if status == "failed":
        _finding(findings, "loudnorm-failed", "error",
                 "المهمة مُعلنة فاشلة — لا يُسلَّم ناتجها")
    if output:
        out_lufs = _num(output.get("measured_lufs"))
        out_tp = _num(output.get("true_peak_db"))
        if out_lufs is None or out_tp is None:
            _finding(findings, "loudnorm-output-unmeasured", "error",
                     "الناتج مُعلن بلا إعادة قياس جهارة وذروة")
        else:
            drift = abs(out_lufs - target_lufs)
            if drift > LOUDNORM_OUTPUT_WARN_LU:
                _finding(findings, "loudnorm-output-off", "error",
                         "الناتج %.2f LUFS بعيد عن الهدف %.2f "
                         "بـ%.2f LU" % (out_lufs, target_lufs, drift))
            elif drift > LOUDNORM_OUTPUT_TOL_LU:
                _finding(findings, "loudnorm-output-drift", "warning",
                         "الناتج %.2f LUFS ينحرف %.2f LU عن الهدف"
                         % (out_lufs, drift))
            if out_tp > target_tp + LOUDNORM_PEAK_TOL_DB:
                _finding(findings, "loudnorm-output-peak", "error",
                         "ذروة الناتج %.2f dBTP فوق السقف %.2f"
                         % (out_tp, target_tp))
    extra = {"mode": mode, "gain_db": gain,
             "predicted_true_peak_db": predicted_peak,
             "target": {"lufs": target_lufs, "true_peak_db": target_tp,
                        "lra": target_lra},
             "ffmpeg_filter": filter_str}
    return _report("audio.loudnorm_job", findings, extra,
                   "مهمة loudnorm: وضع %s، كسب %s dB" % (mode, gain))


# -------------------------------------------------- 4) تكبير مبلَّط

TILED_SCALE_MAX = 4.0
TILED_TILE_MIN = 64
TILED_PAD_WARN = 8
TILED_PRE_PAD_MAX = 64
TILED_SEAM_WARN = 2.0
TILED_SEAM_MAX = 8.0
TILED_LARGE_SOURCE = 1024
TILED_TILE_OUT_WARN = 2048


def tile_grid(width, height, tile, tile_pad):
    """شبكة البلاطات: قلب كل بلاطة + مستطيل إدخالها الموسَّع بالحشو.

    القلوب تقسّم الإطار بلا فجوة ولا تداخل (تغطية كاملة بالبناء)؛
    مستطيل الإدخال يمتد ``tile_pad`` حول القلب مقصوصًا عند الحواف،
    وهو ما يمنح الخياطة مادة للمزج.
    """
    tiles = []
    y = 0
    while y < height:
        x = 0
        core_h = min(tile, height - y)
        while x < width:
            core_w = min(tile, width - x)
            tiles.append({
                "core": [x, y, core_w, core_h],
                "input": [max(0, x - tile_pad), max(0, y - tile_pad),
                          min(width, x + core_w + tile_pad)
                          - max(0, x - tile_pad),
                          min(height, y + core_h + tile_pad)
                          - max(0, y - tile_pad)],
            })
            x += tile
        y += tile
    return tiles


def tiled_upscale(payload):
    """بوابة تكبير مبلَّط: هندسة خرج دقيقة وتغطية وخياطة غير مرئية.

    المدخل: ``source`` {width,height} و``scale`` و``tile`` و
    ``tile_pad`` واختياريًا ``pre_pad`` و``measured``
    {tiles, seam_max, uncovered_pixels} و``output`` للمقارنة.
    الشبكة تُحسب هنا، فعدد بلاطات مُعلن لا يطابق الحساب يسقط.
    """
    _require_dict(payload, "render.tiled_upscale")
    source = _sub(payload, "source")
    measured = _sub(payload, "measured")
    output = _sub(payload, "output")
    findings = []
    sw, sh = _num(source.get("width")), _num(source.get("height"))
    scale = _num(payload.get("scale"))
    tile = _num(payload.get("tile"))
    pad = _num(payload.get("tile_pad"))
    if pad is None:
        pad = 0
    pre_pad = _num(payload.get("pre_pad")) or 0
    if sw is None or sh is None or sw <= 0 or sh <= 0:
        raise ValueError("render.tiled_upscale: source width/height "
                         "must be positive")
    if scale is None or scale <= 1.0:
        _finding(findings, "tiled-scale", "error",
                 "معامل التكبير %r ليس أكبر من 1" % payload.get("scale"))
        scale = scale or 1.0
    elif scale > TILED_SCALE_MAX:
        _finding(findings, "tiled-scale-max", "error",
                 "تكبير %.1f× فوق حد %.0f× — هلوسة أكثر من ترميم"
                 % (scale, TILED_SCALE_MAX))
    out_w, out_h = int(round(sw * scale)), int(round(sh * scale))
    if output:
        ow, oh = _num(output.get("width")), _num(output.get("height"))
        if ow != out_w or oh != out_h:
            _finding(findings, "tiled-output-geometry", "error",
                     "الخرج المُعلن %sx%s والحساب %dx%d "
                     "(المصدر × المعامل)" % (ow, oh, out_w, out_h))
    tiles = []
    if tile is None or tile == 0:
        if max(sw, sh) > TILED_LARGE_SOURCE:
            _finding(findings, "tiled-whole-frame-large", "warning",
                     "إطار كامل بلا تبلّط لمصدر %dx%d — خطر ذاكرة"
                     % (sw, sh))
        tiles = [{"core": [0, 0, int(sw), int(sh)],
                  "input": [0, 0, int(sw), int(sh)]}]
    else:
        tile = int(tile)
        if tile < TILED_TILE_MIN:
            _finding(findings, "tiled-tile-small", "error",
                     "بلاطة %d أصغر من حد %d — عمرها في الحشو"
                     % (tile, TILED_TILE_MIN))
        if pad >= tile / 2.0:
            _finding(findings, "tiled-pad-half", "error",
                     "حشو %d بلغ نصف البلاطة %d — الحشو هو البلاطة"
                     % (pad, tile))
        elif pad < TILED_PAD_WARN:
            _finding(findings, "tiled-pad-thin", "warning",
                     "حشو %d تحت %d — الخياطة بلا مادة مزج"
                     % (pad, TILED_PAD_WARN))
        if tile * scale > TILED_TILE_OUT_WARN:
            _finding(findings, "tiled-tile-out-large", "warning",
                     "بلاطة خرج بعرض %.0f تهزم غرض التبلّط"
                     % (tile * scale))
        tiles = tile_grid(int(sw), int(sh), tile, int(pad))
    if pre_pad > TILED_PRE_PAD_MAX:
        _finding(findings, "tiled-pre-pad", "error",
                 "حشو قبلي %d فوق حد %d" % (pre_pad, TILED_PRE_PAD_MAX))
    covered = sum(t["core"][2] * t["core"][3] for t in tiles)
    uncovered = int(sw * sh) - covered
    measured_tiles = _num(measured.get("tiles"))
    if measured_tiles is not None and int(measured_tiles) != len(tiles):
        _finding(findings, "tiled-count-mismatch", "error",
                 "بلاطات مُعلنة %d والحساب %d"
                 % (int(measured_tiles), len(tiles)))
    measured_uncovered = _num(measured.get("uncovered_pixels"))
    if measured_uncovered:
        _finding(findings, "tiled-uncovered", "error",
                 "%d بكسل بلا تغطية في الخرج" % int(measured_uncovered))
    seam = _num(measured.get("seam_max"))
    if seam is None:
        _finding(findings, "tiled-seam-unmeasured", "warning",
                 "فرق الخياطة غير مقاس ضد تكبير إطار كامل")
    elif seam > TILED_SEAM_MAX:
        _finding(findings, "tiled-seam-broken", "error",
                 "فرق خياطة %.1f فوق حد %.0f — خطوط مرئية"
                 % (seam, TILED_SEAM_MAX))
    elif seam > TILED_SEAM_WARN:
        _finding(findings, "tiled-seam-visible", "warning",
                 "فرق خياطة %.1f فوق خط الاختفاء %.0f"
                 % (seam, TILED_SEAM_WARN))
    if payload.get("status") == "failed":
        _finding(findings, "tiled-failed", "error",
                 "المهمة مُعلنة فاشلة")
    extra = {"output": {"width": out_w, "height": out_h},
             "tiles": tiles, "tile_count": len(tiles),
             "uncovered_pixels": uncovered,
             "coverage": round(covered / (sw * sh), 6)}
    return _report("render.tiled_upscale", findings, extra,
                   "تكبير مبلَّط: %dx%d ← %dx%d في %d بلاطة"
                   % (sw, sh, out_w, out_h, len(tiles)))


# ------------------------------------------------------- 5) لوحة الألوان

PALETTE_ROLES = ("background", "text", "accent", "secondary",
                 "highlight", "shadow", "neutral", "other")
PALETTE_MIN_COLORS = 3
PALETTE_MAX_COLORS = 8
PALETTE_SHARE_TOL = 0.02
PALETTE_DISTINCT_MIN = 0.06
PALETTE_DISTINCT_WARN = 0.10
PALETTE_TEXT_CONTRAST_MIN = 4.5
PALETTE_ACCENT_CONTRAST_MIN = 3.0
PALETTE_SPREAD_MIN = 0.30
PALETTE_SPREAD_WARN = 0.45
PALETTE_MEASURED_WARN = 0.03
PALETTE_MEASURED_MAX = 0.06

_HEX_RE = re.compile(r"^#?([0-9a-fA-F]{6}|[0-9a-fA-F]{3})$")


def parse_hex(value):
    """``#rrggbb``/``#rgb`` → (r, g, b) في 0..255، أو None."""
    if not isinstance(value, str):
        return None
    match = _HEX_RE.match(value.strip())
    if not match:
        return None
    digits = match.group(1)
    if len(digits) == 3:
        digits = "".join(c * 2 for c in digits)
    return tuple(int(digits[i:i + 2], 16) for i in (0, 2, 4))


def to_hex(rgb):
    return "#%02x%02x%02x" % tuple(
        max(0, min(255, int(round(c)))) for c in rgb)


def oklab(rgb):
    """sRGB (0..255) → OKLab (L, a, b) بمصفوفات Björn Ottosson."""
    def linear(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (linear(c) for c in rgb)
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l, m, s = (math.copysign(abs(v) ** (1.0 / 3.0), v)
               for v in (l, m, s))
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


def contrast_ratio(rgb_a, rgb_b):
    """نسبة تباين WCAG بين لونين."""
    def luminance(rgb):
        def linear(c):
            c = c / 255.0
            return c / 12.92 if c <= 0.03928 \
                else ((c + 0.055) / 1.055) ** 2.4
        r, g, b = (linear(c) for c in rgb)
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    la, lb = luminance(rgb_a), luminance(rgb_b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def extract_palette(pixels, count=5):
    """استخرج لوحة من بكسلات بتكميم median-cut حقيقي.

    ``pixels`` قائمة [r,g,b] أو ``#hex``. يُقسَّم صندوق الألوان
    على أوسع قناة عند الوسيط مرارًا حتى ``count`` صناديق؛ كل
    لون هو متوسط صندوقه وحصته نسبة بكسلاته. يعيد قائمة
    ``{hex, rgb, share}`` مرتبة بالحصة تنازليًا.
    """
    if not isinstance(pixels, list) or not pixels:
        raise ValueError("look.palette_gate: pixels must be a "
                         "non-empty list")
    if not isinstance(count, int) or isinstance(count, bool) \
            or not PALETTE_MIN_COLORS <= count <= PALETTE_MAX_COLORS:
        raise ValueError("look.palette_gate: count must be %d..%d"
                         % (PALETTE_MIN_COLORS, PALETTE_MAX_COLORS))
    points = []
    for i, pixel in enumerate(pixels):
        if isinstance(pixel, str):
            rgb = parse_hex(pixel)
            if rgb is None:
                raise ValueError("look.palette_gate: pixel %d is not "
                                 "a hex colour" % i)
            points.append(rgb)
        elif isinstance(pixel, (list, tuple)) and len(pixel) == 3 \
                and all(_num(c) is not None and 0 <= c <= 255
                        for c in pixel):
            points.append(tuple(float(c) for c in pixel))
        else:
            raise ValueError("look.palette_gate: pixel %d must be "
                             "[r, g, b] or #hex" % i)
    # ضغط التكرارات أولًا: (rgb, وزن) — أسرع وأدق للوسيط الموزون
    weighted = [(rgb, n) for rgb, n in Counter(points).items()]
    boxes = [weighted]
    while len(boxes) < count:
        # اختر الصندوق ذا أكبر (مدى قناة × وزن) قابل للتقسيم
        best = None
        for idx, box in enumerate(boxes):
            if len(box) < 2:
                continue
            ranges = [max(p[c] for p, _ in box)
                      - min(p[c] for p, _ in box) for c in range(3)]
            channel = ranges.index(max(ranges))
            score = ranges[channel] * sum(n for _, n in box)
            if ranges[channel] > 0 and (best is None
                                        or score > best[0]):
                best = (score, idx, channel)
        if best is None:
            break
        _, idx, channel = best
        box = sorted(boxes.pop(idx), key=lambda item: item[0][channel])
        total = sum(n for _, n in box)
        acc, split = 0, len(box) - 1
        for j, (_, n) in enumerate(box):
            acc += n
            if acc >= total / 2.0:
                split = max(1, min(j + 1, len(box) - 1))
                break
        boxes.append(box[:split])
        boxes.append(box[split:])
    total = len(points)
    palette = []
    for box in boxes:
        weight = sum(n for _, n in box)
        rgb = tuple(sum(p[c] * n for p, n in box) / weight
                    for c in range(3))
        palette.append({"hex": to_hex(rgb),
                        "rgb": [int(round(c)) for c in rgb],
                        "share": round(weight / total, 4)})
    palette.sort(key=lambda c: -c["share"])
    return palette


def _assign_roles(palette):
    """أدوار للوحة مستخرجة: خلفية=الأكبر حصة، نص=أعلى تباين معها،
    لمسة=الأكثر تشبعًا مما تبقى، والباقي ثانوي."""
    if not palette:
        return palette
    bg = palette[0]
    bg["role"] = "background"
    rest = palette[1:]
    if rest:
        text = max(rest, key=lambda c: contrast_ratio(
            c["rgb"], bg["rgb"]))
        text["role"] = "text"
        rest = [c for c in rest if c is not text]
    if rest:
        def saturation(c):
            r, g, b = c["rgb"]
            return max(r, g, b) - min(r, g, b)
        accent = max(rest, key=saturation)
        accent["role"] = "accent"
        rest = [c for c in rest if c is not accent]
    for colour in rest:
        colour.setdefault("role", "secondary")
    for i, colour in enumerate(palette):
        colour.setdefault("name", "c%d" % (i + 1))
    return palette


def palette_gate(payload):
    """بوابة لوحة: تميّز OKLab وتباين WCAG وحصص مقاسة تطابق الإعلان.

    إما ``pixels`` تُستخرج منها اللوحة هنا (``count`` ألوان)، أو
    ``colors`` مُعلنة ``{name, hex, role, share}``. ``measured``
    اختياري: حصص الإطار الفعلي باسم اللون للمقارنة.
    """
    _require_dict(payload, "look.palette_gate")
    findings = []
    extracted = False
    if payload.get("pixels") is not None:
        colours = _assign_roles(extract_palette(
            payload["pixels"], payload.get("count", 5)))
        extracted = True
    else:
        raw = payload.get("colors")
        if not isinstance(raw, list) \
                or any(not isinstance(c, dict) for c in raw):
            raise ValueError("look.palette_gate: give pixels or a "
                             "colors list of {name, hex, role, share}")
        colours = []
        for c in raw:
            rgb = parse_hex(c.get("hex"))
            colours.append({"name": str(c.get("name", "") or ""),
                            "hex": c.get("hex"),
                            "rgb": list(rgb) if rgb else None,
                            "role": c.get("role"),
                            "share": _num(c.get("share"))})
    if not PALETTE_MIN_COLORS <= len(colours) <= PALETTE_MAX_COLORS:
        _finding(findings, "palette-count", "error",
                 "%d لونًا، اللوحة تحمل %d..%d"
                 % (len(colours), PALETTE_MIN_COLORS, PALETTE_MAX_COLORS))
    names = [c["name"] for c in colours]
    if any(not n for n in names) or len(set(names)) != len(names):
        _finding(findings, "palette-names", "error",
                 "أسماء الألوان فارغة أو مكررة")
    roles = [c.get("role") for c in colours]
    if any(r not in PALETTE_ROLES for r in roles):
        _finding(findings, "palette-roles", "error",
                 "دور غير معروف في %r" % (roles,))
    for required in ("background", "text", "accent"):
        if required not in roles:
            _finding(findings, "palette-role-missing", "error",
                     "لا لون بدور %s" % required)
    labs = {}
    for c in colours:
        if c["rgb"] is None:
            _finding(findings, "palette-bad-hex", "error",
                     "اللون %r hex غير صالح %r" % (c["name"], c["hex"]))
        else:
            labs[c["name"]] = oklab(c["rgb"])
    shares = [c["share"] for c in colours]
    if any(s is None or s <= 0 for s in shares):
        _finding(findings, "palette-shares", "error",
                 "حصص الألوان ناقصة أو غير موجبة")
    elif abs(sum(shares) - 1.0) > PALETTE_SHARE_TOL:
        _finding(findings, "palette-shares-sum", "error",
                 "مجموع الحصص %.3f لا 1" % sum(shares))
    closest = None
    valid = [c for c in colours if c["name"] in labs]
    for i in range(len(valid)):
        for j in range(i + 1, len(valid)):
            a, b = labs[valid[i]["name"]], labs[valid[j]["name"]]
            dist = math.sqrt(sum((a[k] - b[k]) ** 2 for k in range(3)))
            if closest is None or dist < closest[0]:
                closest = (dist, valid[i]["name"], valid[j]["name"])
    if closest and closest[0] < PALETTE_DISTINCT_MIN:
        _finding(findings, "palette-too-close", "error",
                 "اللونان %r و%r على بعد OKLab %.3f — لون واحد عمليًا"
                 % (closest[1], closest[2], closest[0]))
    elif closest and closest[0] < PALETTE_DISTINCT_WARN:
        _finding(findings, "palette-close", "warning",
                 "أقرب لونين %r و%r على بعد OKLab %.3f"
                 % (closest[1], closest[2], closest[0]))
    by_role = {}
    for c in valid:
        by_role.setdefault(c["role"], c)
    contrasts = {}
    if "background" in by_role:
        bg = by_role["background"]["rgb"]
        if "text" in by_role:
            ratio = contrast_ratio(by_role["text"]["rgb"], bg)
            contrasts["text_on_background"] = round(ratio, 3)
            if ratio < PALETTE_TEXT_CONTRAST_MIN:
                _finding(findings, "palette-text-contrast", "error",
                         "تباين النص على الخلفية %.2f:1 تحت WCAG %.1f:1"
                         % (ratio, PALETTE_TEXT_CONTRAST_MIN))
        if "accent" in by_role:
            ratio = contrast_ratio(by_role["accent"]["rgb"], bg)
            contrasts["accent_on_background"] = round(ratio, 3)
            if ratio < PALETTE_ACCENT_CONTRAST_MIN:
                _finding(findings, "palette-accent-contrast", "error",
                         "تباين اللمسة على الخلفية %.2f:1 تحت %.1f:1"
                         % (ratio, PALETTE_ACCENT_CONTRAST_MIN))
    spread = None
    if labs:
        lightness = [lab[0] for lab in labs.values()]
        spread = round(max(lightness) - min(lightness), 4)
        if spread < PALETTE_SPREAD_MIN:
            _finding(findings, "palette-flat-lightness", "error",
                     "مدى الإضاءة OKLab %.2f — لا طرف داكن وفاتح"
                     % spread)
        elif spread < PALETTE_SPREAD_WARN:
            _finding(findings, "palette-narrow-lightness", "warning",
                     "مدى الإضاءة OKLab %.2f ضيق للتسلسل البصري"
                     % spread)
    measured = _sub(payload, "measured")
    if measured:
        for c in colours:
            actual = _num(measured.get(c["name"]))
            if actual is None:
                _finding(findings, "palette-measured-missing", "error",
                         "لا حصة مقاسة للون %r في الإطار" % c["name"])
            elif c["share"] is not None:
                drift = abs(actual - c["share"])
                if drift > PALETTE_MEASURED_MAX:
                    _finding(findings, "palette-measured-off", "error",
                             "حصة %r المقاسة %.3f والمُعلنة %.3f"
                             % (c["name"], actual, c["share"]))
                elif drift > PALETTE_MEASURED_WARN:
                    _finding(findings, "palette-measured-drift",
                             "warning",
                             "حصة %r تنحرف %.3f عن الإعلان"
                             % (c["name"], drift))
    extra = {"colors": colours, "extracted_from_pixels": extracted,
             "closest_pair_oklab": round(closest[0], 4)
             if closest else None,
             "lightness_spread": spread, "contrasts": contrasts}
    return _report("look.palette_gate", findings, extra,
                   "لوحة الألوان: %d لونًا%s"
                   % (len(colours),
                      " مستخرجة من البكسلات" if extracted else ""))


# ------------------------------------------------- 6) خياطة بانوراما

STITCH_MIN_SOURCES = 2
STITCH_OVERLAP_MIN = 0.15
STITCH_OVERLAP_WARN = 0.25
STITCH_REPROJ_WARN_PX = 1.0
STITCH_REPROJ_MAX_PX = 3.0
STITCH_SEAM_DIFF_WARN = 4.0
STITCH_SEAM_DIFF_MAX = 12.0
STITCH_BLEND_MIN_PX = 4
STITCH_BLEND_WARN_PX = 16
STITCH_COVERAGE_MIN = 0.999


def rect_union_area(rects):
    """مساحة اتحاد مستطيلات [x, y, w, h] بضغط الإحداثيات — دقيقة."""
    if not rects:
        return 0.0
    xs = sorted({r[0] for r in rects} | {r[0] + r[2] for r in rects})
    area = 0.0
    for i in range(len(xs) - 1):
        x0, x1 = xs[i], xs[i + 1]
        if x1 <= x0:
            continue
        spans = sorted((r[1], r[1] + r[3]) for r in rects
                       if r[0] <= x0 and r[0] + r[2] >= x1)
        covered, cur_lo, cur_hi = 0.0, None, None
        for lo, hi in spans:
            if cur_lo is None:
                cur_lo, cur_hi = lo, hi
            elif lo <= cur_hi:
                cur_hi = max(cur_hi, hi)
            else:
                covered += cur_hi - cur_lo
                cur_lo, cur_hi = lo, hi
        if cur_lo is not None:
            covered += cur_hi - cur_lo
        area += (x1 - x0) * covered
    return area


def place_panorama(sources, overlap_fraction=0.3):
    """ضَع مصادر في صف أفقي بتداخل معلوم من عرض الأضيق.

    يعيد (placements, plate_width, plate_height)؛ كل موضع
    ``{name, x, y, width, height}``.
    """
    if not 0.0 <= overlap_fraction < 1.0:
        raise ValueError("render.panorama_stitch: overlap_fraction "
                         "must be in [0, 1)")
    placements, x = [], 0.0
    for i, src in enumerate(sources):
        w, h = float(src["width"]), float(src["height"])
        if i:
            narrower = min(w, placements[-1]["width"])
            x = placements[-1]["x"] + placements[-1]["width"] \
                - overlap_fraction * narrower
        placements.append({"name": src.get("name", "src%d" % i),
                           "x": round(x, 3), "y": 0.0,
                           "width": w, "height": h})
    plate_w = max(p["x"] + p["width"] for p in placements)
    plate_h = max(p["height"] for p in placements)
    return placements, plate_w, plate_h


def panorama_stitch(payload):
    """بوابة بانوراما: تداخل كافٍ وخياطات مقاسة وتغطية لوحة كاملة.

    ``sources`` إما موضوعة (``x``/``y``) أو تُوضَع هنا بصف
    أفقي عبر ``overlap_fraction``. ``plate`` {width,height}
    اختياري وإلا من امتداد المواضع. ``seams`` قياسات اختيارية
    لكل وصلة: reproj_px/seam_diff/blend_px.
    """
    _require_dict(payload, "render.panorama_stitch")
    sources = payload.get("sources")
    if not isinstance(sources, list) \
            or any(not isinstance(s, dict) for s in sources):
        raise ValueError("render.panorama_stitch: sources must be a "
                         "list of {name, width, height, x?, y?}")
    findings = []
    for i, src in enumerate(sources):
        if _num(src.get("width")) is None \
                or _num(src.get("height")) is None \
                or src["width"] <= 0 or src["height"] <= 0:
            raise ValueError("render.panorama_stitch: source %d needs "
                             "positive width/height" % i)
    if len(sources) < STITCH_MIN_SOURCES:
        _finding(findings, "stitch-too-few", "error",
                 "%d مصدرًا، البانوراما تحتاج %d على الأقل"
                 % (len(sources), STITCH_MIN_SOURCES))
    names = [str(s.get("name", "") or "") for s in sources]
    if any(not n for n in names) or len(set(names)) != len(names):
        _finding(findings, "stitch-names", "error",
                 "أسماء المصادر فارغة أو مكررة")
    placed = all(_num(s.get("x")) is not None
                 and _num(s.get("y")) is not None for s in sources)
    if placed:
        placements = [{"name": s["name"], "x": float(s["x"]),
                       "y": float(s["y"]),
                       "width": float(s["width"]),
                       "height": float(s["height"])} for s in sources]
        plate_w = max(p["x"] + p["width"] for p in placements)
        plate_h = max(p["y"] + p["height"] for p in placements)
    else:
        placements, plate_w, plate_h = place_panorama(
            sources, _num(payload.get("overlap_fraction"))
            if _num(payload.get("overlap_fraction")) is not None
            else 0.3)
    plate = _sub(payload, "plate")
    if _num(plate.get("width")) is not None:
        plate_w = float(plate["width"])
    if _num(plate.get("height")) is not None:
        plate_h = float(plate["height"])
    for p in placements:
        if p["x"] < 0 or p["y"] < 0 \
                or p["x"] + p["width"] > plate_w + 0.001 \
                or p["y"] + p["height"] > plate_h + 0.001:
            _finding(findings, "stitch-outside-plate", "error",
                     "المصدر %r يخرج عن اللوحة" % p["name"])
    overlaps = []
    for a, b in zip(placements, placements[1:]):
        overlap_w = min(a["x"] + a["width"], b["x"] + b["width"]) \
            - max(a["x"], b["x"])
        overlap_h = min(a["y"] + a["height"], b["y"] + b["height"]) \
            - max(a["y"], b["y"])
        frac = max(0.0, overlap_w) / min(a["width"], b["width"]) \
            if overlap_h > 0 else 0.0
        overlaps.append(round(frac, 4))
        if frac < STITCH_OVERLAP_MIN:
            _finding(findings, "stitch-overlap-low", "error",
                     "تداخل %r و%r هو %.0f%% تحت حد %.0f%% للمحاذاة"
                     % (a["name"], b["name"], frac * 100,
                        STITCH_OVERLAP_MIN * 100))
        elif frac < STITCH_OVERLAP_WARN:
            _finding(findings, "stitch-overlap-thin", "warning",
                     "تداخل %r و%r هو %.0f%% — محاذاة هشة"
                     % (a["name"], b["name"], frac * 100))
    clipped = []
    for p in placements:
        x0, y0 = max(0.0, p["x"]), max(0.0, p["y"])
        x1 = min(plate_w, p["x"] + p["width"])
        y1 = min(plate_h, p["y"] + p["height"])
        if x1 > x0 and y1 > y0:
            clipped.append([x0, y0, x1 - x0, y1 - y0])
    coverage = rect_union_area(clipped) / (plate_w * plate_h) \
        if plate_w > 0 and plate_h > 0 else 0.0
    if coverage < STITCH_COVERAGE_MIN:
        _finding(findings, "stitch-uncovered", "error",
                 "المصادر تغطي %.2f%% من اللوحة — بكسلات عارية"
                 % (coverage * 100))
    seams = payload.get("seams")
    if seams is None:
        _finding(findings, "stitch-seams-unmeasured", "warning",
                 "لا قياسات خياطة (reproj/seam_diff/blend)")
    elif isinstance(seams, list):
        if len(seams) != max(0, len(placements) - 1):
            _finding(findings, "stitch-seam-count", "error",
                     "%d قياس خياطة لـ%d وصلة"
                     % (len(seams), len(placements) - 1))
        for i, seam in enumerate(seams):
            if not isinstance(seam, dict):
                continue
            reproj = _num(seam.get("reproj_px"))
            diff = _num(seam.get("seam_diff"))
            blend = _num(seam.get("blend_px"))
            if reproj is None or diff is None or blend is None:
                _finding(findings, "stitch-seam-unmeasured", "error",
                         "الوصلة %d ناقصة القياس" % i)
                continue
            if reproj > STITCH_REPROJ_MAX_PX:
                _finding(findings, "stitch-reproj-high", "error",
                         "خطأ إعادة إسقاط الوصلة %d هو %.2f px" % (i, reproj))
            elif reproj > STITCH_REPROJ_WARN_PX:
                _finding(findings, "stitch-reproj", "warning",
                         "خطأ إعادة إسقاط الوصلة %d هو %.2f px" % (i, reproj))
            if diff > STITCH_SEAM_DIFF_MAX:
                _finding(findings, "stitch-seam-diff-high", "error",
                         "فرق خياطة الوصلة %d هو %.1f — خط مرئي" % (i, diff))
            elif diff > STITCH_SEAM_DIFF_WARN:
                _finding(findings, "stitch-seam-diff", "warning",
                         "فرق خياطة الوصلة %d هو %.1f" % (i, diff))
            if blend < STITCH_BLEND_MIN_PX:
                _finding(findings, "stitch-blend-thin", "error",
                         "عرض مزج الوصلة %d هو %.0f px تحت حد %d"
                         % (i, blend, STITCH_BLEND_MIN_PX))
            elif blend < STITCH_BLEND_WARN_PX:
                _finding(findings, "stitch-blend", "warning",
                         "عرض مزج الوصلة %d هو %.0f px" % (i, blend))
    if payload.get("status") == "failed":
        _finding(findings, "stitch-failed", "error", "المهمة فاشلة")
    extra = {"placements": placements,
             "plate": {"width": plate_w, "height": plate_h},
             "overlaps": overlaps,
             "coverage": round(coverage, 6)}
    return _report("render.panorama_stitch", findings, extra,
                   "بانوراما: %d مصدرًا على لوحة %.0f×%.0f، تغطية %.2f%%"
                   % (len(placements), plate_w, plate_h,
                      coverage * 100))


# --------------------------------------------------- 7) تحسين SVG

SVG_RISKY_PLUGINS = ("removeViewBox", "cleanupIDs", "removeTitle",
                     "removeDimensions", "convertPathData",
                     "convertTransform", "collapseGroups", "mergePaths")
SVG_SAFE_PLUGINS = ("removeDoctype", "removeXMLProcInst",
                    "removeComments", "removeMetadata",
                    "removeEditorsNSData", "cleanupAttrs",
                    "cleanupNumericValues", "convertColors",
                    "removeEmptyAttrs", "removeEmptyContainers",
                    "removeUnusedNS", "sortAttrs", "removeDesc")
SVG_SAVINGS_WARN = 0.10
SVG_RENDER_DIFF_WARN = 1.0
SVG_RENDER_DIFF_MAX = 4.0
SVG_ELEMENT_DROP_WARN = 0.25

_NUMBER_RE = re.compile(r"-?\d+\.\d+|-?\d+\.|-?\.\d+")


def _round_numbers(text, precision):
    def repl(match):
        value = round(float(match.group(0)), precision)
        out = "%.*f" % (precision, value)
        # Strip trailing zeros only after a decimal point: at
        # precision 0 an unconditional rstrip would eat integer
        # zeros (10 -> "1") and turn -0 into a bare "-".
        if "." in out:
            out = out.rstrip("0").rstrip(".")
        return out if out not in ("-0", "", "-") else "0"
    return _NUMBER_RE.sub(repl, text)


def _shorten_hex(match):
    digits = match.group(1).lower()
    if digits[0] == digits[1] and digits[2] == digits[3] \
            and digits[4] == digits[5]:
        digits = digits[0] + digits[2] + digits[4]
    return "#" + digits


def optimize_svg(svg, precision=2):
    """حسّن SVG فعليًا: إزالة زوائد وتقصير أرقام وألوان.

    آمن بالبناء: لا يمس viewBox ولا المعرّفات ولا النصوص؛ يزيل
    التعليقات والبيانات الوصفية وإعلانات المحررات والسمات
    الافتراضية، ويقرّب أرقام ``d``/``points``/``transform`` إلى
    ``precision`` خانات، ويختصر ``#aabbcc`` إلى ``#abc``.
    """
    if not isinstance(svg, str) or "<svg" not in svg:
        raise ValueError("visual.svg_export: svg must be SVG text")
    if not isinstance(precision, int) or not 0 <= precision <= 6:
        raise ValueError("visual.svg_export: precision must be 0..6")
    out = svg
    out = re.sub(r"<\?xml[^>]*\?>", "", out)
    out = re.sub(r"<!DOCTYPE[^>]*(\[[^\]]*\])?\s*>", "", out,
                 flags=re.IGNORECASE)
    out = re.sub(r"<!--.*?-->", "", out, flags=re.DOTALL)
    out = re.sub(r"<metadata\b[^>]*>.*?</metadata\s*>", "", out,
                 flags=re.DOTALL | re.IGNORECASE)
    out = re.sub(r"<metadata\b[^>]*/>", "", out, flags=re.IGNORECASE)
    # سمات المحررات ونطاقاتها (inkscape:/sodipodi: وxmlns: لهما)
    out = re.sub(r"\s+(?:inkscape|sodipodi):[\w-]+=\"[^\"]*\"", "", out)
    out = re.sub(r"\s+xmlns:(?:inkscape|sodipodi)=\"[^\"]*\"", "", out)
    # سمات افتراضية لا تغيّر الرسم
    out = re.sub(r"\s+(?:opacity|fill-opacity|stroke-opacity)=\"1(?:\.0+)?\"",
                 "", out)
    out = re.sub(r"\s+visibility=\"visible\"", "", out)
    # تقريب أرقام المسارات والنقاط والتحويلات فقط
    def numeric_attr(match):
        return '%s="%s"' % (match.group(1),
                            _round_numbers(match.group(2), precision))
    out = re.sub(r"(?<![-\w])(d|points|transform|x|y|x1|y1|x2|y2|cx|cy"
                 r"|r|rx|ry|width|height)=\"([^\"]*)\"", numeric_attr, out)
    # اختصار الألوان السداسية
    out = re.sub(r"#([0-9a-fA-F]{6})\b", _shorten_hex, out)
    # مسافات: بين الوسوم وداخلها، دون مساس بنص العناصر
    out = re.sub(r">\s+<", "><", out)
    out = re.sub(r"[ \t]{2,}", " ", out)
    out = re.sub(r"\s+/>", "/>", out)
    out = out.strip()
    return out


def _svg_facts(svg):
    view_box = re.search(r"\bviewBox=\"([^\"]*)\"", svg)
    ids = sorted(re.findall(r"\bid=\"([^\"]*)\"", svg))
    texts = [t.strip() for t in
             re.findall(r"<text\b[^>]*>(.*?)</text\s*>", svg,
                        flags=re.DOTALL | re.IGNORECASE)]
    elements = len(re.findall(r"<[a-zA-Z][\w:.-]*", svg))
    return {"view_box": view_box.group(1) if view_box else None,
            "ids": ids, "texts": texts, "elements": elements}


def svg_export(payload):
    """بوابة تصدير SVG: تحسين فعلي يُصغّر ويُبقي ما يعتمد عليه الفيلم.

    المدخل ``svg`` نصًا؛ التحسين يجري هنا وتُقاس البايتات قبل/بعد،
    ويُتحقق من بقاء viewBox وكل معرّف وكل نص. ``plugins`` مُعلنة
    اختيارية تُحذَّر إن كانت خطرة، و``render_diff`` قياس اختياري.
    """
    _require_dict(payload, "visual.svg_export")
    svg = payload.get("svg")
    optimized = optimize_svg(svg, payload.get("precision", 2))
    findings = []
    before = len(svg.encode("utf-8"))
    after = len(optimized.encode("utf-8"))
    savings = (before - after) / before if before else 0.0
    facts_before, facts_after = _svg_facts(svg), _svg_facts(optimized)
    if facts_before["view_box"] is None:
        _finding(findings, "svg-no-viewbox", "error",
                 "لا viewBox في الأصل — التصدير بلا مقياس")
    elif facts_after["view_box"] != facts_before["view_box"]:
        _finding(findings, "svg-viewbox-changed", "error",
                 "تغيّر viewBox أثناء التحسين")
    lost_ids = [i for i in facts_before["ids"]
                if i not in facts_after["ids"]]
    if lost_ids:
        _finding(findings, "svg-ids-lost", "error",
                 "معرّفات فُقدت: %s" % ", ".join(lost_ids))
    if facts_after["texts"] != facts_before["texts"]:
        _finding(findings, "svg-text-changed", "error",
                 "نصوص SVG تغيّرت أثناء التحسين")
    if facts_before["elements"]:
        drop = 1.0 - facts_after["elements"] / facts_before["elements"]
        if drop > SVG_ELEMENT_DROP_WARN:
            _finding(findings, "svg-elements-gutted", "warning",
                     "فُقد %.0f%% من العناصر" % (drop * 100))
    if savings <= 0:
        _finding(findings, "svg-no-savings", "error",
                 "التحسين لم يُصغّر الملف (%d ← %d بايت)"
                 % (before, after))
    elif savings < SVG_SAVINGS_WARN:
        _finding(findings, "svg-savings-thin", "warning",
                 "توفير %.1f%% فقط" % (savings * 100))
    plugins = payload.get("plugins") or []
    if isinstance(plugins, list):
        for plugin in plugins:
            if plugin in SVG_RISKY_PLUGINS:
                _finding(findings, "svg-risky-plugin", "warning",
                         "إضافة خطرة مُعلنة: %s" % plugin)
            elif plugin not in SVG_SAFE_PLUGINS:
                _finding(findings, "svg-unknown-plugin", "warning",
                         "إضافة غير معروفة مُعلنة: %s" % plugin)
    render_diff = _num(payload.get("render_diff"))
    if render_diff is None:
        _finding(findings, "svg-render-unmeasured", "warning",
                 "فرق الرسم بعد التحسين غير مقاس")
    elif render_diff > SVG_RENDER_DIFF_MAX:
        _finding(findings, "svg-render-diff-high", "error",
                 "فرق رسم %.1f فوق حد %.0f"
                 % (render_diff, SVG_RENDER_DIFF_MAX))
    elif render_diff > SVG_RENDER_DIFF_WARN:
        _finding(findings, "svg-render-diff", "warning",
                 "فرق رسم %.1f فوق خط %.0f"
                 % (render_diff, SVG_RENDER_DIFF_WARN))
    extra = {"optimized_svg": optimized,
             "before_bytes": before, "after_bytes": after,
             "savings_fraction": round(savings, 4),
             "view_box": facts_after["view_box"],
             "ids_preserved": not lost_ids,
             "texts_preserved":
                 facts_after["texts"] == facts_before["texts"],
             "elements_before": facts_before["elements"],
             "elements_after": facts_after["elements"]}
    return _report("visual.svg_export", findings, extra,
                   "تصدير SVG: %d ← %d بايت (توفير %.1f%%)"
                   % (before, after, savings * 100))


# ------------------------------------------------- 8) أطلس MaxRects

ATLAS_MAX_SIDE = 8192
ATLAS_MAX_PADDING = 32
ATLAS_MIN_SPRITES = 2
ATLAS_OCCUPANCY_WARN = 0.60
ATLAS_OCCUPANCY_MIN = 0.35


def _rects_overlap(a, b):
    return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] \
        and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]


def _split_free(free, placed):
    """قسّم كل مستطيل حر يتقاطع مع الموضوع إلى بقايا حوله، ثم قلّم
    المحتوى داخل غيره. قلب خوارزمية MaxRects."""
    out = []
    for rect in free:
        if not _rects_overlap(rect, placed):
            out.append(rect)
            continue
        x, y, w, h = rect
        px, py, pw, ph = placed
        if px > x:                       # شريط أيسر
            out.append([x, y, px - x, h])
        if px + pw < x + w:              # شريط أيمن
            out.append([px + pw, y, x + w - (px + pw), h])
        if py > y:                       # شريط علوي
            out.append([x, y, w, py - y])
        if py + ph < y + h:              # شريط سفلي
            out.append([x, py + ph, w, y + h - (py + ph)])
    pruned = []
    for i, rect in enumerate(out):
        if rect[2] <= 0 or rect[3] <= 0:
            continue
        contained = False
        for j, other in enumerate(out):
            if i == j:
                continue
            if rect[0] >= other[0] and rect[1] >= other[1] \
                    and rect[0] + rect[2] <= other[0] + other[2] \
                    and rect[1] + rect[3] <= other[1] + other[3] \
                    and (rect != other or j < i):
                contained = True
                break
        if not contained:
            pruned.append(rect)
    return pruned


def maxrects_pack(sprites, width, height, padding=2,
                  allow_rotation=False):
    """رصّ MaxRects best-area-fit حقيقي.

    ``sprites`` قائمة ``{name, width, height}``. ترتيب حتمي:
    الأكبر مساحة أولًا (ثم الاسم). كل موضع يُختار في المستطيل
    الحر ذي أقل هدر مساحة، مع حشو ``padding`` حول كل sprite
    (يُحتسب في البصمة ولا في مساحة الـ sprite)، وrotation
    اختياري 90°. يعيد (placements, unplaced)؛ الموضع
    ``{name, x, y, width, height, rotated}`` بأبعاد ما بعد التدوير.
    """
    if not isinstance(sprites, list) \
            or any(not isinstance(s, dict) for s in sprites):
        raise ValueError("render.texture_atlas: sprites must be a "
                         "list of {name, width, height}")
    for i, sprite in enumerate(sprites):
        if _num(sprite.get("width")) is None \
                or _num(sprite.get("height")) is None \
                or sprite["width"] <= 0 or sprite["height"] <= 0:
            raise ValueError("render.texture_atlas: sprite %d needs "
                             "positive width/height" % i)
    order = sorted(sprites,
                   key=lambda s: (-(s["width"] * s["height"]),
                                  str(s.get("name", ""))))
    free = [[0, 0, width, height]]
    placements, unplaced = [], []
    for sprite in order:
        w, h = int(sprite["width"]), int(sprite["height"])
        orientations = [(w, h, False)]
        if allow_rotation and w != h:
            orientations.append((h, w, True))
        best = None
        for ow, oh, rotated in orientations:
            need_w, need_h = ow + padding, oh + padding
            for rect in free:
                if need_w <= rect[2] and need_h <= rect[3]:
                    waste = rect[2] * rect[3] - need_w * need_h
                    short = min(rect[2] - need_w, rect[3] - need_h)
                    key = (waste, short, rect[1], rect[0], rotated)
                    if best is None or key < best[0]:
                        best = (key, rect, ow, oh, rotated)
        if best is None:
            unplaced.append(str(sprite.get("name", "")))
            continue
        _, rect, ow, oh, rotated = best
        placed_box = [rect[0], rect[1], ow + padding, oh + padding]
        placements.append({"name": sprite.get("name"),
                           "x": rect[0], "y": rect[1],
                           "width": ow, "height": oh,
                           "rotated": rotated})
        free = _split_free(free, placed_box)
    placements.sort(key=lambda p: str(p["name"]))
    return placements, unplaced


def texture_atlas(payload):
    """بوابة أطلس: رصّ فعلي ثم حكم — داخل الحدود، بلا تداخل،
    إشغال حقيقي، وقوة-اثنين تُدّعى فقط إن صدقت.

    المدخل: ``sprites`` و``width``/``height`` للأطلس و
    ``padding`` و``allow_rotation`` و``power_of_two`` المُدّعى.
    """
    _require_dict(payload, "render.texture_atlas")
    sprites = payload.get("sprites")
    width, height = _num(payload.get("width")), _num(payload.get("height"))
    if width is None or height is None or width <= 0 or height <= 0:
        raise ValueError("render.texture_atlas: atlas width/height "
                         "must be positive")
    width, height = int(width), int(height)
    padding = payload.get("padding", 2)
    if _num(padding) is None or padding < 0:
        raise ValueError("render.texture_atlas: padding must be >= 0")
    padding = int(padding)
    findings = []
    if max(width, height) > ATLAS_MAX_SIDE:
        _finding(findings, "atlas-too-large", "error",
                 "جانب أطلس %d فوق حد %d"
                 % (max(width, height), ATLAS_MAX_SIDE))
    if padding > ATLAS_MAX_PADDING:
        _finding(findings, "atlas-padding", "error",
                 "حشو %d فوق حد %d" % (padding, ATLAS_MAX_PADDING))
    if isinstance(sprites, list) and len(sprites) < ATLAS_MIN_SPRITES:
        _finding(findings, "atlas-too-few", "error",
                 "%d sprite، الأطلس يحتاج %d على الأقل"
                 % (len(sprites), ATLAS_MIN_SPRITES))
    names = [str(s.get("name", "") or "") for s in sprites] \
        if isinstance(sprites, list) else []
    if any(not n for n in names) or len(set(names)) != len(names):
        _finding(findings, "atlas-names", "error",
                 "أسماء الـ sprites فارغة أو مكررة")
    placements, unplaced = maxrects_pack(
        sprites, width, height, padding,
        bool(payload.get("allow_rotation")))
    if unplaced:
        _finding(findings, "atlas-unplaced", "error",
                 "لم تُرصّ: %s — كبّر الأطلس أو قسّمه"
                 % ", ".join(unplaced))
    # تحقق مستقل من الناتج: حدود وتداخل مع الحشو
    for p in placements:
        if p["x"] < 0 or p["y"] < 0 \
                or p["x"] + p["width"] > width \
                or p["y"] + p["height"] > height:
            _finding(findings, "atlas-outside", "error",
                     "الـ sprite %r خارج الأطلس" % p["name"])
    for i in range(len(placements)):
        for j in range(i + 1, len(placements)):
            a, b = placements[i], placements[j]
            box_a = [a["x"], a["y"], a["width"] + padding,
                     a["height"] + padding]
            box_b = [b["x"], b["y"], b["width"] + padding,
                     b["height"] + padding]
            if _rects_overlap(box_a, box_b):
                _finding(findings, "atlas-overlap", "error",
                         "تداخل/نزيف بين %r و%r" % (a["name"], b["name"]))
    used = sum(p["width"] * p["height"] for p in placements)
    occupancy = used / (width * height) if width * height else 0.0
    if not unplaced and occupancy < ATLAS_OCCUPANCY_MIN:
        _finding(findings, "atlas-occupancy-low", "error",
                 "إشغال %.0f%% تحت حد %.0f%% — ذاكرة GPU مهدرة"
                 % (occupancy * 100, ATLAS_OCCUPANCY_MIN * 100))
    elif occupancy < ATLAS_OCCUPANCY_WARN:
        _finding(findings, "atlas-occupancy", "warning",
                 "إشغال %.0f%% تحت %.0f%%"
                 % (occupancy * 100, ATLAS_OCCUPANCY_WARN * 100))
    def _is_pot(v):
        return v > 0 and (v & (v - 1)) == 0
    pot = _is_pot(width) and _is_pot(height)
    if payload.get("power_of_two") and not pot:
        _finding(findings, "atlas-pot-false", "error",
                 "ادُّعيت قوة-اثنين والأطلس %dx%d" % (width, height))
    elif not pot:
        _finding(findings, "atlas-not-pot", "warning",
                 "الأطلس %dx%d ليس قوة-اثنين" % (width, height))
    extra = {"placements": placements, "unplaced": unplaced,
             "occupancy": round(occupancy, 4),
             "atlas": {"width": width, "height": height},
             "padding": padding, "power_of_two": pot}
    return _report("render.texture_atlas", findings, extra,
                   "أطلس %dx%d: رُصّ %d/%d، إشغال %.0f%%"
                   % (width, height, len(placements),
                      len(sprites) if isinstance(sprites, list) else 0,
                      occupancy * 100))


# ------------------------------------------------------ 9) ARAP

ARAP_MIN_VERTICES = 4
ARAP_MIN_HANDLES = 2
ARAP_MAX_VERTICES = 256
ARAP_HANDLE_TOL = 0.01
ARAP_STRAIN_WARN = 0.20
ARAP_STRAIN_MAX = 0.45
ARAP_MEAN_STRAIN_WARN = 0.05
ARAP_MEAN_STRAIN_MAX = 0.12
ARAP_AREA_WARN = (0.75, 1.35)
ARAP_AREA_MAX = (0.55, 1.80)


def grid_mesh(cols, rows, dx=40.0, dy=40.0):
    """شبكة مثلثات منتظمة: (vertices, triangles) بفهارس صف-أولًا."""
    if not isinstance(cols, int) or not isinstance(rows, int) \
            or cols < 2 or rows < 2:
        raise ValueError("motion.arap_deform: cols/rows must be "
                         "integers >= 2")
    vertices = [[c * dx, r * dy] for r in range(rows)
                for c in range(cols)]
    triangles = []
    for r in range(rows - 1):
        for c in range(cols - 1):
            a = r * cols + c
            b, d = a + 1, a + cols
            triangles.append([a, b, d])
            triangles.append([b, d + 1, d])
    return vertices, triangles


def _mesh_edges(triangles):
    edges = {}
    for tri in triangles:
        for i in range(3):
            a, b = tri[i], tri[(i + 1) % 3]
            edges[(min(a, b), max(a, b))] = True
    return sorted(edges)


def _cotangent_weights(vertices, triangles):
    """أوزان cotangent لكل حافة (نصف مجموع cot الزاويتين المقابلتين)،
    مقصوصة من أسفل لتبقى مصفوفة لابلاس مستقرة."""
    weights = {}
    for tri in triangles:
        for i in range(3):
            k = tri[i]
            a, b = tri[(i + 1) % 3], tri[(i + 2) % 3]
            va = [vertices[a][d] - vertices[k][d] for d in range(2)]
            vb = [vertices[b][d] - vertices[k][d] for d in range(2)]
            cross = va[0] * vb[1] - va[1] * vb[0]
            dot = va[0] * vb[0] + va[1] * vb[1]
            cot = dot / cross if cross != 0 else 0.0
            key = (min(a, b), max(a, b))
            weights[key] = weights.get(key, 0.0) + 0.5 * cot
    return {key: max(0.01, min(10.0, w)) for key, w in weights.items()}


def _solve_dense(matrix, rhs_x, rhs_y):
    """حلّ Ax=b بمحورين (x وy) بإقصاء غاوس مع محور جزئي."""
    n = len(matrix)
    aug = [list(matrix[i]) + [rhs_x[i], rhs_y[i]] for i in range(n)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(aug[r][col]))
        if abs(aug[pivot][col]) < 1e-12:
            raise ValueError("motion.arap_deform: singular system — "
                             "mesh or handles do not pin the shape")
        aug[col], aug[pivot] = aug[pivot], aug[col]
        for row in range(col + 1, n):
            factor = aug[row][col] / aug[col][col]
            if factor:
                for k in range(col, n + 2):
                    aug[row][k] -= factor * aug[col][k]
    xs, ys = [0.0] * n, [0.0] * n
    for row in range(n - 1, -1, -1):
        sx = aug[row][n] - sum(aug[row][k] * xs[k]
                               for k in range(row + 1, n))
        sy = aug[row][n + 1] - sum(aug[row][k] * ys[k]
                                   for k in range(row + 1, n))
        xs[row] = sx / aug[row][row]
        ys[row] = sy / aug[row][row]
    return xs, ys


def arap_solve(vertices, triangles, handles, iterations=60):
    """حلّال ARAP مبسّط حقيقي: دوران محلي/حلّ عالمي متناوب.

    ``handles`` قاموس فهرس رأس ← [x, y] هدف مثبت تمامًا.
    المحلي: أفضل دوران لكل رأس من حوافه (زاوية قطبية مغلقة
    الصيغة في 2D). العالمي: نظام لابلاس بأوزان cotangent
    للرؤوس الحرة. التهيئة بإزاحة مقابض موزونة بعكس المسافة.
    يعيد (deformed, converged, iterations_run, max_move).
    """
    n = len(vertices)
    edges = _mesh_edges(triangles)
    weights = _cotangent_weights(vertices, triangles)
    neighbours = [[] for _ in range(n)]
    for a, b in edges:
        neighbours[a].append(b)
        neighbours[b].append(a)
    pinned = {int(k): [float(v[0]), float(v[1])]
              for k, v in handles.items()}
    # تهيئة: إزاحة IDW من المقابض
    deformed = []
    for i, vertex in enumerate(vertices):
        if i in pinned:
            deformed.append(list(pinned[i]))
            continue
        num_x = num_y = den = 0.0
        for idx, target in pinned.items():
            dist = math.hypot(vertex[0] - vertices[idx][0],
                              vertex[1] - vertices[idx][1]) + 1e-6
            w = 1.0 / (dist * dist)
            num_x += w * (target[0] - vertices[idx][0])
            num_y += w * (target[1] - vertices[idx][1])
            den += w
        deformed.append([vertex[0] + num_x / den,
                         vertex[1] + num_y / den])
    free = [i for i in range(n) if i not in pinned]
    free_index = {v: i for i, v in enumerate(free)}
    # مصفوفة لابلاس للرؤوس الحرة ثابتة عبر التكرارات
    matrix = [[0.0] * len(free) for _ in free]
    for a, b in edges:
        w = weights[(a, b)]
        if a in free_index:
            matrix[free_index[a]][free_index[a]] += w
            if b in free_index:
                matrix[free_index[a]][free_index[b]] -= w
        if b in free_index:
            matrix[free_index[b]][free_index[b]] += w
            if a in free_index:
                matrix[free_index[b]][free_index[a]] -= w
    scale = max(1.0, max(max(abs(v[0]), abs(v[1])) for v in vertices))
    converged, max_move, run = False, 0.0, 0
    for run in range(1, iterations + 1):
        # محلي: دوران كل رأس
        rotations = []
        for i in range(n):
            p00 = p01 = p10 = p11 = 0.0
            for j in neighbours[i]:
                w = weights[(min(i, j), max(i, j))]
                ex = vertices[i][0] - vertices[j][0]
                ey = vertices[i][1] - vertices[j][1]
                fx = deformed[i][0] - deformed[j][0]
                fy = deformed[i][1] - deformed[j][1]
                # P = Σ w (حافة مشوّهة)(حافة راحة)^T
                p00 += w * fx * ex
                p01 += w * fx * ey
                p10 += w * fy * ex
                p11 += w * fy * ey
            theta = math.atan2(p10 - p01, p00 + p11)
            rotations.append((math.cos(theta), math.sin(theta)))
        # عالمي: RHS من الدورانات + مساهمة المثبتات
        rhs_x = [0.0] * len(free)
        rhs_y = [0.0] * len(free)
        for a, b in edges:
            w = weights[(a, b)]
            ca, sa = rotations[a]
            cb, sb = rotations[b]
            c, s = 0.5 * (ca + cb), 0.5 * (sa + sb)
            ex = vertices[a][0] - vertices[b][0]
            ey = vertices[a][1] - vertices[b][1]
            bx = w * (c * ex - s * ey)
            by = w * (s * ex + c * ey)
            if a in free_index:
                rhs_x[free_index[a]] += bx
                rhs_y[free_index[a]] += by
            if b in free_index:
                rhs_x[free_index[b]] -= bx
                rhs_y[free_index[b]] -= by
        for a, b in edges:
            w = weights[(a, b)]
            if a in free_index and b in pinned:
                rhs_x[free_index[a]] += w * pinned[b][0]
                rhs_y[free_index[a]] += w * pinned[b][1]
            if b in free_index and a in pinned:
                rhs_x[free_index[b]] += w * pinned[a][0]
                rhs_y[free_index[b]] += w * pinned[a][1]
        if free:
            xs, ys = _solve_dense(matrix, rhs_x, rhs_y)
        else:
            xs = ys = []
        max_move = 0.0
        for pos, vertex_idx in enumerate(free):
            max_move = max(max_move,
                           abs(xs[pos] - deformed[vertex_idx][0]),
                           abs(ys[pos] - deformed[vertex_idx][1]))
            deformed[vertex_idx] = [xs[pos], ys[pos]]
        if max_move < 1e-7 * scale:
            converged = True
            break
    return deformed, converged, run, max_move


def _signed_area(a, b, c):
    return 0.5 * ((b[0] - a[0]) * (c[1] - a[1])
                  - (b[1] - a[1]) * (c[0] - a[0]))


def arap_deform(payload):
    """بوابة تشويه ARAP: حلّ فعلي ثم قياس صلابة وانقلاب ومساحة.

    المدخل: ``vertices``+``triangles`` أو ``grid`` {cols,rows,dx,dy}،
    و``handles`` قاموس فهرس←[x,y] (أو قائمة {index, x, y}).
    يُحلّ التشويه هنا؛ المقابض تُحترم تمامًا بالبناء وتُقاس،
    وstrain الحواف وانقلاب المثلثات ونسب المساحة تُقاس من الهندسة.
    """
    _require_dict(payload, "motion.arap_deform")
    if payload.get("grid") is not None:
        grid = _sub(payload, "grid")
        vertices, triangles = grid_mesh(
            grid.get("cols"), grid.get("rows"),
            float(grid.get("dx", 40.0)), float(grid.get("dy", 40.0)))
    else:
        vertices = payload.get("vertices")
        triangles = payload.get("triangles")
        if not isinstance(vertices, list) \
                or not isinstance(triangles, list):
            raise ValueError("motion.arap_deform: give grid or "
                             "vertices+triangles")
    raw_handles = payload.get("handles")
    handles = {}
    if isinstance(raw_handles, dict):
        for key, value in raw_handles.items():
            handles[int(key)] = value
    elif isinstance(raw_handles, list):
        for item in raw_handles:
            if isinstance(item, dict):
                handles[int(item["index"])] = [item["x"], item["y"]]
    if not handles:
        raise ValueError("motion.arap_deform: handles must pin at "
                         "least %d vertices" % ARAP_MIN_HANDLES)
    findings = []
    n = len(vertices)
    if n < ARAP_MIN_VERTICES:
        _finding(findings, "arap-too-few-vertices", "error",
                 "%d رأسًا، الحد %d" % (n, ARAP_MIN_VERTICES))
    if n > ARAP_MAX_VERTICES:
        raise ValueError("motion.arap_deform: %d vertices over the "
                         "%d dense-solve cap — split the mesh"
                         % (n, ARAP_MAX_VERTICES))
    if len(handles) < ARAP_MIN_HANDLES:
        _finding(findings, "arap-too-few-handles", "error",
                 "%d مقبضًا، الحد %d — الشكل يدور بحرية"
                 % (len(handles), ARAP_MIN_HANDLES))
    for idx, target in handles.items():
        if not 0 <= idx < n or not isinstance(target, (list, tuple)) \
                or len(target) != 2 or _num(target[0]) is None \
                or _num(target[1]) is None:
            raise ValueError("motion.arap_deform: handle %r must be "
                             "a vertex index -> [x, y]" % (idx,))
    used = set()
    degenerate = 0
    for tri in triangles:
        if not isinstance(tri, (list, tuple)) or len(tri) != 3 \
                or any(not isinstance(v, int) or not 0 <= v < n
                       for v in tri):
            raise ValueError("motion.arap_deform: triangles must be "
                             "triples of vertex indices")
        used.update(tri)
        if abs(_signed_area(vertices[tri[0]], vertices[tri[1]],
                            vertices[tri[2]])) < 1e-9:
            degenerate += 1
    if degenerate:
        _finding(findings, "arap-degenerate", "error",
                 "%d مثلث منحلّ بلا مساحة" % degenerate)
    isolated = n - len(used)
    if isolated:
        _finding(findings, "arap-isolated", "error",
                 "%d رأس لا ينتمي لأي مثلث" % isolated)
    iterations = payload.get("iterations", 60)
    if not isinstance(iterations, int) or iterations < 1:
        raise ValueError("motion.arap_deform: iterations must be "
                         "a positive integer")
    deformed, converged, run, max_move = arap_solve(
        [[float(v[0]), float(v[1])] for v in vertices],
        [list(t) for t in triangles], handles, iterations)
    handle_error = max(
        math.hypot(deformed[i][0] - float(t[0]),
                   deformed[i][1] - float(t[1]))
        for i, t in handles.items())
    if handle_error < 1e-12:
        # Float noise from the solver (run 174 fix):
        # a sub-picometre residual is exactly zero.
        handle_error = 0.0
    if handle_error > ARAP_HANDLE_TOL:
        _finding(findings, "arap-handle-missed", "error",
                 "خطأ مقبض %.4f فوق حد %.2f"
                 % (handle_error, ARAP_HANDLE_TOL))
    strains = []
    for a, b in _mesh_edges(triangles):
        rest = math.hypot(vertices[a][0] - vertices[b][0],
                          vertices[a][1] - vertices[b][1])
        if rest > 0:
            now = math.hypot(deformed[a][0] - deformed[b][0],
                             deformed[a][1] - deformed[b][1])
            strains.append(abs(now - rest) / rest)
    max_strain = max(strains) if strains else 0.0
    mean_strain = sum(strains) / len(strains) if strains else 0.0
    if max_strain > ARAP_STRAIN_MAX:
        _finding(findings, "arap-strain-high", "error",
                 "أقصى strain حواف %.0f%% فوق حد %.0f%%"
                 % (max_strain * 100, ARAP_STRAIN_MAX * 100))
    elif max_strain > ARAP_STRAIN_WARN:
        _finding(findings, "arap-strain", "warning",
                 "أقصى strain حواف %.0f%%" % (max_strain * 100))
    if mean_strain > ARAP_MEAN_STRAIN_MAX:
        _finding(findings, "arap-mean-strain-high", "error",
                 "متوسط strain %.0f%% فوق حد %.0f%%"
                 % (mean_strain * 100, ARAP_MEAN_STRAIN_MAX * 100))
    elif mean_strain > ARAP_MEAN_STRAIN_WARN:
        _finding(findings, "arap-mean-strain", "warning",
                 "متوسط strain %.0f%%" % (mean_strain * 100))
    flips, ratios = 0, []
    for tri in triangles:
        rest_area = _signed_area(vertices[tri[0]], vertices[tri[1]],
                                 vertices[tri[2]])
        now_area = _signed_area(deformed[tri[0]], deformed[tri[1]],
                                deformed[tri[2]])
        if rest_area != 0:
            ratios.append(now_area / rest_area)
            if now_area * rest_area < 0:
                flips += 1
    if flips:
        _finding(findings, "arap-flips", "error",
                 "%d مثلث انقلب — الشبكة مطوية على نفسها" % flips)
    area_lo = min(ratios) if ratios else None
    area_hi = max(ratios) if ratios else None
    if area_lo is not None and (area_lo < ARAP_AREA_MAX[0]
                                or area_hi > ARAP_AREA_MAX[1]):
        _finding(findings, "arap-area-extreme", "error",
                 "نسب مساحة %.2f..%.2f خارج %.2f..%.2f"
                 % (area_lo, area_hi, ARAP_AREA_MAX[0],
                    ARAP_AREA_MAX[1]))
    elif area_lo is not None and (area_lo < ARAP_AREA_WARN[0]
                                  or area_hi > ARAP_AREA_WARN[1]):
        _finding(findings, "arap-area-thin", "warning",
                 "نسب مساحة %.2f..%.2f — قرص أو انتفاخ"
                 % (area_lo, area_hi))
    if not converged:
        _finding(findings, "arap-not-converged", "warning",
                 "الحلّ لم يتقارب في %d تكرارًا (أقصى حركة %.4f)"
                 % (run, max_move))
    extra = {"deformed": [[round(x, 4), round(y, 4)]
                          for x, y in deformed],
             "vertices": n, "triangles": len(triangles),
             "handles": {str(k): [float(v[0]), float(v[1])]
                         for k, v in handles.items()},
             "handle_error": round(handle_error, 6),
             "max_strain": round(max_strain, 4),
             "mean_strain": round(mean_strain, 4),
             "flipped_triangles": flips,
             "area_ratio_min": round(area_lo, 4)
             if area_lo is not None else None,
             "area_ratio_max": round(area_hi, 4)
             if area_hi is not None else None,
             "converged": converged, "iterations_run": run}
    return _report("motion.arap_deform", findings, extra,
                   "ARAP: %d رأسًا، %d مقبضًا، أقصى strain %.1f%%، "
                   "انقلابات %d"
                   % (n, len(handles), max_strain * 100, flips))


# ---------------------------------------------------------- ربط السجل

HANDLERS = {
    "audio.health": audio_health,
    "text.word_alignment": word_alignment,
    "audio.loudnorm_job": loudnorm_job,
    "render.tiled_upscale": tiled_upscale,
    "look.palette_gate": palette_gate,
    "render.panorama_stitch": panorama_stitch,
    "visual.svg_export": svg_export,
    "render.texture_atlas": texture_atlas,
    "motion.arap_deform": arap_deform,
}
INFO = {
    "audio.health": ("افحص صحة المكس: جهارة وذروة وقصّ وصمت وتوازن",
                     "film, sample_rate, loudness_lufs?, true_peak_db?, "
                     "samples?, bounce?"),
    "text.word_alignment": ("احكم على محاذاة كلمات ضد نصها وثقتها",
                            "transcript, tokens[], duration_s, "
                            "sample_rate?"),
    "audio.loudnorm_job": ("قرّر تطبيع جهارة EBU R128 وتحقق من ناتجه",
                           "measured{input_i,input_tp,input_lra,"
                           "input_thresh}, target?, declared?, output?"),
    "render.tiled_upscale": ("احسب شبكة تكبير مبلَّط واحكم على خياطتها",
                             "source{width,height}, scale, tile, "
                             "tile_pad, measured?, output?"),
    "look.palette_gate": ("استخرج لوحة من بكسلات أو احكم على مُعلنة "
                          "بـ OKLab وتباين WCAG",
                          "pixels[]+count? أو colors[], measured?"),
    "render.panorama_stitch": ("ضَع مصادر بانوراما واحكم على تداخلها "
                               "وخياطتها وتغطيتها",
                               "sources[], overlap_fraction?, plate?, "
                               "seams[]?"),
    "visual.svg_export": ("حسّن SVG فعليًا وأثبت بقاء viewBox والنصوص",
                          "svg, precision?, plugins[]?, render_diff?"),
    "render.texture_atlas": ("ارصّ sprites بـ MaxRects واحكم على الأطلس",
                             "sprites[], width, height, padding?, "
                             "allow_rotation?"),
    "motion.arap_deform": ("شوّه شبكة مثلثات بحلّال ARAP ومقابض مثبتة",
                           "grid{cols,rows} أو vertices+triangles, "
                           "handles, iterations?"),
}
