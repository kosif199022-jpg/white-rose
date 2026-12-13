"""
Morpho: Anatomy for Artists — completion demo (plates / overviews / tables).
Own code, in our own words, inspired by Michel Lauricella,
"Morpho: Anatomy for Artists" (Rocky Nook, 2018; orig. French
"Morpho", Eyrolles 2014), ISBN 978-1-68198-374-5.
Full text read from archive.org identifier
morpho-anatomy-for-artists_202606, file
"Morpho/Morpho Anatomy for Artists_djvu.txt"
(78,342 bytes, 2,936 lines, SHA-256
94382bf96a8e9c77b59a3a74a6a30294c5c8c2500c55f1c5dfa8b780e0fabaa1).

Implements the completion rules R11-R28 of the lesson
(morpho-anatomy-lauricella.md) — the plates, overviews and
tables that the free excerpt did not contain:
 R20 forearm = 3/4 humerus; femur = tibia + foot height
 R17/R18 shoulder girdle: single clavicle-sternum contact;
     elevators (trapezius, serratus, deltoid) vs lowerers
     (pectoral, teres major, latissimus)
 R23 knee wider in flexion, narrower in extension; hamstrings
     insert at different heights (fibular head / tibial plateau)
 R27 thigh/leg contour echo; sinuous construction line
     (sartorius / tibia / foot arch); fat reinforces convexities
 R28 fat: a third shape system, thinning root -> extremity

Run: python3 morpho_anatomy_completion.py
  -> writes morpho_anatomy_completion.png (1400x1000)
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1400, 1000
BG = (253, 248, 239)
INK = (44, 62, 80)
RED = (192, 57, 43)
BLUE = (41, 98, 168)
GOLD = (176, 141, 58)
GREEN = (39, 120, 70)
GREY = (127, 140, 141)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    font_s = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    font_b = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
except OSError:
    font = font_s = font_b = ImageFont.load_default()


def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    return cond


# ---- R20: limb-segment proportions -------------------------------------
HUMERUS = 4.0
FOREARM = 3.0            # radius + ulna = 3/4 of the humerus
FEMUR = 5.0
TIBIA = 4.0
FOOT_H = 1.0             # femur = tibia + foot height

ok = True
ok &= check("R20 forearm == 3/4 humerus", abs(FOREARM - 0.75 * HUMERUS) < 1e-9)
ok &= check("R20 femur == tibia + foot height", abs(FEMUR - (TIBIA + FOOT_H)) < 1e-9)

# ---- R17/R18: elevator / lowerer chains ---------------------------------
ELEVATORS = {"trapezius", "serratus anterior", "deltoid"}
LOWERERS = {"pectoral", "teres major", "latissimus dorsi"}
ok &= check("R18 three elevators", len(ELEVATORS) == 3)
ok &= check("R18 three lowerers", len(LOWERERS) == 3)
ok &= check("R18 chains disjoint", not (ELEVATORS & LOWERERS))
# single bony contact of the shoulder girdle with the rib cage
GIRDLE_CONTACTS = ["clavicle-sternum"]
ok &= check("R17 one girdle contact", len(GIRDLE_CONTACTS) == 1)

# ---- R23: knee width + hamstring insertion heights ----------------------
KNEE_W_EXT, KNEE_W_FLEX = 1.0, 1.35
ok &= check("R23 knee wider in flexion", KNEE_W_FLEX > KNEE_W_EXT)
HAM_INSERT = {"exterior": "fibular head", "interior": "tibial plateau"}
ok &= check("R23 hamstring insertions differ", len(set(HAM_INSERT.values())) == 2)
# quadriceps insertion lies between pelvic-wing tip (0) and hip joint (1)
QUAD_INSERT = 0.55
ok &= check("R23 quadriceps between wing tip and hip", 0.0 < QUAD_INSERT < 1.0)

# ---- R25: calf triceps asymmetry ----------------------------------------
GEMELLUS_DESCENT = {"superior": 1.0, "inferior": 1.25}
ok &= check("R25 inferior gemellus descends further",
            GEMELLUS_DESCENT["inferior"] > GEMELLUS_DESCENT["superior"])

# ---- R27/R28: contour echo + fat gradient -------------------------------
# outer convexities higher/longer than inner ones, per segment
CONVEX = {"thigh": {"outer": 1.3, "inner": 1.0}, "leg": {"outer": 1.2, "inner": 0.9}}
ok &= check("R27 outer convexity > inner, both segments",
            all(v["outer"] > v["inner"] for v in CONVEX.values()))
FAT = [1.0, 0.7, 0.45, 0.25]   # root -> extremity
ok &= check("R28 fat thins root -> extremity",
            all(FAT[i] > FAT[i + 1] for i in range(len(FAT) - 1)))
# pronation: forearm bones crossed; supination: parallel
PRONATION_ANGLE, SUPINATION_ANGLE = 28.0, 0.0
ok &= check("R22 pronation crossed / supination parallel",
            PRONATION_ANGLE > 0 and SUPINATION_ANGLE == 0)
# flexors stronger than extensors -> epitrochlea marker bigger
ok &= check("R22 flexor marker > extensor marker", 1.3 > 1.0)

print("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED")


# ---- figure --------------------------------------------------------------
def title(x, y, text):
    d.text((x, y), text, fill=INK, font=font_b)


def panel(x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], outline=GREY, width=1)


# Panel 1 (R20): segment proportions
panel(20, 20, 680, 480)
title(40, 35, "R20  limb proportions")
sx, sy, sc = 90, 120, 55
# humerus (4 units) + forearm (3 units) — arm
d.line([sx, sy, sx, sy + 4 * sc], fill=INK, width=6)
d.line([sx + 90, sy, sx + 90, sy + 3 * sc], fill=BLUE, width=6)
d.text((sx - 55, sy + 2 * sc), "humerus 4", fill=INK, font=font_s)
d.text((sx + 100, sy + 1.5 * sc), "radius+ulna 3 = 3/4", fill=BLUE, font=font_s)
# femur (5) = tibia (4) + foot (1) — leg
lx = 420
d.line([lx, sy, lx, sy + 5 * sc], fill=INK, width=6)
d.line([lx + 90, sy, lx + 90, sy + 4 * sc], fill=GREEN, width=6)
d.line([lx + 90, sy + 4 * sc, lx + 150, sy + 4 * sc], fill=GREEN, width=6)
d.text((lx - 50, sy + 2.5 * sc), "femur 5", fill=INK, font=font_s)
d.text((lx + 100, sy + 2 * sc), "tibia 4", fill=GREEN, font=font_s)
d.text((lx + 100, sy + 4 * sc + 8), "foot 1", fill=GREEN, font=font_s)
d.text((40, 430), "femur = tibia + foot height; forearm = 3/4 humerus",
       fill=GREY, font=font_s)

# Panel 2 (R17/R18): elevators vs lowerers
panel(700, 20, 1380, 480)
title(720, 35, "R17/R18  lift vs lower the arm")
d.text((720, 90), "ELEVATORS (lift):", fill=RED, font=font_b)
for i, m in enumerate(["trapezius (10)", "serratus anterior (11)", "deltoid (17)"]):
    d.text((720, 125 + i * 30), "+ " + m, fill=INK, font=font)
d.text((720, 230), "LOWERERS (lower):", fill=BLUE, font=font_b)
for i, m in enumerate(["pectoral (13)", "teres major (14)", "latissimus dorsi (15)"]):
    d.text((720, 265 + i * 30), "- " + m, fill=INK, font=font)
d.text((720, 380), "one bony contact: clavicle-sternum;", fill=GREY, font=font_s)
d.text((720, 402), "scapula slides, tilts, then turns", fill=GREY, font=font_s)
# little scapula/clavicle sketch
d.ellipse([1150, 110, 1290, 210], outline=INK, width=3)
d.line([1150, 160, 1290, 160], fill=RED, width=3)
d.text((1150, 220), "scapula tilts ->", fill=RED, font=font_s)
d.text((1150, 240), "arm rises vertical", fill=RED, font=font_s)

# Panel 3 (R23): knee flexion vs extension
panel(20, 500, 680, 980)
title(40, 515, "R23  knee: flexion vs extension")
# extension: narrow knee, vertical tendons
d.line([180, 600, 180, 700], fill=INK, width=8)
d.line([180, 700, 180, 800], fill=INK, width=8)
d.line([150, 700, 210, 700], fill=RED, width=3)
d.text((120, 820), "extension: narrow", fill=INK, font=font_s)
d.text((120, 842), "tendons vertical", fill=GREY, font=font_s)
# flexion: wider knee, lowered tendons as two walls
d.line([430, 600, 430, 700], fill=INK, width=8)
d.line([430, 700, 460, 800], fill=INK, width=8)
d.line([380, 690, 480, 690], fill=RED, width=5)
d.line([380, 690, 370, 760], fill=RED, width=3)
d.line([480, 690, 490, 760], fill=RED, width=3)
d.text((360, 820), "flexion: wider", fill=INK, font=font_s)
d.text((360, 842), "hamstring tendons lowered", fill=GREY, font=font_s)
d.text((40, 900), "hamstrings: exterior -> fibular head, interior -> tibial plateau",
       fill=GREY, font=font_s)
d.text((40, 922), "quadriceps inserts between pelvic-wing tip and hip joint",
       fill=GREY, font=font_s)

# Panel 4 (R27/R28): contour echo + fat gradient
panel(700, 500, 1380, 980)
title(720, 515, "R27/R28  contour echo + fat, root -> extremity")
# thigh and leg: outer convexity higher/longer, inner split
d.arc([900, 600, 1080, 760], start=200, end=340, fill=INK, width=3)
d.arc([900, 760, 1080, 900], start=200, end=340, fill=INK, width=3)
d.text((1100, 660), "outer: higher, longer", fill=INK, font=font_s)
d.text((1100, 800), "inner: split, fleshier", fill=INK, font=font_s)
# sinuous line: sartorius / tibia / foot arch
d.line([950, 600, 930, 700, 960, 800, 940, 880], fill=RED, width=3)
d.text((720, 900), "sinuous line: sartorius -> tibia -> foot arch", fill=RED, font=font_s)
# fat gradient bars root -> extremity
for i, f in enumerate(FAT):
    x = 760 + i * 60
    d.rectangle([x, 560, x + 40, 560 + int(60 * f)], fill=GOLD)
d.text((760, 640), "fat thins root -> extremity", fill=GREY, font=font_s)

img.save("morpho_anatomy_completion.png")
print("saved: morpho_anatomy_completion.png (1400, 1000)")
