"""تدرج المشهد: مقابض تدرج + ظل + LUT + مواصفة أسلوب + لوحة من المزاج.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نماذج
القلم الحي (دراسة فقط — لا نسخ حرفي ولا استيراد):

* film_lighting.py — عشرة مقابض تدرج بحدود ثابتة، والظل
  المرسوم هندسة خالصة: طوله = الارتفاع / ظل زاوية الارتفاع،
  واتجاهه من السمت، وحافته تلين كلما طال.
* film_composite.py — مكعب LUT: جدول N^3 بترتيب الأحمر
  الأسرع، وتطبيقه مزج بين الأصل والمدرَّج بالشدة.
* film_styles.py — مواصفة توجيه (guidance spec): أقسام
  ثابتة، خطاف في أول ثانية، ذروة وإطار نهاية، ممنوعات
  وأسئلة فحص ذاتي، ولا صفات غامضة.
* palette_lab.py — لوحة متناسقة من لون أساسي ونمط تناسق
  (متمم، ثلاثي، متجاور، أحادي، متمم منشق) بدوران الصبغة.

ما أُخذ هنا هو الفكرة والحدود والأرقام القياسية، والكود
كلّه مكتوب من الصفر. المكتبة القياسية فقط. كل شيء حتمي:
نفس المدخل يعطي نفس الخطة ونفس البكسل.
"""

import colorsys
import copy
import math

# ------------------------------------------------------------ مقابض التدرج

# حدود المقابض العشرة (نمط Lightroom القياسي): التعريض بالوقفات،
# والباقي بمقياس -100..100. خارج النطاق مرفوض، لا يُقصّ بصمت.
GRADE_KNOBS = {
    "exposure": (-3.0, 3.0), "contrast": (-100.0, 100.0),
    "highlights": (-100.0, 100.0), "shadows": (-100.0, 100.0),
    "whites": (-100.0, 100.0), "blacks": (-100.0, 100.0),
    "temperature": (-100.0, 100.0), "tint": (-100.0, 100.0),
    "vibrance": (-100.0, 100.0), "saturation": (-100.0, 100.0),
}

KNOB_NAMES_AR = {
    "exposure": "التعريض", "contrast": "التباين",
    "highlights": "الأضواء", "shadows": "الظلال",
    "whites": "البياض", "blacks": "السواد",
    "temperature": "حرارة اللون", "tint": "الصبغة",
    "vibrance": "الحيوية", "saturation": "التشبع",
}


def grade_knobs_plan(knobs=None, log_profile=None, lut=None):
    """تحقق من مقابض تدرج؛ المجهول أو خارج النطاق خطأ.

    المقبض الغائب يعود محايدًا (0) ولا يُقصّ شيء بصمت.
    ملف لوغاريتمي يحتاج تحويل LUT أولًا: المدمج الوحيد
    هو ``d-log-m``؛ غيره بلا ``lut`` خطأ لا تخمين.
    """
    knobs = dict(knobs or {})
    unknown = sorted(set(knobs) - set(GRADE_KNOBS))
    if unknown:
        raise ValueError("unknown grade knobs: %s" % unknown)
    out = {}
    for name, (lo, hi) in GRADE_KNOBS.items():
        try:
            v = float(knobs.get(name, 0.0))
        except (TypeError, ValueError):
            raise ValueError("grade knob %r must be a number" % name)
        if not lo <= v <= hi:
            raise ValueError("grade knob %s %s outside [%s, %s]"
                             % (name, v, lo, hi))
        out[name] = v
    steps = []
    if log_profile:
        prof = str(log_profile).strip().lower().replace(" ", "-")
        if prof == "d-log-m" and not lut:
            steps.append("lut:built-in-d-log-m->rec709")
        elif lut:
            steps.append("lut:%s->rec709" % lut)
        else:
            raise ValueError(
                "log profile %r needs a .cube LUT" % log_profile)
    steps.append("knobs:float")
    return {"knobs": out, "steps": steps,
            "changed": sorted(k for k, v in out.items() if v != 0.0)}


def _clamp01(x):
    return min(1.0, max(0.0, float(x)))


