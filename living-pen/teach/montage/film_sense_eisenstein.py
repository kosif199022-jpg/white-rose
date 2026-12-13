"""Film Sense — Eisenstein: executable montage procedures.

Lesson: teach/montage/film-sense-eisenstein.md
Source: Sergei Eisenstein, The Film Sense (1942/1943), ed./trans. Jay Leyda,
archive.org item in.ernet.dli.2015.96592, _djvu.txt lines 1-12344 (fully read).

Run: python3 film_sense_eisenstein.py   (exit 0; prints figure paths + sizes)
Figures: film_sense_fig1..5.png in this directory.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#444444"})


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(name, os.path.getsize(path), "bytes")
    return path


# --- Fig 1: the Nevsky movement graph a-b-c -------------------------------
# Rising arc (tension), sudden fall (sigh), horizontal with flag taps.
fig, ax = plt.subplots(figsize=(8, 4.2))
t1 = np.linspace(0, 1, 60)
arc = 0.15 + 0.75 * np.sin(0.5 * np.pi * t1) ** 1.2          # a -> b (arched rise)
t2 = np.linspace(1, 1.25, 12)
fall = np.linspace(0.90, 0.15, 12)                          # b -> c (abrupt fall)
t3 = np.linspace(1.25, 2.6, 60)
flat = np.full_like(t3, 0.15)                                # c -> d (horizontal)
ax.plot(t1, arc, color="#8b1a1a", lw=2.5, label="arc a-b: rising tension")
ax.plot(t2, fall, color="#8b1a1a", lw=2.5, label="fall b-c: sigh / discharge")
ax.plot(t3, flat, color="#1a4d8b", lw=2.5, label="horizontal c-d: held line")
# flags tapping the eighth-notes on the horizontal stretch
for x in (1.45, 1.75, 2.05, 2.35):
    ax.plot([x, x], [0.15, 0.42], color="#1a4d8b", lw=1.6)
    ax.plot(x, 0.42, marker="v", color="#1a4d8b", ms=7)
ax.annotate("a: starting platform\n(first chord)", (0, 0.15), xytext=(0.05, 0.55),
            fontsize=9, color="#333333")
ax.annotate("b: summit of tension", (1, 0.90), xytext=(1.12, 1.04),
            fontsize=9, color="#333333")
ax.annotate("c: fall to the troop line", (1.25, 0.15), xytext=(1.28, 0.62),
            fontsize=9, color="#333333")
ax.annotate("d: flags tap the eighth-notes", (2.35, 0.42), xytext=(1.55, -0.28),
            fontsize=9, color="#333333")
ax.set_xlim(-0.05, 2.7); ax.set_ylim(-0.35, 1.2)
ax.set_xlabel("time (measures 5-8 of the waiting sequence)")
ax.set_ylabel("movement height")
ax.set_title("Fig 1 — The Nevsky movement graph: arc, fall, horizontal")
ax.legend(loc="upper left", fontsize=8)
ax.grid(alpha=0.25)
save(fig, "film_sense_fig1.png")


# --- Fig 2: vertical montage — picture staff + music staff ----------------
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 4.6), sharex=True)
shots = ["I", "II", "III", "IV", "V", "VI-VII", "VIII", "IX-X", "XI-XII"]
edges = np.linspace(0, 12, 10)
# picture staff: shot blocks with heights = visual weight
weights = [0.55, 0.45, 0.85, 0.35, 0.60, 0.75, 0.65, 0.70, 0.40]
for i, (w, s) in enumerate(zip(weights, shots)):
    ax1.bar(i + 0.5, w, width=0.92, color="#2e5e8c", edgecolor="white")
    ax1.text(i + 0.5, w + 0.04, s, ha="center", fontsize=8)
ax1.set_ylim(0, 1.05); ax1.set_ylabel("picture\n(shot weight)")
ax1.set_title("Fig 2 — Vertical montage: picture staff over music staff")
# music staff: two alternating phrases A / B, tonality change at shot V
phrases = ["A", "A", "A", "B", "A'", "A'", "B'", "A'", "B'"]
tonal = ["C min"] * 4 + ["C# min"] * 5
for i, (p, t) in enumerate(zip(phrases, tonal)):
    col = "#8b1a1a" if "C#" in t else "#b06a1a"
    ax2.bar(i + 0.5, 0.8, width=0.92, color=col, edgecolor="white")
    ax2.text(i + 0.5, 0.42, p, ha="center", va="center", color="white", fontsize=9)
    ax2.text(i + 0.5, 0.92, t, ha="center", fontsize=7, color="#333333")
ax2.set_ylim(0, 1.15); ax2.set_ylabel("music\n(phrase / key)")
ax2.set_xticks(range(10)); ax2.set_xticklabels([f"{i}" for i in range(10)])
ax2.set_xlabel("sequence position (shots I-XII)")
# vertical splice lines joining the two staves
for x in (2.5, 4.5, 6.5, 8.5):
    ax1.axvline(x, color="#c0392b", ls="--", lw=1.1, alpha=0.7)
    ax2.axvline(x, color="#c0392b", ls="--", lw=1.1, alpha=0.7)
fig.tight_layout()
save(fig, "film_sense_fig2.png")


# --- Fig 3: representation chain -> image (condensation) -------------------
fig, ax = plt.subplots(figsize=(8, 4.2))
ax.set_xlim(0, 10); ax.set_ylim(0, 5); ax.axis("off")
ax.set_title("Fig 3 — Representation chain condenses into an image", pad=12)
# chain of separate representations (clock dial example)
reps = ["dial + hands", "tea at five", "shops closing", "rush hour", "late light"]
for i, r in enumerate(reps):
    x = 0.6 + i * 1.35
    ax.add_patch(plt.Circle((x, 3.6), 0.52, fill=False, ec="#2e5e8c", lw=1.6))
    ax.text(x, 3.6, str(i + 1), ha="center", va="center", fontsize=11, color="#2e5e8c")
    ax.text(x, 2.85, r, ha="center", va="center", fontsize=8, color="#333333")
    if i < len(reps) - 1:
        ax.annotate("", xy=(x + 0.85, 3.6), xytext=(x + 0.55, 3.6),
                    arrowprops=dict(arrowstyle="->", color="#888888"))
ax.annotate("condensation:\nthe chain falls away", xy=(5.0, 1.72), xytext=(5.0, 2.05),
            ha="center", fontsize=9, color="#8b1a1a",
            arrowprops=dict(arrowstyle="->", color="#8b1a1a"))
ax.add_patch(plt.Circle((5.0, 1.0), 0.62, fc="#8b1a1a", ec="#8b1a1a"))
ax.text(5.0, 1.0, "IMAGE", ha="center", va="center", fontsize=9,
        color="white", weight="bold")
ax.text(5.0, 0.15, "the image of 'five o'clock' — one fused whole",
        ha="center", fontsize=9, color="#333333")
save(fig, "film_sense_fig3.png")


# --- Fig 4: colour ambivalence — yellow between two poles -----------------
fig, ax = plt.subplots(figsize=(8, 4.2))
x = np.linspace(0, 10, 400)
# positive pole (sun, gold, love) fades as the negative pole (treachery) rises
pos = 1.0 / (1.0 + np.exp((x - 5.0) / 1.1))
neg = 1.0 - pos
ax.fill_between(x, 0, pos, color="#f2c200", alpha=0.75, label="positive: sun / gold / love")
ax.fill_between(x, 0, neg, color="#6b5b00", alpha=0.55, label="negative: treachery / envy / decay")
ax.plot(x, pos, color="#b8860b", lw=2)
ax.plot(x, neg, color="#4a3f00", lw=2)
ax.axvline(5.0, color="#8b1a1a", ls="--", lw=1.4)
ax.text(5.0, 1.08, "same colour — two readings", ha="center", fontsize=9, color="#8b1a1a",
        bbox=dict(facecolor="white", alpha=0.85, edgecolor="none", pad=1.5))
ax.text(1.4, 0.55, "golden yellow:\nwise counsel, sun,\nWhitman's gold", ha="center", fontsize=8.5)
ax.text(8.6, 0.55, "pale yellow:\nJudas' robe,\nyellow press,\nsour smile", ha="center", fontsize=8.5)
ax.set_xlim(0, 10); ax.set_ylim(0, 1.2)
ax.set_xlabel("shade of yellow: saturated gold  ->  pale / sullied")
ax.set_ylabel("strength of reading")
ax.set_title("Fig 4 — Ambivalence of yellow: meaning lives in the work, not the hue")
ax.legend(loc="lower center", fontsize=8)
ax.grid(alpha=0.25)
save(fig, "film_sense_fig4.png")


# --- Fig 5: the twelve shots — eye path left-to-right ----------------------
fig, ax = plt.subplots(figsize=(8, 4.4))
ax.set_xlim(0, 12); ax.set_ylim(0, 5); ax.axis("off")
ax.set_title("Fig 5 — Twelve shots of the anxious dawn: one eye-path, left to right",
             pad=12)
groups = [("I-III", "prince\non the rock", "#2e5e8c", 0, 3),
          ("IV", "troops\nlong shot", "#4a7fb5", 3, 4),
          ("V", "transition\ninv. arc", "#8b1a1a", 4, 5),
          ("VI-VIII", "troops in depth\n+ close-ups", "#2e5e8c", 5, 8),
          ("IX-X", "close-ups:\nIgnat, Savka", "#4a7fb5", 8, 10),
          ("XI-XII", "backs to camera\n/ empty ice", "#7fa3c4", 10, 12)]
for label, note, col, a, b in groups:
    ax.add_patch(plt.Rectangle((a + 0.08, 2.6), b - a - 0.16, 1.3, fc=col, ec="white"))
    ax.text((a + b) / 2, 3.72, label, ha="center", va="center", color="white",
            fontsize=9, weight="bold")
    ax.text((a + b) / 2, 3.35, note, ha="center", va="center", color="white", fontsize=6)
    # heavy mass on the left of each frame, light element on the right
    ax.add_patch(plt.Rectangle((a + 0.12, 2.62), 0.30, 0.38, fc="#1a1a1a", ec="none"))
    ax.annotate("", xy=(b - 0.1, 3.05), xytext=(a + 0.5, 3.05),
                arrowprops=dict(arrowstyle="->", color="#1a1a1a", lw=1.4))
ax.text(6, 2.2, "every frame: heavy dark mass on the LEFT  ->  light moving element on the RIGHT",
        ha="center", fontsize=9, color="#333333")
ax.text(6, 1.75, "all eyes look right, toward the unseen enemy — except Ignat (IX), whose leftward",
        ha="center", fontsize=9, color="#333333")
ax.text(6, 1.35, "glance breaks the monotony and sharpens the rightward drive",
        ha="center", fontsize=9, color="#333333")
ax.text(6, 0.8, "then: three empty frames of ice — the horn sounds from the middle of the picture",
        ha="center", fontsize=9, color="#8b1a1a")
ax.text(6, 0.4, "and the enemy arrives head-on, out of the horizon",
        ha="center", fontsize=9, color="#8b1a1a")
save(fig, "film_sense_fig5.png")

print("ALL FIGURES DONE")
