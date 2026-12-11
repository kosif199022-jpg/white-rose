#!/usr/bin/env python3
"""Anime Academy! How to Draw Manga — executable construction code.

Rebuilds the book's teachable systems as runnable Pillow drawings:
  1. 8-head proportion + 3-box method figure
  2. 1-2-3 value read cube (values separated >= 20%)
  3. Rendered sphere anatomy (lit / shadow / core shadow / highlight /
     turning edge / cast shadow / bounced light / ambient occlusion)
  4. Head construction: front view + 3/4 view (far eye narrower)
  5. The 7 basic folds as line diagrams (pipe, diaper, zig-zag, spiral)
  6. Colour wheel + warm/cool split + saturation ramp + skin-tone ramp

Outputs PNGs next to this script. Run: python3 anime-academy-manga.py
"""
import colorsys
import math
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.dirname(os.path.abspath(__file__))
INK = (30, 30, 30)
GREY = (120, 120, 120)
RED = (200, 40, 40)
BLUE = (40, 90, 200)


def font(size=20):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def canvas(w, h, bg=(255, 255, 255)):
    img = Image.new("RGB", (w, h), bg)
    return img, ImageDraw.Draw(img)


# ---------------------------------------------------------------- 1. proportion
def proportion_figure():
    """8 heads tall; 3-box method on the top half (each box = 2 hand-lengths)."""
    W, H = 900, 1100
    img, d = canvas(W, H)
    top, bottom = 60, 1060
    head = (bottom - top) / 8.0          # 1 head unit
    cx = 430
    # ruler: 8 head units
    for i in range(9):
        y = top + i * head
        d.line([(60, y), (90, y)], fill=INK, width=2)
        d.text((95, y - 10), f"{i}", fill=INK, font=font(18))
    d.text((60, top - 40), "8 heads tall", fill=INK, font=font(22))
    # head circle + chin
    d.ellipse([cx - head / 2, top, cx + head / 2, top + head], outline=INK, width=3)
    # body: neck, torso, hips, legs as simple blocks/lines
    neck_y = top + head
    shoulder_y = neck_y + head * 0.15
    hip_y = top + 4 * head
    knee_y = top + 6 * head
    d.line([(cx, neck_y), (cx, shoulder_y)], fill=INK, width=3)
    d.line([(cx - head * 0.75, shoulder_y), (cx + head * 0.75, shoulder_y)], fill=INK, width=3)
    d.line([(cx - head * 0.55, shoulder_y), (cx - head * 0.45, hip_y)], fill=INK, width=3)
    d.line([(cx + head * 0.55, shoulder_y), (cx + head * 0.45, hip_y)], fill=INK, width=3)
    d.line([(cx - head * 0.45, hip_y), (cx + head * 0.45, hip_y)], fill=INK, width=3)
    for sx in (-1, 1):
        d.line([(cx + sx * head * 0.35, hip_y), (cx + sx * head * 0.3, knee_y)], fill=INK, width=3)
        d.line([(cx + sx * head * 0.3, knee_y), (cx + sx * head * 0.3, bottom)], fill=INK, width=3)
        d.line([(cx + sx * head * 0.75, shoulder_y), (cx + sx * head * 0.9, hip_y)], fill=INK, width=2)
    # 3 boxes over the top half: head->pit of neck, pit->bottom ribcage,
    # ribcage->pubic bone (each 2 hand-lengths; top half / 3)
    box_h = (4 * head) / 3.0
    labels = ["Box 1: head -> pit of neck", "Box 2: pit -> bottom of ribcage",
              "Box 3: ribcage -> pubic bone"]
    for i in range(3):
        y0 = top + i * box_h
        d.rectangle([cx + head * 1.1, y0, cx + head * 2.6, y0 + box_h],
                    outline=BLUE, width=2)
        d.text((cx + head * 1.15, y0 + box_h / 2 - 10), labels[i],
               fill=BLUE, font=font(15))
    # landmarks: nose 2/3 down head; pit of neck = head + 1/3 head
    d.text((60, top + head * 0.66 - 10), "nose ~2/3 down head", fill=RED, font=font(15))
    d.text((60, neck_y + head * 0.33 - 10), "pit of neck", fill=RED, font=font(15))
    img.save(os.path.join(OUT, "anime-academy-fig1-proportion.png"))
    return head


