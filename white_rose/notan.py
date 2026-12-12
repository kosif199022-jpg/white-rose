"""النوتان: تجميع القيم وتوازن الكتل الداكنة والفاتحة من PNG.

قدرة ``visual.notan`` — فجوة موثقة: القدرات البصرية العشرون
(``visual.perspective`` و``visual.shot_analysis`` وغيرهما) لا
تختزل الصورة إلى كتل قيم قليلة ولا تقيس مركز جذبها، ودرس
النوتان في منهج الرسم محجوب (Bothwell & Mayfield) بلا تنفيذ.

المصدر المقروء كاملًا: Denman W. Ross, *A Theory of Pure
Design: Harmony, Balance, Rhythm* (Houghton, Mifflin, 1907؛
ملك عام، archive.org: theoryofpuredesi00rossuoft). القواعد
بكلماتنا (انظر ملف القواعد المرافق في حزمة الكتب): سلّم قيم
محايد من تسع درجات بين الأسود والأبيض (¶128)، تباينات
القيمة أزواجًا معدودة (¶129)، تضييق مدى القيم نحو قيمة
واحدة يزيد الانسجام لكن الإفراط رتابة (¶164، ¶167)،
التوازن الخفي مركزُ جذبِ نغمات يُقاس لا يُخمّن (¶178)،
والتبسيط قبل الإضافة (¶185–186). اسم «نوتان» من تقليد Dow
المدروس سابقًا في المنهج؛ التنفيذ هنا من الصفر.

المدخل: بايتات PNG + ``levels`` في {2,3,4,9} (9 = سلّم روس
الكامل) + ``mode``: ``scale`` عتبات ثابتة على سلّم 0–255،
أو ``adaptive`` عتبات بين أدنى/أعلى إضاءة فعلية.
الخرج: حصص كل مجموعة قيمة، نسبة الداكن/الفاتح، مركز الجذب
(ثقل = |الإضاءة − متوسط الصورة|، أي التباين ضد الأرضية)،
توازن يسار/يمين وأعلى/أسفل، خطأ التناظر المرآتي، تشظّي
الحدود، وحكم: متوازنة/مائلة/رتيبة/مشتتة. و``notan_png``
يعيد PNG مُبوستَرًا بنفس المقاس (قيم رمادية متساوية الخطوة).
Pillow فقط خارج القياسية، بلا شبكة، حتمي تمامًا.
"""

import io
import math

from PIL import Image

NOTAN_KIND = "white-rose-notan/1"
CAPABILITY = "visual.notan"
_PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
_MAX_DIM = 512
LEVELS_ALLOWED = (2, 3, 4, 9)
# أسماء سلّم روس التساعي من الأغمق للأفتح (¶128) — تسمية فقط.
ROSS_SCALE = ("Blk", "LD", "D", "HD", "M", "LLt", "Lt", "HLt", "Wt")
MONOTONY_SHARE = 0.92      # مجموعة واحدة تبتلع الصورة
BALANCE_OFFSET_MAX = 0.12  # بعد مركز الجذب عن المنتصف (مطبّع)
FRAGMENT_RATIO_MAX = 0.35  # نسبة حدود متجاورة مختلفة المجموعة
DOMINANT_MIN = 0.40        # كتلة غالبة واضحة (تبسيط ¶186)


def _load(png_bytes):
    if not isinstance(png_bytes, (bytes, bytearray)):
        raise ValueError("notan: png_bytes must be bytes")
    data = bytes(png_bytes)
    if len(data) < 8 or data[:8] != _PNG_SIGNATURE:
        raise ValueError("notan: not a PNG image (bad signature)")
    try:
        image = Image.open(io.BytesIO(data)); image.load()
    except Exception as exc:
        raise ValueError("notan: unreadable PNG (%s)" % exc)
    if image.format != "PNG":
        raise ValueError("notan: not a PNG image (format %s)" % image.format)
    image = image.convert("RGB")
    w, h = image.size
    if max(w, h) > _MAX_DIM:
        s = _MAX_DIM / float(max(w, h))
        image = image.resize((max(1, round(w * s)), max(1, round(h * s))),
                             Image.LANCZOS)
    return image


