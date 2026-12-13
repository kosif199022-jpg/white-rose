#!/usr/bin/env python3
"""Living Pen — cinematic scene-plan renderer.

Renders a 16:9 scene plan applying the composition rules:
rule of thirds, leading lines, foreground/midground/background,
golden-hour grade (teal shadows / warm highlights), rim light, vignette.
Run:  python3 scene_plan.py
Out:  cinematic_scene_plan.png  (1280x720)
Requires: Pillow
"""
from PIL import Image, ImageDraw, ImageFilter

W, H = 1280, 720
SKY_TOP = (38, 68, 110)       # teal-blue shadows
SKY_HORIZON = (250, 170, 90)  # golden-hour warmth
GROUND = (52, 44, 40)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def main():
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    # --- Sky: vertical golden-hour gradient (Rule 11: teal shadows, warm light)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=lerp(SKY_TOP, SKY_HORIZON, y / H))
    # --- Sun low on the horizon (Rule 10) + warm glow
    glow = Image.new("RGB", (W, H), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([880, 180, 1120, 420], fill=(255, 190, 90))
    img = Image.composite(Image.blend(img, glow, 0.55),
                          img, Image.new("L", (W, H), 0))
    glow = glow.filter(ImageFilter.GaussianBlur(90))
    img = Image.blend(img, Image.composite(glow, img, glow.convert("L").point(lambda p: p // 2)), 0.5)
    d = ImageDraw.Draw(img)
    d.ellipse([960, 260, 1040, 340], fill=(255, 225, 160))  # sun disc
    # --- Background layer: distant skyline silhouette (Rule 4)
    for x0, wdt, hgt in ((0, 130, 180), (140, 90, 260), (240, 160, 150),
                         (900, 120, 210), (1030, 150, 170), (1190, 90, 230)):
        d.rectangle([x0, 430 - hgt, x0 + wdt, 430], fill=(44, 52, 78))
    # --- Midground: ground plane + road as leading lines (Rules 3, 4)
    d.polygon([(0, 430), (W, 430), (W, H), (0, H)], fill=GROUND)
    # road edges converge on the subject's third (right-hand third line)
    d.polygon([(430, H), (560, 430), (700, 430), (830, H)], fill=(38, 36, 34))
    d.line([(560, 430), (640, H)], fill=(240, 200, 120), width=4)  # centre line
    # --- Subject on the right-hand thirds intersection (Rule 2)
    sx, sy = 853, 300  # x = 2/3 of width, y = 1/3 of height (approx)
    d.ellipse([sx - 26, sy - 110, sx + 26, sy - 58], fill=(24, 20, 18))  # head
    d.polygon([(sx - 34, sy - 58), (sx + 34, sy - 58), (sx + 44, sy + 70),
               (sx - 44, sy + 70)], fill=(28, 24, 22))                   # coat
    d.rectangle([sx - 12, sy + 70, sx + 12, sy + 150], fill=(28, 24, 22))
    # Rim light: warm edge on the sun side of the figure (Rule 9)
    d.arc([sx - 26, sy - 110, sx + 26, sy - 58], -90, 90,
          fill=(255, 190, 110), width=5)
    d.line([(sx + 34, sy - 58), (sx + 44, sy + 70)], fill=(255, 190, 110), width=5)
    # --- Foreground: dark out-of-focus shapes bottom corners (Rules 4, 6)
    fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fg)
    fd.polygon([(0, H), (0, H - 120), (260, H)], fill=(18, 16, 14, 235))
    fd.polygon([(W, H), (W, H - 100), (W - 300, H)], fill=(18, 16, 14, 235))
    fg = fg.filter(ImageFilter.GaussianBlur(6))
    img = Image.alpha_composite(img.convert("RGBA"), fg).convert("RGB")
    d = ImageDraw.Draw(img)
    # --- Rule-of-thirds grid (overlay, for study) + labels
    for x in (W // 3, 2 * W // 3):
        d.line([(x, 0), (x, H)], fill=(255, 255, 255), width=2)
    for y in (H // 3, 2 * H // 3):
        d.line([(0, y), (W, y)], fill=(255, 255, 255), width=2)
    d.ellipse([sx - 8, 240 - 8, sx + 8, 240 + 8], outline=(255, 60, 60), width=3)
    d.text((20, 20), "16:9  |  subject on thirds intersection  |  leading lines -> subject",
           fill=(255, 255, 255))
    d.text((20, H - 30), "layers: foreground / midground / background  |  golden hour  |  rim light",
           fill=(255, 255, 255))
    # --- Vignette (Rule 15): darken edges slightly
    vig = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-W // 4, -H // 4, W + W // 4, H + H // 4], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(120))
    dark = Image.new("RGB", (W, H), (0, 0, 0))
    img = Image.composite(img, Image.blend(img, dark, 0.35), vig)
    img.save("cinematic_scene_plan.png")
    print("saved cinematic_scene_plan.png", img.size)


if __name__ == "__main__":
    main()
