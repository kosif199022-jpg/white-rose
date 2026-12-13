"""Wuthering Heights companion demo — Living Pen teaching program (novels track).

Own code, written from the craft rules extracted in
wuthering-heights-bronte.md. No text from the novel is quoted here.

Three executable procedures:
  1. Tension-arc builder: a 34-chapter tension curve (0-10, interpretive
     model from the lesson's reading) with the two-generation divide marked.
  2. Two-generation mirror: the same story beats repeated in generation 2
     with a different outcome (revenge vs. reconciliation).
  3. Frame-narrative stack: who is telling the tale at each point
     (outer diarist -> housekeeper -> letters -> back out).

Run: python3 wuthering_heights_demo.py
Writes: wuthering_heights_arc.png, wuthering_heights_mirror.png
"""

from __future__ import annotations

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# 1. Tension arc: one interpretive score (0-10) per chapter, 34 chapters.
#    Scores are the lesson's own model, built from the plot as read:
#    low = calm/domestic, high = violence, flight, death, haunting.
# ---------------------------------------------------------------------------

CHAPTER_TENSION = [
    4, 6, 8,   # 1-3   arrival, snow, ghost at the window
    5, 6, 6,   # 4-6   childhood, adoption, father's death
    8, 6, 10,  # 7-9   Christmas, return of the Lintons, confession + flight
    7, 7, 8,   # 10-12 return of the stranger, jealousy, fever
    7, 8, 10,  # 13-15 elopement, illness, deathbed reunion
    9, 7, 4,   # 16-18 death, escape, twelve quiet years
    5, 6, 6,   # 19-21 the boy arrives, the daughter's ride, the cousin
    6, 7, 7,   # 22-24 letters, moor meetings, the trap is set
    6, 8, 9,   # 25-27 moor meetings, capture, forced marriage
    7, 8, 6,   # 28-30 imprisonment, father's death, the widow returns
    5, 4, 6,   # 31-33 teaching, reading lessons, the master's decline
    7,         # 34    death of the avenger, quiet graves
]

MOVEMENTS = [
    ("Arrival\n(ch. 1-3)", 1, 3),
    ("Childhood\n(ch. 4-9)", 4, 9),
    ("Return &\nrevenge (10-17)", 10, 17),
    ("Second\ngeneration (18-24)", 18, 24),
    ("Trap &\nmarriage (25-30)", 25, 30),
    ("Ending\n(ch. 31-34)", 31, 34),
]

MIRROR_BEATS = [
    ("Forbidden\nlove", 9, 6),
    ("Forced\nmarriage", 9, 8),
    ("Imprisonment\nin the house", 8, 7),
    ("Denied\neducation", 9, 3),
    ("Escape\nattempt", 10, 5),
    ("Reconciliation\nby teaching", 2, 9),
]


def build_tension_arc(path: str) -> list[float]:
    chapters = list(range(1, 35))
    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.plot(chapters, CHAPTER_TENSION, marker="o", linewidth=2)
    ax.fill_between(chapters, CHAPTER_TENSION, alpha=0.15)
    ax.axvline(17.5, linestyle="--", linewidth=1)
    ax.text(9, 10.6, "Generation 1", ha="center", fontsize=10)
    ax.text(26, 10.6, "Generation 2", ha="center", fontsize=10)
    ax.set_xlim(1, 34)
    ax.set_ylim(0, 11.5)
    ax.set_xlabel("Chapter")
    ax.set_ylabel("Tension (0-10, interpretive)")
    ax.set_title("Wuthering Heights — tension arc across 34 chapters")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return [sum(CHAPTER_TENSION[a - 1:b]) / (b - a + 1) for _, a, b in MOVEMENTS]


def build_mirror(path: str) -> None:
    labels = [m[0] for m in MIRROR_BEATS]
    gen1 = [m[1] for m in MIRROR_BEATS]
    gen2 = [m[2] for m in MIRROR_BEATS]
    x = list(range(len(labels)))
    width = 0.38
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.bar([i - width / 2 for i in x], gen1, width, label="Generation 1 (revenge)")
    ax.bar([i + width / 2 for i in x], gen2, width, label="Generation 2 (repair)")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylim(0, 11)
    ax.set_ylabel("Intensity (0-10, interpretive)")
    ax.set_title("Two-generation mirror: same beats, different outcomes")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 3. Frame-narrative stack
# ---------------------------------------------------------------------------

FRAME = [
    ("Outer diarist (1801-1802)", "ch. 1-3, 32-34", "a stranger rents the house"),
    ("Housekeeper, oral tale", "ch. 4-31", "she tells the whole history"),
    ("Letter inside the tale", "ch. 13", "the runaway wife writes home"),
    ("Housekeeper resumes", "ch. 14-31", "the tale continues to the present"),
    ("Outer diarist closes", "ch. 32-34", "he returns, hears the end"),
]


def render_frame() -> list[str]:
    lines = ["FRAME STACK (outer -> inner -> outer):"]
    for i, (who, where, what) in enumerate(FRAME):
        lines.append(f"{'  ' * i}[{who} | {where}] {what}")
    return lines


def main() -> int:
    assert len(CHAPTER_TENSION) == 34, "expected 34 chapter scores"
    assert all(0 <= t <= 10 for t in CHAPTER_TENSION), "scores must be 0-10"
    arc_path = os.path.join(HERE, "wuthering_heights_arc.png")
    mirror_path = os.path.join(HERE, "wuthering_heights_mirror.png")
    movement_means = build_tension_arc(arc_path)
    build_mirror(mirror_path)
    for line in render_frame():
        print(line)
    print()
    print("Movement mean tension:")
    for (name, _, _), mean in zip(MOVEMENTS, movement_means):
        print(f"  {name.replace(chr(10), ' ')}: {mean:.2f}")
    print(f"Peak tension: {max(CHAPTER_TENSION)} (ch. "
          f"{CHAPTER_TENSION.index(max(CHAPTER_TENSION)) + 1})")
    print(f"Lowest tension: {min(CHAPTER_TENSION)} (ch. "
          f"{CHAPTER_TENSION.index(min(CHAPTER_TENSION)) + 1})")
    for path in (arc_path, mirror_path):
        assert os.path.isfile(path) and os.path.getsize(path) > 0, path
        print(f"OK: {os.path.basename(path)} ({os.path.getsize(path)} bytes)")
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
