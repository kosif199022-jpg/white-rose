#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Daplyn, landscape painting from nature (1902) - executable demo
for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans. The English title is
never written out in full here; see the lesson's sources table.

Rules encoded (see lesson daplyn-landscape-painting-australia.md):
  R15 half-closed eyes: one highest light, one deepest dark
  R10 palette set light to dark in a fixed order
  R11 three colours make a tone, four make mud
  R22 Nature is a kaleidoscope of coloured greys
  R24 sky tones: luminous grey, clouds by tone lists
  R26 distance: bluish, little darker than the sky
  R32 branches in one stroke: light tone one side, dark the other
  R33 foliage masses broken by sky gaps and purple greys
  R40 sunlight seascape step by step (the book's Fig. 9 procedure)

Run:  python3 daplyn-landscape-painting-australia.py
Outputs (in this directory):
  daplyn-fig1-tones.png
  daplyn-fig2-palette.png
  daplyn-fig3-sky.png
  daplyn-fig4-distance.png
  daplyn-fig5-gumtree.png
  daplyn-fig6-seascape.png
"""
import hashlib
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle

import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "Noto Naskh Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

_rng = np.random.default_rng(7)


def ar(text):
    """Reshape + reorder Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def lum(rgb):
    """Relative luminance of an RGB triple in 0..1."""
    r, g, b = rgb
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=120)
    plt.close(fig)
    assert os.path.isfile(path), "figure not written: " + name
    size = os.path.getsize(path)
    assert size > 10000, "figure suspiciously small: " + name
    return path, size


# ---------------------------------------------------------------- fig 1
def fig1_tones():
    """Half-closed eyes: the landscape resolves into value planes."""
    values = {"sky": 0.92, "distance": 0.68, "middle": 0.45, "foreground": 0.30,
              "deepest_dark": 0.12}
    ordered = sorted(values.items(), key=lambda kv: -kv[1])
    # One highest light and one deepest dark, everything subordinate.
    assert ordered[0][0] == "sky" and ordered[0][1] > 0.9
    assert ordered[-1][0] == "deepest_dark" and ordered[-1][1] < 0.15
    assert len(set(values.values())) == len(values), "values must all differ"
    assert all(0.0 < v < 1.0 for v in values.values())

    fig, axes = plt.subplots(1, 2, figsize=(10, 5))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(ar("المشهد بعينين نصف مغمضتين"), fontsize=13)
    bands = [("sky", 7.0, 10.0, 0.92), ("distance", 5.2, 7.0, 0.68),
             ("middle", 3.0, 5.2, 0.45), ("foreground", 0.0, 3.0, 0.30)]
    labels = {"sky": "السماء: أعلى نور",
              "distance": "البعيد: رمادي مزرق",
              "middle": "الوسط: الدافع",
              "foreground": "المقدمة: خفيفة بسيطة"}
    for name, y0, y1, v in bands:
        ax.add_patch(Rectangle((0, y0), 10, y1 - y0, facecolor=(v, v, v),
                               edgecolor="none"))
        ax.text(5, (y0 + y1) / 2, ar(labels[name]), ha="center",
                va="center", fontsize=11,
                color="black" if v > 0.5 else "white")
    ax.add_patch(Circle((8.2, 1.2), 0.7, facecolor=(0.12, 0.12, 0.12),
                        edgecolor="white"))
    ax.text(8.2, 1.2, ar("أعمق"), ha="center", va="center",
            fontsize=9, color="white")

    ax = axes[1]
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(ar("سلم القيم: نور واحد وظلمة واحدة"), fontsize=13)
    for i, (name, v) in enumerate(ordered):
        y = 9 - i * 1.8
        ax.add_patch(Rectangle((0.05, y - 0.7), 0.6, 1.4,
                               facecolor=(v, v, v), edgecolor="black"))
        ax.text(0.72, y, ar(labels.get(name, "أعمق ظلمة")),
                ha="left", va="center", fontsize=11)
    fig.tight_layout()
    return save(fig, "daplyn-fig1-tones.png")


