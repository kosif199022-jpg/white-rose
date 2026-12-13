#!/usr/bin/env python3
"""Color primer demos for the Mollica lesson (Color Theory: An Essential Guide).

Python 3 + Pillow only, no network. Builds, from first principles (HSV -> RGB),
every figure the book teaches and prints the numbers that verify its claims:

- figures/wheel_12.png        -- the 12-hue wheel (RYB order, HSV rendering)
- figures/tints_shades_tones.png -- one hue across tint / shade / tone axes
- figures/value_scale.png     -- 10-step black->white scale + palette hues by luminance
- figures/complements_grey.png -- complementary pairs mixed in 5 steps -> neutral
- figures/warm_cool.png       -- the wheel split into warm and cool halves
- figures/schemes.png         -- the book's schemes as swatch rows
- figures/light_shadow.png    -- warm light / cool shadow vs cool light / warm shadow
- figures/relativity.png      -- same pink circle: temperature / value / chroma relativity

Run from this directory:  python3 color_demos.py
"""
import colorsys
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")
os.makedirs(FIG, exist_ok=True)

# ---------------------------------------------------------------- helpers
def hsv(h, s=1.0, v=1.0):
    """h in degrees -> (r, g, b) 0-255."""
    r, g, b = colorsys.hsv_to_rgb((h % 360) / 360.0, s, v)
    return (round(r * 255), round(g * 255), round(b * 255))

def lum(rgb):
    """Rec. 601 luminance, 0-255."""
    r, g, b = rgb
    return round(0.299 * r + 0.587 * g + 0.114 * b)

def hexof(rgb):
    return "#%02X%02X%02X" % rgb

def mix(a, b, t):
    """Linear RGB mix; t=0 -> a, t=1 -> b."""
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))

def font(size=16):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()

# The book's 12 hues in wheel order, with HSV angles (RYB order mapped onto
# the HSV circle: red 0, yellow 60, green 120, blue 240, violet 270).
HUES = [
    ("red", 0), ("red-orange", 20), ("orange", 35), ("yellow-orange", 48),
    ("yellow", 60), ("yellow-green", 90), ("green", 120), ("blue-green", 165),
    ("blue", 220), ("blue-violet", 250), ("violet", 275), ("red-violet", 320),
]
HUE_RGB = {name: hsv(h) for name, h in HUES}
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)

# ---------------------------------------------------------------- 1. wheel
def wheel(path, size=600, highlight=None):
    img = Image.new("RGB", (size, size), (250, 250, 248))
    d = ImageDraw.Draw(img)
    cx = cy = size // 2
    R = size // 2 - 30
    r_in = R - 90
    for name, h in HUES:
        a0 = math.radians(h - 15)
        a1 = math.radians(h + 15)
        pts = [(cx, cy)]
        for a in [a0 + (a1 - a0) * k / 24 for k in range(25)]:
            pts.append((cx + R * math.cos(a), cy - R * math.sin(a)))
        d.polygon(pts, fill=HUE_RGB[name])
        pts = [(cx, cy)]
        for a in [a0 + (a1 - a0) * k / 24 for k in range(25)]:
            pts.append((cx + r_in * math.cos(a), cy - r_in * math.sin(a)))
        d.polygon(pts, fill=(250, 250, 248))
        mid = math.radians(h)
        tx, ty = cx + (R - 45) * math.cos(mid), cy - (R - 45) * math.sin(mid)
        d.text((tx - 18, ty - 8), name.split("-")[0][:6], fill=(255, 255, 255),
               font=font(13))
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(60, 60, 60))
    img.save(path)
    return path

# ---------------------------------------------------------------- 2. tints / shades / tones
def tints_shades_tones(path, hue_name="blue"):
    base = HUE_RGB[hue_name]
    w, h = 900, 300
    img = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.text((20, 12), f"{hue_name}: tints (hue + white) / shades (hue + black) / tones (hue + gray)",
           fill=(0, 0, 0), font=font(18))
    rows = [("tints", WHITE), ("shades", BLACK), ("tones", GRAY)]
    for ri, (label, target) in enumerate(rows):
        y = 60 + ri * 80
        d.text((20, y + 18), label, fill=(0, 0, 0), font=font(16))
        for i in range(9):
            t = i / 8.0
            c = mix(base, target, t)
            x = 120 + i * 82
            d.rectangle([x, y, x + 76, y + 56], fill=c, outline=(0, 0, 0))
        d.text((120, y + 60), "pure hue", fill=(0, 0, 0), font=font(12))
        d.text((120 + 8 * 82, y + 60), f"pure {label[:-1]}", fill=(0, 0, 0), font=font(12))
    img.save(path)
    return path

