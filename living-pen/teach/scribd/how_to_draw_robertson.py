#!/usr/bin/env python3
"""Robertson How to Draw — executable demos (Lesson: how-to-draw-robertson).

Draws, with Pillow only:
  1. A 2-point perspective box built exactly by the book's 5 steps
     (HL, front vertical, LVP/RVP, draw-through hidden edges).
  2. A freehand warm-up sheet: parallel lines + point-to-point lines.
  3. A 2-point perspective grid (Brewer-style: VP lines + diagonal VP
     subdivision) with an ellipse (circle in perspective) placed on it.
  4. Cone of Vision diagram (ch. 2): 60 deg COV (50mm lens, green) vs
     90 deg COV (red), Station Point, Picture Plane, CVP/LVP/RVP.
  5. Ellipse degree check (ch. 5): correct ellipse with minor axis,
     bounding box and tangency points, next to too-small/too-big degrees.
  6. X-Y-Z section drawing (ch. 6): Y-plane centerline, Z-plane top view,
     X sections, and the silhouette line tangent to them.
  7. Primitive -> complex drill (deepening 1): 2-point box, cylinder
     (two ellipses on one minor axis), combined box + cylinder on its
     top face.
  8. Ellipse degree ladder (deepening 3): the same circle at 10/20/35/
     55/85 degrees approaching the horizon, plus a turned wheel whose
     minor axis is found first.
  9. Blank-page environment (deepening 2 + 5): 1-point grid, HL at the
     lower third, value bands for atmospheric perspective, boxes at
     three depths, human figures for scale.

Run:  python3 how_to_draw_robertson.py
Outputs: robertson_fig1_twopoint_box.png, robertson_fig2_warmup.png,
          robertson_fig3_grid_ellipse.png, robertson_fig4_cone_of_vision.png,
          robertson_fig5_ellipse_degree.png, robertson_fig6_xyz_sections.png,
          robertson_fig7_primitive_to_complex.png,
          robertson_fig8_ellipse_degree_ladder.png,
          robertson_fig9_blank_page_environment.png
          (in this directory)
"""
from PIL import Image, ImageDraw
import math, os

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1200, 800
INK = (25, 25, 25)
LIGHT = (150, 150, 150)
BLUE = (40, 90, 200)
RED = (200, 40, 40)
GREEN = (30, 140, 60)
GOLD = (180, 130, 20)


def canvas():
    img = Image.new("RGB", (W, H), "white")
    return img, ImageDraw.Draw(img)


