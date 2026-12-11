#!/usr/bin/env python3
"""Tymms, The art of illuminating (1860) -- programmatic reconstructions.

Six original figures rebuilt from the procedures in Wyatt's essay and
Tymms's plates: Celtic interlace, the triple spiral, gold on purple
vellum, the initial growing into a bracket border, the medieval
palette with its lower/heighten system, and Roman capital
proportions. No image from the book is copied; every pixel is drawn
here with Pillow. Arabic labels are shaped with arabic_reshaper and
python-bidi and rendered with an Arabic font found by family list.
"""
import hashlib
import math
import os

import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFont, features

# Pillow here is built with libraqm, which already shapes Arabic and
# orders it right-to-left. Feeding it reshaped+bidi text would shape
# it twice and garble every label (verified with a test render), so
# ar() passes text through unchanged when raqm is present and only
# falls back to reshaper+bidi on a Pillow without raqm.
_HAS_RAQM = features.check("raqm")


def ar(text):
    if _HAS_RAQM:
        return text
    return get_display(arabic_reshaper.reshape(text))

HERE = os.path.dirname(os.path.abspath(__file__))

ARABIC_FONTS = [
    "/home/hatch/.local/share/fonts/NotoNaskhArabic-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf",
    "/home/hatch/workspace/living-pen-build/attachments/dua_video_generator/fonts/Amiri-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
]
LATIN_FONTS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]


def pick(paths):
    for p in paths:
        if os.path.exists(p):
            return p
    raise FileNotFoundError("no font found in: %s" % (paths,))


AR_FONT = pick(ARABIC_FONTS)
LAT_FONT = pick(LATIN_FONTS)


def ar_font(size):
    return ImageFont.truetype(AR_FONT, size)


def lat_font(size):
    return ImageFont.truetype(LAT_FONT, size)


def label(draw, cx, y, text, size=34, fill=(30, 25, 20)):
    f = ar_font(size)
    s = ar(text)
    w = draw.textlength(s, font=f)
    draw.text((cx - w / 2, y), s, font=f, fill=fill)
    return w


def new_canvas(bg=(243, 229, 192)):
    img = Image.new("RGB", (1200, 900), bg)
    return img, ImageDraw.Draw(img)


GOLD = (201, 162, 39)
GOLD_LIGHT = (232, 196, 90)
PURPLE = (88, 38, 130)
DEEP_BLUE = (24, 42, 88)
RED = (178, 34, 34)
VERMILION = (224, 82, 42)
AZURE = (38, 90, 168)
GREEN = (46, 125, 60)
BLACK = (25, 22, 18)
PARCHMENT = (243, 229, 192)


def fig1_interlace(path):
    """Celtic interlace: narrow ribbons diagonally interlaced (Westwood's
    first principle), white-edged on a black ground, red-dot margin."""
    img, d = new_canvas((18, 18, 30))
    x0, y0, x1, y1 = 90, 90, 1110, 770
    d.rectangle([x0, y0, x1, y1], fill=(12, 12, 22))
    # Ribbons are drawn on an overlay and clipped to the panel, so no
    # stripe escapes the frame.
    ov = Image.new("RGB", (1200, 900), (12, 12, 22))
    od = ImageDraw.Draw(ov)
    step = 85
    ribbons = 0
    # Diagonal ribbons one way, drawn as thick white-edged gold bands.
    for k in range(-12, 25):
        x = x0 + k * step
        od.line([(x, y1), (x + (y1 - y0), y0)], fill=(240, 240, 235), width=26)
        od.line([(x, y1), (x + (y1 - y0), y0)], fill=GOLD, width=16)
        ribbons += 1
    # Crossing ribbons the other way, in short over-under segments.
    for k in range(-12, 25):
        x = x0 + k * step
        for seg in range(8):
            if (k + seg) % 2 == 0:
                continue  # the gap is where the other ribbon passes over
            t0 = seg / 8.0
            t1 = (seg + 0.85) / 8.0
            ax = x + (y1 - y0) * t0
            ay = y1 - (y1 - y0) * t0
            bx = x + (y1 - y0) * t1
            by = y1 - (y1 - y0) * t1
            od.line([(ax, ay), (bx, by)], fill=(240, 240, 235), width=26)
            od.line([(ax, ay), (bx, by)], fill=GOLD_LIGHT, width=16)
            ribbons += 1
    mask = Image.new("L", (1200, 900), 0)
    md = ImageDraw.Draw(mask)
    md.rectangle([x0, y0, x1, y1], fill=255)
    img.paste(ov, (0, 0), mask)
    d = ImageDraw.Draw(img)
    d.rectangle([x0, y0, x1, y1], outline=GOLD, width=6)
    # Marginal rows of red dots (the Hibernian frame).
    dots = 0
    for x in range(x0 + 30, x1, 42):
        d.ellipse([x - 6, y0 - 32, x + 6, y0 - 20], fill=RED)
        d.ellipse([x - 6, y1 + 20, x + 6, y1 + 32], fill=RED)
        dots += 2
    label(d, 600, 810, "التضفير السلتي: أشرطة ضيقة متشابكة قطريًا", 36,
          fill=(240, 230, 200))
    img.save(path)
    assert ribbons > 60, ribbons
    assert dots >= 40, dots
    assert img.getpixel((600, 430)) in (GOLD, GOLD_LIGHT, (240, 240, 235))
    return ribbons, dots


