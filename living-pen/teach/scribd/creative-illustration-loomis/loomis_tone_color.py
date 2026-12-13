"""Loomis Creative Illustration — Demo 3: tone plans, key, and toned colour.
Panel A: the four basic tonal plans as thumbnails — light mass on dark,
dark mass on light, light-and-dark pattern broken into bits, and a
low-contrast grey plan. Panel B: one red, toned through eight values —
never pure colour as shadow, never white-diluted colour as light.
Panel C: the same red square on a grey field vs on a light field —
grey neighbours make the colour look brighter (Loomis: if a colour will
not go brighter, grey the colours around it).
Run: python3 loomis_tone_color.py -> loomis_tone_color.png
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

d.text((20, 15), "A. FOUR TONAL PLANS (thumbnails — plan the pattern before the picture)", fill=INK, font=font)
plans = [
    ("light mass on dark", (40, 40, 40), (230, 230, 230)),
    ("dark mass on light", (230, 230, 230), (40, 40, 40)),
    ("broken bits", None, None),
    ("low-contrast grey", (170, 170, 170), (200, 200, 200)),
]
for i, (label, bg, fg) in enumerate(plans):
    x = 20 + i * 290; y = 55
    if bg is not None:
        d.rectangle([x, y, x + 260, y + 150], fill=bg, outline=INK)
        d.ellipse([x + 70, y + 30, x + 190, y + 120], fill=fg)
    else:
        d.rectangle([x, y, x + 260, y + 150], fill=(200, 200, 200), outline=INK)
        import random
        random.seed(7)
        for _ in range(26):
            px = x + random.randint(5, 240); py = y + random.randint(5, 130)
            v = random.choice([40, 120, 230])
            d.rectangle([px, py, px + 22, py + 16], fill=(v, v, v))
    d.text((x, y + 160), label, fill=INK, font=small)

# ---- Panel B: one hue toned through eight values ----
d.text((20, 260), "B. ONE HUE, TONED THROUGH EIGHT VALUES (colour is tone first)", fill=INK, font=font)
base = (200, 40, 30)  # a red
for i in range(8):
    t = i / 7.0
    # tone it down toward a dark chromatic shadow, never toward pure
    # colour-as-shadow and never just white-diluted; keep hue identity.
    r = int(base[0] * (1 - t * 0.85) + 20 * t)
    g = int(base[1] * (1 - t * 0.85) + 15 * t)
    b = int(base[2] * (1 - t * 0.85) + 15 * t)
    # lift the light end with warmth, not plain white
    if i < 2:
        r = min(255, r + 25); g = g + 12
    x = 20 + i * 145
    d.rectangle([x, 300, x + 130, 400], fill=(r, g, b), outline=INK)
    d.text((x + 40, 410), f"v{i + 1}", fill=INK, font=small)
d.text((20, 440), "Shadow is the same colour, darker and greyer — not the pure tube colour.", fill=INK, font=small)

# ---- Panel C: grey neighbours brighten a colour ----
d.text((20, 480), "C. GREY THE NEIGHBOURS AND THE COLOUR LOOKS BRIGHTER", fill=INK, font=font)
d.rectangle([20, 515, 580, 600], fill=(225, 225, 225))
d.rectangle([250, 530, 350, 585], fill=base)
d.text((370, 545), "red on light grey", fill=INK, font=small)
d.rectangle([620, 515, 1180, 600], fill=(120, 120, 120))
d.rectangle([850, 530, 950, 585], fill=base)
d.text((970, 545), "same red on mid grey — looks brighter", fill=INK, font=small)

img.save("loomis_tone_color.png")
print("wrote loomis_tone_color.png", img.size)
