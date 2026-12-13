"""Minimal Manim-style scene, pure Python + Pillow.

Scene: SquareToCircle — a square morphs into a circle with smooth
(ease-in-out) easing, exactly the canonical Manim example, re-implemented
as a frame function: frame(t) -> PIL Image, t in [0, 1].

Run:  python3 manim-motion-demo.py
Out:  frames/frame_XXX.png  +  manim-motion-demo.gif
"""
import math
import os

from PIL import Image, ImageDraw

W, H = 1280, 720
N_FRAMES = 60  # 2 seconds at 30 fps
OUT = os.path.dirname(os.path.abspath(__file__))
FRAMES_DIR = os.path.join(OUT, "manim-motion-frames")
GOLD = (212, 175, 55)
BG = (16, 18, 28)


def smooth(t: float) -> float:
    """Manim's default rate function: smooth ease-in-out (3t^2 - 2t^3)."""
    return 3 * t * t - 2 * t * t * t


def frame(t: float) -> Image.Image:
    """One frame of the scene at progress t in [0, 1]."""
    a = smooth(max(0.0, min(1.0, t)))  # eased progress
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    size = 300
    x0, y0 = (W - size) // 2, (H - size) // 2
    x1, y1 = x0 + size, y0 + size
    # Morph: square -> circle by growing the corner radius 0 -> size/2.
    radius = int(a * size / 2)
    d.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=GOLD)
    # Progress bar (the "timeline" of the animation)
    d.rectangle([80, H - 60, 80 + int(a * (W - 160)), H - 40], fill=GOLD)
    return img


def main() -> None:
    os.makedirs(FRAMES_DIR, exist_ok=True)
    images = []
    for i in range(N_FRAMES):
        t = i / (N_FRAMES - 1)
        im = frame(t)
        im.save(os.path.join(FRAMES_DIR, f"frame_{i:03d}.png"))
        images.append(im)
    images[0].save(
        os.path.join(OUT, "manim-motion-demo.gif"),
        save_all=True, append_images=images[1:], duration=1000 // 30, loop=0,
    )
    print(f"wrote {N_FRAMES} frames to {FRAMES_DIR}")
    print(f"wrote {os.path.join(OUT, 'manim-motion-demo.gif')}")


if __name__ == "__main__":
    main()
