"""Five Shapes demo — after Tom Richmond, The MAD Art of Caricature (2011).

The face reduces to five simple shapes: HEAD SHAPE, EYES, NOSE, MOUTH
(the book counts the two eyes as one shape-unit; the fifth shape is the
head shape itself — the "Alpha Shape" — plus eyes, nose, mouth and the
ear/upper-head mass is treated through the head outline; here we draw
head, eye-pair, nose, mouth as the four visible units and show how the
THREE RELATIONSHIPS — size, distance, angle — change the face.

Each panel: same shapes, different relationships. No detail, only the
shapes — Richmond's point is that the caricature lives in the
relationships, not the rendering.
"""
from PIL import Image, ImageDraw

W, H = 1500, 500
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)

def face(cx, cy, s, eye_dx, eye_w, nose_len, mouth_w, tilt, label):
    """Draw a five-shape face centred at (cx, cy), scale s.
    eye_dx: half-distance between eye centres (classic = 1 eye width apart).
    tilt: angle of the eye line in degrees (positive = right eye higher)."""
    import math
    # head shape (alpha shape): ellipse
    d.ellipse([cx - 0.55 * s, cy - 0.7 * s, cx + 0.55 * s, cy + 0.7 * s],
              outline="black", width=4)
    # eyes (one shape-unit): two ellipses on a tilted line
    t = math.radians(tilt)
    for sign in (-1, 1):
        ex = cx + sign * eye_dx
        ey = cy - 0.15 * s + sign * math.tan(t) * eye_dx
        d.ellipse([ex - eye_w / 2, ey - 0.12 * s, ex + eye_w / 2, ey + 0.12 * s],
                  outline="black", width=3)
        d.ellipse([ex - 0.03 * s, ey - 0.03 * s, ex + 0.03 * s, ey + 0.03 * s],
                  fill="black")
    # nose: quadrilateral (root narrower than end, classic)
    ny0 = cy - 0.05 * s
    d.polygon([(cx - 0.10 * s, ny0), (cx + 0.10 * s, ny0),
               (cx + 0.16 * s, ny0 + nose_len), (cx - 0.16 * s, ny0 + nose_len)],
              outline="black")
    # mouth: simple curved line, width mouth_w
    d.arc([cx - mouth_w / 2, cy + 0.30 * s, cx + mouth_w / 2, cy + 0.55 * s],
          start=20, end=160, fill="black", width=3)
    d.text((cx - 110, cy + 0.78 * s), label, fill="black")

# classic proportions: head 5 eye-widths wide; 1 eye width between eyes
s = 220
face(250, 200, s, eye_dx=0.22 * s, eye_w=0.20 * s, nose_len=0.28 * s,
     mouth_w=0.35 * s, tilt=0, label="CLASSIC (in-betweener)")
face(750, 200, s, eye_dx=0.34 * s, eye_w=0.16 * s, nose_len=0.20 * s,
     mouth_w=0.45 * s, tilt=-6, label="WIDE-SET EYES / SHORT NOSE")
face(1250, 200, s, eye_dx=0.13 * s, eye_w=0.24 * s, nose_len=0.42 * s,
     mouth_w=0.22 * s, tilt=8, label="CLOSE EYES / LONG NOSE")

img.save("five_shapes.png")
print("saved five_shapes.png", img.size)
