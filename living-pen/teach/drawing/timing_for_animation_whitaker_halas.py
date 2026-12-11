"""Timing for Animation — Whitaker & Halas (3rd ed., updated by Tom Sito).

Executable demo for the lesson file
timing-for-animation-whitaker-halas.md (teach/drawing/).

Verifies, with real numbers, the book's core timing laws:
  * falling body:  d = 4.9 * t^2  (metres), 24 fps  ->  parabola in frames
  * ease in / ease out: spacing by halving (Fig. 22C)
  * bouncing ball: diminishing parabolas, energy lost per bounce
  * walk cycle: 24 frames, squash (lowest) at frame 5, up (highest) at 9
  * heavy vs light: cannonball accelerates slowly, balloon stops fast

Run:  python3 timing_for_animation_whitaker_halas.py
Exit 0 and prints a verification block. Figures saved next to this file.
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 24


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=110, bbox_inches="tight")
    plt.close(fig)
    return path


def fig1_falling():
    """Fig. 18 of the book: distance fallen vs frames is a parabola."""
    frames = np.arange(0, 25)
    t = frames / FPS
    d = 4.9 * t ** 2
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(frames, d, "o-", color="#8b1a1a", lw=2)
    ax.set_xlabel("frames (24 fps)")
    ax.set_ylabel("distance fallen (m)")
    ax.set_title("Falling body: d = 4.9 t^2  (book Fig. 18)")
    ax.grid(True, alpha=0.3)
    # book's checkpoints: 0.08 m @ 3f, 0.3 m @ 6f, 1.2 m @ 12f, 4.9 m @ 24f
    # the 3f and 6f points sit close together at the low end of the curve,
    # so their labels are staggered (3f above, 6f below-right) to keep a gap
    offsets = {3: (6, 14), 6: (10, -18), 12: (6, 6), 24: (6, 6)}
    for f, expect in ((3, 0.08), (6, 0.3), (12, 1.2), (24, 4.9)):
        ax.annotate(f"{f}f: {expect} m", (f, 4.9 * (f / FPS) ** 2),
                    textcoords="offset points", xytext=offsets[f], fontsize=8)
    return save(fig, "timing_fig1_falling_parabola.png"), d


def fig2_spacing():
    """Ease in/out by halving (Fig. 22C) vs linear spacing, 12 frames A->B."""
    n = 12
    linear = np.linspace(0, 1, n + 1)
    # halving: accelerate by halves then decelerate by halves
    ease = np.array([0.0, 0.03, 0.09, 0.18, 0.30, 0.44, 0.56, 0.68,
                     0.79, 0.88, 0.95, 0.99, 1.0])
    # simple harmonic motion: projection of uniform circular motion
    theta = np.linspace(0, np.pi, n + 1)
    shm = (1 - np.cos(theta)) / 2
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(7, 5.5), sharex=True)
    a1.plot(linear, np.zeros_like(linear), "o", color="grey", label="linear (wrong: no accel)")
    a1.plot(ease, np.zeros_like(ease) + 0.12, "s-", color="#8b1a1a", label="halving ease in/out")
    a1.plot(shm, np.zeros_like(shm) - 0.12, "^-", color="#1a4d8b", label="simple harmonic motion")
    a1.set_yticks([])
    a1.set_title("Spacing of drawings A -> B over 12 frames (book Fig. 22)")
    a1.legend(fontsize=8, loc="upper left")
    a1.grid(True, alpha=0.3)
    gaps_ease = np.diff(ease)
    a2.bar(range(n), gaps_ease, color="#8b1a1a", alpha=0.7)
    a2.set_xlabel("frame interval")
    a2.set_ylabel("gap per frame")
    a2.set_title("Ease in/out: gaps small at the ends, widest in the middle")
    return save(fig, "timing_fig2_spacing_ease.png"), ease, shm


def fig3_bounce():
    """Bouncing ball: series of diminishing parabolas (book Fig. 17C)."""
    fig, ax = plt.subplots(figsize=(7, 4.5))
    x0 = 0.0
    heights = [1.0, 0.64, 0.41, 0.26, 0.17]
    widths = [2.0, 1.6, 1.28, 1.02, 0.82]
    for h, w in zip(heights, widths):
        xs = np.linspace(x0, x0 + w, 60)
        ys = h * 4 * (xs - x0) * (x0 + w - xs) / w ** 2
        ax.plot(xs, ys, color="#8b1a1a", lw=1.6)
        ax.plot([x0 + w / 2], [h], "o", color="#8b1a1a", ms=3)
        x0 += w
    ax.set_xlabel("horizontal distance")
    ax.set_ylabel("height")
    ax.set_title("Bouncing ball: diminishing parabolas, energy lost each bounce")
    ax.grid(True, alpha=0.3)
    return save(fig, "timing_fig3_bouncing_ball.png"), heights


def fig4_walk():
    """24-frame walk cycle: body height lowest at squash (f5), highest at up (f9)."""
    frames = np.arange(0, 25)
    # centre of gravity keyed to the book's positions (Fig. 50A):
    # step f1 mid, squash f5 lowest, up f9 highest, step f13 mid,
    # squash f17 lowest, up f21 highest, step f25 (=f1) mid.
    key_f = np.array([1, 5, 9, 13, 17, 21, 25])
    key_h = np.array([0.97, 0.90, 1.00, 0.97, 0.90, 1.00, 0.97])
    height = np.empty(25)
    for i, f in enumerate(frames):
        j = np.searchsorted(key_f, f) - 1
        j = min(max(j, 0), len(key_f) - 2)
        f0, f1k = key_f[j], key_f[j + 1]
        u = (f - f0) / (f1k - f0)
        s = (1 - np.cos(np.pi * u)) / 2  # smooth cosine ease between keys
        height[i] = key_h[j] + (key_h[j + 1] - key_h[j]) * s
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(frames, height, "o-", color="#1a4d8b", lw=2)
    ax.axvline(1, color="grey", ls="--", lw=1)
    ax.axvline(5, color="#8b1a1a", ls="--", lw=1)
    ax.axvline(9, color="green", ls="--", lw=1)
    ax.axvline(13, color="grey", ls="--", lw=1)
    ax.annotate("step f1", (1, height[1]), xytext=(4, 8), textcoords="offset points", fontsize=8)
    ax.annotate("squash f5 (lowest)", (5, height[5]), xytext=(4, -14), textcoords="offset points", fontsize=8)
    ax.annotate("up f9 (highest)", (9, height[9]), xytext=(4, 8), textcoords="offset points", fontsize=8)
    ax.annotate("step f13 (other foot)", (13, height[13]), xytext=(4, 8), textcoords="offset points", fontsize=8)
    ax.set_xlabel("frame (24-frame cycle, 1 = 25)")
    ax.set_ylabel("centre-of-gravity height (relative)")
    ax.set_title("Walk cycle: squash at f5, up at f9 (book Fig. 50)")
    ax.grid(True, alpha=0.3)
    return save(fig, "timing_fig4_walk_cycle.png"), height


def fig5_heavy_light():
    """Cannonball vs balloon: same circle, different timing = different weight."""
    frames = np.arange(0, 25)
    # cannonball: slow to start, keeps going (ease over 20 frames)
    th = np.linspace(0, np.pi, 25)
    cannon = (1 - np.cos(th)) / 2  # slow start, slow stop
    # balloon: quick start, air resistance stops it early (fast rise, flat tail)
    balloon = 1 - np.exp(-frames / 4.0)
    balloon = balloon / balloon[-1] * 0.85
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(frames, cannon, "o-", color="#8b1a1a", lw=2, label="cannonball: slow start, long travel")
    ax.plot(frames, balloon, "s-", color="#1a4d8b", lw=2, label="balloon: instant start, air stops it")
    ax.set_xlabel("frames")
    ax.set_ylabel("distance travelled (relative)")
    ax.set_title("Same circle, different spacing = different weight (book Fig. 16)")
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.3)
    return save(fig, "timing_fig5_heavy_vs_light.png"), cannon, balloon


def main():
    p1, d = fig1_falling()
    p2, ease, shm = fig2_spacing()
    p3, heights = fig3_bounce()
    p4, walk_h = fig4_walk()
    p5, cannon, balloon = fig5_heavy_light()

    # ---- verification block (real numbers, asserted) ----
    checks = []
    # book checkpoints for the fall: 3f->0.08, 6f->0.30, 12f->1.20, 24f->4.90 m
    for f, expect in ((3, 0.08), (6, 0.30), (12, 1.20), (24, 4.90)):
        got = 4.9 * (f / FPS) ** 2
        ok = abs(got - expect) < 0.03  # book rounds 1.225 to 1.2
        checks.append((f"fall {f}f = {got:.2f} m (book {expect} m)", ok))
    checks.append(("fall distance at 24f is 4x distance at 12f (parabola rule)",
                   abs(d[24] - 4 * d[12]) < 1e-9))
    checks.append(("ease gaps: middle gap > end gap",
                   np.diff(ease)[5] > np.diff(ease)[0]))
    checks.append(("ease starts and ends at 0 and 1", ease[0] == 0.0 and ease[-1] == 1.0))
    checks.append(("bounce heights strictly decrease",
                   all(heights[i] > heights[i + 1] for i in range(len(heights) - 1))))
    checks.append(("walk: squash f5 is the minimum in first half",
                   walk_h[5] == walk_h[:13].min()))
    checks.append(("walk: up f9 is the maximum in first half",
                   walk_h[9] == walk_h[:13].max()))
    checks.append(("cannonball at f6 has moved less than balloon at f6",
                   cannon[6] < balloon[6]))

    print("=== Timing for Animation — verification ===")
    for name, ok in checks:
        print(f"[{'OK' if ok else 'FAIL'}] {name}")
    for p in (p1, p2, p3, p4, p5):
        print(f"figure: {os.path.basename(p)}  {os.path.getsize(p)} bytes")
    assert all(ok for _, ok in checks), "verification failed"
    assert all(os.path.getsize(p) > 5000 for p in (p1, p2, p3, p4, p5))
    print("ALL CHECKS PASSED — 5 figures, exit 0")


if __name__ == "__main__":
    main()
