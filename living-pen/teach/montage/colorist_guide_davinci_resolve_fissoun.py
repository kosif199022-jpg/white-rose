# -*- coding: utf-8 -*-
"""
Demo for: Daria Fissoun, "The Colorist Guide to DaVinci Resolve 17" (2021).
Simulates, with synthetic data, five core instruments from the book:
  1. Waveform scope: 10-bit luminance (0..1023), shadow floor 5-10%, highlight ceiling 90%.
  2. Primaries wheels (wide overlap) vs Log controls (narrow zones).
  3. Node pipeline: serial nodes + Parallel Mixer vs Layer Mixer blending.
  4. HDR palette: six tonal zones (Black / Dark / Shadow / Light / Highlight / Specular).
  5. Parade scope: RGB channels before and after a shot match.
Run:  python3 colorist_guide_davinci_resolve_fissoun.py
Exit 0 and writes colorist_guide_fig1..fig5.png next to this script.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({"font.size": 10, "axes.grid": True, "grid.alpha": 0.3})

# ---------------------------------------------------------------- fig 1: waveform
def fig1():
    x = np.linspace(0, 1, 600)
    # synthetic scene luminance: dark wood (left), bright window (centre-left),
    # skin midtones (centre), sky (right), in 10-bit code values
    lum = (120 + 260 * np.exp(-((x - 0.22) ** 2) / 0.01)
           + 700 * np.exp(-((x - 0.45) ** 2) / 0.004)
           + 420 * np.exp(-((x - 0.62) ** 2) / 0.02)
           + 500 * np.exp(-((x - 0.85) ** 2) / 0.008))
    lum = np.clip(lum, 0, 921)  # cap at the 90% highlight ceiling so the trace never crosses the 921 line
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.fill_between(x, 0, lum, color="0.75", alpha=0.9, label="waveform trace")
    ax.plot(x, lum, color="black", lw=1)
    ax.axhline(0, color="red", lw=1.5, label="black point 0 (clip)")
    ax.axhline(1023, color="red", lw=1.5, label="white point 1023 (clip)")
    ax.axhspan(51, 102, color="green", alpha=0.25)
    ax.text(0.02, 76, "shadows float 5-10%", color="darkgreen", fontsize=9)
    ax.axhline(921, color="orange", lw=1.2, ls="--")
    ax.text(0.02, 935, "highlights stop under 90% (921) - headroom for superwhite",
            color="darkorange", fontsize=9)
    ax.set_ylim(-40, 1080)
    ax.set_xlabel("image width (left -> right)")
    ax.set_ylabel("luminance, 10-bit code value")
    ax.set_title("Fig 1 - Waveform: normalise shadows 5-10%, highlights below 90%")
    ax.legend(loc="upper right", fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "colorist_guide_fig1.png"), dpi=120)
    plt.close(fig)
    return float(lum.min()), float(lum.max())

# ------------------------------------------------- fig 2: primaries vs log wheels
def _bump(c, w):
    x = np.linspace(0, 1, 400)
    return np.exp(-((x - c) ** 2) / (2 * w ** 2))

def fig2():
    x = np.linspace(0, 1, 400)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
    # Primaries: wide overlap
    for c, w, name in [(0.15, 0.30, "Lift"), (0.5, 0.30, "Gamma"), (0.85, 0.30, "Gain")]:
        axes[0].plot(x, _bump(c, w), label=name)
    axes[0].set_title("Primaries wheels: wide overlap\n(changing shadows moves midtones too)")
    axes[0].set_xlabel("luminance range 0..1")
    axes[0].legend()
    # Log: narrow zones
    for c, w, name in [(0.15, 0.12, "Shadow"), (0.5, 0.12, "Midtone"), (0.85, 0.12, "Highlight")]:
        axes[1].plot(x, _bump(c, w), label=name)
    axes[1].axvline(0.33, color="gray", ls="--", lw=1)
    axes[1].axvline(0.67, color="gray", ls="--", lw=1)
    axes[1].text(0.30, 0.95, "Low Range", ha="center", fontsize=8)
    axes[1].text(0.70, 0.95, "High Range", ha="center", fontsize=8)
    axes[1].set_title("Log controls: narrow zones\n(shadows barely touch midtones)")
    axes[1].set_xlabel("luminance range 0..1")
    axes[1].legend()
    fig.suptitle("Fig 2 - Primaries vs Log: same three wheels, different reach")
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "colorist_guide_fig2.png"), dpi=120)
    plt.close(fig)

# ------------------------------------------------- fig 3: node pipeline + mixers
def fig3():
    fig, axes = plt.subplots(2, 1, figsize=(10, 6.5))
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3)
    ax.axis("off")
    ax.set_title("Serial node pipeline (left to right): each node passes its RGB signal on")
    nodes = ["RGB in", "01 Balance", "02 Match", "03 Skin Tone", "04 Blue Look", "RGB out"]
    for i, name in enumerate(nodes):
        x0 = 0.3 + i * 1.6
        box = FancyBboxPatch((x0, 1.0), 1.35, 1.0, boxstyle="round,pad=0.05",
                             fc="#cfe3ff" if i not in (0, 5) else "#ffe9c9", ec="navy")
        ax.add_patch(box)
        ax.text(x0 + 0.675, 1.5, name, ha="center", va="center", fontsize=9)
        if i < len(nodes) - 1:
            ax.add_patch(FancyArrowPatch((x0 + 1.35, 1.5), (x0 + 1.6, 1.5),
                                         arrowstyle="->", mutation_scale=14, color="navy"))
    ax.text(5, 0.45, "Move the Skin Tone node BEFORE the Blue Look node:\n"
            "the qualifier then keys clean, balanced skin - not cold, contrasted skin.",
            ha="center", fontsize=9, style="italic")
    # mixers
    ax = axes[1]
    t = np.linspace(0, 1, 300)
    blue = 0.55 + 0.35 * np.sin(2 * np.pi * t)          # Blue Look grade
    skin = 0.55 + 0.35 * np.sin(2 * np.pi * t + 1.2)    # Skin Tone grade
    ax.plot(t, blue, label="Blue Look branch", color="blue")
    ax.plot(t, skin, label="Skin Tone branch", color="orange")
    ax.plot(t, 0.5 * (blue + skin), label="Parallel Mixer: equal blend of both",
            color="green", lw=2)
    ax.plot(t, np.maximum(blue, skin), label="Layer Mixer (Normal): top layer wins at full opacity",
            color="red", ls="--")
    ax.set_title("Fig 3b - Parallel Mixer blends equally; Layer Mixer stacks at full opacity")
    ax.set_xlabel("position across the frame")
    ax.set_ylabel("signal level")
    ax.legend(fontsize=8, loc="lower left")
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "colorist_guide_fig3.png"), dpi=120)
    plt.close(fig)

# ------------------------------------------------- fig 4: HDR zones
def fig4():
    zones = ["Black", "Dark", "Shadow", "Light", "Highlight", "Specular"]
    centers = np.array([0.04, 0.18, 0.36, 0.62, 0.80, 0.94])
    widths = np.array([0.06, 0.10, 0.14, 0.14, 0.10, 0.06])
    expo = np.array([0.0, -0.20, 0.0, -0.75, -1.60, 1.70])  # book's worked values
    x = np.linspace(0, 1, 500)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for c, w, name, e in zip(centers, widths, zones, expo):
        y = np.exp(-((x - c) ** 2) / (2 * w ** 2))
        ax.fill_between(x, 0, y, alpha=0.35, label=f"{name} (Exp {e:+.2f})")
        ax.plot(x, y, lw=1)
    ax.set_xlabel("tonal range 0 (black) .. 1 (white)")
    ax.set_ylabel("zone influence")
    ax.set_title("Fig 4 - HDR palette: six zones, each with its own Exp/Sat wheel\n"
                 "(Shadow/Light overlap by ~2 stops; Specular lifts only the very top)")
    ax.legend(fontsize=8, ncol=3)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "colorist_guide_fig4.png"), dpi=120)
    plt.close(fig)
    return dict(zip(zones, expo.tolist()))

# ------------------------------------------------- fig 5: parade before/after match
def fig5():
    x = np.linspace(0, 1, 400)
    rng = np.random.default_rng(7)
    def trace(base, amp, noise=18):
        return np.clip(base + amp * np.sin(2 * np.pi * x * 2 + 0.4)
                       + rng.normal(0, noise, x.size), 40, 980)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
    for ax, title, shift in [
            (axes[0], "Before match: red rides high, blue compressed", (140, 0, -90)),
            (axes[1], "After match: channels share heights, depths, midtones", (0, 0, 0))]:
        r = trace(520 + shift[0], 220)
        g = trace(480 + shift[1], 200)
        b = trace(430 + shift[2], 160)
        ax.plot(x, r, color="red", lw=1, label="R")
        ax.plot(x, g, color="green", lw=1, label="G")
        ax.plot(x, b, color="blue", lw=1, label="B")
        ax.set_title(title)
        ax.set_xlabel("image width")
        ax.legend(fontsize=8)
    axes[0].set_ylabel("parade level (per channel)")
    fig.suptitle("Fig 5 - Parade scope: match channel relationships, not identical shapes")
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "colorist_guide_fig5.png"), dpi=120)
    plt.close(fig)

def main():
    lo, hi = fig1()
    fig2()
    fig3()
    hdr = fig4()
    fig5()
    files = sorted(f for f in os.listdir(HERE)
                   if f.startswith("colorist_guide_fig") and f.endswith(".png"))
    print(f"waveform range: min={lo:.0f} max={hi:.0f} (10-bit 0..1023)")
    print(f"HDR zone exposures: {hdr}")
    for f in files:
        p = os.path.join(HERE, f)
        print(f"{f}: {os.path.getsize(p)} bytes")
    assert len(files) >= 5, "expected at least 5 figures"
    print(f"OK: {len(files)} figures written to {HERE}")

if __name__ == "__main__":
    main()
