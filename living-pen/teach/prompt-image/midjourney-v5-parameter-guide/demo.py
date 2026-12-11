#!/usr/bin/env python3
"""Living Pen — Midjourney v5 parameter prompt builder (from the lesson rules).

Builds a Midjourney v5 image prompt in the book's canonical order —
subject, non-photographic style keys, camera angle, lens, lighting,
colour grading, mood, then the parameter block — and validates every
parameter against the v5 ranges in the guide (Rule 1-11): --ar any ratio
(>2:1 unpredictable), --chaos 0-100 (default 0), --iw 0.5-2, --no list,
--q in {0.25, 0.5, 1} (default 1), --seed any integer, --stop 10-100,
--stylize 0-1000 (default 100), --tile flag, --v 5. Also checks the
punctuation rule (Rule 12): only --, :: and spaces are functional.
Renders the two lesson figures with matplotlib.

Run: ~/workspace/living-pen-build/teach/.venv-demos/bin/python demo.py
Exit 0 means: all prompts built, all validations passed, figures written.
"""

import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ vocab
# Lens focal length -> (approx. horizontal field of view in degrees, use)
# (Rule 20 — the book's five lenses, pp. 20-21.)
LENSES = {
    "15mm": (110, "ultra-wide: landscape, architecture"),
    "35mm": (63, "natural perspective: street, general"),
    "85mm": (29, "portrait, bokeh, low light"),
    "100mm": (24, "macro close-ups, detail"),
    "200mm": (12, "telephoto: sports, wildlife, events"),
}

# Camera distance phrases (Rule 18-19, pp. 18-19).
ANGLES_FAR = ["wide-angle shot", "ultra-wide angle", "far-shot",
              "aerial view", "drone footage"]
ANGLES_MEDIUM = ["medium-shot", "top-down shot", "ground-shot",
                 "low-angle shot", "high-angle shot", "full-shot",
                 "dutch-angle"]
ANGLES_CLOSE = ["eye-level shot", "close-up", "glamour shot",
                "macro-shot"]

# Parameter ranges from the guide, section 1 (pp. 12-13).
PARAM_RANGES = {
    "chaos": (0, 100, 0, "--chaos"),
    "stylize": (0, 1000, 100, "--stylize"),
    "iw": (0.5, 2.0, 0.5, "--iw"),
    "quality": (0.25, 1.0, 1.0, "--quality"),
    "stop": (10, 100, 100, "--stop"),
}

# Non-functional punctuation is noise to the model (Rule 12, pp. 13-15).
NOISE_PUNCT = set("[]{}/;()")


def validate_params(params):
    """Return a list of error strings; empty means the block is legal v5."""
    errors = []
    for name, value in params.items():
        if name == "ar":
            m = re.fullmatch(r"(\d+):(\d+)", str(value))
            if not m:
                errors.append("ar must look like W:H, got %r" % (value,))
            elif int(m.group(1)) / int(m.group(2)) > 2 or \
                    int(m.group(2)) / int(m.group(1)) > 2:
                errors.append("ar %s exceeds 2:1, results unpredictable" % value)
        elif name in PARAM_RANGES:
            lo, hi, _default, _flag = PARAM_RANGES[name]
            if not (lo <= value <= hi):
                errors.append("%s=%s outside %s..%s" % (name, value, lo, hi))
        elif name == "seed":
            if not isinstance(value, int):
                errors.append("seed must be an integer, got %r" % (value,))
        elif name == "tile":
            if value is not True:
                errors.append("tile is a flag, use True")
        elif name == "version":
            if value != 5:
                errors.append("this builder targets v5, got v%s" % value)
        elif name == "no":
            if not value:
                errors.append("--no with an empty list does nothing")
        else:
            errors.append("unknown parameter %r" % (name,))
    return errors


def check_punctuation(prompt):
    """Only --, :: and spaces are functional in Midjourney (Rule 12).

    Returns a list of warnings for noise punctuation that a reader might
    mistake for functional syntax.
    """
    warnings = []
    body = prompt.split("--")[0]  # parameter block is functional by design
    for ch in sorted(set(body) & NOISE_PUNCT):
        warnings.append("punctuation %r is noise to the model, "
                        "it only helps humans read the prompt" % ch)
    return warnings


