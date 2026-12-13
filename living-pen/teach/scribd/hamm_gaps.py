"""Hamm gap-fill figures — Drawing the Head and Figure (Scribd 787963839).

Rebuilds the construction devices found only in the previously unread gaps:
female/male profile sequences, the double triangle, the hand (side trapezoid
+ palm "M"), leg construction, the shoe trapezoid, and sleeve tension/crush.
Original Pillow drawings implementing the book's constructions, not copies
of the book's illustrations. Run: python3 hamm_gaps.py  (exit 0 on success)
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
INK = (30, 30, 30)
RED = (178, 34, 34)
BLUE = (30, 80, 160)
GREY = (150, 150, 150)
LIGHT = (235, 235, 225)


def canvas(w, h):
    img = Image.new("RGB", (w, h), (255, 255, 250))
    return img, ImageDraw.Draw(img)


def label(d, xy, text, fill=INK):
    d.text(xy, text, fill=fill)


def profile_figure(path):
    img, d = canvas(1100, 520)
    label(d, (20, 10), "Female profile: square divided in fourths (9 steps)", fill=RED)
    # square with quarter divisions
    x0, y0, s = 60, 60, 360
    d.rectangle([x0, y0, x0 + s, y0 + s], outline=INK, width=2)
    for i in (1, 2, 3):
        d.line([x0 + s * i / 4, y0, x0 + s * i / 4, y0 + s], fill=GREY)
        d.line([x0, y0 + s * i / 4, x0 + s, y0 + s * i / 4], fill=GREY)
    # nose just inside square above centre, eye line just above centre
    cx, cy = x0 + s / 2, y0 + s / 2
    d.line([x0 + 30, cy - 40, x0 + 90, cy - 10, x0 + 60, cy + 30], fill=INK, width=2)  # nose
    d.polygon([(x0 + 150, cy - 60), (x0 + 230, cy - 60), (x0 + 190, cy - 30)], outline=INK)  # eye arrowhead
    d.polygon([(x0 + 150, cy + 70), (x0 + 220, cy + 70), (x0 + 185, cy + 95)], outline=INK)  # mouth arrowhead
    d.arc([x0 + 250, y0 + 40, x0 + 350, y0 + 200], 270, 90, fill=INK, width=2)  # brow/ear hint
    label(d, (x0, y0 + s + 12), "nose inside square, above centre; eye line just above centre;")
    label(d, (x0, y0 + s + 32), "eye + mouth as arrowheads; jaw from line d in fourths.")
    # male rectangle, 1/8 deeper than wide
    label(d, (600, 10), "Male profile: rectangle 1/8 deeper than wide (12 steps)", fill=RED)
    rx0, ry0, rw, rh = 640, 60, 300, 338
    d.rectangle([rx0, ry0, rx0 + rw, ry0 + rh], outline=INK, width=2)
    d.line([rx0, ry0 + rh / 2, rx0 + rw, ry0 + rh / 2], fill=GREY)
    d.line([rx0 + rw / 2, ry0, rx0 + rw / 2, ry0 + rh], fill=GREY)
    # nose line ~1 rectangle height, root just above halfway
    d.line([rx0 + 20, ry0 + rh / 2 - 10, rx0 + 80, ry0 + rh / 2 + 60, rx0 + 40, ry0 + rh / 2 + 110], fill=INK, width=2)
    d.polygon([(rx0 + 130, ry0 + rh / 2 - 30), (rx0 + 200, ry0 + rh / 2 - 30), (rx0 + 165, ry0 + rh / 2)], outline=INK)
    d.line([rx0 + 130, ry0 + rh / 2 + 90, rx0 + 210, ry0 + rh / 2 + 90], fill=INK, width=2)  # lip line
    label(d, (rx0, ry0 + rh + 12), "nose height = lip-to-chin; upper lip half of that;")
    label(d, (rx0, ry0 + rh + 32), "brow triangle outside, lip triangle inside perpendicular.")
    label(d, (20, 480), "Profile built on a curve (A), not a straight line (B) — upper lip sits in front of the brow-to-chin line.", fill=BLUE)
    img.save(path)


def double_triangle(path):
    img, d = canvas(1100, 560)
    label(d, (20, 10), "Double triangle: 8-head figure from neck pit x to floor", fill=RED)
    x0, top, bot, unit = 330, 50, 510, 57
    # head-unit ruler
    for i in range(9):
        y = top + i * unit
        d.line([x0 - 260, y, x0 - 240, y], fill=INK, width=2)
        label(d, (x0 - 235, y - 7), str(i))
    # two overlapping triangles, apexes at neck pit and crotch
    neck_y = top + unit  # shoulder line slightly above neck pit; pit at 1 head
    hip_y = top + 4 * unit
    d.line([x0 - 110, neck_y, x0 + 110, neck_y], fill=INK, width=2)  # shoulder line
    d.line([x0 - 110, hip_y, x0 + 110, hip_y], fill=INK, width=2)   # hip line
    d.polygon([(x0, neck_y), (x0 - 110, hip_y), (x0 + 110, hip_y)], outline=BLUE)
    d.polygon([(x0, hip_y), (x0 - 110, neck_y), (x0 + 110, neck_y)], outline=BLUE)
    d.ellipse([x0 - 25, top - 25, x0 + 25, top + 25], outline=INK, width=2)  # head
    d.text((x0 + 8, neck_y - 8), "x", fill=RED)
    label(d, (x0 + 130, neck_y - 7), "shoulder line, x = neck pit")
    label(d, (x0 + 130, hip_y - 7), "hip line at 4 heads")
    label(d, (x0 + 130, top + 6 * unit - 7), "straight knee just above 6th marker")
    label(d, (x0 + 130, top + 2 * unit - 7), "nipples at 2nd marker")
    # T principle inset
    label(d, (700, 60), "Principle of the T: nearer lines pass in front", fill=RED)
    d.line([720, 120, 900, 120], fill=INK, width=3)   # crossbar (near)
    d.line([810, 120, 810, 260], fill=GREY, width=3)  # stem (behind)
    d.line([760, 300, 940, 300], fill=INK, width=2)
    d.line([850, 300, 850, 420], fill=GREY, width=2)
    label(d, (700, 440), "Stem seems to go behind the crossbar at any tilt;")
    label(d, (700, 460), "forward parts (head, shoulders, knees) have lines going behind them.")
    label(d, (20, 530), "Weight on one leg tilts shoulder + hip lines toward each other on that side.", fill=BLUE)
    img.save(path)


def hand_leg(path):
    img, d = canvas(1100, 560)
    label(d, (20, 10), "Hand: side trapezoid + palm 'M' creases", fill=RED)
    # side-view trapezoid
    d.polygon([(60, 120), (380, 90), (380, 210), (60, 230)], outline=INK, width=2)
    d.line([60, 120, 60, 230], fill=INK, width=2)
    d.line([40, 150, 60, 150], fill=GREY, width=2)  # wrist step-down
    label(d, (60, 250), "tapering trapezoid, thicker on little-finger side;")
    label(d, (60, 270), "step-down wrist -> hand; small trapezoid wrist -> little finger = half hand.")
    # palm M
    label(d, (560, 10), "Palm: four pads + big 'M' of creases 1, 2, 4 (3 optional)", fill=RED)
    d.rounded_rectangle([600, 80, 900, 380], radius=40, outline=INK, width=2)
    d.line([640, 300, 700, 180, 760, 300, 820, 180, 880, 300], fill=BLUE, width=2)  # M
    d.ellipse([620, 240, 680, 320], outline=INK)   # thumb pad A
    d.ellipse([700, 320, 860, 360], outline=INK)   # knuckle pad D
    label(d, (600, 400), "A thumb pad most prominent; D under knuckles next; B, C flattest.")
    label(d, (600, 420), "Wrist centre points to crease 1; top of M frames index root.")
    # leg construction
    label(d, (20, 320), "Leg: vertical to ball of foot + oblique to crotch", fill=RED)
    d.line([180, 360, 180, 540], fill=INK, width=2)      # vertical
    d.line([180, 540, 330, 360], fill=GREY, width=2)     # oblique to crotch
    d.line([120, 450, 240, 450], fill=BLUE, width=2)      # knee line halfway
    d.line([120, 495, 240, 495], fill=BLUE, width=2)      # ankle line quarter up
    d.ellipse([160, 430, 200, 470], outline=INK)          # knee oval
    label(d, (260, 440), "knee halfway; ankle line 1/4 up from floor;")
    label(d, (260, 460), "same 4th above knee = outer-thigh bulge start;")
    label(d, (260, 480), "inside calf stops 1/4 up from inside ankle;")
    label(d, (260, 500), "upper + lower leg sections STAGGER — never straight up and down.")
    img.save(path)


def shoe_sleeve(path):
    img, d = canvas(1100, 560)
    label(d, (20, 10), "Shoe: trapezoid block-in over the foot", fill=RED)
    d.polygon([(80, 200), (420, 140), (460, 260), (80, 260)], outline=INK, width=2)  # trapezoid
    d.arc([380, 150, 470, 260], 270, 90, fill=INK, width=2)  # heel
    d.line([150, 140, 150, 260], fill=GREY)  # ankle line
    d.line([200, 200, 300, 200], fill=BLUE, width=2)  # laced V hint
    label(d, (80, 290), "base swings outside; arch as wide as leg is thick;")
    label(d, (80, 310), "laced V point ~halfway to toe; ball leaves ground ~1/2 length, heel ~1/4;")
    label(d, (80, 330), "top plane of toe disappears at the instep (eye-level above).")
    # sleeve tension / crush
    label(d, (600, 10), "Sleeve folds: tension at the seam, crush opposite", fill=RED)
    d.ellipse([640, 80, 900, 200], outline=INK, width=2)  # circular seam
    d.line([640, 140, 760, 140], fill=RED, width=3)
    label(d, (640, 210), "TENSION", fill=RED)
    d.line([820, 140, 900, 140], fill=BLUE, width=3)
    label(d, (820, 210), "CRUSH", fill=BLUE)
    d.arc([700, 240, 840, 380], 0, 180, fill=INK, width=2)  # curve-and-tuck ellipse
    d.line([700, 310, 840, 310], fill=INK, width=2)
    label(d, (600, 400), "Curve-and-tuck fold: top curve tucks into the bottom coming up;")
    label(d, (600, 420), "secondary slashes either side take the same sweep.")
    label(d, (600, 460), "Arm raised -> tension + crush more severe; cuff edge pulled back.", fill=BLUE)
    label(d, (20, 480), "Avoid monotonous, belaboured folds: more breaks in the outline, more variety in line thickness.", fill=BLUE)
    img.save(path)


def main():
    jobs = [
        ("hamm_gap_profiles.png", profile_figure),
        ("hamm_gap_doubletriangle.png", double_triangle),
        ("hamm_gap_hand_leg.png", hand_leg),
        ("hamm_gap_shoe_sleeve.png", shoe_sleeve),
    ]
    for name, fn in jobs:
        fn(os.path.join(HERE, name))
        print("wrote", name)
    print("OK: 4 gap figures")


if __name__ == "__main__":
    main()
