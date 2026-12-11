#!/usr/bin/env python3
"""Camper (1794) — facial line, proportions, new head method, passions, animals.
Generates 6 deterministic figures with Pillow only. Exit 0 on success.
Lesson: ~/workspace/living-pen-build/teach/archive/camper-works-anatomy-arts.md
"""
import math, os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 1200, 800
INK = (20, 20, 20)
RED = (178, 34, 34)
BLUE = (30, 80, 160)
GREEN = (30, 120, 60)
GREY = (150, 150, 150)
BG = (252, 250, 244)

def canvas():
    im = Image.new("RGB", (W, H), BG)
    return im, ImageDraw.Draw(im)

def text(d, x, y, s, fill=INK, size=22):
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", size)
    except Exception:
        f = ImageFont.load_default()
    d.text((x, y), s, fill=fill, font=f)

def profile(d, cx, base, scale, angle_deg, label, color=INK):
    """Schematic profile: cranium circle + facial line at angle from horizontal."""
    r = 90 * scale
    d.ellipse([cx - r, base - 2 * r, cx + r, base], outline=color, width=3)
    # facial line: from forehead top through nose tip to chin
    a = math.radians(angle_deg)
    # line passes near front of cranium, leaning forward as angle grows
    x0 = cx + r * 0.55
    y0 = base - 2 * r + 20
    length = 2 * r + 40
    x1 = x0 - length * math.cos(a)
    y1 = y0 + length * math.sin(a)
    d.line([x0, y0, x1, y1], fill=RED, width=4)
    # jaw: horizontal-ish line from chin back to ear point
    d.line([x1, y1, cx - r * 0.4, base - 10], fill=color, width=3)
    # ear point
    d.ellipse([cx - 8, base - r - 8, cx + 8, base - r + 8], fill=BLUE)
    text(d, cx - 60, base + 15, label, fill=color, size=24)
    text(d, cx - 40, base + 45, f"{angle_deg} deg", fill=RED, size=22)

def fig1():
    im, d = canvas()
    text(d, 30, 20, "Facial line ladder: ape 58 - negro/Calmuck 70 - European 80 - Roman 95 - Greek ideal 100", size=26)
    text(d, 30, 55, "Below 70 the face leaves the human range; above 80 is art, not nature.", size=20)
    for i, (ang, lab) in enumerate([(58, "ape"), (70, "70 deg"), (80, "European 80"), (95, "Roman 95"), (100, "Greek 100")]):
        profile(d, 130 + i * 220, 620, 0.85, ang, lab)
    d.line([40, 690, 1160, 690], fill=GREY, width=2)
    text(d, 40, 725, "Horizontal line AB through nose base and ear orifice; facial line MG meets it at the angle.", size=20)
    im.save(os.path.join(OUT, "camper_fig1_facial_angle.png"))

def fig2():
    im, d = canvas()
    text(d, 30, 20, "Skull measurement frame: horizontal line, ear point C, NC : CD", size=26)
    # skull outline
    d.ellipse([300, 150, 900, 650], outline=INK, width=3)
    d.line([200, 450, 1000, 450], fill=RED, width=3)  # AB horizontal
    text(d, 180, 460, "A", size=24); text(d, 990, 460, "B", size=24)
    # N = front teeth, C = ear orifice, D = occiput
    d.ellipse([840, 440, 860, 460], fill=BLUE); text(d, 845, 470, "N teeth", size=20)
    d.ellipse([590, 440, 610, 460], fill=BLUE); text(d, 580, 470, "C ear", size=20)
    d.ellipse([300, 440, 320, 460], fill=BLUE); text(d, 290, 470, "D occiput", size=20)
    d.line([600, 450, 600, 150], fill=GREEN, width=2)  # vertical through C
    text(d, 610, 160, "EC : CF  vertex to ear : ear to jaw", size=20)
    text(d, 60, 560, "NC : CD  European about 7.5 : 7.5  |  Calmuck 11 : 7  |  negro 7.5 : 8", size=20)
    text(d, 60, 600, "C is the centre of head motion and near the line of gravity of the body.", size=20)
    text(d, 60, 700, "Threads on a frame, eye level with AB: measure orthographically, never in perspective.", size=20)
    im.save(os.path.join(OUT, "camper_fig2_skull_frame.png"))

