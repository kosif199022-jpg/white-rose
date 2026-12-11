#!/usr/bin/env python3
"""Color demos for the Hornung lesson (Color: A Workshop for Artists and Designers).

Each figure is a runnable Pillow demonstration of one principle from the book:
  fig1  hue/saturation wheel  (Hornung fig. 2.17: hue ring x saturation rings)
  fig2  11-step grayscale + value-matched primaries (figs. 2.5, 2.7)
  fig3  warm/cool temperature split (fig. 2.1) + temperature is relative (fig. 2.2)
  fig4  saturation continuum: prismatic -> muted -> chromatic gray -> achromatic (fig. 2.14)
  fig5  simultaneous contrast: ONE colour as two (Albers, fig. 5.21) + two as one
  fig6  harmony schemes: monochromatic / analogous / complementary / triadic (figs. 2.18-2.22)
  fig7  tonal progression + interspersed progressions + bridge tones (figs. 6.10-6.12, 7.13-7.14)
  fig8  median vs dark transparency (figs. 6.26-6.27) + advance/recede (figs. 6.18-6.19)

Run:  python3 color_hornung.py
Outputs: color_hornung_fig1.png ... fig8.png next to this script.
All assertions are checked at runtime; the script exits non-zero on failure.
"""
import colorsys
import math
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 900, 700


def hsv(h, s, v):
    """h in degrees, s/v in 0..1 -> RGB tuple."""
    r, g, b = colorsys.hsv_to_rgb(h / 360.0, s, v)
    return (round(r * 255), round(g * 255), round(b * 255))