def _validate(levels, mode):
    if levels not in LEVELS_ALLOWED:
        raise ValueError("notan: levels must be one of %s" % (LEVELS_ALLOWED,))
    if mode not in ("scale", "adaptive"):
        raise ValueError("notan: mode must be 'scale' or 'adaptive'")


def _labels(png_bytes, levels, mode):
    _validate(levels, mode)
    image = _load(png_bytes)
    w, h = image.size
    lums = [0.299 * r + 0.587 * g + 0.114 * b for r, g, b in image.getdata()]
    lo, hi = (0.0, 255.0) if mode == "scale" else (min(lums), max(lums))
    if hi <= lo:
        hi = lo + 1.0
    labels = [min(levels - 1, int((v - lo) / (hi - lo) * levels)) for v in lums]
    return w, h, lums, labels


def notan_plan(png_bytes, levels=3, mode="scale"):
    """حلّل PNG إلى خطة نوتان (قاموس جاهز لـ JSON)."""
    w, h, lums, labels = _labels(png_bytes, levels, mode)
    n = len(labels)
    counts = [labels.count(i) for i in range(levels)]
    shares = [round(c / n, 4) for c in counts]
    mean = sum(lums) / n
    std = math.sqrt(sum((v - mean) ** 2 for v in lums) / n)
    # مركز الجذب: ثقل التباين ضد أرضية الصورة (متوسطها) — ¶172/178
    weights = [abs(v - mean) for v in lums]
    total_w = sum(weights)
    if total_w > 0:
        cx = sum(weights[y * w + x] * (x + 0.5) / w
                 for y in range(h) for x in range(w)) / total_w
        cy = sum(weights[y * w + x] * (y + 0.5) / h
                 for y in range(h) for x in range(w)) / total_w
    else:
        cx = cy = 0.5
    offset = math.hypot(cx - 0.5, cy - 0.5)
    half = w // 2
    left = sum(weights[y * w + x] for y in range(h) for x in range(half))
    right = sum(weights[y * w + x] for y in range(h) for x in range(half, w))
    top = sum(weights[y * w + x] for y in range(h // 2) for x in range(w))
    bottom = sum(weights[y * w + x] for y in range(h // 2, h) for x in range(w))
    def _bal(a, b):
        return round(1.0 - abs(a - b) / (a + b), 4) if (a + b) > 0 else 1.0
    # تناظر مرآتي أفقي + تشظي حدود
    sym = sum(abs(lums[y * w + x] - lums[y * w + (w - 1 - x)])
              for y in range(h) for x in range(w)) / n / 255.0
    edges = diff = 0
    for y in range(h):
        for x in range(w):
            if x + 1 < w:
                edges += 1; diff += labels[y * w + x] != labels[y * w + x + 1]
            if y + 1 < h:
                edges += 1; diff += labels[y * w + x] != labels[(y + 1) * w + x]
    frag = diff / edges if edges else 0.0
    dark = shares[0]
    light = shares[-1]
    dominant = max(shares)
    findings = []
    if dominant >= MONOTONY_SHARE:
        findings.append("monotony")
    if offset > BALANCE_OFFSET_MAX:
        findings.append("off-balance")
    if frag > FRAGMENT_RATIO_MAX:
        findings.append("fragmented")
    if dominant < DOMINANT_MIN and levels > 2:
        findings.append("no-dominant-mass")
    verdict = ("monotone" if "monotony" in findings else
               "off-balance" if "off-balance" in findings else
               "fragmented" if "fragmented" in findings else "balanced")
    names = list(ROSS_SCALE) if levels == 9 else \
        ["value-%d" % i for i in range(levels)]
    return {"kind": NOTAN_KIND, "capability": CAPABILITY,
            "width": w, "height": h, "levels": levels, "mode": mode,
            "value_names": names, "shares": shares,
            "dark_share": dark, "light_share": light,
            "dark_light_ratio": round(dark / light, 4) if light else None,
            "dominant_share": dominant,
            "mean_luminance": round(mean, 2), "value_std": round(std, 2),
            "attraction_center": [round(cx, 4), round(cy, 4)],
            "balance_offset": round(offset, 4),
            "balance_score": round(max(0.0, 1.0 - offset / 0.5), 4),
            "left_right_balance": _bal(left, right),
            "top_bottom_balance": _bal(top, bottom),
            "mirror_symmetry_error": round(sym, 4),
            "fragmentation": round(frag, 4),
            "findings": findings, "verdict": verdict}


def notan_png(png_bytes, levels=3, mode="scale"):
    """PNG مُبوستَر: كل مجموعة قيمة رمادية متساوية الخطوة."""
    w, h, _lums, labels = _labels(png_bytes, levels, mode)
    step = 255.0 / (levels - 1) if levels > 1 else 255.0
    img = Image.new("L", (w, h))
    img.putdata([round(i * step) for i in labels])
    buf = io.BytesIO(); img.convert("RGB").save(buf, format="PNG")
    return buf.getvalue()


def _require(plan):
    if not isinstance(plan, dict) or plan.get("kind") != NOTAN_KIND \
            or "shares" not in plan:
        raise ValueError("not a notan_plan dict")


def notan_check(plan):
    """بوابات تحذير بأكواد ثابتة؛ لا تمنع التسليم وحدها."""
    _require(plan)
    hints = {"monotony": "one value mass swallows the frame; "
                         "widen the value range or add a counter-mass",
             "off-balance": "attraction centre is far from frame centre; "
                            "add/move a counter-mass opposite the pull",
             "fragmented": "value masses are shattered; group values "
                           "into fewer, larger masses first",
             "no-dominant-mass": "no dominant mass; let one value lead "
                                 "and subordinate the rest"}
    return [{"code": c, "severity": "warning", "hint": hints[c]}
            for c in plan["findings"]]


def notan_report(plan):
    _require(plan)
    return {"kind": NOTAN_KIND, "capability": CAPABILITY,
            "verdict": plan["verdict"], "shares": plan["shares"],
            "balance_score": plan["balance_score"],
            "attraction_center": plan["attraction_center"],
            "findings": notan_check(plan)}


def notan_text(plan):
    _require(plan)
    return ("notan %d-value (%s): shares=%s dark=%.2f light=%.2f "
            "centre=%s balance=%.3f verdict=%s" % (
                plan["levels"], plan["mode"], plan["shares"],
                plan["dark_share"], plan["light_share"],
                plan["attraction_center"], plan["balance_score"],
                plan["verdict"]))


def _handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("notan needs a dict payload")
    import base64
    data = payload.get("png_bytes")
    if data is None and payload.get("png_b64"):
        data = base64.b64decode(payload["png_b64"])
    if data is None and payload.get("png_path"):
        with open(payload["png_path"], "rb") as fh:
            data = fh.read()
    if data is None:
        raise ValueError("notan needs png_bytes, png_b64 or png_path")
    plan = notan_plan(data, levels=payload.get("levels", 3),
                      mode=payload.get("mode", "scale"))
    return {"capability": "visual.notan", "plan": plan,
            "check": notan_check(plan), "text": notan_text(plan)}


HANDLERS = {"visual.notan": _handler}
INFO = {"visual.notan": (
    "نوتان: اختزال الصورة إلى كتل قيم (٢/٣/٤ أو سلّم روس التساعي) وقياس حصص الداكن/الفاتح ومركز جذب النغمات وتوازن الكتل وتشظّيها مع PNG مُبوستَر (notan value grouping dark light mass balance Ross)",
    "png_bytes|png_b64|png_path, levels? (2|3|4|9), mode? (scale|adaptive)")}
