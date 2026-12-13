#!/usr/bin/env python3
"""Living Pen demo #2 — rig-scene frames 0, 6, 12.

Renders three frames of the bundled rig scene
(engine/living_pen/sample_rig_scene.json) through the LivingPen API
and saves them as PNGs. Unlike examples/demo_draw.py (frames 0 and 12
plus a `rose.py pen stroke` CLI call), this demo is API-only and adds
the midpoint frame 6, so the animation can be checked at start,
middle and end.

Usage:  PYTHONDONTWRITEBYTECODE=1 python3 demo_scene.py
Output: output/demo_scene_frame_0.png, demo_scene_frame_6.png,
        demo_scene_frame_12.png (next to this script)
Requires: numpy, Pillow (see requirements.txt).

Verified run output (2026-12-02, PYTHONDONTWRITEBYTECODE=1 python3 demo_scene.py):
    frame  0: shape=(128, 96, 3) sha=efd75553ee9c8435
    frame  6: shape=(128, 96, 3) sha=33cb46d57c120ee0
    frame 12: shape=(128, 96, 3) sha=569b8c7bb6585da4
    frames differ (animation is real): True
    Demo OK — rig scene renders frames 0, 6, 12.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]  # living-pen-build/
ENGINE = ROOT / "engine"
sys.path.insert(0, str(ENGINE))

from living_pen.scene import LivingPen  # noqa: E402

FRAMES = (0, 6, 12)


def sha_short(arr: np.ndarray) -> str:
    return hashlib.sha256(arr.tobytes()).hexdigest()[:16]


def main() -> int:
    out = Path(__file__).resolve().parent / "output"
    out.mkdir(exist_ok=True)

    spec = json.loads((ENGINE / "living_pen" / "sample_rig_scene.json").read_text())
    scene = LivingPen(spec)
    frames = {}
    for n in FRAMES:
        frame = scene.render_frame(n)
        frames[n] = frame
        Image.fromarray(frame).save(out / f"demo_scene_frame_{n}.png")
        print(f"frame {n:2d}: shape={frame.shape} sha={sha_short(frame)}")

    differ = not (
        np.array_equal(frames[0], frames[6])
        and np.array_equal(frames[6], frames[12])
    )
    print(f"frames differ (animation is real): {differ}")
    print("Demo OK — rig scene renders frames 0, 6, 12.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