def _luma(r, g, b):
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def grade_pixel(rgb, knobs):
    """طبّق مقابض التدرج على بكسل RGB واحد (0..255) — حتمي.

    الترتيب: تعريض (مضاعفة 2^وقفات) → تباين حول 0.5 →
    أضواء/ظلال/بياض/سواد بأقنعة ناعمة (الموجب يرفع) →
    حرارة (أحمر مقابل أزرق) وصبغة (أخضر) → تشبع وحيوية
    بمزج نحو الإضاءة. الناتج يُقصّ إلى 0..255.
    """
    plan = grade_knobs_plan(knobs)
    k = plan["knobs"]
    r, g, b = (c / 255.0 for c in rgb)
    f = 2.0 ** k["exposure"]
    r, g, b = r * f, g * f, b * f
    cf = 1.0 + k["contrast"] / 100.0
    r, g, b = ((c - 0.5) * cf + 0.5 for c in (r, g, b))
    out = []
    for c in (r, g, b):
        hi = _clamp01((c - 0.5) * 2.0)   # 1 في الأبيض، 0 في الأسود
        lo = _clamp01((0.5 - c) * 2.0)   # 1 في الأسود، 0 في الأبيض
        c += (k["highlights"] / 100.0) * hi * (1.0 - c) * 0.5
        c += (k["shadows"] / 100.0) * lo * (1.0 - c) * 0.5
        c += (k["whites"] / 100.0) * hi * (1.0 - c) * 0.5
        c += (k["blacks"] / 100.0) * lo * (1.0 - c) * 0.5
        out.append(c)
    r, g, b = out
    t = k["temperature"] / 100.0
    r += 0.08 * t
    b -= 0.08 * t
    g += 0.08 * (k["tint"] / 100.0)
    lum = _luma(r, g, b)
    sat_f = 1.0 + k["saturation"] / 100.0
    chroma = max(r, g, b) - min(r, g, b)
    vib_f = 1.0 + (k["vibrance"] / 100.0) * (1.0 - chroma)
    r = lum + (r - lum) * sat_f * vib_f
    g = lum + (g - lum) * sat_f * vib_f
    b = lum + (b - lum) * sat_f * vib_f
    return [int(_clamp01(c) * 255.0 + 0.5) for c in (r, g, b)]


# ------------------------------------------------------------------ الظل

def shadow_throw_plan(elevation_deg, azimuth_deg, height_px,
                      opacity=0.45, softness_px=None):
    """خطط ظلًا مرسومًا من هندسة الضوء فقط.

    *elevation_deg* في (0, 90]: ارتفاع الضوء عن الأفق.
    *azimuth_deg* في [0, 360): اتجاه سقوط الظل، عقارب الساعة
    من +x (يمين الشاشة) في إحداثيات الشاشة. *height_px* >= 0:
    ارتفاع الجسم عن الأرض. *opacity* في (0, 1]: ظلمة قلب
    الظل. طول الظل = الارتفاع / tan(الارتفاع)؛ فالضوء
    المنخفض يرمي ظلًا طويلًا، والضوء العمودي (90°) لا
    يرمي شيئًا. الحافة تلين كلما طال الظل.
    """
    try:
        elev = float(elevation_deg)
        azim = float(azimuth_deg)
        height = float(height_px)
        op = float(opacity)
    except (TypeError, ValueError):
        raise ValueError("shadow: elevation, azimuth, height and "
                         "opacity must be numbers")
    if not 0.0 < elev <= 90.0:
        raise ValueError("elevation %s outside (0, 90] degrees" % elev)
    if not 0.0 <= azim < 360.0:
        raise ValueError("azimuth %s outside [0, 360) degrees" % azim)
    if height < 0.0:
        raise ValueError("height %s must be >= 0" % height)
    if not 0.0 < op <= 1.0:
        raise ValueError("opacity %s outside (0, 1]" % op)
    length = height / math.tan(math.radians(elev)) if height else 0.0
    az = math.radians(azim)
    dx = length * math.cos(az)
    dy = length * math.sin(az)
    if softness_px is None:
        blur = 1.0 + 0.06 * length
    else:
        blur = float(softness_px)
        if not 0.0 < blur <= 64.0:
            raise ValueError("softness %s outside (0, 64]" % blur)
    blur = max(0.5, min(24.0, blur))
    return {"elevation_deg": elev, "azimuth_deg": azim,
            "height_px": height, "opacity": op,
            "length_px": round(length, 3),
            "dx_px": round(dx, 3), "dy_px": round(dy, 3),
            "blur_radius": round(blur, 3)}


# ------------------------------------------------------------------- LUT

def lut_cube_plan(size, intensity=1.0):
    """خطط تطبيق مكعب LUT: تحقق من الشكل قبل أي رندر.

    مكعب الحجم N يحمل N^3 مدخلًا (الأحمر الأسرع)،
    والشدة تمزج: out = (1-k)*in + k*lut(in).
    """
    n = int(size)
    if not 2 <= n <= 64:
        raise ValueError("LUT size must be in [2, 64]")
    try:
        k = float(intensity)
    except (TypeError, ValueError):
        raise ValueError("LUT intensity must be a number")
    if not 0.0 <= k <= 1.0:
        raise ValueError("intensity %s outside [0, 1]" % k)
    return {"size": n, "entries": n ** 3, "data_lines": n ** 3,
            "order": "red-fastest", "domain_min": (0.0, 0.0, 0.0),
            "domain_max": (1.0, 1.0, 1.0), "intensity": k,
            "identity_at_zero_intensity": k == 0.0,
            "full_grade": k == 1.0}


