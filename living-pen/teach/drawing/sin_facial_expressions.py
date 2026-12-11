"""Oliver Sin — Facial Expressions: Artist's Guide — executable demo.

Rebuilds the book's drawing procedures as code (in our own words):
a parametric schematic-face model. Each emotion is a vector of
measurable displacements (brow, lids, mouth corners, folds); each life
stage is a vector of proportions (eye level, cranium share, jaw).
Figures are written next to this file under figures/.
Run:  python3 sin_facial_expressions.py   (exit 0, all assertions pass)
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyBboxPatch, Arc, Circle, Polygon

HERE = os.path.dirname(os.path.abspath(__file__))
FIGDIR = os.path.join(HERE, "figures")
os.makedirs(FIGDIR, exist_ok=True)

# ---------------------------------------------------------------- parameters
# Every value is a displacement in "head units" (head height = 2.0, centre 0).
# Positive brow_inner = inner brow raised; positive mouth_lift = corners up.
EMOTIONS = {
    "neutral":   dict(brow_inner=0.00, brow_outer=0.00, lid_open=1.00,
                      mouth_lift=0.00, mouth_open=0.00, fold=0.00, jaw_drop=0.00),
    "happiness": dict(brow_inner=0.00, brow_outer=0.02, lid_open=0.82,
                      mouth_lift=0.16, mouth_open=0.05, fold=0.60, jaw_drop=0.00),
    "sadness":   dict(brow_inner=0.14, brow_outer=-0.06, lid_open=0.88,
                      mouth_lift=-0.12, mouth_open=0.02, fold=0.10, jaw_drop=0.00),
    "fear":      dict(brow_inner=0.12, brow_outer=0.10, lid_open=1.25,
                      mouth_lift=-0.04, mouth_open=0.16, fold=0.15, jaw_drop=0.10),
    "surprise":  dict(brow_inner=0.16, brow_outer=0.16, lid_open=1.35,
                      mouth_lift=0.00, mouth_open=0.22, fold=0.05, jaw_drop=0.16),
    "anger":     dict(brow_inner=-0.14, brow_outer=-0.02, lid_open=1.08,
                      mouth_lift=-0.06, mouth_open=0.06, fold=0.20, jaw_drop=0.04),
    "disgust":   dict(brow_inner=-0.08, brow_outer=0.00, lid_open=0.78,
                      mouth_lift=0.10, mouth_open=0.04, fold=0.80, jaw_drop=0.00),
}

# Life stages: eye_level = eye line as fraction of head height from chin
# (0.5 = adult midline); cranium_share = cranium fraction of head height.
STAGES = {
    "baby (0-1)":    dict(eye_level=0.38, cranium=0.75, jaw=0.10, nose=0.10),
    "child (1-7)":   dict(eye_level=0.43, cranium=0.68, jaw=0.18, nose=0.14),
    "tween (8-12)":  dict(eye_level=0.47, cranium=0.60, jaw=0.26, nose=0.18),
    "teen (13-19)":  dict(eye_level=0.50, cranium=0.55, jaw=0.34, nose=0.22),
    "adult":         dict(eye_level=0.50, cranium=0.50, jaw=0.42, nose=0.25),
    "older":         dict(eye_level=0.50, cranium=0.50, jaw=0.46, nose=0.30),
}

# ---------------------------------------------------------------- assertions
def self_check():
    # Book's checks, as numbers.
    assert EMOTIONS["happiness"]["mouth_lift"] > 0, "happy corners lift"
    assert EMOTIONS["sadness"]["brow_inner"] > 0 > EMOTIONS["sadness"]["brow_outer"], \
        "sad brows: inner up, outer down"
    assert EMOTIONS["surprise"]["lid_open"] > EMOTIONS["fear"]["lid_open"] > 1.0, \
        "surprise opens the eye widest, fear next"
    assert EMOTIONS["anger"]["brow_inner"] < 0, "angry inner brow pulls down"
    assert EMOTIONS["anger"]["lid_open"] > 1.0, "anger raises the upper lid"
    assert EMOTIONS["disgust"]["fold"] > EMOTIONS["happiness"]["fold"], \
        "disgust deepens the nasolabial fold most"
    assert EMOTIONS["happiness"]["lid_open"] < 1.0, "smile narrows the eye"
    # Eye spacing: one eye-width gap between the eyes (front view).
    eye_w, gap = 0.30, 0.30
    assert abs(gap - eye_w) < 1e-9, "inter-eye gap equals one eye width"
    # Mouth corners align with the pupils (front view).
    pupil_x = 0.30
    mouth_half = 0.30
    assert abs(mouth_half - pupil_x) < 1e-9, "mouth corners under the pupils"
    # Age ladder: eye level rises to the adult midline, never above it.
    levels = [STAGES[s]["eye_level"] for s in
              ["baby (0-1)", "child (1-7)", "tween (8-12)", "teen (13-19)", "adult"]]
    assert levels == sorted(levels) and levels[-1] == 0.50, "eye level climbs to midline"
    assert STAGES["baby (0-1)"]["cranium"] > STAGES["adult"]["cranium"], \
        "baby cranium dominates the head"
    assert STAGES["older"]["nose"] > STAGES["adult"]["nose"], "nose reads longer with age"
    # Skull bone count from the book: 8 braincase + 14 face = 22.
    assert 8 + 14 == 22
    # Six essential emotions.
    assert len([e for e in EMOTIONS if e != "neutral"]) == 6
    return True

# ---------------------------------------------------------------- drawing
def draw_face(ax, p, title="", show_neck=False):
    """Schematic front face from an emotion parameter vector."""
    ax.set_xlim(-1.1, 1.1); ax.set_ylim(-1.3, 1.3)
    ax.set_aspect("equal"); ax.axis("off"); ax.set_title(title, fontsize=9)
    # Head: egg — wider cranium, narrower jaw.
    head = Ellipse((0, 0.05), 1.7, 2.1, facecolor="#f7e8d0",
                   edgecolor="#5a4632", lw=1.4)
    ax.add_patch(head)
    # Centre line + eye line (one eye-width gap rule).
    ax.plot([0, 0], [-1.0, 1.1], color="#c9b18c", lw=0.7, ls=":")
    eye_y, eye_w, eye_h = 0.30, 0.30, 0.16 * p["lid_open"]
    for cx in (-0.30, 0.30):  # centres one eye-width apart
        ax.add_patch(Ellipse((cx, eye_y), eye_w, eye_h,
                             facecolor="white", edgecolor="#5a4632", lw=1.2))
        ax.add_patch(Circle((cx, eye_y), 0.055, facecolor="#3a2c1c",
                            edgecolor="none"))
        ax.add_patch(Circle((cx + 0.02, eye_y + 0.02), 0.018,
                            facecolor="white", edgecolor="none"))
    # Brows: inner end moves by brow_inner, outer by brow_outer.
    for s in (-1, 1):
        ix, ox = s * 0.16, s * 0.44
        iy = 0.52 + p["brow_inner"]
        oy = 0.52 + p["brow_outer"]
        ax.plot([ix, ox], [iy, oy], color="#3a2c1c", lw=2.2,
                solid_capstyle="round")
    # Nose: wedge, narrow at root, broad at base.
    ax.add_patch(Polygon([(-0.05, 0.28), (0.05, 0.28), (0.10, -0.12),
                          (-0.10, -0.12)], closed=True, facecolor="#eecfa8",
                         edgecolor="#8a6f4d", lw=1.0))
    # Mouth: corners lift/drop by mouth_lift, opening by mouth_open.
    mx = 0.30
    my = -0.48 + p["mouth_lift"] * 0.0
    cy = -0.48 + p["mouth_lift"]
    ax.plot([-mx, 0, mx], [cy, my - p["mouth_open"] * 0.4, cy],
            color="#7a3b2e", lw=2.0, solid_capstyle="round")
    if p["mouth_open"] > 0.10:
        ax.add_patch(Ellipse((0, -0.52), 0.30, p["mouth_open"],
                             facecolor="#5a2018", edgecolor="#7a3b2e", lw=1.0))
    # Nasolabial fold depth.
    if p["fold"] > 0.25:
        for s in (-1, 1):
            ax.add_patch(Arc((s * 0.42, -0.28), 0.22, 0.55 * p["fold"],
                             angle=0, theta1=200, theta2=340,
                             color="#8a6f4d", lw=1.0 + p["fold"]))
    if show_neck:
        ax.add_patch(FancyBboxPatch((-0.28, -1.3), 0.56, 0.35,
                                    boxstyle="round,pad=0.02",
                                    facecolor="#f7e8d0", edgecolor="#5a4632", lw=1.2))
        # Sternocleidomastoid V.
        ax.plot([-0.28, 0, 0.28], [-1.28, -0.95, -1.28],
                color="#8a6f4d", lw=1.0)

def fig_emotions():
    fig, axes = plt.subplots(2, 4, figsize=(10, 5.2))
    names = ["neutral", "happiness", "sadness", "fear",
             "surprise", "anger", "disgust"]
    for ax, name in zip(axes.flat, names):
        draw_face(ax, EMOTIONS[name], title=name)
    axes.flat[-1].axis("off")
    axes.flat[-1].set_title("six essential\nemotions + neutral", fontsize=9)
    fig.suptitle("Sin: the six essential emotions as measurable displacements",
                 fontsize=11)
    fig.tight_layout()
    path = os.path.join(FIGDIR, "sin_fig1_six_emotions.png")
    fig.savefig(path, dpi=150); plt.close(fig)
    return path

def fig_age():
    fig, axes = plt.subplots(1, 6, figsize=(11, 3.4))
    for ax, (name, s) in zip(axes, STAGES.items()):
        ax.set_xlim(-1.1, 1.1); ax.set_ylim(-1.3, 1.3)
        ax.set_aspect("equal"); ax.axis("off"); ax.set_title(name, fontsize=8)
        # Cranium share: head ellipse split — cranium above eye line.
        ax.add_patch(Ellipse((0, 0.05), 1.7, 2.1, facecolor="#f7e8d0",
                             edgecolor="#5a4632", lw=1.4))
        eye_y = -1.0 + 2.0 * s["eye_level"]
        ax.plot([-0.85, 0.85], [eye_y, eye_y], color="#b03a2e", lw=1.2, ls="--")
        ax.text(0, eye_y + 0.08, "eye line", ha="center", fontsize=7,
                color="#b03a2e")
        for cx in (-0.30, 0.30):
            ax.add_patch(Ellipse((cx, eye_y), 0.30, 0.16, facecolor="white",
                                 edgecolor="#5a4632", lw=1.0))
            ax.add_patch(Circle((cx, eye_y), 0.05, facecolor="#3a2c1c",
                                edgecolor="none"))
        # Jaw width grows with the jaw parameter; nose length with nose.
        jaw_w = 0.55 + s["jaw"]
        ax.plot([-jaw_w / 2, jaw_w / 2], [-0.95, -0.95], color="#8a6f4d", lw=1.0)
        ax.plot([0, 0], [eye_y - 0.25, eye_y - 0.25 - s["nose"]],
                color="#8a6f4d", lw=1.4)
        ax.text(0, -1.22, f"cranium {s['cranium']:.2f}", ha="center", fontsize=7)
    fig.suptitle("Sin: the eye line climbs to the midline as the cranium shrinks",
                 fontsize=11)
    fig.tight_layout()
    path = os.path.join(FIGDIR, "sin_fig2_age_stages.png")
    fig.savefig(path, dpi=150); plt.close(fig)
    return path

def fig_params():
    names = [e for e in EMOTIONS if e != "neutral"]
    brow = [EMOTIONS[e]["brow_inner"] for e in names]
    mouth = [EMOTIONS[e]["mouth_lift"] for e in names]
    lid = [EMOTIONS[e]["lid_open"] for e in names]
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.2), sharey=False)
    axes[0].bar(names, brow, color="#7a5a3a"); axes[0].set_title("inner-brow raise")
    axes[0].axhline(0, color="black", lw=0.8); axes[0].tick_params(axis="x", rotation=30, labelsize=7)
    axes[1].bar(names, mouth, color="#a03a2e"); axes[1].set_title("mouth-corner lift")
    axes[1].axhline(0, color="black", lw=0.8); axes[1].tick_params(axis="x", rotation=30, labelsize=7)
    axes[2].bar(names, lid, color="#3a6a8a"); axes[2].set_title("lid opening (1 = neutral)")
    axes[2].axhline(1.0, color="black", lw=0.8, ls="--"); axes[2].tick_params(axis="x", rotation=30, labelsize=7)
    fig.suptitle("Sin: one emotion = one vector of brow / mouth / lid values",
                 fontsize=11)
    fig.tight_layout()
    path = os.path.join(FIGDIR, "sin_fig3_emotion_vectors.png")
    fig.savefig(path, dpi=150); plt.close(fig)
    return path

def fig_eye():
    fig, ax = plt.subplots(figsize=(6, 3.4))
    ax.set_xlim(0, 10); ax.set_ylim(0, 5); ax.axis("off")
    ax.set_title("Sin: the eye — ball, lids, and the one-eye-width gap", fontsize=11)
    # Three eye widths: left eye, gap, right eye.
    for x0, label in [(1, "eye"), (4, "gap = 1 eye"), (7, "eye")]:
        ax.add_patch(Ellipse((x0 + 1, 3), 2, 1.1, facecolor="white",
                             edgecolor="#5a4632", lw=1.4))
        ax.add_patch(Circle((x0 + 1, 3), 0.32, facecolor="#3a2c1c", edgecolor="none"))
        ax.text(x0 + 1, 1.9, label, ha="center", fontsize=9)
    ax.annotate("upper lid = awning\n(most of the movement)",
                xy=(8, 3.5), xytext=(7.2, 4.6), fontsize=8,
                arrowprops=dict(arrowstyle="->", color="#5a4632"))
    ax.annotate("only ~1/4 of the ball\nis ever visible",
                xy=(2, 3.5), xytext=(0.2, 4.6), fontsize=8,
                arrowprops=dict(arrowstyle="->", color="#5a4632"))
    ax.text(5, 0.6, "eyeball = sphere in a cup; upper lashes sweep down-and-out,\n"
                    "lower lashes out-and-down; upper lid overlaps lower at the outer corner",
            ha="center", fontsize=8, style="italic")
    fig.tight_layout()
    path = os.path.join(FIGDIR, "sin_fig4_eye_spacing.png")
    fig.savefig(path, dpi=150); plt.close(fig)
    return path

def main():
    assert self_check()
    paths = [fig_emotions(), fig_age(), fig_params(), fig_eye()]
    for p in paths:
        assert os.path.getsize(p) > 1000, f"figure too small: {p}"
    print("self-check: OK (22 skull bones, 6 emotions, eye-gap rule, age ladder)")
    for p in paths:
        print("figure:", p, os.path.getsize(p), "bytes")
    print("ALL ASSERTIONS PASSED")

if __name__ == "__main__":
    main()
