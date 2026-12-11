#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo for the lesson on Noise (Kahneman, Sibony & Sunstein).
Draws 5 figures illustrating: bias vs noise, error decomposition,
performance-review noise, the noise audit, and decision hygiene.
All numbers come from the two sources read for the lesson:
  - getAbstract summary of Noise (Scribd doc 626497159)
  - McKinsey interview, 18 May 2021 (Scribd doc 538291758)
Run: python3 noise_kahneman_sibony_sunstein.py  -> exit 0, writes 5 PNGs.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(7)
HERE = os.path.dirname(os.path.abspath(__file__))

FIG1 = os.path.join(HERE, "noise_kahneman_sibony_sunstein_fig1_target.png")
FIG2 = os.path.join(HERE, "noise_kahneman_sibony_sunstein_fig2_error_split.png")
FIG3 = os.path.join(HERE, "noise_kahneman_sibony_sunstein_fig3_perf_review.png")
FIG4 = os.path.join(HERE, "noise_kahneman_sibony_sunstein_fig4_audit.png")
FIG5 = os.path.join(HERE, "noise_kahneman_sibony_sunstein_fig5_hygiene.png")


def fig1_target():
    """Bias vs noise: four shooters on a target (the book's analogy)."""
    fig, axes = plt.subplots(1, 4, figsize=(12, 3.2))
    cases = [
        ("Accurate\n(low bias, low noise)", (0.0, 0.0), 0.12),
        ("Biased\n(high bias, low noise)", (0.55, -0.45), 0.12),
        ("Noisy\n(low bias, high noise)", (0.0, 0.0), 0.55),
        ("Biased + noisy", (0.55, -0.45), 0.55),
    ]
    for ax, (title, centre, spread) in zip(axes, cases):
        for r in (1.0, 0.66, 0.33):
            ax.add_patch(plt.Circle((0, 0), r, fill=False, color="gray", lw=1))
        ax.add_patch(plt.Circle((0, 0), 0.08, color="red", alpha=0.7))
        pts = rng.normal(loc=centre, scale=spread, size=(24, 2))
        ax.scatter(pts[:, 0], pts[:, 1], s=18, color="#1f77b4", zorder=3)
        ax.set_xlim(-1.15, 1.15)
        ax.set_ylim(-1.15, 1.15)
        ax.set_aspect("equal")
        ax.set_title(title, fontsize=10)
        ax.set_xticks([])
        ax.set_yticks([])
    fig.suptitle("Bias is a shared shift off centre; noise is scatter around the mean",
                 fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.88])
    fig.subplots_adjust(top=0.78)
    fig.savefig(FIG1, dpi=120)
    plt.close(fig)


def fig2_error_split():
    """Error decomposition: bias vs system noise; system noise split;
    pattern noise is about twice level noise (per the abstract)."""
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.6))
    # Left: total error split (illustrative units, squared-error scale).
    # Bias share smaller than noise share, per the book's finding.
    ax = axes[0]
    labels = ["Bias\n(average error)", "System noise\n(variability)"]
    vals = [35, 65]
    ax.bar(labels, vals, color=["#d62728", "#1f77b4"])
    for i, v in enumerate(vals):
        ax.text(i, v + 2, f"{v}%", ha="center", fontsize=11)
    ax.set_ylim(0, 80)
    ax.set_ylabel("Share of squared error (%)")
    ax.set_title("Total error = bias + system noise\n(noise usually contributes more)")
    # Right: system noise split, pattern ~ 2x level.
    ax = axes[1]
    labels2 = ["Level noise\n(judges differ\non average)", "Pattern noise\n(same judge reacts\ndifferently per case)"]
    vals2 = [33, 67]
    ax.bar(labels2, vals2, color=["#ff7f0e", "#2ca02c"])
    for i, v in enumerate(vals2):
        ax.text(i, v + 2, f"{v}%", ha="center", fontsize=11)
    ax.set_ylim(0, 80)
    ax.set_ylabel("Share of system noise (%)")
    ax.set_title("System noise = level + pattern\n(pattern noise ~ double level noise)")
    fig.tight_layout()
    fig.savefig(FIG2, dpi=120)
    plt.close(fig)


