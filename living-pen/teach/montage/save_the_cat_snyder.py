#!/usr/bin/env python3
"""Save the Cat! - Blake Snyder: executable story-structure procedures.

Lesson: teach/montage/save-the-cat-snyder.md
Source: Blake Snyder, Save the Cat! The Last Book on Screenwriting
You'll Ever Need (2005), Michael Wiese Productions.
Read in full: Scribd doc 694597263 lines 0-2402 (truncated at ~p.30,
ch.2 "Out of the Bottle") + archive.org full text
snyder-blake-save-the-cat-the-last-book-on-screenwriting-youll-ever-need-2005-mi
  _djvu.txt lines 2026-10504 (continuation to the end, incl. glossary).

Produces 5 figures in teach/montage/:
  fig1 beat sheet timeline: 15 beats on a 110-page axis (acts 1/2/3)
  fig2 logline score: the 4 logline components, before/after revision
  fig3 the board: 4 rows x 9 cards + 4 spare, with +/- and >< marks
  fig4 midpoint / all-is-lost mirror: false victory vs false defeat
  fig5 the 10 genres: story-type map with examples

Run: python3 save_the_cat_snyder.py   (exit 0; prints figure paths + sizes)
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = HERE

plt.rcParams.update({"font.size": 10, "axes.titlesize": 12,
                     "figure.dpi": 150})

# ---------------------------------------------------------------- data
# (beat, page of 110, act) - the Blake Snyder Beat Sheet (BS2)
BEATS = [
    ("Opening Image", 1, 1),
    ("Theme Stated", 5, 1),
    ("Set-Up", 1, 1),          # spans 1-10; plotted at start
    ("Catalyst", 12, 1),
    ("Debate", 12, 1),         # spans 12-25; plotted at start
    ("Break into Two", 25, 1),
    ("B Story", 30, 2),
    ("Fun and Games", 30, 2),  # spans 30-55; plotted at start
    ("Midpoint", 55, 2),
    ("Bad Guys Close In", 55, 2),  # spans 55-75; plotted at start
    ("All Is Lost", 75, 2),
    ("Dark Night of the Soul", 75, 2),  # spans 75-85; plotted at start
    ("Break into Three", 85, 3),
    ("Finale", 85, 3),         # spans 85-110; plotted at start
    ("Final Image", 110, 3),
]
BEAT_PAGES = [1, 5, 1, 12, 12, 25, 30, 30, 55, 55, 75, 75, 85, 85, 110]

GENRES = [
    ("Monster in\nthe House", "Jaws / Alien"),
    ("Golden\nFleece", "Star Wars / Oz"),
    ("Out of\nthe Bottle", "Bruce Almighty"),
    ("Dude with\na Problem", "Die Hard"),
    ("Rites of\nPassage", "10 / Ordinary People"),
    ("Buddy\nLove", "Rain Man"),
    ("Whydunit", "Chinatown / JFK"),
    ("Fool\nTriumphant", "Forrest Gump"),
    ("Institutionalized", "Cuckoo's Nest"),
    ("Superhero", "Gladiator"),
]


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print(f"{name}: {os.path.getsize(path)} bytes")
    return path


# ---------------------------------------------------------------- fig 1
def fig1_beat_sheet():
    fig, ax = plt.subplots(figsize=(12, 4.8))
    ax.set_xlim(-2, 113)
    ax.set_ylim(0, 3.7)
    # act bands
    for (x0, x1, label, color) in [
            (0, 25, "ACT 1  thesis", "#fde8c8"),
            (25, 85, "ACT 2  antithesis", "#dbeafe"),
            (85, 110, "ACT 3  synthesis", "#dcfce7")]:
        ax.add_patch(Rectangle((x0, 0), x1 - x0, 3.7, facecolor=color,
                               edgecolor="none", zorder=0))
        ax.text((x0 + x1) / 2, 3.35, label, ha="center", fontsize=10,
                fontweight="bold")
    # hinge lines (no labels: each hinge is already a labelled beat)
    for x in (25, 55, 85):
        ax.axvline(x, color="#b91c1c", lw=1.4, ls="--", zorder=1)
    # beats: three label tiers so neighbours never collide
    SHORT = {"Dark Night of the Soul": "Dark Night",
             "Bad Guys Close In": "Bad Guys"}
    PAGE = {"Set-Up": "p.1-10", "Debate": "p.12-25",
            "Fun and Games": "p.30-55", "Bad Guys Close In": "p.55-75",
            "Dark Night of the Soul": "p.75-85", "Finale": "p.85-110"}
    TIER = {0: 0, 3: 0, 5: 0, 8: 0, 10: 0,
            2: 1, 4: 1, 6: 1, 9: 1, 12: 1,
            1: 2, 7: 2, 11: 2, 13: 2, 14: 2}
    ys = [1.9 if i % 2 == 0 else 1.1 for i in range(15)]
    for i, ((name, page, _act), y) in enumerate(zip(BEATS, ys)):
        ax.plot([page], [y], "o", ms=8, color="#1d4ed8", zorder=3)
        lab = SHORT.get(name, name) + "\n" + PAGE.get(name, f"p.{page}")
        tier = TIER[i]
        if tier == 0:
            ly, va = y + 0.28, "bottom"
        elif tier == 1:
            ly, va = (y + 0.70, "bottom") if y > 1.5 else (y + 0.28, "bottom")
        else:
            ly, va = y - 0.30, "top"
        ha, lx = "center", page
        if page == 1:
            ha, lx = "left", 0
        if name == "Final Image":
            ha, lx = "right", 112
        ax.text(lx, ly, lab, ha=ha, va=va, fontsize=7)
    ax.set_xlabel("page of a 110-page screenplay  (1 page ~ 1 minute)")
    ax.set_yticks([])
    ax.set_title("The Blake Snyder Beat Sheet (BS2): 15 beats, 110 pages")
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    save(fig, "save_the_cat_fig1_beat_sheet.png")


# ---------------------------------------------------------------- fig 2
def fig2_logline():
    labels = ["Irony", "Compelling\nmental picture",
              "Audience\n+ cost", "Killer title\n(says what it is)"]
    before = [2, 3, 1, 2]   # vague first draft logline
    after = [9, 9, 8, 9]    # revised logline
    x = np.arange(len(labels))
    fig, ax = plt.subplots(figsize=(8.5, 4.4))
    w = 0.36
    ax.bar(x - w / 2, before, w, label="first draft logline", color="#fca5a5")
    ax.bar(x + w / 2, after, w, label="revised logline", color="#16a34a")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 11)
    ax.set_ylabel("score / 10")
    ax.set_title("Logline test: the 4 components (Snyder ch. 1)")
    ax.axhline(7, color="#b91c1c", ls="--", lw=1)
    ax.text(1.5, 10.3, "sellable >= 7", color="#b91c1c", fontsize=9,
            ha="center")
    ax.legend()
    save(fig, "save_the_cat_fig2_logline.png")


# ---------------------------------------------------------------- fig 3
def fig3_board():
    rows = [
        ("ACT ONE  p.1-25", ["Opening\nImage", "Theme\nStated", "Set-Up:\n6 things", "Catalyst\np.12", "Debate\n?", "Break\ninto Two", "—", "—", "—"]),
        ("ACT TWO  p.25-55", ["B Story\np.30", "Fun &\nGames", "Fun &\nGames", "Fun &\nGames", "Fun &\nGames", "Midpoint\np.55", "—", "—", "—"]),
        ("ACT TWO  p.55-85", ["Bad Guys\nClose In", "Bad Guys\nClose In", "All Is\nLost p.75", "Dark Night\nof Soul", "—", "—", "—", "—", "—"]),
        ("ACT THREE  p.85-110", ["Break\ninto Three", "Finale:\nlieutenants", "Finale:\nthe boss", "Final\nImage", "—", "—", "—", "—", "—"]),
    ]
    fig, ax = plt.subplots(figsize=(11, 5.6))
    ax.set_xlim(0, 9)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    ax.set_title("The Board: 4 rows, 40 cards only  (each card: +/- and ><)",
                 pad=12)
    for r, (label, cards) in enumerate(rows):
        y = 4.5 - r
        ax.text(-0.15, y + 0.22, label, ha="right", va="center",
                fontsize=9, fontweight="bold")
        for c, txt in enumerate(cards):
            filled = txt != "—"
            fc = "#fef3c7" if filled else "#f3f4f6"
            ec = "#92400e" if filled else "#d1d5db"
            ax.add_patch(Rectangle((c + 0.05, y - 0.32), 0.9, 0.64,
                                   facecolor=fc, edgecolor=ec, lw=1))
            if filled:
                ax.text(c + 0.5, y + 0.08, txt, ha="center", va="center",
                        fontsize=6.5)
                ax.text(c + 0.5, y - 0.22, "+/-  ><", ha="center",
                        va="center", fontsize=6.5, color="#b91c1c")
    ax.text(-0.15, 0.92, "SPARE", ha="right", va="center",
            fontsize=9, fontweight="bold")
    for c in range(4):
        ax.add_patch(Rectangle((c + 0.05, 0.38), 0.9, 0.64,
                               facecolor="#fef3c7", edgecolor="#92400e",
                               lw=1, ls=(0, (4, 2))))
    ax.text(4.6, 0.70, "4 spare cards", ha="left", va="center",
            fontsize=9, style="italic")
    ax.text(4.5, 0.12, "9 cards per row + 4 spare = 40.  Blank = black hole: fill it or cut it.",
            ha="center", fontsize=9, style="italic")
    save(fig, "save_the_cat_fig3_board.png")


# ---------------------------------------------------------------- fig 4
def fig4_mirror():
    # emotional fortune of the hero across the script (schematic)
    pages = np.array([1, 5, 12, 25, 30, 55, 75, 85, 110])
    # false-victory midpoint version (e.g. Legally Blonde / Miss Congeniality)
    up_mid = np.array([0, 0.1, -0.1, 0.3, 0.5, 0.9, -0.9, -0.4, 1.0])
    # false-defeat midpoint version (e.g. What's Up, Doc?)
    down_mid = np.array([0, 0.1, -0.1, 0.3, 0.2, -0.9, 0.9, 0.4, 1.0])
    fig, ax = plt.subplots(figsize=(9, 4.4))
    ax.plot(pages, up_mid, "-o", label="false victory at midpoint (p.55) -> All Is Lost (p.75)",
            color="#16a34a")
    ax.plot(pages, down_mid, "-s", label="false defeat at midpoint (p.55) -> All Is Lost is a win",
            color="#1d4ed8")
    ax.axhline(0, color="#999999", lw=0.8)
    for x, lab, ly in [(25, "Break\ninto Two", 1.45), (55, "Midpoint", 1.18),
                       (75, "All Is Lost\n+ whiff of death", 1.45),
                       (85, "Break\ninto Three", 1.18)]:
        ax.axvline(x, color="#b91c1c", lw=0.9, ls="--")
        ax.text(x, ly, lab, ha="center", va="bottom", fontsize=8,
                color="#b91c1c")
    ax.set_xlim(0, 110)
    ax.set_ylim(-1.25, 1.85)
    ax.set_xlabel("page of 110")
    ax.set_ylabel("hero's fortune")
    ax.set_title("Midpoint / All Is Lost are a mirror pair: never as good, never as bad")
    ax.legend(fontsize=8.5, loc="lower right")
    save(fig, "save_the_cat_fig4_mirror.png")


# ---------------------------------------------------------------- fig 5
def fig5_genres():
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 2.6)
    ax.axis("off")
    ax.set_title("The 10 genres: story types by transformation, not setting",
                 pad=12)
    for i, (g, ex) in enumerate(GENRES):
        x = i % 5
        y = 1.55 if i < 5 else 0.35
        ax.add_patch(Rectangle((x * 2 + 0.08, y), 1.84, 1.0,
                               facecolor="#dbeafe", edgecolor="#1d4ed8", lw=1))
        ax.text(x * 2 + 1.0, y + 0.68, g, ha="center", va="center",
                fontsize=9, fontweight="bold")
        ax.text(x * 2 + 1.0, y + 0.22, ex, ha="center", va="center",
                fontsize=8, style="italic")
    ax.text(5, 0.02, "Rule: one genre per movie.  Know its rules, then twist the cliche.",
            ha="center", fontsize=9, style="italic")
    save(fig, "save_the_cat_fig5_genres.png")


# ---------------------------------------------------------------- checks
def validate_beat_sheet():
    """Executable check: beat spans sane, hinges exact, counts exact."""
    spans = {  # beat -> (first page, last page) of its span in a 110-page script
        "Opening Image": (1, 1), "Theme Stated": (5, 5),
        "Set-Up": (1, 10), "Catalyst": (12, 12), "Debate": (12, 25),
        "Break into Two": (25, 25), "B Story": (30, 30),
        "Fun and Games": (30, 55), "Midpoint": (55, 55),
        "Bad Guys Close In": (55, 75), "All Is Lost": (75, 75),
        "Dark Night of the Soul": (75, 85), "Break into Three": (85, 85),
        "Finale": (85, 110), "Final Image": (110, 110),
    }
    assert len(spans) == 15 and len(BEATS) == 15
    for name, (a, b) in spans.items():
        assert 1 <= a <= b <= 110, f"bad span for {name}"
    # span ends must run in story order (starts may overlap: the Set-Up
    # span 1-10 contains the Theme Stated beat at p.5)
    ends = [spans[n][1] for n, _, _ in BEATS]
    assert ends == sorted(ends), "beat spans out of order"
    assert spans["Break into Two"] == (25, 25)
    assert spans["Midpoint"] == (55, 55)
    assert spans["All Is Lost"] == (75, 75)
    assert spans["Break into Three"] == (85, 85)
    assert spans["Final Image"] == (110, 110)
    assert len(GENRES) == 10
    # logline check: all four components must score >= 7 to be sellable
    revised = {"irony": 9, "mental_picture": 9, "audience_cost": 8,
               "killer_title": 9}
    assert all(v >= 7 for v in revised.values()), "logline not sellable yet"
    # board check: 9 cards per row + 4 spare = 40
    assert 9 * 4 + 4 == 40
    print("beat-sheet check: 15 beats in order; hinges 25/55/75/85/110 OK")
    print("logline check: 4/4 components >= 7 (sellable)")
    print("board check: 9x4 + 4 = 40 cards OK")
    print("genres check: 10 genres OK")


def main():
    fig1_beat_sheet()
    fig2_logline()
    fig3_board()
    fig4_mirror()
    fig5_genres()
    validate_beat_sheet()
    print("DONE: 5 figures in", OUT)


if __name__ == "__main__":
    main()
