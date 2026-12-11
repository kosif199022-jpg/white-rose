#!/usr/bin/env python3
"""Color-theory demos for the Tanya exam-guide lesson.

Builds, from first principles (HSV -> RGB), the figures the book teaches:
  1. A 12-hue color wheel (RYB-style primaries/secondaries/tertiaries).
  2. The five named schemes: complementary, triadic, tetradic,
     analogous, split-complementary.
  3. Hue / saturation / value: tints, shades and tones of one hue,
     plus a grayscale value check (yellow lightest, violet darkest).
  4. Warm / cool split of the wheel.

Run:  python3 color_demos.py
Outputs PNGs into figures/ next to this script. No network, no fonts needed.
"""
import colorsys
import math
import os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")
os.makedirs(FIG, exist_ok=True)

# The book's 12 wheel hues, in spectrum order (RYB primaries at 0/120/240 deg
# in the book's wheel; here mapped onto HSV so the wheel is computable).
# Order: red, red-orange, orange, yellow-orange, yellow, yellow-green,
#        green, blue-green, blue, blue-violet, violet, red-violet.
WHEEL = [
    ("red", 0), ("red-orange", 30), ("orange", 45),
    ("yellow-orange", 60), ("yellow", 75), ("yellow-green", 105),
    ("green", 135), ("blue-green", 165), ("blue", 205),
    ("blue-violet", 235), ("violet", 265), ("red-violet", 300),
]
NAME2HUE = dict(WHEEL)


def hsv(h_deg, s=1.0, v=1.0):
    r, g, b = colorsys.hsv_to_rgb((h_deg % 360) / 360.0, s, v)
    return (round(r * 255), round(g * 255), round(b * 255))


def hexof(rgb):
    return "#%02X%02X%02X" % rgb


# ---------------------------------------------------------------- wheel ----
def draw_wheel(path, size=600, highlight=None, title=None):
    """12-segment wheel. `highlight` = set of hue names to ring in white."""
    img = Image.new("RGB", (size, size), "white")
    d = ImageDraw.Draw(img)
    cx = cy = size // 2
    R = size // 2 - 10
    r_in = R * 0.45
    highlight = highlight or set()
    for i, (name, h) in enumerate(WHEEL):
        a0 = math.radians(i * 30 - 90)
        a1 = math.radians((i + 1) * 30 - 90)
        # wedge as polygon: centre arc approximated with 24 steps
        pts = [(cx, cy)]
        for k in range(25):
            a = a0 + (a1 - a0) * k / 24
            pts.append((cx + R * math.cos(a), cy + R * math.sin(a)))
        d.polygon(pts, fill=hsv(h))
        if name in highlight:
            mid = (a0 + a1) / 2
            mx, my = cx + (R * 0.85) * math.cos(mid), cy + (R * 0.85) * math.sin(mid)
            d.ellipse([mx - 26, my - 26, mx + 26, my + 26],
                      outline="white", width=5)
    d.ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in], fill="white")
    img.save(path)
    return path


# -------------------------------------------------------------- schemes ----
def scheme_members(kind, base="red"):
    """Return the hue names of a scheme, per the book's definitions.

    Index arithmetic on the 12-hue wheel (12 steps = 360 deg), so the
    results match the book's own examples exactly:
      complementary  red            -> red, green
      triadic        red-orange     -> red-orange, yellow-green, blue-violet
      tetradic       orange         -> orange, blue, yellow-orange, blue-violet
      analogous      red            -> red-violet, red, red-orange (tight)
      split-compl.   red            -> red, yellow-green, blue-green
    """
    names = [n for n, _ in WHEEL]
    i = names.index(base)

    def at(k):
        return names[k % 12]

    if kind == "complementary":
        return [at(i), at(i + 6)]
    if kind == "triadic":
        return [at(i), at(i + 4), at(i + 8)]
    if kind == "tetradic":          # rectangle: two complementary pairs
        return [at(i), at(i + 6), at(i + 1), at(i + 7)]
    if kind == "analogous":         # tight: base + its two neighbours
        return [at(i - 1), at(i), at(i + 1)]
    if kind == "split-complementary":
        return [at(i), at(i + 5), at(i + 7)]
    raise ValueError(kind)


# One base per scheme, chosen so each demo reproduces the book's example.
SCHEME_BASES = {
    "complementary": "red",
    "triadic": "red-orange",
    "tetradic": "orange",
    "analogous": "red",
    "split-complementary": "red",
}


def draw_swatches(path, names, title=None):
    w, hgt = 120 * len(names), 140
    img = Image.new("RGB", (w, hgt), "white")
    d = ImageDraw.Draw(img)
    for i, n in enumerate(names):
        d.rectangle([i * 120, 0, (i + 1) * 120, 120], fill=hsv(NAME2HUE[n]))
        d.text((i * 120 + 8, 126), n, fill="black")
    img.save(path)
    return path


