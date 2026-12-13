"""Tiner — Figure Drawing Without a Model: imagination-figure demos.

Rebuilds, in code, the working method taught in Ron Tiner's book:
  1. the three masses (head / chest / pelvis) as blocks, bent and twisted
     against each other to create action;
  2. variations on one imagined pose, jotted in embryo form;
  3. picture composition on the Golden Section rectangle (1 : 1.618);
  4. clothing as tubes of flexible material, with creases where the tube
     bends or is compressed;
  5. action: balance (centre of gravity over the supporting foot), the
     walking cycle, foreshortening, and the definitive moment;
  6. graphic narrative: establishing shot, single viewpoint, and a
     repeated marker so the reader always knows where they are.

All drawing is done with Pillow only; no external assets.
Run:  python3 tiner_imagination_figure.py
Outputs (next to this script): tiner_masses.png, tiner_variations.png,
tiner_composition.png, tiner_action.png, tiner_narrative.png
"""
from PIL import Image, ImageDraw
import math

OUT = __file__.rsplit("/", 1)[0] + "/"
INK = (30, 30, 40)
BLUE = (60, 90, 160)
PALE = (200, 215, 235)
GOLD = (180, 140, 40)
PAPER = (250, 248, 242)


def canvas(w, h):
    im = Image.new("RGB", (w, h), PAPER)
    return im, ImageDraw.Draw(im)


def block(d, cx, cy, w, h, angle_deg, fill, outline=INK, width=3):
    """A rotated rectangle (one of the three masses)."""
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        x = sx * w / 2
        y = sy * h / 2
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    d.polygon(pts, fill=fill, outline=outline, width=width)
    return pts


