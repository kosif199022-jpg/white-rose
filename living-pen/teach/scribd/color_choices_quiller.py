#!/usr/bin/env python3
"""Quiller Wheel scheme demos — Color Choices (Stephen Quiller, 1989).

Rebuilt from the book's rules in our own words; no text copied.
Draws, with Pillow only:
  1. The Quiller Wheel: 12 hues outside, semineutral ring inside, neutral centre.
  2. The five structured schemes as swatch strips + mini compositions.
  3. A semineutral ladder: a complement pair mixed step by step to neutral.
  4. A glazing simulation: transparent underwash + translucent/opaque glazes.
  5. A nine-step value chart for one hue (Quiller's mono workshop exercise 1).
Run: python3 color_choices_quiller.py  -> writes PNGs next to this script.
"""
import math
from PIL import Image, ImageDraw, ImageFont

# --- Quiller's 12 hues, in wheel order, with the pigment names he assigns ---
# (hue angle, name, pigment, approx RGB for the demo)
HUES = [
    ("Yellow",        "cadmium yellow light", (247, 209, 23)),
    ("Yellow orange", "cadmium orange",       (245, 140, 30)),
    ("Orange",        "cadmium scarlet",      (232, 93, 4)),
    ("Red orange",    "cadmium red medium",   (193, 39, 45)),
    ("Red",           "quinacridone rose",    (194, 24, 91)),
    ("Red violet",    "magenta",              (192, 0, 122)),
    ("Violet",        "ultramarine violet",   (94, 53, 177)),
    ("Blue violet",   "ultramarine blue",     (63, 81, 181)),
    ("Blue",          "phthalocyanine blue",  (13, 71, 161)),
    ("Blue green",    "green blue",           (0, 131, 143)),
    ("Green",         "viridian green",       (27, 122, 67)),
    ("Yellow green",  "permanent green light",(124, 179, 66)),
]
NEUTRAL = (128, 128, 128)  # the small grey "neutral" circle at the wheel's centre

def mix(a, b, t):
    """Linear mix of two RGB colours; t=0 -> a, t=1 -> b."""
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))

def lighten(c, t):  # toward white
    return mix(c, (255, 255, 255), t)

def darken(c, t):   # toward black
    return mix(c, (0, 0, 0), t)

def semineutral(c, comp, t):
    """Mix a hue toward its complement: t=0 pure, t=0.5 neutral, t=1 complement."""
    return mix(c, comp, t)

def comp_index(i):
    return (i + 6) % 12

def scheme(name):
    """Return hue indices for each of Quiller's five schemes, anchored on Yellow."""
    if name == "Monochromatic":
        return [0]
    if name == "Complementary":
        return [0, 6]
    if name == "Analogous":
        return [11, 0, 1]          # yellow green, yellow, yellow orange
    if name == "Split-complementary":
        return [5, 6, 7, 0]    # Quiller's construction (ch. 3): three analogues
                               # red violet, violet, blue violet + the direct
                               # complement of the middle hue (yellow) as the
                               # single contrasting accent — NOT the two hues
                               # flanking the complement (textbook split)
    if name == "Triadic":
        return [0, 4, 8]           # yellow, red, blue (primary triad)
    raise ValueError(name)

def font(size):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()

# ---------------------------------------------------------------- wheel
def draw_wheel(path):
    S = 1100
    img = Image.new("RGB", (S, S), "white")
    d = ImageDraw.Draw(img)
    cx = cy = S // 2
    R_out, R_mid, R_in = 400, 285, 140
    # outer ring: 12 pure hues; inner ring: each hue mixed 50% toward its complement
    for i, (_, _, rgb) in enumerate(HUES):
        a0 = -90 + i * 30
        a1 = a0 + 30
        d.pieslice([cx - R_out, cy - R_out, cx + R_out, cy + R_out], a0, a1, fill=rgb)
        semi = semineutral(rgb, HUES[comp_index(i)][2], 0.5)
        d.pieslice([cx - R_mid, cy - R_mid, cx + R_mid, cy + R_mid], a0, a1, fill=semi)
    d.ellipse([cx - R_in, cy - R_in, cx + R_in, cy + R_in], fill=NEUTRAL)
    d.ellipse([cx - R_out, cy - R_out, cx + R_out, cy + R_out], outline="black", width=2)
    d.ellipse([cx - R_mid, cy - R_mid, cx + R_mid, cy + R_mid], outline="white", width=2)
    d.ellipse([cx - R_in, cy - R_in, cx + R_in, cy + R_in], outline="black", width=2)
    f = font(26)
    d.text((cx, cy - 14), "NEUTRAL", fill="white", font=f, anchor="mm")
    d.text((cx, cy + 16), "centre", fill="white", font=font(18), anchor="mm")
    # hue labels outside the ring
    lf = font(19)
    for i, (name, _, _) in enumerate(HUES):
        ang = math.radians(-90 + i * 30 + 15)
        x = cx + int(math.cos(ang) * (R_out + 45))
        y = cy + int(math.sin(ang) * (R_out + 45))
        d.text((x, y), name, fill="black", font=lf, anchor="mm")
    d.text((cx, S - 28), "THE QUILLER WHEEL — 12 hues, semineutral ring, neutral centre",
           fill="black", font=font(24), anchor="mm")
    img.save(path)
    return path

