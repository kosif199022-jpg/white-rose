#!/usr/bin/env python3
"""Burnet — Practical Hints on Light and Shade (1826): executable demos.

Four figures, each encoding one of Burnet's principles in code:
  1. value scale — the five divisions: light, half light, middle tint,
     half dark, dark.
  2. chiaroscuro focus — a principal light with a brighter focus, gradating
     away into shadow (the lens-focus law).
  3. shadow geometry — a sphere under a diagonal light: lit side, half
     tint, terminator, reflected light, cast shadow.
  4. Reynolds' proportions — quarter light / quarter dark / half
     mezzotint, with Rembrandt's eighth-light variant alongside.

Runs with exit 0 and writes PNGs next to this script.
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- figure 1
def fig_value_scale(path):
    """The five divisions of light and shade, with a smooth gradient."""
    tones = [
        ("Light", 0.96),
        ("Half light", 0.74),
        ("Middle tint", 0.50),
        ("Half dark", 0.28),
        ("Dark", 0.07),
    ]
    n = len(tones)
    w, h = 1000, 420
    img = Image.new("L", (w, h), 255)
    d = ImageDraw.Draw(img)
    band = w // n
    for i, (_, v) in enumerate(tones):
        g = int(v * 255)
        d.rectangle([i * band, 0, (i + 1) * band - 1, h - 90], fill=g)
    # smooth gradient strip beneath, light -> dark
    for x in range(w):
        v = 255 - int(255 * (x / w) ** 1.0)
        d.line([(x, h - 80), (x, h - 10)], fill=v)
    img.convert("RGB").save(path)
    return [t[0] for t in tones]


# ---------------------------------------------------------------- figure 2
def fig_chiaroscuro(path):
    """One principal light with a brighter focus, melting into shadow."""
    size = 700
    yy, xx = np.mgrid[0:size, 0:size]
    cx, cy = size * 0.42, size * 0.40
    r = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    # focus: brightness peaks at the centre and falls off smoothly
    light = np.exp(-(r ** 2) / (2 * (size * 0.16) ** 2))
    # warm tint toward the focus, cold dark surround
    base = 0.06
    value = base + 0.94 * light
    # warm the focus slightly, cool the surround
    rgb = np.zeros((size, size, 3))
    rgb[..., 0] = value * (0.95 + 0.05 * light)
    rgb[..., 1] = value * (0.88 + 0.06 * light)
    rgb[..., 2] = value * (0.78 + 0.10 * light)
    # a small dark accent in contact with the brightest light (contrast law)
    mask = (np.abs(xx - (cx + 150)) < 26) & (np.abs(yy - (cy + 60)) < 60)
    rgb[mask] = 0.02
    Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).save(path)
    return float(light.max()), float(value.max())


# ---------------------------------------------------------------- figure 3
def fig_sphere(path):
    """Sphere under diagonal light: light, half tint, terminator, reflected
    light in the shadow, cast shadow on the ground."""
    size = 700
    yy, xx = np.mgrid[0:size, 0:size]
    cx, cy, R = size * 0.44, size * 0.44, size * 0.26
    dx, dy = xx - cx, yy - cy
    r = np.sqrt(dx ** 2 + dy ** 2)
    inside = r <= R
    # light direction: from upper left
    lx, ly = -0.6, -0.8
    norm = math.sqrt(lx ** 2 + ly ** 2)
    lx, ly = lx / norm, ly / norm
    # fake normal: z component from sphere equation
    z = np.sqrt(np.clip(R ** 2 - r ** 2, 0, None)) / R
    nx, ny = dx / R, dy / R
    lambert = np.clip(nx * lx + ny * ly + z * 0.0, -1, 1)
    # light comes from above-left; use dot with a 3D light dir
    lz = 0.55
    lambert = np.clip(nx * lx * 0.8 + ny * ly * 0.8 + z * lz, -1, 1)
    # value: lit side bright, terminator, then reflected light lifts shadow
    value = np.where(lambert > 0, 0.35 + 0.65 * lambert, 0.10 + 0.08 * np.abs(lambert))
    # terminator softening
    value = np.where(np.abs(lambert) < 0.08, 0.33, value)
    ground = np.full((size, size), 0.82)
    # cast shadow: ellipse offset down-right from the sphere
    sh_cx, sh_cy = cx + 110, cy + R + 95
    sh = ((xx - sh_cx) / 190) ** 2 + ((yy - sh_cy) / 55) ** 2
    ground = np.where(sh < 1, 0.82 - 0.45 * np.exp(-sh * 2.2), ground)
    # horizon line: ground meets a darker wall above
    ground[yy < int(size * 0.62)] = 0.55
    canvas = np.where(inside, value, ground)
    # dark accent: the sphere's dark side against the light ground
    rgb = np.stack([canvas] * 3, axis=-1)
    Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).save(path)
    return float(value[inside].max()), float(value[inside].min())


# ---------------------------------------------------------------- figure 4
def fig_proportions(path):
    """Reynolds' division: Venetian quarter / quarter / half mezzotint,
    and Rembrandt's scarce-eighth light."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
    for ax, title, fracs in [
        (axes[0], "Venetian rule (Reynolds):\n1/4 light, 1/4 dark, 1/2 mezzotint",
         [0.25, 0.25, 0.50]),
        (axes[1], "Rembrandt: scarce 1/8 light\nthe rest sacrificed to brilliance",
         [0.125, 0.375, 0.50]),
    ]:
        ax.pie(fracs, colors=["#f2ead8", "#1a1a1a", "#8a8378"],
               labels=["light", "dark", "mezzotint / half shadow"],
               autopct=lambda p: f"{p:.0f}%",
               startangle=90, counterclock=False,
               wedgeprops={"edgecolor": "white", "linewidth": 2})
        ax.set_title(title, fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)
    return fracs


def main():
    out = []
    tones = fig_value_scale(os.path.join(HERE, "burnet_fig1_value_scale.png"))
    out.append(f"fig1 value scale: {', '.join(tones)}")
    lmax, vmax = fig_chiaroscuro(os.path.join(HERE, "burnet_fig2_chiaroscuro.png"))
    out.append(f"fig2 chiaroscuro: focus peak {lmax:.2f}, max value {vmax:.2f}")
    smax, smin = fig_sphere(os.path.join(HERE, "burnet_fig3_sphere_shadow.png"))
    out.append(f"fig3 sphere: lit max {smax:.2f}, shadow min {smin:.2f}")
    fig_proportions(os.path.join(HERE, "burnet_fig4_proportions.png"))
    out.append("fig4 proportions: Venetian 25/25/50, Rembrandt 12.5/37.5/50")
    for line in out:
        print(line)
    print("All 4 figures written. OK")


if __name__ == "__main__":
    main()
