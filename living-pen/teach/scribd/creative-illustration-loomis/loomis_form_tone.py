"""Loomis Creative Illustration — Demo 1: the Form Principle + Tone.
Draws a sphere and a cylinder with the four tone bands Loomis insists on:
light, halftone, shadow, reflected light — plus the dark "ridge" where the
shadow is darkest nearest the light. Also shows KEY: the same form played
in a high key and a low key (whole value range shifted, relationships kept).
Run: python3 loomis_form_tone.py  -> writes loomis_form_tone.png
"""
from PIL import Image, ImageDraw, ImageFont
import math

W, H = 1200, 620
img = Image.new("RGB", (W, H), (245, 242, 235))
d = ImageDraw.Draw(img)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
except OSError:
    font = ImageFont.load_default(); small = font


def tone_bands(cx, cy, r, key_shift=0):
    """Shade a sphere by horizontal bands of the form principle.

    Light comes from upper left. Value of a surface point follows the
    angle to the light; the shadow side never goes to flat black because
    reflected light lifts it, and the darkest shadow sits right at the
    terminator (the 'ridge'), not at the far edge.
    """
    for y in range(cy - r, cy + r):
        for x in range(cx - r, cx + r):
            dx, dy = x - cx, y - cy
            if dx * dx + dy * dy > r * r:
                continue
            # normal of sphere surface (z out of page)
            nx, ny = dx / r, dy / r
            nz = math.sqrt(max(0.0, 1 - nx * nx - ny * ny))
            # light direction: upper-left, slightly toward viewer
            lx, ly, lz = -0.55, -0.55, 0.62
            dot = nx * lx + ny * ly + nz * lz
            if dot > 0.55:
                v = 235  # light
            elif dot > 0.12:
                v = 185  # halftone
            elif dot > -0.25:
                v = 70   # shadow — darkest near the terminator (ridge)
            elif dot > -0.55:
                v = 105  # reflected light lifts the shadow
            else:
                v = 88   # far shadow, still not black
            v = max(20, min(245, v + key_shift))
            img.putpixel((x, y), (v, v, v))


def cylinder(x0, y0, x1, y1, key_shift=0):
    for x in range(x0, x1):
        t = (x - x0) / max(1, (x1 - x0))
        # light from left: bright at left, ridge, then reflected lift
        if t < 0.25:
            v = 235
        elif t < 0.45:
            v = 185
        elif t < 0.60:
            v = 70
        elif t < 0.80:
            v = 105
        else:
            v = 88
        v = max(20, min(245, v + key_shift))
        d.rectangle([x, y0, x, y1], fill=(v, v, v))


d.text((30, 18), "THE FORM PRINCIPLE — light / halftone / shadow / reflected light", fill=(30, 30, 30), font=font)
tone_bands(220, 330, 150)
d.text((120, 510), "sphere, light upper-left", fill=(30, 30, 30), font=small)
d.text((330, 200), "ridge: darkest shadow", fill=(30, 30, 30), font=small)
d.text((330, 225), "sits next to the light", fill=(30, 30, 30), font=small)
d.line([(330, 215), (300, 300)], fill=(30, 30, 30), width=2)
d.text((330, 300), "reflected light lifts", fill=(30, 30, 30), font=small)
d.text((330, 325), "the shadow — never flat black", fill=(30, 30, 30), font=small)
d.line([(330, 315), (300, 400)], fill=(30, 30, 30), width=2)

cylinder(560, 200, 800, 460)
d.text((560, 510), "cylinder: same four bands", fill=(30, 30, 30), font=small)

# KEY: same sphere, high key (+40) and low key (-45) — relationships kept
tone_bands(980, 270, 95, key_shift=40)
d.text((890, 390), "HIGH KEY", fill=(30, 30, 30), font=small)
tone_bands(980, 480, 95, key_shift=-45)
d.text((895, 585), "LOW KEY", fill=(30, 30, 30), font=small)

img.save("loomis_form_tone.png")
print("wrote loomis_form_tone.png", img.size)