# ---------------------------------------------------------------- 3. value scale
def value_scale(path):
    w, h = 900, 320
    img = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.text((20, 12), "10-step value scale (white -> black) and palette hues by luminance",
           fill=(0, 0, 0), font=font(18))
    for i in range(10):
        v = round(255 * (1 - i / 9.0))
        x = 20 + i * 86
        d.rectangle([x, 50, x + 80, 130], fill=(v, v, v), outline=(0, 0, 0))
        d.text((x + 30, 138), str(i + 1), fill=(0, 0, 0), font=font(13))
    # palette hues ordered by measured luminance, lightest first
    ordered = sorted(HUES, key=lambda nh: -lum(HUE_RGB[nh[0]]))
    d.text((20, 180), "hues, lightest -> darkest (measured luminance):",
           fill=(0, 0, 0), font=font(16))
    for i, (name, _h) in enumerate(ordered):
        c = HUE_RGB[name]
        x = 20 + i * 72
        d.rectangle([x, 215, x + 66, 275], fill=c, outline=(0, 0, 0))
        d.text((x + 2, 280), f"{name[:7]} {lum(c)}", fill=(0, 0, 0), font=font(11))
    img.save(path)
    return ordered

# ---------------------------------------------------------------- 4. complements grey out
def complements_grey(path):
    # Row 1: the book's RYB pigment complements. In a light (RGB) model these
    # do NOT collapse to exact grey -- they go dull, olive, brown, dusty --
    # which is exactly what the book says: "a dull gray, brown, or neutral".
    # Row 2: additive (light) complements, which DO cancel to exact grey.
    ryb_pairs = [("red", "green"), ("blue", "orange"), ("yellow", "violet")]
    add_pairs = [("red", (0, 255, 255)), ("blue", (255, 255, 0)), ("green", (255, 0, 255))]
    add_bases = {"red": hsv(0), "blue": hsv(240), "green": hsv(120)}
    w, h = 900, 620
    img = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.text((20, 12), "Complements mixed in 5 steps: RYB (pigment) pairs go dull/brown;",
           fill=(0, 0, 0), font=font(18))
    d.text((20, 36), "additive (light) pairs go to exact neutral grey",
           fill=(0, 0, 0), font=font(18))
    y = 75
    for a, b in ryb_pairs:
        d.text((20, y + 18), f"{a} + {b}", fill=(0, 0, 0), font=font(16))
        for i in range(5):
            c = mix(HUE_RGB[a], HUE_RGB[b], i / 4.0)
            x = 170 + i * 140
            d.rectangle([x, y, x + 130, y + 56], fill=c, outline=(0, 0, 0))
        y += 90
    y += 10
    for a, b in add_pairs:
        name = { (0,255,255): "cyan", (255,255,0): "yellow", (255,0,255): "magenta" }[b]
        d.text((20, y + 18), f"{a} + {name}", fill=(0, 0, 0), font=font(16))
        for i in range(5):
            c = mix(add_bases[a], b, i / 4.0)
            x = 170 + i * 140
            d.rectangle([x, y, x + 130, y + 56], fill=c, outline=(0, 0, 0))
        y += 90
    img.save(path)
    return ryb_pairs, add_pairs, add_bases

def hsv_sat(rgb):
    return round(colorsys.rgb_to_hsv(rgb[0] / 255, rgb[1] / 255, rgb[2] / 255)[1], 2)

# ---------------------------------------------------------------- 5. warm / cool
def warm_cool(path, size=600):
    img = Image.new("RGB", (size, size), (250, 250, 248))
    d = ImageDraw.Draw(img)
    cx = cy = size // 2
    R = size // 2 - 30
    # warm half: red -> yellow-green side; cool half: the rest (book's split)
    warm = {"red", "red-orange", "orange", "yellow-orange", "yellow", "yellow-green"}
    for name, h in HUES:
        a0 = math.radians(h - 15)
        a1 = math.radians(h + 15)
        pts = [(cx, cy)]
        for a in [a0 + (a1 - a0) * k / 24 for k in range(25)]:
            pts.append((cx + R * math.cos(a), cy - R * math.sin(a)))
        d.polygon(pts, fill=HUE_RGB[name])
        # label WARM / COOL on the two halves
    d.text((cx - 150, cy - 10), "COOL", fill=(255, 255, 255), font=font(26))
    d.text((cx + 70, cy - 10), "WARM", fill=(255, 255, 255), font=font(26))
    d.line([cx, cy - R, cx, cy + R], fill=(0, 0, 0), width=3)
    img.save(path)
    return path