def spiral_points(cx, cy, turns, r_max, phase, n=220):
    pts = []
    for i in range(n + 1):
        t = i / n
        ang = phase + t * turns * 2 * math.pi
        r = r_max * t
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def fig2_spiral(path):
    """Triple spiral whorl + a lacertine ribbon animal (Westwood's
    second and third principles)."""
    img, d = new_canvas(DEEP_BLUE)
    cx, cy = 600, 400
    arms = 0
    for k in range(3):
        phase = k * 2 * math.pi / 3
        pts = spiral_points(cx, cy, 2.4, 250, phase)
        d.line(pts, fill=(240, 240, 235), width=14, joint="curve")
        d.line(pts, fill=GOLD, width=8, joint="curve")
        arms += 1
    d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=GOLD,
              outline=(240, 240, 235), width=4)
    # Lacertine ribbon: a coiling beast, tail and tongue as ribbons.
    body = []
    for i in range(121):
        t = i / 120.0
        x = 150 + t * 900
        y = 690 + 55 * math.sin(t * math.pi * 3.2) * (1 - t * 0.4)
        body.append((x, y))
    d.line(body, fill=(240, 240, 235), width=20, joint="curve")
    d.line(body, fill=(34, 139, 90), width=12, joint="curve")
    d.ellipse([1020, 640, 1075, 695], fill=(34, 139, 90),
              outline=(240, 240, 235), width=3)
    d.ellipse([1040, 658, 1056, 674], fill=(240, 240, 235))
    d.line([(1070, 668), (1120, 668)], fill=RED, width=6)
    label(d, 600, 800, "اللولب الثلاثي والحيوان الشريطي المتشابك", 36,
          fill=(240, 230, 200))
    img.save(path)
    assert arms == 3, arms
    assert img.getpixel((cx, cy)) == GOLD
    assert img.getpixel((600, 648)) == (34, 139, 90)
    return arms


def fig3_gold_purple(path):
    """Gold letters on a purple ground (Codex Argenteus manner):
    gold border, gold initial, silver that has tarnished dark."""
    img, d = new_canvas(PURPLE)
    d.rectangle([70, 60, 1130, 760], outline=GOLD, width=8)
    d.rectangle([95, 85, 1105, 735], outline=GOLD_LIGHT, width=3)
    f = lat_font(430)
    d.text((600, 390), "B", font=f, fill=GOLD, anchor="mm",
           stroke_width=3, stroke_fill=GOLD_LIGHT)
    f2 = lat_font(64)
    d.text((600, 690), "AUREA  LITTERA", font=f2, fill=GOLD_LIGHT,
           anchor="mm")
    # Tarnished silver line: silver letters turn black on purple.
    d.rectangle([180, 120, 1020, 150], fill=(40, 40, 48))
    label(d, 600, 810, "حروف ذهبية على رق أرجواني", 36,
          fill=(240, 230, 200))
    img.save(path)
    assert img.getpixel((600, 390)) == GOLD
    assert img.getpixel((600, 130)) == (40, 40, 48)
    assert img.getpixel((70, 60)) == GOLD
    return True