def limb(d, p0, p1, w, fill=PALE, outline=INK):
    """A limb as a tapered tube between two points."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    n = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / n * w / 2, dx / n * w / 2
    d.polygon([p0[0] + nx, p0[1] + ny, p1[0] + nx, p1[1] + ny,
               p1[0] - nx, p1[1] - ny, p0[0] - nx, p0[1] - ny],
              fill=fill, outline=outline, width=2)
    d.ellipse([p0[0] - w / 2, p0[1] - w / 2, p0[0] + w / 2, p0[1] + w / 2],
              outline=outline, width=2)
    d.ellipse([p1[0] - w / 3, p1[1] - w / 3, p1[0] + w / 3, p1[1] + w / 3],
              outline=outline, width=2)


def mannequin(d, ox, oy, s, twist, reach, crouch, label):
    """One imagined figure: head/chest/pelvis blocks + limbs.

    twist: degrees the chest is turned against the pelvis.
    reach: how far the front arm extends (0..1).
    crouch: 0 = upright, 1 = deep crouch (pelvis lowered, knees bent).
    """
    # Action line: one sweeping curve through the whole figure.
    top = (ox, oy - 150 * s)
    bot = (ox + 20 * s * twist / 20, oy + 170 * s - 60 * s * crouch)
    mid = (ox + 30 * s * twist / 20, oy + 10 * s)
    d.line([top, mid, bot], fill=BLUE, width=2)
    # Pelvis block, chest block (twisted against it), head block.
    pelvis = (ox, oy + 40 * s - 30 * s * crouch)
    chest = (ox + 8 * s * twist / 20, oy - 45 * s - 10 * s * crouch)
    head = (chest[0] + 14 * s * twist / 20, chest[1] - 62 * s)
    block(d, pelvis[0], pelvis[1], 62 * s, 44 * s, -twist * 0.4, PALE)
    block(d, chest[0], chest[1], 74 * s, 58 * s, twist, PALE)
    d.ellipse([head[0] - 20 * s, head[1] - 24 * s,
               head[0] + 20 * s, head[1] + 24 * s],
              fill=PALE, outline=INK, width=3)
    # Legs: weight side straight, inert side bent.
    hip_l = (pelvis[0] - 18 * s, pelvis[1] + 18 * s)
    hip_r = (pelvis[0] + 18 * s, pelvis[1] + 18 * s)
    knee_l = (hip_l[0] - 6 * s, hip_l[1] + 70 * s - 25 * s * crouch)
    foot_l = (hip_l[0] - 4 * s, hip_l[1] + 130 * s - 55 * s * crouch)
    knee_r = (hip_r[0] + 26 * s, hip_r[1] + 60 * s - 10 * s * crouch)
    foot_r = (hip_r[0] + 40 * s, hip_r[1] + 125 * s - 50 * s * crouch)
    limb(d, hip_l, knee_l, 20 * s)
    limb(d, knee_l, foot_l, 15 * s)
    limb(d, hip_r, knee_r, 20 * s)
    limb(d, knee_r, foot_r, 15 * s)
    # Arms: one reaching (the action), one relaxed.
    sh = (chest[0], chest[1] - 18 * s)
    hand = (sh[0] + (60 + 90 * reach) * s, sh[1] - (30 + 40 * reach) * s)
    elb = ((sh[0] + hand[0]) / 2 + 10 * s, (sh[1] + hand[1]) / 2 + 18 * s)
    limb(d, sh, elb, 16 * s)
    limb(d, elb, hand, 12 * s)
    sh2 = (chest[0] - 6 * s, chest[1] + 6 * s)
    hand2 = (sh2[0] - 30 * s, sh2[1] + 75 * s)
    elb2 = (sh2[0] - 22 * s, sh2[1] + 38 * s)
    limb(d, sh2, elb2, 16 * s)
    limb(d, elb2, hand2, 12 * s)
    d.text((ox - 55 * s, oy + 185 * s), label, fill=INK)


def fig_masses():
    im, d = canvas(700, 560)
    d.text((20, 14), "1 — The three masses: head / chest / pelvis, twisted against each other",
           fill=INK)
    d.text((20, 34), "Action lives where the blocks bend, turn and twist — never stacked straight.",
           fill=BLUE)
    mannequin(d, 350, 250, 1.0, twist=18, reach=0.7, crouch=0.15,
              label="one imagined figure, blocked in")
    # Side notes: compression vs. softness.
    d.line([(230, 195), (308, 218)], fill=GOLD, width=2)
    d.text((60, 170), "compressed side", fill=GOLD)
    d.line([(470, 318), (398, 302)], fill=GOLD, width=2)
    d.text((470, 330), "stretched side", fill=GOLD)
    im.save(OUT + "tiner_masses.png")


def fig_variations():
    im, d = canvas(900, 560)
    d.text((20, 14), "2 — Variations on one imagined pose, jotted in embryo form",
           fill=INK)
    d.text((20, 34), "No step-by-step recipe: hold the image in mind, jot variants, refine.",
           fill=BLUE)
    mannequin(d, 180, 250, 0.72, twist=6, reach=0.2, crouch=0.0, label="A — standing")
    mannequin(d, 450, 250, 0.72, twist=22, reach=1.0, crouch=0.25, label="B — reaching")
    mannequin(d, 720, 250, 0.72, twist=-14, reach=0.5, crouch=0.85, label="C — crouching")
    im.save(OUT + "tiner_variations.png")


def fig_composition():
    im, d = canvas(900, 560)
    d.text((20, 14), "3 — Picture composition on the Golden Section rectangle (1 : 1.618)",
           fill=INK)
    d.text((20, 34), "A guide, not a law: the picture must finally satisfy the eye, not the ruler.",
           fill=BLUE)
    # Golden rectangle: 1 : 1.618, height 420 -> width 680.
    x0, y0, h = 110, 90, 420
    w = h * 1.618
    d.rectangle([x0, y0, x0 + w, y0 + h], outline=INK, width=3)
    # Golden-section divisions.
    gx = x0 + w / 1.618
    gy = y0 + h / 1.618
    d.line([gx, y0, gx, y0 + h], fill=GOLD, width=2)
    d.line([x0, gy, x0 + w, gy], fill=GOLD, width=2)
    d.text((gx + 6, y0 + 6), "1 : 1.618", fill=GOLD)
    # Centre of interest sits near the golden intersection; figure drawn
    # from imagination, placed deliberately, not shoved in haphazardly.
    mannequin(d, gx - 40, gy + 40, 0.62, twist=16, reach=0.8, crouch=0.1,
              label="")
    # Foreground / background notes.
    d.text((x0 + 8, y0 + h - 24), "foreground", fill=BLUE)
    d.text((x0 + w - 110, y0 + 8), "background", fill=BLUE)
    # Clothing study: a tube of flexible material, creases at the bend.
    cx, cy = 700, 430
    d.text((620, 296), "clothing = tubes;", fill=INK)
    d.text((620, 314), "creases where the tube bends", fill=INK)
    for i, (bx, by, ang) in enumerate([(700, 380, -18), (700, 430, 8), (700, 480, 30)]):
        block(d, bx, by, 90, 34, ang, PALE, width=2)
    d.line([(660, 400), (740, 412)], fill=INK, width=2)
    d.line([(665, 452), (738, 462)], fill=INK, width=2)
    im.save(OUT + "tiner_composition.png")


def fig_action():
    """Ch. 4 — balance, the walking cycle and the definitive moment."""
    im, d = canvas(900, 560)
    d.text((20, 14), "4 — Action: balance, walking, and the moment just AFTER impact",
           fill=INK)
    d.text((20, 34), "Centre of gravity over the supporting foot; draw just before or just after the peak, never at it.",
           fill=BLUE)
    # Walking pair: left arm swings with right leg; hips and shoulders
    # counter-twist; centre-of-gravity line falls over the supporting foot.
    for i, (twist, reach, crouch, lab) in enumerate(
            [(10, 0.3, 0.05, "stride 1: right leg forward"),
             (-12, 0.4, 0.1, "stride 2: left leg forward")]):
        ox = 200 + i * 260
        mannequin(d, ox, 250, 0.72, twist=twist, reach=reach,
                  crouch=crouch, label=lab)
        # Centre-of-gravity plumb line from the pelvis down to the ground.
        d.line([(ox, 290), (ox, 470)], fill=GOLD, width=2)
        d.text((ox - 60, 478), "gravity over support foot", fill=GOLD)
    # Foreshortening: an arm reaching out of the picture plane toward the
    # viewer — the near hand drawn larger, the limb "barrelled" by shading.
    d.text((640, 120), "foreshortening:", fill=INK)
    d.text((640, 138), "near hand drawn larger;", fill=INK)
    d.text((640, 156), "limb barrelled by shading", fill=INK)
    limb(d, (700, 260), (760, 210), 26)
    d.ellipse([742, 178, 792, 228], fill=PALE, outline=INK, width=3)
    d.text((700, 240), "reaching hand", fill=INK)
    # Definitive moment: the same throw drawn just BEFORE and just AFTER
    # the release — at the instant of release the pose is ambiguous.
    d.text((640, 300), "definitive moment:", fill=INK)
    d.text((640, 318), "before / after the throw,", fill=INK)
    d.text((640, 336), "never at the instant of release", fill=INK)
    d.line([(660, 380), (720, 350)], fill=BLUE, width=3)
    d.line([(760, 380), (820, 350)], fill=BLUE, width=3)
    d.text((655, 390), "wind-up", fill=BLUE)
    d.text((755, 390), "follow-through", fill=BLUE)
    im.save(OUT + "tiner_action.png")


def fig_narrative():
    """Ch. 8 — a three-panel strip: establishing shot, viewpoint, marker."""
    im, d = canvas(900, 560)
    d.text((20, 14), "5 — Graphic narrative: establishing shot, single viewpoint, marker",
           fill=INK)
    d.text((20, 34), "Words and pictures in tandem; the reader must know where — and who — they are.",
           fill=BLUE)
    panels = [(40, 90, 260, 380), (320, 90, 260, 380), (600, 90, 260, 380)]
    labels = ["1 — establishing shot: the street,",
              "    the houses, the striped bollard (marker)",
              "2 — same viewpoint: the girl peeps",
              "    round the wall at the guard",
              "3 — her point of view: the guard",
              "    distracted, she runs to freedom"]
    for i, (x, y, w, h) in enumerate(panels):
        d.rectangle([x, y, x + w, y + h], outline=INK, width=3)
        # The marker: a black-and-white striped bollard, repeated so the
        # reader recognises the same street in every panel.
        bx = x + 30
        for s in range(4):
            d.rectangle([bx, y + h - 90 + s * 18, bx + 22,
                         y + h - 72 + s * 18],
                        fill=INK if s % 2 == 0 else PAPER, outline=INK)
        d.text((x + 8, y + h + 10), labels[i * 2], fill=INK)
        d.text((x + 8, y + h + 28), labels[i * 2 + 1], fill=INK)
    # Panel 1: houses + street; panel 2: girl peeping; panel 3: running girl.
    d.polygon([(70, 200), (120, 150), (170, 200)], outline=INK, width=2)
    d.rectangle([75, 200, 165, 260], outline=INK, width=2)
    d.polygon([(180, 210), (220, 170), (260, 210)], outline=INK, width=2)
    d.rectangle([185, 210, 255, 260], outline=INK, width=2)
    mannequin(d, 420, 300, 0.5, twist=10, reach=0.2, crouch=0.3,
              label="")
    mannequin(d, 720, 300, 0.55, twist=20, reach=0.9, crouch=0.2,
              label="")
    d.text((40, 500), "One viewpoint, left-to-right movement: the eye crosses the page naturally.",
           fill=BLUE)
    im.save(OUT + "tiner_narrative.png")


if __name__ == "__main__":
    fig_masses()
    fig_variations()
    fig_composition()
    fig_action()
    fig_narrative()
    print("wrote tiner_masses.png, tiner_variations.png, tiner_composition.png, tiner_action.png, tiner_narrative.png")