# ---------------------------------------------------------------- fig 1
def fig1_twopoint_box():
    img, d = canvas()
    # Horizon line + vanishing points (book pp. 015-016, steps 1-2)
    hl_y = 300
    lvp = (80, hl_y)
    rvp = (1120, hl_y)
    d.line([(0, hl_y), (W, hl_y)], fill=LIGHT, width=2)
    for vp, name in ((lvp, "LVP"), (rvp, "RVP")):
        d.ellipse([vp[0] - 7, vp[1] - 7, vp[0] + 7, vp[1] + 7],
                  outline=RED, width=3)
        d.text((vp[0] - 15, vp[1] + 12), name, fill=RED)
    d.text((10, hl_y - 25), "HL (Horizon Line)", fill=LIGHT)

    # Step 1: front vertical corner of the box
    fx, top, bot = 600, 380, 620
    d.line([(fx, top), (fx, bot)], fill=INK, width=4)

    # Step 2-3: X/Y axes to the VPs from bottom and top of the vertical
    def to_vp(p, vp, color, width=2):
        d.line([p, vp], fill=color, width=width)

    to_vp((fx, bot), lvp, LIGHT)
    to_vp((fx, bot), rvp, LIGHT)
    to_vp((fx, top), lvp, LIGHT)
    to_vp((fx, top), rvp, LIGHT)

    # Step 3: two new verticals at chosen distances along the base lines.
    # Left face: a point on the bottom-left ray; right face likewise.
    def lerp(a, b, t):
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

    lb_bot = lerp((fx, bot), lvp, 0.45)   # bottom of left vertical
    rb_bot = lerp((fx, bot), rvp, 0.45)   # bottom of right vertical
    # Top of each new vertical: same x, on the top ray to the same VP.
    def ray_y_at_x(p_from, vp, x):
        # y on the line p_from -> vp at given x
        t = (x - p_from[0]) / (vp[0] - p_from[0])
        return p_from[1] + (vp[1] - p_from[1]) * t

    lb_top = (lb_bot[0], ray_y_at_x((fx, top), lvp, lb_bot[0]))
    rb_top = (rb_bot[0], ray_y_at_x((fx, top), rvp, rb_bot[0]))
    for x0, y0, y1 in ((lb_bot[0], lb_bot[1], lb_top[1]),
                       (rb_bot[0], rb_bot[1], rb_top[1])):
        d.line([(x0, y0), (x0, y1)], fill=INK, width=3)

    # Step 4: close the box — top edges to the VPs + hidden back vertical.
    to_vp(lb_top, rvp, LIGHT)
    to_vp(rb_top, lvp, LIGHT)
    # Back corner: intersection of the two top closing rays (approx. by
    # construction: x where the left-top ray to RVP meets the right-top
    # ray to LVP). Solve the two lines.
    def intersect(p1, p2, p3, p4):
        x1, y1, x2, y2 = *p1, *p2
        x3, y3, x4, y4 = *p3, *p4
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        assert abs(den) > 1e-9, "closing rays are parallel"
        px = ((x1 * y2 - y1 * x2) * (x3 - x4)
              - (x1 - x2) * (x3 * y4 - y3 * x4)) / den
        py = ((x1 * y2 - y1 * x2) * (y3 - y4)
              - (y1 - y2) * (x3 * y4 - y3 * x4)) / den
        return (px, py)

    back_top = intersect(lb_top, rvp, rb_top, lvp)
    # Back BOTTOM corner: same construction on the bottom face — the
    # intersection of the bottom closing rays (lb_bot -> RVP, rb_bot -> LVP).
    # (Earlier draft wrongly dropped a vertical from back_top; that made a
    # pointed bottom. Fixed 2026-12-02 after visual inspection.)
    back_bot = intersect(lb_bot, rvp, rb_bot, lvp)
    # Step 5: darken visible edges; keep construction lines light
    # (draw-through: hidden back vertical stays light/dashed).
    d.line([(fx, top), lb_top], fill=INK, width=4)
    d.line([(fx, top), rb_top], fill=INK, width=4)
    d.line([(fx, bot), lb_bot], fill=INK, width=4)
    d.line([(fx, bot), rb_bot], fill=INK, width=4)
    d.line([lb_top, back_top], fill=INK, width=3)
    d.line([rb_top, back_top], fill=INK, width=3)
    d.line([lb_bot, back_bot], fill=INK, width=3)
    d.line([rb_bot, back_bot], fill=INK, width=3)
    # Hidden (draw-through) back vertical: dashed light line.
    y = back_top[1]
    while y < back_bot[1]:
        d.line([(back_top[0], y), (back_top[0], min(y + 10, back_bot[1]))],
               fill=BLUE, width=2)
        y += 20
    d.text((20, 20), "Robertson 2-point box — steps 1-5 (pp. 015-016)",
           fill=INK)
    d.text((20, 50), "Light lines = construction (draw-through); dark = visible edges",
           fill=LIGHT)
    out = os.path.join(HERE, "robertson_fig1_twopoint_box.png")
    img.save(out)
    return out


# ---------------------------------------------------------------- fig 2
def fig2_warmup():
    img, d = canvas()
    d.text((20, 20), "Warm-up sheet (p. 014): parallel lines + point-to-point",
           fill=INK)
    # Parallel lines, ~3 inch range feel: evenly spaced, light, one pass.
    y = 100
    for i in range(9):
        d.line([(80, y), (520, y)], fill=INK if i % 3 == 0 else LIGHT,
               width=2)
        y += 28
    d.text((80, y + 8), "Parallel lines — same length, same spacing, one pass each",
           fill=LIGHT)
    # Point-to-point: two dots, one straight ghosted line between them.
    pts = [(700, 120), (1080, 200), (760, 420), (1100, 480), (900, 640)]
    for (x, y) in pts:
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=RED)
    for a, b in zip(pts, pts[1:]):
        d.line([a, b], fill=INK, width=3)
    # Arch-correction demo (p. 014): red arch, green counter-arch, blue true.
    cx, cy = 900, 600
    d.arc([cx - 160, cy - 60, cx + 160, cy + 60], 200, 340, fill=RED, width=3)
    d.arc([cx - 160, cy - 20, cx + 160, cy + 100], 200, 340, fill=GREEN, width=3)
    d.line([(cx - 160, cy + 20), (cx + 160, cy + 20)], fill=BLUE, width=3)
    d.text((700, 700), "Red = arching line; green = counter-arch; blue = straight",
           fill=LIGHT)
    out = os.path.join(HERE, "robertson_fig2_warmup.png")
    img.save(out)
    return out


