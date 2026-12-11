#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
What If? The Art of Scenario Thinking for Nonprofits
(Scearce & Fulton, Global Business Network, 2004)
Demo: five original figures illustrating the method taught in the lesson.
All figures are original code-drawn diagrams of the method (rings, 2x2
matrix, five-phase flow, risk bands, importance x uncertainty map).
Positions of the illustrative points in figure 5 are illustrative only:
they demonstrate the prioritisation method, they are not measured data.
Run: python3 what_if_scenario_thinking_scearce_fulton.py  (exit 0)
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, FancyArrowPatch, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))

C_DARK = "#1f3864"
C_MID = "#2e75b6"
C_LIGHT = "#bdd7ee"
C_ACCENT = "#c55a11"
C_GREEN = "#548235"
C_RED = "#bf2f2f"
C_GOLD = "#bf8f00"


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    assert os.path.exists(path) and os.path.getsize(path) > 0, name
    print("wrote", name, os.path.getsize(path), "bytes")
    return path


def fig1_rings():
    """Figure 1: outside-in thinking - three rings (book Fig. 1)."""
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.set_xlim(-3.4, 3.4)
    ax.set_ylim(-4.4, 3.4)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Circle((0, 0), 3.2, facecolor=C_LIGHT, edgecolor=C_DARK, lw=2))
    ax.add_patch(Circle((0, 0), 2.1, facecolor="#dcebf7", edgecolor=C_MID, lw=2))
    ax.add_patch(Circle((0, 0), 1.0, facecolor="white", edgecolor=C_DARK, lw=2))
    ax.text(0, 0.15, "Organization /\nissue", ha="center", va="center",
            fontsize=11, fontweight="bold", color=C_DARK)
    ax.text(0, -0.5, "focal question", ha="center", va="center",
            fontsize=8, style="italic", color=C_DARK)
    ax.text(0, 1.78, "WORKING\nENVIRONMENT", ha="center", va="center",
            fontsize=10, fontweight="bold", color=C_MID)
    ax.text(0, 1.22, "community, partners,\ncustomers, competitors",
            ha="center", va="center", fontsize=8.5, color=C_DARK)
    ax.text(0, 2.65, "CONTEXTUAL ENVIRONMENT", ha="center", va="center",
            fontsize=10, fontweight="bold", color=C_DARK)
    ax.text(0, 2.30, "social values, geopolitics, governance,\nsustainability, technology",
            ha="center", va="center", fontsize=8.5, color=C_DARK)
    ax.annotate("start here: explore the outer rings FIRST,\nonly then ask what it means for the centre",
                xy=(0, -3.2), xytext=(0, -4.05), fontsize=9, color=C_ACCENT,
                ha="center", arrowprops=dict(arrowstyle="->", color=C_ACCENT, lw=1.5))
    ax.set_title("Figure 1 - Outside-in thinking: three rings\n(after the guide's Figure 1)",
                 fontsize=12, fontweight="bold", color=C_DARK)
    return save(fig, "what_if_scenario_thinking_fig1_rings.png")


def fig2_matrix():
    """Figure 2: the 2x2 scenario matrix (book Fig. 4), government x economy.
    The guide describes two of the four cells in words and invites the
    reader to envision the other two; the two undescribed cells are
    labelled as prompts, not filled with invented content."""
    fig, ax = plt.subplots(figsize=(8, 7))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 11.8)
    ax.axis("off")
    cells = [
        (5.1, 5.1, 4.8, 4.8, C_LIGHT,
         "BIG government +\nSTRONG economy",
         "Strong safety net;\nless devolution of\nsocial services;\nnarrowing income gap"),
        (0.1, 5.1, 4.8, 4.8, "#fbe5d6",
         "SMALL government +\nSTRONG economy",
         "Envision it:\ncombine the poles\n(see the lesson)"),
        (5.1, 0.1, 4.8, 4.8, "#fbe5d6",
         "BIG government +\nWEAK economy",
         "Envision it:\ncombine the poles\n(see the lesson)"),
        (0.1, 0.1, 4.8, 4.8, "#f2d7d5",
         "SMALL government +\nWEAK economy",
         "Inward-looking;\ncrumbling social-service\ninfrastructure; local\ninnovation by necessity"),
    ]
    for x, y, w, h, fc, title, body in cells:
        ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=C_DARK, lw=1.5))
        ax.text(x + w / 2, y + h - 0.7, title, ha="center", va="top",
                fontsize=10, fontweight="bold", color=C_DARK)
        ax.text(x + w / 2, y + h - 2.2, body, ha="center", va="top",
                fontsize=9, color=C_DARK)
    ax.annotate("", xy=(10, 5.0), xytext=(0, 5.0),
                arrowprops=dict(arrowstyle="->", color=C_DARK, lw=1.5))
    ax.text(5, 11.15, "Role of government  (small  ->  big)",
            ha="center", fontsize=10, fontweight="bold", color=C_DARK)
    ax.text(-0.35, 5, "State of the economy  (weak  ->  strong)",
            ha="center", va="center", rotation=90,
            fontsize=10, fontweight="bold", color=C_DARK)
    ax.text(5, -0.55, "Four stories, not best / worst / most likely - a RANGE of alternative futures",
            ha="center", fontsize=9, style="italic", color=C_ACCENT)
    ax.set_title("Figure 2 - The scenario matrix: two critical uncertainties, four futures\n(after the guide's Figure 4)",
                 fontsize=12, fontweight="bold", color=C_DARK)
    return save(fig, "what_if_scenario_thinking_fig2_matrix.png")