# ------------------------------------------------- hue / saturation / value
def draw_hsv_grid(path):
    """One hue (blue) across saturation and value: tints/shades/tones."""
    cell, cols, rows = 90, 6, 5
    img = Image.new("RGB", (cell * cols, cell * rows), "white")
    d = ImageDraw.Draw(img)
    hue = NAME2HUE["blue"]
    for r in range(rows):          # value: 1.0 -> 0.2 (shade downwards)
        v = 1.0 - r * 0.2
        for c in range(cols):      # saturation: 1.0 -> 0.0 (tone/grey)
            s = 1.0 - c * 0.2
            d.rectangle([c * cell, r * cell, (c + 1) * cell, (r + 1) * cell],
                        fill=hsv(hue, s, v))
    img.save(path)
    return path


def draw_value_check(path):
    """The book's grayscale test: yellow is the lightest hue, violet darkest."""
    names = ["yellow", "orange", "red", "green", "blue", "violet"]
    cell = 110
    img = Image.new("RGB", (cell * len(names), cell * 2), "white")
    d = ImageDraw.Draw(img)
    for i, n in enumerate(names):
        rgb = hsv(NAME2HUE[n])
        d.rectangle([i * cell, 0, (i + 1) * cell, cell], fill=rgb)
        # luminance (Rec. 601) -> the grayscale the book asks for
        lum = round(0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2])
        d.rectangle([i * cell, cell, (i + 1) * cell, cell * 2],
                    fill=(lum, lum, lum))
        d.text((i * cell + 8, cell * 2 - 16), n, fill="black")
    img.save(path)
    return path


# ------------------------------------------------------------ warm / cool --
def draw_warm_cool(path):
    """Wheel split: warm half (yellow-orange-red) vs cool half (green-blue-violet)."""
    size = 600
    img = Image.new("RGB", (size, size), "white")
    d = ImageDraw.Draw(img)
    cx = cy = size // 2
    R = size // 2 - 10
    for i, (name, h) in enumerate(WHEEL):
        a0 = math.radians(i * 30 - 90)
        a1 = math.radians((i + 1) * 30 - 90)
        pts = [(cx, cy)]
        for k in range(25):
            a = a0 + (a1 - a0) * k / 24
            pts.append((cx + R * math.cos(a), cy + R * math.sin(a)))
        # warm hues: red..yellow-green side; cool: green..red-violet side
        warm = name in ("red", "red-orange", "orange", "yellow-orange",
                        "yellow", "yellow-green")
        d.polygon(pts, fill=hsv(h, 1.0, 1.0 if warm else 0.85))
    # divider line: between red/red-violet and yellow-green/green
    d.line([cx, cy - R, cx, cy + R], fill="black", width=4)
    img.save(path)
    return path


def main():
    out = {}
    out["wheel"] = draw_wheel(os.path.join(FIG, "wheel_12.png"))
    for kind in ("complementary", "triadic", "tetradic",
                 "analogous", "split-complementary"):
        members = scheme_members(kind, SCHEME_BASES[kind])
        out[kind] = draw_swatches(
            os.path.join(FIG, f"scheme_{kind}.png"), members)
        draw_wheel(os.path.join(FIG, f"wheel_{kind}.png"),
                   highlight=set(members))
    out["hsv_grid"] = draw_hsv_grid(os.path.join(FIG, "hsv_blue_grid.png"))
    out["value_check"] = draw_value_check(os.path.join(FIG, "value_grayscale.png"))
    out["warm_cool"] = draw_warm_cool(os.path.join(FIG, "warm_cool.png"))

    # Console report: the computable claims of the book, verified in numbers.
    print("== scheme members (book's own examples) ==")
    for kind in ("complementary", "triadic", "tetradic",
                 "analogous", "split-complementary"):
        ms = scheme_members(kind, SCHEME_BASES[kind])
        print(f"  {kind:20s} {ms} -> {[hexof(hsv(NAME2HUE[n])) for n in ms]}")
    print("== value check: luminance of each hue (0-255) ==")
    for n in ("yellow", "orange", "red", "green", "blue", "violet"):
        rgb = hsv(NAME2HUE[n])
        lum = round(0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2])
        print(f"  {n:10s} {hexof(rgb)} luminance {lum}")
    print("== complements cancel (light model: red + cyan = grey) ==")
    r1 = hsv(NAME2HUE["red"])              # (255, 0, 0)
    cyan = (0, 255, 255)                   # the additive complement of red
    mix = tuple((a + b) // 2 for a, b in zip(r1, cyan))
    print(f"  red {hexof(r1)} + cyan {hexof(cyan)} -> {hexof(mix)} "
          f"(saturation {(max(mix) - min(mix)) / max(mix):.2f} = neutral grey)")
    print("  (Paint model: the book's RYB complements, red+green, grey each")
    print("   other as pigment; the light-model mix above is the computable")
    print("   analogue of 'opposites cancel'.)")
    print("== files written ==")
    for k, p in out.items():
        print(f"  {k:20s} {p} ({os.path.getsize(p)} bytes)")


if __name__ == "__main__":
    main()
