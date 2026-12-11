#!/usr/bin/env python3
"""Fundamentals of Character Design — visual demo (Pillow 10.2.0).

Encodes the rules of Randy Bishop, Sweeney Boo, Meybis Ruiz Cruz & Luis Gadea,
"Fundamentals of Character Design" (3dtotal Publishing, 2020), Scribd doc 669311763,
as read visually from the book's page thumbnails (see lesson HONESTY NOTES).

Six panels (1800x1200):
 1. Shape language — circle / triangle / square dominant figures.
 2. Value first, then colour — same figure as a value layer, then coloured.
 3. Straight vs curved + symmetry vs asymmetry (stiff vs alive pose).
 4. Silhouette & negative space — small slim hero vs big imposing villain.
 5. Scale — props tell the size (leaf vs thimble + needle).
 6. Tangents — overlapping shapes that touch and confuse (X) vs clear gap (OK).

Run:  python3 fundamentals_of_character_design.py
Out:   fundamentals_of_character_design.png  (1800x1200)
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "fundamentals_of_character_design.png")

W, H = 1800, 1200
PW, PH = 600, 600  # panel size
INK = (30, 30, 34)
PINK = (232, 120, 140)
PINK_LT = (245, 180, 190)
BLUE = (70, 110, 180)
BLUE_DK = (30, 60, 120)
BLUE_LT = (150, 190, 230)
RED = (200, 50, 50)
GREEN = (90, 160, 90)
GREY = (120, 120, 120)
GREY_DK = (40, 40, 40)
GREY_LT = (235, 235, 235)
GOLD = (220, 160, 40)


def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    path = "/usr/share/fonts/truetype/dejavu/" + name
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


F_TITLE = font(30, bold=True)
F_SUB = font(20, bold=True)
F_TXT = font(19)
F_SMALL = font(17)
F_MARK = font(44, bold=True)


def panel_base(draw, col, row, title):
    x0, y0 = col * PW, row * PH
    draw.rectangle([x0, y0, x0 + PW - 1, y0 + PH - 1], outline=(200, 200, 200), width=2)
    draw.rectangle([x0, y0, x0 + PW - 1, y0 + 54], fill=(245, 240, 235))
    draw.text((x0 + 16, y0 + 12), title, font=F_TITLE, fill=INK)
    return x0, y0


def stick_figure(draw, cx, top, scale, torso_poly, head_r, leg_spread, arm_pose,
                 colour, lw=5):
    """A simple figure: head circle + polygon torso + stick limbs."""
    head_cy = top + head_r
    draw.ellipse([cx - head_r, head_cy - head_r, cx + head_r, head_cy + head_r],
                 fill=colour)
    pts = [(cx + dx * scale, top + 2 * head_r + dy * scale) for dx, dy in torso_poly]
    draw.polygon(pts, fill=colour)
    shoulder_y = top + 2 * head_r + 12 * scale
    hip_y = top + 2 * head_r + 78 * scale
    # arms
    for sx, ex, ey in arm_pose:
        draw.line([cx + sx * scale, shoulder_y, cx + ex * scale, ey * scale + shoulder_y],
                  fill=INK, width=lw)
    # legs
    for s in (-1, 1):
        draw.line([cx, hip_y, cx + s * leg_spread * scale, hip_y + 62 * scale],
                  fill=INK, width=lw)


# ---------------------------------------------------------------- panel 1: shape language
def p1_shape_language(draw):
    x0, y0 = panel_base(draw, 0, 0, "1  SHAPE LANGUAGE")
    cy = y0 + 150
    # circle figure: round torso + round head
    stick_figure(draw, x0 + 100, cy, 1.0,
                 [(-34, 0), (34, 0), (30, 78), (-30, 78)], 26, 22,
                 [(-30, -42, 60), (30, 44, 62)], PINK)
    draw.text((x0 + 52, y0 + 420), "CIRCLE", font=F_SUB, fill=INK)
    draw.text((x0 + 30, y0 + 450), "friendly, safe,\ninnocent", font=F_SMALL, fill=INK)
    # triangle figure: inverted-triangle torso
    stick_figure(draw, x0 + 300, cy, 1.0,
                 [(-46, 0), (46, 0), (6, 78), (-6, 78)], 22, 26,
                 [(-40, -52, 58), (40, 54, 58)], PINK)
    draw.text((x0 + 248, y0 + 420), "TRIANGLE", font=F_SUB, fill=INK)
    draw.text((x0 + 232, y0 + 450), "danger, energy,\nstrength", font=F_SMALL, fill=INK)
    # square figure: blocky torso + square-ish head
    stick_figure(draw, x0 + 500, cy, 1.0,
                 [(-36, 0), (36, 0), (36, 78), (-36, 78)], 24, 18,
                 [(-34, -46, 58), (34, 48, 58)], PINK)
    draw.rectangle([x0 + 500 - 24, cy, x0 + 500 + 24, cy + 48], fill=PINK)
    draw.text((x0 + 452, y0 + 420), "SQUARE", font=F_SUB, fill=INK)
    draw.text((x0 + 436, y0 + 450), "sturdy, stubborn,\ngrounded", font=F_SMALL, fill=INK)
    draw.text((x0 + 20, y0 + 530), "Stretch, push & mix the shapes — never one size.",
              font=F_SMALL, fill=(120, 80, 80))


# ------------------------------------------------- panel 2: value first, then colour
def p2_value_colour(draw, img):
    x0, y0 = panel_base(draw, 1, 0, "2  VALUE FIRST, THEN COLOUR")
    # --- value layer (left) ---
    vx = x0 + 60
    draw.text((vx, y0 + 70), "value layer", font=F_SUB, fill=INK)
    # body mid-grey, face near-white, prop near-black (highest contrast = focus)
    draw.ellipse([vx + 60, y0 + 120, vx + 120, y0 + 180], fill=(245, 245, 245),
                 outline=INK, width=2)
    draw.rounded_rectangle([vx + 55, y0 + 185, vx + 125, y0 + 300], radius=18,
                           fill=GREY)
    draw.line([vx + 90, y0 + 300, vx + 70, y0 + 390], fill=INK, width=6)
    draw.line([vx + 90, y0 + 300, vx + 110, y0 + 390], fill=INK, width=6)
    draw.rectangle([vx + 120, y0 + 215, vx + 215, y0 + 250], fill=GREY_DK)  # prop
    draw.text((vx + 10, y0 + 420), "face + prop = highest\ncontrast = the focus",
              font=F_SMALL, fill=INK)
    # --- colour layer (right) ---
    cx = x0 + 330
    draw.text((cx, y0 + 70), "then colour", font=F_SUB, fill=INK)
    draw.ellipse([cx + 60, y0 + 120, cx + 120, y0 + 180], fill=(255, 225, 200),
                 outline=INK, width=2)
    draw.rounded_rectangle([cx + 55, y0 + 185, cx + 125, y0 + 300], radius=18,
                           fill=BLUE)
    draw.line([cx + 90, y0 + 300, cx + 70, y0 + 390], fill=INK, width=6)
    draw.line([cx + 90, y0 + 300, cx + 110, y0 + 390], fill=INK, width=6)
    draw.rectangle([cx + 120, y0 + 215, cx + 215, y0 + 250], fill=(230, 90, 40))
    draw.text((cx + 10, y0 + 420), "one calm family +\none saturated accent",
              font=F_SMALL, fill=INK)
    draw.text((x0 + 20, y0 + 530), "Black-and-white first: the eye goes to contrast.",
              font=F_SMALL, fill=(120, 80, 80))


# ------------------------------------------- panel 3: straight/curved, symmetry
def p3_straight_curved(draw):
    x0, y0 = panel_base(draw, 2, 0, "3  STRAIGHT vs CURVED")
    # --- stiff figure (left): straight spine, parallel shoulders/hips ---
    sx = x0 + 110
    draw.line([sx, y0 + 130, sx, y0 + 330], fill=INK, width=6)          # spine
    draw.line([sx - 55, y0 + 170, sx + 55, y0 + 170], fill=INK, width=6)  # shoulders
    draw.line([sx - 50, y0 + 330, sx + 50, y0 + 330], fill=INK, width=6)  # hips
    draw.ellipse([sx - 28, y0 + 84, sx + 28, y0 + 140], outline=INK, width=4)
    draw.line([sx - 55, y0 + 170, sx - 80, y0 + 260], fill=INK, width=5)
    draw.line([sx + 55, y0 + 170, sx + 80, y0 + 260], fill=INK, width=5)
    draw.line([sx - 50, y0 + 330, sx - 55, y0 + 430], fill=INK, width=5)
    draw.line([sx + 50, y0 + 330, sx + 55, y0 + 430], fill=INK, width=5)
    draw.text((sx - 14, y0 + 450), "X", font=F_MARK, fill=RED)
    draw.text((sx - 60, y0 + 510), "stiff: parallel axes", font=F_SMALL, fill=INK)
    # --- alive figure (right): curved line of action, tilted axes ---
    ax = x0 + 420
    pts = [(ax - 30, y0 + 130), (ax + 10, y0 + 200), (ax + 25, y0 + 280), (ax - 15, y0 + 340)]
    draw.line(pts, fill=RED, width=5)  # line of action
    draw.ellipse([ax - 58, y0 + 84, ax - 2, y0 + 140], outline=INK, width=4)
    draw.line([ax - 45, y0 + 165, ax + 45, y0 + 195], fill=INK, width=6)  # shoulders tilted
    draw.line([ax - 40, y0 + 320, ax + 50, y0 + 300], fill=INK, width=6)  # hips tilted opposite
    draw.line([ax - 45, y0 + 165, ax - 90, y0 + 240], fill=INK, width=5)
    draw.line([ax + 45, y0 + 195, ax + 85, y0 + 150], fill=INK, width=5)
    draw.line([ax - 40, y0 + 320, ax - 70, y0 + 430], fill=INK, width=5)
    draw.line([ax + 50, y0 + 300, ax + 80, y0 + 425], fill=INK, width=5)
    draw.text((ax - 14, y0 + 450), "\u2713", font=F_MARK, fill=GREEN)
    draw.text((ax - 75, y0 + 510), "alive: tilted axes", font=F_SMALL, fill=INK)
    draw.text((x0 + 20, y0 + 560), "Curves slow the eye; straights speed it.",
              font=F_SMALL, fill=(120, 80, 80))


# --------------------------------- panel 4: silhouette & negative space
def p4_silhouette(draw):
    x0, y0 = panel_base(draw, 0, 1, "4  SILHOUETTE + NEGATIVE SPACE")
    # small slim hero (left)
    hx = x0 + 130
    draw.ellipse([hx - 26, y0 + 150, hx + 26, y0 + 202], fill=INK)
    draw.polygon([(hx - 30, y0 + 210), (hx + 30, y0 + 210), (hx + 18, y0 + 300),
                  (hx - 18, y0 + 300)], fill=INK)
    draw.line([hx - 28, y0 + 225, hx - 62, y0 + 290], fill=INK, width=12)
    draw.line([hx + 28, y0 + 225, hx + 62, y0 + 290], fill=INK, width=12)
    draw.line([hx - 14, y0 + 300, hx - 22, y0 + 400], fill=INK, width=12)
    draw.line([hx + 14, y0 + 300, hx + 22, y0 + 400], fill=INK, width=12)
    # negative-space gap between arm and torso, outlined
    draw.polygon([(hx - 30, y0 + 230), (hx - 58, y0 + 285), (hx - 30, y0 + 295)],
                 outline=RED, width=3)
    draw.text((hx - 70, y0 + 430), "HERO: small, slim", font=F_SUB, fill=INK)
    # big imposing villain (right)
    vx = x0 + 430
    draw.ellipse([vx - 40, y0 + 120, vx + 40, y0 + 200], fill=INK)
    draw.polygon([(vx - 75, y0 + 210), (vx + 75, y0 + 210), (vx + 55, y0 + 320),
                  (vx - 55, y0 + 320)], fill=INK)
    draw.line([vx - 70, y0 + 230, vx - 120, y0 + 310], fill=INK, width=18)
    draw.line([vx + 70, y0 + 230, vx + 120, y0 + 310], fill=INK, width=18)
    draw.line([vx - 40, y0 + 320, vx - 50, y0 + 410], fill=INK, width=18)
    draw.line([vx + 40, y0 + 320, vx + 50, y0 + 410], fill=INK, width=18)
    draw.text((vx - 90, y0 + 430), "VILLAIN: big, imposing", font=F_SUB, fill=INK)
    draw.text((x0 + 20, y0 + 500),
              "If it reads in solid black, the design works.",
              font=F_SMALL, fill=(120, 80, 80))
    return (hx, vx, y0)


# ---------------------------------------------------------- panel 5: scale
def p5_scale(draw):
    x0, y0 = panel_base(draw, 1, 1, "5  SCALE: PROPS TELL THE SIZE")
    # small frog-like character on a leaf
    lx = x0 + 150
    draw.ellipse([lx - 130, y0 + 330, lx + 130, y0 + 395], fill=(90, 170, 90))
    draw.line([lx - 130, y0 + 362, lx + 130, y0 + 362], fill=(60, 130, 60), width=3)
    draw.ellipse([lx - 45, y0 + 250, lx + 45, y0 + 340], fill=(150, 90, 180))
    draw.ellipse([lx - 38, y0 + 225, lx - 8, y0 + 255], fill=(255, 255, 255),
                 outline=INK, width=2)
    draw.ellipse([lx + 8, y0 + 225, lx + 38, y0 + 255], fill=(255, 255, 255),
                 outline=INK, width=2)
    draw.ellipse([lx - 30, y0 + 232, lx - 16, y0 + 246], fill=INK)
    draw.ellipse([lx + 16, y0 + 232, lx + 30, y0 + 246], fill=INK)
    draw.text((lx - 80, y0 + 430), "small: sits on a leaf", font=F_SMALL, fill=INK)
    # same-size figure next to a giant thimble + needle = she is tiny
    tx = x0 + 430
    draw.polygon([(tx - 55, y0 + 400), (tx + 55, y0 + 400), (tx + 35, y0 + 240),
                  (tx - 35, y0 + 240)], fill=GREY)
    draw.ellipse([tx - 35, y0 + 225, tx + 35, y0 + 245], fill=GREY_DK)
    draw.line([tx + 90, y0 + 150, tx + 150, y0 + 400], fill=INK, width=4)  # needle
    draw.ellipse([tx + 138, y0 + 138, tx + 162, y0 + 162], outline=INK, width=3)
    # tiny scavenger figure
    fx = tx - 130
    draw.ellipse([fx - 16, y0 + 300, fx + 16, y0 + 332], fill=PINK)
    draw.polygon([(fx - 20, y0 + 336), (fx + 20, y0 + 336), (fx + 14, y0 + 380),
                  (fx - 14, y0 + 380)], fill=PINK)
    draw.line([fx - 10, y0 + 380, fx - 14, y0 + 400], fill=INK, width=4)
    draw.line([fx + 10, y0 + 380, fx + 14, y0 + 400], fill=INK, width=4)
    draw.text((tx - 120, y0 + 430), "tiny: thimble is a house", font=F_SMALL, fill=INK)
    draw.text((x0 + 20, y0 + 500), "No scale cue = the viewer guesses the size.",
              font=F_SMALL, fill=(120, 80, 80))


# -------------------------------------------------------- panel 6: tangents
def p6_tangents(draw):
    x0, y0 = panel_base(draw, 2, 1, "6  TANGENTS: MIND THE TOUCH")
    # --- bad: prop tip touches the other figure's outline ---
    bx = x0 + 130
    draw.ellipse([bx - 30, y0 + 150, bx + 30, y0 + 210], outline=INK, width=4)
    draw.line([bx, y0 + 210, bx, y0 + 320], fill=INK, width=5)
    draw.line([bx, y0 + 320, bx - 25, y0 + 410], fill=INK, width=5)
    draw.line([bx, y0 + 320, bx + 25, y0 + 410], fill=INK, width=5)
    draw.line([bx, y0 + 240, bx + 120, y0 + 210], fill=INK, width=5)  # prop
    cx2 = x0 + 300
    draw.ellipse([cx2 - 30, y0 + 150, cx2 + 30, y0 + 210], outline=INK, width=4)
    draw.line([cx2, y0 + 210, cx2, y0 + 320], fill=INK, width=5)
    draw.line([cx2, y0 + 320, cx2 - 25, y0 + 410], fill=INK, width=5)
    draw.line([cx2, y0 + 320, cx2 + 25, y0 + 410], fill=INK, width=5)
    # the prop tip lands exactly on the second head's outline -> tangent
    draw.ellipse([bx + 100, y0 + 190, bx + 140, y0 + 230], outline=RED, width=3)
    draw.text((bx - 8, y0 + 440), "X", font=F_MARK, fill=RED)
    draw.text((bx - 55, y0 + 500), "prop touches outline:\ndepth misreads", font=F_SMALL,
              fill=INK)
    # --- good: same figures, clear gap ---
    gx = x0 + 470
    draw.ellipse([gx - 26, y0 + 150, gx + 26, y0 + 202], outline=INK, width=4)
    draw.line([gx, y0 + 202, gx, y0 + 300], fill=INK, width=5)
    draw.line([gx, y0 + 300, gx - 22, y0 + 390], fill=INK, width=5)
    draw.line([gx, y0 + 300, gx + 22, y0 + 390], fill=INK, width=5)
    draw.line([gx, y0 + 230, gx + 70, y0 + 205], fill=INK, width=5)  # shorter prop
    draw.text((gx - 8, y0 + 440), "\u2713", font=F_MARK, fill=GREEN)
    draw.text((gx - 60, y0 + 500), "clear gap:\ndepth reads", font=F_SMALL, fill=INK)
    draw.text((x0 + 20, y0 + 560), "Check the silhouette: touching lines confuse.",
              font=F_SMALL, fill=(120, 80, 80))


def main():
    img = Image.new("RGB", (W, H), (255, 255, 255))
    draw = ImageDraw.Draw(img)
    p1_shape_language(draw)
    p2_value_colour(draw, img)
    p3_straight_curved(draw)
    hero_villain = p4_silhouette(draw)
    p5_scale(draw)
    p6_tangents(draw)
    img.save(OUT)

    # ---- self-checks ----
    assert img.size == (W, H), img.size
    px = img.load()
    # panel 4: villain silhouette must contain far more black pixels than hero
    hx, vx, y0 = hero_villain
    hero_black = sum(1 for x in range(hx - 130, hx + 130)
                     for y in range(y0 + 100, y0 + 420) if px[x, y] == (30, 30, 34))
    vil_black = sum(1 for x in range(vx - 140, vx + 140)
                    for y in range(y0 + 100, y0 + 420) if px[x, y] == (30, 30, 34))
    assert vil_black > hero_black * 1.5, (hero_black, vil_black)
    # panel 2: value layer must contain both near-white and near-black pixels
    vals = [px[x, y] for x in range(660, 900) for y in range(120 + 600, 400 + 600)]
    # (panel 2 is row 0; coordinates are absolute, so re-scan its region directly)
    vals = [px[x, y] for x in range(660, 900) for y in range(120, 400)]
    assert any(sum(v) > 700 for v in vals), "no near-white in value layer"
    assert any(sum(v) < 150 for v in vals), "no near-black in value layer"
    print("hero black px:", hero_black, "| villain black px:", vil_black)
    print("saved:", OUT, img.size)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
