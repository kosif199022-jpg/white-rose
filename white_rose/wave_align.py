"""محاذاة موجة صوت ±6 ثوانٍ: تأخير ملف صوت عن مرجع.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذجين
(نموذج فقط، لا نسخ حرفي ولا استيراد):

* mafateeh-al-tharwa ‏@ a182735f — فكرة محاذاة الموجة الصوتية
  بمقارنة مغلّف الطاقة عبر الارتباط المتقاطع.
* living-pen ‏@ c25b0f1 — شريحة مؤجلة من دمج القلم الحي
  (محاذاة ±6 ثوانٍ لمزامنة الكلمات مع الصوت الحقيقي).

المدخل: مسارا ملفي WAV ‏(16-bit PCM، أحادي أو ستيريو — الستيريو
يُدمَج بمتوسط القناتين) ومعدّلا عيّنة متساويان.
الخرج: خطة ``wave_align_plan`` تحمل ``delay_s`` (تأخير الملف
الهدف عن المرجع بالثواني؛ موجب يعني الهدف متأخر) و``confidence``
‏(0..1) وعلامة ``alignable``؛ و``wave_align_report``/``wave_align_text``
للتقرير والملخص العربي.

الطريقة: قراءة العيّنات بوحدة ``wave`` القياسية، حساب مغلّف
طاقة منخفض المعدل ‏(RMS كل 0.05 ثانية)، ثم ارتباط متقاطع ببايثون
خالص داخل نافذة ±6 ثوانٍ بعد طرح متوسط كل مغلّف. لا librosa
ولا FFT خارجي ولا أي مكتبة غير قياسية.

القيود وطريقة القبول:
* الملفان القصيران جدًا (مغلّف أقصر من 1.0 ثانية) أو الصامتان
  لا يُحاذَيان — تُرجَع نتيجة ``alignable=False`` مع السبب،
  لا رقم مختلق.
* ملف ليس WAV أو ليس 16-bit PCM أو بمعدل عيّنة مختلف عن
  المرجع يُرفَض بـ ``ValueError`` صريح.
* تطابق ضعيف (ثقة أقل من 0.30) يُرجَع غير قابل للمحاذاة
  بسبب ``weak-match``.
* القبول: تأخير معروف 2.5 ث يُكتشَف ضمن ±0.1 ث، وتأخير صفر
  يُكتشَف 0.0، والملف الصامت يُرجَع غير قابل للمحاذاة،
  وملف ليس WAV يُرفَض — كلها في ``tests/test_wave_align.py``.
* الدقة الزمنية محدودة بخطوة المغلّف (0.05 ث)؛ هذه محاذاة
  خشنة لمزامنة الكلمات لا محاذاة عيّنة-بعيّنة.
"""

import math
import wave

WAVE_ALIGN_KIND = "white-rose-wave-align/1"
CAPABILITY = "audio.wave_align"

WINDOW_S = 6.0          # نافذة البحث ±6 ثوانٍ
ENVELOPE_STEP_S = 0.05  # خطوة مغلّف الطاقة (20 هرتز)
MIN_ENVELOPE_S = 1.0    # أقصر مغلّف يُحاذَى
MIN_CONFIDENCE = 0.30   # أقل ثقة تُقبَل
_SILENCE_RMS = 1e-6     # تحتها يُعَدّ الملف صامتًا

_FINDING_CODES = ("too-short", "silent", "weak-match",
                  "low-confidence")


def _read_wav_mono(path):
    """اقرأ WAV ‏(16-bit PCM) → ‏(عيّنات أحادية float‏، معدل العيّنة).

    ملف ليس WAV أو ليس 16-bit ‏PCM‏ يرفع ``ValueError``.
    """
    try:
        reader = wave.open(path, "rb")
    except (wave.Error, EOFError, OSError) as exc:
        raise ValueError("wave_align: %r is not a readable WAV file "
                         "(%s)" % (path, exc))
    with reader:
        channels = reader.getnchannels()
        width = reader.getsampwidth()
        rate = reader.getframerate()
        frames = reader.getnframes()
        raw = reader.readframes(frames)
    if width != 2:
        raise ValueError("wave_align: %r is %d-bit, only 16-bit PCM "
                         "is supported" % (path, width * 8))
    if channels < 1:
        raise ValueError("wave_align: %r has no audio channels"
                         % path)
    if rate <= 0 or frames == 0:
        raise ValueError("wave_align: %r has no audio frames" % path)
    total = len(raw) // 2
    samples = []
    for i in range(0, total, channels):
        acc = 0
        for c in range(channels):
            value = raw[2 * (i + c)] | (raw[2 * (i + c) + 1] << 8)
            if value >= 32768:
                value -= 65536
            acc += value / 32768.0
        samples.append(acc / channels)
    return samples, rate


