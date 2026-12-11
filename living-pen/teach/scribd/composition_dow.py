#!/usr/bin/env python3
"""Dow, Composition (1913) - runnable composition demos for the Living Pen.

Teaches Dow's system in code: the three elements (Line, Notan, Color),
the five ways of creating harmony (Opposition, Transition, Subordination,
Repetition, Symmetry) under the general principle of Proportion / Good
Spacing, two-value notan, and color as Hue + Notan (value) + Intensity.

Every figure is generated deterministically with Pillow. Run:
    python3 composition_dow.py
Outputs land next to this script. No external assets needed.
Figures 6-7 (completion 2026-12-03) cover ch. X-XIII: value scales,
spotting, the three-tone book page, and ink painting.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1200, 900
WHITE, BLACK = (255, 255, 255), (20, 20, 20)
GRAY = (128, 128, 128)


def canvas(w=W, h=H, color=WHITE):
    img = Image.new("RGB", (w, h), color)
    return img, ImageDraw.Draw(img)


def label(d, xy, text, fill=BLACK):
    d.text(xy, text, fill=fill)


def save(img, name):
    path = os.path.join(HERE, name)
    img.save(path)
    print("wrote", path, img.size)
    return path


# ---------------------------------------------------------------- fig 1: notan
def fig_notan_two_values():
    """Two values: the same line-design, four different notan arrangements.
    Dow ch. IX: one line-design admits several notan arrangements; the
    student should make several tracings and darken different spaces."""
    img, d = canvas(1200, 900)
    label(d, (30, 20), "TWO VALUES - one line design, four notan arrangements (Dow ch. IX)")
    cell = 260
    # one line-design: a square cut by a diagonal, a vertical and a curve-ish polyline
    def line_design(d, ox, oy, s):
        d.rectangle([ox, oy, ox + s, oy + s], outline=BLACK, width=4)
        d.line([(ox, oy + s), (ox + s, oy)], fill=BLACK, width=4)
        d.line([(ox + s * 0.35, oy), (ox + s * 0.35, oy + s)], fill=BLACK, width=4)
        d.line([(ox, oy + s * 0.62), (ox + s, oy + s * 0.62)], fill=BLACK, width=4)
        d.ellipse([ox + s * 0.55, oy + s * 0.15, ox + s * 0.9, oy + s * 0.5],
                  outline=BLACK, width=4)

    def fill_cells(d, ox, oy, s, dark):
        # cells of the design: fill chosen regions black
        regions = [
            [(ox, oy), (ox + s * 0.35, oy + s * 0.62)],
            [(ox + s * 0.35, oy), (ox + s, oy + s * 0.62)],
            [(ox, oy + s * 0.62), (ox + s * 0.35, oy + s)],
            [(ox + s * 0.35, oy + s * 0.62), (ox + s, oy + s)],
        ]
        for i, (p0, p1) in enumerate(regions):
            if dark[i]:
                d.rectangle([p0, p1], fill=BLACK)

    variants = [
        ([True, False, False, True], "A - dark corners, light centre band"),
        ([False, True, True, False], "B - inverse of A"),
        ([True, True, False, False], "C - dark top, light bottom"),
        ([False, False, True, True], "D - dark bottom, light top"),
    ]
    for i, (dark, caption) in enumerate(variants):
        ox = 40 + (i % 2) * 580
        oy = 90 + (i // 2) * 380
        fill_cells(d, ox, oy, cell, dark)
        line_design(d, ox, oy, cell)
        label(d, (ox, oy + cell + 15), caption)
    # dark-mass share check: every variant must darken exactly half the area
    for dark, _ in variants:
        assert sum(dark) == 2, "each variant darkens exactly 2 of 4 regions"
    save(img, "composition_dow_fig1_notan_two_values.png")


# ------------------------------------------------- fig 2: five principles
def fig_five_principles():
    """The five ways of creating harmony (Dow ch. III), one panel each,
    all inside squares - Dow's elementary exercise ground (ch. IV)."""
    img, d = canvas(1500, 900)
    label(d, (30, 20), "FIVE WAYS OF CREATING HARMONY (Dow ch. III) - under Proportion / Good Spacing")
    s = 240
    panels = [
        ("1 OPPOSITION", "verticals cut horizontals;\nseverity, abruptness"),
        ("2 TRANSITION", "a third line softens\nthe meeting corner"),
        ("3 SUBORDINATION", "one dominant axis;\nparts serve the whole"),
        ("4 REPETITION", "same motif in rhythm;\nunequal intervals sing"),
        ("5 SYMMETRY", "two equal halves in\nexact balance"),
    ]
    for i, (title, note) in enumerate(panels):
        ox = 40 + i * 290
        oy = 90
        d.rectangle([ox, oy, ox + s, oy + s], outline=BLACK, width=4)
        if i == 0:  # opposition: horizontals cut by verticals
            for y in (0.3, 0.6, 0.85):
                d.line([(ox, oy + s * y), (ox + s, oy + s * y)], fill=BLACK, width=5)
            for x in (0.35, 0.7):
                d.line([(ox + s * x, oy), (ox + s * x, oy + s)], fill=BLACK, width=5)
        elif i == 1:  # transition: bracket curves soften the corner
            d.line([(ox, oy + s * 0.8), (ox + s * 0.8, oy + s * 0.8)], fill=BLACK, width=5)
            d.line([(ox + s * 0.8, oy + s * 0.8), (ox + s * 0.8, oy)], fill=BLACK, width=5)
            d.arc([ox + s * 0.45, oy + s * 0.45, ox + s * 0.95, oy + s * 0.95],
                  start=180, end=270, fill=BLACK, width=5)
            d.arc([ox + s * 0.1, oy + s * 0.1, ox + s * 0.6, oy + s * 0.6],
                  start=0, end=90, fill=BLACK, width=5)
        elif i == 2:  # subordination: dominant trunk + branches (axis)
            d.line([(ox + s * 0.5, oy + s), (ox + s * 0.5, oy + s * 0.15)], fill=BLACK, width=8)
            for (x0, y0, x1, y1) in [(0.5, 0.75, 0.2, 0.45), (0.5, 0.75, 0.8, 0.45),
                                     (0.5, 0.5, 0.3, 0.25), (0.5, 0.5, 0.7, 0.25),
                                     (0.5, 0.3, 0.5, 0.08)]:
                d.line([(ox + s * x0, oy + s * y0), (ox + s * x1, oy + s * y1)],
                       fill=BLACK, width=4)
        elif i == 3:  # repetition: repeated arch motif, unequal intervals
            xs = [0.08, 0.30, 0.46, 0.72, 0.88]
            for j, x in enumerate(xs):
                top = 0.25 if j % 2 == 0 else 0.45
                d.arc([ox + s * x, oy + s * top, ox + s * (x + 0.12), oy + s * 0.9],
                      start=180, end=360, fill=BLACK, width=5)
        else:  # symmetry: mirrored halves
            d.line([(ox + s * 0.5, oy), (ox + s * 0.5, oy + s)], fill=BLACK, width=3)
            for sign in (-1, 1):
                cx = ox + s * 0.5 + sign * s * 0.22
                d.ellipse([cx - 35, oy + s * 0.2, cx + 35, oy + s * 0.55],
                          outline=BLACK, width=5)
                d.line([(cx, oy + s * 0.55), (cx, oy + s * 0.85)], fill=BLACK, width=5)
        label(d, (ox, oy + s + 15), title)
        for k, line in enumerate(note.split("\n")):
            label(d, (ox, oy + s + 45 + k * 22), line, fill=GRAY)
    save(img, "composition_dow_fig2_five_principles.png")


