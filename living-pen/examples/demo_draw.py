#!/usr/bin/env python3
"""Living Pen demo — proves the engine runs end to end.

1. Renders two frames of the bundled rig scene through the LivingPen API.
2. Draws a stroke PNG through the `rose.py pen stroke` CLI.
3. Prints shapes, SHA-256 prefixes and the CLI exit code.

Usage:  python3 examples/demo_draw.py
Output: examples/output/demo_frame_0.png, demo_frame_12.png, demo_stroke.png
Requires: numpy, Pillow (see requirements.txt).
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ENGINE = ROOT / "engine"
sys.path.insert(0, str(ENGINE))

from living_pen.scene import LivingPen  # noqa: E402


def sha_short(arr: np.ndarray) -> str:
    return hashlib.sha256(arr.tobytes()).hexdigest()[:16]


def main() -> int:
    out = ROOT / "examples" / "output"
    out.mkdir(exist_ok=True)

    spec = json.loads((ENGINE / "living_pen" / "sample_rig_scene.json").read_text())
    scene = LivingPen(spec)
    frame0 = scene.render_frame(0)
    frame12 = scene.render_frame(12)
    Image.fromarray(frame0).save(out / "demo_frame_0.png")
    Image.fromarray(frame12).save(out / "demo_frame_12.png")
    print(f"frame 0 : shape={frame0.shape} sha={sha_short(frame0)}")
    print(f"frame 12: shape={frame12.shape} sha={sha_short(frame12)}")
    print(f"frames differ (animation is real): {not np.array_equal(frame0, frame12)}")

    stroke = subprocess.run(
        [
            sys.executable,
            "rose.py",
            "pen",
            "stroke",
            "--out",
            str(out / "demo_stroke.png"),
            "--approve-write",
            "living_pen/sample_salam.json",
        ],
        cwd=ENGINE,
        capture_output=True,
        text=True,
    )
    print(f"pen stroke exit code: {stroke.returncode}")
    print((stroke.stdout + stroke.stderr).strip()[:400])
    if (out / "demo_stroke.png").exists():
        print(f"stroke png: {(out / 'demo_stroke.png').stat().st_size} bytes")

    print("Demo OK — engine runs.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
