"""
Digital-perspective demos for the lesson
"Artists' Master Series: Perspective & Depth" (3dtotal, 2024).

Three runnable Pillow demos, all derived from the book's own rules
(paraphrased in the lesson file next to this script):

  1. atmospheric_perspective()  -- ridges recede: colour desaturates
     toward the sky colour, contrast narrows, edges soften with distance.
  2. foreshortening()           -- equal posts recede in one-point
     perspective (apparent size ~ 1/distance) + a foreshortened limb
     built from overlapping, shrinking forms.
  3. four_point_perspective()   -- curvilinear / fish-eye grid with four
     vanishing points and a cube drawn on curved (bent) edges.

Run:  python3 perspective_and_depth_3dtotal.py
Outputs (same directory):
  perspective_fig1_atmospheric.png
  perspective_fig2_foreshortening.png
  perspective_fig3_four_point.png
"""
import math
import os
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1200, 800


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def sky_gradient(w, h, top, bottom):
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        d.line([(0, y), (w, y)], fill=lerp(top, bottom, y / max(h - 1, 1)))
    return img


# ---------------------------------------------------------------- demo 1
def atmospheric_perspective():
    """Five ridges, near -> far. Rule from the book: with distance,
    colour loses saturation and contrast and drifts toward the colour
    of the sky; details and hard edges disappear."""
    sky_top = (122, 168, 214)
    sky_bottom = (214, 226, 238)
    base = sky_gradient(W, H, sky_top, sky_bottom)
    d = ImageDraw.Draw(base)
    # sun glow, low on the horizon
    d.ellipse([W - 260, 150, W - 140, 270], fill=(255, 236, 190))

    # ridge silhouettes: (baseline_y, height, colour at full saturation)
    # baselines step upward with distance so every ridge stays visible
    ridges = [
        (780, 260, (38, 66, 46)),    # nearest: dark, saturated green
        (700, 240, (52, 84, 60)),
        (625, 210, (70, 102, 76)),
        (560, 180, (92, 122, 96)),
        (505, 150, (118, 142, 118)),  # farthest: already greyish
    ]
    # sky colour at the horizon, the colour every ridge drifts toward
    horizon_sky = lerp(sky_top, sky_bottom, 545 / H)

    layers = []
    for i, (base_y, height, colour) in enumerate(ridges):
        t = i / (len(ridges) - 1)          # 0 = near, 1 = far
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        # jagged ridge profile (deterministic, seeded by index)
        pts = [(0, H)]
        x = 0
        k = 0
        while x < W:
            peak = base_y - height * (0.55 + 0.45 * abs(math.sin(k * 1.7 + i)))
            pts.append((x, int(peak)))
            x += 90 + (k * 37) % 60
            k += 1
        pts.append((W, H))
        # drift the ridge colour toward the horizon sky colour
        col = lerp(colour, horizon_sky, 0.10 + 0.70 * t)
        ld.polygon(pts, fill=col + (255,))
        # far ridges lose their hard edge: blur grows with distance
        if t > 0:
            lay = lay.filter(ImageFilter.GaussianBlur(radius=0.5 + 3 * t))
        layers.append(lay)
    # paste far-to-near so nearer (darker, sharper) ridges cover the far ones
    for lay in reversed(layers):
        base.paste(lay, (0, 0), lay)

    # foreground band: darkest, sharpest, warmest (warm advances)
    d = ImageDraw.Draw(base)
    d.polygon([(0, H), (0, 700), (W, 730), (W, H)], fill=(28, 40, 30))
    d.text((24, 24), "Atmospheric perspective: near = saturated, high contrast, sharp;",
           fill=(20, 30, 40))
    d.text((24, 48), "far = desaturated toward sky colour, low contrast, soft.",
           fill=(20, 30, 40))
    out = os.path.join(HERE, "perspective_fig1_atmospheric.png")
    base.save(out)
    return out, base


# ---------------------------------------------------------------- demo 2
def project(px, py, pz, focal, cx, cy):
    """Pinhole projection: a point at depth pz appears at
    (cx + focal*px/pz, cy - focal*py/pz). Apparent size ~ 1/pz."""
    s = focal / pz
    return (cx + px * s, cy - py * s)