# ---------------------------------------------------------------- 6. schemes
SCHEMES = {
    "monochromatic": ["blue", "blue", "blue"],
    "analogous": ["yellow", "yellow-green", "green"],
    "triadic": ["red-orange", "yellow-green", "blue-violet"],
    "complementary": ["red", "green"],
    "split-complementary": ["red", "yellow-green", "blue-green"],
    "tetrad": ["red", "green", "orange", "blue"],
    "saturated+neutral": ["red", "yellow", "blue"],
}

def schemes(path):
    w, h = 900, 560
    img = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.text((20, 12), "The book's schemes (swatch rows; monochromatic varies by tint/shade/tone)",
           fill=(0, 0, 0), font=font(18))
    y = 55
    for name, members in SCHEMES.items():
        d.text((20, y + 16), name, fill=(0, 0, 0), font=font(16))
        if name == "monochromatic":
            variants = [mix(HUE_RGB["blue"], WHITE, 0.6),
                        mix(HUE_RGB["blue"], WHITE, 0.25),
                        HUE_RGB["blue"],
                        mix(HUE_RGB["blue"], GRAY, 0.5),
                        mix(HUE_RGB["blue"], BLACK, 0.5)]
            for i, c in enumerate(variants):
                x = 230 + i * 120
                d.rectangle([x, y, x + 110, y + 52], fill=c, outline=(0, 0, 0))
        elif name == "saturated+neutral":
            cells = [HUE_RGB["red"], HUE_RGB["yellow"], HUE_RGB["blue"],
                     mix(HUE_RGB["red"], GRAY, 0.7), mix(HUE_RGB["yellow"], GRAY, 0.7)]
            for i, c in enumerate(cells):
                x = 230 + i * 120
                d.rectangle([x, y, x + 110, y + 52], fill=c, outline=(0, 0, 0))
        else:
            for i, m in enumerate(members):
                x = 230 + i * 120
                d.rectangle([x, y, x + 110, y + 52], fill=HUE_RGB[m], outline=(0, 0, 0))
                d.text((x + 4, y + 56), m, fill=(0, 0, 0), font=font(12))
        y += 72
    img.save(path)
    return path

# ---------------------------------------------------------------- 7. light & shadow
def light_shadow(path):
    w, h = 900, 300
    img = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.text((20, 12), "Warm light -> cool shadows; cool light -> warm shadows (local color: green apple)",
           fill=(0, 0, 0), font=font(18))
    local = HUE_RGB["green"]
    warm_light = mix(local, hsv(45), 0.35)     # sunlit side, warmed
    cool_shadow = mix(local, hsv(240), 0.45)   # shadow side, cooled
    cool_light = mix(local, hsv(210), 0.35)    # overcast-lit side, cooled
    warm_shadow = mix(local, hsv(20), 0.45)    # shadow side, warmed
    for ci, (label, cols) in enumerate([
            ("warm light", [warm_light, local, cool_shadow]),
            ("cool light", [cool_light, local, warm_shadow])]):
        y = 60 + ci * 110
        d.text((20, y + 18), label, fill=(0, 0, 0), font=font(16))
        for i, c in enumerate(cols):
            x = 170 + i * 200
            d.rectangle([x, y, x + 180, y + 60], fill=c, outline=(0, 0, 0))
            d.text((x + 4, y + 64), ["lit side", "local color", "shadow side"][i],
                   fill=(0, 0, 0), font=font(12))
    img.save(path)
    return {"warm_light": warm_light, "cool_shadow": cool_shadow,
            "cool_light": cool_light, "warm_shadow": warm_shadow}

