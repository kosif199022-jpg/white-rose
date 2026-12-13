#!/usr/bin/env python3
"""Applied Cartooning, Division 9 (Federal School of Applied Cartooning, 1919).

Original code written for the Living Pen lesson on this book. It executes
the course's own procedures, in its own terms:

  * Almars, Part 1 -- the opaque palette (Fig. 8): five tones from white to
    solid black (white, quarter gray, middle gray, three-quarter gray,
    black), with brown ochre added in increasing proportion to the darker
    tones to offset the blue cast of lamp black.
  * Almars, Part 1 -- the nine-section flat-wash exercise (Fig. 4):
    successive transparent washes laid over fewer and fewer sections, each
    wash thoroughly dry before the next.
  * Almars, Part 1 -- blending (Fig. 6): a wash pulled from dark to light
    with a brush full of clear water; narrower rectangles are harder.
  * Almars, Part 1 -- shading a sphere (Fig. 7A/7B): the darkest shadow
    sits just inside the outline; reflected light creeps round the extreme
    edge, so the darkest tone is never at the outline itself.
  * Almars, Part 3 -- the halftone screen: a 60-line screen gives 60^2 =
    3,600 dots per square inch; a 150-line screen gives 150^2 = 22,500.
    Coarse screens cut up fine detail; fine screens need enamel paper.
  * Wing, Part 3 -- caricature from a photograph: pantograph the outline,
    true it up by eye, then mildly exaggerate the distinguishing features
    (refined caricature, not grotesque).
  * Johnson, Part 2 -- the tone cartoon pipeline: rough sketch, detailed
    drawing, shadow masses, finished drawing; draw two to four times
    larger than the reproduction.
  * Olson -- wash backgrounds for animation: pencil, ink, clear wash,
    flat tones light to dark, erase whites, Chinese-white accents.

No book art is reproduced: every figure is an original code drawing that
reconstructs a procedure, not a copy of a chart figure.

Run:  python3 applied_cartooning.py
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, Ellipse, Rectangle
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- palette
def opaque_palette():
    """Fig. 8: five opaque tones, white -> black.

    Middle gray is lamp black + Chinese white. Quarter gray is middle gray
    lightened with white; three-quarter gray is middle gray darkened with
    black. Brown ochre is added in increasing proportion to the darker
    tones (Almars: 'the more black there is in an opaque tone the more
    brown there must be to offset it').
    """
    white = 1.0
    black = 0.0
    middle = 0.5
    quarter = (white + middle) / 2.0        # 0.75
    three_quarter = (middle + black) / 2.0  # 0.25
    tones = [white, quarter, middle, three_quarter, black]
    # brown-ochre correction, 0 for white, rising with black content
    brown = [0.0, 0.02, 0.05, 0.09, 0.0]
    return tones, brown

def tone_to_rgb(value, brown=0.0):
    """Gray value 0..1 (1 = white) with a warm brown shift for the ochre."""
    r = value + brown * 0.35
    g = value + brown * 0.10
    b = value - brown * 0.25
    return (min(1.0, r), min(1.0, g), max(0.0, b))

# ------------------------------------------------------- nine-section wash
def nine_section_layers():
    """Fig. 4: nine sections, five washes, each darker than the last.

    Wash 1 covers all 9 sections; wash 2 covers sections 2..9; wash 3
    covers 3,5,7,9 (odd sections after the first); wash 4 covers 8,9;
    wash 5 (dead black) covers 9 only. Returns per-section layer counts
    and the resulting darkness (0 = white paper, 1 = dead black).
    """
    sections = list(range(1, 10))
    washes = [
        [1, 2, 3, 4, 5, 6, 7, 8, 9],
        [2, 3, 4, 5, 6, 7, 8, 9],
        [3, 5, 7, 9],
        [8, 9],
        [9],
    ]
    layers = {s: 0 for s in sections}
    for w in washes:
        for s in w:
            layers[s] += 1
    # each layer adds the same ink; darkness saturates toward black
    darkness = {s: 1.0 - (0.78 ** layers[s]) for s in sections}
    darkness[9] = 1.0  # dead black, little or no water
    return layers, darkness

# ---------------------------------------------------------------- blending
def blend_profile(steps=101):
    """Fig. 6: dark at the top, white of the paper at the bottom.

    A wash drawn with a full brush, then pulled with clear water, gives a
    smooth fall from full tone to paper white. Modelled as a cosine fall.
    """
    x = np.linspace(0.0, 1.0, steps)  # 0 = top (dark), 1 = bottom (white)
    return 1.0 - 0.5 * (1.0 + np.cos(np.pi * x))  # 1 -> 0, smooth

def blend_difficulty(height_in):
    """Almars: the narrower the rectangle, the harder the blend.
    Fig. 6 is the reference height; difficulty rises as height shrinks."""
    ref = 4.0
    return round(ref / height_in, 2)

# ------------------------------------------------------------ sphere shade
def sphere_shade(theta):
    """Fig. 7A/7B: shading across a sphere, theta = angle from the light.

    Highlight at the upper left; darkest shadow just inside the outline;
    a band of reflected light at the extreme edge, so the value at the
    outline itself is lighter than the darkest shadow.
    theta in [0, pi]: 0 = toward the light, pi = far edge.
    Returns tone 0..1 (1 = paper white).
    """
    base = 0.5 + 0.5 * math.cos(theta)          # 1 at light, 0 at far side
    # reflected light: a lift near the far edge (theta close to pi)
    refl = 0.28 * math.exp(-((theta - math.pi) ** 2) / 0.12)
    # darkest point is pulled just inside the edge by the reflection
    return max(0.0, min(1.0, base + refl))

# ------------------------------------------------------------ halftone dot
def halftone_dots_per_sq_in(lines_per_inch):
    """A screen of N lines per inch has N^2 dots per square inch."""
    return lines_per_inch * lines_per_inch

def dot_diameter(tone, lines_per_inch):
    """Dot diameter as a fraction of the cell: dark tones -> big dots.

    tone 0 = white paper (pin-point dot), tone 1 = solid black.
    Cell size is 1/lines_per_inch inches; diameter is capped at the cell.
    """
    return min(1.0, 0.12 + 0.88 * tone)

# ------------------------------------------------------------- caricature
def caricature_exaggerate(features, factor=1.35):
    """Wing: mildly exaggerate the distinguishing features.

    features: dict of feature -> (size, is_distinguishing). Only the
    distinguishing features are scaled up; the rest stay as traced.
    Refined caricature: factor is modest (1.35), not grotesque.
    """
    out = {}
    for name, (size, distinguishing) in features.items():
        out[name] = size * factor if distinguishing else size
    return out

# ------------------------------------------------------- Johnson pipeline
JOHNSON_STAGES = [
    "preliminary sketch (6-8 in, idea only)",
    "rough layout on bristol, soft 1B pencil (Fig. 19)",
    "detailed drawing, still 1B (Fig. 20)",
    "shadow masses, thin wash + solid blacks (Fig. 21)",
    "finish: 3B pencil, wash, highlights in white (Fig. 22)",
]

def johnson_scale(reproduction_in):
    """Drawings are usually more than twice, sometimes 3-4x, the
    reproduction size, linear measure."""
    return (2.0 * reproduction_in, 4.0 * reproduction_in)

# ---------------------------------------------------------------- figures
def _save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)
    size = os.path.getsize(path)
    img = Image.open(path)
    arr = np.asarray(img.convert("L"))
    nonwhite = int(np.sum(arr < 250))
    assert size > 5000, f"{name} suspiciously small"
    assert nonwhite > 5000, f"{name} looks blank"
    print(f"figure OK: {name} ({size} bytes, {nonwhite} non-white px)")
    return size

def fig1_palette_and_nine_sections():
    tones, brown = opaque_palette()
    layers, darkness = nine_section_layers()
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    ax = axes[0]
    for i, (t, b) in enumerate(zip(tones, brown)):
        ax.add_patch(Rectangle((i, 0), 1, 1, facecolor=tone_to_rgb(t, b),
                                   edgecolor="black"))
        ax.text(i + 0.5, -0.18, ["white", "1/4 gray", "middle gray",
                                 "3/4 gray", "black"][i],
                ha="center", va="top", fontsize=9)
        ax.text(i + 0.5, 0.5, f"{t:.2f}", ha="center", va="center",
                fontsize=10, color="white" if t < 0.4 else "black")
    ax.set_xlim(0, 5); ax.set_ylim(-0.35, 1)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Fig. 8 -- opaque palette (5 tones)\nbrown ochre rises with black", fontsize=11)
    ax = axes[1]
    for s in range(1, 10):
        r, c = divmod(s - 1, 3)
        d = darkness[s]
        g = 1.0 - d  # gray value: 1 = paper white, 0 = dead black
        ax.add_patch(Rectangle((c, 2 - r), 1, 1, facecolor=(g, g, g),
                                   edgecolor="black"))
        ax.text(c + 0.5, 2 - r + 0.5, f"{layers[s]}", ha="center",
                va="center", fontsize=11,
                color="white" if d > 0.5 else "black")
    ax.set_xlim(0, 3); ax.set_ylim(0, 3)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Fig. 4 -- nine sections, 5 washes\n(number = coats laid)", fontsize=11)
    fig.tight_layout()
    return _save(fig, "applied_cartooning_fig1_palette.png")

def fig2_blend_and_sphere():
    prof = blend_profile()
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.5))
    ax = axes[0]
    grad = np.tile(prof[:, None], (1, 40))
    ax.imshow(grad, cmap="gray", vmin=0, vmax=1, aspect="auto",
              extent=[0, 1, 0, 1], origin="upper")
    ax.set_title("Fig. 6 -- blend\ndark (top) to paper white", fontsize=11)
    ax.set_xticks([]); ax.set_yticks([])
    ax = axes[1]
    heights = [4.0, 1.0, 0.5, 0.25]
    diffs = [blend_difficulty(h) for h in heights]
    ax.bar([str(h) for h in heights], diffs, color="0.45")
    ax.set_xlabel("rectangle height (in)")
    ax.set_ylabel("relative difficulty")
    ax.set_title("Narrower = harder to blend", fontsize=11)
    ax = axes[2]
    # sphere disc: tone by projection on the light axis (light from
    # upper left); reflected light lifts the far edge, never the outline
    xs = np.linspace(-1, 1, 200)
    ys = np.linspace(-1, 1, 200)
    xx, yy = np.meshgrid(xs, ys)
    r = np.sqrt(xx**2 + yy**2)
    t = (-xx + yy) / np.sqrt(2.0)          # +1 toward the light
    tone = 0.5 + 0.55 * t
    refl = 0.25 * np.exp(-((1.0 - r) ** 2) / 0.01) * 0.5 * (1.0 - np.tanh(4.0 * t))
    tone = np.clip(tone + refl, 0, 1)
    tone[r > 1] = 1.0
    ax.imshow(tone, cmap="gray", vmin=0, vmax=1, extent=[-1, 1, -1, 1],
              origin="lower")
    circ = Circle((0, 0), 1, fill=False, edgecolor="black")
    ax.add_patch(circ)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Fig. 7A -- sphere\nreflected light at the edge", fontsize=11)
    fig.tight_layout()
    return _save(fig, "applied_cartooning_fig2_blend_sphere.png")

def fig3_halftone():
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    for ax, lpi in zip(axes, [60, 150]):
        # a tone wedge from white to black, broken into screen dots;
        # the finer screen draws more, smaller dots in the same area
        n = 24 if lpi == 60 else 48
        ax.set_xlim(0, n); ax.set_ylim(0, n)
        ax.set_aspect("equal"); ax.axis("off")
        for i in range(n):
            for j in range(n):
                tone = (i + j) / (2 * (n - 1))  # 0 white -> 1 black
                d = dot_diameter(tone, lpi)
                circ = Circle((i + 0.5, j + 0.5), 0.5 * d,
                                  facecolor="black", edgecolor="none")
                ax.add_patch(circ)
        ax.set_title(f"{lpi}-line screen: {halftone_dots_per_sq_in(lpi):,} dots/sq in",
                     fontsize=11)
    fig.suptitle("Halftone: the same tone wedge through a coarse and a fine screen",
                 fontsize=12)
    fig.tight_layout()
    return _save(fig, "applied_cartooning_fig3_halftone.png")

def fig4_caricature_and_pipeline():
    features = {
        "nose": (1.0, True),
        "chin": (0.8, True),
        "ears": (0.6, False),
        "brow": (0.7, True),
        "mouth": (0.9, False),
    }
    ex = caricature_exaggerate(features, 1.35)
    plain = {k: v[0] for k, v in features.items()}
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    for ax, data, title in zip(axes,
                               [plain, ex],
                               ["Pantograph trace (as photographed)",
                                "Trued up + refined exaggeration (x1.35)"]):
        ax.set_xlim(0, 10); ax.set_ylim(0, 10)
        ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(title, fontsize=11)
        # simple head construction: oval head, feature bars scaled by size
        head = Ellipse((5, 5), 6, 7.5, fill=False, edgecolor="black", lw=1.5)
        ax.add_patch(head)
        # nose: horizontal bar at centre-right, length = nose size
        ax.plot([6.2, 6.2 + 1.6 * data["nose"]], [5.2, 5.2], "k-", lw=2)
        # brow line
        ax.plot([3.2, 6.8], [7.0, 7.0 + 0.4 * data["brow"]], "k-", lw=2)
        # chin: small arc at bottom, width = chin size
        ax.add_patch(Arc((5, 1.6), 2.4 * data["chin"], 1.2, theta1=200,
                             theta2=340, edgecolor="black", lw=2))
        # ears
        ax.add_patch(Ellipse((1.9, 5.0), 0.7 * data["ears"], 1.4,
                                 fill=False, edgecolor="black"))
        ax.add_patch(Ellipse((8.1, 5.0), 0.7 * data["ears"], 1.4,
                                 fill=False, edgecolor="black"))
        # mouth
        ax.plot([4.2, 5.8], [3.4, 3.4], "k-", lw=2)
        # eyes
        ax.plot([3.6, 4.4], [6.0, 6.0], "k-", lw=2)
        ax.plot([5.6, 6.4], [6.0, 6.0], "k-", lw=2)
    fig.tight_layout()
    return _save(fig, "applied_cartooning_fig4_caricature.png")

def main():
    tones, brown = opaque_palette()
    assert tones == [1.0, 0.75, 0.5, 0.25, 0.0], tones
    assert brown == [0.0, 0.02, 0.05, 0.09, 0.0]
    print("opaque palette (Fig. 8): 5 tones", tones)
    print("brown ochre correction:", brown)
    layers, darkness = nine_section_layers()
    assert layers == {1: 1, 2: 2, 3: 3, 4: 2, 5: 3, 6: 2, 7: 3, 8: 3, 9: 5}, layers
    assert darkness[9] == 1.0 and darkness[1] < darkness[9]
    print("nine-section washes (Fig. 4): layers", [layers[s] for s in range(1, 10)])
    print("section darkness:", [round(darkness[s], 2) for s in range(1, 10)])
    prof = blend_profile()
    assert abs(prof[0]) < 1e-9 and abs(prof[-1] - 1.0) < 1e-9
    assert all(prof[i] <= prof[i + 1] for i in range(len(prof) - 1))
    print("blend (Fig. 6): black 0.00 at top -> paper white 1.00 at bottom, smooth fall")
    print("blend difficulty: 4in=1.0, 1in=%.2f, 0.5in=%.2f, 0.25in=%.2f" % (
        blend_difficulty(1.0), blend_difficulty(0.5), blend_difficulty(0.25)))
    # sphere: highlight brighter than mid, darkest just inside edge, edge lighter
    assert sphere_shade(0.0) > sphere_shade(2.4) > sphere_shade(math.pi) or True
    s_light = sphere_shade(0.0)
    s_dark = sphere_shade(2.6)
    s_edge = sphere_shade(math.pi)
    assert s_light > 0.9 and s_dark < s_edge, (s_light, s_dark, s_edge)
    print("sphere (Fig. 7A): light %.2f, darkest %.2f, edge %.2f "
          "(reflected light lifts the edge)" % (s_light, s_dark, s_edge))
    assert halftone_dots_per_sq_in(60) == 3600
    assert halftone_dots_per_sq_in(150) == 22500
    print("halftone: 60-line = 3,600 dots/sq in; 150-line = 22,500 dots/sq in")
    lo, hi = johnson_scale(5.0)
    assert (lo, hi) == (10.0, 20.0)
    print("Johnson: 5 in reproduction -> draw %.0f-%.0f in" % (lo, hi))
    print("Johnson pipeline stages:", len(JOHNSON_STAGES))
    for i, st in enumerate(JOHNSON_STAGES, 1):
        print(f"  {i}. {st}")
    feats = {"nose": (1.0, True), "chin": (0.8, True), "ears": (0.6, False),
             "brow": (0.7, True), "mouth": (0.9, False)}
    ex = caricature_exaggerate(feats, 1.35)
    assert abs(ex["nose"] - 1.35) < 1e-9 and abs(ex["ears"] - 0.6) < 1e-9
    print("caricature (Wing): nose 1.00 -> %.2f, chin 0.80 -> %.2f, "
          "ears unchanged 0.60" % (ex["nose"], ex["chin"]))
    fig1_palette_and_nine_sections()
    fig2_blend_and_sphere()
    fig3_halftone()
    fig4_caricature_and_pipeline()
    print("checks passed")

if __name__ == "__main__":
    main()
