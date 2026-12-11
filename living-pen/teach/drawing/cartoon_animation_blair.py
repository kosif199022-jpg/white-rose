#!/usr/bin/env python3
"""Demo for the Preston Blair 'Cartoon Animation' lesson.

Rebuilds four Blair principles as code-drawn figures (own drawings,
no copied artwork):
  1. Egg-head construction with perspective guidelines (3 tilts).
  2. Squash & stretch: bouncing ball along a path of action.
  3. Two-legged walk cycle: contact / passing / recoil key poses.
  4. Line of action: S-curve rhythm line with a figure built on it.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import Ellipse, Circle, FancyArrowPatch
import numpy as np

# Arabic shaping for matplotlib: plain matplotlib does not join Arabic
# letters or order RTL runs, so unshaped labels render disconnected and
# reversed (QA8 defect). Reshape + bidi each Arabic string with ar(),
# and use an Arabic-capable font when one is installed.
import arabic_reshaper
from bidi.algorithm import get_display
from matplotlib import font_manager


def ar(text):
    """Return `text` shaped for matplotlib (presentation forms + RTL order)."""
    return get_display(arabic_reshaper.reshape(text))


_AR_FONT = ("Noto Sans Arabic" if any(
    f.name == "Noto Sans Arabic"
    for f in font_manager.fontManager.ttflist) else "DejaVu Sans")
# List form: matplotlib falls back per glyph to DejaVu Sans for the Latin
# letters, digits and punctuation inside mixed Arabic strings (Noto Sans
# Arabic alone lacks 'S', '/', '—', '=' ...). DejaVu Sans alone would also
# cover the Arabic presentation forms, but Noto renders Arabic better.
plt.rcParams["font.family"] = (
    [_AR_FONT, "DejaVu Sans"] if _AR_FONT != "DejaVu Sans" else "DejaVu Sans")

OUT = os.path.dirname(os.path.abspath(__file__))
FIGS = []


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=110, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    FIGS.append(path)
    print("saved:", name)


# ---------------------------------------------------------------- fig 1: egg head
def fig_egg_head():
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.6))
    titles = [ar("أمامي"), ar("مائل 3/4"), ar("منحنٍ لأسفل")]
    tilts = [0, 28, -18]
    for ax, title, tilt in zip(axes, titles, tilts):
        ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(title, fontsize=12)
        # egg: ellipse slightly wider at top
        egg = Ellipse((0, 0), 1.5, 1.9, angle=tilt, fill=False, lw=2, ec="#8b1a1a")
        ax.add_patch(egg)
        th = np.deg2rad(tilt)
        # centre guideline (vertical, rotated with tilt)
        dx, dy = np.sin(th), np.cos(th)
        ax.plot([-0.95 * dx, 0.95 * dx], [-0.95 * dy, 0.95 * dy],
                ls="--", lw=1, color="#2b6cb0")
        # eye guideline (horizontal, rotated with tilt)
        ex, ey = np.cos(th), -np.sin(th)
        ax.plot([-0.72 * ex, 0.72 * ex], [-0.72 * ey + 0.15, 0.72 * ey + 0.15],
                ls="--", lw=1, color="#2b6cb0")
        # eyes (fixed to cranium mass, above eye line)
        for s in (-1, 1):
            cx = 0.32 * s * ex + 0.15 * dx
            cy = 0.32 * s * ey + 0.15 * dy + 0.12
            ax.add_patch(Ellipse((cx, cy), 0.22, 0.30, angle=tilt,
                                 fc="white", ec="black", lw=1.2))
            ax.plot(cx, cy, "ko", ms=3)
        # nose below eye line, mouth flexible
        nx, ny = -0.10 * dx, -0.10 * dy
        ax.plot([nx], [ny - 0.15], "ko", ms=4)
        t = np.linspace(0, np.pi, 40)
        ax.plot(0.28 * np.cos(t) - 0.05 * dx, -0.55 + 0.10 * np.sin(t),
                color="black", lw=1.5)
        ax.set_xlim(-1.1, 1.1); ax.set_ylim(-1.25, 1.25)
    fig.suptitle(ar("بناء الرأس من البيضة: خطا المنتصف والعينين يحددان الميل"), fontsize=13)
    save(fig, "blair_fig1_egg_head.png")


# ------------------------------------------------- fig 2: squash & stretch ball
def fig_bounce():
    fig, ax = plt.subplots(figsize=(10, 3.6))
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar("الكرة النطاطة: تمدد في الهواء، انكماش عند الارتطام، على مسار قوسي"), fontsize=13)
    # path of action (parabola)
    xs = np.linspace(0.3, 9.7, 200)
    ys = 2.6 - 0.55 * (xs - 5.0) ** 2 / 5.0
    ys = np.maximum(ys, 0.35)
    ax.plot(xs, ys, ls=":", color="#888888", lw=1.5)
    # frames: (x, y, width, height) — stretch in air, squash on ground
    frames = [
        (0.5, 0.55, 0.62, 0.42), (1.8, 1.55, 0.48, 0.62),
        (3.1, 2.15, 0.46, 0.66), (4.4, 2.45, 0.46, 0.66),
        (5.7, 2.15, 0.46, 0.66), (7.0, 1.55, 0.48, 0.62),
        (8.3, 0.55, 0.62, 0.42), (9.5, 1.30, 0.48, 0.62),
    ]
    for i, (x, y, w, h) in enumerate(frames, 1):
        ax.add_patch(Ellipse((x, y), w, h, fc="#c0392b", ec="black", lw=1.2))
        ax.text(x, y, str(i), ha="center", va="center", color="white",
                fontsize=9, fontweight="bold")
    ax.plot([0, 10], [0.3, 0.3], color="black", lw=2)
    ax.set_xlim(0, 10); ax.set_ylim(0, 3.2)
    save(fig, "blair_fig2_squash_stretch.png")


# ------------------------------------------------------- fig 3: walk cycle
def draw_walker(ax, pose, title):
    """Simple rounded-figure walker; pose in {contact, passing, recoil}."""
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(title, fontsize=12)
    ax.plot([0, 2], [0, 0], color="black", lw=2)  # ground
    hip = (1.0, 1.55)
    head = (1.0, 2.45)
    ax.add_patch(Circle(head, 0.32, fc="#f6d8a8", ec="black", lw=1.4))
    # torso (pear)
    ax.add_patch(Ellipse(hip, 0.62, 0.85, fc="#2b6cb0", ec="black", lw=1.4))
    if pose == "contact":
        legs = [((1.0, 1.2), (0.45, 0.0)), ((1.0, 1.2), (1.55, 0.0))]
        arms = [((1.0, 1.9), (0.55, 1.35)), ((1.0, 1.9), (1.45, 1.35))]
    elif pose == "passing":
        legs = [((1.0, 1.2), (1.0, 0.0)), ((1.0, 1.2), (1.25, 0.55))]
        arms = [((1.0, 1.9), (0.75, 1.4)), ((1.0, 1.9), (1.25, 1.4))]
    else:  # recoil
        legs = [((1.0, 1.2), (1.35, 0.05)), ((1.0, 1.2), (0.75, 0.35))]
        arms = [((1.0, 1.9), (1.4, 1.55)), ((1.0, 1.9), (0.6, 1.55))]
    for (x1, y1), (x2, y2) in legs:
        ax.plot([x1, x2], [y1, y2], color="black", lw=3, solid_capstyle="round")
        ax.plot(x2, y2, "ko", ms=6)
    for (x1, y1), (x2, y2) in arms:
        ax.plot([x1, x2], [y1, y2], color="#8b1a1a", lw=2.5, solid_capstyle="round")
    ax.set_xlim(0, 2); ax.set_ylim(-0.15, 3.0)


def fig_walk():
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.6))
    for ax, pose, title in zip(axes,
                               ["contact", "passing", "recoil"],
                               [ar("1 — التماس"), ar("2 — العبور"), ar("3 — الارتداد")]):
        draw_walker(ax, pose, title)
    fig.suptitle(ar("دورة المشي ذات الرجلين: خطوتان = دورة كاملة"), fontsize=13)
    save(fig, "blair_fig3_walk_cycle.png")


# --------------------------------------------- fig 4: line of action / wave
def fig_line_of_action():
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
    # left: S-curve rhythm lines
    ax = axes[0]
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar("خطوط الإيقاع: منحنى S وخط الجمال"), fontsize=12)
    x = np.linspace(0, 1, 100)
    ax.plot(0.5 + 0.9 * np.sin(2 * np.pi * x), x * 3, color="#8b1a1a", lw=2.5)
    ax.plot(2.2 + 0.7 * x, 0.2 + 2.6 * x, color="#2b6cb0", lw=2)
    ax.plot([2.2, 2.9], [0.2, 2.8], color="#2b6cb0", lw=1, ls="--")
    t = np.linspace(0, 2 * np.pi, 120)
    ax.plot(4.0 + 0.55 * np.cos(t), 1.5 + 0.55 * np.sin(t), color="#2b6cb0", lw=2)
    ax.text(0.5, 3.2, "S", fontsize=14, ha="center")
    ax.text(2.55, 3.2, ar("مستقيم"), fontsize=12, ha="center")
    ax.text(4.0, 3.2, ar("دائرة"), fontsize=12, ha="center")
    ax.set_xlim(-0.6, 5.0); ax.set_ylim(0, 3.6)
    # right: figure built on an S line of action
    ax = axes[1]
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(ar("شخصية مبنية على خط الحركة S"), fontsize=12)
    xs = np.linspace(0, 1, 100)
    lx = 1.0 + 0.45 * np.sin(np.pi * xs * 1.2)
    ly = 0.3 + 2.6 * xs
    ax.plot(lx, ly, ls="--", color="#8b1a1a", lw=2, label=ar("خط الحركة"))
    ax.add_patch(Circle((lx[-1], ly[-1] + 0.12), 0.30, fc="#f6d8a8", ec="black", lw=1.4))
    ax.add_patch(Ellipse((lx[55], ly[55]), 0.55, 0.8, fc="#2b6cb0", ec="black", lw=1.4))
    ax.add_patch(Ellipse((lx[20], ly[20]), 0.45, 0.6, fc="#2b6cb0", ec="black", lw=1.4))
    ax.plot([lx[55], lx[55] - 0.55], [ly[55] + 0.2, ly[55] + 0.75],
            color="#8b1a1a", lw=2.5, solid_capstyle="round")
    ax.plot([lx[55], lx[55] + 0.6], [ly[55] + 0.2, ly[55] - 0.35],
            color="#8b1a1a", lw=2.5, solid_capstyle="round")
    ax.plot([lx[20], lx[20] - 0.45], [ly[20] - 0.2, 0.3],
            color="black", lw=3, solid_capstyle="round")
    ax.plot([lx[20], lx[20] + 0.5], [ly[20] - 0.2, 0.3],
            color="black", lw=3, solid_capstyle="round")
    ax.plot([0, 2.2], [0.28, 0.28], color="black", lw=2)
    ax.set_xlim(-0.2, 2.4); ax.set_ylim(0, 3.6)
    fig.suptitle(ar("خط الحركة أولًا، ثم الهيكل، ثم التفاصيل"), fontsize=13)
    save(fig, "blair_fig4_line_of_action.png")


def main():
    fig_egg_head()
    fig_bounce()
    fig_walk()
    fig_line_of_action()
    print("checks:")
    for path in FIGS:
        size = os.path.getsize(path)
        assert size > 1000, f"figure too small: {path}"
        print(f"  OK {os.path.basename(path)} {size} bytes")
    print(f"figures: {len(FIGS)}  exit 0")


if __name__ == "__main__":
    main()