def build_prompt(subject, style=None, angle=None, lens=None,
                 lighting=None, grading=None, mood=None, params=None,
                 no_list=None, ref_url=None):
    """Build a v5 prompt in canonical order (Rule 1 + Rule 34).

    Order: [ref image] subject, style keys, angle, lens, lighting,
    grading, mood, --no ..., --ar ... --chaos ... --stylize ... --q ...
    --seed ... --stop ... --tile --v 5
    """
    parts = []
    if ref_url:
        parts.append(ref_url)
    parts.append(subject)
    if style:
        parts.append(style)
    if angle:
        parts.append(angle)
    if lens:
        parts.append("shot on %s lens" % lens)
    if lighting:
        parts.append(lighting)
    if grading:
        parts.append(grading)
    if mood:
        parts.append(mood)
    text = ", ".join(parts)
    params = dict(params or {})
    if no_list:
        params["no"] = no_list
    errors = validate_params(params)
    if errors:
        raise ValueError("invalid parameter block: " + "; ".join(errors))
    tail = []
    if "no" in params:
        tail.append("--no " + ", ".join(params["no"]))
    if "ar" in params:
        tail.append("--ar %s" % params["ar"])
    if "chaos" in params:
        tail.append("--chaos %s" % params["chaos"])
    if "iw" in params:
        tail.append("--iw %s" % params["iw"])
    if "stylize" in params:
        tail.append("--stylize %s" % params["stylize"])
    if "quality" in params:
        tail.append("--q %s" % params["quality"])
    if "seed" in params:
        tail.append("--seed %s" % params["seed"])
    if "stop" in params:
        tail.append("--stop %s" % params["stop"])
    if params.get("tile"):
        tail.append("--tile")
    tail.append("--v 5")
    return text + " " + " ".join(tail)


# ------------------------------------------------------------------ figures
def figure_parameter_ranges(path):
    """Figure 1: v5 parameter ranges with defaults (Rules 1-9)."""
    names = ["chaos\n0-100", "stylize\n0-1000", "image weight\n0.5-2",
             "quality\n0.25-1", "stop\n10-100"]
    defaults = [0, 100, 0.5, 1.0, 100]  # raw defaults
    spans = [(0, 100), (0, 1000), (0.5, 2.0), (0.25, 1.0), (10, 100)]
    norm = [(d - lo) / (hi - lo) for d, (lo, hi) in zip(defaults, spans)]
    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.barh(names, [1.0] * 5, color="#dfe6ee", edgecolor="#5b7a99")
    for i, n in enumerate(norm):
        ax.plot([n], [i], marker="D", color="#b03a2e", markersize=11,
                markeredgecolor="white", markeredgewidth=1.2)
        ax.text(n + 0.03, i, "default %s" % defaults[i],
                va="center", fontsize=10, color="#7b241c")
    ax.set_xlim(0, 1.15)
    ax.set_xlabel("parameter range, normalised 0-1 (red diamond = v5 default)")
    ax.set_title("Midjourney v5 — parameter ranges and defaults", fontsize=13)
    ax.invert_yaxis()
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def figure_lens_ladder(path):
    """Figure 2: the five lenses — focal length vs field of view (Rule 20)."""
    labels = list(LENSES.keys())
    fov = [LENSES[k][0] for k in labels]
    uses = [LENSES[k][1] for k in labels]
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(labels, fov, color=["#2e86c1", "#3498db", "#5dade2",
                               "#85c1e9", "#aed6f1"], edgecolor="#1a5276")
    for i, (f, u) in enumerate(zip(fov, uses)):
        ax.text(i, f + 3, "%s deg" % f, ha="center", fontsize=10)
        ax.text(i, 4, u, ha="center", fontsize=8, color="#1a5276",
                rotation=0)
    ax.set_ylim(0, 125)
    ax.set_ylabel("approx. horizontal field of view (degrees)")
    ax.set_title("Midjourney v5 — the five lenses: wider lens, wider view",
                 fontsize=13)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