# ---------------------------------------------------------------- 2. 1-2-3 cube
def cube_123():
    """Three faces with values 1 (lightest), 2, 3 (darkest), each >=20% apart."""
    W, H = 700, 520
    img, d = canvas(W, H)
    # values as % lightness: 85 / 55 / 25  -> gaps of 30%
    vals = {"top (1)": 217, "left (2)": 140, "right (3)": 64}
    cx, cy, s = 350, 260, 130
    top = [(cx - s, cy), (cx, cy - s * 0.7), (cx + s, cy), (cx, cy + s * 0.7)]
    left = [(cx - s, cy), (cx, cy + s * 0.7), (cx, cy + s * 1.7), (cx - s, cy + s)]
    right = [(cx + s, cy), (cx, cy + s * 0.7), (cx, cy + s * 1.7), (cx + s, cy + s)]
    for poly, (name, v) in zip((top, left, right), vals.items()):
        d.polygon(poly, fill=(v, v, v), outline=INK)
        xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
        d.text((sum(xs) / 4 - 20, sum(ys) / 4 - 10), name, fill=RED, font=font(16))
    d.text((20, 20), "1-2-3 read: values 85% / 55% / 25% — gaps of 30%",
           fill=INK, font=font(20))
    d.text((20, 470), "Rule: each side >= 20-30% different in value, or the form won't read.",
           fill=INK, font=font(18))
    img.save(os.path.join(OUT, "anime-academy-fig2-cube-123.png"))
    return [217 / 255, 140 / 255, 64 / 255]


# ---------------------------------------------------------------- 3. sphere render
def sphere_render():
    """Sphere anatomy: lit side, shadow side, core shadow, highlight,
    turning edge, cast shadow, bounced light, ambient occlusion."""
    W, H = 760, 560
    img, d = canvas(W, H)
    cx, cy, r = 300, 240, 170
    # value gradient across the sphere: light left -> dark right, with a
    # darker core-shadow band just past the turning edge, then bounced light
    for x in range(-r, r + 1):
        t = (x + r) / (2 * r)                    # 0 lit .. 1 shadow
        v = int(235 - 165 * t)                   # 235 -> 70
        if 0.55 < t < 0.68:                      # core shadow band
            v = int(v * 0.55)
        elif t >= 0.68:                          # bounced light lifts the edge
            v = int(min(235, v + 35))
        half = int(math.sqrt(max(0, r * r - x * x)))
        d.line([(cx + x, cy - half), (cx + x, cy + half)], fill=(v, v, v))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=3)
    # highlight (near-white ellipse, upper-left of lit side)
    d.ellipse([cx - r * 0.75, cy - r * 0.8, cx - r * 0.15, cy - r * 0.2],
              fill=(250, 250, 250), outline=GREY)
    # cast shadow on the ground
    d.ellipse([cx - r * 1.1, cy + r + 25, cx + r * 1.1, cy + r + 75], fill=(90, 90, 90))
    # ambient occlusion: dark contact strip where sphere meets ground
    d.ellipse([cx - r * 0.55, cy + r + 18, cx + r * 0.55, cy + r + 45], fill=(40, 40, 40))
    labels = [
        ((cx - r * 0.6, cy - r * 0.5), "D highlight"),
        ((cx - r * 0.75, cy + r * 0.15), "A lit side"),
        ((cx + r * 0.35, cy - r * 0.55), "F turning edge"),
        ((cx + r * 0.15, cy + r * 0.1), "C core shadow"),
        ((cx + r * 0.55, cy + r * 0.45), "B shadow side"),
        ((cx + r * 0.35, cy + r + 45), "E cast shadow"),
        ((cx - r * 0.3, cy + r + 45), "H ambient occlusion"),
        ((cx + r * 0.75, cy + r * 0.2), "G bounced light"),
    ]
    for (x, y), txt in labels:
        d.text((x, y), txt, fill=RED, font=font(16))
    d.text((20, 20), "Rendered sphere — anime uses A, B, C, D most",
           fill=INK, font=font(20))
    img.save(os.path.join(OUT, "anime-academy-fig3-sphere.png"))