# ---------------------------------------------------------------- fig 3
def fig3_grid_ellipse():
    img, d = canvas()
    hl_y = 260
    lvp = (60, hl_y)
    rvp = (1140, hl_y)
    d.line([(0, hl_y), (W, hl_y)], fill=LIGHT, width=2)
    for vp, name in ((lvp, "LVP"), (rvp, "RVP")):
        d.ellipse([vp[0] - 7, vp[1] - 7, vp[0] + 7, vp[1] + 7],
                  outline=RED, width=3)
        d.text((vp[0] - 15, vp[1] + 12), name, fill=RED)
    # Ground-plane grid: rays from both VPs + transversals.
    # Front edge of the grid on the picture plane (a horizontal line).
    front_y = 560
    d.line([(200, front_y), (1000, front_y)], fill=INK, width=3)
    n = 8
    for i in range(n + 1):
        x = 200 + i * (800 / n)
        d.line([(x, front_y), lvp], fill=LIGHT, width=1)
        d.line([(x, front_y), rvp], fill=LIGHT, width=1)
    # Transversals: equally spaced in depth via the diagonal method
    # (diagonal vanishing point): each transversal is where the grid
    # diagonal crosses the next ray — approximated here by geometric
    # foreshortening so spacing shrinks toward the horizon.
    ys, y = [], front_y
    for _ in range(6):
        ys.append(y)
        y = hl_y + (y - hl_y) * 0.62
    for y in ys:
        d.line([(150, y), (1050, y)], fill=LIGHT, width=1)
    # Ellipse = circle in perspective on the grid (ch. 5, pp. 072-073):
    # major axis horizontal, minor axis along the depth direction.
    ex, ey = 600, 470
    d.ellipse([ex - 130, ey - 42, ex + 130, ey + 42], outline=GOLD, width=4)
    # Minor axis (depth direction) and major axis, drawn through center.
    d.line([(ex, ey - 42), (ex, ey + 42)], fill=BLUE, width=2)
    d.line([(ex - 130, ey), (ex + 130, ey)], fill=BLUE, width=2)
    d.text((ex - 60, ey + 55), "ellipse: circle in perspective", fill=GOLD)
    d.text((ex - 110, ey - 42 - 22), "minor axis = depth direction", fill=BLUE)
    d.text((20, 20), "2-point grid + ellipse on the ground plane (chs. 3 & 5)",
           fill=INK)
    out = os.path.join(HERE, "robertson_fig3_grid_ellipse.png")
    img.save(out)
    return out


