"""تحليل لقطة تلقائيًا من صورة PNG: سطوع وتباين وتشبع وتكوين.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذج
kosif-one (kosif199022-jpg/kosif-one @ 2529473f — ملف
``tools/kosif-mimic/scripts/mm_analyze.py`` و``tools/kosif-one/
scripts/plan.py``: تحليل الصور والفيديو التلقائي — نموذج
فقط، لا نسخ حرفي ولا استيراد):

المدخل
------
بايتات PNG (``bytes``) — تُقرأ بـ Pillow 10.2.0 المثبّت
(``PIL.Image``؛ الاعتماد الوحيد خارج المكتبة القياسية).
الصور الكبيرة تُصغَّر إلى 512 بكسل كحد أقصى للبعد الأطول
قبل التحليل (LANCZOS)؛ الصور الأصغر تُحلَّل كما هي.

الخرج
-----
خطة ``shot_analysis_plan`` ثم تقرير ``shot_analysis_report``:

* ``brightness_mean`` / ``brightness_std``: متوسط سطوع الصورة
  وانحرافه المعياري (0–255، إضاءة BT.601).
* ``contrast``: التباين = الانحراف المعياري للإضاءة (0–255).
* ``saturation_mean``: متوسط التشبع اللوني (0–1، قناة S من HSV).
* ``thirds_grid``: متوسط السطوع على شبكة الأثلاث 3×3
  (صفوف من الأعلى، أعمدة من اليسار)، كل خلية 0–255.
* ``text_band``: الشريط الأوسط (الثلث الأوسط من الارتفاع،
  بكامل العرض) — متوسطه وانحرافه، وحكم ``text_safe``:
  آمن للنص العربي إن كان الشريط متجانسًا (انحراف ≤ 35) فلا
  يضيع الحرف في نسيج الخلفية، ومتوسطه بين 40 و215 فلا يكون
  مسحوقًا في السواد ولا محروقًا في البياض؛ وإلا فغير آمن
  مع ذكر السبب.
* بوابات تحذير (لا تمنع التسليم وحدها): صورة مظلمة جدًا
  (المتوسط < 25)، محروقة (المتوسط > 235)، أحادية اللون
  (متوسط التشبع < 0.05).

القيود
------
* PNG فقط؛ أي بايتات أخرى ترفض بـ ``ValueError`` بأدب.
* التحليل إحصائي على بكسلات الصورة نفسها: لا كشف وجوه ولا
  كشف حواف ولا قراءة محتوى — لا يُستنتج موضوع اللقطة.
* لا تستورد هذه الوحدة أي وحدة وردة أخرى (مستقلة تمامًا).
* بيانات الاختبار تركيبية فقط (صور PNG مولّدة بـ PIL داخل
  الاختبار نفسه).

طريقة القبول
-----------
``python3 -m unittest tests.test_shot_analysis -v`` من جذر
المستودع؛ كل الاختبارات تمر، و``examples/shot_analysis_demo.json``
حتمي (نفس sha256 عند التشغيل مرتين).
"""

import io
import math

from PIL import Image

SHOT_ANALYSIS_KIND = "white-rose-shot-analysis/1"
CAPABILITY = "visual.shot_analysis"

_MAX_DIM = 512  # أكبر بعد قبل التحليل (تصغير LANCZOS حتمي)
_PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

# عتبات البوابات (موثّقة هنا؛ أرقام الوردة لا النموذج).
TOO_DARK_MEAN = 25.0
BLOWN_MEAN = 235.0
MONOCHROME_SAT = 0.05
TEXT_BAND_MAX_STD = 35.0
TEXT_BAND_MIN_MEAN = 40.0
TEXT_BAND_MAX_MEAN = 215.0

_FINDING_CODES = ("too-dark", "blown-out", "monochrome",
                  "text-band-busy", "text-band-too-dark",
                  "text-band-too-bright")


