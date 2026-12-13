#!/usr/bin/env python3
"""Perspective Sketching demos — after Jorge Paricio, *Perspective Sketching*
(Rockport, 2015). Pure Pillow, no external assets.

Demo 1: two-point perspective box with vanishing points far apart (Paricio's
anti-distortion rule) vs. forced perspective with VPs too close.
Demo 2: eye level / horizon-line figure scaling — every figure's eyes sit on
the horizon line (HL ~1.7 m) no matter how near or far.
Demo 3: digital block-out underlay — a wireframe "white model" of boxes
(underlay) traced over with heavier contour + marker-tone passes, the
SketchUp-underlay workflow from Chapter 3.
Run:  python3 perspective_sketching_paricio.py
Outputs: perspective_sketching_paricio_fig1.png / fig2 / fig3 next to this script.
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 800
WHITE = (255, 255, 255)
INK = (30, 30, 30)
RED = (200, 40, 40)
GREEN = (30, 140, 60)
BLUE = (40, 80, 200)
GRAY = (150, 150, 150)
LIGHT = (210, 210, 210)


def _font(size):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def project_box(cx, cy, cz, w, d, h, vp_left, vp_right, horizon_y, k=0.45):
    """Return the 8 projected corners of a box in two-point perspective.

    The box centre sits at (cx, cy) on the ground plane; its front vertical
    edge is at x=cx. Left/right faces recede toward the two VPs on the
    horizon line. Depth is faked by a convergence factor: the farther a
    corner is from the front edge, the closer it is pulled toward its VP.
    """
    # front face (nearest): full width/height
    fx0, fx1 = cx - w / 2, cx + w / 2
    top_y, bot_y = cy - h, cy
    # receding corners: pull toward VPs by a factor k (0..1)
    lx = fx0 + (vp_left[0] - fx0) * k
    rx = fx1 + (vp_right[0] - fx1) * k
    # receded top/bottom edges converge toward the horizon line
    ltop = top_y + (horizon_y - top_y) * k * 0.55
    lbot = bot_y + (horizon_y - bot_y) * k * 0.55
    rtop = top_y + (horizon_y - top_y) * k * 0.55
    rbot = bot_y + (horizon_y - bot_y) * k * 0.55
    # corners: front-top-left, front-top-right, front-bot-right, front-bot-left,
    # back-top-left, back-top-right, back-bot-right, back-bot-left
    return [(fx0, top_y), (fx1, top_y), (fx1, bot_y), (fx0, bot_y),
            (lx, ltop), (rx, rtop), (rx, rbot), (lx, lbot)]


def draw_box(dr, corners, outline, width=3, fill=None):
    ftl, ftr, fbr, fbl, btl, btr, bbr, bbl = corners
    if fill:
        dr.polygon([ftl, ftr, fbr, fbl], fill=fill)
        dr.polygon([ftr, btr, bbr, fbr], fill=fill)
        dr.polygon([ftl, btl, bbl, fbl], fill=fill)
    for a, b in [(ftl, ftr), (ftr, fbr), (fbr, fbl), (fbl, ftl),
                 (ftl, btl), (ftr, btr), (fbr, bbr), (fbl, bbl),
                 (btl, btr), (btr, bbr), (bbr, bbl), (bbl, btl)]:
        dr.line([a, b], fill=outline, width=width)


def fig1_vanishing_points():
    """Two-point perspective: VPs far apart (good) vs. VPs too close (forced)."""
    img = Image.new("RGB", (W, H), WHITE)
    dr = ImageDraw.Draw(img)
    f = _font(26)
    fs = _font(20)
    horizon = 300

    # --- left panel: VPs far apart ---
    dr.text((40, 20), "VPs FAR APART — no distortion", font=f, fill=INK)
    dr.line([(40, horizon), (560, horizon)], fill=RED, width=2)
    dr.text((40, horizon - 30), "horizon line (HL)", font=fs, fill=RED)
    vp_l, vp_r = (30, horizon), (590, horizon)
    for vp, c in ((vp_l, GREEN), (vp_r, BLUE)):
        dr.ellipse([vp[0] - 7, vp[1] - 7, vp[0] + 7, vp[1] + 7], fill=c)
    dr.text((vp_l[0] - 8, horizon + 12), "VP-L", font=fs, fill=GREEN)
    dr.text((vp_r[0] - 8, horizon + 12), "VP-R", font=fs, fill=BLUE)
    box = project_box(300, 620, 0, 220, 160, 230, vp_l, vp_r, horizon, k=0.35)
    draw_box(dr, box, INK, width=4)
    # construction lines to VPs
    for corner, vp in ((box[0], vp_l), (box[1], vp_r), (box[4], vp_l), (box[5], vp_r)):
        dr.line([corner, vp], fill=LIGHT, width=1)

    # --- right panel: VPs too close (forced) ---
    dr.text((640, 20), "VPs TOO CLOSE — forced, distorted", font=f, fill=INK)
    dr.line([(640, horizon), (1160, horizon)], fill=RED, width=2)
    vp_l2, vp_r2 = (700, horizon), (1060, horizon)
    for vp, c in ((vp_l2, GREEN), (vp_r2, BLUE)):
        dr.ellipse([vp[0] - 7, vp[1] - 7, vp[0] + 7, vp[1] + 7], fill=c)
    dr.text((vp_l2[0] - 8, horizon + 12), "VP-L", font=fs, fill=GREEN)
    dr.text((vp_r2[0] - 8, horizon + 12), "VP-R", font=fs, fill=BLUE)
    box2 = project_box(880, 620, 0, 220, 160, 230, vp_l2, vp_r2, horizon, k=0.65)
    draw_box(dr, box2, INK, width=4)
    dr.text((40, 700), "Rule: keep vanishing points far apart and far from the object,",
            font=fs, fill=INK)
    dr.text((40, 730), "or the object looks strangely built — distortion, not design.",
            font=fs, fill=INK)
    img.save("perspective_sketching_paricio_fig1.png")
    return img


def stick_figure(dr, x, ground_y, height, colour=INK, width=3):
    """A simple figure whose eye level is ground_y - height + head offset."""
    head_r = max(4, height * 0.09)
    head_cy = ground_y - height + head_r
    eye_y = head_cy  # eyes ~ centre of head
    dr.ellipse([x - head_r, head_cy - head_r, x + head_r, head_cy + head_r],
               outline=colour, width=width)
    body_top = head_cy + head_r
    dr.line([(x, body_top), (x, ground_y - height * 0.42)], fill=colour, width=width)
    dr.line([(x, body_top + height * 0.10), (x - height * 0.16, body_top + height * 0.28)],
            fill=colour, width=width)
    dr.line([(x, body_top + height * 0.10), (x + height * 0.16, body_top + height * 0.28)],
            fill=colour, width=width)
    hip_y = ground_y - height * 0.42
    dr.line([(x, hip_y), (x - height * 0.14, ground_y)], fill=colour, width=width)
    dr.line([(x, hip_y), (x + height * 0.14, ground_y)], fill=colour, width=width)
    return eye_y


def fig2_eye_level():
    """Horizon line at 1.7 m: every figure's eyes align with it, near or far."""
    img = Image.new("RGB", (W, H), WHITE)
    dr = ImageDraw.Draw(img)
    f = _font(26)
    fs = _font(20)
    horizon = 340
    dr.text((40, 20), "EYE LEVEL: every figure's eyes sit on the horizon line",
            font=f, fill=INK)
    dr.line([(0, horizon), (W, horizon)], fill=RED, width=3)
    dr.text((40, horizon - 32), "horizon line = eye level, 1.7 m (5'6\")", font=fs, fill=RED)
    dr.line([(0, 640), (W, 640)], fill=LIGHT, width=2)
    dr.text((40, 655), "ground plane (near) — farther figures stand higher on the page",
            font=fs, fill=GRAY)
    # figures at increasing "distance": farther figures are smaller AND their
    # feet sit higher on the page (closer to the horizon), but every figure's
    # eyes land exactly on the horizon line.  With eye_y = horizon and
    # head radius = 0.09 * height, height = (feet_y - horizon) / 0.91.
    specs = [(180, 640), (420, 560), (640, 505), (830, 465), (990, 435)]
    eyes = []
    for x, feet_y in specs:
        h = (feet_y - horizon) / 0.91
        eyes.append(stick_figure(dr, x, feet_y, h))
    # dashed eye-level check lines
    for x, eye in zip([s[0] for s in specs], eyes):
        dr.line([(x - 30, eye), (x + 30, eye)], fill=BLUE, width=2)
    dr.text((40, 700), "Near or far, big or small: scale each figure so its eyes meet the HL.",
            font=fs, fill=INK)
    dr.text((40, 730), "That single check keeps a whole crowd believable in one scene.",
            font=fs, fill=INK)
    img.save("perspective_sketching_paricio_fig2.png")
    return img