# ---------------------------------------------------------------- fig 4
def fig4_cone_of_vision():
    """Ch. 2 (pp. 022-023): Station Point, Picture Plane, Horizon Line and
    the Cone of Vision. 60 deg COV (green) = 50mm lens, optimal for most
    drawings; 90 deg COV (red) = heavy distortion. 1-point: 50 deg,
    2-point: 60 deg, 3-point: 60 deg, 5-point: open choice."""
    img, d = canvas()
    d.text((20, 20), "Cone of Vision (ch. 2, pp. 022-023): 60 deg = 50mm lens",
           fill=INK)
    sp = (600, 700)
    hl_y = 250
    # Horizon line + CVP
    d.line([(0, hl_y), (W, hl_y)], fill=LIGHT, width=2)
    cvp = (600, hl_y)
    d.ellipse([cvp[0] - 7, cvp[1] - 7, cvp[0] + 7, cvp[1] + 7],
              outline=RED, width=3)
    d.text((cvp[0] + 14, cvp[1] - 8), "CVP", fill=RED)
    d.text((10, hl_y - 25), "HL (Horizon Line)", fill=LIGHT)
    # 60 deg COV: half-angle 30 deg from the vertical SP->CVP.
    half60 = int((sp[1] - hl_y) * math.tan(math.radians(30)))
    # 90 deg COV: half-angle 45 deg.
    half90 = int((sp[1] - hl_y) * math.tan(math.radians(45)))
    for dx, label in ((-half90, "90 deg COV (red)"),
                      (half90, "")):
        d.line([sp, (cvp[0] + dx, hl_y)], fill=RED, width=2)
    for dx in (-half60, half60):
        d.line([sp, (cvp[0] + dx, hl_y)], fill=GREEN, width=3)
    d.text((cvp[0] - half60 - 130, hl_y - 25), "60 deg COV", fill=GREEN)
    d.text((cvp[0] + half90 + 10, hl_y - 25), "90 deg COV", fill=RED)
    # LVP/RVP of a 60/30 pair sit on the HL at the 60 deg cone edge.
    for x, name in ((cvp[0] - half60, "LVP 30 deg"),
                    (cvp[0] + half60, "RVP 30 deg")):
        d.ellipse([x - 6, hl_y - 6, x + 6, hl_y + 6], outline=BLUE, width=2)
        d.text((x - 30, hl_y + 14), name, fill=BLUE)
    # Station point + line of sight + picture plane (schematic top view).
    d.ellipse([sp[0] - 8, sp[1] - 8, sp[0] + 8, sp[1] + 8], fill=INK)
    d.text((sp[0] + 14, sp[1] - 8), "SP (Station Point)", fill=INK)
    d.line([sp, cvp], fill=LIGHT, width=1)
    d.text((sp[0] + 14, 480), "Line of Sight", fill=LIGHT)
    pp_y = 470
    d.line([(250, pp_y), (950, pp_y)], fill=BLUE, width=2)
    d.text((960, pp_y - 8), "Picture Plane", fill=BLUE)
    d.text((20, 740), "1-point COV 50 deg | 2-point 60 deg | 3-point 60 deg | 5-point open",
           fill=LIGHT)
    out = os.path.join(HERE, "robertson_fig4_cone_of_vision.png")
    img.save(out)
    return out


# ---------------------------------------------------------------- fig 5
def fig5_ellipse_degree():
    """Ch. 5 (pp. 072-073): minor axis first, then degree. A correct
    ellipse meets all bounding-box conditions: touches the left vertical
    at its halfway point (cyan), touches top/bottom at vertically aligned
    points (magenta), touches the closing vertical at halfway too."""
    img, d = canvas()
    d.text((20, 20), "Ellipse degree check (ch. 5, pp. 072-073): minor axis first, then degree",
           fill=INK)
    # Correct ellipse, left half of the canvas.
    cx, cy, rx, ry = 300, 380, 200, 70
    d.rectangle([cx - rx, cy - ry, cx + rx, cy + ry], outline=LIGHT, width=2)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=GOLD, width=4)
    # Minor axis (vertical here) + major axis.
    d.line([(cx, cy - ry), (cx, cy + ry)], fill=BLUE, width=3)
    d.line([(cx - rx, cy), (cx + rx, cy)], fill=BLUE, width=2)
    # Tangency points: cyan at left/right halfway, magenta top/bottom.
    for (x, y) in ((cx - rx, cy), (cx + rx, cy)):
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(0, 180, 200))
    for (x, y) in ((cx, cy - ry), (cx, cy + ry)):
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(200, 0, 180))
    d.text((cx - 90, cy + ry + 12), "CORRECT: all conditions met", fill=GREEN)
    d.text((cx - 130, cy - ry - 40), "minor axis (blue) = axle of the wheel",
           fill=BLUE)
    d.text((cx - 130, cy - ry - 62), "bounding box tests the degree",
           fill=LIGHT)
    # Degree too small (narrow) and too big (wide), right half.
    d.text((760, 150), "degree too small -> increase it", fill=RED)
    d.ellipse([760, 180, 1080, 240], outline=RED, width=3)
    d.line([(920, 180), (920, 240)], fill=BLUE, width=2)
    d.text((760, 330), "degree too big -> decrease it", fill=RED)
    d.ellipse([760, 360, 1080, 500], outline=RED, width=3)
    d.line([(920, 360), (920, 500)], fill=BLUE, width=2)
    d.text((760, 530), "0 deg ellipse = on the Horizon Line", fill=LIGHT)
    d.text((760, 560), "90 deg ellipse = perfect circle below you", fill=LIGHT)
    d.text((20, 740), "Wrong minor axis can never be fixed by adjusting the degree (p. 074)",
           fill=INK)
    out = os.path.join(HERE, "robertson_fig5_ellipse_degree.png")
    img.save(out)
    return out