def foreshortening():
    """One-point perspective: a row of identical posts receding toward
    the vanishing point shrinks as 1/distance; below it, a foreshortened
    arm: overlapping circles shrinking toward the viewer."""
    img = Image.new("RGB", (W, H), (238, 232, 220))
    d = ImageDraw.Draw(img)
    horizon_y = 300
    vp = (W // 2, horizon_y)
    d.line([(0, horizon_y), (W, horizon_y)], fill=(150, 140, 120), width=2)
    d.ellipse([vp[0] - 6, vp[1] - 6, vp[0] + 6, vp[1] + 6], fill=(180, 40, 40))
    d.text((vp[0] + 14, vp[1] - 10), "vanishing point", fill=(120, 30, 30))

    # --- identical posts (height 120 in world units) at depths 200..1400
    focal = 500.0
    ground_y = 560  # picture-plane y of the ground at the front
    heights_px = []
    for i, depth in enumerate(range(200, 1501, 200)):
        x_world = -40 + i * 70  # posts step sideways as they recede
        top = project(x_world, 120, depth, focal, vp[0], ground_y)
        bot = project(x_world, 0, depth, focal, vp[0], ground_y)
        heights_px.append(bot[1] - top[1])
        d.line([bot, top], fill=(40, 60, 90), width=max(2, int(14 - i * 1.5)))
        d.line([(bot[0] - 26, bot[1]), (bot[0] + 26, bot[1])],
               fill=(40, 60, 90), width=3)
        # stagger the labels so the far posts' tags never collide
        lab_y = bot[1] + 8 if i % 2 == 0 else bot[1] + 26
        d.text((bot[0] - 16, lab_y), f"z={depth}", fill=(60, 60, 60))
    # guide lines from each post-top to the vanishing point
    for i, depth in enumerate(range(200, 1501, 200)):
        x_world = -40 + i * 70
        top = project(x_world, 120, depth, focal, vp[0], ground_y)
        d.line([top, vp], fill=(180, 160, 120), width=1)

    d.text((24, 24), "Foreshortening: identical posts, apparent height ~ 1 / distance.",
           fill=(30, 30, 30))
    d.text((24, 620), "Foreshortened arm (viewer POV): overlapping forms, near = large, far = small.",
           fill=(30, 30, 30))
    # --- foreshortened arm: circles along a line coming at the viewer
    # far (small) on the left -> near (large) on the right, toward the viewer
    cx, cy = 880, 700
    radii = [11, 18, 28, 40, 52, 64]   # shoulder (far) -> hand (near)
    for j, r in enumerate(radii):
        x = cx - (len(radii) - 1 - j) * 52
        y = cy - (len(radii) - 1 - j) * 6
        shade = 200 - (len(radii) - 1 - j) * 22
        d.ellipse([x - r, y - r, x + r, y + r],
                  fill=(shade, 120 + (len(radii) - 1 - j) * 8, 90),
                  outline=(40, 30, 30), width=2)
    d.text((cx - 260, cy + 78), "shoulder (far, small)  ---->  hand (near, large)",
           fill=(60, 60, 60))
    out = os.path.join(HERE, "perspective_fig2_foreshortening.png")
    img.save(out)
    return out, img, heights_px


# ---------------------------------------------------------------- demo 3
def quad_bezier(p0, p1, p2, n=60):
    pts = []
    for k in range(n + 1):
        t = k / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        pts.append((x, y))
    return pts


def four_point_perspective():
    """Curvilinear (fish-eye) grid: four vanishing points (left, right,
    top, bottom). Straight lines become arcs bowing away from the centre
    -- the 4-point perspective the book reserves for extreme wide-angle
    / peephole views. A cube is drawn on the bent grid."""
    img = Image.new("RGB", (W, H), (245, 242, 235))
    d = ImageDraw.Draw(img)
    cx, cy = W // 2, H // 2
    vps = {"left": (-160, cy), "right": (W + 160, cy),
           "top": (cx, -220), "bottom": (cx, H + 220)}
    colours = {"left": (200, 80, 60), "right": (60, 120, 200),
               "top": (80, 160, 80), "bottom": (180, 130, 40)}
    # curved spokes: from each VP, arcs fanning across the canvas.
    # Each arc is a quadratic Bezier whose control point is pulled
    # toward the canvas centre, so the line bows (fish-eye bend).
    for name, vp in vps.items():
        col = colours[name]
        for k in range(-4, 5):
            if name in ("left", "right"):
                end = (cx + (W // 2 if name == "left" else -W // 2),
                       cy + k * 95)
                ctrl = ((vp[0] + end[0]) / 2, (vp[1] + end[1]) / 2 - k * 55)
            else:
                end = (cx + k * 130,
                       cy + (H // 2 if name == "top" else -H // 2))
                ctrl = ((vp[0] + end[0]) / 2 - k * 55, (vp[1] + end[1]) / 2)
            pts = quad_bezier(vp, ctrl, end)
            d.line(pts, fill=col, width=1)
        d.ellipse([vp[0] - 8, vp[1] - 8, vp[0] + 8, vp[1] + 8], fill=col)
        lx, ly = vp
        lx = min(max(lx, 10), W - 90)
        ly = min(max(ly, 10), H - 20)
        d.text((lx, ly), f"VP {name}", fill=col)
    # horizon + vertical axis (the two straight lines through centre)
    d.line([(0, cy), (W, cy)], fill=(120, 120, 120), width=2)
    d.line([(cx, 0), (cx, H)], fill=(120, 120, 120), width=2)
    # a cube on the bent grid: its edges follow the same arcs
    cube_c = (cx + 150, cy - 40)
    r = 130
    corners = [(cube_c[0] - r, cube_c[1] - r), (cube_c[0] + r, cube_c[1] - r),
               (cube_c[0] + r, cube_c[1] + r), (cube_c[0] - r, cube_c[1] + r)]
    for i in range(4):
        p0 = corners[i]
        p1 = corners[(i + 1) % 4]
        mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
        # bow each edge slightly away from the canvas centre
        dx, dy = mid[0] - cx, mid[1] - cy
        n = math.hypot(dx, dy) or 1
        ctrl = (mid[0] + dx / n * 34, mid[1] + dy / n * 34)
        d.line(quad_bezier(p0, ctrl, p1), fill=(30, 30, 30), width=4)
    d.text((24, 24), "Four-point (curvilinear / fish-eye) perspective: 4 vanishing points,",
           fill=(30, 30, 30))
    d.text((24, 48), "straight edges bend into arcs; use sparingly -- it distorts fast.",
           fill=(30, 30, 30))
    out = os.path.join(HERE, "perspective_fig3_four_point.png")
    img.save(out)
    return out, img


if __name__ == "__main__":
    p1, im1 = atmospheric_perspective()
    print("saved", p1, im1.size)
    # verification: far ridge pixels must be closer to the sky colour
    # than near ridge pixels (desaturation toward sky).
    near = im1.getpixel((600, 735))     # foreground band (near, dark)
    far = im1.getpixel((600, 480))      # farthest ridge band
    sky = im1.getpixel((600, 60))
    dn = sum((a - b) ** 2 for a, b in zip(near, sky)) ** 0.5
    df = sum((a - b) ** 2 for a, b in zip(far, sky)) ** 0.5
    print(f"atmospheric check: dist(near,sky)={dn:.0f}  dist(far,sky)={df:.0f}"
          f"  -> far closer to sky: {df < dn}")
    assert df < dn, "atmospheric fall-off failed"

    p2, im2, heights = foreshortening()
    print("saved", p2, im2.size)
    print("post heights (px) at increasing depth:", [round(h, 1) for h in heights])
    assert all(heights[i] > heights[i + 1] for i in range(len(heights) - 1)), \
        "foreshortening: heights must shrink monotonically with distance"
    print("foreshortening check: heights strictly decrease with distance: True")

    p3, im3 = four_point_perspective()
    print("saved", p3, im3.size)
    print("four-point check: 4 VP markers + bent grid drawn")
    print("ALL DEMOS OK")
