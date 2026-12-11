"""Krita lesson demo — brush engine + layer stack, re-implemented in
pure Python + numpy/Pillow (Krita itself is NOT installed here).

Krita ideas demonstrated (rephrased, original code):
1. A brush dab is a soft round stamp: opacity falls off from the centre
   (gaussian-like), scaled by tablet pressure.
2. A stroke is a chain of dabs spaced along the path (spacing < diameter
   or the stroke breaks into dots).
3. A stabilizer averages recent pen positions so a shaky hand draws a
   smooth line.
4. Layers composite bottom-to-top; each layer has opacity and a blend
   mode (Normal / Multiply / Screen); a layer's pixels never touch the
   layers below until compositing.
5. Animation in Krita is frame-by-frame raster: each frame is a full
   drawing, and onion skin ghosts the neighbouring frames.

Run:  python3 krita_demo.py
Outputs (next to this file): krita_demo.png (layer stack composite),
krita_stroke.png (pressure stroke + stabilizer comparison),
krita_onion.png (onion-skin frame).
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 640, 360
BG = np.zeros((H, W, 4), dtype=np.float32)
BG[:, :, 3] = 255.0  # opaque dark background handled by colour below
BG[:, :, 0:3] = (16, 18, 28)


def soft_dab(radius, hardness=0.6):
    """A brush dab: alpha falls from 1 at centre to 0 at the edge.

    hardness=1 -> hard disc edge; hardness=0 -> full gaussian falloff.
    """
    r = int(math.ceil(radius))
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    dist = np.sqrt(xx ** 2 + yy ** 2) / max(radius, 1e-6)
    alpha = np.clip((1.0 - dist) / max(1.0 - hardness, 1e-6), 0.0, 1.0)
    alpha = np.where(dist <= hardness, 1.0, alpha)
    return alpha.astype(np.float32)


def stamp(canvas, cx, cy, dab, color, pressure=1.0, opacity=1.0):
    """Stamp one dab onto an RGBA float canvas (premultiplied-ish alpha)."""
    r = dab.shape[0] // 2
    x0, y0 = int(cx) - r, int(cy) - r
    x1, y1 = x0 + dab.shape[1], y0 + dab.shape[0]
    cx0, cy0 = max(0, x0), max(0, y0)
    cx1, cy1 = min(W, x1), min(H, y1)
    if cx1 <= cx0 or cy1 <= cy0:
        return
    sub = dab[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0]
    a = sub * pressure * opacity
    region = canvas[cy0:cy1, cx0:cx1]
    for ch in range(3):
        region[:, :, ch] = region[:, :, ch] * (1 - a) + color[ch] * a
    region[:, :, 3] = np.maximum(region[:, :, 3], a * 255.0)


def stroke(canvas, points, radius, color, pressures=None, spacing=0.35, opacity=0.9):
    """Paint a stroke: dabs along the polyline, spaced < diameter apart."""
    if pressures is None:
        pressures = [1.0] * len(points)
    dab = soft_dab(radius)
    step = max(1.0, radius * 2 * spacing)
    for (x0, y0, p0), (x1, y1, p1) in zip(
            zip([p[0] for p in points], [p[1] for p in points], pressures),
            zip([p[0] for p in points[1:]], [p[1] for p in points[1:]], pressures[1:])):
        dist = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(dist / step))
        for i in range(n + 1):
            u = i / n
            stamp(canvas, x0 + (x1 - x0) * u, y0 + (y1 - y0) * u,
                  dab, color, pressure=p0 + (p1 - p0) * u, opacity=opacity)


def stabilize(points, window=5):
    """Krita-style stabilizer: moving average over the last N positions."""
    out = []
    for i in range(len(points)):
        lo = max(0, i - window + 1)
        xs = [p[0] for p in points[lo:i + 1]]
        ys = [p[1] for p in points[lo:i + 1]]
        out.append((sum(xs) / len(xs), sum(ys) / len(ys)))
    return out


def blend(bottom, top, mode):
    """Composite one RGBA float layer over another (Normal/Multiply/Screen)."""
    a = (top[:, :, 3:4] / 255.0)
    if mode == "normal":
        rgb = top[:, :, 0:3]
    elif mode == "multiply":
        rgb = bottom[:, :, 0:3] * top[:, :, 0:3] / 255.0
    elif mode == "screen":
        rgb = 255.0 - (255.0 - bottom[:, :, 0:3]) * (255.0 - top[:, :, 0:3]) / 255.0
    else:
        raise ValueError("unknown blend mode %r" % mode)
    out = bottom.copy()
    out[:, :, 0:3] = bottom[:, :, 0:3] * (1 - a) + rgb * a
    out[:, :, 3] = np.maximum(bottom[:, :, 3], top[:, :, 3])
    return out


def to_image(canvas):
    return Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), "RGBA").convert("RGB")


def main():
    # --- 1) Layer stack: sketch (multiply) + colour (normal) + light (screen)
    sketch = np.zeros((H, W, 4), dtype=np.float32)
    pts = [(80 + i * 8, 200 + 60 * math.sin(i / 6.0)) for i in range(60)]
    stroke(sketch, pts, radius=6, color=(40, 40, 40), opacity=1.0)
    colour = np.zeros((H, W, 4), dtype=np.float32)
    for (x, y) in [(200, 150), (320, 210), (440, 150)]:
        stamp(colour, x, y, soft_dab(55, hardness=0.2), (212, 120, 60), opacity=0.85)
    light = np.zeros((H, W, 4), dtype=np.float32)
    stamp(light, 320, 120, soft_dab(90, hardness=0.1), (255, 240, 200), opacity=0.6)

    composite = blend(BG, sketch, "multiply")
    composite = blend(composite, colour, "normal")
    composite = blend(composite, light, "screen")
    to_image(composite).save(os.path.join(HERE, "krita_demo.png"))

    # --- 2) Pressure stroke + stabilizer comparison
    shaky = [(60 + i * 9, 120 + (18 if i % 2 else -18) + 30 * math.sin(i / 3.0)) for i in range(55)]
    smooth = stabilize(shaky, window=7)
    canvas = np.zeros((H, W, 4), dtype=np.float32)
    canvas[:, :, 3] = 255.0
    canvas[:, :, 0:3] = (24, 26, 40)
    stroke(canvas, shaky, radius=5, color=(150, 150, 150), opacity=0.5)
    stroke(canvas, smooth, radius=7, color=(212, 175, 55), opacity=1.0)
    pressures = [0.3 + 0.7 * abs(math.sin(i / 8.0)) for i in range(55)]
    stroke(canvas, [(60 + i * 9, 280) for i in range(55)], radius=12,
           color=(120, 180, 255), pressures=pressures, opacity=1.0)
    to_image(canvas).save(os.path.join(HERE, "krita_stroke.png"))

    # --- 3) Onion skin: frame N ghosted over frame N+1
    def ball_frame(cx):
        c = np.zeros((H, W, 4), dtype=np.float32)
        stamp(c, cx, 180, soft_dab(30), (220, 80, 80), opacity=1.0)
        return c
    prev = ball_frame(200)
    cur = ball_frame(260)
    onion = blend(np.zeros((H, W, 4), dtype=np.float32) + np.array([16, 18, 28, 255], dtype=np.float32),
                  prev * np.array([1, 1, 1, 0.3], dtype=np.float32), "normal")
    onion = blend(onion, cur, "normal")
    to_image(onion).save(os.path.join(HERE, "krita_onion.png"))

    # --- verification
    # dab centre is opaque, edge is transparent
    dab = soft_dab(10)
    assert dab[10, 10] == 1.0 and dab[0, 0] == 0.0
    # stabilizer actually smooths: max step shrinks
    raw_step = max(abs(shaky[i + 1][1] - shaky[i][1]) for i in range(len(shaky) - 1))
    sm_step = max(abs(smooth[i + 1][1] - smooth[i][1]) for i in range(len(smooth) - 1))
    assert sm_step < raw_step, (raw_step, sm_step)
    # composite: colour blob centre is warm (not background)
    px = tuple(composite[210, 320, 0:3].astype(int))
    assert px[0] > 100 and px[1] > 60, px
    # multiply darkens: sketch line pixel darker than background
    assert tuple(composite[200, 200, 0:3].astype(int))[0] < 60
    # onion skin: ghost ball visible but fainter than current ball
    ghost_px = onion[180, 200, 0]
    cur_px = onion[180, 260, 0]
    assert 16 < ghost_px < cur_px, (ghost_px, cur_px)
    print("krita demo OK: composite + stroke + onion skin saved")
    print("stabilizer max step: raw %.1f -> smoothed %.1f" % (raw_step, sm_step))
    print("composite pixel at blob centre:", px)


if __name__ == "__main__":
    main()
