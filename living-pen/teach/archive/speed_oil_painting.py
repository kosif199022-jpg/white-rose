#!/usr/bin/env python3
"""Speed — The Science & Practice of Oil Painting (1926): executable demos.

Companion demo for teach/archive/speed-science-practice-oil-painting.md.
Four figures, each modelling one of Speed's oil-painting principles:

  1. tone_scale.png        — the black-to-white tone scale (Ch. V): solid paint
                              gives more distinguishable tones than transparent
                              washes; judge shadows from the dark end of the scale.
  2. warm_cool_flesh.png   — the two-colour head lesson (Ch. IX): cool
                              half-tones between warm shadows and warm lights;
                              hair reverses the rule (warm half-tones).
  3. colour_methods.png    — the six-square colour experiment (Ch. VIII):
                              solid, glazed, wet-white, broken/dabbed and
                              edged versions of one red; glazing is most vivid,
                              solid un-edged least coloury, separated dabs most
                              dazzling.
  4. tone_plan.png         — tone design (Ch. X): three tone plans —
                              middle-range restful, strongly contrasted dramatic,
                              and the same contrasts with jarring edges (more
                              dramatic still); plus the rule that a light picture
                              needs a dark accent (and vice versa) for balance.

Runs with exit 0; writes PNGs next to this script.
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=110)
    plt.close(fig)
    print("wrote", path)
    return path


# ---------------------------------------------------------------- fig 1: tone scale
def fig_tone_scale():
    # 12 solid steps (opaque paint) vs 12 transparent steps (wash on white)
    n = 12
    solid = np.linspace(0.0, 1.0, n)  # value = lightness
    wash = 1.0 - (1.0 - 0.0) * (np.linspace(0.05, 0.95, n)) ** 1.6
    fig, ax = plt.subplots(figsize=(9, 3.2))
    for i, (s, w) in enumerate(zip(solid, wash)):
        ax.add_patch(plt.Rectangle((i, 1.1), 0.92, 0.8, facecolor=(s, s, s),
                                   edgecolor="black", linewidth=0.6))
        ax.add_patch(plt.Rectangle((i, 0.1), 0.92, 0.8, facecolor=(w, w, w),
                                   edgecolor="black", linewidth=0.6))
    ax.text(-0.4, 1.5, "Solid paint (opaque): 12 clearly separate tones",
            fontsize=11, va="center")
    ax.text(-0.4, 0.5, "Transparent wash on white: steps crowd at the light end",
            fontsize=11, va="center")
    ax.set_xlim(-0.5, n - 0.1)
    ax.set_ylim(0, 2.0)
    ax.axis("off")
    ax.set_title("Speed Ch. V — the tone scale: solid paint gives more usable tones",
                 fontsize=12)
    return save(fig, "speed_tone_scale.png")


# ------------------------------------------------- fig 2: warm / cool flesh
def fig_warm_cool_flesh():
    # Horizontal band of a head cross-section: shadow (warm) -> half-tone (cool)
    # -> light (warm), with the hair band above showing the reversed rule.
    w, h = 900, 300
    img = Image.new("RGB", (w, h), "white")
    d = ImageDraw.Draw(img)
    # hair band: warm half-tone centre, cool/dark edges
    d.rectangle([0, 0, w, 60], fill=(90, 70, 55))
    d.rectangle([w * 0.28, 0, w * 0.72, 60], fill=(150, 105, 60))
    d.text((12, 20), "Hair: HALF-TONES WARM (reversed rule)", fill="white")
    # flesh: warm shadow | cool half-tone | warm light
    d.rectangle([0, 60, w * 0.30, h], fill=(120, 58, 40))     # warm shadow
    d.rectangle([w * 0.30, 60, w * 0.62, h], fill=(168, 148, 128))  # cool half-tone
    d.rectangle([w * 0.62, 60, w, h], fill=(228, 178, 140))   # warm light
    d.text((12, 130), "Shadow: WARM", fill="white")
    d.text((w * 0.33, 130), "Half-tone: COOL", fill=(30, 30, 30))
    d.text((w * 0.66, 130), "Light: WARM", fill=(60, 30, 20))
    d.text((12, 250), "Flesh (Ch. IX): cool half-tones between warm shadows and warm lights",
           fill=(30, 30, 30))
    path = os.path.join(HERE, "speed_warm_cool_flesh.png")
    img.save(path)
    print("wrote", path)
    return path


# ------------------------------------------- fig 3: the six-square colour test
def fig_colour_methods():
    # One red, five ways of laying it on — same hue, different vitality.
    red = np.array([0.72, 0.10, 0.12])
    white = np.array([1.0, 1.0, 1.0])
    solid = 0.55 * red + 0.45 * white          # solid red + white
    edged = solid.copy()                       # solid + strong coloured edge
    glaze = 0.75 * red + 0.25 * white          # glaze over white (most vivid)
    wet_white = 0.62 * red + 0.38 * white      # Pre-Raphaelite wet-white method
    # broken dabs: pure red and cobalt-blue dabs side by side (optical purple)
    blue = np.array([0.15, 0.30, 0.75])
    fig, axes = plt.subplots(1, 5, figsize=(11, 2.8))
    titles = ["solid\n(least coloury)", "solid + strong\ncoloured edge",
              "glaze over white\n(most vivid)", "thin over wet white\n(glow + body)",
              "separate dabs\n(most dazzling)"]
    cols = [solid, edged, glaze, wet_white, None]
    for ax, title, c in zip(axes, titles, cols):
        if c is None:
            # checkerboard of pure red / cobalt dabs
            board = np.zeros((20, 20, 3))
            for i in range(20):
                for j in range(20):
                    board[i, j] = red if (i + j) % 2 == 0 else blue
            ax.imshow(board, interpolation="nearest")
        else:
            ax.imshow(np.tile(c, (20, 20, 1)))
            if "edge" in title:
                for spine in ax.spines.values():
                    spine.set_color("red")
                    spine.set_linewidth(6)
        ax.set_title(title, fontsize=9)
        ax.axis("off")
    fig.suptitle("Speed Ch. VIII — one red, five ways of putting it on",
                 fontsize=12)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    return save(fig, "speed_colour_methods.png")


# ------------------------------------------------------- fig 4: tone plans
def fig_tone_plan():
    rng = np.random.default_rng(7)
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.4))

    def hills(ax, base, amp, jagged):
        x = np.linspace(0, 10, 400)
        y = base + amp * np.sin(x * 1.3) + 0.15 * np.sin(x * 3.7)
        if jagged:
            y = y + 0.35 * np.abs(np.sin(x * 5.1)) * rng.choice([-1, 1], size=x.shape)
        ax.fill_between(x, 0, y, color="0.25")
        ax.fill_between(x, y, 1.6, color="0.85")
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 1.6)
        ax.axis("off")

    hills(axes[0], 0.75, 0.12, False)
    axes[0].set_title("1. Middle range only\n— restful, quiet", fontsize=10)
    hills(axes[1], 0.8, 0.55, False)
    axes[1].set_title("2. Full range, strong contrast\n— dramatic", fontsize=10)
    hills(axes[2], 0.8, 0.55, True)
    axes[2].set_title("3. Same contrasts + jarring edges\n— more dramatic still", fontsize=10)
    fig.suptitle("Speed Ch. X — tone design: range and edges set the emotional key",
                 fontsize=12)
    fig.tight_layout(rect=[0, 0, 1, 0.9])
    return save(fig, "speed_tone_plan.png")


def main():
    paths = [
        fig_tone_scale(),
        fig_warm_cool_flesh(),
        fig_colour_methods(),
        fig_tone_plan(),
    ]
    for p in paths:
        with Image.open(p) as im:
            im.verify()
        print("OK  valid PNG:", p, os.path.getsize(p), "bytes")
    print("ALL 4 FIGURES OK")


if __name__ == "__main__":
    main()