# ---------------------------------------------------------------- fig 6
def fig6_xyz_sections():
    """Ch. 6 (pp. 086-087): X-Y-Z section drawing. Y plane carries the
    centerline (side-view silhouette); Z plane carries the top view;
    X sections are added at the guideline crossings; the silhouette line
    is tangent to all the section lines and is the strongest line."""
    img, d = canvas()
    d.text((20, 20), "X-Y-Z section drawing (ch. 6, pp. 086-087): build the volume inside-out",
           fill=INK)

    def half_ellipse(cx, base_y, half_w, height, color, width):
        """Upper half-ellipse standing on base_y: endpoints at
        (cx-half_w, base_y) and (cx+half_w, base_y), peak at base_y-height."""
        pts = []
        for i in range(41):
            a = math.pi + (math.pi * i / 40.0)
            pts.append((cx + half_w * math.cos(a),
                        base_y + height * math.sin(a)))
        d.line(pts, fill=color, width=width)

    ground_y = 580
    d.line([(80, ground_y), (1120, ground_y)], fill=LIGHT, width=2)
    d.text((1020, ground_y + 10), "ground (Z plane)", fill=LIGHT)
    # Y plane: centerline (side-view silhouette), red — verticals + hump.
    d.line([(200, ground_y), (200, 320)], fill=RED, width=2)
    d.line([(1000, 320), (1000, ground_y)], fill=RED, width=2)
    half_ellipse(600, 320, 400, 140, RED, 3)
    d.text((60, 240), "Y plane: centerline", fill=RED)
    # Z plane: top view (blue) on the ground plane.
    d.ellipse([250, ground_y + 40, 950, ground_y + 95], outline=BLUE, width=3)
    d.text((960, ground_y + 55), "Z plane: top view", fill=BLUE)
    # X sections (green): vertical half-ellipses at 3 stations.
    for x, height in ((380, 200), (600, 290), (820, 200)):
        half_ellipse(x, ground_y, 70, height, GREEN, 3)
        d.text((x - 6, ground_y + 8), "X", fill=GREEN)
    d.text((60, 430), "X sections (green)", fill=GREEN)
    # Silhouette: dark line tangent over the tops of the X sections.
    half_ellipse(600, 320, 420, 168, INK, 5)
    d.text((560, 100), "silhouette: tangent to all sections, strongest line",
           fill=INK)
    d.text((20, 745), "Volume built inside-out: Y centerline -> Z top view -> mirror -> X sections -> silhouette",
           fill=LIGHT)
    out = os.path.join(HERE, "robertson_fig6_xyz_sections.png")
    img.save(out)
    return out


