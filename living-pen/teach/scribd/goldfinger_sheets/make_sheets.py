#!/usr/bin/env python3
"""Build 3x-upscaled contact sheets from Goldfinger thumbnails.
6 pages per sheet (3 cols x 2 rows), each page 252x348 -> 756x1044.
Sheet ~2288x2148 with page-number labels. Sheets numbered by slice.
Usage: python3 make_sheets.py [start_page] [end_page]
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont

SRC = os.path.expanduser("~/workspace/living-pen-build/teach/scribd/goldfinger_pages")
OUT = os.path.expanduser("~/workspace/living-pen-build/teach/scribd/goldfinger_sheets")
os.makedirs(OUT, exist_ok=True)
try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36)
except Exception:
    FONT = ImageFont.load_default()

PER = 6
COLS, ROWS = 3, 2
PW, PH = 756, 1044
PAD = 10
LAB = 50

def sheet(pages):
    W = COLS * PW + (COLS + 1) * PAD
    H = ROWS * (PH + LAB) + (ROWS + 1) * PAD
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)
    for i, p in enumerate(pages):
        r, c = divmod(i, COLS)
        x = PAD + c * (PW + PAD)
        y = PAD + r * (PH + LAB + PAD)
        fn = os.path.join(SRC, f"{p:03d}.jpg")
        if os.path.exists(fn):
            im = Image.open(fn).convert("RGB").resize((PW, PH), Image.LANCZOS)
            img.paste(im, (x, y + LAB))
            d.text((x + PW // 2, y + LAB // 2), f"PAGE {p}", font=FONT,
                   fill=(200, 0, 0), anchor="mm")
        else:
            d.rectangle([x, y + LAB, x + PW, y + LAB + PH], outline=(200, 0, 0), width=4)
            d.text((x + PW // 2, y + LAB + PH // 2), f"PAGE {p} MISSING",
                   font=FONT, fill=(200, 0, 0), anchor="mm")
    return img

if __name__ == "__main__":
    start = int(sys.argv[1]) if len(sys.argv) > 1 else 9
    end = int(sys.argv[2]) if len(sys.argv) > 2 else 350
    pages = list(range(start, end + 1))
    for s in range(0, len(pages), PER):
        chunk = pages[s:s + PER]
        name = f"sheet_{chunk[0]:03d}_{chunk[-1]:03d}.png"
        path = os.path.join(OUT, name)
        if not os.path.exists(path):
            sheet(chunk).save(path)
            print("wrote", name)
        else:
            print("exists", name)
    print("done")
