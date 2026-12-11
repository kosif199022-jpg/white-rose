#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Loomis figure-construction demo (Figure Drawing for All It's Worth, 1943).
Rebuilt in our own code from Loomis's method: 8-head ideal proportion,
mannikin frame with moving pivots, tipped line of balance, head ball+plane,
and simple lighting on a sphere. Pillow 10.2.0. Run: python3 loomis_figure.py
Outputs: loomis_figure_proportion.png, loomis_figure_balance.png,
          loomis_head.png, loomis_sphere_light.png, loomis_figure_studio.png
"""
import math
from PIL import Image, ImageDraw, ImageFont

INK = (30, 30, 34)
RED = (178, 34, 34)
BLUE = (30, 90, 160)
GOLD = (176, 141, 60)
LIGHT = (245, 242, 235)
GREY = (150, 150, 150)


def font(size=16):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()


def head_unit_grid(draw, x0, y0, head, width, label="8 heads"):
    """Draw the 8 head-unit divisions, return list of y for each head line."""
    ys = [y0 + i * head for i in range(9)]
    for i, y in enumerate(ys):
        draw.line([(x0, y), (x0 + width, y)], fill=GREY, width=1)
        draw.text((x0 + width + 6, y - 8), f"{i}", fill=GREY, font=font(13))
    draw.text((x0, y0 - 22), label, fill=INK, font=font(15))
    return ys


def draw_mannequin(draw, cx, top, head, female=False, lean=0.0):
    """Loomis mannequin: egg thorax, pelvis wedge, joint circles, curved limbs.
    lean: sideways shift (px) of the head vs the feet -> weight on one foot."""
    # landmarks in head units below top of head (male ideal, Loomis pp.26-27)
    y = lambda u: top + u * head
    shoulder_y = y(1 + 1 / 6)          # shoulders ~1/6 head below chin
    nipple_y = y(2.0)
    navel_y = y(3.0)
    crotch_y = y(4.0)                  # middle of the figure
    knee_y = y(6.0)
    ankle_y = y(7.75)
    foot_y = y(8.0)
    head_r = head / 2
    # head (ball) with slight lean
    hx = cx + lean
    draw.ellipse([hx - head_r * 0.8, top, hx + head_r * 0.8, top + head],
                 outline=INK, width=3)
    # neck
    draw.line([(hx - head * 0.18, top + head * 0.95),
               (hx - head * 0.18, shoulder_y)], fill=INK, width=3)
    draw.line([(hx + head * 0.18, top + head * 0.95),
               (hx + head * 0.18, shoulder_y)], fill=INK, width=3)
    # thorax: egg shape (Loomis: chest is egg-shaped, hollow)
    chest_w = head * (1.05 if female else 1.15)
    chest_top = shoulder_y
    chest_bot = y(2.9)
    draw.ellipse([cx - chest_w, chest_top, cx + chest_w, chest_bot],
                 outline=INK, width=3)
    # pelvis wedge: wider & deeper for female, narrower for male
    pel_w = head * (1.05 if female else 0.85)
    pel_top = y(3.1)
    pel_bot = y(4.0)
    draw.polygon([(cx - pel_w, pel_top), (cx + pel_w, pel_top),
                  (cx + pel_w * 0.8, pel_bot), (cx - pel_w * 0.8, pel_bot)],
                 outline=INK, width=3)
    # spine line connecting chest and pelvis
    draw.line([(cx, chest_bot), (cx, pel_top)], fill=INK, width=2)
    # arms: shoulder -> elbow (navel level) -> wrist (just below crotch)
    # never straight: slight outward curve via two segments
    for side in (-1, 1):
        shx = cx + side * chest_w * 0.95
        elx = cx + side * chest_w * 1.05
        wrx = cx + side * chest_w * 0.85
        draw.line([(shx, shoulder_y), (elx, navel_y)], fill=INK, width=3)
        draw.line([(elx, navel_y), (wrx, crotch_y + head * 0.15)], fill=INK, width=3)
        for px, py in ((shx, shoulder_y), (elx, navel_y), (wrx, crotch_y + head * 0.15)):
            draw.ellipse([px - 5, py - 5, px + 5, py + 5], outline=RED, width=2)
    # legs: hip -> knee -> ankle, with knee bulge; weight leg straight-ish,
    # relaxed leg slightly bent (Loomis: hip/knee drop on relaxed side)
    for side in (-1, 1):
        hipx = cx + side * pel_w * 0.55
        kxx = cx + side * pel_w * 0.45
        anx = cx + side * pel_w * 0.35
        draw.line([(hipx, crotch_y), (kxx, knee_y)], fill=INK, width=3)
        draw.line([(kxx, knee_y), (anx, ankle_y)], fill=INK, width=3)
        draw.line([(anx, ankle_y), (anx + side * head * 0.25, foot_y)],
                  fill=INK, width=3)
        for px, py in ((hipx, crotch_y), (kxx, knee_y), (anx, ankle_y)):
            draw.ellipse([px - 5, py - 5, px + 5, py + 5], outline=RED, width=2)
    # balance line: plumb from pit of neck through the supporting foot
    draw.line([(hx, top + head), (hx, foot_y)], fill=BLUE, width=1)
    return dict(shoulder=shoulder_y, nipple=nipple_y, navel=navel_y,
                crotch=crotch_y, knee=knee_y, ankle=ankle_y)


def plate_proportion(path):
    W, H = 900, 1000
    img = Image.new("RGB", (W, H), LIGHT)
    d = ImageDraw.Draw(img)
    head = 105
    top = 70
    # male, left; female, right
    for cx, female, title in ((230, False, "Male ideal — 8 heads"),
                              (640, True, "Female ideal — 8 heads")):
        ys = head_unit_grid(d, cx - 150, top, head, 300)
        lm = draw_mannequin(d, cx, top, head, female=female)
        d.text((cx - 150, top + 8 * head + 14), title, fill=INK, font=font(16))
    # landmark notes
    notes = ["chin 1", "shoulders 1+1/6", "nipples 2", "navel 3",
             "crotch 4 = middle", "knees 6", "ankles 7 3/4"]
    for i, n in enumerate(notes):
        d.text((20, top + i * 34), n, fill=BLUE, font=font(14))
    img.save(path)
    return path


def plate_balance(path):
    """Tipped line of balance: pole analogy. Faster movement = greater slant."""
    W, H = 900, 700
    img = Image.new("RGB", (W, H), LIGHT)
    d = ImageDraw.Draw(img)
    head = 62
    top = 90
    ground = top + 8 * head
    d.line([(40, ground), (W - 40, ground)], fill=INK, width=3)
    d.text((40, ground + 12), "ground plane", fill=INK, font=font(15))
    for i, (cx, slant, label) in enumerate(
            ((200, 0, "standing: line vertical"),
             (450, 10, "walking: slight tip"),
             (700, 26, "running: strong tip"))):
        # tipped line of balance from head to supporting foot
        lean = slant
        d.line([(cx + lean, top), (cx - lean * 0.4, ground)], fill=RED, width=2)
        draw_mannequin(d, cx, top, head, female=False, lean=lean)
        d.text((cx - 90, 40), label, fill=RED, font=font(15))
        # pushing foot must stay BEHIND the line of balance
        d.text((cx - 90, ground - 60), "push foot behind line",
               fill=BLUE, font=font(13))
    img.save(path)
    return path


def plate_head(path):
    """Loomis head: ball flattened at sides + facial plane in thirds.
    A = ear line, B = middle line, C = brow line."""
    W, H = 700, 560
    img = Image.new("RGB", (W, H), LIGHT)
    d = ImageDraw.Draw(img)
    cx, cy, r = 350, 250, 150
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=3)
    # facial plane: front of the ball, divided into three equal parts
    fx0, fx1 = cx - r * 0.62, cx + r * 0.62
    fy0, fy1 = cy - r * 0.55, cy + r * 0.95
    d.rectangle([fx0, fy0, fx1, fy1], outline=INK, width=3)
    third = (fy1 - fy0) / 3
    for i, name in enumerate(("A ear line", "B middle line", "C brow line")):
        y = fy0 + i * third
        d.line([(fx0 - 30, y), (fx1 + 30, y)], fill=RED, width=2)
        d.text((fx1 + 40, y - 9), name, fill=RED, font=font(15))
    # jaw: ball + plane -> chin
    d.arc([cx - r * 0.8, cy + r * 0.2, cx + r * 0.8, cy + r * 1.25],
          start=10, end=170, fill=INK, width=3)
    d.text((40, 30), "Head = ball + facial plane in thirds", fill=INK, font=font(17))
    d.text((40, 500), "Eyes on B line, one eye-width apart; ear on A line.",
           fill=BLUE, font=font(15))
    img.save(path)
    return path


def plate_sphere(path):
    """Simple lighting on a sphere: highlight (noon) -> halftone (twilight)
    -> shadow (night) -> reflected light (moonlight); cast shadow = eclipse.
    Value at each point follows the angle between the surface normal and
    the light direction (single source, upper left)."""
    W, H = 700, 560
    img = Image.new("RGB", (W, H), LIGHT)
    cx, cy, r = 300, 250, 170
    # light direction: from upper left, normalized
    lx, ly = -0.55, -0.83
    ln = math.hypot(lx, ly)
    lx, ly = lx / ln, ly / ln
    bands = [(255, 250, 240),   # A highlight — noon
             (226, 216, 200),   # B halftone — twilight
             (176, 166, 152),   # B+ last light
             (112, 107, 101),   # C shadow — night
             (142, 137, 130)]   # D reflected — moonlight (never as light as light)
    px = img.load()
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            dx, dy = (x - cx) / r, (y - cy) / r
            if dx * dx + dy * dy > 1.0:
                continue
            # cosine of angle between surface normal and direction TOWARD light
            t = dx * lx + dy * ly  # +1 facing the light, -1 away
            if t > 0.75:
                c = bands[0]
            elif t > 0.35:
                c = bands[1]
            elif t > 0.0:
                c = bands[2]
            elif t > -0.55:
                c = bands[3]
            else:
                c = bands[4]  # far rim picks up reflected light
            px[x, y] = c
    d = ImageDraw.Draw(img)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=3)
    # cast shadow (darkest) on the ground
    d.ellipse([cx - r * 0.5, cy + r + 18, cx + r * 1.15, cy + r + 52],
              fill=(60, 58, 55))
    d.text((cx - r * 0.5, cy + r + 60), "cast shadow — eclipse (darkest)",
           fill=INK, font=font(14))
    for i, name in enumerate(("A highlight — noon", "B halftone — twilight",
                              "B+ last light", "C shadow — night",
                              "D reflected — moonlight")):
        d.text((520, 90 + i * 34), name, fill=INK, font=font(14))
    d.text((40, 30), "Simple lighting: one source, four value zones",
           fill=INK, font=font(17))
    img.save(path)
    return path


def plate_studio(path):
    """Closing-chat studio rules (tail, Loomis pp.199-204):
    (a) thumbnails first — Loomis tried six poster backgrounds, went back
    to the first; test the scheme small before days of work.
    (b) halftone reproduction flattens values: whites gray down, middle
    tones flatten, darks lighten — so keep values fairly contrasting."""
    W, H = 900, 780
    img = Image.new("RGB", (W, H), LIGHT)
    d = ImageDraw.Draw(img)
    d.text((40, 24), "Studio: thumbnails first — values that survive reproduction",
           fill=INK, font=font(17))
    # --- panel (a): six poster thumbnails, different backgrounds ---
    d.text((40, 64), "Six thumbnail backgrounds for one poster — back to the first",
           fill=INK, font=font(15))
    bgs = [(178, 34, 34), (30, 90, 160), (46, 120, 70), (176, 141, 60),
           (90, 60, 120), (40, 40, 44)]
    tw, th = 118, 150
    for i, bg in enumerate(bgs):
        x0 = 40 + i * (tw + 14)
        y0 = 96
        d.rectangle([x0, y0, x0 + tw, y0 + th], fill=bg, outline=INK, width=2)
        # tiny standing figure on the thumbnail
        fcx, ftop = x0 + tw // 2, y0 + 14
        d.ellipse([fcx - 12, ftop, fcx + 12, ftop + 26], outline=(245, 242, 235), width=3)
        d.line([(fcx, ftop + 26), (fcx, ftop + 78)], fill=(245, 242, 235), width=3)
        d.line([(fcx, ftop + 78), (fcx - 16, ftop + 118)], fill=(245, 242, 235), width=3)
        d.line([(fcx, ftop + 78), (fcx + 16, ftop + 118)], fill=(245, 242, 235), width=3)
        d.line([(fcx, ftop + 40), (fcx - 20, ftop + 66)], fill=(245, 242, 235), width=3)
        d.line([(fcx, ftop + 40), (fcx + 20, ftop + 66)], fill=(245, 242, 235), width=3)
        d.text((x0 + tw // 2 - 6, y0 + th + 6), str(i + 1), fill=INK, font=font(14))
        if i == 0:
            d.rectangle([x0 - 5, y0 - 5, x0 + tw + 5, y0 + th + 5],
                        outline=RED, width=4)
            d.text((x0 - 4, y0 + th + 26), "chosen", fill=RED, font=font(14))
    d.text((40, 300), "Test the colour scheme in thumbnails before days of work.",
           fill=BLUE, font=font(14))
    # --- panel (b): halftone flattening of values ---
    d.text((40, 350), "Halftone reproduction flattens values — keep them contrasting",
           fill=INK, font=font(15))

    def reproduce(v):
        # whites gray down, darks lighten, middle tones flatten a little
        return int(round(45 + v * 0.65))

    bar_y0, bar_h, bar_x0, bar_w = 400, 60, 40, 760
    steps = 10
    for i in range(steps):
        v = int(i * 255 / (steps - 1))
        x0 = bar_x0 + i * bar_w // steps
        x1 = bar_x0 + (i + 1) * bar_w // steps
        d.rectangle([x0, bar_y0, x1, bar_y0 + bar_h], fill=(v, v, v),
                    outline=INK, width=1)
        rv = reproduce(v)
        d.rectangle([x0, bar_y0 + bar_h + 40, x1, bar_y0 + 2 * bar_h + 40],
                    fill=(rv, rv, rv), outline=INK, width=1)
    d.text((bar_x0, bar_y0 - 24), "original values (white 255 ... black 0)",
           fill=INK, font=font(14))
    d.text((bar_x0, bar_y0 + bar_h + 16), "after halftone: whites gray down, darks lighten",
           fill=INK, font=font(14))
    d.text((bar_x0, bar_y0 + 2 * bar_h + 62),
           "Newspaper = line or coarse-screen halftone; pulp = coarser screen.",
           fill=BLUE, font=font(14))
    d.text((bar_x0, bar_y0 + 2 * bar_h + 88),
           "Watercolor reproduces best: no shine, usually small, less reduction.",
           fill=BLUE, font=font(14))
    d.text((bar_x0, bar_y0 + 2 * bar_h + 114),
           "Never submit a drawing on flimsy paper.",
           fill=BLUE, font=font(14))
    img.save(path)
    return path


if __name__ == "__main__":
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    for fn in (plate_proportion, plate_balance, plate_head, plate_sphere,
               plate_studio):
        out = fn(os.path.join(here, {
            plate_proportion: "loomis_figure_proportion.png",
            plate_balance: "loomis_figure_balance.png",
            plate_head: "loomis_head.png",
            plate_sphere: "loomis_sphere_light.png",
            plate_studio: "loomis_figure_studio.png",
        }[fn]))
        print("OK", out, os.path.getsize(out), "bytes")
