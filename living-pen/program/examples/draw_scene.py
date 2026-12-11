#!/usr/bin/env python3
"""Worked example 1 — draw a scene with the Living Pen engine.

Renders the bundled sample rig scene (engine/living_pen/
sample_rig_scene.json) with LivingPen and saves two frames as PNG,
through the deterministic job runner (skill/code/engine/
deterministic.py): JSON spec in, files out, SHA-256 manifest.

Run from the program root:
    python3 examples/draw_scene.py
    python3 examples/draw_scene.py --frames 0 12 --out examples/output

This is Stage 1 only: a parametric rig rendered by the CPU rasterizer.
It is NOT live pen strokes, NOT calligraphy, NOT ink physics.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))
sys.path.insert(0, str(ROOT / "skill" / "code" / "engine"))

import numpy as np
from PIL import Image

from living_pen.scene import LivingPen
from deterministic import run_job, verify_manifest


def to_image(frame: np.ndarray) -> Image.Image:
    arr = np.asarray(frame)
    if arr.dtype != np.uint8:
        arr = np.clip(arr, 0, 255).astype(np.uint8)
    if arr.ndim == 2:
        return Image.fromarray(arr, mode="L")
    if arr.shape[2] == 4:
        return Image.fromarray(arr, mode="RGBA").convert("RGB")
    return Image.fromarray(arr, mode="RGB")


def produce(spec: dict, out_dir: Path) -> list[str]:
    scene = LivingPen(spec["scene"])
    made = []
    for n in spec["frames"]:
        image = to_image(scene.render_frame(n))
        name = f"rig-frame-{n:03d}.png"
        image.save(out_dir / name)
        made.append(name)
    return made


def main() -> int:
    ap = argparse.ArgumentParser(description="Living Pen scene example")
    ap.add_argument("--frames", type=int, nargs="+", default=[0, 12])
    ap.add_argument("--out", default="examples/output/draw-scene")
    args = ap.parse_args()

    spec_path = ROOT / "engine" / "living_pen" / "sample_rig_scene.json"
    scene_spec = json.loads(spec_path.read_text(encoding="utf-8"))
    spec = {"scene": scene_spec, "frames": args.frames}
    out_dir = ROOT / args.out
    manifest = run_job(spec, produce, out_dir)
    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "out_dir": str(out_dir),
                      "outputs": manifest["outputs"],
                      "manifest_ok": verify_manifest(manifest, out_dir)},
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