def _load_image(png_bytes):
    """افتح بايتات PNG كصورة RGB؛ بايتات غير PNG ترفض بأدب."""
    if not isinstance(png_bytes, (bytes, bytearray)):
        raise ValueError("shot_analysis: png_bytes must be bytes")
    data = bytes(png_bytes)
    if len(data) < 8 or data[:8] != _PNG_SIGNATURE:
        raise ValueError("shot_analysis: not a PNG image "
                         "(bad PNG signature)")
    try:
        image = Image.open(io.BytesIO(data))
        image.load()
    except Exception as exc:
        raise ValueError("shot_analysis: unreadable PNG (%s)" % exc)
    if image.format != "PNG":
        raise ValueError("shot_analysis: not a PNG image "
                         "(format %s)" % image.format)
    return image.convert("RGB")


def _downsample(image):
    """صغّر الصورة الكبيرة إلى 512 كحد أقصى؛ الصغيرة كما هي."""
    width, height = image.size
    longest = max(width, height)
    if longest <= _MAX_DIM:
        return image
    scale = _MAX_DIM / float(longest)
    return image.resize((max(1, round(width * scale)),
                         max(1, round(height * scale))),
                        Image.LANCZOS)


def _mean_std(values):
    """متوسط وانحراف معياري (مجتمع) لقائمة أرقام."""
    n = len(values)
    mean = sum(values) / n
    var = sum((v - mean) ** 2 for v in values) / n
    return mean, math.sqrt(var)


def _luminance(rgb):
    """إضاءة BT.601 لبكسل (R, G, B)."""
    r, g, b = rgb
    return 0.299 * r + 0.587 * g + 0.114 * b