def fig3_blockout_underlay():
    """Digital block-out: wireframe white-model underlay + traced contour + tone."""
    img = Image.new("RGB", (W, H), WHITE)
    dr = ImageDraw.Draw(img)
    f = _font(26)
    fs = _font(20)
    horizon = 260
    dr.text((40, 20), "DIGITAL BLOCK-OUT: rough white model -> traced contour -> tone",
            font=f, fill=INK)
    dr.line([(40, horizon), (1160, horizon)], fill=LIGHT, width=1)
    vp_l, vp_r = (60, horizon), (1140, horizon)

    # Stage 1: wireframe underlay (red, like Paricio's SketchUp lines in red)
    boxes = [
        project_box(240, 620, 0, 170, 130, 300, vp_l, vp_r, horizon, k=0.2),
        project_box(620, 620, 0, 190, 140, 190, vp_l, vp_r, horizon, k=0.2),
        project_box(1000, 620, 0, 140, 110, 120, vp_l, vp_r, horizon, k=0.2),
    ]
    for b in boxes:
        draw_box(dr, b, RED, width=1)
    dr.text((40, 690), "1  UNDERLAY — rough boxes only; perspective & proportion solved here",
            font=fs, fill=RED)

    # Stage 2: traced contour (heavy outline on the middle box) + tone passes
    mid = boxes[1]
    draw_box(dr, mid, INK, width=5)
    # marker tone: two gray passes on the side faces
    dr.polygon([mid[1], mid[5], mid[6], mid[2]], fill=(200, 200, 200))
    dr.polygon([mid[1], mid[5], mid[6], mid[2]], outline=INK, width=5)
    dr.polygon([mid[0], mid[4], mid[7], mid[3]], fill=(225, 225, 225))
    dr.polygon([mid[0], mid[4], mid[7], mid[3]], outline=INK, width=5)
    # re-draw front face outline heavy
    ftl, ftr, fbr, fbl = mid[0], mid[1], mid[2], mid[3]
    for a, b in [(ftl, ftr), (ftr, fbr), (fbr, fbl), (fbl, ftl)]:
        dr.line([a, b], fill=INK, width=5)
    # ground shadow
    dr.ellipse([545, 620, 700, 645], fill=(180, 180, 180))
    dr.text((40, 720), "2  TRACE — heavy contour over the underlay; never re-solve perspective",
            font=fs, fill=INK)
    dr.text((40, 750), "3  TONE — one or two gray marker passes; background darkest, foreground lightest",
            font=fs, fill=INK)
    img.save("perspective_sketching_paricio_fig3.png")
    return img


if __name__ == "__main__":
    fig1_vanishing_points()
    fig2_eye_level()
    fig3_blockout_underlay()
    print("OK: fig1, fig2, fig3 written")
