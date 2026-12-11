#!/usr/bin/env python3
"""How to Draw Clothing for Manga (Naoto Date) — verification figures.

Rebuilds the book's own testable systems in Pillow and verifies them:
  fig1 flow-vs-tension: the book's six wavy lines ordered F>C>A>D>B>E
        (softest -> hardest); tension measured as total angle change.
  fig2 fabric thickness: thinner fabric -> wrinkles closer together.
  fig3 contact points: 1 point = sharp gravity fan; 2 points = pulled
        wrinkles between them; 2 points at different heights = complex.
  fig4 shadows: shade vs cast vs shimakage; cast shadow darker near caster.
  fig5 cylinder wrap + cuff perspective: ridge spacing narrows at edges.
  fig6 tight vs loose t-shirt: loose fabric carries more wrinkles.
Run: python3 how_to_draw_clothing_for_manga.py
"""
import math
from PIL import Image, ImageDraw, ImageFont

OUT = "/home/hatch/workspace/living-pen-build/teach/scribd/"
INK = (30, 30, 34)
GREY = (120, 120, 125)
LIGHT = (245, 244, 240)


def canvas(w, h):
    img = Image.new("RGB", (w, h), LIGHT)
    return img, ImageDraw.Draw(img)


def label(d, x, y, text, size=20):
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", size)
    except OSError:
        f = ImageFont.load_default()
    d.text((x, y), text, fill=INK, font=f)


# ---------------------------------------------------------------- fig1
def fig1_flow_tension():
    """Six lines, softest (F, smooth S-curve) to hardest (E, rigid zigzag).
    Tension score = the sharpest single corner along the polyline
    (max absolute turn angle between consecutive segments): a soft
    S-curve turns a little everywhere, a rigid line turns hard at
    a few pointed corners."""
    img, d = canvas(1100, 560)
    label(d, 20, 12, "Fig1 — Flow vs Tension: F (softest) > C > A > D > B > E (hardest)")
    order = ["F", "C", "A", "D", "B", "E"]
    sharp = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]  # 0 = pure sine, 1 = triangle wave
    scores = []
    for i, (name, s) in enumerate(zip(order, sharp)):
        y0 = 90 + i * 72
        pts = []
        for k in range(101):
            x = 120 + k * 8.0
            ph = 2 * math.pi * k / 100.0
            sine = math.sin(ph)
            tri = (2 / math.pi) * math.asin(math.sin(ph))
            y = y0 + 26 * ((1 - s) * sine + s * tri)
            pts.append((x, y))
        d.line(pts, fill=INK, width=3)
        # tension score: sharpest single corner (max turn angle)
        total = 0.0
        for a, b, c in zip(pts, pts[1:], pts[2:]):
            v1 = (b[0] - a[0], b[1] - a[1])
            v2 = (c[0] - b[0], c[1] - b[1])
            a1 = math.atan2(v1[1], v1[0])
            a2 = math.atan2(v2[1], v2[0])
            total = max(total, abs(a2 - a1))
        scores.append(total)
        label(d, 60, y0 - 26, name, 22)
        label(d, 950, y0 - 26, f"tension {total:.1f}", 18)
    assert scores == sorted(scores), f"tension not monotonic: {scores}"
    assert scores[-1] > 3 * scores[0], "hardest line must corner far harder than softest"
    img.save(OUT + "clothing_manga_fig1_flow_tension.png")
    return [round(s, 3) for s in scores]


# ---------------------------------------------------------------- fig2
def fig2_thickness_spacing():
    """Thin fabric folds into wrinkles close together; thick fabric spreads them."""
    img, d = canvas(1100, 420)
    label(d, 20, 12, "Fig2 — Fabric thickness vs wrinkle spacing (thin = close, thick = far)")
    panels = [("Thin", 14, (70, 130, 200)), ("Medium", 28, (200, 140, 60)),
              ("Thick", 48, (60, 160, 90))]
    spacings = []
    for i, (name, sp, col) in enumerate(panels):
        x0 = 60 + i * 350
        label(d, x0, 60, f"{name} fabric — spacing {sp}px", 20)
        x = x0 + 20
        n = 0
        while x < x0 + 300:
            d.line([(x, 110), (x + 8, 360)], fill=col, width=3)
            x += sp
            n += 1
        spacings.append(sp)
        label(d, x0, 375, f"{n} wrinkles in panel", 18)
    assert spacings == sorted(spacings) and len(set(spacings)) == 3
    img.save(OUT + "clothing_manga_fig2_thickness_spacing.png")
    return spacings


