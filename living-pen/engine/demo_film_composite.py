"""Demo: film_composite — alpha-over, green-screen key, wipe.

Run:  python3 demo_film_composite.py
Out:  film_demo_out/composite_demo.png (key + wipe mid-frame).
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from film_composite import (HAS_CV2, alpha_over, composite_layers,
                            green_screen_key, wipe_transition,
                            terrain_height_plan, terrain_heightmap,
                            terrain_shaded_relief)

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "film_demo_out")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    print("cv2 available:", HAS_CV2)
    w, h = 360, 240
    # Scene: sky + hills.
    scene = Image.new("RGB", (w, h), (140, 180, 220))
    d = ImageDraw.Draw(scene)
    d.rectangle([0, 170, w, h], fill=(80, 130, 90))
    d.ellipse([250, 40, 310, 100], fill=(255, 220, 120))
    scene = np.asarray(scene)
    # Subject shot on green screen: a red disc on green.
    green = Image.new("RGB", (w, h), (0, 200, 0))
    dg = ImageDraw.Draw(green)
    dg.ellipse([140, 60, 220, 140], fill=(200, 60, 50))
    keyed = green_screen_key(np.asarray(green))
    print("keyed alpha: transparent px =",
          int((keyed[..., 3] == 0).sum()), "of", w * h)
    comp = composite_layers(scene, [
        {"image": keyed, "x": 0, "y": 0, "depth": 0.0},
    ])
    # Wipe from the plain scene to the composited one, mid-wipe.
    wiped = wipe_transition(scene, comp, 0.5, "left")
    sheet = Image.new("RGB", (w * 3 + 20, h), (255, 255, 255))
    sheet.paste(Image.fromarray(scene), (0, 0))
    sheet.paste(Image.fromarray(comp), (w + 10, 0))
    sheet.paste(Image.fromarray(wiped), (2 * w + 20, 0))
    out = os.path.join(OUT_DIR, "composite_demo.png")
    sheet.save(out)
    print("wrote", out)

    # Procedural terrain (glsl-studies model): one shaded relief per
    # kind, same seed, low sun so the landform reads.
    kinds = ["dune", "terrace", "crater", "badlands"]
    panels = []
    for kind in kinds:
        plan = terrain_height_plan(w, h, kind=kind, seed=11)
        relief = terrain_shaded_relief(terrain_heightmap(plan),
                                       sun_elevation=25.0,
                                       sun_azimuth=315.0)
        print(f"terrain {kind}: mean={plan['mean']:.3f} "
              f"fingerprint={plan['fingerprint'][:12]}...")
        panels.append(Image.fromarray(relief))
    terrain_sheet = Image.new("RGB", (w * 4 + 30, h), (255, 255, 255))
    for i, panel in enumerate(panels):
        terrain_sheet.paste(panel, (i * (w + 10), 0))
    terrain_out = os.path.join(OUT_DIR, "composite_terrain.png")
    terrain_sheet.save(terrain_out)
    print("wrote", terrain_out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