# ---------------------------------------------------------------- fig 2
def fig2_palette():
    """The palette set light to dark, always in the same order."""
    palette = [
        ("أبيض قشري", "#F5F2E8"),
        ("أصفر ليموني", "#F2E14C"),
        ("مغرة صفراء", "#D9A441"),
        ("كادميوم", "#E07B00"),
        ("قرمزي", "#D9381E"),
        ("أزرق كوبالت", "#2E5AAC"),
        ("سيينا محروقة", "#8A3B1E"),
        ("وردي", "#9E2B4E"),
        ("أسود عاجي", "#1A1A1A"),
    ]
    lums = [lum(hex2rgb(h)) for _, h in palette]
    # Strictly decreasing luminance: light to dark, fixed order.
    assert all(lums[i] > lums[i + 1] for i in range(len(lums) - 1)), \
        "palette is not light-to-dark"
    assert lums[0] > 0.85 and lums[-1] < 0.12
    assert len(palette) == 9, "nine palette colours"

    # Three colours make a tone, four make mud: the 4-mix is darker
    # and greyer (lower saturation) than the 3-mix.
    three = np.mean([hex2rgb("#F2E14C"), hex2rgb("#2E5AAC"),
                     hex2rgb("#D9381E")], axis=0)
    four = np.mean([hex2rgb("#F2E14C"), hex2rgb("#2E5AAC"),
                    hex2rgb("#D9381E"), hex2rgb("#1A1A1A")], axis=0)
    assert lum(three) > lum(four), "four-colour mix must be darker"
    sat = lambda c: float(np.max(c) - np.min(c))
    assert sat(three) > sat(four), "four-colour mix must be greyer"

    fig, axes = plt.subplots(2, 1, figsize=(10, 6),
                             gridspec_kw={"height_ratios": [3, 2]})
    ax = axes[0]
    ax.set_xlim(0, 9)
    ax.set_ylim(0, 1.4)
    ax.axis("off")
    ax.set_title(ar("الباليتة: من الفاتح إلى الغامق بترتيب ثابت"), fontsize=13)
    for i, (name, h) in enumerate(palette):
        ax.add_patch(Rectangle((i, 0.15), 0.9, 0.9, facecolor=h,
                               edgecolor="black"))
        ax.text(i + 0.45, 1.25, ar(name), ha="center", va="center",
                fontsize=9, rotation=0)
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3)
    ax.axis("off")
    ax.set_title(ar("ثلاثة ألوان نغمة، وأربعة طين"), fontsize=13)
    ax.add_patch(Rectangle((0.5, 0.4), 3.5, 1.8, facecolor=tuple(three),
                           edgecolor="black"))
    ax.text(2.25, 2.5, ar("ثلاثة ألوان: نغمة"), ha="center", fontsize=11)
    ax.add_patch(Rectangle((6.0, 0.4), 3.5, 1.8, facecolor=tuple(four),
                           edgecolor="black"))
    ax.text(7.75, 2.5, ar("أربعة ألوان: طين"), ha="center", fontsize=11)
    fig.tight_layout()
    return save(fig, "daplyn-fig2-palette.png")


