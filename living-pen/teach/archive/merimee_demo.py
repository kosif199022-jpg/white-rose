#!/usr/bin/env python3
"""Demo for the Mérimée lesson: The Art of Painting in Oil and in Fresco (1839).

Produces 4 PNG figures next to this script:
 1. merimee_fig1_layers.png      — oil vs fresco layer structure (cross-section)
 2. merimee_fig2_permanence.png  — pigment permanence ladder (Mérimée's verdicts)
 3. merimee_fig3_yellowing.png   — yellowing / drying behaviour curves
 4. merimee_fig4_timeline.png    — historical timeline of materials, 1410-1839
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- fig 1: layers
def fig_layers():
    fig, axes = plt.subplots(1, 2, figsize=(11, 6.5))
    oil = [
        ("Mastic varnish (removable)", "#f2d492"),
        ("Copal varnish (hard shield)", "#d9a441"),
        ("Glazing (transparent colour)", "#c96f4a"),
        ("Solid colours (lights, body)", "#8a5a3b"),
        ("Dead colour (transparent wash)", "#b98a5e"),
        ("Ground: chalk + size + drying oil", "#efe6cf"),
        ("Panel (poplar/oak) / canvas", "#7a5c3e"),
    ]
    fresco = [
        ("Final glazing wash (water)", "#a8c8d8"),
        ("Solid opaque colour", "#c96f4a"),
        ("Colour bound in fresh lime", "#d8b98a"),
        ("Intonaco (fine fresh plaster)", "#f4efe2"),
        ("Arriccio (coarse plaster)", "#cfc3a5"),
        ("Wall (brick / stone)", "#8a7a68"),
    ]
    for ax, layers, title in ((axes[0], oil, "Oil painting — built-up resinous stack"),
                              (axes[1], fresco, "Fresco — colour locked in lime")):
        n = len(layers)
        for i, (label, colour) in enumerate(layers):
            y = n - i
            ax.barh(y, 1.0, height=0.92, color=colour, edgecolor="black", linewidth=0.7)
            ax.text(0.5, y, label, ha="center", va="center", fontsize=9.5)
        ax.set_xlim(0, 1)
        ax.set_ylim(0.4, n + 0.6)
        ax.set_xticks([])
        ax.set_yticks([])
        for s in ax.spines.values():
            s.set_visible(False)
        ax.set_title(title, fontsize=11, fontweight="bold")
    fig.suptitle("Mérimée: layer structure — oil vs fresco", fontsize=13, fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(os.path.join(HERE, "merimee_fig1_layers.png"), dpi=120)
    plt.close(fig)

# ------------------------------------------------------- fig 2: permanence ladder
def fig_permanence():
    pigments = [
        ("Yellow ochre", 10), ("Red oxide of iron", 10), ("Cobalt blue", 10),
        ("Ultramarine", 9), ("Green earth", 9), ("Madder lake", 9),
        ("Naples yellow", 7), ("Vermilion", 7), ("Chrome yellow", 4),
        ("Mineral yellow", 4), ("Carmine", 3), ("Brazil-wood lake", 2),
        ("Yellow lakes", 2), ("Mercury periodide", 2),
    ]
    names = [p[0] for p in pigments][::-1]
    vals = [p[1] for p in pigments][::-1]
    colours = ["#2e7d32" if v >= 9 else "#f9a825" if v >= 6 else "#c62828" for v in vals]
    fig, ax = plt.subplots(figsize=(10, 6.5))
    ax.barh(names, vals, color=colours, edgecolor="black", linewidth=0.5)
    ax.set_xlim(0, 10.5)
    ax.set_xlabel("Permanence score (10 = most durable, from Mérimée's verdicts)")
    ax.set_title("Pigment permanence ladder — Mérimée (1839)", fontsize=12, fontweight="bold")
    for i, v in enumerate(vals):
        ax.text(v + 0.15, i, str(v), va="center", fontsize=9)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "merimee_fig2_permanence.png"), dpi=120)
    plt.close(fig)

# ------------------------------------------------- fig 3: yellowing + drying curves
def fig_yellowing():
    years = np.linspace(0, 20, 200)
    # Yellowing index (0-100): dark/stuffy storage vs light/airy storage
    dark = 100 * (1 - np.exp(-years / 6.0))
    light = 100 * (1 - np.exp(-years / 25.0))
    copal_dark = 100 * (1 - np.exp(-years / 14.0))
    # Drying: oil film hardness over days, plain oil vs litharge drying oil
    days = np.linspace(0, 30, 200)
    plain = 100 * (1 - np.exp(-days / 12.0))
    drying_oil = 100 * (1 - np.exp(-days / 2.5))
    fig, axes = plt.subplots(1, 2, figsize=(11, 5))
    ax = axes[0]
    ax.plot(years, dark, label="Oil/varnish — dark, stuffy room", color="#8d3b00", lw=2)
    ax.plot(years, light, label="Oil/varnish — light, airy room", color="#2e7d32", lw=2)
    ax.plot(years, copal_dark, label="Copal varnish — dark room", color="#1565c0", lw=2, ls="--")
    ax.set_xlabel("Years"); ax.set_ylabel("Yellowing index (0–100)")
    ax.set_title("Yellowing: light + air retard it", fontsize=11, fontweight="bold")
    ax.legend(fontsize=8); ax.grid(alpha=0.3)
    ax = axes[1]
    ax.plot(days, plain, label="Plain linseed oil", color="#8d3b00", lw=2)
    ax.plot(days, drying_oil, label="Litharge drying oil", color="#1565c0", lw=2)
    ax.set_xlabel("Days"); ax.set_ylabel("Film hardness (0–100)")
    ax.set_title("Drying: litharge accelerates it", fontsize=11, fontweight="bold")
    ax.legend(fontsize=8); ax.grid(alpha=0.3)
    fig.suptitle("Mérimée: yellowing and drying behaviour", fontsize=13, fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig(os.path.join(HERE, "merimee_fig3_yellowing.png"), dpi=120)
    plt.close(fig)

# ---------------------------------------------------------- fig 4: timeline
def fig_timeline():
    events = [
        (1410, "Van Eyck brothers\n— oil painting"),
        (1500, "Theophilus / Cennino\n— early varnish receipts"),
        (1587, "Armenini advises\nresin in oils"),
        (1776, "Moses Harris\n— chromatic scale"),
        (1802, "Thénard invents\ncobalt blue"),
        (1828, "Guimet / Gmelin\n— artificial ultramarine"),
        (1839, "Mérimée publishes\nthis book"),
    ]
    fig, ax = plt.subplots(figsize=(11, 4.5))
    years = [e[0] for e in events]
    ax.plot(years, [0] * len(years), color="#5d4037", lw=2, zorder=1)
    ax.scatter(years, [0] * len(years), s=90, color="#c62828", zorder=2, edgecolor="black")
    for i, (yr, label) in enumerate(events):
        up = (i % 2 == 0)
        y = 1.0 if up else -1.0
        ax.annotate(f"{yr}\n{label}", xy=(yr, 0), xytext=(yr, y),
                    ha="center", va="center", fontsize=9,
                    arrowprops=dict(arrowstyle="-", color="#5d4037", lw=1))
    ax.set_xlim(1390, 1860)
    ax.set_ylim(-1.7, 1.7)
    ax.set_yticks([])
    ax.set_xlabel("Year")
    ax.set_title("Materials timeline — from Van Eyck to Mérimée", fontsize=12, fontweight="bold")
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "merimee_fig4_timeline.png"), dpi=120)
    plt.close(fig)

if __name__ == "__main__":
    fig_layers()
    fig_permanence()
    fig_yellowing()
    fig_timeline()
    for name in ("merimee_fig1_layers.png", "merimee_fig2_permanence.png",
                 "merimee_fig3_yellowing.png", "merimee_fig4_timeline.png"):
        p = os.path.join(HERE, name)
        print(name, os.path.getsize(p), "bytes")
    print("OK: 4 figures written.")