# ------------------------------------------- fig 3: squares, rectangles, pottery
def fig_rectangles_pottery():
    """Dow ch. IV–V: square and circle fix the boundary, so attention goes
    to interior lines; the rectangle adds variation of the boundary itself;
    pottery profiles are curves measured by straight lines of a rectangle."""
    img, d = canvas(1200, 900)
    label(d, (30, 20), "RECTANGLES & VARIATION - pottery profiles evolved from rectangles (Dow ch. V)")
    # three rectangles of different proportions, same straight-line theme
    for i, (rw, rh) in enumerate([(300, 300), (200, 380), (420, 200)]):
        ox, oy = 60 + i * 380, 90
        d.rectangle([ox, oy, ox + rw, oy + rh], outline=BLACK, width=4)
        d.line([(ox, oy + rh * 0.55), (ox + rw, oy + rh * 0.55)], fill=BLACK, width=4)
        d.line([(ox + rw * 0.55, oy), (ox + rw * 0.55, oy + rh)], fill=BLACK, width=4)
        label(d, (ox, oy + rh + 12), f"same theme, boundary {rw}x{rh}")
    # pottery profiles from one rectangle, varying height / width (Dow No. 32-33)
    label(d, (30, 560), "One rectangle -> four vessel profiles: vary height, vary width, vary both")
    base_y, base_x = 620, 60
    variants = [(140, 120, "tall"), (100, 170, "wide"), (170, 90, "slender"),
                (120, 120, "square-ish")]
    for i, (h, w, name) in enumerate(variants):
        ox = base_x + i * 280
        # profile: rectangle with curved sides - curve measured by straight chords
        pts = []
        for t in range(0, 21):
            y = base_y + h * t / 20
            bulge = math.sin(math.pi * t / 20) * w * 0.18
            pts.append((ox + w / 2 - w / 2 - bulge, y))
        right = [(ox + w + (p[0] - ox) * -1 + w, p[1]) for p in pts]  # mirror trick below
        # simpler: build left and right sides explicitly
        left = [(ox - math.sin(math.pi * t / 20) * w * 0.18, base_y + h * t / 20)
                for t in range(21)]
        right = [(ox + w + math.sin(math.pi * t / 20) * w * 0.18, base_y + h * t / 20)
                 for t in range(21)]
        d.line(left, fill=BLACK, width=5, joint="curve")
        d.line(right, fill=BLACK, width=5, joint="curve")
        d.line([(left[0][0], left[0][1]), (right[0][0], right[0][1])], fill=BLACK, width=5)
        d.line([(left[-1][0], left[-1][1]), (right[-1][0], right[-1][1])], fill=BLACK, width=5)
        # faint rectangle the profile was evolved from
        d.rectangle([ox, base_y, ox + w, base_y + h], outline=(180, 180, 180), width=2)
        label(d, (ox, base_y + h + 12), f"{name}  h={h} w={w}")
    save(img, "composition_dow_fig3_rectangles_pottery.png")