def _lut_entry(entry):
    if (not isinstance(entry, (list, tuple)) or len(entry) != 3):
        raise ValueError("LUT entries must be [r, g, b] triples")
    vals = []
    for c in entry:
        try:
            v = float(c)
        except (TypeError, ValueError):
            raise ValueError("LUT entries must be numbers")
        if not 0.0 <= v <= 1.0:
            raise ValueError("LUT entry channel %s outside [0, 1]" % v)
        vals.append(v)
    return vals


def identity_lut(size):
    """مكعب هوية: المدخل عند كل عقدة يساوي إحداثياتها."""
    n = lut_cube_plan(size)["size"]
    table = []
    for bi in range(n):
        for gi in range(n):
            for ri in range(n):
                table.append([ri / (n - 1), gi / (n - 1),
                              bi / (n - 1)])
    return table


def lut_from_entries(entries, size):
    """تحقق من جدول LUT كامل: العدد N^3 والقيم 0..1."""
    n = lut_cube_plan(size)["size"]
    if not isinstance(entries, list) or len(entries) != n ** 3:
        raise ValueError("LUT size %d needs %d entries, got %s"
                         % (n, n ** 3,
                            len(entries) if isinstance(entries, list)
                            else type(entries).__name__))
    return [_lut_entry(e) for e in entries]


def apply_lut_pixel(rgb, entries, size, intensity=1.0):
    """طبّق مكعب LUT على بكسل RGB واحد باستيفاء ثلاثي الخطية.

    الإحداثيات 0..1 على كل محور؛ العقد المجاورة الثماني
    تُمزج بأوزان المسافات. الشدة تمزج الناتج مع الأصل.
    """
    table = lut_from_entries(entries, size)
    plan = lut_cube_plan(size, intensity)
    n, k = plan["size"], plan["intensity"]
    if k == 0.0:
        return [int(c) for c in rgb]
    pos = []
    for c in rgb:
        x = _clamp01(float(c) / 255.0) * (n - 1)
        lo = min(int(math.floor(x)), n - 2)
        pos.append((lo, x - lo))
    out = [0.0, 0.0, 0.0]
    for bi in (0, 1):
        for gi in (0, 1):
            for ri in (0, 1):
                w = 1.0
                for axis, step in enumerate((ri, gi, bi)):
                    frac = pos[axis][1]
                    w *= frac if step else (1.0 - frac)
                idx = ((pos[2][0] + bi) * n + (pos[1][0] + gi)) * n \
                    + (pos[0][0] + ri)
                for ch in range(3):
                    out[ch] += w * table[idx][ch]
    return [int(_clamp01((1.0 - k) * (c / 255.0) + k * o) * 255.0 + 0.5)
            for c, o in zip(rgb, out)]


# ------------------------------------------------------- اللوحة من المزاج

SCHEMES = ("complementary", "triadic", "analogous",
           "monochromatic", "split_complementary")

SCHEME_NAMES_AR = {
    "complementary": "متمم", "triadic": "ثلاثي",
    "analogous": "متجاور", "monochromatic": "أحادي",
    "split_complementary": "متمم منشق",
}

# المزاج -> (لون أساسي، نمط تناسق، مقابض افتراضية).
# الألوان والمقابض اختيارات تحريرية للوردة، لا بيانات منقولة.
MOODS = {
    "ليلة ممطرة دافئة": ("#c97b2d", "analogous",
                         {"temperature": 18, "shadows": 12,
                          "vibrance": 10, "exposure": -0.3}),
    "فجر هادئ": ("#7fa8c9", "analogous",
                 {"temperature": -12, "highlights": 10,
                  "exposure": 0.2}),
    "صحراء ذهبية": ("#d9a441", "complementary",
                    {"temperature": 22, "saturation": 8,
                     "contrast": 10}),
    "غابة ضبابية": ("#5d7a5a", "analogous",
                    {"saturation": -12, "contrast": -8,
                     "shadows": 15}),
    "ليل نيون": ("#3a6fd8", "triadic",
                 {"saturation": 15, "vibrance": 12,
                  "exposure": -0.4}),
    "وردة بيضاء": ("#e8e2d4", "monochromatic",
                   {"contrast": -5, "highlights": 8}),
    "غروب سينمائي": ("#d94f30", "split_complementary",
                     {"temperature": 25, "saturation": 10,
                      "contrast": 12}),
    "شتاء بارد": ("#8fb6c9", "monochromatic",
                  {"temperature": -20, "saturation": -8,
                   "highlights": 6}),
}


def _normalize_hex(hex_color):
    if not isinstance(hex_color, str):
        raise ValueError("hex color must be a string")
    h = hex_color.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    if len(h) != 6 or any(c not in "0123456789abcdefABCDEF" for c in h):
        raise ValueError("invalid hex color: %r" % hex_color)
    return "#" + h.lower()