def shot_analysis_plan(png_bytes):
    """حلّل بايتات PNG إلى خطة تحليل لقطة (قاموس جاهز لـ JSON)."""
    image = _downsample(_load_image(png_bytes))
    width, height = image.size
    pixels = list(image.getdata())
    lums = [_luminance(p) for p in pixels]
    mean, std = _mean_std(lums)

    hsv = image.convert("HSV")
    sats = [p[1] / 255.0 for p in hsv.getdata()]
    sat_mean, _sat_std = _mean_std(sats)

    # شبكة الأثلاث 3×3: متوسط السطوع في كل خلية.
    grid = []
    for row in range(3):
        y0 = row * height // 3
        y1 = (row + 1) * height // 3
        grid_row = []
        for col in range(3):
            x0 = col * width // 3
            x1 = (col + 1) * width // 3
            cell = [lums[y * width + x]
                    for y in range(y0, y1)
                    for x in range(x0, x1)]
            grid_row.append(round(sum(cell) / len(cell), 2))
        grid.append(grid_row)

    # الشريط الأوسط: الثلث الأوسط من الارتفاع بكامل العرض.
    band = [lums[y * width + x]
            for y in range(height // 3, 2 * height // 3)
            for x in range(width)]
    band_mean, band_std = _mean_std(band)
    reasons = []
    if band_std > TEXT_BAND_MAX_STD:
        reasons.append("busy")
    if band_mean < TEXT_BAND_MIN_MEAN:
        reasons.append("too-dark")
    if band_mean > TEXT_BAND_MAX_MEAN:
        reasons.append("too-bright")
    text_safe = not reasons

    return {"kind": SHOT_ANALYSIS_KIND,
            "capability": CAPABILITY,
            "width": width, "height": height,
            "pixel_count": len(pixels),
            "brightness_mean": round(mean, 2),
            "brightness_std": round(std, 2),
            "contrast": round(std, 2),
            "saturation_mean": round(sat_mean, 4),
            "thirds_grid": grid,
            "text_band": {"mean": round(band_mean, 2),
                          "std": round(band_std, 2),
                          "safe": text_safe,
                          "reasons": reasons}}


def _require_plan(plan):
    if (not isinstance(plan, dict)
            or plan.get("kind") != SHOT_ANALYSIS_KIND
            or "brightness_mean" not in plan
            or "text_band" not in plan):
        raise ValueError("not a shot_analysis_plan dict")


def shot_analysis_check(plan):
    """افحص خطة تحليل لقطة؛ التحذيرات تُسجَّل ولا تمنع التسليم.

    بوابات: مظلمة جدًا، محروقة، أحادية اللون، وشريط نص غير
    آمن (مزدحم أو مظلم أو ساطع جدًا). لا أخطاء هنا — التحليل
    نفسه لا يفشل إن كانت الصورة صالحة.
    """
    _require_plan(plan)
    findings = []

    def add(code, message, hint):
        findings.append({"code": code, "severity": "warning",
                         "message": message, "hint": hint})

    mean = plan["brightness_mean"]
    if mean < TOO_DARK_MEAN:
        add("too-dark",
            "image is very dark (mean brightness %.1f < %.0f)"
            % (mean, TOO_DARK_MEAN),
            "brighten the shot or re-shoot with more light")
    if mean > BLOWN_MEAN:
        add("blown-out",
            "image is blown out (mean brightness %.1f > %.0f)"
            % (mean, BLOWN_MEAN),
            "reduce exposure; highlights carry no detail")
    if plan["saturation_mean"] < MONOCHROME_SAT:
        add("monochrome",
            "image is effectively monochrome (mean saturation "
            "%.3f < %.2f)" % (plan["saturation_mean"],
                              MONOCHROME_SAT),
            "colour grading will have little to work with")
    band = plan["text_band"]
    if not band["safe"]:
        if "busy" in band["reasons"]:
            add("text-band-busy",
                "middle band is busy (std %.1f > %.0f) — Arabic "
                "text will fight the background texture"
                % (band["std"], TEXT_BAND_MAX_STD),
                "pick a calmer background or darken the band "
                "behind the text")
        if "too-dark" in band["reasons"]:
            add("text-band-too-dark",
                "middle band is too dark (mean %.1f < %.0f) for "
                "readable Arabic text"
                % (band["mean"], TEXT_BAND_MIN_MEAN),
                "lighten the band or use light text with a "
                "backing plate")
        if "too-bright" in band["reasons"]:
            add("text-band-too-bright",
                "middle band is too bright (mean %.1f > %.0f) "
                "for readable Arabic text"
                % (band["mean"], TEXT_BAND_MAX_MEAN),
                "darken the band or use dark text with a "
                "backing plate")
    return {"ok": True, "errors": 0,
            "warnings": len(findings), "findings": findings}


def shot_analysis_report(plan):
    """تقرير الخطة: مقاييس + حكم منطقة النص + ملاحظات، جاهز لـ JSON."""
    _require_plan(plan)
    check = shot_analysis_check(plan)
    result = {"capability": CAPABILITY,
              "kind": SHOT_ANALYSIS_KIND,
              "width": plan["width"], "height": plan["height"],
              "pixel_count": plan["pixel_count"],
              "brightness_mean": plan["brightness_mean"],
              "brightness_std": plan["brightness_std"],
              "contrast": plan["contrast"],
              "saturation_mean": plan["saturation_mean"],
              "thirds_grid": plan["thirds_grid"],
              "text_band": plan["text_band"],
              "errors": check["errors"],
              "warnings": check["warnings"],
              "ok": check["ok"], "findings": check["findings"]}
    result["text"] = shot_analysis_text(plan)
    return result


def shot_analysis_text(plan):
    """سطور ملخصة: سطر للمقاييس وسطر لكل ملاحظة."""
    _require_plan(plan)
    check = shot_analysis_check(plan)
    band = plan["text_band"]
    verdict = ("منطقة نص آمنة" if band["safe"]
               else "منطقة نص غير آمنة (%s)"
               % ", ".join(band["reasons"]))
    lines = ["لقطة %dx%d: سطوع %.1f±%.1f، تباين %.1f، تشبع %.3f، "
             "%s" % (plan["width"], plan["height"],
                     plan["brightness_mean"],
                     plan["brightness_std"], plan["contrast"],
                     plan["saturation_mean"], verdict)]
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _shot_analysis_handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("shot_analysis needs a dict payload")
    if "png_bytes" in payload:
        data = payload["png_bytes"]
    elif "png_b64" in payload:
        import base64
        try:
            data = base64.b64decode(payload["png_b64"], validate=True)
        except Exception as exc:
            raise ValueError("shot_analysis: bad base64 (%s)" % exc)
    else:
        raise ValueError("shot_analysis needs {'png_bytes': ...} "
                         "or {'png_b64': ...}")
    return shot_analysis_report(shot_analysis_plan(data))


HANDLERS = {CAPABILITY: _shot_analysis_handler}
INFO = {
    CAPABILITY: ("حلّل لقطة من PNG: سطوع وتباين وتشبع وشبكة "
                 "أثلاث وحكم منطقة نص آمنة", "png_bytes"),
}
