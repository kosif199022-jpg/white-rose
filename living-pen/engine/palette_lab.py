"""palette_lab — توليد لوحات ألوان متناسقة للرسم والأفلام.

دوال نقية قابلة للاختبار (stdlib + NumPy + Pillow فقط):

- توليد لوحة من لون أساسي ونمط (مكمّلة، مثلثية، متشابهة، أحادية،
  مقسّمة-مكمّلة).
- حساب تباين WCAG بين لونين، واختيار لون نص مقروء على خلفية.
- تصدير شريط ألوان PNG وبيان JSON.
- ربط كل أسلوب ريلز موجود بلوحة افتراضية مناسبة له.

الألوان تُكتب hex على الشكل ``#RRGGBB`` (أحرف صغيرة).
"""

from __future__ import annotations

import colorsys
import json
import math
import os
from typing import Dict, List, Sequence, Tuple

import numpy as np
from PIL import Image

__all__ = [
    "SCHEMES",
    "REEL_DEFAULTS",
    "hex_to_rgb",
    "rgb_to_hex",
    "generate_palette",
    "relative_luminance",
    "contrast_ratio",
    "pick_text_color",
    "export_png_strip",
    "export_palette_json",
    "reel_palette",
]

SCHEMES = (
    "complementary",
    "triadic",
    "analogous",
    "monochromatic",
    "split_complementary",
)

# أسماء الأنماط بالعربية (للواجهة/البيان) -> الاسم الداخلي.
SCHEME_NAMES_AR = {
    "complementary": "مكمّلة",
    "triadic": "مثلثية",
    "analogous": "متشابهة",
    "monochromatic": "أحادية",
    "split_complementary": "مقسّمة-مكمّلة",
}

# ألوان النص المرشحة لاختيار لون مقروء (من الأغمق للأفتح).
_TEXT_CANDIDATES = ("#111111", "#222222", "#ffffff", "#f5f5f0", "#ffe9c4")

# لوحة افتراضية لكل أسلوب ريلز موجود: لون أساسي + نمط التناسق.
# المفاتيح هي الأسماء العربية كما ترد في أوامر الريلز.
REEL_DEFAULTS: Dict[str, Dict[str, str]] = {
    "قصة كرتون": {"base": "#d94f3d", "scheme": "analogous"},
    "سيل-تون": {"base": "#2e5fa3", "scheme": "triadic"},
    "ورق منبثق": {"base": "#e8a13a", "scheme": "complementary"},
    "راوٍ مرسوم باليد": {"base": "#7a5c3e", "scheme": "monochromatic"},
    "شخصيات آلية": {"base": "#3fa7a0", "scheme": "split_complementary"},
    "جدار أدلة": {"base": "#8c2f39", "scheme": "complementary"},
    "كشف لوحة": {"base": "#4a6fa5", "scheme": "analogous"},
}


def _normalize_hex(hex_color: str) -> str:
    """تحقق من لون hex وارجعه بصيغة موحّدة ``#rrggbb``."""
    if not isinstance(hex_color, str):
        raise TypeError("hex color must be a string")
    h = hex_color.strip().lstrip("#")
    if len(h) == 3:  # الشكل المختصر #RGB
        h = "".join(ch * 2 for ch in h)
    if len(h) != 6 or any(c not in "0123456789abcdefABCDEF" for c in h):
        raise ValueError(f"invalid hex color: {hex_color!r}")
    return "#" + h.lower()


def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    """حوّل ``#RRGGBB`` إلى ثلاثية (R, G, B) بأعداد 0..255."""
    h = _normalize_hex(hex_color)
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


def rgb_to_hex(rgb: Sequence[int]) -> str:
    """حوّل ثلاثية (R, G, B) إلى ``#RRGGBB``."""
    values = tuple(int(round(float(v))) for v in rgb)
    if len(values) != 3 or any(v < 0 or v > 255 for v in values):
        raise ValueError(f"invalid rgb triplet: {rgb!r}")
    return "#%02x%02x%02x" % values


def _hsl_to_hex(h: float, s: float, l: float) -> str:
    r, g, b = colorsys.hls_to_rgb(h % 1.0, min(max(l, 0.0), 1.0),
                                  min(max(s, 0.0), 1.0))
    return rgb_to_hex((r * 255, g * 255, b * 255))


def _shift_hue(h: float, degrees: float) -> float:
    return (h + degrees / 360.0) % 1.0