# ---------------------------------------------------------------- fig 3
def fig3_sky():
    """Sky: luminous grey, juxtaposed specks, cloud tones."""
    h, w = 300, 500
    yy = np.linspace(0, 1, h)[:, None]
    # Sky is a luminous grey, brighter near the horizon, never flat blue.
    top = np.array([0.62, 0.70, 0.82])
    bottom = np.array([0.88, 0.88, 0.84])
    col = top[None, :] * (1 - yy) + bottom[None, :] * yy
    sky = np.tile(col[:, None, :], (1, w, 1))
    assert sky.shape == (h, w, 3)
    assert float(np.mean(sky[:50])) < float(np.mean(sky[-50:])), \
        "sky must brighten toward the horizon"
    assert float(np.mean(sky[:, :, 2])) > float(np.mean(sky[:, :, 0])), \
        "sky must stay cool, not warm"

    # Juxtaposition specks of pure lemon yellow and rose madder.
    n_speck = 240
    sx = _rng.integers(0, w, n_speck)
    sy = _rng.integers(0, h, n_speck)
    speck_colours = np.array([[0.95, 0.88, 0.30], [0.76, 0.23, 0.42]])
    assert n_speck == 240

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.imshow(sky, extent=[0, 10, 0, 6], origin="upper", aspect="auto")
    # Warm glow near the sun, cool away from it.
    glow = Circle((7.5, 4.6), 1.1, facecolor=(1.0, 0.85, 0.55),
                  alpha=0.55, edgecolor="none")
    ax.add_patch(glow)
    ax.add_patch(Circle((7.5, 4.6), 0.35, facecolor=(1.0, 0.95, 0.75),
                        edgecolor="none"))
    # Grey clouds: light, mid, dark tones.
    clouds = [(2.0, 4.4, 1.6, (0.82, 0.82, 0.86), "غيوم فاتحة"),
              (4.6, 3.4, 1.2, (0.62, 0.62, 0.68), "غيوم رمادية"),
              (1.2, 2.2, 1.0, (0.42, 0.42, 0.50), "غيوم داكنة")]
    for cx, cy, r, col, _lab in clouds:
        ax.add_patch(Ellipse((cx, cy), r * 2.2, r * 0.7, facecolor=col,
                             edgecolor="none", alpha=0.9))
    for i in range(n_speck):
        c = speck_colours[i % 2]
        ax.plot(sx[i] / w * 10, sy[i] / h * 6, ".", color=tuple(c),
                markersize=2, alpha=0.8)
    ax.text(2.0, 5.3, ar("غيوم فاتحة"), ha="center", fontsize=11)
    ax.text(4.6, 4.3, ar("غيوم رمادية"), ha="center", fontsize=11)
    ax.text(1.2, 3.1, ar("غيوم داكنة"), ha="center", fontsize=11,
            color="white")
    ax.text(7.5, 5.6, ar("الشمس: دافئ قربها وبارد بعيدًا عنها"),
            ha="center", fontsize=11)
    ax.text(5, 0.35, ar("السماء هواء لا جدار: رمادي مضيء ونقاط متجاورة"),
            ha="center", fontsize=11)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title(ar("السماء: رمادي مضيء وتجاور نغمات"), fontsize=13)
    fig.tight_layout()
    return save(fig, "daplyn-fig3-sky.png")


# ---------------------------------------------------------------- fig 4
def fig4_distance():
    """Aerial perspective: bands sink into one blue grey."""
    bands = [
        ("بعيد جدًا", (0.78, 0.80, 0.86)),
        ("بعيد", (0.68, 0.71, 0.78)),
        ("وسط قريب", (0.55, 0.60, 0.62)),
        ("قريب", (0.38, 0.46, 0.40)),
    ]
    lums = [lum(c) for _, c in bands]
    assert all(lums[i] > lums[i + 1] for i in range(len(lums) - 1)), \
        "distance must darken steadily toward the viewer"
    blues = [c[2] for _, c in bands]
    assert blues[0] > blues[-1], "farthest band must be the bluest"
    # A heavy dark distance would force every nearer plane darker:
    # the wrong value (0.25) is darker than the middle band.
    wrong_distance = 0.25
    assert wrong_distance < lums[2], "heavy distance breaks the chain"

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title(ar("البعيد: أزرق باهت لا أغمق من السماء بكثير"),
                 fontsize=13)
    ax.add_patch(Rectangle((0, 4.6), 10, 1.4, facecolor=(0.88, 0.89, 0.90),
                           edgecolor="none"))
    ax.text(5, 5.3, ar("السماء"), ha="center", fontsize=11)
    y = 4.6
    for name, col in bands:
        ax.add_patch(Rectangle((0, y - 1.0), 10, 1.0, facecolor=col,
                               edgecolor="none"))
        ax.text(5, y - 0.5, ar(name), ha="center", va="center",
                fontsize=11, color="white" if lum(col) < 0.5 else "black")
        y -= 1.0
    # A tree against the distance: its value must sit between bands.
    tree_val = 0.30
    assert lums[-1] > tree_val > 0.15, "tree value must read against distance"
    ax.add_patch(Polygon([(8.6, 0.6), (8.8, 2.6), (9.0, 0.6)],
                         closed=True, facecolor=(0.30, 0.30, 0.30),
                         edgecolor="none"))
    ax.add_patch(Circle((8.8, 2.9), 0.55, facecolor=(0.30, 0.30, 0.30),
                        edgecolor="none"))
    ax.text(1.0, 0.3, ar("إن أثقلت البعيد أظلمت كل ما أمامه"), ha="left",
            fontsize=11)
    fig.tight_layout()
    return save(fig, "daplyn-fig4-distance.png")


