# -*- coding: utf-8 -*-
"""Demo figures for the Copperplate lesson (W10-280).
Draws 6 schematic figures with PIL: guide sheet, pressure/release strokes,
o-form anatomy, spacing rule, capital strokes, and old-style vs modern numbers.
All labels in Arabic (Noto Naskh Arabic, shaped via libraqm).
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SS = 2  # supersampling factor

AR_BOLD = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf"
AR_REG = "/home/hatch/.local/share/fonts/NotoNaskhArabic-Regular.ttf"
LATIN = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size * SS)


def canvas(w=1600, h=1000):
    img = Image.new("RGB", (w * SS, h * SS), "white")
    return img, ImageDraw.Draw(img)


def save(img, name):
    img = img.resize((img.width // SS, img.height // SS), Image.LANCZOS)
    path = os.path.join(HERE, name)
    img.save(path)
    return path


def ar(dr, xy, text, fnt, fill="black"):
    dr.text((xy[0] * SS, xy[1] * SS), text, font=fnt, fill=fill,
            anchor="mm", direction="rtl", language="ar")


def title(dr, text, w=1600):
    ar(dr, (w // 2, 62), text, font(AR_BOLD, 44), fill="#1a1a1a")
    dr.line([(80 * SS, 110 * SS), ((w - 80) * SS, 110 * SS)],
            fill="#999999", width=2 * SS)


def footer(dr, w=1600, h=1000):
    ar(dr, (w // 2, h - 38), "درس تعليمي للقلم الحي، أشكال أصلية مرسومة بالكود",
       font(AR_REG, 24), fill="#777777")


def bez(p0, p1, p2, p3, n=80):
    out = []
    for i in range(n + 1):
        t = i / n
        mt = 1 - t
        x = mt**3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t**3 * p3[1]
        out.append((x, y))
    return out


def stroke_poly(dr, pts, radii, fill, cap="flat"):
    """Variable-width stroke as a polygon (flat caps = squared-off ends)."""
    left, right = [], []
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        if i == 0:
            dx, dy = pts[1][0] - x, pts[1][1] - y
        elif i == n - 1:
            dx, dy = x - pts[i - 1][0], y - pts[i - 1][1]
        else:
            dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        r = radii[i] * SS
        left.append(((x + nx * r) * SS, (y + ny * r) * SS))
        right.append(((x - nx * r) * SS, (y - ny * r) * SS))
    poly = left + right[::-1]
    dr.polygon(poly, fill=fill)
    if cap == "round":
        for (x, y), r in (pts[0], radii[0]), (pts[-1], radii[-1]):
            rr = r * SS
            dr.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS],
                       fill=fill)


def hline(dr, x0, x1, y, fill, width=2, dash=False):
    if not dash:
        dr.line([(x0 * SS, y * SS), (x1 * SS, y * SS)], fill=fill, width=width * SS)
        return
    step = 14
    x = x0
    while x < x1:
        xe = min(x + step, x1)
        dr.line([(x * SS, y * SS), (xe * SS, y * SS)], fill=fill, width=width * SS)
        x += step * 2


def o_form_points(cx, cy, rx, ry, n=140):
    """Counterclockwise o-form starting a quarter below the top (right side)."""
    pts = []
    for i in range(n + 1):
        a = -math.pi / 2 + 0.35 * math.pi - (i / n) * 2 * math.pi
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    return pts


def o_radii(n, thick=11, thin=2):
    """Thick on the left side of the o, thin on the right."""
    radii = []
    for i in range(n + 1):
        a = -math.pi / 2 + 0.35 * math.pi - (i / n) * 2 * math.pi
        # left side is angle pi (cos = -1); weight peaks there
        w = (1 - math.cos(a)) / 2  # 0 at right, 1 at left
        radii.append(thin + (thick - thin) * (w ** 1.6))
    return radii


INK = "#111111"
RED = "#c0392b"
BLUE = "#2471a3"
GREY = "#888888"
LIGHT = "#bbbbbb"


def fig1():
    img, dr = canvas()
    title(dr, "ورقة الإرشاد: نسبة 3 : 2 : 3 وميل 55 درجة")
    x0, x1 = 230, 1330
    # three writing spaces, descender line of one = ascender line of next
    tops = [180, 420, 660]
    asc, xh, desc = 90, 60, 90
    for t in tops:
        hline(dr, x0, x1, t, LIGHT, 2)
        hline(dr, x0, x1, t + asc, LIGHT, 2)
        hline(dr, x0, x1, t + asc + xh, "#555555", 3)
        hline(dr, x0, x1, t + asc + xh + desc, LIGHT, 2)
    # slant lines at 55 degrees from horizontal, clipped to the sheet edge
    for k in range(13):
        sx = x0 + 40 + k * 92
        top_y, bot_y = 180, 900
        dx = (bot_y - top_y) / math.tan(math.radians(55))
        ex, ey = sx + dx, bot_y
        if ex > x1:
            ey = top_y + (x1 - sx) * math.tan(math.radians(55))
            ex = x1
        dr.line([(sx * SS, top_y * SS), (ex * SS, ey * SS)],
                fill="#aed6f1", width=2 * SS)
    # labels on the right
    labels = [("خط الصاعد", 180), ("خط الخصر", 270), ("خط القاعدة", 330),
              ("خط الهابط", 420)]
    for text, y in labels:
        ar(dr, (1405, y), text, font(AR_REG, 28), fill="#333333")
        dr.line([(1340 * SS, y * SS), (1370 * SS, y * SS)], fill=GREY, width=2 * SS)
    # ratio bracket on the left
    bx = 150
    for (y0, y1, lab) in [(180, 270, "3"), (270, 330, "2"), (330, 420, "3")]:
        dr.line([(bx * SS, y0 * SS), (bx * SS, y1 * SS)], fill=RED, width=3 * SS)
        dr.line([((bx - 8) * SS, y0 * SS), ((bx + 8) * SS, y0 * SS)], fill=RED, width=3 * SS)
        dr.line([((bx - 8) * SS, y1 * SS), ((bx + 8) * SS, y1 * SS)], fill=RED, width=3 * SS)
        dr.text((((bx - 38)) * SS, ((y0 + y1) // 2) * SS), lab,
                font=font(LATIN, 30), fill=RED, anchor="mm")
    ar(dr, (150, 470), "النسبة", font(AR_REG, 26), fill=RED)
    ar(dr, (800, 915), "الصاعد مرة ونصف ارتفاع الحرف، والهابط مثله",
       font(AR_REG, 28), fill="#333333")
    footer(dr)
    return save(img, "mastering_copperplate_calligraphy_winters_fig1_guide_sheet.png")


def fig2():
    img, dr = canvas()
    title(dr, "الضغط والإفلات: ثلاث ضربات أساسية")
    panels = [(300, "ضربة كاملة الضغط"), (800, "ضربة الضغط والإفلات"),
              (1300, "شكل الأو")]
    base_y, waist_y = 760, 300
    for cx, _ in panels:
        hline(dr, cx - 190, cx + 190, waist_y, LIGHT, 2, dash=True)
        hline(dr, cx - 190, cx + 190, base_y, "#555555", 3, dash=True)
    ar(dr, (300, 330), "خط الخصر", font(AR_REG, 24), fill=GREY)
    ar(dr, (300, 730), "خط القاعدة", font(AR_REG, 24), fill=GREY)
    # (a) full-pressure stroke: even width, squared ends, 55-degree slant
    dx = (base_y - waist_y) / math.tan(math.radians(55))
    p = bez((300 - dx / 2, waist_y), (300 - dx / 4, waist_y + 150),
            (300 + dx / 4, base_y - 150), (300 + dx / 2, base_y))
    stroke_poly(dr, p, [10] * len(p), INK)
    # (b) pressure-and-release: thick down, curve, thin up parallel
    top = (800 - dx / 2, waist_y)
    bot = (800 + dx / 2, base_y)
    down = bez(top, (top[0] + 20, waist_y + 150), (bot[0] - 20, base_y - 160), bot)
    curve = bez(bot, (bot[0] + 16, base_y + 4), (bot[0] + 40, base_y - 30),
                (bot[0] + 40, base_y - 110))
    up = bez((bot[0] + 40, base_y - 110), (bot[0] + 40, base_y - 250),
             (top[0] + 40, waist_y + 110), (top[0] + 40, waist_y + 40))
    pts = down + curve[1:] + up[1:]
    radii = []
    nd, nc, nu = len(down), len(curve) - 1, len(up) - 1
    radii += [10] * nd
    for i in range(nc):
        radii.append(10 - 8.5 * (i + 1) / nc)
    radii += [1.5] * nu
    stroke_poly(dr, pts, radii, INK)
    # (c) o-form
    pts = o_form_points(1300, 530, 120, 220)
    stroke_poly(dr, pts, o_radii(len(pts) - 1), INK)
    for (cx, lab) in panels:
        ar(dr, (cx, 860), lab, font(AR_BOLD, 32), fill="#1a1a1a")
    ar(dr, (800, 930), "اضغط في النزول، وارفع في الصعود",
       font(AR_REG, 28), fill="#333333")
    footer(dr)
    return save(img, "mastering_copperplate_calligraphy_winters_fig2_pressure_release.png")


def fig3():
    img, dr = canvas()
    title(dr, "تشريح شكل الأو: السميك يسارًا والرفيع يمينًا")
    cx, cy, rx, ry = 620, 540, 175, 250
    waist_y, base_y = 290, 790
    hline(dr, 300, 940, waist_y, LIGHT, 2, dash=True)
    hline(dr, 300, 940, base_y, "#555555", 3, dash=True)
    ar(dr, (1010, waist_y), "خط الخصر", font(AR_REG, 26), fill=GREY)
    ar(dr, (1010, base_y), "خط القاعدة", font(AR_REG, 26), fill=GREY)
    # 55-degree axis through the o
    ax = (base_y - waist_y) / math.tan(math.radians(55))
    dr.line([((cx - ax / 2 - 60) * SS, (waist_y - 40) * SS),
             ((cx + ax / 2 + 60) * SS, (base_y + 40) * SS)],
            fill=RED, width=3 * SS)
    pts = o_form_points(cx, cy, rx, ry)
    stroke_poly(dr, pts, o_radii(len(pts) - 1, thick=13, thin=2.5), INK)
    # labels with leader lines
    ar(dr, (1250, 420), "الجزء السميك يسارًا", font(AR_BOLD, 30), fill="#1a1a1a")
    dr.line([(1120 * SS, 440 * SS), (470 * SS, 500 * SS)], fill=GREY, width=2 * SS)
    ar(dr, (1250, 620), "الجزء الرفيع يمينًا", font(AR_BOLD, 30), fill="#1a1a1a")
    dr.line([(1120 * SS, 620 * SS), (810 * SS, 580 * SS)], fill=GREY, width=2 * SS)
    ar(dr, (1250, 780), "المحور 55 درجة", font(AR_BOLD, 30), fill=RED)
    dr.line([(1120 * SS, 780 * SS), (760 * SS, 700 * SS)], fill=RED, width=2 * SS)
    ar(dr, (700, 400), "الفراغ الداخلي", font(AR_REG, 28), fill="#555555")
    ar(dr, (800, 930), "يبدأ ربع المسافة أسفل خط الخصر، وينتهي عند نقطة البدء",
       font(AR_REG, 28), fill="#333333")
    footer(dr)
    return save(img, "mastering_copperplate_calligraphy_winters_fig3_o_form.png")


def fig4():
    img, dr = canvas()
    title(dr, "التباعد: الفراغ بين الحروف يساوي الفراغ داخلها")
    waist_y, base_y = 330, 700
    cy = (waist_y + base_y) // 2
    hline(dr, 180, 1420, waist_y, LIGHT, 2, dash=True)
    hline(dr, 180, 1420, base_y, "#555555", 3, dash=True)
    rx, ry = 95, 175
    centers = [420, 772, 1124]
    for c in centers:
        pts = o_form_points(c, cy, rx, ry)
        stroke_poly(dr, pts, o_radii(len(pts) - 1), INK)
    # counter width: inner width of the o
    inner = 2 * (rx - 14)
    # bracket over first o's counter
    c0 = centers[0]
    yb = 210
    dr.line([((c0 - inner // 2) * SS, yb * SS), ((c0 + inner // 2) * SS, yb * SS)],
            fill=RED, width=3 * SS)
    for xx in (c0 - inner // 2, c0 + inner // 2):
        dr.line([(xx * SS, (yb - 10) * SS), (xx * SS, (yb + 10) * SS)],
                fill=RED, width=3 * SS)
    ar(dr, (c0, 150), "الفراغ داخل الحرف", font(AR_BOLD, 28), fill=RED)
    # bracket between first and second o (same length)
    g0 = c0 + rx
    g1 = centers[1] - rx
    gap = g1 - g0
    assert abs(gap - inner) <= 4, (gap, inner)
    dr.line([(g0 * SS, yb * SS), (g1 * SS, yb * SS)], fill=BLUE, width=3 * SS)
    for xx in (g0, g1):
        dr.line([(xx * SS, (yb - 10) * SS), (xx * SS, (yb + 10) * SS)],
                fill=BLUE, width=3 * SS)
    ar(dr, ((g0 + g1) // 2, 262), "الفراغ بين الحروف", font(AR_BOLD, 28), fill=BLUE)
    ar(dr, (800, 800), "المسافتان متساويتان بصريًا، وهذا معيار التباعد كله",
       font(AR_REG, 30), fill="#333333")
    ar(dr, (800, 860), "وإذا قسّم خط رفيع الفراغ بين ضربتين سميكتين اتسع قليلًا",
       font(AR_REG, 28), fill="#333333")
    footer(dr)
    return save(img, "mastering_copperplate_calligraphy_winters_fig4_spacing.png")


def fig5():
    img, dr = canvas()
    title(dr, "الحروف الكبيرة: الضربة المنتفخة والحلزون والحلقة")
    panels = [(300, "الضربة المنتفخة"), (800, "الحلزون"), (1300, "الحلقة")]
    for cx, lab in panels:
        ar(dr, (cx, 880), lab, font(AR_BOLD, 32), fill="#1a1a1a")
    # (a) swelled stroke: thin -> thick -> thin, slight S-curve
    p = bez((300 - 40, 220), (300 - 70, 380), (300 + 40, 560), (300 + 55, 740))
    n = len(p)
    radii = []
    for i in range(n):
        t = i / (n - 1)
        radii.append(2 + 10 * math.sin(math.pi * t) ** 1.2)
    stroke_poly(dr, p, radii, INK)
    # small finishing curve at the base
    p2 = bez((300 + 55, 740), (300 + 110, 760), (300 + 150, 720), (300 + 140, 660))
    stroke_poly(dr, p2, [2.5] * len(p2), INK)
    # (b) clockwise spiral, oval, 55-degree axis
    cx, cy = 800, 500
    pts = []
    for i in range(181):
        t = i / 180
        a = -math.pi / 2 + t * 2.4 * 2 * math.pi
        r = 12 + t * 150
        pts.append((cx + r * math.cos(a) * 0.82, cy + r * math.sin(a) * 1.05))
    stroke_poly(dr, pts, [2.5] * len(pts), INK)
    # (c) loop lead-in: up, around, down crossing itself
    p = bez((1300 - 90, 760), (1300 - 130, 520), (1300 - 40, 240),
            (1300 + 60, 260))
    stroke_poly(dr, p, [2.5] * len(p), INK)
    p = bez((1300 + 60, 260), (1300 + 170, 280), (1300 + 120, 560),
            (1300 - 20, 700))
    stroke_poly(dr, p, [2.5] * len(p), INK)
    p = bez((1300 - 20, 700), (1300 - 90, 760), (1300 - 60, 800),
            (1300 + 40, 790))
    stroke_poly(dr, p, [2.5] * len(p), INK)
    ar(dr, (800, 920), "تبدأ الضربة الكبيرة وتنتهي بلا ضغط، وتثقل في المنتصف",
       font(AR_REG, 28), fill="#333333")
    footer(dr)
    return save(img, "mastering_copperplate_calligraphy_winters_fig5_capitals.png")


def fig6():
    img, dr = canvas()
    title(dr, "الأرقام: القديمة بخط قاعدة متحرك، والحديثة موحدة")
    lat = font(LATIN, 34)
    # old-style row: 1,2,3,5,0 short on the base; 4,7,9 taller and dipping
    # below the base; 6,8 taller upward. Digits in white inside the bars.
    y_base_old = 380
    ar(dr, (800, 130), "الأرقام القديمة", font(AR_BOLD, 32), fill="#1a1a1a")
    hline(dr, 120, 1480, y_base_old, "#555555", 3, dash=True)
    old = [("1", 150, 0), ("2", 150, 0), ("3", 150, 0), ("4", 210, 90),
           ("5", 150, 0), ("6", 210, 0), ("7", 210, 90), ("8", 210, 0),
           ("9", 210, 90), ("0", 150, 0)]
    x = 190
    for d, up, down in old:
        top = y_base_old - up
        bot = y_base_old + down
        dr.rectangle([(x * SS, top * SS), ((x + 62) * SS, bot * SS)],
                     fill="#2e4053")
        dr.text((((x + 31)) * SS, (top + 34) * SS), d, font=lat, fill="white",
                anchor="mm")
        x += 130
    ar(dr, (800, 540), "بعض الأرقام أطول وتنزل أسفل خط القاعدة",
       font(AR_REG, 28), fill="#333333")
    # modern row: all the same height and position
    y_base_new = 830
    ar(dr, (800, 610), "الأرقام الحديثة", font(AR_BOLD, 32), fill="#1a1a1a")
    hline(dr, 120, 1480, y_base_new, "#555555", 3, dash=True)
    x = 190
    for d in "1234567890":
        top = y_base_new - 150
        dr.rectangle([(x * SS, top * SS), ((x + 62) * SS, y_base_new * SS)],
                     fill="#1e8449")
        dr.text((((x + 31)) * SS, (top + 34) * SS), d, font=lat, fill="white",
                anchor="mm")
        x += 130
    ar(dr, (800, 895), "كلها بنفس الارتفاع والموضع، أسهل في المتتابعات الطويلة",
       font(AR_REG, 28), fill="#333333")
    footer(dr)
    return save(img, "mastering_copperplate_calligraphy_winters_fig6_numbers.png")


def main():
    makers = [fig1, fig2, fig3, fig4, fig5, fig6]
    paths = []
    for fn in makers:
        paths.append(fn())
    ok = True
    for p in paths:
        size = os.path.getsize(p)
        print(f"{os.path.basename(p)}: {size} bytes")
        if size < 10000:
            ok = False
    print(f"figures: {len(paths)}")
    print("checks passed" if ok and len(paths) == 6 else "CHECKS FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
