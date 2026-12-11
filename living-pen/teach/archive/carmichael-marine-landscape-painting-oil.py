#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Carmichael — Marine and landscape painting in oil (1880).
Programmatic reconstructions of the book's procedures.
Six figures, deterministic, no copied images.
Run: python3 carmichael-marine-landscape-painting-oil.py
"""
import glob
import hashlib
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Ellipse, Polygon, Rectangle

import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- fonts
for path in glob.glob("/usr/share/fonts/truetype/noto/NotoSansArabic*.ttf"):
    try:
        font_manager.fontManager.addfont(path)
    except Exception:
        pass
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=100)
    plt.close(fig)
    return path


def lum(rgb):
    rgb = np.asarray(rgb, dtype=float)
    return float(0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2])


def mix(c1, c2, t):
    """Linear mix of two RGB colours, t in [0, 1]."""
    return tuple(float(a + (b - a) * t) for a, b in zip(c1, c2))


# ---------------------------------------------------------------- palette
# The book's six-tint prismatic scale for sun-light, brightest to deepest.
TINTS = [
    (0.98, 0.85, 0.55),  # 1 Naples yellow / cadmium + vermilion + cobalt
    (0.78, 0.55, 0.38),  # 2 raw sienna / brown ochre + vermilion + madder + French blue
    (0.55, 0.35, 0.30),  # 3 light red / Indian red + brown ochre + indigo + ultramarine
    (0.38, 0.25, 0.22),  # 4 raw umber + madder brown + indigo + burnt sienna
    (0.25, 0.15, 0.13),  # 5 burnt sienna + madder brown + lamp black
    (0.12, 0.08, 0.08),  # 6 burnt umber + madder purple / burnt lake + black
]
SKY_BLUE = (0.16, 0.30, 0.62)      # cobalt / ultramarine sky
SUN_YELLOW = (0.98, 0.85, 0.50)    # Naples yellow + white, the sun
SEA_DEEP = (0.10, 0.16, 0.24)      # distant sea: lamp black + cobalt
WATER_GREEN = (0.35, 0.45, 0.38)   # neutral luminous grey-green foresea

figures = []
checks = []


def check(label, cond):
    assert cond, "FAILED: %s" % label
    checks.append(label)
    print("OK  %s" % label)


# ================================================================ fig 1
# The six-tint prismatic scale (sun-light), brightest to deepest.
fig, ax = plt.subplots(figsize=(12, 8))
ax.set_xlim(0, 6)
ax.set_ylim(0, 10)
ax.axis("off")
ax.set_title(ar("السلم المنشوري الست درجات لضوء الشمس"), fontsize=20, pad=18)
for i, tint in enumerate(TINTS):
    ax.add_patch(Rectangle((0.4, 8.4 - i * 1.35), 4.6, 1.1, facecolor=tint,
                           edgecolor="black", linewidth=0.8))
    ax.text(5.3, 8.95 - i * 1.35, ar("الدرجة %d" % (i + 1)),
            fontsize=15, va="center")
# interpolated gradient strip below the six bars
grad = np.zeros((1, 600, 3))
for x in range(600):
    t = x / 599.0 * 5.0
    lo, hi = int(t), min(int(t) + 1, 5)
    grad[0, x] = mix(TINTS[lo], TINTS[hi], t - lo)
ax.imshow(grad, extent=(0.4, 5.0, 0.6, 1.6), aspect="auto")
ax.text(5.3, 1.1, ar("تدرج متصل"), fontsize=15, va="center")
# assertions: endpoints exact, luminance strictly decreasing down the scale
assert np.allclose(grad[0, 0], TINTS[0], atol=1e-9)
assert np.allclose(grad[0, -1], TINTS[5], atol=1e-9)
lums = [lum(t) for t in TINTS]
assert all(lums[i] > lums[i + 1] for i in range(5)), "scale must darken"
check("fig1 scale luminance strictly decreases 1..6: %s"
      % ["%.3f" % v for v in lums], True)
check("fig1 gradient endpoints equal tint 1 and tint 6", True)
figures.append(save(fig, "carmichael-marine-landscape-painting-oil_fig1_prismatic_scale.png"))

# ================================================================ fig 2
# Sunrise sky: zenith cobalt -> rose -> Naples yellow round the sun.
W, H = 600, 400
zenith = (0.16, 0.30, 0.62)
rose = (0.85, 0.50, 0.45)
horizon = (0.98, 0.85, 0.50)
img = np.zeros((H, W, 3))
for y in range(H):
    t = y / (H - 1.0)  # 0 top (zenith) -> 1 bottom (horizon)
    if t < 0.55:
        c = mix(zenith, rose, t / 0.55)
    else:
        c = mix(rose, horizon, (t - 0.55) / 0.45)
    img[y, :, :] = c
# sun disc near the horizon, Naples yellow + white
yy, xx = np.mgrid[0:H, 0:W]
sun = (xx - 300.0) ** 2 + (yy - 330.0) ** 2 <= 42.0 ** 2
img[sun] = SUN_YELLOW
# sea band: same sky colours, one tone colder
sea = img[360:400, :, :].copy()
img[360:400, :, :] = mix(tuple(sea[0, 0]), SEA_DEEP, 0.35)
fig, ax = plt.subplots(figsize=(12, 8))
ax.imshow(img, aspect="auto")
ax.axis("off")
ax.set_title(ar("سماء الشروق: من الكوبالت في السمت إلى الأصفر حول الشمس"), fontsize=18, pad=12)
ax.text(300, 385, ar("البحر أبرد بدرجة من السماء"), ha="center",
        fontsize=14, color="white")
check("fig2 blue channel falls zenith->horizon: %.2f -> %.2f"
      % (img[0, 0, 2], img[350, 0, 2]), img[0, 0, 2] > img[350, 0, 2])
check("fig2 red channel rises zenith->horizon: %.2f -> %.2f"
      % (img[0, 0, 0], img[350, 0, 0]), img[350, 0, 0] > img[0, 0, 0])
check("fig2 sun disc is Naples yellow + white", np.allclose(img[330, 300], SUN_YELLOW))
check("fig2 sea band colder than sky above it",
      lum(img[380, 0]) < lum(img[350, 0]))
figures.append(save(fig, "carmichael-marine-landscape-painting-oil_fig2_sunrise_sky.png"))

# ================================================================ fig 3
# Wave section: light side of the crest in sky colour, shaded side warmer.
fig, ax = plt.subplots(figsize=(12, 8))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")
ax.set_title(ar("مقطع موجة: القمة بلون السماء والجانب المظلل أدفأ وأغنى"), fontsize=18, pad=14)
x = np.linspace(0, 10, 400)
y = 3.0 + 1.1 * np.sin(x * 1.4)
crest_rgb = SKY_BLUE
shade_rgb = mix((0.55, 0.38, 0.20), (0.16, 0.30, 0.62), 0.45)  # raw sienna + cobalt
ax.fill_between(x, y, 0.4, color=shade_rgb, alpha=0.9)
ax.fill_between(x, y, 0.4, where=(np.sin(x * 1.4) > 0.55),
                color=crest_rgb, alpha=0.95)
ax.plot(x, y, color=(0.05, 0.08, 0.12), linewidth=2)
ax.text(2.2, 5.2, ar("قمة مضيئة بلون السماء"), fontsize=15)
ax.text(6.0, 1.0, ar("جانب مظلل: سيينا خام + كوبالت"), fontsize=15,
        color="white")
check("fig3 crest colour equals sky colour", crest_rgb == SKY_BLUE)
check("fig3 shaded side warmer than crest (red higher)",
      shade_rgb[0] > crest_rgb[0])
check("fig3 wave amplitude 1.1 over base 3.0",
      abs(float(np.max(y) - 3.0) - 1.1) < 0.02)
figures.append(save(fig, "carmichael-marine-landscape-painting-oil_fig3_wave_section.png"))

# ================================================================ fig 4
# Scumble vs glaze on the same mid-tone base.
base = np.array([0.45, 0.38, 0.30])          # middle-tone base
white = np.array([1.0, 1.0, 1.0])
scumbled = 0.6 * base + 0.4 * white          # opaque veil, half-dry colour + white
glaze_film = np.array([0.55, 0.30, 0.15])    # transparent warm film (mummy/bitumen)
glazed = 0.55 * base + 0.45 * glaze_film     # glaze darkens and warms
fig, axes = plt.subplots(1, 3, figsize=(12, 8))
for axi, col, title in [
        (axes[0], base, "الأساس"),
        (axes[1], scumbled, "تمويه: أبيض معتم"),
        (axes[2], glazed, "تزجيج: شفاف دافئ")]:
    axi.imshow(np.tile(col, (200, 200, 1)))
    axi.set_title(ar(title), fontsize=16)
    axi.axis("off")
fig.suptitle(ar("التمويه يفتح ويبرّد، والتزجيج يعمّق ويدفئ"), fontsize=18)
check("fig4 scumble lightens the base: %.3f > %.3f"
      % (lum(scumbled), lum(base)), lum(scumbled) > lum(base))
check("fig4 glaze darkens the base: %.3f < %.3f"
      % (lum(glazed), lum(base)), lum(glazed) < lum(base))
check("fig4 glaze warms the base (red/blue ratio rises)",
      glazed[0] / glazed[2] > base[0] / base[2])
figures.append(save(fig, "carmichael-marine-landscape-painting-oil_fig4_scumble_vs_glaze.png"))

# ================================================================ fig 5
# Calm water: reflection = half the object colour + half the receiver colour.
def reflect(obj, recv):
    return tuple(0.5 * a + 0.5 * b for a, b in zip(obj, recv))

hull = (0.10, 0.08, 0.08)          # dark hull: bitumen + mummy + black
sail = (0.85, 0.78, 0.62)          # light sail
water = (0.30, 0.38, 0.45)         # calm water, sky colour, a tone stronger
hull_refl = reflect(hull, water)
sail_refl = reflect(sail, water)
fig, ax = plt.subplots(figsize=(12, 8))
ax.set_xlim(0, 10)
ax.set_ylim(0, 8)
ax.axis("off")
ax.set_title(ar("ماء هادئ: الانعكاس نصف لون الجسم ونصف لون الماء"), fontsize=18, pad=14)
ax.add_patch(Rectangle((0, 0), 10, 4, facecolor=water))
ax.add_patch(Rectangle((0, 4), 10, 4, facecolor=(0.75, 0.80, 0.88)))
# sail above the waterline, hull on it
ax.add_patch(Polygon([(4.2, 4.0), (4.2, 7.2), (6.4, 4.0)], closed=True,
                     facecolor=sail, edgecolor="black"))
ax.add_patch(Polygon([(3.4, 4.0), (7.0, 4.0), (6.6, 3.4), (3.8, 3.4)],
                     closed=True, facecolor=hull, edgecolor="black"))
# reflections below the waterline, slightly wavy edges via short segments
ax.add_patch(Polygon([(4.2, 4.0), (4.2, 1.6), (6.4, 4.0)], closed=True,
                     facecolor=sail_refl, edgecolor="none", alpha=0.9))
ax.add_patch(Polygon([(3.4, 4.0), (7.0, 4.0), (6.6, 3.2), (3.8, 3.2)],
                     closed=True, facecolor=hull_refl, edgecolor="none", alpha=0.9))
ax.text(1.0, 7.4, ar("شراع"), fontsize=15)
ax.text(1.0, 1.2, ar("انعكاس الشراع"), fontsize=15, color="white")
check("fig5 reflection formula: 0.5*object + 0.5*receiver",
      np.allclose(hull_refl, (0.20, 0.23, 0.265), atol=1e-9))
check("fig5 dark hull reflection lighter than hull: %.3f > %.3f"
      % (lum(hull_refl), lum(hull)),
      lum(hull_refl) > lum(hull))
check("fig5 light sail reflection darker than sail: %.3f < %.3f"
      % (lum(sail_refl), lum(sail)),
      lum(sail_refl) < lum(sail))
figures.append(save(fig, "carmichael-marine-landscape-painting-oil_fig5_calm_reflections.png"))

# ================================================================ fig 6
# Storm sky: dark cloud masses that the eye can still penetrate,
# pearly light breaks, distant sea below.
fig, ax = plt.subplots(figsize=(12, 8))
ax.set_xlim(0, 10)
ax.set_ylim(0, 8)
ax.axis("off")
ax.set_title(ar("سماء عاصفة: كتل داكنة غير معتمة وفواصل لؤلؤية"), fontsize=18, pad=14)
ax.add_patch(Rectangle((0, 0), 10, 8, facecolor=(0.55, 0.58, 0.62)))
cloud_dark = (0.16, 0.17, 0.20)
cloud_mid = (0.30, 0.31, 0.35)
pearl = (0.82, 0.80, 0.78)
for (cx, cy, w, h, col) in [
        (2.0, 6.4, 4.6, 1.8, cloud_dark),
        (5.2, 5.6, 5.0, 1.6, cloud_mid),
        (7.6, 6.8, 3.6, 1.4, cloud_dark),
        (1.2, 4.6, 3.4, 1.2, cloud_mid)]:
    ax.add_patch(Ellipse((cx, cy), w, h, facecolor=col, edgecolor="none"))
ax.add_patch(Ellipse((4.6, 5.0), 2.2, 0.7, facecolor=pearl, edgecolor="none"))
ax.add_patch(Rectangle((0, 0), 10, 2.6, facecolor=SEA_DEEP))
ax.plot([0, 10], [2.6, 2.6], color="white", linewidth=1.2)
ax.text(5.0, 1.3, ar("بحر بعيد: كوبالت وأسود مصباح"), ha="center",
        fontsize=14, color="white")
check("fig6 darkest cloud still penetrable (luminance > 0.05): %.3f"
      % lum(cloud_dark), lum(cloud_dark) > 0.05)
check("fig6 pearly break brighter than darkest cloud: %.3f > %.3f"
      % (lum(pearl), lum(cloud_dark)), lum(pearl) > lum(cloud_dark))
check("fig6 sea band darker than pearly break",
      lum(SEA_DEEP) < lum(pearl))
figures.append(save(fig, "carmichael-marine-landscape-painting-oil_fig6_storm_sky.png"))

# ================================================================ report
print("----")
for path in figures:
    size = os.path.getsize(path)
    digest = hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]
    print("FIGURE %s  %d bytes  sha256:%s" % (os.path.basename(path), size, digest))
    assert size > 10000, "figure too small: %s" % path
print("CHECKS %d passed" % len(checks))
print("ALL CHECKS PASSED")