def leaf(d, cx, cy, length, angle_deg, fill):
    ang = math.radians(angle_deg)
    dx, dy = math.cos(ang), math.sin(ang)
    px, py = -dy, dx
    tip = (cx + dx * length, cy + dy * length)
    base = (cx - dx * length * 0.35, cy - dy * length * 0.35)
    left = (cx + px * length * 0.30, cy + py * length * 0.30)
    right = (cx - px * length * 0.30, cy - py * length * 0.30)
    d.polygon([base, left, tip, right], fill=fill)


def fig4_bracket(path):
    """The initial letter grows a tail that becomes a bracket border
    running down the side and across top and bottom of the page."""
    img, d = new_canvas(PARCHMENT)
    # Faint text block: the lines the border must frame.
    for i, y in enumerate(range(300, 720, 46)):
        d.rectangle([330, y, 1050, y + 16], fill=(120, 105, 80))
    # Bracket border: top band, side band, bottom band.
    d.rectangle([90, 90, 1110, 130], fill=GOLD)
    d.rectangle([90, 90, 130, 810], fill=GOLD)
    d.rectangle([90, 770, 1110, 810], fill=GOLD)
    leaves = 0
    for y in range(170, 740, 64):
        leaf(d, 110, y, 42, -35, GREEN)
        leaf(d, 110, y + 32, 42, 35, (90, 150, 60))
        leaves += 2
    for x in range(200, 1080, 72):
        leaf(d, x, 110, 34, 55, GREEN)
        leaf(d, x + 36, 790, 34, -55, (90, 150, 60))
        leaves += 2
    # The great initial at the angle of the bracket.
    f = lat_font(260)
    d.text((215, 215), "B", font=f, fill=GOLD, anchor="mm",
           stroke_width=4, stroke_fill=RED)
    label(d, 600, 835, "الحرف الأول يمتد ذيله فيصير إطارًا معقوفًا", 34)
    img.save(path)
    assert leaves >= 40, leaves
    assert img.getpixel((600, 95)) == GOLD
    assert img.getpixel((630, 805)) == GOLD
    assert img.getpixel((600, 350)) == (120, 105, 80)
    return leaves


def mix(c1, c2, t):
    return tuple(round(a + (b - a) * t) for a, b in zip(c1, c2))


def fig5_palette(path):
    """The medieval palette: each colour with its lowering and
    heightening partners (Mappa Clavicula system), and the
    antagonisms orpiment must never touch."""
    img, d = new_canvas((250, 244, 230))
    colours = [
        ("اللازورد", AZURE, (25, 25, 35)),
        ("القرمزي", VERMILION, (90, 20, 20)),
        ("الفوليوم", (122, 40, 110), (60, 20, 60)),
        ("الرهج", (216, 164, 32), (120, 90, 20)),
        ("الأخضر", GREEN, (20, 60, 25)),
        ("النيلة", (38, 48, 120), (20, 20, 60)),
    ]
    x0, y0 = 80, 130
    cw, ch, gap = 330, 140, 12
    drawn = 0
    for i, (name, base, dark) in enumerate(colours):
        col = i % 3
        row = i // 3
        x = x0 + col * (cw + gap)
        y = y0 + row * (ch + 90)
        # Base swatch, lowered (toward brown/black), heightened (toward white).
        d.rectangle([x, y, x + 100, y + 130], fill=base, outline=BLACK, width=2)
        d.rectangle([x + 110, y, x + 210, y + 130],
                    fill=mix(base, dark, 0.55), outline=BLACK, width=2)
        d.rectangle([x + 220, y, x + 320, y + 130],
                    fill=mix(base, (255, 255, 255), 0.55), outline=BLACK,
                    width=2)
        label(d, x + 165, y + 138, name, 30)
        drawn += 1
    # Antagonism warning bar.
    d.rectangle([80, 620, 1120, 690], fill=(140, 30, 30))
    label(d, 600, 626, "الرهج لا يجاور الأرجواني ولا الأخضر ولا الرصاص", 32,
          fill=(255, 240, 220))
    label(d, 600, 730, "كل ثلاثية من اليسار: أساس اللون ثم مخفَّضه ثم مرفَّعه", 30)
    label(d, 600, 40, "لوحة الألوان: خفض ورفع كل لون", 38)
    img.save(path)
    assert drawn == 6, drawn
    assert img.getpixel((130, 155)) == AZURE
    assert img.getpixel((600, 655)) == (140, 30, 30)
    return drawn


