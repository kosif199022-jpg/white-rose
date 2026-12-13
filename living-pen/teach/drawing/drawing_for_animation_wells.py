# -*- coding: utf-8 -*-
"""
Drawing for Animation — Wells, Quinn & Mills (lesson demo).
Applies the book's rules as executable drawings:
  fig1: 8-pose walk cycle (Quinn order 1-5-3-7-2-4-6-8) with line of action
        and centre line  [Rules 21, 22, 23, 24, 25]
  fig2: squash & stretch + anticipation in a bouncing ball
        [Rules 18, 20, 39]
  fig3: weight & speed — heavy vs light character stride timing
        [Rules 20, 39]
  fig4: storyboard / animatic timing chart — 6 panels with durations
        [Rule 35]
  fig5: narrative colour code in the manner of Marin (brown desert /
        blue steel water / red hope) evolving across story beats
        [Ch.4, Marin case study]
Run: python3 drawing_for_animation_wells.py
Outputs: animation_drawing_fig1_walk_cycle.png ... fig5_colour_code.png
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import Ellipse, FancyArrowPatch
import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = "DejaVu Sans"


def stick(ax, x, y, s, pose, color="#222222", lw=2.0):
    """Draw a simple stick figure at (x, y) with scale s.
    pose: dict with head (hx, hy), hips, knees, feet, hands offsets."""
    # bean body: curved spine from hips to shoulders
    hx, hy = pose["head"]
    ax.plot([x + pose["hip"][0], x + pose["sh"][0]],
            [y + pose["hip"][1], y + pose["sh"][1]],
            color=color, lw=lw, solid_capstyle="round")
    # head
    ax.add_patch(plt.Circle((x + hx, y + hy), 0.16 * s, fill=False,
                            edgecolor=color, lw=lw))
    # legs
    for (jx, jy), (fx, fy) in pose["legs"]:
        ax.plot([x + pose["hip"][0], x + jx], [y + pose["hip"][1], y + jy],
                color=color, lw=lw, solid_capstyle="round")
        ax.plot([x + jx, x + fx], [y + jy, y + fy],
                color=color, lw=lw, solid_capstyle="round")
    # arms
    for (ex, ey), (axx, axy) in pose["arms"]:
        ax.plot([x + pose["sh"][0], x + ex], [y + pose["sh"][1], y + ey],
                color=color, lw=lw * 0.85, solid_capstyle="round")
        ax.plot([x + ex, x + axx], [y + ey, y + axy],
                color=color, lw=lw * 0.85, solid_capstyle="round")
    return ax


def fig1_walk_cycle():
    """Eight key poses of a walk cycle in Quinn's build order."""
    fig, ax = plt.subplots(figsize=(12, 4.2))
    ax.set_xlim(-0.5, 8.5)
    ax.set_ylim(0, 3.4)
    ax.axis("off")
    ax.set_title("Walk cycle — 8 keys, build order 1-5-3-7-2-4-6-8  (Quinn)",
                 fontsize=13, pad=10)
    order = [1, 5, 3, 7, 2, 4, 6, 8]
    # contact / passing / contact-opposite / passing-opposite geometry
    poses = {
        1: {"head": (0.05, 2.55), "hip": (0, 1.35), "sh": (0.08, 2.15),
            "legs": [((-0.15, 0.75), (-0.55, 0.0)), ((0.12, 0.75), (0.55, 0.0))],
            "arms": [((-0.05, 1.95), (-0.45, 1.45)), ((0.18, 1.95), (0.55, 1.5))]},
        2: {"head": (0.02, 2.6), "hip": (0, 1.45), "sh": (0.05, 2.2),
            "legs": [((-0.1, 0.8), (-0.45, 0.25)), ((0.1, 0.8), (0.35, 0.0))],
            "arms": [((-0.05, 2.0), (-0.35, 1.6)), ((0.15, 2.0), (0.45, 1.6))]},
        3: {"head": (0.0, 2.75), "hip": (0, 1.6), "sh": (0.0, 2.35),
            "legs": [((0.0, 0.85), (-0.3, 0.35)), ((0.0, 0.85), (0.35, 0.3))],
            "arms": [((0.0, 2.15), (-0.3, 1.75)), ((0.0, 2.15), (0.35, 1.75))]},
        4: {"head": (-0.02, 2.6), "hip": (0, 1.45), "sh": (-0.05, 2.2),
            "legs": [((0.1, 0.8), (0.45, 0.25)), ((-0.1, 0.8), (-0.35, 0.0))],
            "arms": [((0.05, 2.0), (0.35, 1.6)), ((-0.15, 2.0), (-0.45, 1.6))]},
        5: {"head": (-0.05, 2.55), "hip": (0, 1.35), "sh": (-0.08, 2.15),
            "legs": [((0.15, 0.75), (0.55, 0.0)), ((-0.12, 0.75), (-0.55, 0.0))],
            "arms": [((0.05, 1.95), (0.45, 1.45)), ((-0.18, 1.95), (-0.55, 1.5))]},
        6: {"head": (-0.02, 2.6), "hip": (0, 1.45), "sh": (-0.05, 2.2),
            "legs": [((0.1, 0.8), (0.45, 0.25)), ((-0.1, 0.8), (-0.35, 0.0))],
            "arms": [((0.05, 2.0), (0.35, 1.6)), ((-0.15, 2.0), (-0.45, 1.6))]},
        7: {"head": (0.0, 2.75), "hip": (0, 1.6), "sh": (0.0, 2.35),
            "legs": [((0.0, 0.85), (0.3, 0.35)), ((0.0, 0.85), (-0.35, 0.3))],
            "arms": [((0.0, 2.15), (0.3, 1.75)), ((0.0, 2.15), (-0.35, 1.75))]},
        8: {"head": (0.02, 2.6), "hip": (0, 1.45), "sh": (0.05, 2.2),
            "legs": [((-0.1, 0.8), (-0.45, 0.25)), ((0.1, 0.8), (0.35, 0.0))],
            "arms": [((-0.05, 2.0), (-0.35, 1.6)), ((0.15, 2.0), (0.45, 1.6))]},
    }
    for i, key in enumerate(order):
        x = i
        # ground + centre line
        ax.plot([x - 0.45, x + 0.45], [0, 0], color="#999999", lw=1)
        ax.plot([x, x], [0, 3.0], color="#c0392b", lw=0.8, ls=(0, (4, 3)))
        stick(ax, x, 0, 1.0, poses[key])
        # line of action (curved, bean body)
        xs = np.linspace(-0.15, 0.15, 20) + x
        ys = 1.35 + 0.85 * np.sin(np.linspace(0, np.pi, 20)) * 0.25 + \
            np.linspace(0, 0.8, 20)
        ax.plot(xs, ys, color="#2980b9", lw=1.2, ls="--", alpha=0.7)
        ax.text(x, -0.35, f"key {key}", ha="center", fontsize=10,
                fontweight="bold" if key in (1, 3, 5, 7) else "normal")
    ax.text(4.0, 3.2, "red dashed = centre line (balance)   blue dashed = line of action",
            ha="center", fontsize=9, color="#555555")
    path = os.path.join(OUT, "animation_drawing_fig1_walk_cycle.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig2_squash_anticipation():
    """Bouncing ball: anticipation crouch -> stretch -> squash on impact."""
    fig, axes = plt.subplots(1, 5, figsize=(12, 3.6))
    fig.suptitle("Squash & stretch + anticipation (Keane / Fernée timing)",
                 fontsize=13)
    stages = [
        ("anticipation\n(crouch back)", 0.62, 1.55, "#7f8c8d"),
        ("stretch\n(rising fast)", 0.45, 2.1, "#2980b9"),
        ("top\n(weightless)", 0.62, 1.55, "#27ae60"),
        ("stretch\n(falling fast)", 0.45, 2.1, "#2980b9"),
        ("squash\n(impact)", 1.05, 0.85, "#c0392b"),
    ]
    heights = [0.55, 1.5, 2.2, 1.5, 0.45]
    for ax, (label, w, h, color), hy in zip(axes, stages, heights):
        ax.set_xlim(-1.2, 1.2)
        ax.set_ylim(0, 4.2)  # QA51 fix: was 3.2 — ellipse tops reach 3.75
        # and motion arrows reach 4.1, so both were clipped/invisible
        ax.axis("off")
        ax.plot([-1.2, 1.2], [0, 0], color="#999999", lw=1.5)
        ax.add_patch(Ellipse((0, hy + h / 2), w, h, facecolor=color,
                             edgecolor="#222222", lw=1.5))
        # motion arc
        ax.annotate("", xy=(0.7, hy + h + 0.35), xytext=(0.7, hy + h + 0.05),
                    arrowprops=dict(arrowstyle="->", color="#555555"))
        ax.set_title(label, fontsize=10)
    path = os.path.join(OUT, "animation_drawing_fig2_squash_anticipation.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig3_weight_speed():
    """Heavy vs light: frames per step and stride length."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.0))
    fig.suptitle("Weight dictates speed (Rule 20)", fontsize=13)
    chars = ["heavy\ncharacter", "light\ncharacter"]
    frames_per_step = [14, 6]      # frames on twos at 24 fps
    stride = [0.9, 1.6]            # relative stride length
    bars1 = ax1.bar(chars, frames_per_step, color=["#7f4a2d", "#5dade2"],
                    edgecolor="#222222")
    ax1.set_ylabel("frames per step")
    ax1.set_title("slower = more frames per step")
    for b, v in zip(bars1, frames_per_step):
        ax1.text(b.get_x() + b.get_width() / 2, v + 0.4, str(v),
                 ha="center", fontsize=12, fontweight="bold")
    bars2 = ax2.bar(chars, stride, color=["#7f4a2d", "#5dade2"],
                    edgecolor="#222222")
    ax2.set_ylabel("relative stride length")
    ax2.set_title("heavier = shorter stride, lower body")
    for b, v in zip(bars2, stride):
        ax2.text(b.get_x() + b.get_width() / 2, v + 0.05, str(v),
                 ha="center", fontsize=12, fontweight="bold")
    ax1.set_ylim(0, 17)
    ax2.set_ylim(0, 2.0)
    path = os.path.join(OUT, "animation_drawing_fig3_weight_speed.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig4_storyboard_timing():
    """Storyboard panels + animatic timeline (6 shots)."""
    fig, (ax_top, ax_bot) = plt.subplots(
        2, 1, figsize=(12, 5.0), gridspec_kw={"height_ratios": [3, 1]})
    fig.suptitle("Storyboard -> animatic: 6 shots, timing is the test (Rule 35)",
                 fontsize=13)
    shots = [
        ("1. Inciting\nidea", 2.0, "#f4d03f"),
        ("2. Realisation", 3.5, "#a9dfbf"),
        ("3. Training\nmontage", 5.0, "#aed6f1"),
        ("4. Setback", 2.5, "#f5b7b1"),
        ("5. Climax", 4.0, "#d2b4de"),
        ("6. Resolution", 3.0, "#a3e4d7"),
    ]
    total = sum(d for _, d, _ in shots)
    x = 0.0
    for i, (label, dur, color) in enumerate(shots):
        ax_top.add_patch(patches.Rectangle((x, 0.15), dur, 0.7, facecolor=color,
                                           edgecolor="#222222", lw=1.5))
        ax_top.text(x + dur / 2, 0.5, label, ha="center", va="center",
                    fontsize=10, fontweight="bold")
        ax_top.text(x + dur / 2, 0.02, f"{dur:.1f}s", ha="center", fontsize=9)
        # timeline bar below
        ax_bot.add_patch(patches.Rectangle((x, 0.3), dur, 0.4, facecolor=color,
                                           edgecolor="#222222", lw=1.2))
        ax_bot.text(x + dur / 2, 0.5, f"shot {i+1}", ha="center", va="center",
                    fontsize=9)
        x += dur
    ax_top.set_xlim(0, total)
    ax_top.set_ylim(0, 1.0)
    ax_top.axis("off")
    ax_bot.set_xlim(0, total)
    ax_bot.set_ylim(0, 1.0)
    ax_bot.axis("off")
    ax_bot.text(total / 2, 0.05, f"total animatic length = {total:.1f}s  |  "
                "cut / reorder / delete panels here — it costs minutes, not weeks",
                ha="center", fontsize=10, color="#555555")
    path = os.path.join(OUT, "animation_drawing_fig4_storyboard_timing.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig5_colour_code():
    """Marin-style three-colour narrative code evolving across story beats."""
    fig, ax = plt.subplots(figsize=(11, 4.2))
    fig.suptitle("Narrative colour code (Marin): colour evolves with the story",
                 fontsize=13)
    beats = ["desert\n(lifeless)", "first drop\nof water", "the fish\nreturns",
             "rain\nbegins", "sea\nreturns", "hope\n(red) wins"]
    # proportions of brown / blue-steel / red at each beat
    brown = np.array([0.85, 0.70, 0.45, 0.25, 0.10, 0.05])
    blue = np.array([0.10, 0.20, 0.40, 0.60, 0.80, 0.75])
    red = np.array([0.05, 0.10, 0.15, 0.15, 0.10, 0.20])
    xs = np.arange(len(beats))
    ax.bar(xs, brown, color="#a67c52", edgecolor="#222222", label="bright brown = lifeless desert")
    ax.bar(xs, blue, bottom=brown, color="#5d7a8c", edgecolor="#222222",
           label="blue steel = underwater / life returns")
    ax.bar(xs, red, bottom=brown + blue, color="#c0392b", edgecolor="#222222",
           label="red = hope")
    ax.set_xticks(xs)
    ax.set_xticklabels(beats, fontsize=10)
    ax.set_ylabel("share of the frame")
    ax.set_ylim(0, 1.05)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=1,
              fontsize=10, frameon=False)
    ax.set_title("As the story moves from drought to water, brown yields to blue; red stays as hope",
                 fontsize=10, color="#555555")
    path = os.path.join(OUT, "animation_drawing_fig5_colour_code.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def main():
    paths = [
        fig1_walk_cycle(),
        fig2_squash_anticipation(),
        fig3_weight_speed(),
        fig4_storyboard_timing(),
        fig5_colour_code(),
    ]
    print("=== VERIFICATION: drawing_for_animation_wells.py ===")
    print("figures produced:", len(paths))
    for p in paths:
        size = os.path.getsize(p)
        print(f"  OK  {os.path.basename(p)}  {size} bytes")
        assert size > 5000, f"figure too small: {p}"
    print("walk cycle keys: 1-5-3-7-2-4-6-8 (8 poses)")
    print("squash/stretch stages: 5 (anticipation, stretch, top, stretch, squash)")
    print("weight/speed bars: heavy 14 frames/step vs light 6 frames/step")
    print("storyboard shots: 6, total 20.0s")
    print("colour-code beats: 6 (brown -> blue, red = hope)")
    print("EXIT: 0")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