# ---------------------------------------------------------------- 4. head construction
def head_construction():
    """Front head: circle + planes + chin + centre lines. 3/4 head: far eye
    narrower, squeezed into a triangular shape."""
    W, H = 1000, 560
    img, d = canvas(W, H)
    # --- front view ---
    cx, cy, r = 250, 250, 130
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=3)
    d.line([(cx, cy - r), (cx, cy + r + 70)], fill=GREY, width=2)      # centre line
    d.line([(cx - r, cy), (cx + r, cy)], fill=GREY, width=2)           # eye line
    d.line([(cx - r * 0.55, cy + r * 0.75), (cx + r * 0.55, cy + r * 0.75)],
           fill=INK, width=2)                                          # jaw
    d.line([(cx - r * 0.55, cy + r * 0.75), (cx, cy + r + 70)], fill=INK, width=3)
    d.line([(cx + r * 0.55, cy + r * 0.75), (cx, cy + r + 70)], fill=INK, width=3)
    # eyes: equal shapes; nose at 2/3 down the head
    for sx in (-1, 1):
        ex = cx + sx * r * 0.45
        d.ellipse([ex - 28, cy - 18, ex + 28, cy + 18], outline=INK, width=3)
    d.line([(cx, cy + r * 0.25), (cx, cy + r * 0.45)], fill=INK, width=3)
    d.text((cx - 90, 40), "FRONT: circle + planes + chin", fill=INK, font=font(20))
    d.text((cx - 110, 500), "Hot tip: flick eyes back and forth to check symmetry",
           fill=RED, font=font(16))
    # --- 3/4 view ---
    cx2 = 720
    d.ellipse([cx2 - r, cy - r, cx2 + r, cy + r], outline=INK, width=3)
    d.line([(cx2 - 20, cy - r), (cx2 - 20, cy + r + 70)], fill=GREY, width=2)
    d.line([(cx2 - r, cy - 20), (cx2 + r, cy + 20)], fill=GREY, width=2)
    d.line([(cx2 - r * 0.55, cy + r * 0.75), (cx2 + r * 0.55, cy + r * 0.75)],
           fill=INK, width=2)
    d.line([(cx2 - r * 0.55, cy + r * 0.75), (cx2 - 10, cy + r + 70)], fill=INK, width=3)
    d.line([(cx2 + r * 0.55, cy + r * 0.75), (cx2 - 10, cy + r + 70)], fill=INK, width=3)
    # near eye: full shape; far eye: narrower, inside a triangle
    d.ellipse([cx2 - 90, cy - 25, cx2 - 30, cy + 15], outline=INK, width=3)
    d.polygon([(cx2 + 45, cy - 25), (cx2 + 105, cy - 5), (cx2 + 45, cy + 15)],
              outline=RED, width=2)
    d.ellipse([cx2 + 55, cy - 12, cx2 + 95, cy + 8], outline=INK, width=2)
    d.text((cx2 - 140, 40), "3/4: far eye narrower, triangular", fill=INK, font=font(20))
    d.text((cx2 - 140, 500), "Far eye squishes; near eye stays near-front",
           fill=RED, font=font(16))
    img.save(os.path.join(OUT, "anime-academy-fig4-heads.png"))


# ---------------------------------------------------------------- 5. folds
def folds_diagram():
    """Pipe (radiate from one point), Diaper (two points), Zig-Zag
    (compression ripple), Spiral (wrapping lines around the form)."""
    W, H = 1100, 560
    img, d = canvas(W, H)
    panels = [
        ("PIPE: radiate from 1 point", 40),
        ("DIAPER: 2 points, sagging curves", 300),
        ("ZIG-ZAG: compression ripple", 560),
        ("SPIRAL: wrap around the form", 820),
    ]
    for name, x0 in panels:
        d.text((x0, 20), name, fill=INK, font=font(15))
    # pipe: lines fanning from a hanging point
    px, py = 150, 120
    d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=RED)
    for ang in range(-60, 61, 20):
        rad = math.radians(ang)
        d.line([(px, py), (px + 130 * math.sin(rad), py + 220 * math.cos(rad))],
               fill=INK, width=2)
    # diaper: two suspension points, curves sagging more as they drop
    d.ellipse([340, 115, 350, 125], fill=RED)
    d.ellipse([470, 115, 480, 125], fill=RED)
    for i, sag in enumerate((30, 70, 120)):
        y = 120 + i * 70
        d.arc([340, y - sag, 480, y + sag], 0, 180, fill=INK, width=2)
    # zig-zag: in/out ripple, tighter where compression is stronger
    zx, zy = 580, 140
    pts = []
    for i in range(9):
        pts.append((zx + i * 22, zy + (40 if i % 2 == 0 else -40) + i * 18))
    d.line(pts, fill=INK, width=2)
    d.text((560, 420), "tighter folds = more compression", fill=RED, font=font(15))
    # spiral: wrapping lines around a cylinder form
    d.rectangle([850, 120, 1010, 360], outline=GREY, width=2)
    for i in range(5):
        y = 150 + i * 40
        d.arc([850, y - 25, 1010, y + 25], 180, 360, fill=INK, width=2)
        d.arc([850, y + 5, 1010, y + 55], 0, 180, fill=INK, width=2)
    d.text((40, 500), "TENSION pulls cloth to a point  |  COMPRESSION ripples it with nowhere to go",
           fill=INK, font=font(18))
    img.save(os.path.join(OUT, "anime-academy-fig5-folds.png"))