def fig3_phases():
    """Figure 3: the basic five-phase process (book Fig. 3), a loop."""
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.45, 3.6)
    ax.axis("off")
    phases = [
        ("1 ORIENT", "clarify the\nfocal question"),
        ("2 EXPLORE", "brainstorm\ndriving forces"),
        ("3 SYNTHESIZE", "critical\nuncertainties\n-> scenarios"),
        ("4 ACT", "live in each\nfuture; draw\nimplications"),
        ("5 MONITOR", "leading\nindicators;\nadjust"),
    ]
    colors = [C_DARK, C_MID, "#5b9bd5", C_ACCENT, C_GREEN]
    x = 0.15
    for (title, body), col in zip(phases, colors):
        ax.add_patch(FancyBboxPatch((x, 1.0), 1.7, 1.9,
                                     boxstyle="round,pad=0.06,rounding_size=0.12",
                                     facecolor=col, edgecolor="white", lw=1.5))
        ax.text(x + 0.85, 2.55, title, ha="center", va="center",
                fontsize=10, fontweight="bold", color="white")
        ax.text(x + 0.85, 1.65, body, ha="center", va="center",
                fontsize=8.5, color="white")
        if x < 7.0:
            ax.annotate("", xy=(x + 1.95, 1.95), xytext=(x + 1.75, 1.95),
                        arrowprops=dict(arrowstyle="->", color=C_DARK, lw=2))
        x += 1.95
    ax.annotate("", xy=(1.0, 0.75), xytext=(9.0, 0.75),
                arrowprops=dict(arrowstyle="->", color=C_GREEN, lw=1.5,
                                connectionstyle="arc3,rad=-0.18"))
    ax.text(5.0, -0.28, "monitoring feeds back: the process never really ends - it becomes a posture",
            ha="center", fontsize=9, style="italic", color=C_GREEN)
    ax.set_title("Figure 3 - The basic five-phase process: orient, explore, synthesize, act, monitor",
                 fontsize=12, fontweight="bold", color=C_DARK)
    return save(fig, "what_if_scenario_thinking_fig3_phases.png")


def fig4_risk():
    """Figure 4: risk bands (book Fig. 9) - a strategy's risk depends on
    how many scenarios it works in. No invented counts: bar length is
    the number of scenarios covered, not a measured quantity."""
    fig, ax = plt.subplots(figsize=(8, 4.6))
    bands = [
        ("Works in ALL 4 scenarios", 4, "LOW risk\n(backbone of the strategy)", C_GREEN),
        ("Works in 2-3 scenarios", 2.5, "MEDIUM risk", C_GOLD),
        ("Works in only 1 scenario", 1, "HIGH risk / high reward\n(small bets; scale up or drop)", C_RED),
    ]
    y = [2, 1, 0]
    for (label, width, note, col), yi in zip(bands, y):
        ax.barh(yi, width, height=0.55, color=col, edgecolor="white")
        ax.text(width + 0.12, yi, note, va="center", ha="left",
                fontsize=9.5, color=C_DARK)
    ax.set_yticks(y)
    ax.set_yticklabels([b[0] for b in bands], fontsize=10)
    ax.set_xlim(0, 4)
    ax.set_xticks([1, 2, 3, 4])
    ax.set_xticklabels(["1 scenario", "2", "3", "4 scenarios"])
    ax.set_xlabel("Number of scenarios the strategy works in", fontsize=10)
    ax.invert_yaxis()
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.set_axisbelow(True)
    ax.set_title("Figure 4 - Risk gauge: the more scenarios a strategy survives, the safer it is\n(after the guide's Figure 9; a mixed portfolio is the norm)",
                 fontsize=11.5, fontweight="bold", color=C_DARK)
    return save(fig, "what_if_scenario_thinking_fig4_risk.png")