def _hex_to_rgb(hex_color):
    h = _normalize_hex(hex_color)
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


def _rgb_to_hex(rgb):
    vals = tuple(int(round(float(v))) for v in rgb)
    if len(vals) != 3 or any(v < 0 or v > 255 for v in vals):
        raise ValueError("invalid rgb triplet: %r" % (rgb,))
    return "#%02x%02x%02x" % vals


def _hsl_to_hex(h, s, l):
    r, g, b = colorsys.hls_to_rgb(h % 1.0,
                                  min(max(l, 0.0), 1.0),
                                  min(max(s, 0.0), 1.0))
    return _rgb_to_hex((r * 255, g * 255, b * 255))


def _shift_hue(h, degrees):
    return (h + degrees / 360.0) % 1.0


def generate_palette(base, scheme, count=5):
    """ولّد لوحة متناسقة من لون أساسي ونمط تناسق.

    الأول دائمًا اللون الأساسي كما أُدخل. الزيادة عن حدّ
    النمط تُكمل بتدرجات إضاءة متناوبة من الأساسي.
    """
    if scheme not in SCHEMES:
        raise ValueError("unknown scheme %r; expected one of %s"
                         % (scheme, list(SCHEMES)))
    if not isinstance(count, int) or not 2 <= count <= 8:
        raise ValueError("count must be an integer between 2 and 8")
    base_hex = _normalize_hex(base)
    r, g, b = _hex_to_rgb(base_hex)
    h, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
    if scheme == "complementary":
        hues, lights, base_index = [h, _shift_hue(h, 180)], [l, l], 0
    elif scheme == "triadic":
        hues = [h, _shift_hue(h, 120), _shift_hue(h, 240)]
        lights, base_index = [l, l, l], 0
    elif scheme == "analogous":
        hues = [_shift_hue(h, -30), h, _shift_hue(h, 30)]
        lights, base_index = [l, l, l], 1
    elif scheme == "monochromatic":
        hues = [h, h, h, h, h]
        lights = [min(l + 0.30, 0.92), min(l + 0.15, 0.85), l,
                  max(l - 0.15, 0.08), max(l - 0.30, 0.05)]
        base_index = 2
    else:  # split_complementary
        hues = [h, _shift_hue(h, 150), _shift_hue(h, 210)]
        lights, base_index = [l, l, l], 0
    palette = [_hsl_to_hex(hh, s, ll)
               for hh, ll in zip(hues, lights)]
    palette[base_index] = base_hex
    step = 0
    while len(palette) < count:
        step += 1
        delta = 0.12 * step
        new_l = l + delta if step % 2 == 1 else l - delta
        new_l = min(max(new_l, 0.06), 0.94)
        candidate = _hsl_to_hex(h, s, new_l)
        if candidate not in palette:
            palette.append(candidate)
    return palette[:count]