def _energy_envelope(samples, rate):
    """مغلّف طاقة: RMS كل 0.05 ثانية، مع طرح المتوسط لاحقًا."""
    step = max(1, int(round(rate * ENVELOPE_STEP_S)))
    envelope = []
    for start in range(0, len(samples), step):
        chunk = samples[start:start + step]
        if not chunk:
            break
        mean_sq = sum(x * x for x in chunk) / len(chunk)
        envelope.append(math.sqrt(mean_sq))
    return envelope


def _mean(values):
    return sum(values) / len(values) if values else 0.0


def _cross_correlate(env_a, env_b, max_lag):
    """ارتباط متقاطع مطبَّع داخل ±max_lag إطارًا.

    يعيد ‏(أفضل إزاحة، ثقته، ثاني أفضل ثقة بعيدًا عنه).
    """
    mean_a = _mean(env_a)
    mean_b = _mean(env_b)
    a = [x - mean_a for x in env_a]
    b = [x - mean_b for x in env_b]
    best_lag = 0
    best_corr = -2.0
    scores = {}
    for lag in range(-max_lag, max_lag + 1):
        dot = 0.0
        sum_a = 0.0
        sum_b = 0.0
        for i, av in enumerate(a):
            j = i + lag
            if 0 <= j < len(b):
                bv = b[j]
                dot += av * bv
                sum_a += av * av
                sum_b += bv * bv
        if sum_a <= 0.0 or sum_b <= 0.0:
            corr = 0.0
        else:
            corr = dot / math.sqrt(sum_a * sum_b)
        scores[lag] = corr
        if corr > best_corr:
            best_corr = corr
            best_lag = lag
    second = max((c for lag, c in scores.items()
                  if abs(lag - best_lag) > 1), default=0.0)
    return best_lag, best_corr, second


def find_delay(ref_path, target_path, window_s=WINDOW_S):
    """أوجد تأخير الهدف عن المرجع.

    يعيد قاموسًا: ``alignable`` و``delay_s`` (‏None‏ إن لم
    يُحاذَ) و``confidence`` و``reason`` ‏(‏None‏ إن حُوذِي)
    ومدتا الملفين ومعدل العيّنة. موجب ``delay_s`` يعني
    الهدف متأخر عن المرجع.
    """
    ref, ref_rate = _read_wav_mono(ref_path)
    target, target_rate = _read_wav_mono(target_path)
    if target_rate != ref_rate:
        raise ValueError("wave_align: sample rates differ (%d vs %d); "
                         "resampling is not supported"
                         % (ref_rate, target_rate))
    base = {"ref_duration_s": round(len(ref) / ref_rate, 3),
            "target_duration_s": round(len(target) / ref_rate, 3),
            "sample_rate": ref_rate,
            "window_s": float(window_s)}
    env_a = _energy_envelope(ref, ref_rate)
    env_b = _energy_envelope(target, ref_rate)
    env_dur = min(len(env_a), len(env_b)) * ENVELOPE_STEP_S
    if env_dur < MIN_ENVELOPE_S:
        return dict(base, alignable=False, delay_s=None,
                    confidence=0.0, reason="too-short",
                    reason_ar="الملفان قصيران جدًا للمحاذاة "
                              "(مغلّف أقصر من %.1f ثانية)"
                              % MIN_ENVELOPE_S)
    if max(env_a) <= _SILENCE_RMS or max(env_b) <= _SILENCE_RMS:
        return dict(base, alignable=False, delay_s=None,
                    confidence=0.0, reason="silent",
                    reason_ar="أحد الملفين صامت — لا طاقة تُقارَن")
    max_lag = int(round(window_s / ENVELOPE_STEP_S))
    lag, corr, second = _cross_correlate(env_a, env_b, max_lag)
    confidence = round(max(0.0, min(1.0, corr)), 3)
    if confidence < MIN_CONFIDENCE:
        return dict(base, alignable=False, delay_s=None,
                    confidence=confidence, reason="weak-match",
                    reason_ar="التطابق ضعيف (ثقة %.3f) — لا تأخير "
                              "موثوق" % confidence)
    return dict(base, alignable=True,
                delay_s=round(lag * ENVELOPE_STEP_S, 3),
                confidence=confidence,
                peak_margin=round(corr - second, 3),
                reason=None, reason_ar=None)