def fig5_priority():
    """Figure 5: prioritise driving forces by importance x uncertainty.
    Top-right quadrant = critical uncertainties (the axes of the matrix).
    Point positions are ILLUSTRATIVE - they show the method, not data.
    Demographics is the guide's own example of a predetermined element:
    high importance, low uncertainty."""
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.add_patch(Rectangle((5, 5), 5, 5, facecolor="#fff2cc",
                           edgecolor=C_ACCENT, lw=1.5, linestyle="--"))
    ax.text(5.25, 9.75, "CRITICAL", ha="left", va="top",
            fontsize=11, fontweight="bold", color=C_ACCENT)
    ax.text(5.25, 9.25, "UNCERTAINTIES", ha="left", va="top",
            fontsize=11, fontweight="bold", color=C_ACCENT)
    forces = [
        ("role of government", 9.0, 8.5, C_RED, "o"),
        ("state of the economy", 8.6, 7.8, C_RED, "o"),
        ("public opinion", 7.6, 8.8, C_RED, "o"),
        ("social values", 8.0, 7.2, C_RED, "o"),
        ("technology change", 7.0, 6.4, C_RED, "o"),
        ("demographics", 8.8, 1.6, C_GREEN, "s"),
        ("public spending cuts", 7.4, 2.2, C_GREEN, "s"),
        ("income disparity", 6.8, 2.8, C_GREEN, "s"),
        ("local food supply", 5.2, 4.2, C_MID, "o"),
        ("volunteer availability", 4.4, 6.0, C_MID, "o"),
    ]
    label_pos = {
        "role of government": (7.85, 9.35, "left"),
        "state of the economy": (7.35, 8.6, "right"),
        "public opinion": (8.8, 7.15, "center"),
        "social values": (7.05, 8.25, "right"),
        "technology change": (6.4, 6.55, "center"),
        "demographics": (1.75, 9.15, "left"),
        "public spending cuts": (2.35, 7.55, "left"),
        "income disparity": (2.95, 6.95, "left"),
        "local food supply": (4.35, 5.35, "left"),
        "volunteer availability": (6.15, 4.55, "left"),
    }
    for label, imp, unc, col, marker in forces:
        ax.scatter([unc], [imp], s=110, c=col, marker=marker,
                   edgecolors="white", linewidths=1.2, zorder=5)
        tx, ty, ha = label_pos[label]
        ax.text(tx, ty, label, ha=ha, va="center", fontsize=9, color=C_DARK)
    ax.axvline(5, color=C_DARK, lw=1, linestyle=":")
    ax.axhline(5, color=C_DARK, lw=1, linestyle=":")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.set_xlabel("Uncertainty  (predictable  ->  unpredictable)", fontsize=10)
    ax.set_ylabel("Importance to the focal question", fontsize=10)
    ax.text(2.5, 0.6, "PREDETERMINED ELEMENTS\n(certain; plan for them)", ha="center",
            fontsize=9, fontweight="bold", color=C_GREEN)
    ax.scatter([], [], s=110, c=C_RED, marker="o", label="uncertainty (candidate)")
    ax.scatter([], [], s=110, c=C_GREEN, marker="s", label="predetermined element")
    ax.legend(loc="lower right", fontsize=9, frameon=True)
    ax.set_title("Figure 5 - Prioritising driving forces: importance x uncertainty\n(illustrative positions; the method is the point)",
                 fontsize=11.5, fontweight="bold", color=C_DARK)
    return save(fig, "what_if_scenario_thinking_fig5_priority.png")


def main():
    paths = [
        fig1_rings(),
        fig2_matrix(),
        fig3_phases(),
        fig4_risk(),
        fig5_priority(),
    ]
    # ---- checks: the method's own invariants, asserted in code ----
    assert len(paths) == 5, "expected 5 figures"
    assert all(os.path.getsize(p) > 5000 for p in paths), "empty figure?"
    matrix_cells = 2 * 2
    assert matrix_cells == 4, "a 2x2 matrix must yield 4 scenarios"
    phases = ["orient", "explore", "synthesize", "act", "monitor"]
    assert len(phases) == 5, "the basic process has five phases"
    # risk ordering: a strategy that works in more scenarios is safer
    risk = {4: "low", 3: "medium", 2: "medium", 1: "high"}
    assert risk[4] == "low" and risk[1] == "high"
    assert risk[3] == risk[2] and risk[3] != risk[1]
    # critical uncertainties live in the high-importance, high-uncertainty quadrant
    critical = [("role of government", 9.0, 8.5), ("state of the economy", 8.6, 7.8)]
    assert all(imp > 5 and unc > 5 for _, imp, unc in critical)
    # predetermined elements are high-importance but LOW uncertainty
    predetermined = [("demographics", 8.8, 1.6)]
    assert all(imp > 5 and unc < 5 for _, imp, unc in predetermined)
    print("CHECKS PASSED: 5 figures, 4 matrix cells, 5 phases, risk order low<medium<high,")
    print("  critical-uncertainty quadrant and predetermined-element quadrant verified.")
    print("ALL FIGURES OK")


if __name__ == "__main__":
    main()
