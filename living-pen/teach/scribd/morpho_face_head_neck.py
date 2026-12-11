"""
Morpho — Face, Head, and Neck: construction drawing code.
Own code, inspired by Michel Lauricella, "Morpho: Face, Head, and Neck"
(Rocky Nook, 2024; original French "Morpho: Tete et cou", Eyrolles 2023).

Implements the book's face/head/neck rules as checkable geometry and
draws a construction sheet with Pillow:
  R1  face thirds (da Vinci): hairline-brow-nose-chin thirds; eyes halfway up
  R2  Loomis age ladder: eye position rises as the jaw grows (newborn -> adult)
  R3  skull = 3 elements: cranial ovoid + facial bones + mobile mandible;
      orbit frames + zygomatic arches read as upside-down glasses
  R4  profile: jaw joint halfway back, ear at nose height on the ear hole
  R5  neck = tilted cylinder, head slightly forward; neck height ~13 cm (Duval)
  R6  SCM (sternum+clavicle+mastoid) is the neck's first line; trapezius = shawl
  R7  cervical spine: atlas = nod (yes), axis = rotation (no); C7 visible
  R8  bust: shoulder width = 2 head heights; face height = hand length
  R9  facial skin muscles: draw their EFFECT — folds perpendicular to fibers
  R10 hair: mass (roundness on the skull) before texture; tufts/strands as subsets
  R11 the skull imposes its shape — bone peaks stay visible even in obesity
  R12 with age the skin hangs loose from the skull; nose/ears seem to lengthen
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1500, 2100
BG = (253, 248, 239)
INK = (44, 62, 80)
RED = (192, 57, 43)
GOLD = (176, 141, 60)
GREY = (127, 140, 141)
BLUE = (41, 98, 140)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
except Exception:
    font = ImageFont.load_default()
    small = font


def label(x, y, text, color=INK, fnt=None):
    d.text((x, y), text, fill=color, font=fnt or small)


# ---------------------------------------------------------------- R1/R3/R4
# FRONT VIEW HEAD — left panel. Head height 600 px, width 440 px.
# Cranium ovoid (egg, tilt on forehead) + face as a roofing tile.
ox, oy = 330, 620          # head centre (front view)
head_h = 600
head_w = 440
top = oy - head_h // 2
chin = oy + head_h // 2

label(40, 30, "FRONT — skull = ovoid + face tile + jaw block (R1, R3)", fnt=font)
# cranium ovoid
d.ellipse([ox - head_w // 2, top, ox + head_w // 2, oy + 40], outline=INK, width=3)
# face outline: side lines from the temples down to the chin
d.line([(ox - 190, oy + 20), (ox - 150, chin - 20), (ox + 150, chin - 20),
        (ox + 190, oy + 20)], fill=INK, width=3)
d.line([(ox - 150, chin - 20), (ox + 150, chin - 20)], fill=INK, width=3)
# jaw block (mandible) — two bony arcs holding the teeth
d.line([(ox - 170, oy + 120), (ox - 120, chin - 30), (ox + 120, chin - 30),
        (ox + 170, oy + 120)], fill=INK, width=3)

# face thirds (R1): hairline / brow / nose base / chin
hairline = top + 130
brow = top + head_h // 3
nose_base = top + 2 * head_h // 3
thirds = [("hairline", hairline), ("brow", brow),
          ("nose base", nose_base), ("chin", chin)]
for name, y in thirds:
    d.line([(ox - head_w // 2 - 30, y), (ox + head_w // 2 + 30, y)],
           fill=RED, width=2)
    label(ox + head_w // 2 + 40, y - 9, name, color=RED)
# eyes halfway up the head (R1) — eye line = brow line here by canon
eye_y = top + head_h // 2
d.line([(ox - head_w // 2 - 30, eye_y), (ox + head_w // 2 + 30, eye_y)],
       fill=BLUE, width=2)
label(ox + head_w // 2 + 40, eye_y - 9, "eye line = halfway", color=BLUE)
# one-eye-wide spacing: 5 eye-widths across the face
eye_w = head_w // 5
for i in range(5):
    x0 = ox - head_w // 2 + i * eye_w
    d.rectangle([x0, eye_y - 14, x0 + eye_w, eye_y + 14], outline=GREY, width=1)
# eyes themselves (2nd and 4th fifths)
for cx in (ox - eye_w, ox + eye_w):
    d.ellipse([cx - 28, eye_y - 12, cx + 28, eye_y + 12], outline=INK, width=2)
    d.ellipse([cx - 6, eye_y - 6, cx + 6, eye_y + 6], fill=INK)
# brow ridge sheltering the eyes (R: brow bone ridge)
d.arc([ox - 150, eye_y - 70, ox - 40, eye_y + 10], start=180, end=360, fill=INK, width=2)
d.arc([ox + 40, eye_y - 70, ox + 150, eye_y + 10], start=180, end=360, fill=INK, width=2)
# nose: base at nose_base, nostrils, philtrum lines
d.line([(ox, brow + 10), (ox, nose_base)], fill=INK, width=2)
d.ellipse([ox - 45, nose_base - 18, ox + 45, nose_base + 12], outline=INK, width=2)
d.line([(ox - 12, nose_base + 30), (ox - 12, nose_base + 52)], fill=INK, width=2)
d.line([(ox + 12, nose_base + 30), (ox + 12, nose_base + 52)], fill=INK, width=2)
# mouth: lower lip at half of nose-to-chin (Andrea del Sarto, R1)
mouth_y = nose_base + (chin - nose_base) // 2
d.line([(ox - 70, mouth_y), (ox + 70, mouth_y)], fill=INK, width=3)
d.arc([ox - 70, mouth_y - 8, ox + 70, mouth_y + 26], start=0, end=180, fill=INK, width=2)
label(ox - head_w // 2, chin + 60, "mouth = halfway nose-base -> chin", color=GREY)
# ears at nose height, just behind the jaw joint (R1/R4)
for s in (-1, 1):
    ex = ox + s * (head_w // 2)
    d.ellipse([ex - 12, nose_base - 55, ex + 12, nose_base + 15], outline=INK, width=2)
label(ox - head_w // 2, nose_base + 60, "ear = nose height", color=GREY)
# zygomatic arch: cheekbone edge sweeping back to the ear (R3 glasses)
for s in (-1, 1):
    d.arc([ox + s * 190 - 60, eye_y - 10, ox + s * 190 + 60, eye_y + 90],
          start=90 if s < 0 else 270, end=270 if s < 0 else 90, fill=GOLD, width=3)
label(40, chin + 110, "zygomatic arch: cheekbone -> ear, at jaw-joint level", color=GOLD)

# ---------------------------------------------------------------- R4 profile
px, py = 1080, 620
label(830, 30, "PROFILE — jaw joint halfway back, ear on ear hole (R4)", fnt=font)
d.ellipse([px - 200, py - 300, px + 200, py + 300], outline=INK, width=3)  # cranium
# face plane: forehead -> nose -> lips -> chin (roofing tile edge)
d.line([(px + 120, py - 260), (px + 185, py - 60), (px + 150, py + 40),
        (px + 165, py + 120), (px + 120, py + 210), (px + 60, py + 300)],
       fill=INK, width=3)
# jaw joint halfway back (R4)
jx, jy = px - 10, py + 10
d.ellipse([jx - 10, jy - 10, jx + 10, jy + 10], fill=RED)
label(jx - 190, jy + 18, "jaw joint: halfway back", color=RED)
# ear at nose height on the ear hole
d.ellipse([jx - 28, py - 20, jx + 28, py + 60], outline=INK, width=2)
label(jx - 190, py + 78, "ear = nose height", color=GREY)
# eye: half the eyeball extends beyond the profile (book, p.48)
d.ellipse([px + 95, py - 55, px + 155, py + 5], outline=INK, width=2)
d.ellipse([px + 118, py - 32, px + 132, py - 18], fill=INK)
label(px + 30, py - 110, "eye: half the ball", color=GREY)
label(px + 30, py - 88, "sticks out past profile", color=GREY)
# skull cut into three elements (R3): cranial box / facial bones / mandible
d.arc([px - 200, py - 300, px + 200, py + 300], start=200, end=340, fill=GOLD, width=2)
label(830, py + 330, "skull = cranial ovoid + facial bones + mandible", color=GOLD)
label(830, py + 358, "(mandible = only mobile bone of the skull)", color=GREY)

# ---------------------------------------------------------------- R2 age ladder
label(40, 1080, "AGE LADDER — Loomis quarters: eye rises as the jaw grows (R2)", fnt=font)
ages = [("newborn", 0.30, "lower lid Q1,", "lower lip Q4"),
        ("1 yr", 0.35, "eye Q1, nose Q2,", "lips Q3, chin past Q4"),
        ("4 yr", 0.42, "eye mid-Q1,", "lower lip Q3"),
        ("10 yr", 0.48, "eye near midpoint;", "teeth + ridge form"),
        ("adult", 0.50, "eye at halfway;", "jaw fully developed")]
ax0, ay0 = 90, 1180
for i, (name, eye_frac, *note) in enumerate(ages):
    x = ax0 + i * 270
    hh, ww = 200, 130
    d.ellipse([x, ay0, x + ww, ay0 + hh], outline=INK, width=2)
    # jaw growth: chin extends further down with age
    chin_y = ay0 + hh + int(eye_frac * 60)
    d.line([(x + 15, ay0 + hh - 40), (x + 25, chin_y), (x + ww - 25, chin_y),
            (x + ww - 15, ay0 + hh - 40)], fill=INK, width=2)
    ey = ay0 + int(eye_frac * hh)
    d.line([(x - 8, ey), (x + ww + 8, ey)], fill=BLUE, width=2)
    d.ellipse([x + 35, ey - 8, x + 65, ey + 8], outline=INK, width=2)
    d.ellipse([x + ww - 65, ey - 8, x + ww - 35, ey + 8], outline=INK, width=2)
    label(x - 5, chin_y + 12, name, fnt=font)
    label(x - 5, chin_y + 40, f"eye at {eye_frac:.0%} of head", color=BLUE)
    label(x - 5, chin_y + 62, note[0], color=GREY)
    label(x - 5, chin_y + 82, note[1], color=GREY)

# ---------------------------------------------------------------- R5-R8 neck/bust
label(40, 1560, "NECK + BUST — tilted cylinder, SCM first, trapezius shawl (R5-R8)", fnt=font)
bx, by = 330, 1980          # bust centre bottom area
# neck cylinder, tilted, head slightly forward
d.polygon([(bx - 55, by - 280), (bx + 75, by - 280), (bx + 95, by - 60),
           (bx - 75, by - 60)], outline=INK, width=3)
label(bx + 130, by - 270, "neck = tilted cylinder", color=GREY)
label(bx + 130, by - 245, "head sits slightly forward", color=GREY)
# SCM: mastoid -> sternum/clavicle (R6), two lines following the Adam's apple
d.line([(bx - 40, by - 275), (bx - 15, by - 70)], fill=RED, width=3)
d.line([(bx + 60, by - 275), (bx + 20, by - 70)], fill=RED, width=3)
label(bx + 130, by - 210, "SCM: sternum + clavicle", color=RED)
label(bx + 130, by - 185, "-> mastoid (head rotator)", color=RED)
# Adam's apple / larynx: hyoid -> thyroid cartilage -> trachea (R: p.58-59)
d.ellipse([bx - 12, by - 190, bx + 12, by - 166], outline=INK, width=2)
label(bx - 215, by - 185, "larynx (Adam's apple)", color=GREY)
# trapezius shawl across the shoulders (R6)
d.arc([bx - 260, by - 110, bx + 260, by + 10], start=180, end=360, fill=GOLD, width=3)
label(bx + 130, by - 145, "trapezius = shawl", color=GOLD)
# clavicles (clothes-hanger shoulder girdle) + shoulder width = 2 heads (R8)
d.line([(bx - 260, by - 55), (bx, by - 35)], fill=INK, width=2)
d.line([(bx + 260, by - 55), (bx, by - 35)], fill=INK, width=2)
label(bx - 260, by + 30, "shoulder width = 2 head heights (R8)", color=GREY)
# C7 vertebra prominens — only cervical vertebra visible under the skin (R7)
d.ellipse([bx - 8, by - 38, bx + 8, by - 22], fill=RED)
label(bx + 130, by - 100, "C7 vertebra prominens", color=RED)

# atlas / axis note (R7) + wrinkles rule (R9) + hair rule (R10) as footer notes
label(830, 1560, "NOTES", fnt=font)
label(830, 1600, "R7: atlas = nod 'yes' (skull slides on C1);", color=INK)
label(830, 1625, "     axis = shake 'no' (skull + atlas turn on C2).", color=INK)
label(830, 1660, "R9: facial muscles attach to skin — draw the EFFECT:", color=INK)
label(830, 1685, "     folds/wrinkles PERPENDICULAR to the muscle fibres.", color=INK)
label(830, 1720, "R10: hair = mass first (roundness on the skull),", color=INK)
label(830, 1745, "     then subsets (tufts/strands); value, not single hairs.", color=INK)
label(830, 1780, "R5: cervical spine ~13 cm (Duval); narrow neck looks", color=INK)
label(830, 1805, "     longer; strong jaw + raised shoulders shorten it.", color=INK)
label(830, 1840, "R11: the skull imposes its shape — even in obesity,", color=INK)
label(830, 1865, "     bone peaks (brow, orbits, cheekbones, jaw) stay visible.", color=INK)
label(830, 1900, "R12: with age skin hangs loose from the skull;", color=INK)
label(830, 1925, "     nose and ears seem to lengthen under gravity.", color=INK)

out = "/home/hatch/workspace/living-pen-build/teach/scribd/morpho_face_head_neck_construction.png"
img.save(out)
print("saved:", out, img.size)


# ---- checkable canon functions (R1, R2, R8) ----
def face_thirds(head_height):
    """R1: da Vinci thirds — hairline, brow, nose base, chin."""
    return {"hairline": 0.0, "brow": head_height / 3,
            "nose_base": 2 * head_height / 3, "chin": head_height,
            "eye_line": head_height / 2}


def eye_fraction_by_age(age_years):
    """R2: Loomis — eye rises from ~brow-arch level in the newborn
    to the halfway point in the adult as the jaw grows."""
    table = [(0, 0.30), (1, 0.35), (4, 0.42), (10, 0.48), (18, 0.50)]
    for (a0, f0), (a1, f1) in zip(table, table[1:]):
        if a0 <= age_years <= a1:
            return round(f0 + (f1 - f0) * (age_years - a0) / (a1 - a0), 3)
    return 0.50


def bust_check(head_height, shoulder_width, face_height, hand_length):
    """R8: shoulder width = 2 head heights; face height = hand length."""
    return {
        "shoulder_width_ok": abs(shoulder_width - 2 * head_height) < 0.02 * head_height,
        "face_equals_hand": abs(face_height - hand_length) < 0.02 * head_height,
        "note": "Canons are starting points — re-check against the model.",
    }


if __name__ == "__main__":
    print("face_thirds(300):", face_thirds(300))
    print("eye fractions:", {a: eye_fraction_by_age(a) for a in (0, 1, 4, 10, 18)})
    print("bust check:", bust_check(300, 600, 200, 200))
    print("bust check (off-canon):", bust_check(300, 540, 200, 230))