# ------------------------------------------------- fig 4: color scales
def fig_color_scales():
    """Dow ch. XIV–XV: color = Hue + Notan (value) + Intensity.
    Three isolated scales: a 10-hue wheel, a 5-step value scale of one hue,
    an intensity scale from bright to neutral gray at constant value."""
    img, d = canvas(1200, 900)
    label(d, (30, 20), "COLOR = HUE + NOTAN (value) + INTENSITY (Dow ch. XIV)")
    # hue wheel: 10 hues (Munsell-style order Dow uses: R YR Y GY G BG B PB P RP)
    hues = [(220, 40, 40), (230, 120, 30), (220, 190, 30), (150, 190, 40),
            (40, 160, 60), (30, 170, 160), (40, 110, 200), (90, 80, 180),
            (160, 60, 160), (200, 50, 110)]
    cx, cy, r = 250, 300, 170
    for i, hue in enumerate(hues):
        a0 = math.radians(i * 36 - 90)
        a1 = math.radians((i + 1) * 36 - 90)
        pts = [(cx, cy)]
        for t in range(0, 37, 6):
            a = math.radians(i * 36 - 90 + t)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        d.polygon(pts, fill=hue, outline=WHITE)
    d.ellipse([cx - 70, cy - 70, cx + 70, cy + 70], fill=WHITE, outline=BLACK, width=3)
    label(d, (cx - 55, cy - 10), "10 HUES")
    label(d, (120, 500), "Hue wheel - opposites across the\ncircle heighten each other (Opposition).")
    # value scale: one hue (blue-green) in 5 values, white -> black
    label(d, (560, 120), "NOTAN of one hue - 5 values")
    base = (30, 170, 160)
    for i in range(5):
        t = i / 4.0  # 0 white -> 1 black
        col = tuple(int(base[c] * (1 - t) + 255 * (1 - t) * 0 + (255 if t == 0 else 0) * 0)
                    for c in range(3))
        # blend base toward white (t small) / black (t large)
        col = tuple(int(255 + (base[c] - 255) * t) if t < 0.5
                    else int(base[c] * (1 - (t - 0.5) * 2)) for c in range(3))
        d.rectangle([560 + i * 110, 160, 560 + (i + 1) * 110 - 8, 300], fill=col,
                    outline=BLACK, width=2)
        label(d, (560 + i * 110, 310), f"v{i + 1}")
    label(d, (560, 340), "Same hue, value changes only.\nDow: good color depends on good notan.")
    # intensity scale: vermilion bright -> neutral gray, constant value
    label(d, (560, 420), "INTENSITY - one hue, same value, bright -> gray")
    bright = (220, 60, 30)
    for i in range(5):
        t = i / 4.0
        col = tuple(int(bright[c] + (128 - bright[c]) * t) for c in range(3))
        d.rectangle([560 + i * 110, 460, 560 + (i + 1) * 110 - 8, 600], fill=col,
                    outline=BLACK, width=2)
        label(d, (560 + i * 110, 610), f"i{i + 1}")
    label(d, (560, 640), "A bright point in gray tones illuminates\nthe whole group (Dow ch. XIV).")
    # combined: small 3-hue composition with dominant hue (subordination in color)
    label(d, (120, 560), "COMBINED - 3 hues, one dominant")
    cols = [(30, 170, 160), (220, 190, 30), (200, 50, 110)]
    rects = [(120, 600, 300, 760), (310, 600, 420, 760), (430, 600, 500, 760)]
    weights = [0.6, 0.25, 0.15]
    for (x0, y0, x1, y1), col, wgt in zip(rects, cols, weights):
        d.rectangle([x0, y0, x1, y1], fill=col, outline=BLACK, width=2)
        label(d, (x0, y1 + 10), f"{int(wgt * 100)}%")
    assert abs(sum(weights) - 1.0) < 1e-9
    save(img, "composition_dow_fig4_color_scales.png")