# ---------------------------------------------------------------- 6. colour
def colour_plates():
    """Colour wheel (12 hues), warm/cool split, saturation ramp, skin ramp
    (saturation rises as skin goes into shadow — subsurface scattering)."""
    W, H = 1100, 620
    img, d = canvas(W, H)
    cx, cy, r = 200, 220, 150
    for i in range(12):
        a0, a1 = i * 30, (i + 1) * 30
        hue = i / 12.0
        rgb = tuple(int(c * 255) for c in colorsys.hsv_to_rgb(hue, 0.85, 0.95))
        d.pieslice([cx - r, cy - r, cx + r, cy + r], a0, a1, fill=rgb, outline=INK)
    d.text((cx - 70, cy - 12), "COLOUR\nWHEEL", fill=INK, font=font(18))
    d.text((40, 420), "Primaries: yellow / blue / red. Secondaries: mixed pairs.",
           fill=INK, font=font(16))
    d.text((40, 450), "Tertiaries: primary + neighbouring secondary.",
           fill=INK, font=font(16))
    # warm / cool split
    d.text((430, 60), "WARM light -> COOL shadows  |  COOL light -> WARM shadows",
           fill=INK, font=font(18))
    warm_cool = [("warm red", (220, 80, 60)), ("cool red", (200, 60, 110)),
                 ("warm green", (120, 180, 60)), ("cool green", (60, 160, 140))]
    for i, (label, base) in enumerate(warm_cool):
        x = 430 + i * 160
        d.rectangle([x, 100, x + 140, 190], fill=base, outline=INK)
        d.text((x, 200), label, fill=INK, font=font(15))
    # saturation ramp 0%..100% (same hue): beginner mistake = everything 100%
    d.text((430, 260), "SATURATION 0% (grey) -> 100% (most vibrant)",
           fill=INK, font=font(18))
    for i in range(11):
        sat = i / 10.0
        rgb = tuple(int(c * 255) for c in colorsys.hsv_to_rgb(0.6, sat, 0.85))
        d.rectangle([430 + i * 58, 300, 430 + (i + 1) * 58, 370], fill=rgb, outline=INK)
    d.text((430, 385), "Value is how we SEE; colour is how we FEEL. Watch saturation!",
           fill=RED, font=font(16))
    # skin ramp: light -> shadow, saturation rising (subsurface scattering)
    d.text((430, 440), "SKIN: shadow gets MORE saturated + warmer at the light/shadow edge",
           fill=INK, font=font(18))
    skin = [(245, 205, 175), (235, 180, 145), (215, 145, 110),
            (190, 110, 85), (160, 85, 65)]
    for i, col in enumerate(skin):
        d.rectangle([430 + i * 110, 480, 430 + (i + 1) * 110, 560], fill=col, outline=INK)
    d.text((430, 575), "lit  ------------------------------>  shadow", fill=INK, font=font(15))
    img.save(os.path.join(OUT, "anime-academy-fig6-colour.png"))


if __name__ == "__main__":
    head = proportion_figure()
    vals = cube_123()
    sphere_render()
    head_construction()
    folds_diagram()
    colour_plates()
    # --- verification ---
    files = sorted(f for f in os.listdir(OUT) if f.startswith("anime-academy-fig"))
    assert len(files) == 6, files
    for f in files:
        im = Image.open(os.path.join(OUT, f))
        im.verify()
        print(f, Image.open(os.path.join(OUT, f)).size)
    gaps = [round(abs(vals[i] - vals[i + 1]) * 100) for i in range(2)]
    assert all(g >= 20 for g in gaps), gaps
    assert abs(head - 125.0) < 0.01, head
    print("OK: 6 figures verified; 1-2-3 value gaps (%):", gaps,
          "; 1 head unit =", head, "px of 1000px body (8 heads)")
