"""Loomis Creative Illustration — Demo 2: line & composition.
Panel A: the seven functions of line in one picture — a line that is
beautiful for itself, divides space, stands for a symbol, defines a
contour, leads the eye, makes a grey by hatching, and designs the page.
Panel B: the fulcrum-lever — a small dark mass far from centre balances
a big light mass near centre. Panel C: Loomis's informal subdivision —
divide unequally, one diagonal per rectangle, never the same shape twice.
Run: python3 loomis_line_composition.py -> loomis_line_composition.png
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 620
img = Image.new("RGB", (W, H), (245, 242, 235))
d = ImageDraw.Draw(img)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
except OSError:
    font = ImageFont.load_default(); small = font
INK = (30, 30, 30)

# ---- Panel A: seven functions of line ----
x0, y0, x1, y1 = 20, 60, 380, 560
d.rectangle([x0, y0, x1, y1], outline=INK, width=2)
d.text((x0, 20), "A. SEVEN FUNCTIONS OF LINE", fill=INK, font=font)
# 1. line for its own beauty: a free sweeping curve
d.line([(40, 500), (120, 380), (220, 470), (330, 340)], fill=INK, width=4)
# 2. line divides space: vertical divider
d.line([(200, 60), (200, 560)], fill=INK, width=2)
# 3. line as symbol: a star / arrow sign
d.polygon([(300, 90), (310, 115), (335, 115), (315, 130), (322, 155), (300, 140), (278, 155), (285, 130), (265, 115), (290, 115)], fill=INK)
# 4. line defines contour: a simple vase profile
d.line([(60, 120), (90, 120), (95, 180), (70, 260), (95, 320), (90, 330), (60, 330)], fill=INK, width=3)
# 5. line leads the eye: dotted path into the picture
for i in range(12):
    px = 230 + i * 10; py = 200 + i * 12
    d.ellipse([px, py, px + 5, py + 5], fill=INK)
# 6. line makes a grey: hatching block
for i in range(10):
    d.line([(250 + i * 10, 380), (250 + i * 10, 450)], fill=INK, width=2)
d.text((250, 460), "hatching = grey", fill=INK, font=small)
# 7. line designs: the frame + diagonal of the panel itself
d.line([(x0, y0), (x1, y1)], fill=(180, 60, 60), width=2)
d.text((40, 530), "1 beauty  2 divide  3 symbol  4 contour", fill=INK, font=small)
d.text((40, 550), "5 lead eye  6 grey  7 design", fill=INK, font=small)

# ---- Panel B: fulcrum-lever balance ----
x0, y0, x1, y1 = 420, 60, 780, 560
d.rectangle([x0, y0, x1, y1], outline=INK, width=2)
d.text((x0, 20), "B. FULCRUM-LEVER BALANCE", fill=INK, font=font)
cx = 600  # fulcrum = centre
d.line([(cx, 120), (cx, 500)], fill=(150, 150, 150), width=2)
d.text((cx - 45, 505), "fulcrum", fill=INK, font=small)
# big light mass near centre (left), small dark mass far from centre (right)
d.rectangle([500, 200, 590, 330], fill=(200, 200, 200), outline=INK, width=2)
d.text((505, 340), "big, light, near", fill=INK, font=small)
d.rectangle([700, 240, 750, 290], fill=INK)
d.text((690, 300), "small, dark, far", fill=INK, font=small)
d.text((440, 420), "A small weight far from the middle", fill=INK, font=small)
d.text((440, 445), "balances a heavy one near it.", fill=INK, font=small)

# ---- Panel C: informal subdivision ----
x0, y0, x1, y1 = 820, 60, 1180, 560
d.rectangle([x0, y0, x1, y1], outline=INK, width=2)
d.text((x0, 20), "C. INFORMAL SUBDIVISION", fill=INK, font=font)
# Loomis's recipe: first an unequal vertical cut (not 1/2, 1/3 or 1/4),
# then the full diagonal, then a horizontal through their crossing,
# then one diagonal per new rectangle only.
d.line([(940, 60), (940, 560)], fill=INK, width=2)          # unequal cut
d.line([(820, 60), (1180, 560)], fill=INK, width=2)         # full diagonal
ix, iy = 940, 60 + (940 - 820) * (500 / 360)                 # crossing point
d.line([(820, int(iy)), (1180, int(iy))], fill=INK, width=2)  # horizontal
d.line([(820, 60), (940, int(iy))], fill=(180, 60, 60), width=2)   # one diagonal
d.line([(940, int(iy)), (1180, 560)], fill=(180, 60, 60), width=2) # one diagonal
d.ellipse([ix - 5, iy - 5, ix + 5, iy + 5], fill=(180, 60, 60))
d.text((840, 530), "no two spaces alike", fill=INK, font=small)

img.save("loomis_line_composition.png")
print("wrote loomis_line_composition.png", img.size)
