"""ديمو Natron — تركيب عقدي مبسّط (تنفيذنا الخالص بـ Pillow/numpy).

Natron نفسه (NatronGitHub/Natron) برنامج سطح مكتب غير مثبّت هنا — انظر
الدرس natron.md لخطوات التثبيت. هذا الديمو يطبّق روح عقد Natron من الصفر:
  Read -> Keyer (مفتاح لوني أخضر) -> Despill -> Grade (lift/gain/gamma)
        -> Merge (over) فوق خلفية -> Write
على صورة مولَّدة: خلفية خضراء + دائرة حمراء (شخصية) + صندوق أزرق (دعامة).

التشغيل: python3 natron_demo.py
المخرجات: natron_demo_foreground.png, natron_demo_keyed.png,
           natron_demo_composite.png, natron_demo_result.json
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
W, H = 640, 360


def make_foreground() -> np.ndarray:
    """المقدّمة: خلفية خضراء + دائرة حمراء + صندوق أزرق."""
    img = Image.new("RGB", (W, H), (0, 177, 64))  # أخضر شاشة
    d = ImageDraw.Draw(img)
    d.ellipse([270, 60, 370, 160], fill=(200, 30, 30))   # الشخصية
    d.rectangle([120, 240, 220, 300], fill=(30, 60, 200))  # دعامة
    d.rectangle([430, 250, 520, 290], fill=(220, 180, 40))
    return np.asarray(img).astype(np.float64)


def make_background() -> np.ndarray:
    """الخلفية: تدرّج سماء (غروب) مولَّد برمجيًا."""
    top = np.array([40, 60, 140], dtype=np.float64)
    bottom = np.array([240, 140, 60], dtype=np.float64)
    ramp = np.linspace(0, 1, H)[:, None, None]
    bg = top[None, None, :] * (1 - ramp) + bottom[None, None, :] * ramp
    return np.repeat(np.repeat(bg, W, axis=1), 1, axis=0).astype(np.float64)


def keyer_chroma(rgb: np.ndarray, key=(0.0, 177.0, 64.0),
                 tol: float = 90.0, soft: float = 40.0) -> np.ndarray:
    """عقدة Keyer مبسطة: ألفا 0 قرب اللون المفتاحي، 1 بعيدًا عنه (حافة ناعمة)."""
    dist = np.sqrt(((rgb - np.array(key)) ** 2).sum(axis=2))
    alpha = np.clip((dist - tol) / soft, 0.0, 1.0)
    return alpha


def despill(rgb: np.ndarray, alpha: np.ndarray) -> np.ndarray:
    """إزالة انعكاس الأخضر على حواف المقدّمة (قمع قناة G الزائدة)."""
    out = rgb.copy()
    excess = np.maximum(0.0, rgb[..., 1] - np.maximum(rgb[..., 0], rgb[..., 2]))
    out[..., 1] -= excess * alpha * 0.7
    return np.clip(out, 0, 255)


def grade(rgb: np.ndarray, lift: float = 0.02, gain: float = 1.08,
          gamma: float = 0.95) -> np.ndarray:
    """عقدة Grade: lift ثم gain ثم gamma — كما في Natron (قيم 0..1)."""
    x = np.clip(rgb / 255.0, 0.0, 1.0)
    x = np.clip((x + lift) * gain, 0.0, 1.0)
    return np.clip(x ** gamma, 0.0, 1.0) * 255.0


def merge_over(fg: np.ndarray, alpha: np.ndarray, bg: np.ndarray) -> np.ndarray:
    """عقدة Merge (over): fg*α + bg*(1-α)."""
    a = alpha[..., None]
    return fg * a + bg * (1.0 - a)


def save(arr: np.ndarray, path: Path, mode: str = "RGB") -> None:
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode).save(path)


def main() -> int:
    fg = make_foreground()
    bg = make_background()
    save(fg, HERE / "natron_demo_foreground.png")

    alpha = keyer_chroma(fg)
    keyed = np.dstack([np.clip(fg, 0, 255), alpha * 255])
    Image.fromarray(keyed.astype(np.uint8), "RGBA").save(
        HERE / "natron_demo_keyed.png")

    fg_clean = despill(fg, alpha)
    fg_graded = grade(fg_clean)
    comp = merge_over(fg_graded, alpha, bg)
    save(comp, HERE / "natron_demo_composite.png")

    fg_frac = float(np.mean(alpha > 0.9))
    bg_frac = float(np.mean(alpha < 0.1))
    edge_frac = float(np.mean((alpha >= 0.1) & (alpha <= 0.9)))
    # بكسلات تحقق: مركز الدائرة الحمراء يبقى أحمر، وزاوية خضراء تصبح سماء
    center = comp[110, 320]
    corner = comp[10, 10]
    result = {
        "source": "NatronGitHub/Natron (idea only — our own Pillow/numpy nodes)",
        "foreground_fraction": round(fg_frac, 3),
        "background_fraction": round(bg_frac, 3),
        "soft_edge_fraction": round(edge_frac, 3),
        "center_pixel_rgb": [int(v) for v in center],
        "corner_pixel_rgb": [int(v) for v in corner],
    }
    out = HERE / "natron_demo_result.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))

    # ---- فحوصات
    assert 0.03 < fg_frac < 0.15, fg_frac          # الدائرة+الصندوقان ~8%
    assert bg_frac > 0.8, bg_frac                  # معظم الإطار خلفية مفتاحية
    assert center[0] > 150 and center[1] < 80, center  # الدائرة حمراء
    assert corner[2] > 100 and corner[0] < 80, corner  # الزاوية سماء زرقاء
    print("NATRON DEMO PASS: fg =", round(fg_frac, 3),
          "| bg =", round(bg_frac, 3), "| keying + merge مؤكَّدان")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