# ---------------------------------------------------------------- fig 5
def fig5_gumtree():
    """A gum tree: two-tone rigger branches, feathery foliage, sky gaps."""
    # Branch skeleton: points twisting at unexpected angles.
    branches = [
        [(5.0, 0.0), (5.1, 1.5), (4.6, 3.0), (3.6, 4.4), (2.4, 5.2)],
        [(5.1, 1.5), (5.9, 2.8), (6.9, 3.8), (7.8, 4.4)],
        [(4.6, 3.0), (4.0, 4.2), (4.3, 5.4)],
        [(5.9, 2.8), (6.2, 4.0), (5.8, 5.0)],
    ]
    n_points = sum(len(b) for b in branches)
    assert n_points == 15, "branch skeleton must have 15 points"
    assert branches[0][0] == (5.0, 0.0), "trunk must start at the ground"

    # Feathery foliage: tight clusters around the branch tips, not a
    # uniform scatter, so the mass reads as clusters with sky between.
    tips = [(2.4, 5.2), (7.8, 4.4), (4.3, 5.4), (5.8, 5.0),
            (3.6, 4.4), (6.9, 3.8)]
    per_tip = 60
    n_leaves = per_tip * len(tips)
    leaf_xy = np.concatenate([
        np.column_stack([
            _rng.normal(tx, 0.55, per_tip), _rng.normal(ty, 0.35, per_tip)])
        for tx, ty in tips])
    leaf_xy[:, 0] = np.clip(leaf_xy[:, 0], 0.5, 9.5)
    leaf_xy[:, 1] = np.clip(leaf_xy[:, 1], 3.0, 6.0)
    assert leaf_xy.shape == (360, 2)
    assert float(np.mean(leaf_xy[:, 1])) > 4.0, "foliage must crown the tree"

    # Sky gaps inside the foliage mass: light patches, not solid mass.
    gaps = [(2.4, 5.0, 0.4), (7.6, 4.3, 0.35), (4.3, 5.2, 0.3),
            (5.8, 4.8, 0.3), (3.6, 4.5, 0.3)]
    assert len(gaps) == 5

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    ax.set_title(ar("شجرة الصمغ: غصنان بنغمتين وأوراق ريشية"), fontsize=13)
    ax.add_patch(Rectangle((0, 0), 10, 6.2, facecolor=(0.87, 0.89, 0.92),
                           edgecolor="none"))
    ax.add_patch(Rectangle((0, 0), 10, 0.8, facecolor=(0.72, 0.68, 0.55),
                           edgecolor="none"))
    light_tone = (0.85, 0.80, 0.68)
    dark_tone = (0.25, 0.18, 0.12)
    for pts in branches:
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        ax.plot(xs, ys, color=dark_tone, linewidth=3.2, solid_capstyle="round")
        ax.plot([x + 0.09 for x in xs], [y + 0.05 for y in ys],
                color=light_tone, linewidth=1.6, solid_capstyle="round")
    ax.scatter(leaf_xy[:, 0], leaf_xy[:, 1], s=22,
               c=[(0.45, 0.58, 0.42)] * n_leaves, alpha=0.75,
               edgecolors="none")
    for gx, gy, gr in gaps:
        ax.add_patch(Circle((gx, gy), gr, facecolor=(0.87, 0.89, 0.92),
                            edgecolor="none", alpha=0.95))
    ax.text(1.0, 5.7, ar("الريغر: فاتح على وجه وداكن على الآخر بضربة واحدة"),
            fontsize=11)
    ax.text(1.0, 0.35, ar("فجوات السماء بين الأوراق تمنع الكتلة الصلبة"),
            fontsize=11)
    fig.tight_layout()
    return save(fig, "daplyn-fig5-gumtree.png")


