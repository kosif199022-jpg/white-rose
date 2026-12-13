"""ديمو درس PixelFX — مؤثر pixel-art كامل بوحدة محرك القلم الحي.

يستخدم engine/pixel_fx.py (إعادة تنفيذ خالصة لأفكار patch-gg/pixelfx):
1) يرسم مشهدًا اختباريًا (تدرّج سماء + شمس + أرضية).
2) يكمّمه إلى لوحة نار من 6 ألوان مع dithering مرتّب (Bayer).
3) يكبّر بكسلاته (pixelate) بلا تنعيم.
4) يولّد مؤثر ضربة (شحنة → وميض صدمة → انتشار → تلاشٍ) مع اهتزاز شاشة.
5) يتحقق: عدد الألوان ≤ 6، 12 إطارًا، الإطار الأخير فارغ، والحتمية
   (تشغيلان بالبذرة نفسها يعطيان البايتات نفسها).

التشغيل:  python3 pixelfx_demo.py
المخرجات: pixelfx_demo_out/ بجانب هذا الملف.
"""

import hashlib
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "engine"))

import numpy as np
from PIL import Image, ImageDraw

from pixel_fx import (PALETTES, impact_frame, pixelate, quantize_palette,
                      render_hit_effect, screen_shake, spark_burst_frames)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "pixelfx_demo_out")
os.makedirs(OUT, exist_ok=True)


def test_scene(w=192, h=144):
    """مشهد اختباري: سماء متدرجة + شمس + أرضية + شخصية مبسطة."""
    arr = np.zeros((h, w, 3), dtype=np.uint8)
    for y in range(h):
        arr[y, :] = (20 + y // 2, 30 + y // 3, 90 + y // 2)
    img = Image.fromarray(arr, "RGB")
    d = ImageDraw.Draw(img)
    d.ellipse([140, 12, 176, 48], fill=(255, 220, 90))
    d.rectangle([0, 110, w, h], fill=(40, 90, 40))
    d.rectangle([88, 62, 104, 110], fill=(180, 60, 40))   # جسم الشخصية
    d.ellipse([90, 46, 102, 62], fill=(240, 200, 160))    # رأس
    return img


def md5_of(frames):
    h = hashlib.md5()
    for f in frames:
        h.update(f.tobytes())
    return h.hexdigest()


def main():
    scene = test_scene()
    scene.save(os.path.join(OUT, "scene_original.png"))

    # 1) تكميم بلوحة النار + Bayer
    q = quantize_palette(scene, PALETTES["fire"], dither="bayer")
    q.save(os.path.join(OUT, "scene_fire_palette.png"))
    colors = q.getcolors(maxcolors=1000000)
    n_colors = len(colors)
    print(f"quantized colors: {n_colors} (palette has 6)")

    # 2) تكبير البكسلات
    px = pixelate(q, scale=4)
    px.save(os.path.join(OUT, "scene_pixelated.png"))
    assert px.size == q.size

    # 3) مؤثر ضربة كامل
    frames = render_hit_effect(size=(96, 72), palette="fire", n_frames=12,
                               seed=7, shake_amp=2, flash_at=1)
    big = [f.resize((384, 288), Image.NEAREST) for f in frames]
    big[0].save(os.path.join(OUT, "hit_effect.gif"), save_all=True,
                append_images=big[1:], duration=33, loop=0)
    last_empty = not any(p != (12, 10, 18) for p in frames[-1].getdata())
    print(f"hit frames: {len(frames)} | last frame empty: {last_empty}")

    # 4) الحتمية: البذرة نفسها = الإطارات نفسها (تشغيل كامل مرتين)
    full_a = render_hit_effect(size=(96, 72), palette="fire", n_frames=12,
                               seed=7, shake_amp=2, flash_at=1)
    full_b = render_hit_effect(size=(96, 72), palette="fire", n_frames=12,
                               seed=7, shake_amp=2, flash_at=1)
    det = md5_of(full_a) == md5_of(full_b)
    print(f"deterministic (same seed -> same frames): {det}")

    # 5) إطار صدمة منفرد
    flash = impact_frame(q, flash=0.5, border=2)
    flash.save(os.path.join(OUT, "scene_impact_flash.png"))

    ok = n_colors <= 6 and len(frames) == 12 and last_empty and det
    print("PIXELFX DEMO:", "PASS" if ok else "FAIL", "->", OUT)
    assert ok
    return 0


if __name__ == "__main__":
    sys.exit(main())
