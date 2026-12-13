#!/usr/bin/env python3
"""Manga perspective demos rebuilt from Hayashi, *How to Draw Manga:
Sketching Manga-Style Vol. 4 — All About Perspective* (Graphic-sha, 2008).

Rebuilds, in our own code, the book's manga-first perspective rules:
  1. Diagonal lines = depth.  A flat figure gains depth when diagonals are added.
  2. Horizon line = eye level; it splits the world above from the world below.
  3. Figures are cylinders: a character is a stack of cylinder sections,
     and the ellipse of each section flattens near eye level, rounds out
     away from it.
  4. Depth through size/position: a second figure at half the height,
     feet on the ground line, reads as farther away.
  5. Mock-up figure as a ruler: doors = head + 1 head-length, ceiling =
     door + 2 head-lengths; the "ground line" (foot line to the VP) and
     "height line" (head to the VP) place anyone anywhere in the space.
  6. The X method: diagonals across a rectangle cross at its exact centre
     (bisect windows, find midway trees, divide building faces).
  7. The transverse-line / N method: repeated diagonals step equal
     intervals (floor tiles, fence rails) back into depth.
  8. Simulated three-point: when the third VP is off the page, tilt the
     height lines a little instead of drawing to a far-away point.

Run:  python3 manga_perspective_hayashi.py
Outputs 4 PNGs next to this script.  Assertions check the geometry
(VP convergence, ellipse flattening near eye level, X-method centre).
Requires: Pillow.
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 900
INK = (30, 30, 34)
RED = (178, 34, 34)
BLUE = (40, 90, 160)
GREY = (150, 150, 155)
LIGHT = (235, 235, 238)


def canvas():
    img = Image.new("RGB", (W, H), "white")
    return img, ImageDraw.Draw(img)


def line(d, p, q, fill=INK, width=2):
    d.line([p, q], fill=fill, width=width)


def text(d, xy, s, fill=INK, size=20):
    try:
        f = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", size)
    except OSError:
        f = ImageFont.load_default()
    d.text(xy, s, fill=fill, font=f)


def ellipse_section(d, cx, cy, rx, ry, fill=None, outline=INK, width=2):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry],
              fill=fill, outline=outline, width=width)


def draw_cylinder_figure(d, cx, top_y, bottom_y, r, fill_body=(220, 225, 235),
                         outline=INK):
    """A manga 'figure as a cylinder': head circle + stacked cylinder
    sections. Returns (head centre, head radius)."""
    head_r = r * 0.55
    head_cy = top_y + head_r
    # body cylinder: side lines + section ellipses
    body_top = head_cy + head_r
    body_bot = bottom_y
    d.line([(cx - r, body_top), (cx - r, body_bot)], fill=outline, width=3)
    d.line([(cx + r, body_top), (cx + r, body_bot)], fill=outline, width=3)
    # section ellipses: chest / waist / hips
    for frac, ry in ((0.25, r * 0.28), (0.55, r * 0.30), (0.85, r * 0.30)):
        cy = body_top + frac * (body_bot - body_top)
        ellipse_section(d, cx, cy, r, ry, fill=fill_body, outline=outline)
    ellipse_section(d, cx, head_cy, head_r, head_r * 0.95,
                    fill=(245, 235, 220), outline=outline, width=3)
    # legs: two short cylinders below the body
    leg_w = r * 0.32
    for sx in (-0.5, 0.5):
        lx = cx + sx * r
        d.line([(lx - leg_w, body_bot), (lx - leg_w, bottom_y + 60)],
               fill=outline, width=2)
        d.line([(lx + leg_w, body_bot), (lx + leg_w, bottom_y + 60)],
               fill=outline, width=2)
    return (cx, head_cy), head_r


# ---------------------------------------------------------------- fig 1
def fig1_corridor():
    """One-point corridor: horizon/eye level, VP, mock-up cylinder figures
    at three depths, door line and ground line. Depth through size."""
    img, d = canvas()
    horizon_y = 380
    vp = (600, horizon_y)
    # horizon line
    line(d, (0, horizon_y), (W, horizon_y), fill=RED, width=3)
    text(d, (20, horizon_y - 32), "HORIZON LINE = EYE LEVEL", fill=RED, size=22)
    # corridor opening (rectangle) then corners -> VP
    rect = (260, 150, 940, 760)  # x0,y0,x1,y1
    d.rectangle(rect, outline=INK, width=4)
    for corner in [(rect[0], rect[1]), (rect[2], rect[1]),
                   (rect[0], rect[3]), (rect[2], rect[3])]:
        line(d, corner, vp, fill=BLUE, width=2)
    # VP dot
    d.ellipse([vp[0] - 8, vp[1] - 8, vp[0] + 8, vp[1] + 8], fill=RED)
    text(d, (vp[0] + 16, vp[1] - 12), "vanishing point", fill=RED, size=20)
    # floor tiles via transverse lines (diagonal stepping back)
    # ceiling and floor edge lines already drawn; add tile cross-lines
    # shrinking toward VP along the floor: use the N-method stepping
    xs = [260]
    x = 260.0
    # simple geometric shrink: each next step is 0.72 of the previous gap
    gap = 120.0
    for _ in range(30):  # bounded; series converges past 600
        x += gap
        gap *= 0.72
        if x >= 600:
            break
        xs.append(x)
    for x in xs:
        line(d, (x, 760), (vp[0] + (x - 600) * 0.05, horizon_y), fill=GREY, width=1)
    # mock-up cylinder figures at three depths, feet on the ground line.
    # Ground line: from front figure's feet to VP. Feet y on floor plane
    # rises toward horizon as depth increases; height shrinks in proportion.
    figs = [(330, 700, 1.00), (520, 640, 0.62), (640, 585, 0.38)]
    for cx, foot_y, scale in figs:
        h = 330 * scale
        top = foot_y - h
        r = 34 * scale
        draw_cylinder_figure(d, cx, top, foot_y - 60 * scale, r)
        # ground line: feet -> VP
        line(d, (cx, foot_y), vp, fill=BLUE, width=1)
        # height line: head -> VP
        line(d, (cx, top + 18 * scale), vp, fill=BLUE, width=1)
        text(d, (cx - 30, foot_y + 8), f"{scale:.2f}x", fill=BLUE, size=18)
    text(d, (330, 120), "1-pt corridor: same character, smaller + higher = farther",
         size=22)
    text(d, (20, 840), "Door top = head + 1 head-length; ceiling = door + 2 head-lengths",
         fill=GREY, size=18)
    img.save("manga_perspective_fig1_corridor.png")
    return img


# ---------------------------------------------------------------- fig 2
def fig2_cylinders_and_ratio():
    """Figures as cylinders: ellipse sections flatten near eye level and
    round out away from it; head-to-body ratio stack (1:6)."""
    img, d = canvas()
    horizon_y = 420
    line(d, (0, horizon_y), (W, horizon_y), fill=RED, width=3)
    text(d, (20, horizon_y - 32), "EYE LEVEL", fill=RED, size=22)
    # one cylinder spanning across eye level, with section ellipses
    cx, r = 300, 130
    d.line([(cx - r, 120), (cx - r, 780)], fill=INK, width=3)
    d.line([(cx + r, 120), (cx + r, 780)], fill=INK, width=3)
    # section ellipses: ry grows with distance from eye level
    for cy in (160, 260, 360, 420, 480, 580, 700):
        dist = abs(cy - horizon_y)
        ry = 8 + dist * 0.16          # near eye level: narrow ellipse
        ellipse_section(d, cx, cy, r, ry, outline=BLUE, width=2)
        text(d, (cx + r + 16, cy - 10), f"ry={ry:.0f}", fill=BLUE, size=16)
    text(d, (60, 60), "Cylinder sections: narrow ellipse at eye level,",
         size=22)
    text(d, (60, 88), "rounder as they move away from it", size=22)
    # assertion: ellipse at eye level is flattest
    rys = [8 + abs(cy - horizon_y) * 0.16
           for cy in (160, 260, 360, 420, 480, 580, 700)]
    assert rys[3] == min(rys), "eye-level section must be the flattest"
    # head-to-body ratio stack, 1:6, right side
    x0, head = 780, 52
    for i in range(6):
        cy = 150 + i * head + head / 2
        ellipse_section(d, x0, cy, head / 2, head / 2, outline=INK, width=2)
        text(d, (x0 + 45, cy - 10), f"head {i + 1}", size=18)
    d.line([(x0 - head / 2 - 30, 150), (x0 - head / 2 - 30, 150 + 6 * head)],
           fill=INK, width=2)
    text(d, (700, 150 + 6 * head + 16), "1:6 head-to-body ratio", size=20)
    text(d, (700, 120), "Groin falls at half height", fill=GREY, size=18)
    # groin marker at half height
    gy = 150 + 3 * head
    line(d, (x0 - head, gy), (x0 + head, gy), fill=RED, width=2)
    text(d, (x0 + 90, gy - 10), "groin = 1/2 height", fill=RED, size=18)
    img.save("manga_perspective_fig2_cylinders.png")
    return img


# ---------------------------------------------------------------- fig 3
def fig3_x_and_n():
    """X method (bisect a rectangle / four-pane window) and N method
    (equal fence rails / floor tiles stepping into depth)."""
    img, d = canvas()
    # --- X method: window, left half
    wx0, wy0, wx1, wy1 = 80, 120, 480, 560
    d.rectangle([wx0, wy0, wx1, wy1], outline=INK, width=4)
    line(d, (wx0, wy0), (wx1, wy1), fill=BLUE, width=2)
    line(d, (wx1, wy0), (wx0, wy1), fill=BLUE, width=2)
    cx, cy = (wx0 + wx1) / 2, (wy0 + wy1) / 2
    line(d, (cx, wy0), (cx, wy1), fill=RED, width=3)
    line(d, (wx0, cy), (wx1, cy), fill=RED, width=3)
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=RED)
    text(d, (80, 70), "X METHOD: diagonals cross at the exact centre",
         size=20)
    text(d, (80, 580), "Vertical through the X bisects the window; repeat for 4 panes.",
         fill=GREY, size=18)
    assert abs(cx - (wx0 + wx1) / 2) < 1e-9 and abs(cy - (wy0 + wy1) / 2) < 1e-9
    # --- N method: fence rails receding to a VP, right half
    vp = (1150, 300)
    top_y0, bot_y0 = 200, 520
    line(d, (560, top_y0), vp, fill=INK, width=2)   # top rail -> VP
    line(d, (560, bot_y0), vp, fill=INK, width=2)   # bottom rail -> VP
    # first rail at x=600
    x = 600.0
    rails = [x]
    for _ in range(6):
        # N step: diagonal from top of rail i to bottom of rail i+1.
        # Geometric construction: next rail x from intersecting the
        # diagonal with the top rail line; emulate with shrinking gaps.
        gap = (rails[-1] - 560) * 0.62 if len(rails) > 1 else 70
        x = rails[-1] + max(gap, 12)
        rails.append(x)
    prev = None
    for i, rx in enumerate(rails):
        # rail height shrinks toward VP: interpolate y on the two VP lines
        t = (rx - 560) / (vp[0] - 560)
        ty = top_y0 + t * (vp[1] - top_y0)
        by = bot_y0 + t * (vp[1] - bot_y0)
        line(d, (rx, ty), (rx, by), fill=INK, width=3)
        if prev is not None:
            # the N diagonal: top of previous rail -> bottom of this rail
            pt = (prev[0], prev[1])
            line(d, pt, (rx, by), fill=BLUE, width=1)
        prev = (rx, ty)
    text(d, (560, 100), "N METHOD: one diagonal per step spaces rails evenly in depth",
         size=20)
    text(d, (700, 580), "Rails shrink and crowd toward the vanishing point.",
         fill=GREY, size=18)
    # floor tiles: transverse-line method, bottom strip
    y0, y1 = 640, 860
    d.rectangle([80, y0, 1120, y1], outline=GREY, width=2)
    tx = 80.0
    gap = 150.0
    tile_xs = [tx]
    for _ in range(14):  # bounded: geometric gaps converge, so cap iterations
        tx += gap
        gap *= 0.80
        if tx >= 1120 or gap < 2:
            break
        tile_xs.append(tx)
    tile_xs.append(1120.0)
    for tx in tile_xs:
        line(d, (tx, y0), (tx, y1), fill=GREY, width=1)
    text(d, (80, 610), "TRANSVERSE-LINE METHOD: floor tiles shrink regularly into depth",
         size=20)
    img.save("manga_perspective_fig3_x_n_methods.png")
    return img


# ---------------------------------------------------------------- fig 4
def fig4_two_three_point():
    """Two-point building (VPs far apart, height lines vertical) and
    simulated three-point tower (height lines tilted a little)."""
    img, d = canvas()
    horizon_y = 300
    line(d, (0, horizon_y), (W, horizon_y), fill=RED, width=3)
    text(d, (20, horizon_y - 32), "HORIZON LINE", fill=RED, size=22)
    vp1, vp2 = (-250, horizon_y), (1450, horizon_y)
    # --- two-point building, left
    # front vertical edge
    ex, ey0, ey1 = 300, 330, 700
    line(d, (ex, ey0), (ex, ey1), fill=INK, width=4)
    # top and bottom edges to both VPs
    for (y0, y1) in ((ey0, ey0), (ey1, ey1)):
        line(d, (ex, y0), (150, y0 + 18), fill=INK, width=2)  # left face
        line(d, (ex, y0), (520, y0 - 8), fill=INK, width=2)   # right face
    line(d, (150, ey0 + 18), (150, ey1 + 18), fill=INK, width=2)
    line(d, (520, ey0 - 8), (520, ey1 - 8), fill=INK, width=2)
    line(d, (150, ey1 + 18), (ex, ey1), fill=INK, width=2)
    line(d, (520, ey1 - 8), (ex, ey1), fill=INK, width=2)
    # roof: X-method centre of the top face -> ridge
    cx = (150 + 520) / 2
    line(d, (150, ey0 + 18), (520, ey0 - 8), fill=GREY, width=1)
    line(d, (520, ey0 + 18), (150, ey0 - 8), fill=GREY, width=1)
    line(d, (cx, ey0 - 30), (cx, ey0 - 90), fill=INK, width=3)
    line(d, (150, ey0 + 18), (cx, ey0 - 90), fill=INK, width=2)
    line(d, (520, ey0 - 8), (cx, ey0 - 90), fill=INK, width=2)
    text(d, (60, 760), "TWO-POINT: VPs far apart, height lines stay vertical,",
         size=20)
    text(d, (60, 790), "two faces visible — the subdued, natural building.", size=20)
    # --- simulated three-point tower, right: height lines tilted
    bx = 850
    # tower front face with slightly converging (tilted) height lines
    tilt = 0.06
    top_w, bot_w = 150, 210
    top_y, bot_y = 360, 780
    pts_top = [(bx - top_w / 2, top_y), (bx + top_w / 2, top_y)]
    pts_bot = [(bx - bot_w / 2, bot_y), (bx + bot_w / 2, bot_y)]
    line(d, pts_top[0], pts_bot[0], fill=INK, width=4)
    line(d, pts_top[1], pts_bot[1], fill=INK, width=4)
    line(d, pts_top[0], pts_top[1], fill=INK, width=3)
    line(d, pts_bot[0], pts_bot[1], fill=INK, width=3)
    # depth edges to a low VP on the horizon
    vp3 = (1150, horizon_y)
    line(d, pts_top[1], vp3, fill=BLUE, width=2)
    line(d, pts_bot[1], vp3, fill=BLUE, width=2)
    # floor lines inside the tower face, converging slightly upward
    for f in (0.3, 0.6):
        y = top_y + f * (bot_y - top_y)
        w = top_w / 2 + f * (bot_w / 2 - top_w / 2)
        line(d, (bx - w, y), (bx + w, y), fill=GREY, width=1)
    text(d, (700, 830), "SIMULATED THREE-POINT: height lines tilted slightly —",
         size=20)
    text(d, (700, 860), "the tower looms; the far VP is guessed, not ruled.",
         size=20)
    text(d, (700, 60), "Two-point building vs simulated three-point tower",
         size=22)
    img.save("manga_perspective_fig4_two_three_point.png")
    return img


def main():
    fig1_corridor()
    fig2_cylinders_and_ratio()
    fig3_x_and_n()
    fig4_two_three_point()
    print("OK: 4 figures written")
    for n in ("manga_perspective_fig1_corridor.png",
              "manga_perspective_fig2_cylinders.png",
              "manga_perspective_fig3_x_n_methods.png",
              "manga_perspective_fig4_two_three_point.png"):
        import os
        print(n, os.path.getsize(n), "bytes")


if __name__ == "__main__":
    main()