def wave_align_plan(ref_path, target_path, window_s=WINDOW_S):
    """خطّة محاذاة: نتيجة ``find_delay`` + نوع الخطة."""
    result = find_delay(ref_path, target_path, window_s)
    result["kind"] = WAVE_ALIGN_KIND
    result["capability"] = CAPABILITY
    result["ref_path"] = ref_path
    result["target_path"] = target_path
    return result


def _require_plan(plan):
    if (not isinstance(plan, dict)
            or plan.get("kind") != WAVE_ALIGN_KIND
            or "alignable" not in plan):
        raise ValueError("not a wave_align_plan dict")


def wave_align_check(plan):
    """افحص خطة محاذاة؛ غير القابل للمحاذاة خطأ يمنع التسليم."""
    _require_plan(plan)
    findings = []

    def add(code, severity, message, hint):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint})

    if not plan["alignable"]:
        add(plan.get("reason") or "not-alignable", "error",
            plan.get("reason_ar") or "files cannot be aligned",
            "use longer, non-silent recordings with shared content")
    elif plan["confidence"] < MIN_CONFIDENCE:
        add("low-confidence", "error",
            "confidence %.3f is under %.2f"
            % (plan["confidence"], MIN_CONFIDENCE),
            "use recordings with clearer shared energy")
    errors = sum(1 for f in findings if f["severity"] == "error")
    return {"ok": errors == 0, "errors": errors,
            "warnings": len(findings) - errors, "findings": findings}


def wave_align_report(plan):
    """تقرير الخطة: تأخير + ثقة + فحص، جاهز لـ JSON."""
    _require_plan(plan)
    check = wave_align_check(plan)
    result = {"capability": CAPABILITY,
              "kind": WAVE_ALIGN_KIND,
              "alignable": plan["alignable"],
              "delay_s": plan["delay_s"],
              "confidence": plan["confidence"],
              "reason": plan.get("reason"),
              "reason_ar": plan.get("reason_ar"),
              "ref_duration_s": plan["ref_duration_s"],
              "target_duration_s": plan["target_duration_s"],
              "sample_rate": plan["sample_rate"],
              "window_s": plan["window_s"],
              "errors": check["errors"],
              "warnings": check["warnings"],
              "ok": check["ok"], "findings": check["findings"]}
    if "peak_margin" in plan:
        result["peak_margin"] = plan["peak_margin"]
    result["text"] = wave_align_text(plan)
    return result


def wave_align_text(plan):
    """سطور ملخصة: سطر للخطة وسطر لكل ملاحظة."""
    _require_plan(plan)
    check = wave_align_check(plan)
    if plan["alignable"]:
        status = ("تأخير %.3f ثانية، ثقة %.3f"
                  % (plan["delay_s"], plan["confidence"]))
    else:
        status = "غير قابل للمحاذاة: %s" % plan.get("reason_ar")
    lines = ["محاذاة موجة: %s — %s"
             % (plan["ref_path"], status)]
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _wave_align_handler(payload):
    if not isinstance(payload, dict) or "ref_path" not in payload \
            or "target_path" not in payload:
        raise ValueError("wave_align needs {'ref_path': ..., "
                         "'target_path': ...}")
    window = payload.get("window_s", WINDOW_S)
    return wave_align_report(
        wave_align_plan(payload["ref_path"], payload["target_path"],
                        window))


HANDLERS = {CAPABILITY: _wave_align_handler}
INFO = {
    CAPABILITY: ("حاذِ موجة صوت مع مرجعها ±6 ثوانٍ — تأخير وثقة "
                 "من مغلّف الطاقة", "ref_path, target_path"),
}
