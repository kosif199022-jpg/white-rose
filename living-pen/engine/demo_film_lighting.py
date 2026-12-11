"""Demo: film_lighting — day/dusk/night, vignette, glow, grade,
cast shadow by light elevation.

Run:  python3 demo_film_lighting.py
Out:  film_demo_out/lighting_grades.png (day/dusk/night + grade).
      film_demo_out/lighting_shadow_throw.png (low sun vs high sun).
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from film_lighting import (cast_shadow, glow, grade_dual_scheme,
                           shadow_throw_plan, time_of_day, vignette)

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "film_demo_out")


def test_frame(w=360, h=240):
    img = Image.new("RGB", (w, h), (140, 180, 220))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 170, w, h], fill=(80, 130, 90))
    d.ellipse([250, 40, 310, 100], fill=(255, 220, 120))
    d.rectangle([40, 100, 120, 170], fill=(190, 100, 70))
    return np.asarray(img)


def shadow_scene(w=360, h=240):
    """Top-down sunlit floor + one crate; returns (frame, crate mask).

    Top-down, the shifted silhouette IS the ground shadow — the
    pixelcore fake-3D reading of a cast shadow.
    """
    img = Image.new("RGB", (w, h), (190, 170, 120))  # sunlit floor
    d = ImageDraw.Draw(img)
    d.rectangle([40, 100, 80, 140], fill=(70, 60, 90))  # crate
    d.rectangle([40, 100, 80, 140], outline=(30, 25, 40), width=2)
    mask = np.zeros((h, w), dtype=np.float64)
    mask[100:141, 40:81] = 1.0
    return np.asarray(img), mask


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    base = test_frame()
    variants = [
        ("day", time_of_day(base, "day")),
        ("dusk", time_of_day(base, "dusk")),
        ("night", time_of_day(base, "night")),
        ("grade+glow+vig",
         vignette(glow(grade_dual_scheme(base, 35, 210), strength=0.5))),
    ]
    sheet = Image.new("RGB", (360 * 4 + 30, 240), (255, 255, 255))
    for i, (name, frame) in enumerate(variants):
        print(name, "mean", frame.mean(axis=(0, 1)).round(1))
        sheet.paste(Image.fromarray(frame), (i * 370, 0))
    out = os.path.join(OUT_DIR, "lighting_grades.png")
    sheet.save(out)
    print("wrote", out)

    # Cast shadow: the same crate under a low sun (8 deg, the LOW_SUN
    # elevation) and a high sun (45 deg). Low sun = long soft throw.
    scene, mask = shadow_scene()
    panels = []
    for label, elev in (("low sun 8deg", 8.0), ("high sun 45deg", 45.0)):
        plan = shadow_throw_plan(elev, 0, 20)
        frame = cast_shadow(scene, mask, plan)
        print(label, "plan", plan)
        # Low sun throws the shadow ~142 px right (crate at x 40..80,
        # shadow centre near x 202); high sun ~20 px (near x 90).
        sx = 202 if elev < 20 else 90
        ground = frame[110:130, sx - 12:sx + 13].astype(float).mean()
        print(label, "shadowed floor mean", round(ground, 1))
        assert ground < 150.0  # the throw darkens the floor
        panels.append(frame)
    strip = Image.new("RGB", (360 * 2 + 10, 240), (255, 255, 255))
    for i, frame in enumerate(panels):
        strip.paste(Image.fromarray(frame), (i * 370, 0))
    out2 = os.path.join(OUT_DIR, "lighting_shadow_throw.png")
    strip.save(out2)
    print("wrote", out2)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
