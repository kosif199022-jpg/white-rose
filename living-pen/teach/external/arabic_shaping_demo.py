"""Arabic shaping demo for Living Pen — written from scratch for this lesson.

Two paths, same correct picture:
  1. Manual path (no shaper in the renderer): reshape + bidi, then draw.
  2. Native path (Pillow built with libraqm / HarfBuzz): draw the logical
     string directly and let the shaper do the work.

Run:  teach/.venv-demos/bin/python arabic_shaping_demo.py
       (arabic-reshaper + python-bidi live in teach/.venv-demos;
        the old /tmp/arabic-venv path is gone — /tmp is ephemeral)
"""
import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf"
OUT = "/home/hatch/workspace/living-pen-build/teach/external/arabic-shaping-demo.png"

TEXT = "اللغة العربية رائعة"          # logical order, as the user types it
MIXED = "القلم الحي 2026 يكتب بالعربية"  # Arabic + digits: tests bidi

# --- Path 1: reshape then reorder to visual order -------------------------
reshaped = arabic_reshaper.reshape(TEXT)
visual = get_display(reshaped)
reshaped_mixed = arabic_reshaper.reshape(MIXED)
visual_mixed = get_display(reshaped_mixed)

print("logical :", TEXT)
print("reshaped:", reshaped)
print("visual  :", visual)
print("reshaped codepoints:", [hex(ord(c)) for c in reshaped[:4]])
print("mixed visual:", visual_mixed)

# --- Render: manual path on top, native (raqm) path below -----------------
img = Image.new("RGB", (900, 320), "white")
draw = ImageDraw.Draw(img)
font_big = ImageFont.truetype(FONT, 64)
font_small = ImageFont.truetype(FONT, 40)
font_label = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 32)

draw.text((20, 20), "manual: reshape + bidi", fill="gray", font=font_label)
draw.text((20, 70), visual, fill="black", font=font_big)
draw.text((20, 160), "native: raqm / HarfBuzz", fill="gray", font=font_label)
draw.text((20, 210), TEXT, fill="black", font=font_big, direction="rtl", language="ar")

img.save(OUT)
print("saved:", OUT)

# --- Sanity checks ---------------------------------------------------------
assert reshaped != TEXT, "reshaping must change the codepoints"
assert all(0xFB50 <= ord(c) <= 0xFEFF or not c.isalpha() or ord(c) < 0x0600
           for c in reshaped if c.strip()), "reshaped letters should be presentation forms"
assert visual != reshaped, "bidi must reorder the string"
print("checks passed: reshaping changed codepoints, bidi reordered the string")