def fig6_capitals(path):
    """Roman capitals: every letter in a square, I and J in a half
    square, M and N wider, half-square gaps, small letters half size."""
    img, d = new_canvas(PARCHMENT)
    sq = 170
    x0, y0 = 120, 170
    letters = ["A", "B", "M", "N"]
    f = lat_font(130)
    cells = []
    for i, ch in enumerate(letters):
        x = x0 + i * (sq + 85)
        d.rectangle([x, y0, x + sq, y0 + sq], outline=BLACK, width=3)
        d.text((x + sq / 2, y0 + sq / 2 + 8), ch, font=f, fill=BLACK,
               anchor="mm")
        cells.append((x, y0, sq))
        if i < 3:
            # Half-square gap between capitals in one word.
            gx = x + sq + 10
            d.line([(gx, y0 + sq + 18), (gx + 65, y0 + sq + 18)],
                   fill=RED, width=5)
            d.text((gx + 32, y0 + sq + 55), "1/2", font=lat_font(26),
                   fill=RED, anchor="mm")
    # M and N cells are wider in the book; mark the extra third.
    d.rectangle([x0 + 2 * (sq + 85), y0, x0 + 2 * (sq + 85) + sq + 57,
                 y0 + sq], outline=RED, width=3)
    # Small letters, half the capitals' height, with ascenders equal.
    f_small = lat_font(65)
    d.text((200, 520), "a b d h k l", font=f_small, fill=BLACK)
    d.text((200, 600), "p q y", font=f_small, fill=BLACK)
    # The letter s: two circles at a tangent.
    d.ellipse([700, 500, 790, 590], outline=BLACK, width=4)
    d.ellipse([700, 590, 790, 680], outline=BLACK, width=4)
    label(d, 700, 700, "حرف السين: دائرتان متماستان", 30)
    label(d, 600, 60, "الحروف الرومانية الكبيرة في مربعات", 38)
    label(d, 600, 800, "بين الحروف نصف مربع، وفي أول الكلمة مربع كامل", 32)
    img.save(path)
    for (x, y, s) in cells:
        assert s == sq and s > 0
    assert img.getpixel((x0 + 5, y0 + 5)) == PARCHMENT
    assert len(cells) == 4
    return cells


def main():
    results = {}
    results["fig1"] = fig1_interlace(os.path.join(HERE, "tymms-fig1-interlace.png"))
    results["fig2"] = fig2_spiral(os.path.join(HERE, "tymms-fig2-spiral.png"))
    results["fig3"] = fig3_gold_purple(os.path.join(HERE, "tymms-fig3-gold-purple.png"))
    results["fig4"] = fig4_bracket(os.path.join(HERE, "tymms-fig4-bracket.png"))
    results["fig5"] = fig5_palette(os.path.join(HERE, "tymms-fig5-palette.png"))
    results["fig6"] = fig6_capitals(os.path.join(HERE, "tymms-fig6-capitals.png"))
    for name in ["tymms-fig1-interlace.png", "tymms-fig2-spiral.png",
                 "tymms-fig3-gold-purple.png", "tymms-fig4-bracket.png",
                 "tymms-fig5-palette.png", "tymms-fig6-capitals.png"]:
        p = os.path.join(HERE, name)
        with open(p, "rb") as fh:
            data = fh.read()
        assert len(data) > 8000, (name, len(data))
        im = Image.open(p)
        assert im.size == (1200, 900), (name, im.size)
        print("%s %d bytes %s sha256=%s" % (
            name, len(data), im.size,
            hashlib.sha256(data).hexdigest()[:16]))
    print("OK 6 figures")
    return results


if __name__ == "__main__":
    main()
