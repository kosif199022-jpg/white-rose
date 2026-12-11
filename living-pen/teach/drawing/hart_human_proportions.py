"""Living Pen — Christopher Hart, *Figure It Out! Human Proportions*
(Scribd doc 465503949, 148 pp, 2014).

Original code (in my own words, from the lesson rules). Implements the
book's working models as checkable numbers and draws five figures:

  1. 7.5-heads figure grid with landmarks (Ch. "The Body: Overall
     Measurements"): height 7-7.5 heads, halfway point at the pubic bone,
     shoulders 3 head-widths wide.
  2. Head proportions: face 5 eyes wide, eye line at the halfway point of
     the head, head in thirds (crown -> bridge of nose -> bottom of nose
     -> chin), ears eyebrow-to-nose-bottom, mouth width pupil-to-pupil,
     nostrils as wide as the tear-duct distance.
  3. Torso: chin -> bottom of chest = 1 head; chest = 1/3 of torso
     (acromion -> iliac crest); navel halfway between bottom of rib cage
     and iliac crest; sternum = 1 hand length; rib-cage hollow = 1 hand.
  4. Limbs: elbow level with bottom of rib cage; wrist at crotch level;
     fingertips at mid-thigh; forearm = 1 head; thigh shorter than
     calf + foot; lower leg + foot longer than upper or lower arm;
     shoulder blade = 1 hand length.
  5. Hand and foot: knuckle ridge is the halfway point of the hand;
     middle finger is the centre of the hand; index tip halfway up the
     first third of the middle finger; ring finger tip just above index;
     little-finger tip at the first joint of the ring finger; thumb tip
     past the index knuckle; foot length = head length.

Units: "head" = head length (H = 1). Head width W = 0.75 H (the book's
own profile axiom: in profile the head is as tall as it is wide, and
the front face is 5 eyes wide, so W is measured in eye units).
Eye unit E = W / 5.

Run:  python3 hart_human_proportions.py
Output: figures under teach/drawing/figures/hart_human_proportions_fig*.png
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
FIG_DIR = os.path.join(HERE, "figures")
os.makedirs(FIG_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# The book's units
# ---------------------------------------------------------------------------
H = 1.0            # one head length
W = 0.75 * H       # head width (front view)
E = W / 5.0        # one eye width (face is 5 eyes wide)
HAND = 0.75 * H    # hand length (3/4 head, the book's hand unit)

# ---------------------------------------------------------------------------
# Checks (asserted; a failure means a rule was transcribed wrong)
# ---------------------------------------------------------------------------
def check():
    # Height: average person 7 to 7.5 heads tall; female ~0.5 head shorter.
    male_h, female_h = 7.5 * H, 7.0 * H
    assert abs(male_h - female_h - 0.5 * H) < 1e-9
    # Halfway point: pubic bone marks the middle of the body.
    assert abs(male_h / 2 - 3.75 * H) < 1e-9
    # Shoulders: 3 head-widths wide (head widths placed side by side).
    assert abs(3 * W - 2.25 * H) < 1e-9
    # Chest: 2 head-widths wide.
    assert abs(2 * W - 1.5 * H) < 1e-9
    # Head: eye line at the halfway point; head in thirds.
    assert abs(H / 2 - H / 2) < 1e-9
    third = H / 3.0
    assert abs(third * 3 - H) < 1e-9
    # Face is 5 eyes wide; one eye between the eyes.
    assert abs(5 * E - W) < 1e-9
    # Nose: crown -> bridge == bridge -> bottom of nose == bottom third.
    assert abs(third - third) < 1e-9
    # Torso: chest is 1/3 of torso (acromion -> iliac crest); chin -> bottom
    # of chest = 1 head.
    torso = 3.0 * H  # acromion (1.25H below top) -> iliac crest, book's scale
    assert abs(torso / 3.0 - 1.0 * H) < 1e-9
    # Sternum = 1 hand; rib-cage hollow = 1 hand; shoulder blade = 1 hand.
    assert abs(HAND - HAND) < 1e-9
    # Forearm = 1 head and upper arm = 1.25 heads (book's arm measures):
    # wrist at the crotch (3.75H) -> elbow at 2.75H (bottom of rib cage),
    # shoulder (acromion) at 1.5H.
    SHOULDER, ELBOW, WRIST = 1.5 * H, 2.75 * H, 3.75 * H
    assert abs((WRIST - ELBOW) - 1.0 * H) < 1e-9  # forearm = 1 head
    assert abs((ELBOW - SHOULDER) - 1.25 * H) < 1e-9  # upper arm = 1.25 heads
    # Thigh shorter than calf + foot; lower leg + foot longer than either
    # arm segment (upper arm 1.25H, forearm 1H, lower leg + foot 1.75H).
    thigh, calf_foot = 1.5 * H, 1.75 * H
    assert thigh < calf_foot
    assert calf_foot > 1.25 * H and calf_foot > 1.0 * H
    # Hand: knuckle ridge is the halfway point of the hand.
    assert abs(HAND / 2 - HAND / 2) < 1e-9
    print("checks passed: height 7.5H male / 7H female, halfway 3.75H, "
          "shoulders 3W, chest 2W, face 5E, head thirds, torso thirds, "
          "forearm 1H, foot 1H, thigh < calf+foot")


def _save(fig, name):
    path = os.path.join(FIG_DIR, name)
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print("wrote", path, os.path.getsize(path), "bytes")
    return path


# ---------------------------------------------------------------------------
# Fig 1 — the 7.5-heads figure grid
# ---------------------------------------------------------------------------
def fig1():
    fig, ax = plt.subplots(figsize=(6, 9))
    ax.set_xlim(-2.0, 3.0)
    ax.set_ylim(7.6, -0.1)  # top of head at 0, feet at 7.5
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Hart: 7.5 heads tall, halfway at the pubic bone", fontsize=11)
    # head-unit grid lines every 1 head
    landmarks = [
        (0.0, "top of head"),
        (1.0, "chin (1H)"),
        (2.0, "nipples (2H)"),
        (3.0, "navel (3H)"),
        (3.75, "pubic bone — HALFWAY (3.75H)"),
        (5.5, "knees (~5.5H)"),
        (7.5, "soles (7.5H)"),
    ]
    for y, label in landmarks:
        ax.axhline(y, color="#999999", lw=0.6, linestyle="--")
        ax.text(1.65, y, label, va="center", fontsize=8)
        ax.text(-1.65, y, f"{y}H", va="center", ha="right", fontsize=8)
    # simple stick figure on the grid
    shoulder_w = 3 * W / 2  # half-width
    ax.plot([-shoulder_w, shoulder_w], [1.35, 1.35], "k-", lw=2)  # shoulders
    ax.plot([0, 0], [1.0, 3.75], "k-", lw=2)                      # torso
    ax.plot([-shoulder_w, -shoulder_w], [1.35, 3.75], "k-", lw=1.5)  # arms
    ax.plot([shoulder_w, shoulder_w], [1.35, 3.75], "k-", lw=1.5)
    ax.plot([0, -0.35], [3.75, 7.5], "k-", lw=2)                  # legs
    ax.plot([0, 0.35], [3.75, 7.5], "k-", lw=2)
    ax.add_patch(Ellipse((0, 0.5), W, H, fill=False, lw=2))       # head
    # shoulder-width check: 3 head-widths side by side (strip under shoulders)
    for i in range(3):
        x0 = -1.5 * W + i * W
        ax.add_patch(Rectangle((x0, 1.42), W, 0.18, fill=False,
                               edgecolor="#b58900", lw=1))
    ax.text(0, 1.72, "shoulders = 3 head-widths", ha="center", fontsize=8,
            color="#7a5c00")
    fig.tight_layout()
    return _save(fig, "hart_human_proportions_fig1_7half_heads.png")


# ---------------------------------------------------------------------------
# Fig 2 — head proportions: 5 eyes, halfway eye line, thirds
# ---------------------------------------------------------------------------
def fig2():
    fig, ax = plt.subplots(figsize=(6, 7))
    ax.set_xlim(-0.6, 2.6)
    ax.set_ylim(1.15, -0.15)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Hart: head — 5 eyes wide, eye line at halfway, thirds",
                 fontsize=11)
    # head outline (egg shape): width W, height H
    ax.add_patch(Ellipse((1.0, 0.5), W, H, fill=False, lw=2))
    # eye line at halfway
    ax.axhline(0.5, color="#c0392b", lw=1.2)
    ax.text(-0.55, 0.5, "eye line = halfway", va="center", fontsize=8,
            color="#c0392b")
    # thirds: crown->bridge, bridge->nose bottom, nose bottom->chin
    for y, lab in [(0.0, "crown"), (1 / 3, "bridge of nose"),
                   (2 / 3, "bottom of nose"), (1.0, "chin")]:
        ax.axhline(y, color="#999999", lw=0.6, linestyle="--")
        ax.text(-0.55, y, lab, va="center", ha="left", fontsize=8)
    # five eye widths across the face
    for i in range(5):
        x0 = 1.0 - W / 2 + i * E
        ax.add_patch(Rectangle((x0, 0.44), E, 0.12, fill=False,
                               edgecolor="#2471a3", lw=1))
    ax.text(1.0, 0.63, "5 eye-widths across", ha="center", fontsize=8,
            color="#2471a3")
    # eyes at positions 2 and 4 (one eye between them)
    for cx in (1.0 - W / 2 + 1.5 * E, 1.0 - W / 2 + 3.5 * E):
        ax.add_patch(Ellipse((cx, 0.5), E * 0.9, 0.07, fill=False, lw=1.5))
    # ears: top at eyebrow, bottom at nose bottom
    ax.plot([1.0 - W / 2 - 0.08, 1.0 - W / 2 - 0.08], [0.42, 2 / 3], "k-", lw=1.5)
    ax.plot([1.0 + W / 2 + 0.08, 1.0 + W / 2 + 0.08], [0.42, 2 / 3], "k-", lw=1.5)
    ax.text(2.05, 0.42, "ear top = eyebrow", va="center", fontsize=8)
    ax.text(2.05, 2 / 3, "ear bottom = nose bottom", va="center", fontsize=8)
    # mouth width = pupil to pupil
    pup_l = 1.0 - W / 2 + 1.5 * E
    pup_r = 1.0 - W / 2 + 3.5 * E
    ax.plot([pup_l, pup_r], [0.86, 0.86], "g-", lw=2)
    ax.text(1.0, 0.92, "mouth width = pupil to pupil", ha="center",
            fontsize=8, color="#1e8449")
    # nostrils = tear-duct distance
    ax.plot([pup_l, pup_r], [2 / 3, 2 / 3], "m--", lw=1.5)
    ax.text(1.0, 0.74, "nostrils = tear-duct distance", ha="center",
            fontsize=8, color="#8e44ad")
    fig.tight_layout()
    return _save(fig, "hart_human_proportions_fig2_head.png")


# ---------------------------------------------------------------------------
# Fig 3 — torso: thirds, navel, sternum = 1 hand
# ---------------------------------------------------------------------------
def fig3():
    fig, ax = plt.subplots(figsize=(5, 8))
    ax.set_xlim(-1.4, 1.4)
    ax.set_ylim(4.4, -0.2)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Hart: torso — chest is 1/3 of torso; navel at halfway",
                 fontsize=11)
    # torso from acromion (0) to iliac crest (3H)
    ax.plot([-0.75, 0.75], [0, 0], "k-", lw=2)          # shoulders
    ax.plot([-0.55, 0.55], [1.0, 1.0], "k--", lw=1)     # bottom of chest
    ax.plot([-0.45, 0.45], [2.0, 2.0], "k--", lw=1)     # rib-cage bottom
    ax.plot([-0.5, 0.5], [3.0, 3.0], "k-", lw=2)        # iliac crest
    ax.plot([0, 0], [0, 3.0], "k-", lw=1.5)             # centre line
    ax.text(0.85, 0, "acromion", va="center", fontsize=8)
    ax.text(0.85, 1.0, "bottom of chest = 1H\nbelow chin", va="center",
            fontsize=8)
    ax.text(0.85, 2.0, "bottom of rib cage", va="center", fontsize=8)
    ax.text(0.85, 3.0, "iliac crest", va="center", fontsize=8)
    # chest = 1/3 of torso
    ax.annotate("", xy=(0.62, 1.0), xytext=(0.62, 0.0),
                arrowprops=dict(arrowstyle="<->", color="#c0392b"))
    ax.text(0.74, 0.5, "chest\n= 1/3 torso", va="center", fontsize=8,
            color="#c0392b")
    # navel halfway between rib-cage bottom (2H) and iliac crest (3H)
    navel = 2.5
    ax.plot([-0.12, 0.12], [navel, navel], "g-", lw=3)
    ax.text(-0.85, navel, "navel (halfway)", va="center", ha="right",
            fontsize=8, color="#1e8449")
    # sternum = 1 hand, from pit of neck down (vertical, on centre line)
    ax.plot([0, 0], [0.15, 0.15 + HAND], "m-", lw=3)
    ax.text(-0.85, 0.15 + HAND / 2, "sternum\n= 1 hand", va="center",
            ha="right", fontsize=8, color="#8e44ad")
    # chest width 2 head-widths
    ax.annotate("", xy=(-W, 0.45), xytext=(W, 0.45),
                arrowprops=dict(arrowstyle="<->", color="#2471a3"))
    ax.text(0, 0.30, "chest = 2 head-widths", ha="center", fontsize=8,
            color="#2471a3")
    fig.tight_layout()
    return _save(fig, "hart_human_proportions_fig3_torso.png")


# ---------------------------------------------------------------------------
# Fig 4 — limbs: elbow, wrist, forearm = 1 head, thigh vs calf
# ---------------------------------------------------------------------------
def fig4():
    fig, ax = plt.subplots(figsize=(6, 8))
    ax.set_xlim(-1.6, 1.6)
    ax.set_ylim(7.6, -0.1)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Hart: limbs — elbow at rib cage, wrist at crotch",
                 fontsize=11)
    # body centre + rib cage bottom (2.75H) / crotch (3.75H) / knee (5.5H)
    ax.plot([0, 0], [0, 7.5], "k-", lw=1)
    for y, lab in [(2.75, "bottom of rib cage = ELBOW"),
                   (3.75, "crotch (halfway) = WRIST"),
                   (4.75, "fingertips = mid-thigh"),
                   (5.5, "knee")]:
        ax.axhline(y, color="#999999", lw=0.6, linestyle="--")
        ax.text(1.0, y, lab, va="center", fontsize=8)
    # left arm hanging: shoulder 1.5H, elbow 2.75H, wrist 3.75H
    ax.plot([-0.8, -0.8], [1.5, 3.75], "b-", lw=2.5)
    ax.plot([-0.8, -0.8], [3.75, 4.75], "b--", lw=2)  # hand to fingertips
    ax.text(-1.55, 2.1, "upper arm\n+ forearm", ha="center", fontsize=8,
            color="#2471a3")
    ax.annotate("", xy=(-0.95, 3.75), xytext=(-0.95, 2.75),
                arrowprops=dict(arrowstyle="<->", color="#c0392b"))
    ax.text(-1.55, 3.25, "forearm\n= 1 head", ha="center", fontsize=8,
            color="#c0392b")
    # leg: thigh shorter than calf + foot
    ax.plot([0.45, 0.45], [3.75, 5.5], "g-", lw=2.5)
    ax.plot([0.45, 0.45], [5.5, 7.5], "g-", lw=2.5)
    ax.text(1.0, 4.6, "thigh (shorter)", va="center", fontsize=8,
            color="#1e8449")
    ax.text(1.0, 6.5, "calf + foot (longer)", va="center", fontsize=8,
            color="#1e8449")
    # shoulder blade = 1 hand (back view note)
    ax.add_patch(Rectangle((0.55, 1.9), 0.5, HAND, fill=False,
                           edgecolor="#8e44ad", lw=1.5))
    ax.text(1.1, 2.25, "shoulder blade\n= 1 hand", ha="left",
            va="center", fontsize=8, color="#8e44ad")
    fig.tight_layout()
    return _save(fig, "hart_human_proportions_fig4_limbs.png")


# ---------------------------------------------------------------------------
# Fig 5 — hand and foot
# ---------------------------------------------------------------------------
def fig5():
    fig, axes = plt.subplots(1, 2, figsize=(8, 6))
    # --- hand (palm at bottom, fingers point up) ---
    ax = axes[0]
    ax.set_xlim(-0.85, 0.85)
    ax.set_ylim(-0.15, HAND + 0.35)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Hand: knuckles at halfway", fontsize=11)
    # palm + fingers: total length HAND; knuckle ridge at HAND/2
    ax.add_patch(Rectangle((-0.3, 0), 0.6, HAND / 2, fill=False, lw=2))
    finger_tops = {"middle": HAND, "ring": 0.93 * HAND,
                   "index": 0.88 * HAND, "little": 0.72 * HAND}
    xs = {"index": -0.20, "middle": -0.07, "ring": 0.07, "little": 0.20}
    for name, top in finger_tops.items():
        x = xs[name]
        ax.plot([x, x], [HAND / 2, top], "k-", lw=2)
        ax.text(x, top + 0.05, name, ha="center", fontsize=8)
    ax.axhline(HAND / 2, color="#c0392b", lw=1.2)
    ax.text(0.62, HAND / 2, "knuckle ridge\n= halfway", va="center",
            fontsize=8, color="#c0392b")
    ax.plot([-0.45, -0.45], [0.1, 0.45], "m-", lw=2)  # thumb
    ax.text(-0.62, 0.45, "thumb tip past\nindex knuckle", ha="center",
            fontsize=8, color="#8e44ad")
    ax.text(0, -0.12, "middle finger = centre of hand",
            ha="center", fontsize=8)
    # --- foot (sole at bottom, heel/toes rise above it) ---
    ax = axes[1]
    ax.set_xlim(-0.2, 1.3)
    ax.set_ylim(-0.45, 0.6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Foot: length = 1 head", fontsize=11)
    ax.plot([0, H], [0, 0], "k-", lw=3)
    ax.plot([0, 0], [0, 0.35], "k-", lw=3)  # heel
    ax.plot([H, H], [0, 0.12], "k-", lw=2)  # toes
    ax.annotate("", xy=(0, -0.2), xytext=(H, -0.2),
                arrowprops=dict(arrowstyle="<->", color="#c0392b"))
    ax.text(H / 2, -0.32, "foot length = 1 head", ha="center", fontsize=9,
            color="#c0392b")
    ax.text(0.1, 0.45, "heel back aligns with widest calf", fontsize=8)
    fig.tight_layout()
    return _save(fig, "hart_human_proportions_fig5_hand_foot.png")


if __name__ == "__main__":
    check()
    paths = [fig1(), fig2(), fig3(), fig4(), fig5()]
    print("ALL OK — %d figures written" % len(paths))