def generate_palette(base: str, scheme: str, count: int = 5) -> List[str]:
    """ولّد لوحة من لون أساسي ونمط تناسق.

    ``scheme`` أحد :data:`SCHEMES`. ``count`` عدد الألوان المطلوب
    (2..8). اللون الأول هو دائمًا اللون الأساسي كما أُدخل (موحّد
    الصيغة). للألوان الزائدة عن حدّ النمط تُضاف تدرجات فاتحة/داكنة
    من اللون الأساسي.
    """
    if scheme not in SCHEMES:
        raise ValueError(f"unknown scheme {scheme!r}; expected one of {SCHEMES}")
    if not isinstance(count, int) or count < 2 or count > 8:
        raise ValueError("count must be an integer between 2 and 8")
    base_hex = _normalize_hex(base)
    r, g, b = hex_to_rgb(base_hex)
    h, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)

    if scheme == "complementary":
        hues = [h, _shift_hue(h, 180)]
        lights = [l, l]
        base_index = 0
    elif scheme == "triadic":
        hues = [h, _shift_hue(h, 120), _shift_hue(h, 240)]
        lights = [l, l, l]
        base_index = 0
    elif scheme == "analogous":
        hues = [_shift_hue(h, -30), h, _shift_hue(h, 30)]
        lights = [l, l, l]
        base_index = 1
    elif scheme == "monochromatic":
        hues = [h, h, h, h, h]
        lights = [min(l + 0.30, 0.92), min(l + 0.15, 0.85), l,
                  max(l - 0.15, 0.08), max(l - 0.30, 0.05)]
        base_index = 2
    else:  # split_complementary
        hues = [h, _shift_hue(h, 150), _shift_hue(h, 210)]
        lights = [l, l, l]
        base_index = 0

    palette = [_hsl_to_hex(hh, s, ll) for hh, ll in zip(hues, lights)]
    # أعد كتابة موضع الأساس باللون الأساسي حرفيًا (تجنّب أخطاء التقريب).
    palette[base_index] = base_hex

    # أكمل العدد المطلوب بتدرجات إضاءة متناوبة من الأساسي.
    step = 0
    while len(palette) < count:
        step += 1
        delta = 0.12 * step
        new_l = l + delta if step % 2 == 1 else l - delta
        new_l = min(max(new_l, 0.06), 0.94)
        candidate = _hsl_to_hex(h, s, new_l)
        if candidate not in palette:
            palette.append(candidate)
    # قلّص إن كان النمط ينتج أكثر من المطلوب.
    return palette[:count]


def relative_luminance(hex_color: str) -> float:
    """الإضاءة النسبية WCAG (0 للأسود .. 1 للأبيض)."""
    rgb = np.asarray(hex_to_rgb(hex_color), dtype=np.float64) / 255.0
    linear = np.where(
        rgb <= 0.03928,
        rgb / 12.92,
        ((rgb + 0.055) / 1.055) ** 2.4,
    )
    weights = np.array([0.2126, 0.7152, 0.0722])
    return float(np.dot(linear, weights))


def contrast_ratio(color1: str, color2: str) -> float:
    """نسبة تباين WCAG بين لونين (1:1 .. 21:1)."""
    l1 = relative_luminance(color1)
    l2 = relative_luminance(color2)
    lighter, darker = (l1, l2) if l1 >= l2 else (l2, l1)
    return (lighter + 0.05) / (darker + 0.05)


def pick_text_color(background: str,
                    candidates: Sequence[str] = _TEXT_CANDIDATES,
                    min_ratio: float = 4.5) -> str:
    """اختر أول لون نص من المرشحين يحقق تباين ``min_ratio`` على الخلفية.

    إن لم يحقق أي مرشح الحدّ، أرجع المرشح الأعلى تباينًا (أسود أو أبيض
    عمليًا) — فأحدهما يحقق دائمًا 4.5:1 على أي خلفية عادية.
    """
    bg = _normalize_hex(background)
    best = None
    best_ratio = -1.0
    for cand in candidates:
        ratio = contrast_ratio(bg, cand)
        if ratio >= min_ratio:
            return _normalize_hex(cand)
        if ratio > best_ratio:
            best_ratio = ratio
            best = _normalize_hex(cand)
    # احتياط: الأسود أو الأبيض — الأعلى تباينًا.
    black_ratio = contrast_ratio(bg, "#000000")
    white_ratio = contrast_ratio(bg, "#ffffff")
    fallback = "#000000" if black_ratio >= white_ratio else "#ffffff"
    if best_ratio >= max(black_ratio, white_ratio):
        return best  # type: ignore[return-value]
    return fallback


def export_png_strip(palette: Sequence[str], path: str,
                     width: int = 900, height: int = 120) -> str:
    """صدّر شريط ألوان PNG: كل لون عمود متساوٍ.

    يرجع المسار المكتوب. الأبعاد الافتراضية 900×120.
    """
    colors = [_normalize_hex(c) for c in palette]
    if not colors:
        raise ValueError("palette must not be empty")
    if width < len(colors) or height < 1:
        raise ValueError("width/height too small for the palette")
    img = Image.new("RGB", (width, height))
    px = img.load()
    n = len(colors)
    for x in range(width):
        idx = min(x * n // width, n - 1)
        rgb = hex_to_rgb(colors[idx])
        for y in range(height):
            px[x, y] = rgb
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    img.save(path, format="PNG")
    return path


def export_palette_json(base: str, scheme: str, palette: Sequence[str],
                        path: str) -> str:
    """صدّر بيان JSON للوحة: الأساس، النمط، الألوان، ولون نص لكل لون."""
    colors = [_normalize_hex(c) for c in palette]
    manifest = {
        "base": _normalize_hex(base),
        "scheme": scheme,
        "scheme_ar": SCHEME_NAMES_AR.get(scheme, scheme),
        "colors": colors,
        "text_colors": {c: pick_text_color(c) for c in colors},
        "contrast_with_base": {
            c: round(contrast_ratio(_normalize_hex(base), c), 2)
            for c in colors
        },
        "count": len(colors),
    }
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)
    return path


def reel_palette(style: str, count: int = 5) -> List[str]:
    """لوحة افتراضية لأسلوب ريلز موجود (بالاسم العربي)."""
    if style not in REEL_DEFAULTS:
        raise KeyError(
            f"unknown reel style {style!r}; known: {sorted(REEL_DEFAULTS)}")
    spec = REEL_DEFAULTS[style]
    return generate_palette(spec["base"], spec["scheme"], count=count)


if __name__ == "__main__":
    for style, spec in REEL_DEFAULTS.items():
        pal = generate_palette(spec["base"], spec["scheme"])
        print(f"{style} ({spec['base']}, {spec['scheme']}): {pal}")