# ------------------------------------------- fig 5: landscape line-idea
def fig_landscape_line_idea():
    """Dow ch. VI: a picture begins as a pattern of lines - the 'line-idea'.
    Reduce a landscape to main lines, then set the same idea in three
    different rectangular proportions (Dow No. 37)."""
    img, d = canvas(1200, 900)
    label(d, (30, 20), "LANDSCAPE LINE-IDEA - one subject, three proportions (Dow ch. VI, No. 37)")

    def landscape(d, ox, oy, w, h):
        d.rectangle([ox, oy, ox + w, oy + h], outline=BLACK, width=4)
        # horizon, hills, tree masses, water - main lines only, no detail
        d.line([(ox, oy + h * 0.62), (ox + w, oy + h * 0.62)], fill=BLACK, width=4)
        d.line([(ox, oy + h * 0.62), (ox + w * 0.35, oy + h * 0.30),
                (ox + w * 0.7, oy + h * 0.55), (ox + w, oy + h * 0.40)], fill=BLACK,
               width=4, joint="curve")
        # tree group: verticals cutting the horizon (opposition + repetition)
        for x, th in [(0.18, 0.30), (0.26, 0.42), (0.80, 0.34), (0.87, 0.46)]:
            d.line([(ox + w * x, oy + h * 0.62), (ox + w * x, oy + h * th)], fill=BLACK, width=5)
            d.ellipse([ox + w * x - w * 0.05, oy + h * (th - 0.08),
                       ox + w * x + w * 0.05, oy + h * (th + 0.10)], outline=BLACK, width=3)
        # water lines
        for y in (0.72, 0.82, 0.92):
            d.line([(ox + w * 0.1, oy + h * y), (ox + w * 0.9, oy + h * y)], fill=BLACK, width=3)

    landscape(d, 60, 90, 500, 300)
    label(d, (60, 405), "Line-idea: horizon + hill + tree group + water")
    landscape(d, 640, 90, 200, 380)
    label(d, (640, 485), "tall vertical - trees grow taller,\nhills compress")
    landscape(d, 640, 560, 500, 180)
    label(d, (640, 755), "long horizontal - horizon stretches, trees shrink")
    label(d, (60, 560), "Dow: no delicacy of tone or harmony of color can remedy\na bad proportion. The picture begins as a pattern of lines.")
    save(img, "composition_dow_fig5_landscape_line_idea.png")