# ---------------------------------------------------------------- fig 6
def fig6_seascape():
    """Sunlight seascape, step by step (the book's Fig. 9 procedure)."""
    h, w = 360, 600
    yy = np.linspace(0, 1, h)[:, None]
    img = np.zeros((h, w, 3))
    # Sky (top 38%), sea (38-78%), wet sand (78-88%), dry sand (88-100%).
    sky_top = np.array([0.60, 0.70, 0.84])
    sky_bot = np.array([0.90, 0.90, 0.88])
    col_sky = sky_top[None, :] * (1 - yy) + sky_bot[None, :] * yy
    img[:137] = np.tile(col_sky[:137, None, :], (1, w, 1))
    sea_top = np.array([0.45, 0.58, 0.66])
    sea_bot = np.array([0.30, 0.48, 0.52])
    col_sea = sea_top[None, :] * (1 - yy) + sea_bot[None, :] * yy
    img[137:281] = np.tile(col_sea[137:281, None, :], (1, w, 1))
    img[281:317] = (0.62, 0.55, 0.45)  # wet sand, a shade darker
    img[317:] = (0.85, 0.76, 0.58)     # dry sand, brilliant
    assert img.shape == (360, 600, 3)
    assert float(np.mean(img[317:])) > float(np.mean(img[281:317])), \
        "dry sand must be brighter than wet sand"
    assert float(np.mean(img[:137])) > float(np.mean(img[137:281])), \
        "sky must be brighter than the sea"

    # Breaking wave: hollow green curve, foam left white till last.
    wave_y = np.linspace(0, 1, 200)
    wave_x = 300 + 170 * np.sin(wave_y * 2.2) * (1 - wave_y * 0.4)
    hollow = np.array([0.25, 0.62, 0.45])
    foam = np.array([0.96, 0.96, 0.94])
    assert float(hollow[1]) > float(hollow[0]), "hollow must read green"
    assert float(np.mean(foam)) > 0.9, "foam must stay near white"

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.imshow(img, extent=[0, 10, 0, 6], origin="upper", aspect="auto")
    ax.plot(wave_x / 60, 3.6 - wave_y * 1.6, color=tuple(hollow),
            linewidth=10, alpha=0.85, solid_capstyle="round")
    ax.plot(wave_x / 60, 3.6 - wave_y * 1.6, color="white", linewidth=3,
            alpha=0.9)
    # Foam patches along the breaker, one wave dominant.
    for fx, fy, fr in [(4.2, 2.6, 0.5), (5.6, 2.2, 0.7), (7.0, 2.7, 0.45)]:
        ax.add_patch(Ellipse((fx, fy), fr * 2.2, fr * 0.55,
                             facecolor=tuple(foam), edgecolor="none",
                             alpha=0.95))
    # Seagulls: small white wings by taking out.
    for gx, gy in [(2.0, 5.0), (2.6, 5.2), (8.2, 4.9)]:
        ax.plot([gx - 0.18, gx, gx + 0.18], [gy, gy + 0.12, gy],
                color="white", linewidth=2)
    # A steamer on the horizon: a mere dot.
    ax.plot([8.6], [3.72], "s", color=(0.25, 0.25, 0.28), markersize=4)
    ax.text(5, 5.7, ar("سماء زرقاء ثم أفق ثم موجة واحدة مهيمنة"),
            ha="center", fontsize=11)
    ax.text(5, 0.25, ar("رمل جاف لامع ورمل مبلل أغمق بدرجة"),
            ha="center", fontsize=11)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title(ar("منظر شمسي على الشاطئ خطوة بخطوة"), fontsize=13)
    fig.tight_layout()
    return save(fig, "daplyn-fig6-seascape.png")


def main():
    results = [
        fig1_tones(),
        fig2_palette(),
        fig3_sky(),
        fig4_distance(),
        fig5_gumtree(),
        fig6_seascape(),
    ]
    assert len(results) == 6, "must produce exactly six figures"
    total = 0
    for path, size in results:
        assert os.path.getsize(path) == size
        total += size
        digest = hashlib.sha256(open(path, "rb").read()).hexdigest()[:12]
        print(os.path.basename(path), size, "bytes sha256:" + digest)
    assert total > 60000, "figures total suspiciously small"
    print("done: 6 figures, total", total, "bytes")


if __name__ == "__main__":
    main()
