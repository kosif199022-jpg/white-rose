#!/usr/bin/env python3
"""Fantasy prompt builder — rules from the lesson
``midjourney-fantasy-art-prompt-guide`` (Yubin Ma, Midjourney Fantasy Art
Prompt Guide, Scribd doc 701011641).

Builds Midjourney fantasy prompts from named slots in canonical order
(subject -> archetype -> action -> setting -> light -> style -> medium
-> parameters), applies a fixed /suffix for style consistency, expands
permutations, and validates the prompt against the lesson's checklist
(Rules 1, 2, 4, 6, 9, 13, 20, 24, 30, 33).

Also draws the two figures referenced by the lesson:
  * fantasy_prompt_structure.png — the slot pipeline of a fantasy prompt
  * archetype_aspect_matrix.png — which aspect ratio fits which archetype
    and scene type, from the book's own examples

Run: .venv-demos/bin/python demo.py  (exit 0 = all checks pass)
"""

from __future__ import annotations

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# Data: style vocabulary distilled from the book (artist names are facts,
# the groupings and the slot model are our own synthesis, in our own words).
# ---------------------------------------------------------------------------

ARCHETYPE_TRAITS = {
    "barbarian": ["primal strength", "raw fury", "free spirit"],
    "knight": ["honour", "duty", "gleaming plate armour"],
    "dark knight": ["tormented past", "deep black armour", "moral code"],
    "paladin": ["holy light", "sacred oath", "divine strength"],
    "cleric": ["faith", "healing", "holy power"],
    "sorcerer": ["magic within", "bloodline power", "swirling robes"],
    "rogue": ["stealth", "deadly precision", "shadow"],
    "druid": ["nature power", "animal form", "sun and moon"],
}

# --ar the book actually uses for each shot type (Rule 13, 20).
SHOT_ASPECT = {
    "portrait": "--ar 2:3",
    "full body": "--ar 2:3",
    "half body": "--ar 16:9",
    "cinematic wide": "--ar 16:9",
    "epic landscape": "--ar 2:1",
    "overworld map": "--ar 3:2",
    "vertical poster": "--ar 9:16",
}

# Valid Midjourney v5.1 parameter ranges used in the book.
PARAM_RANGES = {"--c": (0, 100), "--s": (0, 1000)}
VALID_AR = {"1:1", "2:3", "3:2", "16:9", "9:16", "2:1", "8:3", "3:1", "4:3"}

SUFFIX_EXAMPLE = (
    "in the style of digital fantasy landscapes, plein air scenes, "
    "cryengine, flat perspective, detailed sketches, flat brushwork --c 3"
)


# ---------------------------------------------------------------------------
# Builder
# ---------------------------------------------------------------------------

def build_prompt(subject: str, archetype: str, action: str, setting: str,
                 lighting: str, style: str, medium: str, shot: str,
                 version: str = "--v 5.1", suffix: str = "") -> str:
    """Assemble a fantasy prompt in canonical slot order (Rule 1)."""
    parts = [subject.strip()]
    if archetype:
        parts.append(archetype.strip())
    if action:
        parts.append(action.strip())
    if setting:
        parts.append(setting.strip())
    if lighting:
        parts.append(lighting.strip())
    if style:
        parts.append(style.strip())
    if medium:
        parts.append(medium.strip())
    prompt = ", ".join(p for p in parts if p)
    params = [SHOT_ASPECT[shot], version]
    if shot == "portrait":
        params.append("--style raw")
    body = f"{prompt} {params[0]} {params[1]}"
    if shot == "portrait":
        body += " --style raw"
    if suffix:
        body = f"{body} | suffix: {suffix}"
    return body


def expand_permutations(template: str, choices: list[str]) -> list[str]:
    """Expand a {a, b, c} permutation group (Rule 9) into concrete prompts."""
    m = re.search(r"\{([^{}]+)\}", template)
    if not m:
        return [template]
    options = [c.strip() for c in m.group(1).split(",")]
    assert options == choices, "choices must match the brace group"
    return [template[:m.start()] + opt + template[m.end():] for opt in options]


