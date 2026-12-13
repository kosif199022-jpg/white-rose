"""Alpha head shape + Law of Constant Mass + T-Shape — after Tom Richmond.

Head shape is the "Alpha Shape": the single most powerful element.
Law of Constant Mass: the head has only so much mass — widen it and the
top/bottom must shrink; lengthen it and it must narrow (the rubber-sheet
idea). The T-Shape (eyes + nose as one contoured capital T) sits inside
the head shape; the two together are the foundation of the caricature.
"""
from PIL import Image, ImageDraw

W, H = 1500, 560
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)

def head(cx, cy, rx, ry, label, t_wide, t_long, t_tall):
    """rx, ry: head half-width / half-height. T-shape drawn inside."""
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline="black", width=4)
    # T-shape: horizontal bar = eyes, stem = nose (red)
    ey = cy - 0.15 * ry
    d.line([cx - t_wide, ey, cx + t_wide, ey], fill="red", width=6)
    d.line([cx, ey, cx, ey + t_long], fill="red", width=6)
    d.ellipse([cx - 0.10 * rx, ey - 0.08 * ry, cx + 0.10 * rx, ey + 0.08 * ry],
              outline="red", width=3)
    d.text((cx - 120, cy + ry + 12), label, fill="black")

# same "mass" (area ~ pi*rx*ry kept roughly constant): wide <-> short, tall <-> narrow
head(250, 220, 130, 170, "CLASSIC OVAL", 70, 90, 170)
head(750, 220, 185, 120, "WIDE -> SHORTER (mass moved sideways)", 110, 60, 120)
head(1250, 220, 95, 225, "TALL -> NARROWER (mass moved vertical)", 45, 130, 225)

d.text((20, 520), "Red = T-Shape (eyes + nose). Stretch the head and the T must react: action and reaction.",
       fill="black")
img.save("alpha_head.png")
print("saved alpha_head.png", img.size)