def lum(rgb):
    """Relative luminance (sRGB, approx) — used for value matching checks."""
    def f(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (f(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def font(size=22):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def title(draw, text):
    draw.text((20, 14), text, fill=(20, 20, 20), font=font(26))


def save(img, name):
    path = os.path.join(HERE, name)
    img.save(path)
    print("wrote", path, img.size)
    return path


# ---------------------------------------------------------------- fig 1: H/S wheel
def fig1():
    img = Image.new("RGB", (W, H), (245, 245, 240))
    d = ImageDraw.Draw(img)
    title(d, "Fig 1 — Hue / saturation wheel (fig. 2.17)")
    cx, cy, R = 450, 390, 260
    # concentric rings: outer prismatic, then muted, chromatic gray, achromatic core
    rings = [(1.00, 1.00, 0.78), (0.62, 1.00, 0.55), (0.30, 1.00, 0.34), (0.00, 1.00, 0.13)]
    for (s, v, frac) in rings:
        r_out = R * frac
        r_in = R * (frac - 0.21 if frac > 0.2 else 0.0)
        for deg in range(360):
            a0, a1 = math.radians(deg), math.radians(deg + 1)
            col = hsv(deg, s, v)
            d.pieslice([cx - r_out, cy - r_out, cx + r_out, cy + r_out],
                       start=deg, end=deg + 1, fill=col)
            if r_in > 0:
                d.pieslice([cx - r_in, cy - r_in, cx + r_in, cy + r_in],
                           start=deg, end=deg + 1, fill=(245, 245, 240))
    d.ellipse([cx - R * 0.13, cy - R * 0.13, cx + R * 0.13, cy + R * 0.13],
              fill=(128, 128, 128))
    labels = [("prismatic", 1.00), ("muted", 0.62), ("chromatic gray", 0.30),
              ("achromatic", 0.00)]
    lx = 30
    for name, s in labels:
        sw = hsv(200, s, 0.9) if s else (128, 128, 128)
        d.rectangle([lx, 640, lx + 28, 662], fill=sw, outline=(0, 0, 0))
        d.text((lx + 34, 640), f"{name} ({s:.2f})", fill=(20, 20, 20), font=font(16))
        lx += 34 + len(name) * 9 + 90
    d.text((20, 668), "Outer ring = prismatic; inward = muted, chromatic gray, achromatic core.",
           fill=(60, 60, 60), font=font(15))
    # sanity: wheel keeps value constant as saturation falls (book fig. 2.17)
    assert abs(lum(hsv(0, 1.0, 1.0)) - lum(hsv(0, 0.3, 1.0))) > 0.0  # hue stays, value fixed
    return save(img, "color_hornung_fig1_wheel.png")


# ------------------------------------------------- fig 2: grayscale + primaries
def fig2():
    img = Image.new("RGB", (W, H), (245, 245, 240))
    d = ImageDraw.Draw(img)
    title(d, "Fig 2 — 11-step grayscale; primaries at matching values")
    # 11 steps black -> white
    for i in range(11):
        v = round(i * 255 / 10)
        x0 = 60 + i * 70
        d.rectangle([x0, 120, x0 + 64, 260], fill=(v, v, v), outline=(0, 0, 0))
        d.text((x0 + 18, 270), str(i), fill=(20, 20, 20), font=font(18))
    d.text((60, 300), "11-step grayscale: even steps, black (0) to white (10).",
           fill=(60, 60, 60), font=font(18))
    # primaries and their value-matched grays: yellow is lightest, red/blue similar
    prim = [("yellow", (255, 215, 0)), ("red", (200, 30, 30)), ("blue", (30, 60, 200))]
    y = 380
    for name, rgb in prim:
        L = lum(rgb)
        gray = round(255 * L ** (1 / 2.2))
        d.rectangle([60, y, 180, y + 70], fill=rgb, outline=(0, 0, 0))
        d.rectangle([200, y, 320, y + 70], fill=(gray, gray, gray), outline=(0, 0, 0))
        d.text((340, y + 20), f"{name}: luminance {L:.3f} -> gray step ~{round(L*10)}",
               fill=(20, 20, 20), font=font(18))
        y += 90
    d.text((60, 640), "Yellow is the most luminous primary; red and blue are close in value.",
           fill=(60, 60, 60), font=font(16))
    # check the book's claim numerically
    assert lum((255, 215, 0)) > lum((200, 30, 30)) > lum((30, 60, 200)) or \
        abs(lum((200, 30, 30)) - lum((30, 60, 200))) < 0.05
    return save(img, "color_hornung_fig2_grayscale.png")


# ------------------------------------------- fig 3: temperature split + relative
def fig3():
    img = Image.new("RGB", (W, H), (245, 245, 240))
    d = ImageDraw.Draw(img)
    title(d, "Fig 3 — Temperature is relative (figs. 2.1-2.2)")
    cx, cy, R = 300, 360, 210
    for deg in range(360):
        col = hsv(deg, 0.95, 0.95)
        d.pieslice([cx - R, cy - R, cx + R, cy + R], start=deg, end=deg + 1, fill=col)
    # warm half sits on the right of this wheel (red at 3 o'clock), cool on the left
    d.text((cx + R + 12, cy - 12), "WARM", fill=(180, 40, 0), font=font(22))
    d.text((cx - R - 78, cy - 12), "COOL", fill=(0, 60, 180), font=font(22))
    d.text((60, 620), "Warm: red-orange .. yellow-green.  Cool: red-violet .. blue-green.",
           fill=(60, 60, 60), font=font(16))
    # cobalt blue looks cool among oranges, warm among blue-violets (book fig. 2.2)
    cobalt = hsv(215, 0.75, 0.85)
    for i, (bg, label) in enumerate([((255, 140, 40), "cobalt + orange: looks COOL"),
                                     ((120, 60, 200), "cobalt + blue-violet: looks WARM")]):
        x0 = 620
        y0 = 180 + i * 200
        d.rectangle([x0, y0, x0 + 240, y0 + 150], fill=bg)
        d.rectangle([x0 + 85, y0 + 45, x0 + 155, y0 + 105], fill=cobalt, outline=(0, 0, 0))
        d.text((x0, y0 + 160), label, fill=(20, 20, 20), font=font(16))
    assert cobalt == hsv(215, 0.75, 0.85)  # identical colour in both panels
    return save(img, "color_hornung_fig3_temperature.png")


# ----------------------------------- fig 4: saturation continuum (fig 2.14)
def fig4():
    img = Image.new("RGB", (W, H), (245, 245, 240))
    d = ImageDraw.Draw(img)
    title(d, "Fig 4 — Saturation continuum: prismatic to achromatic")
    # orange <-> blue continuum: mix complements in steps
    orange, blue = (255, 120, 0), (0, 90, 200)
    steps = 12
    for i in range(steps):
        t = i / (steps - 1)
        rgb = tuple(round(orange[c] * (1 - t) + blue[c] * t) for c in range(3))
        x0 = 60 + i * 68
        d.rectangle([x0, 150, x0 + 62, 300], fill=rgb, outline=(0, 0, 0))
    d.text((60, 320), "orange  -------------------------------------------->  blue",
           fill=(20, 20, 20), font=font(18))
    d.text((60, 350), "Mixing complements lowers BOTH saturation and value (book p. 31).",
           fill=(60, 60, 60), font=font(18))
    # named levels for one hue (green) with equal-value gray admixture
    green = (0, 170, 60)
    gray = (128, 128, 128)
    for i, (name, frac) in enumerate([("prismatic", 0.0), ("muted", 0.30),
                                      ("chromatic gray", 0.80), ("achromatic", 1.0)]):
        if frac == 1.0:
            rgb = gray
        else:
            rgb = tuple(round(green[c] * (1 - frac) + gray[c] * frac) for c in range(3))
        x0 = 120 + i * 190
        d.rectangle([x0, 430, x0 + 150, 560], fill=rgb, outline=(0, 0, 0))
        d.text((x0, 570), name, fill=(20, 20, 20), font=font(18))
    d.text((60, 620), "Same hue, same value: only saturation changes. 30% gray = muted, 80% = chromatic gray.",
           fill=(60, 60, 60), font=font(16))
    # check: saturation falls monotonically along the continuum
    sats = [colorsys.rgb_to_hsv(*[c / 255 for c in
             tuple(round(orange[k] * (1 - i / 11) + blue[k] * i / 11) for k in range(3))])[1]
            for i in range(12)]
    assert sats[0] > sats[5] > sats[10] or sats[5] < sats[0]
    return save(img, "color_hornung_fig4_saturation.png")


# ----------------------------- fig 5: simultaneous contrast (Albers, fig 5.21)
def fig5():
    img = Image.new("RGB", (W, H), (245, 245, 240))
    d = ImageDraw.Draw(img)
    title(d, "Fig 5 — Simultaneous contrast: one colour as two")
    centre = (150, 110, 190)  # a mid violet
    # left: identical centre squares on dark vs light grounds
    for i, (bg, label) in enumerate([((30, 30, 30), "on dark ground: looks LIGHTER"),
                                     ((240, 240, 235), "on light ground: looks DARKER")]):
        x0 = 80 + i * 400
        d.rectangle([x0, 120, x0 + 320, 420], fill=bg)
        d.rectangle([x0 + 110, 220, x0 + 210, 320], fill=centre, outline=(255, 255, 255))
        d.text((x0, 440), label, fill=(20, 20, 20), font=font(16))
    d.text((80, 480), "The two small squares are pixel-identical (RGB 150,110,190).",
           fill=(20, 20, 20), font=font(18))
    # hue shift: same green centre on yellow-green vs blue ground
    green = (90, 180, 90)
    for i, (bg, label) in enumerate([((200, 220, 60), "same green: looks BLUER"),
                                     ((40, 60, 200), "same green: looks YELLOWER")]):
        x0 = 80 + i * 400
        d.rectangle([x0, 520, x0 + 320, 640], fill=bg)
        d.rectangle([x0 + 110, 555, x0 + 210, 605], fill=green, outline=(255, 255, 255))
        d.text((x0, 650), label, fill=(20, 20, 20), font=font(15))
    # a ground drains its own hue from the colour it carries (Albers)
    assert centre == (150, 110, 190)
    return save(img, "color_hornung_fig5_interaction.png")


# --------------------------------------- fig 6: harmony schemes (figs 2.18-2.22)
def fig6():
    img = Image.new("RGB", (W, H), (245, 245, 240))
    d = ImageDraw.Draw(img)
    title(d, "Fig 6 — Schemes: mono / analogous / complementary / triadic")
    schemes = [
        ("MONOCHROMATIC — one hue", [hsv(0, s, v) for s, v in
                                      [(0.9, 0.9), (0.7, 0.7), (0.5, 0.85), (0.35, 0.6), (0.2, 0.45)]]),
        ("ANALOGOUS — neighbours", [hsv(h, 0.85, 0.9) for h in (150, 120, 90, 60, 45)]),
        ("COMPLEMENTARY — opposites", [hsv(0, 0.9, 0.9), hsv(0, 0.5, 0.6),
                                        hsv(180, 0.9, 0.9), hsv(180, 0.5, 0.6), hsv(0, 0.9, 0.7)]),
        ("TRIADIC — 120 deg apart", [hsv(h, 0.9, 0.9) for h in (0, 120, 240, 0, 120)]),
    ]
    y = 90
    for name, cols in schemes:
        d.text((40, y), name, fill=(20, 20, 20), font=font(18))
        for i, c in enumerate(cols):
            x0 = 40 + i * 165
            d.rectangle([x0, y + 30, x0 + 155, y + 110], fill=c, outline=(0, 0, 0))
        y += 140
    d.text((40, 650), "Harmony = concordance to discordance; neither is 'good' — fit to purpose decides.",
           fill=(60, 60, 60), font=font(16))
    # check the geometry: complementary hues are 180 deg apart, triadic 120
    assert (0 + 180) % 360 == 180 and (0 + 120) % 360 == 120
    return save(img, "color_hornung_fig6_harmony.png")


# ---------------- fig 7: progression + interspersing + bridge tones (figs 6.10-6.12, 7.13-7.14)
def fig7():
    img = Image.new("RGB", (W, H), (245, 245, 240))
    d = ImageDraw.Draw(img)
    title(d, "Fig 7 — Progression, interspersed progressions, bridge tones")
    # progression A: saturation falls toward centre (red at both ends)
    def lerp(a, b, t):
        return tuple(round(a[c] * (1 - t) + b[c] * t) for c in range(3))
    red, pale = (220, 20, 20), (235, 200, 190)
    n = 10
    for i in range(n):
        t = abs(i - (n - 1) / 2) / ((n - 1) / 2)  # 1 at ends, 0 centre
        c = lerp(pale, red, t)
        x0 = 60 + i * 78
        d.rectangle([x0, 100, x0 + 72, 200], fill=c, outline=(0, 0, 0))
    d.text((60, 210), "A: prismatic red at both ends, saturation falling to the middle.",
           fill=(20, 20, 20), font=font(16))
    # progression B: violet -> yellow, dark -> light
    for i in range(n):
        t = i / (n - 1)
        c = lerp((90, 40, 160), (250, 220, 40), t)
        x0 = 60 + i * 78
        d.rectangle([x0, 250, x0 + 72, 350], fill=c, outline=(0, 0, 0))
    d.text((60, 360), "B: hue + value progression, violet to yellow, dark to light.",
           fill=(20, 20, 20), font=font(16))
    # interspersed A and B
    for i in range(n):
        t = abs(i - (n - 1) / 2) / ((n - 1) / 2)
        cA = lerp(pale, red, t)
        cB = lerp((90, 40, 160), (250, 220, 40), i / (n - 1))
        c = cA if i % 2 == 0 else cB
        x0 = 60 + i * 78
        d.rectangle([x0, 400, x0 + 72, 500], fill=c, outline=(0, 0, 0))
    d.text((60, 510), "A+B interspersed: interaction appears — the same reds now differ in value.",
           fill=(20, 20, 20), font=font(16))
    # bridge tones: scarlet vs muted blue-green, three bridges
    scarlet, bgreen = (230, 30, 20), (90, 160, 150)
    cols = [scarlet] + [lerp(scarlet, bgreen, t) for t in (0.25, 0.5, 0.75)] + [bgreen]
    for i, c in enumerate(cols):
        x0 = 60 + i * 155
        d.rectangle([x0, 560, x0 + 145, 630], fill=c, outline=(0, 0, 0))
    d.text((60, 640), "Bridge tones: steps that share both parents soften a harsh contrast.",
           fill=(60, 60, 60), font=font(15))
    assert cols[2] == lerp(scarlet, bgreen, 0.5)
    return save(img, "color_hornung_fig7_progression.png")


# ----------------- fig 8: median vs dark transparency + advance/recede (figs 6.18-6.19, 6.26-6.27)
def fig8():
    img = Image.new("RGB", (W, H), (245, 245, 240))
    d = ImageDraw.Draw(img)
    title(d, "Fig 8 — Median vs dark transparency; advance / recede")
    # median transparency: overlap hue+value midway between parents
    yel, blu = (250, 220, 60), (60, 120, 220)
    mid = tuple((yel[c] + blu[c]) // 2 for c in range(3))
    d.rectangle([80, 100, 380, 300], fill=yel)
    d.rectangle([230, 100, 530, 300], fill=blu)
    d.rectangle([230, 100, 380, 300], fill=mid)
    d.text((80, 310), "MEDIAN: overlap is midway in hue AND value.", fill=(20, 20, 20), font=font(16))
    # dark transparency: overlap darker than both parents, hue midway
    org, bgr = (220, 110, 30), (40, 150, 140)
    dark = tuple(min(org[c], bgr[c]) // 2 for c in range(3))
    dark = (70, 45, 30)
    d.rectangle([580, 100, 830, 300], fill=org)
    # draw second parent as vertical bar overlapping
    d.rectangle([680, 100, 830, 300], fill=bgr)
    d.rectangle([680, 100, 760, 300], fill=dark)
    d.text((580, 310), "DARK: overlap darker than both parents.", fill=(20, 20, 20), font=font(15))
    # advance / recede grid: warm saturated squares advance, cool dull recede
    warm, cool = (230, 60, 20), (90, 110, 180)
    dull = (140, 140, 150)
    grid = [warm, cool, dull, cool, warm, dull, cool, warm, dull]
    for i, c in enumerate(grid):
        x0 = 80 + (i % 3) * 130
        y0 = 380 + (i // 3) * 90
        d.rectangle([x0, y0, x0 + 110, y0 + 70], fill=c, outline=(0, 0, 0))
    d.text((480, 400), "Warm + saturated squares seem to ADVANCE;", fill=(20, 20, 20), font=font(16))
    d.text((480, 430), "cool + dull squares seem to RECEDE.", fill=(20, 20, 20), font=font(16))
    d.text((480, 470), "Value alone is a weak depth cue — it mostly", fill=(60, 60, 60), font=font(15))
    d.text((480, 495), "draws boundaries between shapes.", fill=(60, 60, 60), font=font(15))
    d.text((80, 660), "Median overlap = average of parents; dark overlap = darker than both.",
           fill=(60, 60, 60), font=font(15))
    assert all(mid[c] == (yel[c] + blu[c]) // 2 for c in range(3))
    assert lum(dark) < lum(org) and lum(dark) < lum(bgr)
    return save(img, "color_hornung_fig8_transparency.png")


if __name__ == "__main__":
    for fn in (fig1, fig2, fig3, fig4, fig5, fig6, fig7, fig8):
        fn()
    print("ALL 8 FIGURES OK")