def fig_value_scales():
    """Dow ch. X-XIII: scales of 3, 5 and 7 values; one design in three
    values against the same design in five; and 'spotting' - the darks of
    a landscape blotted in, in two values (Rules 33, 38, 42)."""
    img, d = canvas(1200, 900)
    label(d, (30, 20), "VALUE SCALES - 3, 5, 7 values; spotting in two values (Dow ch. X-XIII)")

    def scale_row(oy, n, caption):
        # n steps from white (255) to black (20); strictly decreasing
        vals = [round(255 - (255 - 20) * i / (n - 1)) for i in range(n)]
        assert len(set(vals)) == n and all(vals[i] > vals[i + 1] for i in range(n - 1))
        for i, v in enumerate(vals):
            d.rectangle([60 + i * 90, oy, 60 + (i + 1) * 90 - 8, oy + 70],
                        fill=(v, v, v), outline=BLACK, width=2)
        label(d, (60, oy + 82), caption)
        return vals

    scale_row(80, 3, "3 values - white, middle gray, black (ch. XII)")
    scale_row(200, 5, "5 values - white, black + 3 grays (ch. XIII)")
    scale_row(320, 7, "7 values - finer judgment of intervals (ch. XIII)")
    label(d, (700, 80), "The scale is only an exercise:\nharmony does not depend\non fixed intervals (Rule 42).")

    # one design in 3 values vs the same design in 5 values
    def design(d, ox, oy, s, tones):
        # tones: list of gray levels, one per region (top-left, top-right, bottom)
        d.rectangle([ox, oy, ox + s, oy + s], outline=BLACK, width=4)
        regions = [(ox, oy, ox + s // 2, oy + s // 2),
                   (ox + s // 2, oy, ox + s, oy + s // 2),
                   (ox, oy + s // 2, ox + s, oy + s)]
        for (x0, y0, x1, y1), t in zip(regions, tones):
            d.rectangle([x0, y0, x1, y1], fill=(t, t, t))
        d.line([(ox, oy + s // 2), (ox + s, oy + s // 2)], fill=BLACK, width=4)
        d.line([(ox + s // 2, oy), (ox + s // 2, oy + s // 2)], fill=BLACK, width=4)
        d.ellipse([ox + s * 0.6, oy + s * 0.6, ox + s * 0.9, oy + s * 0.9],
                  outline=BLACK, width=4)

    design(d, 60, 470, 220, [255, 128, 20])
    label(d, (60, 705), "same design - 3 values")
    design(d, 340, 470, 220, [230, 128, 45])
    label(d, (340, 705), "same design - 5 values (3 of 5 shown)")
    # spotting: blot in the darks of a landscape in two values
    ox, oy, w, h = 640, 470, 500, 220
    d.rectangle([ox, oy, ox + w, oy + h], outline=BLACK, width=4)
    d.rectangle([ox, oy + h * 0.55, ox + w, oy + h], fill=BLACK)  # dark ground
    d.polygon([(ox, oy + h * 0.55), (ox + w * 0.35, oy + h * 0.15),
               (ox + w * 0.7, oy + h * 0.55)], fill=BLACK)  # dark hill mass
    for x in (0.2, 0.28, 0.82):
        d.rectangle([ox + w * x, oy + h * 0.2, ox + w * x + 14, oy + h * 0.55],
                    fill=BLACK)  # dark tree masses
    label(d, (ox, oy + h + 15), "SPOTTING - darks of a landscape blotted in, two values (ch. X)")
    save(img, "composition_dow_fig6_value_scales.png")


def fig_book_page_ink():
    """Dow ch. XII-XIII: a book page is a three-tone composition (white
    paper, gray type, dark picture); and ink painting - fewest strokes,
    each charged with meaning, darks last (Rules 41, 44)."""
    img, d = canvas(1200, 900)
    label(d, (30, 20), "BOOK PAGE IN THREE TONES + INK PAINTING (Dow ch. XII-XIII)")
    # book page: exactly three tones - white paper, gray type, black picture
    WHITE_T, GRAY_T, BLACK_T = 255, 150, 20
    assert WHITE_T > GRAY_T > BLACK_T, "three tones in descending value"
    px, py, pw, ph = 60, 90, 480, 640
    d.rectangle([px, py, px + pw, py + ph], fill=(WHITE_T, WHITE_T, WHITE_T),
                outline=BLACK, width=4)
    d.rectangle([px + 30, py + 25, px + pw - 30, py + 55], fill=(BLACK_T, BLACK_T, BLACK_T))
    label(d, (px + 30, py + 70), "TITLE (dark)")
    # picture block: dark, with a light hill line cut out of it
    d.rectangle([px + 30, py + 110, px + pw - 30, py + 300],
                fill=(BLACK_T, BLACK_T, BLACK_T))
    d.line([(px + 30, py + 250), (px + pw // 2, py + 160), (px + pw - 30, py + 230)],
           fill=(WHITE_T, WHITE_T, WHITE_T), width=4)
    # initial letter: dark square, body of type: gray bars
    d.rectangle([px + 30, py + 330, px + 90, py + 390], fill=(BLACK_T, BLACK_T, BLACK_T))
    for i in range(9):
        y = py + 330 + i * 32
        x0 = px + 105 if i == 0 else px + 30
        d.rectangle([x0, y, px + pw - 30, y + 14], fill=(GRAY_T, GRAY_T, GRAY_T))
    label(d, (px, py + ph + 15), "Book page: white paper, gray type, dark picture (Rule 41)")
    # ink painting: low-toned paper, few strokes, darks last
    ix, iy, iw, ih = 620, 90, 520, 640
    d.rectangle([ix, iy, ix + iw, iy + ih], fill=(232, 232, 228), outline=BLACK, width=4)
    # atmospheric undertone wash (very light gray band)
    d.polygon([(ix, iy + ih * 0.55), (ix + iw, iy + ih * 0.45),
               (ix + iw, iy + ih), (ix, iy + ih)], fill=(205, 205, 200))
    # hill: one sharp-edged stroke
    d.line([(ix + 20, iy + ih * 0.6), (ix + iw * 0.45, iy + ih * 0.3),
            (ix + iw - 20, iy + ih * 0.5)], fill=BLACK, width=6, joint="curve")
    # trees: a few vertical strokes
    for x, top in [(0.25, 0.35), (0.32, 0.28), (0.78, 0.4)]:
        d.line([(ix + iw * x, iy + ih * 0.6), (ix + iw * x, iy + ih * top)],
               fill=BLACK, width=6)
    # drops of black (birds / accents) - the darks, put in last
    for (x, y) in [(0.6, 0.2), (0.68, 0.16), (0.55, 0.25)]:
        d.ellipse([ix + iw * x - 5, iy + ih * y - 5, ix + iw * x + 5, iy + ih * y + 5],
                  fill=BLACK)
    label(d, (ix, iy + ih + 15), "Ink painting: fewest strokes, darks last (Rule 44)")
    save(img, "composition_dow_fig7_book_page_ink.png")


def main():
    fig_notan_two_values()
    fig_five_principles()
    fig_rectangles_pottery()
    fig_color_scales()
    fig_landscape_line_idea()
    fig_value_scales()
    fig_book_page_ink()
    print("All 7 figures generated.")


if __name__ == "__main__":
    main()
