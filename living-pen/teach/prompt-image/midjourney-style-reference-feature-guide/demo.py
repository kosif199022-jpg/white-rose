"""Demo for the lesson: Midjourney Style Reference Feature Guide (Carly AI, Feb 2024).

Builds --sref prompts from components, validates the syntax rules from the
book (max 3 references, --sw in 0..1000, weights ::1..::5), builds the
strength-sweep ladder from the book's graffiti example, and draws the two
lesson figures. Run:

    ~/workspace/living-pen-build/teach/.venv-demos/bin/python demo.py
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))


def build_sref_prompt(text, refs, sw=100, weights=None, ar="16:9", version="6.0"):
    """Build a Midjourney /imagine prompt with --sref.

    refs: list of 1..3 reference URLs (book: 3 is maximum).
    sw: style weight 0..1000 (0 = none, 100 = default, 1000 = max).
    weights: optional per-ref weights ::1..::5 (1 = default, 5 = highest).
    """
    assert isinstance(text, str) and text.strip(), "text prompt must be non-empty"
    assert 1 <= len(refs) <= 3, "sref takes 1..3 references (3 is maximum)"
    assert 0 <= sw <= 1000, "--sw must be in 0..1000"
    if weights is not None:
        assert len(weights) == len(refs), "one weight per reference"
        assert all(1 <= w <= 5 for w in weights), "weights ::1..::5"
    parts = [text.strip(), "--sref"]
    for i, url in enumerate(refs):
        parts.append(url)
        if weights is not None:
            parts.append("::%d" % weights[i])
    if sw != 100:
        parts += ["--sw", str(sw)]
    parts += ["--ar", ar, "--v", version]
    return " ".join(parts)


def strength_sweep(text, ref, strengths=(5, 10, 20, 30, 100)):
    """The book's graffiti example sweeps --sw {5, 10, 20, 30, 100}."""
    return [build_sref_prompt(text, [ref], sw=s) for s in strengths]


def check():
    ref_a = "https://example.com/ref-racing-car.jpg"
    ref_b = "https://example.com/ref-graffiti.jpg"
    ref_c = "https://example.com/ref-park.jpg"

    # Rule: general syntax — prompt, then --sref, then --ar/--v.
    p = build_sref_prompt("a futuristic racing car on a city street", [ref_a])
    assert p == (
        "a futuristic racing car on a city street --sref "
        "https://example.com/ref-racing-car.jpg --ar 16:9 --v 6.0"
    ), p

    # Rule: --sw 300 (the book's giant-hand example) is emitted explicitly.
    p = build_sref_prompt(
        "close-up view of a giant hand nearly touching the ocean", [ref_b], sw=300
    )
    assert "--sw 300" in p and p.endswith("--ar 16:9 --v 6.0"), p

    # Rule: default --sw 100 is omitted (it is the default).
    assert "--sw" not in build_sref_prompt("two young women playing tennis", [ref_a])

    # Rule: multiple references, max 3, with weights ::3 ::2 ::1.
    p = build_sref_prompt(
        "a city park with people on a picnic",
        [ref_a, ref_b, ref_c],
        weights=[3, 2, 1],
    )
    assert "--sref %s ::3 %s ::2 %s ::1" % (ref_a, ref_b, ref_c) in p, p

    # Rule: the book's strength sweep for the graffiti portrait.
    sweep = strength_sweep(
        "portrait of a beautiful woman with a wall of graffiti in the background",
        ref_b,
    )
    assert len(sweep) == 5
    assert "--sw 5" in sweep[0] and "--sw 100" not in sweep[4]  # 100 = default
    assert "--sw 30" in sweep[3]

    # Rule: validation — 4 references rejected, --sw 1500 rejected, ::7 rejected.
    for bad in (
        lambda: build_sref_prompt("x", [ref_a, ref_b, ref_c, ref_a]),
        lambda: build_sref_prompt("x", [ref_a], sw=1500),
        lambda: build_sref_prompt("x", [ref_a], weights=[7]),
        lambda: build_sref_prompt("x", []),
    ):
        try:
            bad()
        except AssertionError:
            pass
        else:
            raise AssertionError("invalid prompt was accepted: %r" % (bad,))

    # Rule: weights normalise to blend shares 3/6, 2/6, 1/6.
    weights = [3, 2, 1]
    shares = [w / sum(weights) for w in weights]
    assert abs(sum(shares) - 1.0) < 1e-9
    assert shares == [0.5, 1 / 3, 1 / 6]
    print("ALL CHECKS PASSED")
    return sweep


def figure_strength_ladder(path):
    """Figure 1: the --sw ladder 0 / 100 / 300 / 1000 with named zones."""
    values = [0, 5, 10, 20, 30, 100, 300, 1000]
    labels = ["0\nnone", "5", "10", "20", "30", "100\ndefault", "300", "1000\nmax"]
    colors = [
        "#bbbbbb",
        "#cfe3d8",
        "#a8d5ba",
        "#7cc496",
        "#4da578",
        "#2e7d5b",
        "#e0a458",
        "#c0392b",
    ]
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.bar(range(len(values)), values, color=colors, edgecolor="#333333", linewidth=0.6)
    ax.set_xticks(range(len(values)))
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylabel("--sw strength", fontsize=10)
    ax.set_title("Style Reference strength ladder (--sw): 0 = none, 100 = default, 1000 = max", fontsize=11)
    for i, v in enumerate(values):
        ax.text(i, v + 25, str(v), ha="center", fontsize=9, fontweight="bold")
    ax.set_ylim(0, 1120)
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def figure_blend_weights(path):
    """Figure 2: three references weighted ::3 ::2 ::1 blend as 50% / 33% / 17%."""
    labels = ["ref A ::3", "ref B ::2", "ref C ::1"]
    shares = [0.5, 1 / 3, 1 / 6]
    colors = ["#2e7d5b", "#e0a458", "#7f8c8d"]
    fig, ax = plt.subplots(figsize=(9, 3.6))
    left = 0.0
    for label, share, color in zip(labels, shares, colors):
        ax.barh([0], [share], left=left, color=color, edgecolor="white", height=0.55)
        ax.text(
            left + share / 2,
            0,
            "%s\n%.0f%%" % (label, share * 100),
            ha="center",
            va="center",
            fontsize=10,
            color="white",
            fontweight="bold",
        )
        left += share
    ax.set_xlim(0, 1)
    ax.set_ylim(-0.6, 0.6)
    ax.set_yticks([])
    ax.set_xlabel("share of the blended style", fontsize=10)
    ax.set_title("Multiple references blend by weight: --sref urlA ::3 urlB ::2 urlC ::1", fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main():
    sweep = check()
    for line in sweep:
        print("  ", line)
    figure_strength_ladder(os.path.join(HERE, "sw_strength_ladder.png"))
    figure_blend_weights(os.path.join(HERE, "sref_blend_weights.png"))
    print("FIGURES DONE: sw_strength_ladder.png, sref_blend_weights.png")


if __name__ == "__main__":
    main()