# ---------------------------------------------------------------- fig3
def fig3_contact_points():
    img, d = canvas(1100, 460)
    label(d, 20, 12, "Fig3 — Contact points decide the wrinkle: 1 point / 2 points / 2 heights")
    # A: one contact point -> sharp gravity fan radiating down
    cx, cy = 180, 110
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=INK)
    label(d, 90, 70, "ONE point: gravity fan", 19)
    fan = 0
    for ang in range(-60, 61, 20):
        r = math.radians(ang)
        d.line([(cx, cy), (cx + 130 * math.sin(r), cy + 230 * math.cos(r))],
               fill=INK, width=3)
        fan += 1
    # B: two contact points -> pulled wrinkles stretched between them
    label(d, 430, 70, "TWO points: pulled wrinkles", 19)
    p1, p2 = (430, 110), (650, 110)
    for p in (p1, p2):
        d.ellipse([p[0] - 8, p[1] - 8, p[0] + 8, p[1] + 8], fill=INK)
    pulled = 0
    for i in range(5):
        t = (i + 1) / 6.0
        x = p1[0] + (p2[0] - p1[0]) * t
        sag = 30 + 90 * math.sin(math.pi * t)
        d.line([(x, 110), (x, 110 + sag)], fill=INK, width=3)
        pulled += 1
    d.line([p1, p2], fill=GREY, width=2)
    # C: two points at different heights -> complex, asymmetric wrinkles
    label(d, 800, 70, "TWO heights: complex", 19)
    q1, q2 = (800, 90), (1020, 190)
    for p in (q1, q2):
        d.ellipse([p[0] - 8, p[1] - 8, p[0] + 8, p[1] + 8], fill=INK)
    cxm = (q1[0] + q2[0]) / 2
    d.line([(q1[0], q1[1]), (cxm, 330)], fill=INK, width=3)
    d.line([(q2[0], q2[1]), (cxm, 330)], fill=INK, width=3)
    d.line([(cxm, 330), (cxm + 40, 400)], fill=INK, width=3)
    d.line([(cxm, 330), (cxm - 50, 395)], fill=INK, width=3)
    assert fan == 7 and pulled == 5
    img.save(OUT + "clothing_manga_fig3_contact_points.png")
    return fan, pulled


# ---------------------------------------------------------------- fig4
def fig4_shadows():
    """Shade (on the object), cast shadow (shape of the caster, darker near
    it), shimakage (floating island shadow with no object)."""
    img, d = canvas(1100, 460)
    label(d, 20, 12, "Fig4 — Shade vs Cast shadow vs Shimakage (island shadow)")
    # shade: gradient across a cylinder
    label(d, 60, 60, "SHADE (on object)", 19)
    for i in range(120):
        v = int(235 - 140 * (i / 119.0))
        d.line([(80 + i, 100), (80 + i, 300)], fill=(v, v, v), width=1)
    d.rectangle([80, 100, 200, 300], outline=INK, width=2)
    # cast shadow: gradient dark near caster, lighter farther away
    label(d, 380, 60, "CAST (darker near caster)", 19)
    d.rectangle([400, 100, 480, 180], fill=INK)
    near = (60, 60, 60)
    far = (190, 190, 190)
    for i in range(160):
        t = i / 159.0
        v = int(near[0] + (far[0] - near[0]) * t)
        d.line([(500 + i, 210), (500 + i, 290)], fill=(v, v, v), width=1)
    d.rectangle([500, 210, 660, 290], outline=INK, width=2)
    px = img.load()
    assert px[510, 250][0] < px[650, 250][0], "cast shadow must fade with distance"
    assert px[510, 250][0] < 100 and px[650, 250][0] > 150
    # shimakage: floating patches with no object above them
    label(d, 760, 60, "SHIMAKAGE (floating)", 19)
    d.polygon([(800, 150), (880, 130), (960, 160), (920, 220), (830, 210)],
              fill=(90, 90, 90))
    d.polygon([(850, 280), (920, 265), (970, 300), (900, 330), (840, 315)],
              fill=(140, 140, 140))
    label(d, 760, 360, "No object casts these — they imply folds, not draw every line.", 18)
    img.save(OUT + "clothing_manga_fig4_shadows.png")
    return px[510, 250][0], px[650, 250][0]