# ------------------------------------------------------------------ checks
def main():
    checks = []

    def check(name, cond):
        checks.append((name, bool(cond)))
        print(("PASS " if cond else "FAIL ") + name)

    # Rule 1-11: a complete, legal v5 prompt builds cleanly.
    p1 = build_prompt(
        "a lighthouse on a rocky coast at dusk",
        style="oil painting, impressionism",
        angle="wide-angle shot",
        lens="15mm",
        lighting="golden hour",
        grading="cinematic color grading",
        mood="serene",
        params={"ar": "16:9", "chaos": 10, "stylize": 250,
                "quality": 1, "seed": 42})
    check("full prompt builds", p1.startswith("a lighthouse"))
    check("prompt ends --v 5", p1.endswith("--v 5"))
    check("prompt has --ar 16:9", "--ar 16:9" in p1)
    check("prompt has --seed 42", "--seed 42" in p1)

    # Rule 4: --no removes unwanted content; Rule 3: --iw needs a ref image.
    p2 = build_prompt("vibrant landscape", no_list=["text", "watermark"],
                      ref_url="https://example.com/ref.jpg",
                      params={"ar": "9:16", "iw": 2, "stylize": 100})
    check("--no text present", "--no text, watermark" in p2)
    check("--iw 2 present", "--iw 2" in p2)

    # Rule 9: --tile for seamless patterns.
    p3 = build_prompt("koi fish pond", params={"tile": True, "ar": "1:1"})
    check("--tile present", "--tile" in p3)

    # Rule 7: --stop halts early; Rule 5: --q .25 is the cheap fast lane.
    p4 = build_prompt("portrait sketch", params={"stop": 50, "quality": 0.25})
    check("--stop 50 present", "--stop 50" in p4)
    check("--q 0.25 present", "--q 0.25" in p4)

    # Validation: out-of-range values are rejected, not silently kept.
    for bad in ({"chaos": 101}, {"stylize": 1001}, {"iw": 3},
                {"quality": 2}, {"stop": 5}, {"ar": "3:1"},
                {"version": 6}):
        check("reject %s" % (bad,), bool(validate_params(bad)))
    check("accept legal block",
          validate_params({"ar": "9:16", "chaos": 0, "stylize": 100,
                           "quality": 1, "stop": 100}) == [])

    # Rule 12: noise punctuation is flagged, functional punctuation is not.
    w = check_punctuation("a cat [sitting] (happy); {soft} light --ar 4:5")
    check("noise punctuation warned", len(w) == 7)
    check("clean prompt has no warnings",
          check_punctuation("a cat sitting, soft light --ar 4:5") == [])

    # Rule 20: lens ladder is ordered wide -> narrow.
    fovs = [LENSES[k][0] for k in ["15mm", "35mm", "85mm", "100mm", "200mm"]]
    check("lens FOV decreases with focal length",
          fovs == sorted(fovs, reverse=True))

    # Rule 18: angle phrases exist in all three distance bands.
    check("three distance bands present",
          bool(ANGLES_FAR) and bool(ANGLES_MEDIUM) and bool(ANGLES_CLOSE))
    check("close-up is a close band phrase", "close-up" in ANGLES_CLOSE)

    figure_parameter_ranges(os.path.join(HERE, "parameter_ranges.png"))
    figure_lens_ladder(os.path.join(HERE, "lens_ladder.png"))
    check("figure parameter_ranges.png written",
          os.path.exists(os.path.join(HERE, "parameter_ranges.png")))
    check("figure lens_ladder.png written",
          os.path.exists(os.path.join(HERE, "lens_ladder.png")))

    failed = [n for n, ok in checks if not ok]
    print("CHECKS: %d passed, %d failed" % (len(checks) - len(failed),
                                            len(failed)))
    if failed:
        print("FAILED: " + ", ".join(failed))
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
