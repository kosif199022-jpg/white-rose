#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""War and Peace — Living Pen novels-track demo (reader W10-312;
merged by W10-338: Borodino annotation corrected to Book 10).

Two executable models from the lesson rules:
1. Tension arc across the 15 books + 2 epilogues (analytic scores 0-10,
   the lesson's own model, stated as such in the lesson).
2. The French army's disintegration on the retreat (the novel's own
   figure: 73,000 men Moscow -> Vyazma reduced to 36,000, "melted away
   at the uniform rate of a mathematical progression"), modelled as a
   geometric decay across the five named stages and checked for
   monotonic decrease.

Run: python3 war_and_peace_tolstoy_demo.py  -> exit 0, writes 2 PNGs.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Arabic tick labels need shaping (arabic_reshaper + python-bidi) + an
# Arabic-capable font; fall back to Latin transliterations if unavailable.
try:
    import arabic_reshaper
    from bidi.algorithm import get_display

    def _ar(t):
        return get_display(arabic_reshaper.reshape(t))

    _AR_FONT = "Noto Sans Arabic"
except ImportError:
    def _ar(t):
        return {"موسكو": "Moscow", "فيازما": "Vyazma", "سمولنسك": "Smolensk",
                "بيريزينا": "Berezina", "فيلنا": "Vilna"}.get(t, t)

    _AR_FONT = "DejaVu Sans"

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- 1. arc
# Book order as in the novel; tension scored 0-10 by the lesson author.
BOOKS = [
    ("1", 3), ("2", 5), ("3", 8), ("4", 4), ("5", 3),
    ("6", 5), ("7", 4), ("8", 7), ("9", 6), ("10", 9),
    ("11", 10), ("12", 7), ("13", 6), ("14", 7), ("15", 4),
    ("خ1", 3), ("خ2", 1),
]
LABELS = [b[0] for b in BOOKS]
TENSION = [b[1] for b in BOOKS]

# ---------------------------------------------------------------- 2. retreat
# Stages named in the novel; first two points are the novel's own numbers.
STAGES = ["موسكو", "فيازما", "سمولنسك", "بيريزينا", "فيلنا"]
ARMY = [73000, 36000, 18000, 9000, 4500]  # geometric halving model after 36000


def draw_arc(path):
    fig, ax = plt.subplots(figsize=(11, 4.2))
    ax.plot(range(len(TENSION)), TENSION, marker="o", linewidth=2)
    ax.fill_between(range(len(TENSION)), TENSION, alpha=0.15)
    ax.set_xticks(range(len(LABELS)))
    ax.set_xticklabels(LABELS, fontsize=9)
    ax.set_ylabel("tension (0-10)")
    ax.set_title("War and Peace — narrative tension across the 15 books + 2 epilogues")
    ax.set_ylim(0, 11)
    ax.grid(True, alpha=0.3)
    # mark the peaks named in the lesson: Austerlitz (Bk 3),
    # Borodino (Bk 10) and Moscow (Bk 11)
    ax.annotate("Austerlitz (Bk 3)", xy=(2, 8), xytext=(0.5, 9.5),
                arrowprops=dict(arrowstyle="->"))
    ax.annotate("Borodino (Bk 10)", xy=(9, 9), xytext=(6.5, 10.6),
                arrowprops=dict(arrowstyle="->"))
    ax.annotate("Moscow (Bk 11)", xy=(10, 10), xytext=(11, 10.6),
                arrowprops=dict(arrowstyle="->"))
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def draw_retreat(path):
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.plot(range(len(ARMY)), ARMY, marker="s", linewidth=2)
    for i, y in enumerate(ARMY):
        ax.annotate(f"{y:,}", (i, y), textcoords="offset points",
                    xytext=(0, 8), ha="center", fontsize=9)
    ax.set_xticks(range(len(STAGES)))
    ax.set_xticklabels([_ar(s) for s in STAGES], fontsize=9,
                       fontfamily=_AR_FONT)
    ax.set_ylabel("men remaining")
    ax.set_title("The French army melting away (novel's figure 73,000 -> 36,000,\nthen geometric decay model)")
    ax.set_ylim(0, 80000)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def main():
    arc = os.path.join(HERE, "war_and_peace_tolstoy_arc.png")
    ret = os.path.join(HERE, "war_and_peace_tolstoy_retreat.png")
    draw_arc(arc)
    draw_retreat(ret)

    checks = []
    # 1. arc covers every book + both epilogues exactly once
    checks.append(("arc has 17 points (15 books + 2 epilogues)", len(TENSION) == 17))
    # 2. Book 11 (Moscow) is the peak; Borodino itself is Book 10
    checks.append(("Book 11 (Moscow) is the tension peak", max(TENSION) == TENSION[10] == 10))
    # 3. Austerlitz is a local peak above its neighbours
    checks.append(("Book 3 above Books 2 and 4", TENSION[2] > TENSION[1] and TENSION[2] > TENSION[3]))
    # 4. retreat strictly decreases and starts at the novel's figure
    checks.append(("retreat starts at 73,000", ARMY[0] == 73000))
    checks.append(("retreat halves Moscow->Vyazma per the novel (36,000)",
                   ARMY[1] == 36000))
    checks.append(("retreat strictly decreasing",
                   all(ARMY[i] > ARMY[i + 1] for i in range(len(ARMY) - 1))))
    # 5. figures on disk and non-empty
    checks.append(("arc png on disk", os.path.getsize(arc) > 10000))
    checks.append(("retreat png on disk", os.path.getsize(ret) > 10000))

    ok = True
    for name, passed in checks:
        print(("PASS " if passed else "FAIL ") + name)
        ok = ok and passed
    print("books:", len(BOOKS), "| peak tension:", max(TENSION),
          "| army at Vilna (model):", ARMY[-1])
    print("ALL CHECKS PASSED" if ok else "CHECKS FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