def apply_suffix(subject_prompt: str, suffix: str) -> str:
    """Append a fixed /suffix (Rule 4): subject varies, style stays."""
    return f"{subject_prompt.strip()}, {suffix.strip()}"


# ---------------------------------------------------------------------------
# Validation (the lesson's checklist, executable)
# ---------------------------------------------------------------------------

def check_prompt(prompt: str, suffix: str = "") -> list[str]:
    """Return a list of violations; empty list = prompt passes (Rule 33)."""
    problems = []
    body = prompt.split("| suffix:")[0]
    if not re.search(r"--ar\s+(\d+:\d+)", body):
        problems.append("missing --ar aspect ratio")
    else:
        ar = re.search(r"--ar\s+(\d+:\d+)", body).group(1)
        if ar not in VALID_AR:
            problems.append(f"unusual aspect ratio --ar {ar}")
    if body.count("--ar") > 1:
        problems.append("more than one --ar (only the last would apply)")
    for flag, (lo, hi) in PARAM_RANGES.items():
        for val in re.findall(rf"{re.escape(flag)}\s+(\d+)", body):
            if not (lo <= int(val) <= hi):
                problems.append(f"{flag} {val} outside {lo}-{hi}")
    if "--niji" in body and "--v 5" in body:
        problems.append("--niji and --v 5 conflict (niji is its own model)")
    if "--style raw" in body and "--niji" in body:
        problems.append("--style raw with --niji is contradictory")
    if "portrait" in body and "--ar 2:3" not in body and "--ar 3:2" not in body:
        problems.append("portrait shot should use a portrait aspect ratio")
    if suffix and any(w in suffix.lower() for w in ("barbarian", "knight", "paladin", "sorcerer")):
        problems.append("suffix contains a subject word; suffix must hold style only")
    if len(body.split(",")) < 4:
        problems.append("too few content slots (need subject, setting, light, style)")
    return problems


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

