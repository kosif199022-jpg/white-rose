#!/usr/bin/env python3
"""Living Pen — character turnaround sheet generator (360-degree character sheet).

Draws one character in four canonical views (front / back / left / right)
with identical proportions, identical palette and shared alignment lines.
Run:  python3 character_sheet.py
Out:  character_sheet_360.png  (1600x900, four panels + palette swatches)
Requires: Pillow
"""
from PIL import Image, ImageDraw, ImageFont

# ---- Identity list (قائمة الهوية الثابتة): one source of truth ----
IDENTITY = {
    "name": "Character 360",
    "head_unit": 64,          # 1 head = 64 px; total height = 7.5 heads
    "total_heads": 7.5,
    "skin": (232, 190, 158),
    "skin_shadow": (198, 150, 118),
    "hair": (58, 38, 28),     # dark brown, slicked back
    "coat": (52, 52, 58),     # charcoal grey tailored suit
    "coat_dark": (36, 36, 42),
    "shirt": (245, 245, 240),
    "boots": (122, 30, 30),   # red boots
    "freckle": (150, 100, 70),
}

W, H = 1600, 900
BG = (248, 247, 243)


def font(size):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def draw_figure(d, cx, top, u, view):
    """Draw a stylised figure, height = 7.5 head-units, at centre x=cx.
    view: 'front' | 'back' | 'left' | 'right'. Same measurements in all views."""
    skin, hair = IDENTITY["skin"], IDENTITY["hair"]
    coat, dark = IDENTITY["coat"], IDENTITY["coat_dark"]
    y = top
    head_h, head_w = u, int(u * 0.78)
    # Head
    d.ellipse([cx - head_w // 2, y, cx + head_w // 2, y + head_h], fill=skin, outline=dark)
    # Hair: slicked back — full cap in back view, fringe swept back in others
    if view == "back":
        d.ellipse([cx - head_w // 2, y, cx + head_w // 2, y + int(head_h * 0.85)],
                  fill=hair)
    else:
        d.pieslice([cx - head_w // 2, y - 4, cx + head_w // 2, y + int(head_h * 0.55)],
                   180, 360, fill=hair)
        if view in ("left", "right"):  # profile nose
            nx = cx + head_w // 2 if view == "right" else cx - head_w // 2
            d.polygon([(nx, y + int(head_h * 0.5)), (nx + (10 if view == "right" else -10),
                        y + int(head_h * 0.62)), (nx, y + int(head_h * 0.66))], fill=skin)
    # Freckles (front only — the identity mark must be visible somewhere)
    if view == "front":
        for fx, fy in ((-14, 34), (-6, 38), (10, 36), (16, 32)):
            d.ellipse([cx + fx - 2, y + fy - 2, cx + fx + 2, y + fy + 2],
                      fill=IDENTITY["freckle"])
        # Eyes
        for ex in (-16, 16):
            d.ellipse([cx + ex - 5, y + 26, cx + ex + 5, y + 34], fill=(30, 30, 30))
    # Neck + torso (coat): shoulders at 1.5 heads, waist at 3 heads
    d.rectangle([cx - 12, y + head_h, cx + 12, y + int(head_h * 1.5)], fill=skin)
    shoulder_y = y + int(head_h * 1.5)
    waist_y = y + int(head_h * 3.0)
    hip_y = y + int(head_h * 3.9)
    half_w = int(u * 0.62) if view in ("front", "back") else int(u * 0.42)
    d.polygon([(cx - half_w, shoulder_y), (cx + half_w, shoulder_y),
               (cx + int(half_w * 0.8), waist_y), (cx - int(half_w * 0.8), waist_y)],
              fill=coat)
    if view == "front":  # shirt V + buttons
        d.polygon([(cx - 12, shoulder_y), (cx + 12, shoulder_y), (cx, shoulder_y + 46)],
                  fill=IDENTITY["shirt"])
        for by in range(shoulder_y + 52, waist_y, 22):
            d.ellipse([cx - 3, by, cx + 3, by + 6], fill=dark)
    # Legs: waist -> ankles at 6.9 heads; boots 6.9 -> 7.5 heads
    ankle_y = y + int(head_h * 6.9)
    leg_w = int(u * 0.20)
    for s in (-1, 1):
        lx = cx + s * int(u * 0.28)
        d.rectangle([lx - leg_w // 2, waist_y, lx + leg_w // 2, ankle_y], fill=dark)
        d.rectangle([lx - leg_w // 2 - 4, ankle_y, lx + leg_w // 2 + 8, y + int(head_h * 7.5)],
                    fill=IDENTITY["boots"])
    return {"head_top": y, "shoulder": shoulder_y, "waist": waist_y,
            "hip": hip_y, "ankle": ankle_y, "feet": y + int(head_h * 7.5)}


def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    u = IDENTITY["head_unit"]
    top = 120
    views = [("FRONT", "front"), ("BACK", "back"), ("LEFT", "left"), ("RIGHT", "right")]
    xs = [220, 620, 1020, 1400]
    marks = None
    for (label, view), cx in zip(views, xs):
        d.text((cx - 45, 60), label, font=font(30), fill=(30, 30, 30))
        m = draw_figure(d, cx, top, u, view)
        marks = m  # identical in every view by construction
    # Shared alignment lines across all four panels (Rule 5)
    for name, yy, color in (("eyes", top + 30, (200, 60, 60)),
                            ("shoulders", marks["shoulder"], (60, 120, 200)),
                            ("waist", marks["waist"], (60, 160, 60)),
                            ("ankles", marks["ankle"], (180, 120, 40))):
        d.line([(80, yy), (W - 80, yy)], fill=color, width=2)
        d.text((W - 78, yy - 12), name, font=font(20), fill=color)
    # Head-unit ruler on the left (Rule 4)
    for i in range(8):
        yy = top + i * u
        d.line([(60, yy), (80, yy)], fill=(30, 30, 30), width=2)
        d.text((18, yy - 10), f"{i}", font=font(18), fill=(30, 30, 30))
    d.text((18, top + 8 * u - 10), "7.5", font=font(18), fill=(30, 30, 30))
    # Palette swatches (Rule 6)
    d.text((80, H - 90), "PALETTE:", font=font(24), fill=(30, 30, 30))
    for i, (name, key) in enumerate((("skin", "skin"), ("hair", "hair"),
                                     ("coat", "coat"), ("boots", "boots"))):
        x0 = 230 + i * 170
        d.rectangle([x0, H - 88, x0 + 60, H - 48], fill=IDENTITY[key])
        d.text((x0 + 70, H - 82), name, font=font(22), fill=(30, 30, 30))
    d.text((80, H - 40), "Identity: slicked-back dark hair, charcoal suit, freckles, 7.5 heads tall.",
           font=font(20), fill=(90, 90, 90))
    img.save("character_sheet_360.png")
    print("saved character_sheet_360.png", img.size)


if __name__ == "__main__":
    main()