def _relative_luminance(hex_color):
    rgb = [c / 255.0 for c in _hex_to_rgb(hex_color)]
    lin = [c / 12.92 if c <= 0.03928
           else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def _contrast_ratio(color1, color2):
    l1 = _relative_luminance(color1)
    l2 = _relative_luminance(color2)
    lighter, darker = (l1, l2) if l1 >= l2 else (l2, l1)
    return (lighter + 0.05) / (darker + 0.05)


def pick_text_color(background, min_ratio=4.5):
    """اختر لون نص مقروءًا على خلفية: أسود أو أبيض، الأعلى تباينًا."""
    bg = _normalize_hex(background)
    black = _contrast_ratio(bg, "#000000")
    white = _contrast_ratio(bg, "#ffffff")
    if white >= min_ratio and white >= black:
        return "#ffffff"
    if black >= min_ratio:
        return "#000000"
    return "#ffffff" if white >= black else "#000000"


def mood_palette(mood, count=5):
    """لوحة مشهد من مزاجه بالاسم العربي، مع لون نص لكل لون."""
    if mood not in MOODS:
        raise ValueError("unknown mood %r; expected one of %s"
                         % (mood, sorted(MOODS)))
    base, scheme, _defaults = MOODS[mood]
    colors = generate_palette(base, scheme, count)
    return {"mood": mood, "base": _normalize_hex(base),
            "scheme": scheme, "scheme_ar": SCHEME_NAMES_AR[scheme],
            "colors": colors, "count": len(colors),
            "text_colors": {c: pick_text_color(c) for c in colors}}


def mood_default_knobs(mood):
    """مقابض التدرج الافتراضية لمزاج معروف."""
    if mood not in MOODS:
        raise ValueError("unknown mood %r; expected one of %s"
                         % (mood, sorted(MOODS)))
    return dict(MOODS[mood][2])


# ------------------------------------------------------- مواصفة الأسلوب

STYLE_SECTIONS = ("frontmatter", "one_line", "palette", "light",
                  "grade", "layout", "timeline", "donts", "self_check")

STYLE_ASPECTS = ("9:16", "16:9", "1:1")

# صفات غامضة: تحذير لا خطأ — قل ما يُرى بقياس لا بصفة.
VAGUE_WORDS = ("جميل", "رائع", "مذهل", "ساحر", "خلاب",
               "حلو", "فظيع", "تحفة", "خيالي")


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _non_empty_str(value):
    return isinstance(value, str) and bool(value.strip())


def _vague_found(text):
    for word in VAGUE_WORDS:
        if word in str(text):
            return word
    return None


def style_spec_check(spec):
    """افحص مواصفة أسلوب دون رفع استثناء.

    القواعد الصلبة: الأقسام التسعة حاضرة؛ الواجهة بحقولها
    ونسبتها ومدتها؛ اللوحة 3..8 ألوان hex سليمة بأدوار؛
    الإضاءة نصوص غير فارغة؛ مقابض التدرج سليمة؛ مناطق
    التخطيط داخل الإطار (x+w ≤ 100، y+h ≤ 100)؛ الخط
    الزمني يغطي المدة بخطاف في أول ثانية وذروة قبل إطار
    النهاية؛ الممنوعات 3..6؛ أسئلة الفحص 5..8. الصفات
    الغامضة تحذير لا خطأ.
    """
    errors, warnings = [], []

    def err(msg):
        errors.append(msg)

    if not isinstance(spec, dict):
        return {"ok": False, "errors": ["style spec must be a dict"],
                "warnings": [], "sections": 0, "duration_s": None,
                "hook_s": None, "climax_s": None, "end_frame_s": None}
    for key in STYLE_SECTIONS:
        if key not in spec:
            err("missing section %r" % key)
    fm = spec.get("frontmatter")
    duration_s = None
    if isinstance(fm, dict):
        for field in ("id", "title", "mood"):
            if not _non_empty_str(fm.get(field)):
                err("frontmatter.%s must be a non-empty string" % field)
        if fm.get("aspect") not in STYLE_ASPECTS:
            err("frontmatter.aspect must be one of %s"
                % list(STYLE_ASPECTS))
        if not _is_number(fm.get("duration_s")) \
                or fm.get("duration_s", 0) <= 0:
            err("frontmatter.duration_s must be a positive number")
        else:
            duration_s = float(fm["duration_s"])
    elif "frontmatter" in spec:
        err("frontmatter must be a dict")
    if _non_empty_str(spec.get("one_line")):
        vague = _vague_found(spec["one_line"])
        if vague:
            warnings.append("one_line uses vague word %r — say what "
                            "is seen with measurements instead" % vague)
    elif "one_line" in spec:
        err("one_line must be a non-empty string")
    palette = spec.get("palette")
    if isinstance(palette, list):
        if not 3 <= len(palette) <= 8:
            err("palette needs 3..8 colors, got %d" % len(palette))
        for i, ink in enumerate(palette):
            if not isinstance(ink, dict):
                err("palette[%d] must be a dict" % i)
                continue
            try:
                _normalize_hex(ink.get("hex"))
            except (ValueError, TypeError):
                err("palette[%d].hex is not a valid hex color" % i)
            if not _non_empty_str(ink.get("role")):
                err("palette[%d].role must be a non-empty string" % i)
    elif "palette" in spec:
        err("palette must be a list")
    light = spec.get("light")
    if isinstance(light, dict):
        for field in ("key", "fill", "direction"):
            if not _non_empty_str(light.get(field)):
                err("light.%s must be a non-empty string" % field)
            else:
                vague = _vague_found(light[field])
                if vague:
                    warnings.append("light.%s uses vague word %r"
                                    % (field, vague))
    elif "light" in spec:
        err("light must be a dict")
    grade = spec.get("grade")
    if isinstance(grade, dict):
        try:
            grade_knobs_plan(grade.get("knobs"))
        except ValueError as exc:
            err("grade: %s" % exc)
    elif "grade" in spec:
        err("grade must be a dict")
    layout = spec.get("layout")
    if isinstance(layout, dict):
        zones = layout.get("zones")
        if not isinstance(zones, list) or not 1 <= len(zones) <= 6:
            err("layout.zones needs 1..6 zones")
        else:
            names = set()
            for i, zone in enumerate(zones):
                if not isinstance(zone, dict):
                    err("layout.zones[%d] must be a dict" % i)
                    continue
                name = zone.get("name")
                if not _non_empty_str(name):
                    err("layout.zones[%d].name must be a non-empty "
                        "string" % i)
                elif name in names:
                    err("duplicate layout zone %r" % name)
                names.add(name)
                for field in ("x_pct", "y_pct", "w_pct", "h_pct"):
                    if not _is_number(zone.get(field)) \
                            or not 0 <= zone[field] <= 100:
                        err("layout.zones[%d].%s must be 0..100" % (i, field))
                if all(_is_number(zone.get(f)) for f in
                       ("x_pct", "y_pct", "w_pct", "h_pct")):
                    if zone["x_pct"] + zone["w_pct"] > 100:
                        err("layout.zones[%d] runs past the right edge" % i)
                    if zone["y_pct"] + zone["h_pct"] > 100:
                        err("layout.zones[%d] runs past the bottom edge" % i)
    elif "layout" in spec:
        err("layout must be a dict")
    hook_s = climax_s = end_frame_s = None
    timeline = spec.get("timeline")
    if isinstance(timeline, dict):
        for field in ("hook_s", "climax_s", "end_frame_s"):
            if not _is_number(timeline.get(field)) \
                    or timeline.get(field, -1) < 0:
                err("timeline.%s must be a non-negative number" % field)
        if all(_is_number(timeline.get(f)) for f in
               ("hook_s", "climax_s", "end_frame_s")):
            hook_s = float(timeline["hook_s"])
            climax_s = float(timeline["climax_s"])
            end_frame_s = float(timeline["end_frame_s"])
            if not 0.0 <= hook_s <= 1.0:
                err("timeline.hook_s must be in the first second (0..1)")
            if not hook_s < climax_s:
                err("timeline.climax_s must be after hook_s")
            if not climax_s < end_frame_s:
                err("timeline.end_frame_s must be after climax_s")
            if duration_s is not None and end_frame_s != duration_s:
                err("timeline.end_frame_s must equal duration_s (%s)"
                    % duration_s)
    elif "timeline" in spec:
        err("timeline must be a dict")
    donts = spec.get("donts")
    if isinstance(donts, list):
        if not 3 <= len(donts) <= 6:
            err("donts needs 3..6 items, got %d" % len(donts))
        elif not all(_non_empty_str(d) for d in donts):
            err("donts items must be non-empty strings")
    elif "donts" in spec:
        err("donts must be a list")
    self_check = spec.get("self_check")
    if isinstance(self_check, list):
        if not 5 <= len(self_check) <= 8:
            err("self_check needs 5..8 questions, got %d"
                % len(self_check))
        elif not all(_non_empty_str(q) for q in self_check):
            err("self_check items must be non-empty strings")
    elif "self_check" in spec:
        err("self_check must be a list")
    return {"ok": not errors, "errors": errors, "warnings": warnings,
            "sections": sum(1 for k in STYLE_SECTIONS if k in spec),
            "duration_s": duration_s, "hook_s": hook_s,
            "climax_s": climax_s, "end_frame_s": end_frame_s}


def build_style_spec(spec):
    """تحقق من مواصفة أسلوب وأرجع نسخة منها.

    يرفع ValueError يسمّي أول مخالفة — لا شيء يُخمَّن
    أو يُستكمل: كل حقل مطلوب يجب أن يحضر سليمًا.
    """
    check = style_spec_check(spec)
    if not check["ok"]:
        raise ValueError("invalid style spec: " +
                         "; ".join(check["errors"]))
    return copy.deepcopy(spec)


def style_spec_text(spec):
    """ارسم مواصفة أسلوب سليمة كنص markdown حتمي."""
    spec = build_style_spec(spec)
    fm = spec["frontmatter"]
    lines = ["---",
             "id: %s" % fm["id"],
             "title: %s" % fm["title"],
             "mood: %s" % fm["mood"],
             "aspect: %s" % fm["aspect"],
             "duration_s: %s" % fm["duration_s"],
             "---", "",
             "# %s" % fm["title"], "",
             "## 1. One line",
             spec["one_line"], "",
             "## 2. Palette"]
    lines += ["- `%s` — %s" % (ink["hex"], ink["role"])
              for ink in spec["palette"]]
    light = spec["light"]
    lines += ["",
              "## 3. Light",
              "Key: %s" % light["key"],
              "Fill: %s" % light["fill"],
              "Direction: %s" % light["direction"], "",
              "## 4. Grade"]
    knobs = grade_knobs_plan(spec["grade"].get("knobs"))["knobs"]
    changed = [k for k, v in knobs.items() if v != 0.0]
    if changed:
        lines += ["- %s: %s" % (k, knobs[k]) for k in changed]
    else:
        lines.append("- neutral (all knobs 0)")
    lines += ["",
              "## 5. Layout",
              "| zone | x% | y% | w% | h% |",
              "| --- | --- | --- | --- | --- |"]
    for zone in spec["layout"]["zones"]:
        lines.append("| %s | %s | %s | %s | %s |"
                     % (zone["name"], zone["x_pct"], zone["y_pct"],
                        zone["w_pct"], zone["h_pct"]))
    tl = spec["timeline"]
    lines += ["",
              "## 6. Timeline",
              "Hook: %s s" % tl["hook_s"],
              "Climax: %s s" % tl["climax_s"],
              "End frame: %s s" % tl["end_frame_s"], "",
              "## 7. Don'ts"]
    lines += ["- %s" % d for d in spec["donts"]]
    lines += ["",
              "## 8. Self-check"]
    lines += ["%d. %s" % (i + 1, q)
              for i, q in enumerate(spec["self_check"])]
    return "\n".join(lines) + "\n"


def demo_style_spec():
    """مواصفة الأسلوب التجريبية: ليلة ممطرة دافئة، 9:16، 8 ثوانٍ."""
    palette = mood_palette("ليلة ممطرة دافئة", 5)
    roles = ["الخلفية الليلية", "دفء المصباح", "انعكاس مبلل",
             "وهج المطر", "نص العنوان"]
    return {
        "frontmatter": {
            "id": "warm-rainy-night",
            "title": "ليلة ممطرة دافئة",
            "mood": "ليلة ممطرة دافئة",
            "aspect": "9:16",
            "duration_s": 8.0,
        },
        "one_line": "شارع ليلي ممطر تحت مصباح دافئ: العنوان الذهبي "
                    "يشتعل في الثانية الأولى ويبقى حتى إطار النهاية.",
        "palette": [{"hex": c, "role": r}
                    for c, r in zip(palette["colors"], roles)],
        "light": {"key": "مصباح شارع دافئ 3200K من اليمين",
                  "fill": "انعكاس أزرق بارد خافت من الأسفلت المبلل",
                  "direction": "من أعلى اليمين إلى أسفل اليسار"},
        "grade": {"knobs": {"temperature": 18, "shadows": 12,
                            "vibrance": 10, "exposure": -0.3}},
        "layout": {"zones": [
            {"name": "title", "x_pct": 10, "y_pct": 12,
             "w_pct": 80, "h_pct": 18},
            {"name": "figure", "x_pct": 25, "y_pct": 38,
             "w_pct": 50, "h_pct": 42},
            {"name": "caption", "x_pct": 10, "y_pct": 84,
             "w_pct": 80, "h_pct": 8}]},
        "timeline": {"hook_s": 0.5, "climax_s": 5.0,
                     "end_frame_s": 8.0},
        "donts": ["لا نص داخل الصورة إلا العنوان المعتمد",
                  "لا ألوان نيون باردة تكسر الدفء",
                  "لا ظلال سوداء مسطحة بلا تدرج",
                  "لا حركة كاميرا أثناء قراءة العنوان"],
        "self_check": ["هل يظهر العنوان الذهبي في أول ثانية؟",
                       "هل حرارة اللون دافئة لا باردة؟",
                       "هل الظل مرمي في اتجاه واحد ثابت؟",
                       "هل اللوحة كلها من الألوان المعتمدة؟",
                       "هل إطار النهاية مطابق للخطة؟",
                       "هل النص مقروء على الخلفية الليلية؟"],
    }


# ------------------------------------------------------------ خطة التدرج

def look_grade_plan(scene, mood=None, knobs=None, shadow=None,
                    lut=None, style=None, palette_count=5):
    """خطط تدرج مشهد كامل: مقابض + ظل + LUT + لوحة + أسلوب.

    ``scene`` اسم المشهد. ``mood`` مزاج معروف يملأ اللوحة
    والمقابض الافتراضية إن لم تُعطَ. ``knobs`` مقابض صريحة
    (تتقدّم على افتراضيات المزاج). ``shadow`` خطة ظل
    ``{elevation_deg, azimuth_deg, height_px, ...}``.
    ``lut`` خطة مكعب ``{size, intensity}``. ``style``
    مواصفة أسلوب كاملة تُتحقق بصرامة. الأخطاء ترفع
    ``ValueError`` وتسمّي البديل.
    """
    if not _non_empty_str(scene):
        raise ValueError("look_grade: scene must be a non-empty string")
    scene = str(scene).strip()
    if mood is not None and mood not in MOODS:
        raise ValueError("look_grade: unknown mood %r; expected one of %s"
                         % (mood, sorted(MOODS)))
    if palette_count is not None:
        if not isinstance(palette_count, int) \
                or not 2 <= palette_count <= 8:
            raise ValueError("look_grade: palette_count must be an "
                             "integer between 2 and 8")
    if knobs is None and mood is not None:
        knobs = mood_default_knobs(mood)
    grade = grade_knobs_plan(knobs)
    shadow_plan = None
    if shadow is not None:
        if not isinstance(shadow, dict):
            raise ValueError("look_grade: shadow must be a dict")
        shadow_plan = shadow_throw_plan(
            shadow.get("elevation_deg"), shadow.get("azimuth_deg"),
            shadow.get("height_px"), shadow.get("opacity", 0.45),
            shadow.get("softness_px"))
    lut_plan = None
    if lut is not None:
        if not isinstance(lut, dict):
            raise ValueError("look_grade: lut must be a dict")
        lut_plan = lut_cube_plan(lut.get("size"),
                                 lut.get("intensity", 1.0))
    palette = None
    if mood is not None:
        palette = mood_palette(mood, palette_count)
    style_plan = None
    if style is not None:
        style_plan = build_style_spec(style)
    return {"capability": "look.grade", "scene": scene, "mood": mood,
            "grade": grade, "shadow": shadow_plan, "lut": lut_plan,
            "palette": palette, "style": style_plan}


def look_grade_check(plan):
    """افحص خطة تدرج؛ الأخطاء تمنع التسليم."""
    findings = []
    if not plan.get("grade", {}).get("changed"):
        findings.append({"code": "grade-neutral", "severity": "warning",
                         "message": "كل المقابض محايدة؛ التدرج لا يغيّر "
                                    "شيئًا"})
    shadow = plan.get("shadow")
    if shadow is not None and shadow["length_px"] == 0.0:
        findings.append({"code": "shadow-zero-length",
                         "severity": "warning",
                         "message": "الضوء عمودي أو الارتفاع صفر؛ لا ظل "
                                    "مرمي"})
    lut = plan.get("lut")
    if lut is not None and lut["intensity"] == 0.0:
        findings.append({"code": "lut-zero-intensity",
                         "severity": "warning",
                         "message": "شدة LUT صفر؛ المكعب لا يغيّر شيئًا"})
    style = plan.get("style")
    if style is not None:
        check = style_spec_check(style)
        for e in check["errors"]:
            findings.append({"code": "style-invalid", "severity": "error",
                             "message": e})
        for w in check["warnings"]:
            findings.append({"code": "style-vague", "severity": "warning",
                             "message": w})
    palette = plan.get("palette")
    if palette is not None and len(set(palette["colors"])) < len(
            palette["colors"]):
        findings.append({"code": "palette-duplicate", "severity": "error",
                         "message": "اللوحة تحوي ألوانًا مكررة"})
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    return {"ok": errors == 0, "errors": errors, "warnings": warnings,
            "findings": findings}


def look_grade_report(plan):
    """تقرير كامل: فحص + نص."""
    check = look_grade_check(plan)
    result = {"capability": "look.grade",
              "scene": plan["scene"], "mood": plan.get("mood"),
              "grade_changed": plan["grade"]["changed"],
              "shadow": plan.get("shadow"), "lut": plan.get("lut"),
              "palette": (plan["palette"]["colors"]
                          if plan.get("palette") else None),
              "style_id": (plan["style"]["frontmatter"]["id"]
                           if plan.get("style") else None),
              "errors": check["errors"], "warnings": check["warnings"],
              "findings": check["findings"],
              "ok": check["ok"]}
    result["text"] = look_grade_text(plan)
    return result


def look_grade_text(plan):
    """سطر ملخص + سطر لكل ملاحظة."""
    check = look_grade_check(plan)
    grade = plan["grade"]
    parts = ["تدرج «%s»" % plan["scene"]]
    if plan.get("mood"):
        parts.append("مزاج %s" % plan["mood"])
    parts.append("%d مقابض متغيرة" % len(grade["changed"]))
    if plan.get("shadow"):
        parts.append("ظل %.1f بكسل" % plan["shadow"]["length_px"])
    if plan.get("lut"):
        parts.append("LUT %d^3 بشدة %.2f"
                     % (plan["lut"]["size"], plan["lut"]["intensity"]))
    if plan.get("palette"):
        parts.append("لوحة %d ألوان" % plan["palette"]["count"])
    if plan.get("style"):
        parts.append("أسلوب %s" % plan["style"]["frontmatter"]["id"])
    lines = [" — ".join(parts) + " — %s"
             % ("تُسلَّم" if check["ok"] else "ممنوعة التسليم")]
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _look_grade_handler(payload):
    if not isinstance(payload, dict) or "scene" not in payload:
        raise ValueError("look_grade needs {'scene': ...}")
    plan = look_grade_plan(
        payload["scene"], payload.get("mood"), payload.get("knobs"),
        payload.get("shadow"), payload.get("lut"), payload.get("style"),
        payload.get("palette_count", 5))
    return look_grade_report(plan)


HANDLERS = {"look.grade": _look_grade_handler}
INFO = {
    "look.grade": ("درّج المشهد: إضاءة وظل وLUT وأسلوب",
                   "scene, mood?, knobs?, shadow?, lut?, style?, "
                   "palette_count?"),
}
