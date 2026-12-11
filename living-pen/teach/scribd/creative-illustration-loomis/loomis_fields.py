"""Loomis, Creative Illustration, Part Six — Fields demo.

Panel A: an outdoor poster — horizontal 20x42 shape, diagonal
arrangement, one simple tonal plan (light mass vs dark), and the
sheet grid overlaid: the girl's face is kept whole inside a single
sheet, never cut by a sheet edge (Loomis pp. 245-252).
Panel B: a book jacket — title space first (more important than the
illustrative space), flat postery treatment, yellow (carries
farthest) with red and black, large head, half figure (pp. 266-267).
Panel C: a calendar picture — soothing, harmonious, related colour,
a dream landscape to escape into, built on the four-value plan
(pp. 259-264).

Run: python3 loomis_fields.py  ->  loomis_fields.png
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 900
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
try:
    font_big = ImageFont.truetype("DejaVuSans-Bold.ttf", 34)
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 20)
    font_small = ImageFont.truetype("DejaVuSans.ttf", 15)
except OSError:
    font_big = ImageFont.load_default()
    font = ImageFont.load_default()
    font_small = ImageFont.load_default()

# ---------------- Panel A: outdoor poster (top, full width) ----------------
ax0, ay0, ax1, ay1 = 20, 20, 1180, 380
d.rectangle([ax0, ay0, ax1, ay1], fill=(233, 226, 205))
# Diagonal arrangement: dark mass sweeping up left-to-right.
d.polygon([(ax0, ay1), (ax0, 250), (700, ay0), (1180, ay0), (1180, 150),
           (520, ay1)], fill=(38, 52, 74))
# Light mass (the girl / product) against the dark.
d.ellipse([880, 90, 1080, 290], fill=(246, 222, 190))          # face
d.ellipse([900, 120, 940, 150], fill=(30, 30, 30))             # hair
d.ellipse([1010, 120, 1050, 150], fill=(30, 30, 30))
d.arc([930, 190, 1030, 260], 20, 160, fill=(150, 60, 50), width=6)
d.rectangle([930, 290, 1030, ay1], fill=(196, 52, 40))          # red dress
# Product bottle, big and simple, bottom-left of the dark mass.
d.rectangle([150, 230, 210, 350], fill=(30, 110, 60))
d.rectangle([165, 200, 195, 230], fill=(30, 110, 60))
d.text((240, 300), "AS SWEET AS YOU LIKE IT", fill=(255, 255, 255),
       font=font_big)
# Sheet grid: two full sheets + a half sheet on top; face sits whole
# inside the lower-right sheet (never cut by a sheet edge).
d.line([ax0, 200, ax1, 200], fill=(200, 0, 0), width=2)
d.line([600, ay0, 600, ay1], fill=(200, 0, 0), width=2)
d.text((30, 30), "POSTER 20 x 42 — sheet seams in red; face whole in one sheet",
       fill=(200, 0, 0), font=font_small)
d.text((30, ay1 - 24), "A: ten-second read — diagonal, one tonal plan, few words",
       fill=(60, 60, 60), font=font_small)

# ---------------- Panel B: book jacket (bottom left) ----------------
bx0, by0, bx1, by1 = 20, 400, 560, 880
d.rectangle([bx0, by0, bx1, by1], fill=(244, 196, 30))  # yellow carries farthest
d.rectangle([bx0, by0, bx1, by0 + 110], fill=(20, 20, 20))
d.text((bx0 + 20, by0 + 25), "THE QUESTION BOX", fill=(255, 255, 255),
       font=font_big)
# Large head, half figure — flat postery treatment, few values.
d.ellipse([200, 560, 380, 740], fill=(246, 222, 190))
d.ellipse([200, 560, 380, 640], fill=(30, 30, 30))
d.rectangle([230, 740, 350, by1], fill=(196, 52, 40))
d.text((bx0 + 20, by1 - 60), "B: jacket — title first, flat, one primary",
       fill=(60, 60, 60), font=font_small)

# ---------------- Panel C: calendar (bottom right) ----------------
cx0, cy0, cx1, cy1 = 580, 400, 1180, 880
# Soothing related scheme: soft blues and muted greens, dream landscape.
d.rectangle([cx0, cy0, cx1, cy1], fill=(168, 196, 214))
d.ellipse([cx0 + 60, cy0 + 40, cx0 + 190, cy0 + 170], fill=(240, 228, 180))
d.polygon([(cx0, cy1), (cx0 + 200, cy0 + 220), (cx0 + 420, cy1)],
          fill=(110, 140, 120))
d.polygon([(cx0 + 250, cy1), (cx0 + 430, cy0 + 260), (cx0 + 600, cy1)],
          fill=(90, 125, 105))
d.rectangle([cx0 + 430, cy0 + 300, cx0 + 500, cy0 + 380], fill=(226, 214, 190))
d.polygon([(cx0 + 420, cy0 + 300), (cx0 + 465, cy0 + 260),
           (cx0 + 510, cy0 + 300)], fill=(150, 90, 80))
d.rectangle([cx0, cy1 - 90, cx1, cy1], fill=(70, 100, 90))
d.text((cx0 + 20, cy1 - 60), "C: calendar — soothing, related colour, escape",
       fill=(255, 255, 255), font=font_small)

img.save("loomis_fields.png")
print("wrote loomis_fields.png", img.size)