# ---------------------------------------------------------------- fig 7
def fig7_primitive_to_complex():
    """Deepening 1: primitive -> complex object from imagination.
    Stage 1: 2-point box (rules 24-25). Stage 2: cylinder = two
    ellipses on one minor axis + tangent sides (rules 74-80).
    Stage 3: combined object — box + cylinder on its top face."""
    img, d = canvas()
    d.text((20, 20), "Primitive -> complex (deepening 1): box, cylinder, box + cylinder",
           fill=INK)
    hl_y = 250
    lvp = (70, hl_y)
    rvp = (1130, hl_y)
    d.line([(0, hl_y), (W, hl_y)], fill=LIGHT, width=2)
    for vp, name in ((lvp, "LVP"), (rvp, "RVP")):
        d.ellipse([vp[0] - 6, vp[1] - 6, vp[0] + 6, vp[1] + 6],
                  outline=RED, width=2)
        d.text((vp[0] - 12, vp[1] + 10), name, fill=RED)

    def lerp(a, b, t):
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

    def ray_y(p_from, vp, x):
        t = (x - p_from[0]) / (vp[0] - p_from[0])
        return p_from[1] + (vp[1] - p_from[1]) * t

    def intersect(p1, p2, p3, p4):
        x1, y1, x2, y2 = *p1, *p2
        x3, y3, x4, y4 = *p3, *p4
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        assert abs(den) > 1e-9, "closing rays are parallel"
        px = ((x1 * y2 - y1 * x2) * (x3 - x4)
              - (x1 - x2) * (x3 * y4 - y3 * x4)) / den
        py = ((x1 * y2 - y1 * x2) * (y3 - y4)
              - (y1 - y2) * (x3 * y4 - y3 * x4)) / den
        return (px, py)

    def box2pt(fx, top, bot, t):
        """Small 2-point box: front vertical + two side faces + full top
        face (back corner from the closing rays) + dashed draw-through
        back vertical."""
        d.line([(fx, top), (fx, bot)], fill=INK, width=3)
        lb = lerp((fx, bot), lvp, t)
        rb = lerp((fx, bot), rvp, t)
        lt = (lb[0], ray_y((fx, top), lvp, lb[0]))
        rt = (rb[0], ray_y((fx, top), rvp, rb[0]))
        back_top = intersect(lt, rvp, rt, lvp)
        back_bot = intersect(lb, rvp, rb, lvp)
        d.line([(fx, bot), lb], fill=INK, width=2)
        d.line([(fx, bot), rb], fill=INK, width=2)
        d.line([(fx, top), lt], fill=INK, width=2)
        d.line([(fx, top), rt], fill=INK, width=2)
        d.line([(lb[0], lb[1]), (lb[0], lt[1])], fill=INK, width=2)
        d.line([(rb[0], rb[1]), (rb[0], rt[1])], fill=INK, width=2)
        d.line([lt, back_top], fill=INK, width=2)
        d.line([rt, back_top], fill=INK, width=2)
        d.line([lb, back_bot], fill=INK, width=2)
        d.line([rb, back_bot], fill=INK, width=2)
        # Hidden (draw-through) back vertical: dashed light line.
        y = back_top[1]
        while y < back_bot[1]:
            d.line([(back_top[0], y),
                    (back_top[0], min(y + 8, back_bot[1]))],
                   fill=BLUE, width=2)
            y += 16
        return lt, rt, lb, rb

    # Stage 1: box.
    box2pt(240, 420, 560, 0.35)
    d.text((150, 600), "1 — BOX: 2-point, 5 steps (rules 24-25)", fill=INK)
    # Stage 2: cylinder — two ellipses on one minor axis + tangents.
    cx, top_y, bot_y, rx, ry = 600, 400, 580, 95, 30
    d.ellipse([cx - rx, top_y - ry, cx + rx, top_y + ry],
              outline=GOLD, width=4)
    # Bottom ellipse: only the front (lower) half is visible.
    d.arc([cx - rx, bot_y - ry, cx + rx, bot_y + ry], 0, 180,
          fill=GOLD, width=4)
    d.line([(cx - rx, top_y), (cx - rx, bot_y)], fill=INK, width=3)
    d.line([(cx + rx, top_y), (cx + rx, bot_y)], fill=INK, width=3)
    d.line([(cx, top_y - ry - 45), (cx, bot_y + ry + 15)], fill=BLUE, width=2)
    d.text((cx - 42, top_y - ry - 68), "minor axis", fill=BLUE)
    d.text((470, 640), "2 — CYLINDER: 2 ellipses, 1 minor axis (rules 74-80)",
           fill=INK)
    # Stage 3: combined — a small cylinder standing on the box top face.
    # Top-face centre of this box is about (879, 448) (front corner
    # (980, 520), side corners (707, 439) / (1025, 439), back corner
    # about (805, 395) from the closing rays).
    lt, rt, lb, rb = box2pt(980, 520, 660, 0.30)
    ccx, ctop, cbot, crx, cry = 879, 400, 448, 55, 13
    d.ellipse([ccx - crx, ctop - cry, ccx + crx, ctop + cry],
              outline=GOLD, width=3)
    d.arc([ccx - crx, cbot - cry, ccx + crx, cbot + cry], 0, 180,
          fill=GOLD, width=3)
    d.line([(ccx - crx, ctop), (ccx - crx, cbot)], fill=INK, width=2)
    d.line([(ccx + crx, ctop), (ccx + crx, cbot)], fill=INK, width=2)
    d.line([(ccx, ctop - cry - 18), (ccx, cbot + cry + 8)], fill=BLUE,
           width=2)
    d.text((830, 700), "3 — COMBINED: box + cylinder on its top face",
           fill=INK)
    # Arrows between stages.
    for x in (400, 780):
        d.line([(x, 500), (x + 55, 500)], fill=GREEN, width=4)
        d.polygon([(x + 55, 490), (x + 55, 510), (x + 72, 500)], fill=GREEN)
    d.text((20, 745),
           "Each new form sits on the grid of the last — primitives first, then the combination",
           fill=LIGHT)
    out = os.path.join(HERE, "robertson_fig7_primitive_to_complex.png")
    img.save(out)
    return out