# ------------------------------------------------- five schemes figure
def draw_schemes(path):
    W, H = 1200, 1500
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    d.text((W // 2, 30), "Quiller's five structured colour schemes (anchored on Yellow)",
           fill="black", font=font(26), anchor="mm")
    names = ["Monochromatic", "Complementary", "Analogous",
             "Split-complementary", "Triadic"]
    # proportions: dominant ~60%, intermediate ~25%, subordinate ~15% (book's rule)
    props = {"Monochromatic": [1.0],
             "Complementary": [0.62, 0.38],
             "Analogous": [0.55, 0.28, 0.17],
             "Split-complementary": [0.30, 0.40, 0.20, 0.10],
             "Triadic": [0.55, 0.28, 0.17]}
    y = 70
    row_h = 270
    for name in names:
        idxs = scheme(name)
        d.text((40, y + 8), name, fill="black", font=font(24))
        # swatch strip
        x = 40
        total = 700
        for k, i in enumerate(idxs):
            w = int(total * props[name][k])
            d.rectangle([x, y + 45, x + w, y + 105], fill=HUES[i][2], outline="black")
            d.text((x + w // 2, y + 125), HUES[i][0], fill="black",
                   font=font(17), anchor="mm")
            x += w
        # mini abstract composition using the scheme with dominant/intermediate/
        # subordinate areas + one pure accent + semineutrals (book's studies)
        bx, by, bw, bh = 780, y + 20, 380, 200
        d.rectangle([bx, by, bx + bw, by + bh], outline="black", width=2)
        cols = [HUES[i][2] for i in idxs]
        # background: dominant hue neutralised 40% toward its complement
        dom = cols[0]
        bg = semineutral(dom, HUES[comp_index(idxs[0])][2], 0.4)
        d.rectangle([bx, by, bx + bw, by + bh], fill=bg)
        # large shape: intermediate (or dominant pure) ; small shape: pure accent
        if len(cols) > 1:
            d.rectangle([bx + 30, by + 30, bx + 230, by + 150], fill=cols[1])
            d.rectangle([bx + 250, by + 40, bx + 350, by + 120], fill=cols[-1])
            d.ellipse([bx + 260, by + 130, bx + 340, by + 190],
                      fill=lighten(cols[0], 0.5))
        else:  # monochromatic: value + intensity range of one hue only
            for k in range(5):
                v = lighten(dom, k * 0.18) if k < 3 else darken(dom, (k - 2) * 0.25)
                d.rectangle([bx + 20 + k * 70, by + 30, bx + 80 + k * 70, by + 170],
                            fill=v, outline="black")
        y += row_h
    img.save(path)
    return path

# ------------------------------------------------- semineutral ladder
def draw_ladder(path):
    W, H = 1100, 420
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    d.text((W // 2, 28), "Complements grey each other out — cadmium yellow light + ultramarine violet",
           fill="black", font=font(24), anchor="mm")
    y0, y1, steps = 90, 260, 9
    w = (W - 80) // steps
    for k in range(steps):
        t = k / (steps - 1)
        c = semineutral(HUES[0][2], HUES[6][2], t)
        d.rectangle([40 + k * w, y0, 40 + (k + 1) * w, y1], fill=c, outline="black")
        label = "pure" if k == 0 else ("NEUTRAL" if k == 4 else
                                       ("pure" if k == 8 else "semi"))
        d.text((40 + k * w + w // 2, y1 + 25), label, fill="black",
               font=font(16), anchor="mm")
    d.text((W // 2, 330), "Middle step: neither yellow nor violet can be seen — "
           "that is the test of a TRUE complement (Quiller ch. 1).",
           fill="black", font=font(20), anchor="mm")
    d.text((W // 2, 370), "Steps off-centre are semineutrals: one hue still shows through.",
           fill="black", font=font(20), anchor="mm")
    img.save(path)
    return path

# ------------------------------------------------- glazing simulation
def draw_glazing(path):
    # Simulate Quiller's glazing: transparent underwash, then a thin transparent
    # glaze of the complement over part of it (alpha compositing = optical mixing).
    W, H = 1100, 460
    base = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(base)
    d.text((W // 2, 28), "Glazing: transparent underwash + thin glaze of the complement",
           fill="black", font=font(24), anchor="mm")
    # left: underwash only (yellow orange, transparent = light, luminous)
    under = HUES[1][2]
    d.rectangle([40, 70, 520, 380], fill=lighten(under, 0.35), outline="black")
    d.text((280, 400), "underwash only", fill="black", font=font(20), anchor="mm")
    # right: same underwash, right half glazed with blue violet at low alpha
    d.rectangle([580, 70, 1060, 380], fill=lighten(under, 0.35), outline="black")
    glaze = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glaze)
    gd.rectangle([820, 70, 1060, 380], fill=HUES[7][2] + (110,))  # ~43% glaze
    base = Image.alpha_composite(base.convert("RGBA"), glaze).convert("RGB")
    d = ImageDraw.Draw(base)
    d.rectangle([580, 70, 1060, 380], outline="black", width=2)
    d.text((700, 400), "glazed half →", fill="black", font=font(20), anchor="mm")
    d.text((940, 400), "rich semineutral", fill="black", font=font(20), anchor="mm")
    d.text((W // 2, 440), "Glaze lets the undercolour radiate through — depth no flat mix can give.",
           fill="black", font=font(18), anchor="mm")
    base.save(path)
    return path

# ------------------------------------------------- nine-step value chart
def draw_value_chart(path):
    W, H = 1100, 380
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    d.text((W // 2, 28), "Workshop exercise 1: nine-step value chart — Prussian blue (Quiller ch. 2)",
           fill="black", font=font(24), anchor="mm")
    hue = HUES[8][2]  # phthalocyanine blue ~ Prussian blue family
    steps, w = 9, 100
    for k in range(steps):
        # steps 0-3 lighten toward white, step 4 the hue, steps 5-8 darken toward black
        if k < 4:
            c = lighten(hue, (4 - k) / 4 * 0.85)
        elif k == 4:
            c = hue
        else:
            c = darken(hue, (k - 4) / 4 * 0.85)
        d.rectangle([50 + k * w, 80, 50 + (k + 1) * w, 240], fill=c, outline="black")
        d.text((50 + k * w + w // 2, 265), str(k + 1), fill="black",
               font=font(18), anchor="mm")
    d.text((W // 2, 310), "White  ←  lightened with white  ·  pure hue  ·  darkened with black  →  Black",
           fill="black", font=font(20), anchor="mm")
    d.text((W // 2, 345), "Even steps: value — not hue — is what makes a composition hold together.",
           fill="black", font=font(18), anchor="mm")
    img.save(path)
    return path

if __name__ == "__main__":
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    for fn in (draw_wheel, draw_schemes, draw_ladder, draw_glazing, draw_value_chart):
        name = {
            draw_wheel: "color_choices_quiller_wheel.png",
            draw_schemes: "color_choices_quiller_schemes.png",
            draw_ladder: "color_choices_quiller_semineutral_ladder.png",
            draw_glazing: "color_choices_quiller_glazing.png",
            draw_value_chart: "color_choices_quiller_value_chart.png",
        }[fn]
        p = os.path.join(here, name)
        fn(p)
        print("wrote", p, os.path.getsize(p), "bytes")
    # sanity checks the lesson can cite
    assert semineutral(HUES[0][2], HUES[6][2], 0.5) == mix(HUES[0][2], HUES[6][2], 0.5)
    assert comp_index(0) == 6 and comp_index(4) == 10
    assert len(scheme("Triadic")) == 3 and len(scheme("Analogous")) == 3
    assert scheme("Split-complementary") == [5, 6, 7, 0]  # Quiller ch. 3
    print("checks passed: complement of yellow is index 6 (violet); triad/analogous = 3 hues each; split = 3 analogues + complement of middle")
