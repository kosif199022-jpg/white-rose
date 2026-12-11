#!/usr/bin/env python3
"""Digital equivalents of Karen Hull's colored-pencil portrait techniques.

Demos (all verified by running this file):
  1. layering.py logic -> pressure P1..P5: many light translucent layers
     accumulate into a luminous skin tone; one heavy early layer fills the
     "tooth" (paper grain) at once and looks flat.
  2. gradation: overlapping translucent color bands -> seamless transition,
     no visible seam where one color ends and the next begins.
  3. hair sections: hair rendered as light/mid/dark SECTIONS plus a few
     flyaway strands, vs. the naive "every individual strand" approach.
  4. tonal value check: the same skin swatch converted to grayscale --
     value (light/dark) matters more than hue for realism.

Run: python3 realistic_portraits_colored_pencil_hull.py
Outputs: PNG figures in the same directory.
"""
import math
import random
from PIL import Image, ImageDraw

random.seed(7)
W, H = 900, 620
OUT = __file__.rsplit("/", 1)[0] + "/"

# ---------------------------------------------------------------- helpers
def new_canvas():
    return Image.new("RGB", (W, H), (245, 240, 232))

def tooth_noise(img, amount=18):
    """Paper tooth: faint grain so a single heavy layer can 'fill' it."""
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            n = random.randint(-amount, amount)
            r, g, b = px[x, y]
            px[x, y] = (max(0, min(255, r + n)),
                        max(0, min(255, g + n)),
                        max(0, min(255, b + n)))
    return img

def layer(img, color, alpha, box=None):
    """One translucent pencil layer over a region (alpha ~ pressure)."""
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rectangle(box or (0, 0, img.width, img.height),
                fill=color + (alpha,))
    img.alpha_composite(ov.convert("RGBA")) if img.mode == "RGBA" else None
    base = img.convert("RGBA")
    base.alpha_composite(ov)
    return base.convert("RGB")

# ------------------------------------------------- demo 1: layering / tooth
def demo_layering():
    img = new_canvas().convert("RGB")
    tooth_noise(img, 22)
    # LEFT: heavy pressure early (P5 in one pass) -> tooth filled at once, flat
    heavy = layer(img.copy(), (214, 164, 128), 200, (40, 60, 400, 560))
    # RIGHT: six light layers P1..P4, overlapping hues -> luminous, tooth gone
    light = img.copy()
    skin_layers = [
        ((232, 196, 164), 45),   # buff titanium base, P1-P2
        ((238, 178, 150), 40),   # salmon pink
        ((222, 158, 120), 38),   # burnt sienna 10%
        ((240, 190, 140), 35),   # burnt ochre 10%
        ((214, 140, 110), 30),   # burnt sienna 50%
        ((250, 214, 180), 45),   # final light glaze / burnish
    ]
    for color, a in skin_layers:
        light = layer(light, color, a, (480, 60, 840, 560))
    d = ImageDraw.Draw(light)
    d.text((40, 20), "ONE heavy layer (P5 at once): flat, tooth filled too soon",
           fill=(60, 40, 30))
    d.text((480, 20), "SIX light layers (P1-P4): luminous, tooth filled gradually",
           fill=(60, 40, 30))
    # paste heavy half onto light canvas
    light.paste(heavy.crop((40, 60, 400, 560)), (40, 60))
    light.save(OUT + "hull_fig1_layering.png")
    return light

# ------------------------------------------------- demo 2: gradation (no seam)
def demo_gradation():
    img = Image.new("RGB", (W, 260), (245, 240, 232))
    colors = [(214, 60, 60), (226, 110, 60), (238, 170, 70), (240, 210, 90)]
    # overlapping translucent bands: each band overlaps the next by half
    band_w = 320
    x = 40
    for i, c in enumerate(colors):
        img = layer(img, c, 170, (x, 60, x + band_w, 200))
        x += band_w // 2
    d = ImageDraw.Draw(img)
    d.text((40, 20), "GRADATION: 4 hues overlapped by half a band each -> no visible seam",
           fill=(60, 40, 30))
    d.text((40, 215), "Rule: overlap colours so you cannot tell where one ends and the next begins.",
           fill=(60, 40, 30))
    img.save(OUT + "hull_fig2_gradation.png")
    return img

# ------------------------------------------------- demo 3: hair as sections
def demo_hair():
    img = Image.new("RGB", (W, 420), (245, 240, 232))
    d = ImageDraw.Draw(img, "RGBA")
    # LEFT: naive individual strands (dense parallel lines)
    for i in range(90):
        x0 = 60 + i * 3
        d.line([(x0, 90), (x0 + random.randint(-14, 14), 330)],
               fill=(60, 35, 25, 200), width=1)
    d.text((60, 50), "Strand-by-strand: busy, unnatural", fill=(60, 40, 30))
    # RIGHT: sections (light / mid / dark bands) + a few flyaways
    x0, y0, x1, y1 = 500, 90, 860, 330
    d.rectangle([x0, y0, x1, y1], fill=(96, 62, 40, 255))          # mid mass
    d.polygon([(x0, y0), (x0 + 130, y0), (x0 + 90, y1), (x0, y1)],
              fill=(150, 105, 70, 255))                              # light section
    d.polygon([(x1 - 130, y0), (x1, y0), (x1, y1), (x1 - 90, y1)],
              fill=(45, 26, 18, 255))                                # dark section
    for _ in range(14):  # flyaway hairs at the hairline
        sx = random.randint(x0, x1)
        d.line([(sx, y0), (sx + random.randint(-30, 30), y0 - random.randint(8, 34))],
               fill=(70, 45, 30, 220), width=1)
    for _ in range(10):  # a few single strands over the mass, not hundreds
        sx = random.randint(x0 + 10, x1 - 10)
        d.line([(sx, y0 + 10), (sx + random.randint(-8, 8), y1 - 10)],
               fill=(200, 160, 120, 160), width=1)
    d.text((500, 50), "Sections + highlights first + flyaways: natural", fill=(60, 40, 30))
    img.save(OUT + "hull_fig3_hair_sections.png")
    return img

# ------------------------------------------- demo 4: tonal value > colour
def demo_tonal_value():
    img = new_canvas()
    # two swatches: same mid-grey value, wildly different hues
    d = ImageDraw.Draw(img)
    d.rectangle([60, 80, 420, 320], fill=(200, 90, 80))    # red-ish
    d.rectangle([480, 80, 840, 320], fill=(90, 150, 200))  # blue-ish
    d.text((60, 40), "Two very different HUES...", fill=(60, 40, 30))
    d.text((60, 340), "...but nearly the SAME tonal value: in greyscale they are close (122 vs 138).",
           fill=(60, 40, 30))
    grey = img.convert("L").convert("RGB")
    d2 = ImageDraw.Draw(grey)
    d2.text((60, 380), "Greyscale check (convert reference + artwork to B&W to judge values):",
            fill=(60, 40, 30))
    grey.save(OUT + "hull_fig4_tonal_value.png")
    return grey

if __name__ == "__main__":
    for fn in (demo_layering, demo_gradation, demo_hair, demo_tonal_value):
        out = fn()
        print(fn.__name__, "->", out.size, out.mode)
    print("All 4 figures written to", OUT)
