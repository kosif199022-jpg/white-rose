"""Demo: film_camera — push-in, pan, shake on one test frame.

Run:  python3 demo_film_camera.py
Out:  film_demo_out/camera_moves.png (original + 3 moves).
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from film_camera import apply_move, camera_transform, dolly_parallax

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "film_demo_out")


def test_frame(w=360, h=240):
    img = Image.new("RGB", (w, h), (120, 170, 210))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 170, w, h], fill=(70, 120, 80))
    d.ellipse([250, 40, 310, 100], fill=(250, 210, 90))
    d.rectangle([40, 100, 120, 170], fill=(180, 90, 60))
    d.rectangle([200, 120, 260, 170], fill=(90, 60, 120))
    return np.asarray(img)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    base = test_frame()
    moves = [
        ("push-in", {"kind": "push-in", "zoom": 0.25}),
        ("pan", {"kind": "pan", "dx": 0.2, "dy": 0.05}),
        ("shake", {"kind": "shake", "amplitude": 4.0}),
        ("wander", {"kind": "wander", "amplitude": 6.0, "hz": 0.5,
                    "key": "shot-1"}),
        ("settle-push", {"kind": "settle-push", "zoom": 0.12}),
    ]
    sheet = Image.new("RGB", (360 * 6 + 50, 240), (255, 255, 255))
    sheet.paste(Image.fromarray(base), (0, 0))
    for i, (name, move) in enumerate(moves):
        out = camera_transform(base, 1.5, 3.0, move)
        print(name, "->", out.shape, out.dtype)
        sheet.paste(Image.fromarray(out), (370 + i * 370, 0))
    # Parallax: two depth planes shift differently.
    far = np.zeros((240, 360, 4), dtype=np.uint8)
    far[100:170, 40:120] = (180, 90, 60, 255)
    near = np.zeros((240, 360, 4), dtype=np.uint8)
    near[120:170, 200:260] = (90, 60, 120, 255)
    layers = dolly_parallax([
        {"image": far, "depth": 4.0, "x": 0, "y": 0},
        {"image": near, "depth": 0.0, "x": 0, "y": 0},
    ], 3.0, 3.0, pan_frac=0.2)
    for l in layers:
        print("depth", l["depth"], "dx", round(l["x"], 1),
              "scale", round(l["scale"], 3))
    out = os.path.join(OUT_DIR, "camera_moves.png")
    sheet.save(out)
    print("wrote", out)
    # Audit 2026-12-08 (run 6/6): apply_move was public API with no
    # caller — the short pipeline name for camera_transform. Proof:
    # original + the same push-in through apply_move, side by side.
    moved = apply_move(base, {"kind": "push-in", "zoom": 0.25}, 1.5, 3.0)
    assert moved.shape == base.shape
    assert not (moved == base).all()
    proof = Image.new("RGB", (360 * 2 + 10, 240), (255, 255, 255))
    proof.paste(Image.fromarray(base), (0, 0))
    proof.paste(Image.fromarray(moved), (370, 0))
    proof_path = os.path.join(OUT_DIR, "apply_move_proof.png")
    proof.save(proof_path)
    print("wrote", proof_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