def fig3():
    im, d = canvas()
    text(d, 30, 20, "Front face: breadth is four eyes, never five; mouth covers the eye-teeth", size=26)
    # face oval
    d.ellipse([350, 120, 850, 680], outline=INK, width=3)
    # four eye-widths across
    y = 330
    for i in range(4):
        x0 = 350 + i * 125
        d.ellipse([x0 + 15, y, x0 + 110, y + 45], outline=BLUE, width=3)
    text(d, 360, 390, "1 eye", size=18); text(d, 485, 390, "1 eye", size=18)
    text(d, 640, 390, "1 eye", size=18); text(d, 735, 390, "1 eye", size=18)
    # nose triangle from nasal bone to eye-teeth
    d.polygon([(600, 330), (540, 520), (660, 520)], outline=RED, width=3)
    text(d, 520, 530, "nose width from triangle", size=20)
    # mouth line covering eye-teeth
    d.line([520, 600, 680, 600], fill=RED, width=4)
    text(d, 520, 620, "mouth = eye-teeth span", size=20)
    text(d, 60, 720, "Children: eyes very large, wide apart; breadth at temples about five eyes only in disease.", size=20)
    im.save(os.path.join(OUT, "camper_fig3_front_proportions.png"))

def fig4():
    im, d = canvas()
    text(d, 30, 20, "Camper's new method: skull first, facial line second, features third", size=26)
    # step 1: two circles
    d.ellipse([150, 250, 550, 650], outline=GREY, width=3)
    d.ellipse([480, 300, 800, 600], outline=GREY, width=3)
    text(d, 200, 660, "1. large circle (3 parts)", size=20)
    text(d, 520, 610, "2. small circle (8/9)", size=20)
    # horizontal line ST
    d.line([350, 450, 640, 450], fill=BLUE, width=3)
    text(d, 450, 420, "ST = 1/4 of large circle", size=20)
    # perpendicular SQ = ear seat
    d.line([350, 450, 350, 700], fill=GREEN, width=3)
    text(d, 360, 690, "SQ: ear seat", size=20)
    # facial line at 80 deg
    a = math.radians(80)
    x0, y0 = 640, 300
    d.line([x0, y0, x0 - 380 * math.cos(a), y0 + 380 * math.sin(a)], fill=RED, width=4)
    text(d, 700, 300, "3. facial line PG at the", size=20)
    text(d, 700, 330, "required inclination", size=20)
    text(d, 700, 380, "K forehead  F eye line", size=20)
    text(d, 700, 410, "J nose  H chin  GN neck", size=20)
    text(d, 60, 730, "4. lower oval for the jaw edge. Imitate nature: cranium, then line, then parts.", size=20)
    im.save(os.path.join(OUT, "camper_fig4_new_method.png"))

def fig5():
    im, d = canvas()
    text(d, 30, 20, "Age: the same skull, three faces — child, adult, aged", size=26)
    # child: big cranium, small jaw, eyes low
    d.ellipse([120, 180, 400, 520], outline=INK, width=3)
    d.ellipse([200, 380, 320, 470], outline=BLUE, width=2)
    text(d, 150, 560, "child: cranium large,", size=20)
    text(d, 150, 590, "jaw one-third shorter,", size=20)
    text(d, 150, 620, "eyes at 3/5 from top", size=20)
    # adult
    d.ellipse([480, 180, 760, 560], outline=INK, width=3)
    d.line([700, 250, 640, 560], fill=RED, width=3)
    text(d, 500, 590, "adult: teeth in place,", size=20)
    text(d, 500, 620, "jaw full, chin firm", size=20)
    # aged: teeth lost, jaw shrunk one-third, chin forward, nose longer
    d.ellipse([860, 180, 1120, 500], outline=INK, width=3)
    d.line([1060, 260, 1010, 520], fill=RED, width=3)
    d.line([1010, 520, 1060, 540], fill=RED, width=3)
    text(d, 870, 560, "aged: teeth gone, jaw", size=20)
    text(d, 870, 590, "shrunk one-third, chin", size=20)
    text(d, 870, 620, "rises, nose seems longer", size=20)
    text(d, 60, 700, "Draw the aged face from the adult one by removing one-third of each jaw.", size=20)
    im.save(os.path.join(OUT, "camper_fig5_age.png"))