# ---------------------------------------------------------------- fig 8
def fig8_ellipse_degree_ladder():
    """Deepening 3: the same circle at five degrees as it moves away
    from the horizon (rule 77), each checked in its bounding box
    (rule 80); plus a turned wheel whose minor axis is found first
    (rule 83). A wrong minor axis can never be fixed by degree."""
    img, d = canvas()
    d.text((20, 20),
           "Ellipse degree ladder (deepening 3): same circle, 5 degrees to the horizon",
           fill=INK)
    hl_y = 130
    d.line([(0, hl_y), (W, hl_y)], fill=LIGHT, width=2)
    d.text((10, hl_y - 25), "HL", fill=LIGHT)
    rx = 85
    stations = [(150, 220, 10, "10 deg"), (370, 300, 20, "20 deg"),
                (590, 400, 35, "35 deg"), (810, 510, 55, "55 deg"),
                (1030, 640, 85, "85 deg")]
    for cx, cy, ry, label in stations:
        d.rectangle([cx - rx, cy - ry, cx + rx, cy + ry],
                    outline=LIGHT, width=1)
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry],
                  outline=GOLD, width=4)
        d.line([(cx, cy - ry - 18), (cx, cy + ry + 18)], fill=BLUE, width=2)
        d.text((cx - 25, cy + ry + 24), label, fill=INK)
    d.text((150, 130), "0 deg = on the Horizon Line", fill=LIGHT)
    d.text((1030 - 60, 640 - 85 - 42), "90 deg = circle below you",
           fill=LIGHT)

    def rotated_ellipse(cx, cy, rxx, ryy, deg, color, width=3):
        """Ellipse rotated by deg, drawn as a parametric polyline."""
        th = math.radians(deg)
        pts = []
        for i in range(73):
            t = 2 * math.pi * i / 72
            x = rxx * math.cos(t)
            y = ryy * math.sin(t)
            pts.append((cx + x * math.cos(th) - y * math.sin(th),
                        cy + x * math.sin(th) + y * math.cos(th)))
        d.line(pts, fill=color, width=width)
        # Minor axis: perpendicular to the major axis, through the center.
        mx, my = -math.sin(th), math.cos(th)
        d.line([(cx - mx * (ryy + 25), cy - my * (ryy + 25)),
                (cx + mx * (ryy + 25), cy + my * (ryy + 25))],
               fill=BLUE, width=2)

    rotated_ellipse(230, 680, 75, 24, -30, GOLD)
    d.text((120, 726), "turned wheel: minor axis first (rule 83)", fill=BLUE)
    d.text((20, 750), "Minor axis FIRST, then degree (p. 074)", fill=INK)
    out = os.path.join(HERE, "robertson_fig8_ellipse_degree_ladder.png")
    img.save(out)
    return out


