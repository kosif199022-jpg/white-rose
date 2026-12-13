#!/usr/bin/env python3
"""Living Pen example #3 — draw the rose: rig frame 0 + Magic Ink plan.

Renders frame 0 of the bundled rig scene
(engine/living_pen/sample_rig_scene.json) through the LivingPen API,
then exports a Magic Ink articulated motion plan for the scene's own
clip ('stretch') through the `motion_plan()` API in
engine/living_pen/magic_ink.py — the same function the CLI
`rose.py pen magic-ink <clip> --out plan.json --approve-write`
calls. The plan is 2 seconds at 12 fps = 24 frames, matching the rig
scene's own timeline (24 frames at 12 fps).

Usage:  PYTHONDONTWRITEBYTECODE=1 python3 draw_rose.py
Output: output/rose_frame_0.png, output/rose_magic_ink_stretch.json
        (next to this script)
Requires: numpy, Pillow (see requirements.txt).

Verified run output (2026-12-02, PYTHONDONTWRITEBYTECODE=1 python3 draw_rose.py):
    frame 0: shape=(128, 96, 3) sha=efd75553ee9c8435
    magic ink: style=magic-ink clip=stretch fps=12 frames=24 -> rose_magic_ink_stretch.json
    pelvis first frame: [0.0, 200.0, 0.0] last frame: [0.0, 200.0, 0.0]
    plan json: 18922 bytes
    Draw OK — rig frame 0 rendered and Magic Ink plan exported.
    (Frame 0 sha matches demo #2's frame 0, efd75553ee9c8435.)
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

from living_pen.magic_ink import CLIPS, motion_plan  # noqa: E402
from living_pen.scene import LivingPen  # noqa: E402


def sha_short(arr: np.ndarray) -> str:
    return hashlib.sha256(arr.tobytes()).hexdigest()[:16]


def main() -> int:
    out = Path(__file__).resolve().parent / "output"
    out.mkdir(exist_ok=True)

    spec = json.loads((ENGINE / "living_pen" / "sample_rig_scene.json").read_text())
    scene = LivingPen(spec)
    frame0 = scene.render_frame(0)
    assert np.array_equal(frame0, scene.render_frame(0)), "frame 0 is not deterministic"
    Image.fromarray(frame0).save(out / "rose_frame_0.png")
    print(f"frame 0: shape={frame0.shape} sha={sha_short(frame0)}")

    clip = next(layer["clip"] for layer in spec["layers"] if layer["kind"] == "rig")
    assert clip in CLIPS, f"unknown clip {clip!r}"
    seconds, fps = 2, spec["timeline"]["fps"]  # 24 frames, matching the scene timeline
    plan = motion_plan(clip, seconds=seconds, fps=fps)
    plan_path = out / f"rose_magic_ink_{clip}.json"
    plan_path.write_text(json.dumps(plan, ensure_ascii=False, allow_nan=False))
    first = plan["frames"][0]["joints"]["pelvis"]
    last = plan["frames"][-1]["joints"]["pelvis"]
    print(f"magic ink: style={plan['style']} clip={plan['clip']} "
          f"fps={plan['fps']} frames={len(plan['frames'])} -> {plan_path.name}")
    print(f"pelvis first frame: {first} last frame: {last}")
    print(f"plan json: {plan_path.stat().st_size} bytes")

    print("Draw OK — rig frame 0 rendered and Magic Ink plan exported.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