def face(d, cx, cy, kind):
    d.ellipse([cx - 90, cy - 110, cx + 90, cy + 110], outline=INK, width=3)
    # eyes
    d.ellipse([cx - 60, cy - 40, cx - 20, cy - 10], outline=INK, width=2)
    d.ellipse([cx + 20, cy - 40, cx + 60, cy - 10], outline=INK, width=2)
    if kind == "placid":
        d.line([cx - 50, cy - 55, cx - 20, cy - 55], fill=INK, width=2)
        d.line([cx + 20, cy - 55, cx + 50, cy - 55], fill=INK, width=2)
        d.line([cx - 35, cy + 55, cx + 35, cy + 55], fill=INK, width=3)
    elif kind == "surprise":
        d.ellipse([cx - 65, cy - 55, cx - 15, cy - 5], outline=INK, width=2)
        d.ellipse([cx + 15, cy - 55, cx + 65, cy - 5], outline=INK, width=2)
        d.line([cx - 50, cy - 70, cx - 20, cy - 70], fill=INK, width=2)
        d.line([cx + 20, cy - 70, cx + 50, cy - 70], fill=INK, width=2)
        d.ellipse([cx - 25, cy + 40, cx + 25, cy + 80], outline=INK, width=3)
    elif kind == "laughter":
        d.arc([cx - 60, cy - 45, cx - 20, cy - 5], 0, 180, fill=INK, width=2)
        d.arc([cx + 20, cy - 45, cx + 60, cy - 5], 0, 180, fill=INK, width=2)
        d.arc([cx - 45, cy + 30, cx + 45, cy + 90], 0, 180, fill=RED, width=3)
        d.line([cx - 55, cy + 20, cx - 35, cy + 35], fill=INK, width=2)
        d.line([cx + 35, cy + 35, cx + 55, cy + 20], fill=INK, width=2)
    elif kind == "sorrow":
        d.line([cx - 55, cy - 45, cx - 25, cy - 60], fill=INK, width=2)
        d.line([cx + 25, cy - 60, cx + 55, cy - 45], fill=INK, width=2)
        d.arc([cx - 40, cy + 40, cx + 40, cy + 90], 180, 360, fill=INK, width=3)

def fig6():
    im, d = canvas()
    text(d, 30, 20, "Passions from nerves and muscles — and animals from their way of life", size=26)
    for i, (k, lab) in enumerate([("placid", "placid: all at rest"), ("surprise", "surprise: lids open"),
                                  ("laughter", "laughter: teeth show"), ("sorrow", "sorrow: brows raised")]):
        face(d, 160 + i * 280, 280, k)
        text(d, 90 + i * 280, 430, lab, size=20)
    text(d, 60, 485, "Wrinkles run at right angles to the muscle fibres that make them.", size=20)
    text(d, 60, 520, "Animals: neck + head must reach the ground. Horse: long neck, arched.", size=20)
    text(d, 60, 555, "Cow: short neck, heavy belly, ruminates. Elephant: short neck, so a trunk.", size=20)
    # horse vs cow vs elephant schematic
    for i, (lab, neck) in enumerate([("horse", 60), ("cow", 30), ("elephant", 15)]):
        x = 200 + i * 380
        d.ellipse([x, 620, x + 180, 700], outline=INK, width=3)  # body
        d.line([x + 170, 640, x + 170 + neck, 600], fill=RED, width=4)  # neck
        d.ellipse([x + 160 + neck, 580, x + 200 + neck, 620], outline=INK, width=2)  # head
        d.line([x + 30, 700, x + 30, 760], fill=INK, width=3)
        d.line([x + 150, 700, x + 150, 760], fill=INK, width=3)
        text(d, x + 40, 770, lab, size=20)
    im.save(os.path.join(OUT, "camper_fig6_passions_animals.png"))

def main():
    fig1(); fig2(); fig3(); fig4(); fig5(); fig6()
    names = ["camper_fig1_facial_angle.png", "camper_fig2_skull_frame.png",
             "camper_fig3_front_proportions.png", "camper_fig4_new_method.png",
             "camper_fig5_age.png", "camper_fig6_passions_animals.png"]
    for n in names:
        p = os.path.join(OUT, n)
        assert os.path.getsize(p) > 5000, n
        print(n, os.path.getsize(p), "bytes")
    print("OK: 6 figures")

if __name__ == "__main__":
    main()