def draw_structure_png(path: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    slots = ["Subject\n+ archetype", "Action\n+ pose", "Setting\n+ world",
             "Lighting\n+ mood", "Style\n+ artists", "Medium\n+ render",
             "Parameters\n--ar --v --c --s", "Fixed /suffix\n(style only)"]
    colours = ["#7b2d8b", "#9b3d9e", "#b85c5c", "#d98c3a", "#3a7ca5",
               "#2e8b6a", "#5b5b8b", "#8b2d4a"]
    fig, ax = plt.subplots(figsize=(10, 2.6))
    ax.set_xlim(0, 8)
    ax.set_ylim(0, 1.4)
    ax.axis("off")
    for i, (label, colour) in enumerate(zip(slots, colours)):
        ax.add_patch(plt.Rectangle((i + 0.06, 0.35), 0.88, 0.7,
                                   facecolor=colour, edgecolor="white", lw=1.5))
        ax.text(i + 0.5, 0.7, label, ha="center", va="center",
                fontsize=8, color="white", weight="bold")
        if i < len(slots) - 1:
            ax.annotate("", xy=(i + 1.02, 0.7), xytext=(i + 0.98, 0.7),
                        arrowprops=dict(arrowstyle="->", color="#333333", lw=1.4))
    ax.text(4, 1.28, "Fantasy prompt slot pipeline  (Rule 1: fixed order, suffix last)",
            ha="center", fontsize=11, weight="bold")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def draw_matrix_png(path: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rows = ["portrait", "full body", "half body", "cinematic wide",
            "epic landscape", "overworld map", "vertical poster"]
    ars = ["--ar 2:3", "--ar 2:3", "--ar 16:9", "--ar 16:9",
           "--ar 2:1", "--ar 3:2", "--ar 9:16"]
    widths = [2 / 3, 2 / 3, 16 / 9, 16 / 9, 2 / 1, 3 / 2, 9 / 16]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    bars = ax.barh(rows, widths, color="#7b2d8b", edgecolor="white")
    for bar, ar in zip(bars, ars):
        ax.text(bar.get_width() + 0.05, bar.get_y() + bar.get_height() / 2,
                ar, va="center", fontsize=10)
    ax.set_xlabel("aspect ratio (width / height)")
    ax.set_title("Shot type -> aspect ratio used in the book (Rule 13)",
                 fontsize=11, weight="bold")
    ax.set_xlim(0, 2.6)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Demo + self-tests
# ---------------------------------------------------------------------------

def main() -> int:
    failures = []

    def check(name: str, cond: bool) -> None:
        print(("PASS " if cond else "FAIL ") + name)
        if not cond:
            failures.append(name)

    # 1. Canonical build: barbarian portrait (Rule 1, 13, 20).
    p1 = build_prompt(
        subject="king of barbarians", archetype="barbarian",
        action="looking over a sweeping vista", setting="crumbling mountain hall",
        lighting="bathed in moonlight", style="painterly, frank frazetta",
        medium="fantasy painting", shot="portrait")
    print("PROMPT 1:", p1)
    check("barbarian portrait builds with --ar 2:3 + --style raw",
          "--ar 2:3" in p1 and "--style raw" in p1 and "--v 5.1" in p1)
    check("slots in canonical order (subject before lighting before params)",
          p1.index("king of barbarians") < p1.index("moonlight") < p1.index("--ar"))

    # 2. Suffix consistency (Rule 4): same suffix, three different subjects.
    base = "in the style of digital fantasy landscapes, plein air, cryengine, flat brushwork --c 3"
    outs = [apply_suffix(s, base) for s in
            ("ethereal kingdom of Elaria", "fort in the snow", "fairy glade")]
    check("suffix keeps style identical across subjects",
          all(o.endswith(base) for o in outs) and len({o.split(", ")[-1] for o in outs}) == 1)
    check("suffix holds style only, no subject word",
          check_prompt(apply_suffix("ethereal kingdom of Elaria --ar 16:9 --v 5.1", base),
                       suffix=base) == [])

    # 3. Permutations (Rule 9): one command, six subjects.
    tmpl = ("{ethereal kingdom of Elaria, ethereal castle of Elaria, "
            "close up of face old man half elf, study with many books, "
            "giant tree at night, prison giant tree}, bathed in moonlight --ar 16:9")
    perms = expand_permutations(tmpl, ["ethereal kingdom of Elaria",
        "ethereal castle of Elaria", "close up of face old man half elf",
        "study with many books", "giant tree at night", "prison giant tree"])
    check("permutation expands to 6 prompts", len(perms) == 6)
    check("every permutation keeps --ar 16:9", all("--ar 16:9" in p for p in perms))

    # 4. Validation catches the book's own failure modes (Rule 33).
    check("missing --ar is flagged",
          "missing --ar aspect ratio" in check_prompt("a knight, moonlight, painterly"))
    check("two --ar flags flagged",
          any("more than one --ar" in p for p in check_prompt(
              "a knight --ar 2:3 --ar 16:9 --v 5.1")))
    check("--c 500 out of range flagged",
          any("--c 500" in p for p in check_prompt("a knight --ar 2:3 --c 500 --v 5.1")))
    check("--niji + --v 5 conflict flagged",
          any("conflict" in p for p in check_prompt(
              "a knight --ar 2:3 --niji 5 --v 5.1")))
    check("good prompt passes clean",
          check_prompt(p1) == [])

    # 5. Archetype table is complete for the book's eight archetypes.
    check("eight archetypes catalogued",
          set(ARCHETYPE_TRAITS) == {"barbarian", "knight", "dark knight",
          "paladin", "cleric", "sorcerer", "rogue", "druid"})
    check("every archetype has >= 3 traits",
          all(len(v) >= 3 for v in ARCHETYPE_TRAITS.values()))

    # 6. Figures.
    fig1 = os.path.join(HERE, "fantasy_prompt_structure.png")
    fig2 = os.path.join(HERE, "archetype_aspect_matrix.png")
    draw_structure_png(fig1)
    draw_matrix_png(fig2)
    check("figure 1 written", os.path.getsize(fig1) > 5000)
    check("figure 2 written", os.path.getsize(fig2) > 5000)

    print(f"\n{len(failures)} failures; "
          f"{'ALL CHECKS PASSED' if not failures else 'CHECKS FAILED'}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
