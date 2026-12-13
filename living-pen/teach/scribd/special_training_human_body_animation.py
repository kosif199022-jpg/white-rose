#!/usr/bin/env python3
"""Demos for 'Special Training in Human Body Animation' (Shi Tong / TC Chen, 2022).

Three runnable Pillow demos, all drawn from the book's own rules (paraphrased):
  1. three_courts_five_eyes.png -- head proportions: 3 courts, 5 eyes, head:body ladder.
  2. body_block_dynamics.png   -- block figure (head ball, ribcage egg, pelvis box),
                                  dynamic line through the torso, torso twist.
  3. light_shadow_folds.png    -- light/shadow calculator (cosine law) + 6 fold types.
Run: python3 special_training_human_body_animation.py
Outputs land next to this script. Verified 2026-12-02.
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 900
INK = (30, 30, 34)
RED = (178, 40, 40)
BLUE = (40, 90, 178)
GOLD = (176, 132, 40)
GREY = (150, 150, 150)
LIGHT = (245, 240, 228)


def font(size):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            pass
    return ImageFont.load_default()


def canvas():
    img = Image.new("RGB", (W, H), "white")
    return img, ImageDraw.Draw(img)


# ---------------------------------------------------------------- demo 1: head
def demo_head():
    img, d = canvas()
    d.text((40, 20), "Three Courts, Five Eyes  --  head = 1 unit; body = 7-8 heads (adult)",
           fill=INK, font=font(26))
    # head outline: circle + chin
    cx, top, r = 300, 140, 170
    d.ellipse([cx - r, top, cx + r, top + 2 * r], outline=INK, width=4)
    d.polygon([(cx - r * 0.72, top + 250), (cx + r * 0.72, top + 250),
               (cx, top + 2 * r + 90)], outline=INK, width=4)
    # three courts: hairline -> brow -> nose base -> chin
    hairline = top + 90
    brow = top + 200
    nose = top + 310
    chin = top + 2 * r + 90
    for y, name in ((hairline, "hairline"), (brow, "brow arch"),
                    (nose, "nose base"), (chin, "chin")):
        d.line([(cx - r - 30, y), (cx + r + 30, y)], fill=RED, width=3)
        d.text((cx + r + 40, y - 12), name, fill=RED, font=font(20))
    d.text((60, hairline + 30), "upper\ncourt", fill=RED, font=font(20))
    d.text((60, brow + 30), "middle\ncourt", fill=RED, font=font(20))
    d.text((60, nose + 30), "lower\ncourt", fill=RED, font=font(20))
    # five eyes across widest part (brow line)
    y5 = brow
    x0, x1 = cx - r, cx + r
    step = (x1 - x0) / 5
    for i in range(6):
        x = x0 + i * step
        d.line([(x, y5 - 55), (x, y5 + 55)], fill=BLUE, width=2)
    d.text((cx - 60, y5 - 95), "5 eyes", fill=BLUE, font=font(20))
    d.text((40, 700), "Rule: the 3 courts are (nearly) equal; the face width = 5 eye-widths.",
           fill=INK, font=font(22))
    d.text((40, 740), "Eyes sit on the brow line; mouth sits mid-lower-court (realistic: bottom of lower lip).",
           fill=INK, font=font(22))
    # head:body ladder
    x = 800
    d.text((x, 120), "head : body", fill=INK, font=font(24))
    ladder = [("9", "fashion model"), ("7-8", "adult"), ("6", "girl 12-16"),
              ("5", "child 8-12"), ("4", "child 6-8"), ("3", "child 3-5 / Q"),
              ("2", "baby 0-2 / Q")]
    y = 170
    for n, label in ladder:
        d.ellipse([x, y, x + 34, y + 34], outline=GOLD, width=3)
        d.text((x + 48, y + 4), f"{n} heads -- {label}", fill=INK, font=font(22))
        y += 62
    img.save("three_courts_five_eyes.png")
    print("three_courts_five_eyes.png", img.size)


# ---------------------------------------------------------------- demo 2: body blocks + dynamics
def demo_body():
    img, d = canvas()
    d.text((40, 20), "Block figure + dynamic line: torso twists like an eraser between two blocks",
           fill=INK, font=font(26))
    # ribcage egg, pelvis box, head ball, dynamic S-line
    d.ellipse([430, 150, 570, 290], outline=INK, width=4)          # head
    d.ellipse([400, 330, 600, 560], outline=INK, width=4)          # ribcage egg
    d.rectangle([420, 600, 580, 720], outline=INK, width=4)        # pelvis box
    d.line([(500, 560), (500, 600)], fill=INK, width=3)            # waist link
    # dynamic line: S-curve head->toe through spine
    pts = []
    for t in range(0, 101):
        y = 150 + t * 6.0
        x = 500 + 55 * math.sin(t / 100 * math.pi * 1.6)
        pts.append((x, y))
    d.line(pts, fill=RED, width=5)
    d.text((620, 300), "dynamic line\nruns head to toe\n(never flat)", fill=RED, font=font(22))
    # legs: two cylinders, one weight-bearing (straight), one relaxed (bent)
    d.line([(450, 720), (430, 880)], fill=INK, width=10)
    d.line([(550, 720), (600, 800), (580, 880)], fill=INK, width=10)
    d.text((40, 700), "Weight leg pushes the hip up; relaxed leg bends. "
                      "Torso twist = chest and pelvis facing different directions.",
           fill=INK, font=font(20))
    d.text((40, 740), "Male torso: inverted triangle (wide chest, narrow pelvis). "
                      "Female: wider pelvis, higher waist -> legs read longer (4:6).",
           fill=INK, font=font(20))
    # twist mini-diagram: two blocks at angles
    d.text((760, 150), "torso twist", fill=INK, font=font(24))
    d.rectangle([780, 220, 980, 300], outline=BLUE, width=4)       # chest facing left
    d.rectangle([800, 380, 960, 460], outline=GOLD, width=4)       # pelvis facing right
    d.line([(880, 300), (880, 380)], fill=RED, width=4)
    d.text((760, 480), "chest and pelvis\nmust NOT face the\nsame way, or the\nfigure goes stiff.",
           fill=INK, font=font(22))
    img.save("body_block_dynamics.png")
    print("body_block_dynamics.png", img.size)


# ---------------------------------------------------------------- demo 3: light + folds
def demo_light_folds():
    img, d = canvas()
    d.text((40, 20), "Light & shadow calculator: brightness ~ cos(angle); folds follow force",
           fill=INK, font=font(26))
    # cosine bar: 0..90 deg
    d.text((40, 80), "light angle vs. brightness (90 deg = full light, 0 deg = none)",
           fill=INK, font=font(22))
    for i, deg in enumerate(range(0, 91, 15)):
        v = math.cos(math.radians(90 - deg))  # deg = angle of surface to light
        x = 60 + i * 150
        h = int(220 * v)
        d.rectangle([x, 320 - h, x + 90, 320], fill=(int(255 * v), int(240 * v), int(200 * v)),
                    outline=INK, width=2)
        d.text((x + 10, 335), f"{deg} deg", fill=INK, font=font(18))
        d.text((x + 10, 360), f"{v:.2f}", fill=INK, font=font(18))
    d.text((40, 400), "Three planes: light / grey (transition) / dark. Five tones: highlight, "
                      "midtone, light-dark boundary (darkest), reflection, cast shadow.",
           fill=INK, font=font(20))
    d.text((40, 435), "Occlusion: where two surfaces nearly touch, the shadow is deepest "
                      "even without contact.",
           fill=INK, font=font(20))
    # six fold types as labelled wavy strips
    d.text((40, 500), "Six fold types (Ch. 9):", fill=INK, font=font(24))
    folds = [("drop", "gravity, hangs from a point"),
             ("tubular", "cone, single hanging point"),
             ("spiral", "wrapped + twisted round a limb"),
             ("bag / pocket", "two fixed ends, V-folds sag"),
             ("zigzag", "gravity + resistance, collars/cuffs"),
             ("half-buckle", "bent joint, fabric folds on itself")]
    y = 545
    for name, note in folds:
        xs = [60 + i * 22 for i in range(9)]
        ys = [y + 12 + (14 if i % 2 else -14) for i in range(9)]
        d.line(list(zip(xs, ys)), fill=BLUE, width=3)
        d.text((280, y - 2), f"{name}: {note}", fill=INK, font=font(22))
        y += 52
    d.text((40, 850 - 10), "Fold rule: max 4 folds radiating from one fulcrum, or it reads as mess.",
           fill=RED, font=font(20))
    img.save("light_shadow_folds.png")
    print("light_shadow_folds.png", img.size)


if __name__ == "__main__":
    demo_head()
    demo_body()
    demo_light_folds()
    print("OK: 3 figures written")
