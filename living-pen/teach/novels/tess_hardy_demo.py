#!/usr/bin/env python3
"""Tess of the d'Urbervilles — narrative-arc demo (Living Pen, Wave 10).

Builds two figures from the reader's own analysis (NOT from the novel text):
1. tess_tension.png  — tension vs. hope across the seven phases.
2. tess_fortune.png  — Tess's money across the phases.
Plus a tragedy-arc validator: a valid tragedy outline must contain the
seven required beats, in order.

Run:  python3 tess_hardy_demo.py
Exit 0 on success; figures are written next to this script.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

PHASES = ["I\nMaiden", "II\nMaiden No More", "III\nThe Rally",
          "IV\nThe Consequence", "V\nThe Woman Pays", "VI\nThe Convert",
          "VII\nFulfilment"]

# Reader-assigned indices (0-10) per phase.
TENSION = [4, 6, 3, 8, 9, 7, 10]   # two peaks: wedding night (IV), murder (VII)
HOPE    = [5, 2, 9, 8, 2, 4, 6]    # rally + return of Angel, then collapse
FORTUNE = [50, 30, 25, 25, 5, 0, 0]  # pounds: 50 -> 25 kept -> 20 to mother -> 0

REQUIRED_BEATS = ["name", "accident", "rally", "lost_confession",
                  "separation", "late_return", "stone"]


def figure_tension(path):
    x = range(len(PHASES))
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(x, TENSION, marker="o", linewidth=2, label="Tension")
    ax.plot(x, HOPE, marker="s", linewidth=2, label="Hope")
    ax.fill_between(x, TENSION, HOPE, alpha=0.12)
    ax.set_xticks(list(x))
    ax.set_xticklabels(PHASES, fontsize=8)
    ax.set_ylim(0, 10.5)
    ax.set_ylabel("Index (0-10)")
    ax.set_title("Tess: tension vs. hope across the seven phases")
    ax.grid(True, alpha=0.3)
    ax.legend()
    for i, (t, h) in enumerate(zip(TENSION, HOPE)):
        ax.annotate(str(t), (i, t), textcoords="offset points",
                    xytext=(0, 8), ha="center", fontsize=8)
        ax.annotate(str(h), (i, h), textcoords="offset points",
                    xytext=(0, -14), ha="center", fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def figure_fortune(path):
    x = range(len(PHASES))
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(x, FORTUNE, color="#8a2f3c", alpha=0.85)
    ax.set_xticks(list(x))
    ax.set_xticklabels(PHASES, fontsize=8)
    ax.set_ylabel("Pounds held")
    ax.set_title("Tess: money held across the seven phases")
    ax.grid(True, axis="y", alpha=0.3)
    notes = ["", "", "", "25 kept\nof 50", "20 sent\nto mother", "0", "0"]
    for i, (v, n) in enumerate(zip(FORTUNE, notes)):
        ax.annotate(f"{v}\n{n}", (i, v), textcoords="offset points",
                    xytext=(0, 4), ha="center", fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def validate_tragedy_arc(beats):
    """A tragedy outline is valid iff it contains the required beats in order."""
    if not beats:
        return False, "empty outline"
    pos = 0
    for beat in beats:
        if pos < len(REQUIRED_BEATS) and beat == REQUIRED_BEATS[pos]:
            pos += 1
    if pos != len(REQUIRED_BEATS):
        missing = REQUIRED_BEATS[pos:]
        return False, f"missing beats in order: {missing}"
    return True, "all seven beats present in order"


def self_check():
    checks = []
    # 1. Phases and series line up.
    checks.append(("7 phases", len(PHASES) == 7))
    checks.append(("tension length", len(TENSION) == 7))
    checks.append(("hope length", len(HOPE) == 7))
    checks.append(("fortune length", len(FORTUNE) == 7))
    # 2. Two tension peaks: phase IV (wedding night) and phase VII (murder).
    checks.append(("peak IV = 8", TENSION[3] == 8))
    checks.append(("peak VII = 10", TENSION[6] == 10))
    checks.append(("rally is the calm", TENSION[2] == min(TENSION)))
    # 3. Fortune only falls, never rises.
    checks.append(("fortune never rises",
                   all(FORTUNE[i + 1] <= FORTUNE[i] for i in range(6))))
    checks.append(("fortune ends at 0", FORTUNE[-1] == 0))
    # 4. Hope collapses after the wedding-night peak.
    checks.append(("hope falls IV->V", HOPE[4] < HOPE[3]))
    # 5. Arc validator accepts the full outline, rejects broken ones.
    ok, _ = validate_tragedy_arc(REQUIRED_BEATS)
    checks.append(("validator accepts full arc", ok))
    bad, _ = validate_tragedy_arc(["name", "rally", "stone"])
    checks.append(("validator rejects missing beats", not bad))
    bad2, _ = validate_tragedy_arc(list(reversed(REQUIRED_BEATS)))
    checks.append(("validator rejects wrong order", not bad2))
    return checks


def main():
    fig1 = os.path.join(HERE, "tess_tension.png")
    fig2 = os.path.join(HERE, "tess_fortune.png")
    figure_tension(fig1)
    figure_fortune(fig2)

    failed = 0
    for name, ok in self_check():
        print(f"[{'PASS' if ok else 'FAIL'}] {name}")
        failed += 0 if ok else 1

    for path in (fig1, fig2):
        ok = os.path.exists(path) and os.path.getsize(path) > 0
        print(f"[{'PASS' if ok else 'FAIL'}] figure on disk: {os.path.basename(path)}")
        failed += 0 if ok else 1

    print(f"figures: {fig1}, {fig2}")
    print(f"checks: {len(self_check()) + 2} run, {failed} failed")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