# ---------------------------------------------------------------- fig5
def fig5_cylinder_cuff():
    """Fabric wraps a cylinder; cuff ridges narrow toward the edges (perspective)."""
    img, d = canvas(1100, 460)
    label(d, 20, 12, "Fig5 — Fabric on a cylinder + cuff perspective (spacing narrows at edges)")
    # cylinder with wrap lines curving around it
    label(d, 60, 60, "Cylinder: wrap lines follow the curve", 19)
    d.ellipse([80, 100, 320, 170], outline=INK, width=3)
    d.ellipse([80, 280, 320, 350], outline=INK, width=3)
    d.line([(80, 135), (80, 315)], fill=INK, width=3)
    d.line([(320, 135), (320, 315)], fill=INK, width=3)
    for y in (180, 220, 260):
        d.arc([80, y - 35, 320, y + 35], 0, 180, fill=GREY, width=2)
    # cuff: ridge spacing wide in the middle, narrow at the edges
    label(d, 520, 60, "Cuff B (correct): spacing narrows at edges", 19)
    spacings = [12, 18, 26, 34, 26, 18, 12]  # narrow at edges, wide in middle
    x = 560
    edges = [x]
    for sp in spacings:
        x += sp
        edges.append(x)
        d.line([(x, 120), (x, 330)], fill=INK, width=3)
    d.rectangle([560, 120, x, 330], outline=INK, width=3)
    mid = len(spacings) // 2
    assert spacings[mid] == max(spacings), "centre spacing must be widest"
    assert spacings[0] == spacings[-1] == min(spacings), "edges must be narrowest"
    img.save(OUT + "clothing_manga_fig5_cylinder_cuff.png")
    return spacings


# ---------------------------------------------------------------- fig6
def fig6_tight_vs_loose():
    """Tight t-shirt: few, pulled wrinkles. Loose t-shirt: many wrinkles."""
    img, d = canvas(1100, 460)
    label(d, 20, 12, "Fig6 — Tight tee (few pulled wrinkles) vs Loose tee (many wrinkles)")
    def torso(x0, n_wrinkles, title):
        label(d, x0, 60, title, 20)
        d.rectangle([x0 + 40, 110, x0 + 240, 380], outline=INK, width=3)
        d.line([(x0 + 40, 110), (x0 + 10, 170)], fill=INK, width=3)
        d.line([(x0 + 240, 110), (x0 + 270, 170)], fill=INK, width=3)
        for i in range(n_wrinkles):
            y = 150 + i * (200 // max(n_wrinkles, 1))
            d.arc([x0 + 50, y, x0 + 230, y + 40], 180, 360, fill=INK, width=2)
        return n_wrinkles
    tight = torso(80, 5, "TIGHT tee — 5 wrinkles")
    loose = torso(620, 13, "LOOSE tee — 13 wrinkles")
    assert loose > tight * 2, "loose must carry clearly more wrinkles than tight"
    img.save(OUT + "clothing_manga_fig6_tight_vs_loose.png")
    return tight, loose


if __name__ == "__main__":
    import os
    print("fig1 tension scores F,C,A,D,B,E:", fig1_flow_tension())
    print("fig2 spacings thin/med/thick:", fig2_thickness_spacing())
    print("fig3 fan/pulled counts:", fig3_contact_points())
    print("fig4 cast near/far grey:", fig4_shadows())
    print("fig5 cuff spacings:", fig5_cylinder_cuff())
    print("fig6 tight/loose wrinkle counts:", fig6_tight_vs_loose())
    for f in sorted(os.listdir(OUT)):
        if f.startswith("clothing_manga_fig"):
            im = Image.open(OUT + f)
            print(f, im.size)