# ---------------------------------------------------------------- fig 9
def fig9_blank_page_environment():
    """Deepening 2 + 5: an environment built from a blank page.
    Idea -> thumbnail value -> 1-point grid (HL at the lower third,
    rule 115) -> boxes at three depths -> human scale transferred
    by reference point (rule 63). Value bands carry the atmospheric
    perspective (rules 106, 111): strongest contrast in front."""
    img, d = canvas()
    # Value bands: background lightest, foreground darkest.
    d.rectangle([0, 0, W, 530], fill=(255, 255, 255))
    d.rectangle([0, 530, W, 610], fill=(232, 232, 232))
    d.rectangle([0, 610, W, 700], fill=(208, 208, 208))
    d.rectangle([0, 700, W, 800], fill=(182, 182, 182))
    hl_y = 530
    cvp = (600, hl_y)
    d.line([(0, hl_y), (W, hl_y)], fill=(120, 120, 120), width=2)
    d.text((10, hl_y - 22), "HL — lower third (rule 115)", fill=(120, 120, 120))
    d.ellipse([cvp[0] - 6, cvp[1] - 6, cvp[0] + 6, cvp[1] + 6],
              outline=RED, width=3)
    d.text((cvp[0] + 12, cvp[1] - 8), "CVP", fill=RED)
    # Radial guidelines from the CVP + foreshortened transversals.
    for x in range(0, W + 1, 150):
        d.line([cvp, (x, H)], fill=LIGHT, width=1)
    for y in (560, 595, 640, 695, 760):
        d.line([(0, y), (W, y)], fill=LIGHT, width=1)

    def box1pt(x0, y0, x1, y1, s):
        """1-point box: dark front face, light depth lines to the CVP,
        smaller back face pulled toward the CVP by factor s."""
        d.rectangle([x0, y0, x1, y1], outline=INK, width=3)
        back = []
        for (x, y) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
            bx = x + s * (cvp[0] - x)
            by = y + s * (cvp[1] - y)
            back.append((bx, by))
            d.line([(x, y), (bx, by)], fill=LIGHT, width=1)
        d.line(back + [back[0]], fill=INK, width=2)

    box1pt(150, 620, 350, 770, 0.25)   # near
    box1pt(500, 560, 640, 680, 0.20)   # middle
    box1pt(820, 545, 900, 600, 0.15)   # far
    d.text((150, 780), "NEAR", fill=INK)
    d.text((500, 690), "MID", fill=INK)
    d.text((820, 610), "FAR", fill=INK)

    def stick_figure(x, base_y, h):
        """Simple human scale figure of height h standing on base_y."""
        head_r = max(3, h // 12)
        head_cy = base_y - h + head_r
        d.ellipse([x - head_r, head_cy - head_r, x + head_r, head_cy + head_r],
                  outline=INK, width=2)
        d.line([(x, head_cy + head_r), (x, base_y - h * 0.45)], fill=INK,
               width=2)
        d.line([(x, base_y - h * 0.45), (x - h * 0.18, base_y)], fill=INK,
               width=2)
        d.line([(x, base_y - h * 0.45), (x + h * 0.18, base_y)], fill=INK,
               width=2)
        d.line([(x, base_y - h * 0.75), (x - h * 0.16, base_y - h * 0.55)],
               fill=INK, width=2)
        d.line([(x, base_y - h * 0.75), (x + h * 0.16, base_y - h * 0.55)],
               fill=INK, width=2)

    stick_figure(430, 785, 110)
    stick_figure(950, 615, 38)
    d.text((470, 772), "human scale (rule 63)", fill=INK)
    d.text((20, 20),
           "Blank-page environment (deepening 2 + 5): 1-point grid, value bands, 3 depths",
           fill=INK)
    d.text((20, 48),
           "Blank page -> idea -> thumbnail value -> grid -> boxes -> silhouette (rules 105, 111, 115)",
           fill=INK)
    out = os.path.join(HERE, "robertson_fig9_blank_page_environment.png")
    img.save(out)
    return out


if __name__ == "__main__":
    for path in (fig1_twopoint_box(), fig2_warmup(), fig3_grid_ellipse(),
                 fig4_cone_of_vision(), fig5_ellipse_degree(),
                 fig6_xyz_sections(), fig7_primitive_to_complex(),
                 fig8_ellipse_degree_ladder(),
                 fig9_blank_page_environment()):
        print("saved", path, os.path.getsize(path), "bytes")
    print("OK — 9 figures, no errors")