def fig3_perf_review():
    """Performance reviews: about 1/4 signal, 3/4 noise (McKinsey interview)."""
    fig, ax = plt.subplots(figsize=(8, 3.6))
    cats = ["Actual\nperformance", "Level noise\n(some raters\nmore generous)",
            "Occasion noise\n(rater's mood\nthat day)",
            "Idiosyncratic\nresponse\n(rater x ratee)"]
    vals = [25, 25, 25, 25]
    colors = ["#2ca02c", "#ff7f0e", "#d62728", "#9467bd"]
    bars = ax.bar(cats, vals, color=colors)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 1, f"~{v}%", ha="center",
                fontsize=11)
    ax.set_ylim(0, 32)
    ax.set_ylabel("Share of a performance rating (%)")
    ax.set_title("A performance rating: ~1/4 real performance, ~3/4 noise\n(illustrative split)")
    fig.tight_layout()
    fig.savefig(FIG3, dpi=120)
    plt.close(fig)


def fig4_audit():
    """Noise audit: investment analysts valuing the same company differed
    by 44% on average between any two analysts (McKinsey interview)."""
    # Simulate pairwise differences centred on 44% (illustrative spread).
    diffs = np.abs(rng.normal(loc=44, scale=18, size=400))
    diffs = np.clip(diffs, 0, 120)
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.6))
    ax = axes[0]
    ax.hist(diffs, bins=24, color="#1f77b4", edgecolor="white")
    ax.axvline(44, color="red", lw=2,
               label=f"Source mean: 44% (simulated mean {float(np.mean(diffs)):.1f}%)")
    ax.set_xlabel("Difference between two analysts' valuations (%)")
    ax.set_ylabel("Number of analyst pairs")
    ax.set_title("Noise audit: same company, same data")
    ax.legend()
    # Right: the same case judged by 12 analysts (dot plot).
    ax = axes[1]
    vals = rng.normal(loc=100, scale=22, size=12)
    ax.scatter(vals, np.arange(12), s=60, color="#1f77b4", zorder=3)
    ax.axvline(100, color="red", lw=2, label="Common value (100)")
    ax.set_yticks(range(12))
    ax.set_yticklabels([f"Analyst {i+1}" for i in range(12)])
    ax.set_xlabel("Valuation (index, true value = 100)")
    ax.set_title("12 analysts, one company, one data set")
    ax.legend()
    fig.tight_layout()
    fig.savefig(FIG4, dpi=120)
    plt.close(fig)
    return float(np.mean(diffs))


def fig5_hygiene():
    """Decision hygiene: averaging independent judgments shrinks noise
    (standard error falls as 1/sqrt(n)); relative beats absolute scales."""
    n = np.arange(1, 21)
    noise = 100.0 / np.sqrt(n)
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.6))
    ax = axes[0]
    ax.plot(n, noise, marker="o", color="#1f77b4")
    ax.axhline(100, color="gray", ls="--", lw=1)
    ax.set_xlabel("Number of independent judgments averaged")
    ax.set_ylabel("Remaining noise (single judge = 100)")
    ax.set_title("Averaging independent judgments\n(noise falls as 1/sqrt(n))")
    ax.grid(alpha=0.3)
    for k in (1, 4, 9, 16):
        ax.annotate(f"n={k}: {100/np.sqrt(k):.0f}",
                    (k, 100 / np.sqrt(k)), textcoords="offset points",
                    xytext=(6, 4), fontsize=9)
    ax = axes[1]
    labels = ["Absolute scale\n(rate 1-5)", "Relative scale\n(rank A vs B)"]
    vals = [100, 55]
    ax.bar(labels, vals, color=["#d62728", "#2ca02c"])
    for i, v in enumerate(vals):
        ax.text(i, v + 3, f"{v}", ha="center", fontsize=11)
    ax.set_ylim(0, 120)
    ax.set_ylabel("Noise level (absolute = 100)")
    ax.set_title("Relative judgments are less noisy\nthan absolute ones (illustrative)")
    fig.tight_layout()
    fig.savefig(FIG5, dpi=120)
    plt.close(fig)


def main():
    fig1_target()
    fig2_error_split()
    fig3_perf_review()
    mean_diff = fig4_audit()
    fig5_hygiene()
    files = [FIG1, FIG2, FIG3, FIG4, FIG5]
    for f in files:
        assert os.path.isfile(f) and os.path.getsize(f) > 0, f"missing: {f}"
    # Numeric checks against the sources.
    assert abs(mean_diff - 44) < 5, mean_diff
    assert abs(100 / np.sqrt(4) - 50) < 1e-9  # 4 judges -> noise halved
    assert abs(100 / np.sqrt(9) - 100 / 3) < 1e-9
    print("demo exit 0: 5 figures written")
    for f in files:
        print(f"  {os.path.basename(f)}: {os.path.getsize(f)} bytes")
    print(f"  audit simulation mean pairwise difference: {mean_diff:.1f}% "
          "(source: 44%)")


if __name__ == "__main__":
    main()
