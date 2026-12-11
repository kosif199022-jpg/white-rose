#!/usr/bin/env python3
"""Demo for the Enfield 'Young Artist's Assistant' lesson (1822).

Six figures, each an executable restatement of a principle from the book:
  fig1 - figure proportions: the whole figure is ten faces long, the face
         in three divisions (General Instructions, pp. 10-11)
  fig2 - the face: an oval, perpendicular divided into four equal parts,
         diameter into five eyes (Drawing the Figure, pp. 13-14)
  fig3 - first exercises: the geometrical figures, arches, circles, ovals,
         cones, cylinders, squares (General Instructions, p. 8)
  fig4 - shading a round body: brightest light, shading deepening about
         three quarters through, reflected light at the extremity, outline
         blending with the tint behind (Drawing of Landscapes, p. 29)
  fig5 - aerial perspective: distant hills obscured by blue or purple
         vapour, nearer objects more perfect, foreground decided
         (Drawing of Landscapes, pp. 24-25)
  fig6 - oil painting in three stages: dead-colouring, second painting,
         finishing (Oil Painting, pp. 192-196)

Arabic labels are shaped with arabic_reshaper + python-bidi and rendered
in Noto Sans Arabic through the font.family list. Labels contain Arabic
words only, no Latin punctuation that renders as tofu.

Runs with exit 0 and writes 6 valid PNG files next to this script.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Polygon, Rectangle
import numpy as np
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))

plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    return get_display(arabic_reshaper.reshape(text))


def T(ax, x, y, text, size=13, color="#2b2118", ha="center", va="center",
      bold=False):
    ax.text(x, y, ar(text), fontsize=size, color=color, ha=ha, va=va,
            fontweight="bold" if bold else "normal")


def blank(ax):
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=110, facecolor="white")
    plt.close(fig)
    print(name, os.path.getsize(path), "bytes")
    return path


# ---------------------------------------------------------------- fig 1
def fig1_proportions():
    """Ten faces: landmarks of the well-formed figure."""
    fig, ax = plt.subplots(figsize=(8, 10))
    ax.set_xlim(0, 10); ax.set_ylim(0, 10.6); blank(ax)
    ax.invert_yaxis()
    # a simple standing figure, head = 1 unit, whole = 10 units
    # head
    ax.add_patch(Ellipse((4.0, 0.5), 1.0, 1.0, fc="#e8c39a", ec="#2b2118", lw=1.2))
    # neck, trunk, arms, legs as plain shapes
    ax.add_patch(Rectangle((3.8, 1.0), 0.4, 0.5, fc="#e8c39a", ec="#2b2118", lw=1.0))
    ax.add_patch(Polygon([[3.4, 1.5], [4.6, 1.5], [4.4, 5.0], [3.6, 5.0]],
                         closed=True, fc="#7a4a3a", ec="#2b2118", lw=1.0))
    ax.plot([3.4, 2.7], [1.8, 6.25], color="#7a4a3a", lw=5, solid_capstyle="round")
    ax.plot([4.6, 5.3], [1.8, 6.25], color="#7a4a3a", lw=5, solid_capstyle="round")
    ax.plot([3.8, 3.7], [5.0, 7.5], color="#4a3a5a", lw=6, solid_capstyle="round")
    ax.plot([4.2, 4.3], [5.0, 7.5], color="#4a3a5a", lw=6, solid_capstyle="round")
    ax.plot([3.7, 3.7], [7.5, 10.0], color="#e8c39a", lw=5, solid_capstyle="round")
    ax.plot([4.3, 4.3], [7.5, 10.0], color="#e8c39a", lw=5, solid_capstyle="round")
    # ten face-length divisions, face = 1 unit
    marks = [
        (0, "قمة الرأس"), (1, "الذقن"), (2, "عظم الترقوة"),
        (3, "أسفل الصدر"), (4, "السرة"), (5, "المغبن"),
        (7.5, "الركبة"), (9, "الكاحل"), (10, "باطن القدم"),
    ]
    for y, label in marks:
        ax.plot([2.2, 5.8], [y, y], color="#8a8378", lw=0.8, ls="--")
        T(ax, 6.6, y, label, size=12, ha="left", va="center")
    # scale bar on the left: ten faces
    for i in range(10):
        ax.add_patch(Rectangle((0.7, i), 0.5, 1.0,
                               fc="#f2ead8" if i % 2 == 0 else "#cbbfa5",
                               ec="#2b2118", lw=0.8))
        T(ax, 0.95, i + 0.5, str(i + 1), size=11)
    T(ax, 0.95, 10.35, "وجه", size=11, ha="center")
    T(ax, 5.0, 10.45, "نسب الجسم عشرة وجوه", size=15, bold=True)
    save(fig, "enfield_fig1_proportions.png")


# ---------------------------------------------------------------- fig 2
def fig2_face():
    """The oval face: four vertical parts, five eyes across."""
    fig, ax = plt.subplots(figsize=(8, 9))
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); blank(ax)
    ax.invert_yaxis()
    cx, cy = 4.2, 4.6
    # oval
    ax.add_patch(Ellipse((cx, cy), 5.2, 7.2, fc="#f7e8d0", ec="#2b2118", lw=1.6))
    # perpendicular divided into four equal parts
    ys = [cy - 3.6, cy - 1.8, cy, cy + 1.8, cy + 3.6]
    ax.plot([cx, cx], [ys[0], ys[4]], color="#8a5a3a", lw=1.2)
    for y in ys:
        ax.plot([cx - 0.25, cx + 0.25], [y, y], color="#8a5a3a", lw=1.6)
    # diameter line divided into five eyes
    ax.plot([cx - 2.6, cx + 2.6], [cy, cy], color="#8a5a3a", lw=1.2)
    eye_w = 5.2 / 5
    for i in range(5):
        x0 = cx - 2.6 + i * eye_w
        ax.add_patch(Ellipse((x0 + eye_w / 2, cy), eye_w * 0.8, 0.45,
                             fc="white", ec="#2b2118", lw=1.0))
        ax.add_patch(Circle((x0 + eye_w / 2, cy), 0.12, fc="#2b2118"))
    # nose on the perpendicular, mouth on the perpendicular
    ax.plot([cx, cx + 0.3, cx], [cy, cy + 1.5, cy + 1.8],
            color="#2b2118", lw=1.4)
    ax.plot([cx - 0.7, cx + 0.7], [cy + 2.6, cy + 2.6], color="#8a3a2a", lw=2.2)
    # ears: tops parallel to the eyebrows
    ax.add_patch(Ellipse((cx - 2.7, cy - 0.2), 0.35, 1.0, fc="#f7e8d0",
                         ec="#2b2118", lw=1.0))
    ax.add_patch(Ellipse((cx + 2.7, cy - 0.2), 0.35, 1.0, fc="#f7e8d0",
                         ec="#2b2118", lw=1.0))
    labels = [
        (ys[0], "قمة الرأس"), (ys[1], "أعلى الجبهة"), (ys[2], "الحاجبان"),
        (ys[3], "أسفل الأنف"), (ys[4], "الذقن"),
    ]
    for y, label in labels:
        T(ax, 8.0, y, label, size=12, ha="left", va="center")
    T(ax, 5.0, 9.6, "الوجه أربعة أقسام وخمسة أعين", size=15, bold=True)
    T(ax, 5.0, 0.3, "الأنف مركز الوجه", size=12)
    save(fig, "enfield_fig2_face.png")


# ---------------------------------------------------------------- fig 3
def fig3_geometric():
    """First exercises: arches, circles, ovals, cones, cylinders, squares."""
    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.set_xlim(0, 12); ax.set_ylim(0, 6); blank(ax)
    ax.invert_yaxis()
    ink = "#2b2118"
    # arch
    ax.add_patch(Polygon([[0.6, 3.6], [0.6, 2.2], [1.5, 1.2], [2.4, 2.2],
                          [2.4, 3.6]], closed=False, fill=False, ec=ink, lw=1.8))
    # circle
    ax.add_patch(Circle((4.2, 2.4), 1.2, fc="none", ec=ink, lw=1.8))
    # oval
    ax.add_patch(Ellipse((7.0, 2.4), 2.6, 1.6, fc="none", ec=ink, lw=1.8))
    # cone
    ax.add_patch(Polygon([[9.2, 3.6], [10.4, 1.2], [11.6, 3.6]], closed=True,
                         fc="none", ec=ink, lw=1.8))
    ax.add_patch(Ellipse((10.4, 3.6), 2.4, 0.5, fc="none", ec=ink, lw=1.8))
    # cylinder
    ax.add_patch(Rectangle((0.8, 4.6), 1.8, 0.9, fc="none", ec=ink, lw=1.8))
    ax.add_patch(Ellipse((1.7, 4.6), 1.8, 0.5, fc="none", ec=ink, lw=1.8))
    # square
    ax.add_patch(Rectangle((4.4, 4.5), 1.2, 1.2, fc="none", ec=ink, lw=1.8))
    T(ax, 1.5, 4.15, "قوس", size=13)
    T(ax, 4.2, 4.15, "دائرة", size=13)
    T(ax, 7.0, 4.15, "شكل بيضوي", size=13)
    T(ax, 10.4, 4.35, "مخروط", size=13)
    T(ax, 1.7, 5.85, "أسطوانة", size=13)
    T(ax, 5.0, 5.85, "مربع", size=13)
    T(ax, 6.0, 0.6, "الأشكال الهندسية أول التمارين", size=15, bold=True)
    save(fig, "enfield_fig3_geometric.png")


# ---------------------------------------------------------------- fig 4
def fig4_sphere():
    """Round body: brightest light, deepening shade, reflected light."""
    size = 700
    yy, xx = np.mgrid[0:size, 0:size]
    cx, cy, R = size * 0.44, size * 0.42, size * 0.27
    dx, dy = xx - cx, yy - cy
    r = np.sqrt(dx ** 2 + dy ** 2)
    inside = r <= R
    lx, ly, lz = -0.55, -0.65, 0.55
    n = np.sqrt(lx ** 2 + ly ** 2 + lz ** 2)
    lx, ly, lz = lx / n, ly / n, lz / n
    z = np.sqrt(np.clip(R ** 2 - r ** 2, 0, None)) / R
    nx, ny = dx / R, dy / R
    lambert = np.clip(nx * lx + ny * ly + z * lz, -1, 1)
    # lit side bright; shade deepens about three quarters through; then a
    # reflected light lifts the extreme edge, and the outline blends
    value = np.where(lambert > 0, 0.45 + 0.55 * lambert,
                     0.10 + 0.10 * np.abs(lambert))
    value = np.where(np.abs(lambert) < 0.06, 0.42, value)
    ground = np.full((size, size), 0.85)
    ground[yy < int(size * 0.60)] = 0.60
    sh_cx, sh_cy = cx + 120, cy + R + 35
    sh = ((xx - sh_cx) / 200) ** 2 + ((yy - sh_cy) / 45) ** 2
    ground = np.where(sh < 1, 0.85 - 0.45 * np.exp(-sh * 2.0), ground)
    canvas = np.where(inside, value, ground)
    rgb = np.stack([canvas] * 3, axis=-1)
    fig = plt.figure(figsize=(8, 8))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.imshow(np.clip(rgb, 0, 1))
    ax.set_axis_off()
    # labels placed with figure coordinates
    fig.text(0.30, 0.86, ar("ألمع نقطة"), fontsize=14, ha="center",
             color="#2b2118")
    fig.text(0.84, 0.58, ar("خط الفاصل"), fontsize=14, ha="center",
             color="#2b2118")
    fig.text(0.70, 0.30, ar("ضوء منعكس"), fontsize=14, ha="center",
             color="#2b2118")
    fig.text(0.62, 0.10, ar("ظل مصبوب"), fontsize=14, ha="center",
             color="#2b2118")
    fig.text(0.5, 0.95, ar("الضوء والظل على جسم مستدير"), fontsize=16,
             ha="center", fontweight="bold", color="#2b2118")
    save(fig, "enfield_fig4_sphere.png")
    return float(value[inside].max()), float(value[inside].min())


# ---------------------------------------------------------------- fig 5
def fig5_aerial():
    """Aerial perspective: far hills pale and blue, near ground decided."""
    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.set_xlim(0, 10); ax.set_ylim(0, 5); blank(ax)
    x = np.linspace(0, 10, 400)
    # sky: pure blue at the zenith, paler and warmer toward the horizon
    for i, yy in enumerate(np.linspace(5, 2.6, 24)):
        t = i / 23
        ax.add_patch(Rectangle((0, yy), 10, 0.11,
                               color=(0.55 + 0.35 * t, 0.72 + 0.18 * t,
                                      0.90 - 0.10 * t), zorder=0))
    # far hills: faint blue purple vapour
    far = 3.1 + 0.25 * np.sin(x * 0.7 + 0.5)
    ax.fill_between(x, far, 2.2, color="#9aa8c4", zorder=1)
    ax.plot(x, far, color="#7d8aa8", lw=1)
    # middle hills: stronger, greener, with a smooth darker swell
    mid = 2.5 + 0.35 * np.sin(x * 0.5 + 2.0)
    ax.fill_between(x, mid, 1.2, color="#7d9b76", zorder=2)
    mid2 = 2.3 + 0.3 * np.sin(x * 0.5 + 3.5)
    ax.fill_between(x, mid2, 1.2, color="#5d7f57", zorder=2)
    # foreground: decided boundary, strong colours, varied tints
    fg = 1.5 + 0.3 * np.sin(x * 0.9 + 1.0)
    ax.fill_between(x, fg, 0, color="#4c6b3f", zorder=3)
    fg2 = 1.2 + 0.25 * np.sin(x * 0.9 + 3.0)
    ax.fill_between(x, fg2, 0, color="#6b8f4f", zorder=3)
    # a tree in the foreground, species readable
    ax.plot([7.8, 7.8], [1.2, 2.6], color="#4a3525", lw=4,
            solid_capstyle="round", zorder=4)
    ax.add_patch(Circle((7.8, 2.9), 0.55, fc="#3f6034", ec="none", zorder=4))
    ax.add_patch(Circle((7.3, 2.6), 0.4, fc="#557a44", ec="none", zorder=4))
    ax.add_patch(Circle((8.3, 2.6), 0.4, fc="#557a44", ec="none", zorder=4))
    T(ax, 2.0, 4.55, "سماء صافية", size=13, color="#1f2a44")
    T(ax, 2.0, 3.55, "بعيد", size=13, color="#3a4666")
    T(ax, 5.0, 2.15, "وسط", size=13, color="#2f4a2a")
    T(ax, 2.2, 0.7, "قريب", size=13, color="white")
    T(ax, 5.0, 5.0 - 0.35, "المنظور الهوائي", size=15, bold=True)
    save(fig, "enfield_fig5_aerial.png")


# ---------------------------------------------------------------- fig 6
def fig6_oil_stages():
    """Three stages of oil painting: dead-colour, second, finishing."""
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.6))
    titles = ["التلوين الميت", "الرسم الثاني", "الإنهاء"]
    for ax, title, stage in zip(axes, titles, [0, 1, 2]):
        ax.set_xlim(0, 10); ax.set_ylim(0, 10); blank(ax)
        ax.invert_yaxis()
        # a head in three-quarter view, same outline, growing modelling
        head = ax.add_patch(Ellipse((5, 4.6), 5.4, 7.0, fc="#e8b98a",
                                    ec="#2b2118", lw=1.4))

        def shade(cx, cy, w, h, color, alpha):
            p = Ellipse((cx, cy), w, h, fc=color, ec="none", alpha=alpha)
            p.set_clip_path(head)
            ax.add_patch(p)

        if stage == 0:
            # flat light red tint only, faint shadow mass
            shade(6.4, 5.2, 2.2, 5.6, "#d8a070", 0.55)
        elif stage == 1:
            # scumbled middle tints and glazed shadows
            shade(6.4, 5.2, 2.2, 5.6, "#b97a4e", 0.7)
            shade(3.8, 3.4, 1.8, 1.8, "#f2c898", 0.8)
            shade(6.8, 6.4, 1.2, 2.4, "#8a5a34", 0.6)
        else:
            # finished: highlights, deep shadow, reflected light, features
            shade(6.4, 5.2, 2.2, 5.6, "#a86a42", 0.75)
            shade(3.8, 3.4, 1.8, 1.8, "#f7d3a0", 0.9)
            shade(7.6, 6.6, 0.7, 1.8, "#c98a5a", 0.8)
            ax.add_patch(Ellipse((3.6, 4.4), 0.55, 0.3, fc="white",
                                 ec="#2b2118", lw=0.9))
            ax.add_patch(Circle((3.6, 4.4), 0.12, fc="#2b2118"))
            ax.plot([5.0, 5.3, 5.0], [4.6, 6.0, 6.2], color="#2b2118", lw=1.2)
            ax.plot([4.3, 5.7], [7.2, 7.2], color="#8a3a2a", lw=2.0)
        T(ax, 5.0, 9.4, title, size=14, bold=True)
    fig.text(0.5, 0.94, ar("مراحل الرسم بالزيت ثلاث"), fontsize=16,
             fontweight="bold", ha="center")
    fig.subplots_adjust(top=0.86, bottom=0.10, left=0.04, right=0.96)
    save(fig, "enfield_fig6_oil_stages.png")


def main():
    fig1_proportions()
    fig2_face()
    fig3_geometric()
    smax, smin = fig4_sphere()
    print(f"fig4 sphere: lit max {smax:.2f}, shadow min {smin:.2f}")
    fig5_aerial()
    fig6_oil_stages()
    print("All 6 figures written. OK")


if __name__ == "__main__":
    main()
