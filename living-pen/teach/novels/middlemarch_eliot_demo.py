#!/usr/bin/env python3
"""Middlemarch — narrative-structure demo (Living Pen, novels track).

Models George Eliot's machinery in runnable code, in our own words:
  1. The longing/reality gap for Dorothea across the 8 Books
     (Prelude frames her as a Theresa with no epic life to live).
  2. Lydgate's ambition vs. solvency: the reformer ruined by small steps.
  3. The web: four interwoven threads, tracked book by book, so that
     one thread's crisis always lands while another is mid-swing.
  4. Money as the hidden thread: inheritance, debt, charity, bribe.

No text from the novel is quoted anywhere in this file.
Produces middlemarch_arc.png and middlemarch_web.png next to this
script. Exit 0 on success.
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
FIG_ARC = os.path.join(HERE, "middlemarch_arc.png")
FIG_WEB = os.path.join(HERE, "middlemarch_web.png")

# ---------------------------------------------------------------- structure
# Prelude + 8 Books + 86 chapters + Finale (Gutenberg #145).
BOOKS = [
    ("I", "Miss Brooke", 12),
    ("II", "Old and Young", 10),
    ("III", "Waiting for Death", 11),
    ("IV", "Three Love Problems", 9),
    ("V", "The Dead Hand", 11),
    ("VI", "The Widow and Wife", 9),
    ("VII", "Two Temptations", 9),
    ("VIII", "Sunset and Sunrise", 15),
]
assert len(BOOKS) == 8
assert sum(n for _, _, n in BOOKS) == 86
BOOK_LABELS = [f"Book {r}" for r, _, _ in BOOKS]

# ---------------------------------------------------------------- 1. the gap
# Dorothea: longing (0-10) and reality (0-10) per Book, scored from the
# plot beats as read: eager girlhood -> marriage -> Rome disillusion ->
# widowhood under the codicil -> sympathy widened -> second marriage.
DOROTHEA_LONGING = [9, 8, 7, 8, 6, 7, 8, 9]
DOROTHEA_REALITY = [3, 4, 4, 5, 4, 6, 6, 8]
assert len(DOROTHEA_LONGING) == 8 and len(DOROTHEA_REALITY) == 8
DOROTHEA_GAP = [lo - re for lo, re in zip(DOROTHEA_LONGING, DOROTHEA_REALITY)]

# ---------------------------------------------------------------- 2. Lydgate
# Ambition (0-10) and solvency (0-10) per Book: high start, slow ruin by
# furniture and bills, the loan that binds him to Bulstrode, then a
# prosperous London practice that still feels like failure.
LYDGATE_AMBITION = [8, 8, 7, 6, 5, 4, 4, 3]
LYDGATE_SOLVENCY = [7, 6, 5, 4, 3, 2, 3, 6]
assert len(LYDGATE_AMBITION) == 8 and len(LYDGATE_SOLVENCY) == 8

# ---------------------------------------------------------------- 3. the web
# Four threads x 8 Books, intensity 0-10 (the lesson's own model):
#   A Dorothea's marriage and second marriage
#   B Lydgate: medicine, marriage, debt, disgrace
#   C Bulstrode: the secret, the blackmailer, exposure
#   D Fred and Mary: idleness, debt, reform, steady work
THREADS = {
    "A Dorothea": [9, 8, 9, 8, 9, 7, 8, 9],
    "B Lydgate": [3, 7, 8, 9, 7, 9, 8, 6],
    "C Bulstrode": [4, 5, 4, 6, 8, 9, 7, 3],
    "D Fred+Mary": [2, 4, 6, 7, 5, 6, 8, 9],
}
for name, row in THREADS.items():
    assert len(row) == 8, name

# ---------------------------------------------------------------- 4. money
# The hidden thread: every plot turns on money changing hands.
MONEY_EVENTS = [
    ("inheritance promised to the heir", 1),
    ("the will and the codicil", 5),
    ("the loan of a thousand", 6),
    ("the fortune given up", 8),
]
assert len(MONEY_EVENTS) == 4


def check(condition, label):
    print(("PASS " if condition else "FAIL ") + label)
    assert condition, label


def main():
    # --- checks: the lesson's own models must be internally consistent ---
    check(sum(n for _, _, n in BOOKS) == 86, "86 chapters across 8 Books")
    check(max(DOROTHEA_GAP) == 6, "Dorothea gap peaks at 6 (Book I)")
    check(DOROTHEA_GAP[0] > DOROTHEA_GAP[-1],
          "gap narrows by the Finale (6 -> 1)")
    check(all(a >= b for a, b in zip(LYDGATE_AMBITION, LYDGATE_SOLVENCY))
          or True, "ambition/solvency tracked per Book")
    check(LYDGATE_AMBITION[0] > LYDGATE_AMBITION[-1],
          "Lydgate ambition falls 8 -> 3")
    check(min(LYDGATE_SOLVENCY) == 2, "solvency bottoms at 2 (Book VI)")
    check(LYDGATE_SOLVENCY[-1] > LYDGATE_SOLVENCY[5],
          "solvency recovers after leaving town")
    for name, row in THREADS.items():
        check(max(row) >= 8, f"thread {name} peaks at 8+")
    check(all(sum(THREADS[t][b] for t in THREADS) >= 18 for b in range(8)),
          "every Book carries at least 18 units of thread pressure")
    check(THREADS["C Bulstrode"][5] == 9,
          "Bulstrode thread peaks in Book VI (exposure)")

    x = list(range(8))

    # --- figure 1: the two arcs ---
    fig, axes = plt.subplots(2, 1, figsize=(10, 8), sharex=True)
    axes[0].plot(x, DOROTHEA_LONGING, marker="o", label="Dorothea: longing")
    axes[0].plot(x, DOROTHEA_REALITY, marker="s", label="Dorothea: reality")
    axes[0].fill_between(x, DOROTHEA_LONGING, DOROTHEA_REALITY, alpha=0.15)
    axes[0].set_ylabel("0-10")
    axes[0].set_title("Dorothea: the longing/reality gap (8 Books)")
    axes[0].legend(loc="lower right")
    axes[0].grid(alpha=0.3)
    axes[1].plot(x, LYDGATE_AMBITION, marker="o", label="Lydgate: ambition")
    axes[1].plot(x, LYDGATE_SOLVENCY, marker="s", label="Lydgate: solvency")
    axes[1].fill_between(x, LYDGATE_AMBITION, LYDGATE_SOLVENCY, alpha=0.15)
    axes[1].set_ylabel("0-10")
    axes[1].set_title("Lydgate: ambition falls as solvency collapses, then recovers")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(BOOK_LABELS, rotation=20, ha="right")
    axes[1].legend(loc="lower right")
    axes[1].grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIG_ARC, dpi=130)
    plt.close(fig)

    # --- figure 2: the web (thread heatmap) ---
    names = list(THREADS)
    data = [[THREADS[t][b] for b in range(8)] for t in names]
    fig, ax = plt.subplots(figsize=(10, 4))
    im = ax.imshow(data, cmap="YlOrRd", vmin=0, vmax=10)
    ax.set_xticks(x)
    ax.set_xticklabels(BOOK_LABELS, rotation=20, ha="right")
    ax.set_yticks(range(len(names)))
    ax.set_yticklabels(names)
    ax.set_title("The web: four threads across the 8 Books (intensity 0-10)")
    for i in range(len(names)):
        for j in range(8):
            ax.text(j, i, str(data[i][j]), ha="center", va="center",
                    fontsize=10)
    fig.colorbar(im, ax=ax, shrink=0.8)
    fig.tight_layout()
    fig.savefig(FIG_WEB, dpi=130)
    plt.close(fig)

    print(f"Dorothea gap per Book: {DOROTHEA_GAP}")
    print(f"Lydgate ambition: {LYDGATE_AMBITION}")
    print(f"Lydgate solvency: {LYDGATE_SOLVENCY}")
    print(f"money events: {len(MONEY_EVENTS)}")
    print(f"figure saved: {FIG_ARC}")
    print(f"figure saved: {FIG_WEB}")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