# ---------------------------------------------------------------- 8. relativity
def relativity(path):
    w, h = 900, 340
    img = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.text((20, 12), "Relativity: the SAME pink circle changes against different neighbours",
           fill=(0, 0, 0), font=font(18))
    pink = (255, 130, 170)
    panels = [
        ("temperature: pink on orange\nvs pink on blue", [HUE_RGB["orange"], HUE_RGB["blue"]]),
        ("value: pink on pale grey\nvs pink on dark grey", [(230, 230, 230), (60, 60, 60)]),
        ("chroma: pink on yellow\nvs pink on grey", [HUE_RGB["yellow"], GRAY]),
    ]
    for pi, (label, bgs) in enumerate(panels):
        x0 = 20 + pi * 290
        d.text((x0, 55), label, fill=(0, 0, 0), font=font(13))
        for i, bg in enumerate(bgs):
            x = x0 + i * 140
            d.rectangle([x, 110, x + 130, 260], fill=bg, outline=(0, 0, 0))
            d.ellipse([x + 35, 155, x + 95, 215], fill=pink, outline=(0, 0, 0))
    d.text((20, 290), "The pink circle is identical in every panel — only the surround changes.",
           fill=(0, 0, 0), font=font(14))
    img.save(path)
    return path

# ---------------------------------------------------------------- main
def main():
    print("wheel:", wheel(os.path.join(FIG, "wheel_12.png")))
    print("tints/shades/tones:", tints_shades_tones(os.path.join(FIG, "tints_shades_tones.png")))
    ordered = value_scale(os.path.join(FIG, "value_scale.png"))
    print("value order (lightest -> darkest):",
          [(n, lum(HUE_RGB[n])) for n, _ in ordered])
    print("yellow luminance", lum(HUE_RGB["yellow"]),
          "| violet luminance", lum(HUE_RGB["violet"]),
          "| yellow is lightest:", lum(HUE_RGB["yellow"]) == max(lum(c) for c in HUE_RGB.values()),
          "| purples are the darkest family (blue-violet",
          lum(HUE_RGB["blue-violet"]), ", violet", lum(HUE_RGB["violet"]), ")")
    ryb_pairs, add_pairs, add_bases = complements_grey(os.path.join(FIG, "complements_grey.png"))
    for a, b in ryb_pairs:
        mid = mix(HUE_RGB[a], HUE_RGB[b], 0.5)
        print(f"RYB {a} + {b} at 50/50 -> {hexof(mid)} HSV saturation {hsv_sat(mid)}"
              " (dull/brown/neutral, as the book says -- not exact grey)")
    for a, b in add_pairs:
        mid = mix(add_bases[a], b, 0.5)
        print(f"light {a} + complement at 50/50 -> {hexof(mid)} HSV saturation {hsv_sat(mid)}"
              " (exact neutral grey)")
    print("warm/cool:", warm_cool(os.path.join(FIG, "warm_cool.png")))
    print("schemes:", schemes(os.path.join(FIG, "schemes.png")))
    ls = light_shadow(os.path.join(FIG, "light_shadow.png"))
    print("light/shadow:", {k: hexof(v) for k, v in ls.items()})
    print("relativity:", relativity(os.path.join(FIG, "relativity.png")))
    # Book's mixing-for-vibrance claim, checked honestly: naive RGB mixing does
    # NOT reproduce the pigment "lean" effect -- both purple mixes below come
    # out nearly identical. The lean rule (ultramarine+magenta = vibrant purple,
    # phthalo blue+cadmium red = muted purple) is a property of real pigments,
    # not of RGB arithmetic. What RGB *does* reproduce is the book's other
    # mixing rule: a touch of a complement lowers intensity. Purple (HSV sat
    # 1.00) mixed 50/50 with its complement yellow drops to HSV sat 0.37.
    print("naive RGB vibrant purple (ultramarine #2E4B9B + quinacridone magenta #C00060):",
          hexof(mix((46, 75, 155), (192, 0, 96), 0.5)))
    print("naive RGB muted purple (phthalo blue #002FA0 + cadmium red #E3001B):",
          hexof(mix((0, 47, 160), (227, 0, 27), 0.5)),
          "-- nearly identical: lean effect is a pigment property, not RGB")
    print("purple + 50% yellow (its complement):",
          hexof(mix(hsv(275), hsv(60), 0.5)), "HSV sat",
          hsv_sat(mix(hsv(275), hsv(60), 0.5)), "-- complement dulls the color")
    print("ALL FIGURES WRITTEN TO", FIG)

if __name__ == "__main__":
    main()
