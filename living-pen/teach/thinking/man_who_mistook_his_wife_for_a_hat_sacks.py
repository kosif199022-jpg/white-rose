# -*- coding: utf-8 -*-
"""
Demo: clinical case-reasoning procedures distilled from
Oliver Sacks, The Man Who Mistook His Wife for a Hat (1985).

Executable procedures (own implementation, no book text):
  1. agnosia_battery()      -- feature-vs-whole recognition test scoring
  2. memory_continuity()    -- recent-memory retention curve + retrograde cut-off
  3. compensation_map()     -- lost channel -> substitute channel planner
  4. judgment_check()       -- classification vs judgement discriminator
  5. confabulation_scan()   -- narrative-coherence / confabulation risk scan

Produces 5 PNG figures in this directory and prints a PASS summary.
Run:  python3 man_who_mistook_his_wife_for_a_hat_sacks.py   (exit 0)
"""
import os
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- procedures
def agnosia_battery(feature_score, whole_score, n_items=10):
    """Score a recognition battery.
    feature_score: items identified from a single salient feature (0..n)
    whole_score:   items recognised at a glance as a familiar whole (0..n)
    Returns a dict with the dissociation index and an interpretation key.
    A large positive gap (features OK, wholes fail) is the classic
    agnosia pattern: classification preserved, recognition of the
    familiar person/thing lost.
    """
    gap = feature_score - whole_score
    if gap >= 5 and whole_score <= 3:
        verdict = "agnosia_pattern"
    elif gap <= 1 and whole_score >= 7:
        verdict = "intact_recognition"
    elif feature_score <= 3 and whole_score <= 3:
        verdict = "global_failure"
    else:
        verdict = "partial_dissociation"
    return {"feature": feature_score, "whole": whole_score, "gap": gap,
            "verdict": verdict}


def memory_continuity(retention_seconds, cutoff_years_ago, span_years=80):
    """Model a Korsakov-type memory profile.
    retention_seconds: how long a new item is retained (seconds).
    cutoff_years_ago:  how far back the retrograde amnesia reaches.
    Returns the fraction of the life-span still reachable in memory.
    """
    reachable = max(0.0, span_years - cutoff_years_ago) / span_years
    return {"retention_s": retention_seconds, "cutoff_years": cutoff_years_ago,
            "reachable_fraction": round(reachable, 3),
            "recent_memory": "lost" if retention_seconds < 60 else "fragile"}


def compensation_map(lost, substitutes):
    """Plan a substitution: for each lost channel list usable substitutes
    and whether each is already automatic (True) or needs training (False).
    Returns the plan with a coverage score.
    """
    usable = [s for s, auto in substitutes.items() if s]
    trained = [s for s, auto in substitutes.items() if auto]
    coverage = len(usable) / max(1, len(substitutes))
    return {"lost": lost, "substitutes": usable,
            "automatic": trained, "coverage": round(coverage, 2)}


def judgment_check(classified_correctly, judged_correctly):
    """Separate classification from judgement.
    classified_correctly: the item was put in the right category.
    judged_correctly:    it was grasped in relation to oneself / the scene.
    Judgement is the higher faculty: classification without judgement
    is the computer-like failure mode.
    """
    if classified_correctly and not judged_correctly:
        return "classification_without_judgement"
    if classified_correctly and judged_correctly:
        return "full_judgement"
    if not classified_correctly and judged_correctly:
        return "judgement_without_label"
    return "neither"


def confabulation_scan(statements):
    """Scan a list of (claim, verifiable, verified) triples.
    Returns the confabulation rate: fluent claims that cannot be
    verified at all. A high rate with high fluency = narrative
    bridging over an amnesic gap, not lying.
    """
    total = len(statements)
    unverifiable = sum(1 for _, v, _ in statements if not v)
    false_verified = sum(1 for _, v, ok in statements if v and not ok)
    rate = unverifiable / max(1, total)
    return {"n": total, "unverifiable": unverifiable,
            "false_verified": false_verified,
            "confabulation_rate": round(rate, 2),
            "flag": "bridging_likely" if rate >= 0.5 else "grounded"}


# ---------------------------------------------------------------- figures
def fig1_deficit_excess():
    """Map of the book's four parts: losses vs excesses vs transports
    vs the world of the simple, on axes of function change."""
    fig, ax = plt.subplots(figsize=(8, 6))
    groups = [
        ("Losses\n(Part One)", -0.8, 0.55, "ch. 1-9"),
        ("Excesses\n(Part Two)", 0.8, 0.55, "ch. 10-14"),
        ("Transports\n(Part Three)", 0.55, -0.6, "ch. 15-20"),
        ("World of the Simple\n(Part Four)", -0.55, -0.6, "ch. 21-24"),
    ]
    ax.axhline(0, color="grey", lw=1)
    ax.axvline(0, color="grey", lw=1)
    for label, x, y, sub in groups:
        ax.scatter([x], [y], s=900, alpha=0.25)
        ax.text(x, y + 0.08, label, ha="center", va="center", fontsize=10)
        ax.text(x, y - 0.14, sub, ha="center", va="center", fontsize=8,
                color="dimgrey")
    ax.text(0.98, 0.02, "excess ->", transform=ax.transAxes, ha="right")
    ax.text(0.02, 0.02, "<- loss", transform=ax.transAxes, ha="left")
    ax.set_xlim(-1.3, 1.3)
    ax.set_ylim(-1.1, 1.1)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title("Deficit is not the whole story: loss, excess, transport, simplicity")
    path = os.path.join(HERE, "man_who_mistook_fig1_deficit_excess.png")
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    return path


def fig2_case_pipeline():
    """The case-reasoning pipeline: observe -> test -> hypothesise ->
    test in the world -> judge -> narrate."""
    steps = ["Observe\nthe person", "Test with\nordinary things",
             "Form a\nhypothesis", "Test in the\nreal habitat",
             "Judge the\nwhole", "Write the\ncase as a tale"]
    fig, ax = plt.subplots(figsize=(9, 3.2))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 3)
    ax.axis("off")
    for i, s in enumerate(steps):
        x = 0.4 + i * 1.95
        box = plt.Rectangle((x, 0.9), 1.6, 1.2, fc="#dde8f5", ec="#2c5f8a")
        ax.add_patch(box)
        ax.text(x + 0.8, 1.5, s, ha="center", va="center", fontsize=9)
        if i < len(steps) - 1:
            ax.annotate("", xy=(x + 1.95, 1.5), xytext=(x + 1.6, 1.5),
                        arrowprops=dict(arrowstyle="->", color="#2c5f8a"))
    ax.text(6, 2.6, "Case reasoning: a loop, not a label", ha="center",
            fontsize=12)
    ax.text(6, 0.4, "If the judgement step fails, go back to observation.",
            ha="center", fontsize=9, color="dimgrey")
    path = os.path.join(HERE, "man_who_mistook_fig2_case_pipeline.png")
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    return path


def fig3_memory_curve():
    """Schematic retention curve: recent minutes vanish, remote decades
    survive; the retrograde cut-off is sharp, not graded to zero."""
    minutes = [0, 1, 2, 5, 10, 30, 60, 240, 1440]
    retained = [1.0, 0.55, 0.30, 0.12, 0.05, 0.02, 0.01, 0.0, 0.0]
    years_back = [0, 1, 2, 5, 10, 20, 30, 40, 50, 60]
    reachable = [0, 0, 0, 0, 0, 0, 0.1, 0.5, 0.9, 1.0]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.6))
    a1.plot(minutes, retained, marker="o")
    a1.set_xlabel("minutes since the event")
    a1.set_ylabel("fraction retained")
    a1.set_title("New memory: gone in minutes")
    a1.set_ylim(-0.05, 1.1)
    a2.plot(years_back, reachable, marker="s", color="#8a2c2c")
    a2.set_xlabel("years before the cut-off")
    a2.set_ylabel("fraction reachable")
    a2.set_title("Old memory: a sharp cut-off, then intact")
    a2.set_ylim(-0.05, 1.1)
    fig.suptitle("Amnesia has two faces: anterograde loss + retrograde cut-off")
    path = os.path.join(HERE, "man_who_mistook_fig3_memory_curve.png")
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    return path


def fig4_compensation():
    """Substitution loops: a lost channel is replaced by another sense
    or by music / narrative, first deliberate, then automatic."""
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    boxes = [
        (0.5, 4.2, 2.6, 1.0, "LOST\nproprioception", "#f5dddd"),
        (3.9, 4.2, 2.6, 1.0, "SUBSTITUTE\nvision (watching)", "#ddf5dd"),
        (7.3, 4.2, 2.2, 1.0, "BECOMES\nautomatic", "#dde8f5"),
        (0.5, 1.6, 2.6, 1.0, "LOST\nvisual recognition", "#f5dddd"),
        (3.9, 1.6, 2.6, 1.0, "SUBSTITUTE\nmusic / movement", "#ddf5dd"),
        (7.3, 1.6, 2.2, 1.0, "BECOMES\nidentity", "#dde8f5"),
    ]
    for x, y, w, h, t, c in boxes:
        ax.add_patch(plt.Rectangle((x, y), w, h, fc=c, ec="grey"))
        ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=9)
    for y in (4.7, 2.1):
        ax.annotate("", xy=(3.9, y), xytext=(3.1, y),
                    arrowprops=dict(arrowstyle="->"))
        ax.annotate("", xy=(7.3, y), xytext=(6.5, y),
                    arrowprops=dict(arrowstyle="->"))
    ax.text(5, 5.7, "Compensation: the substitute is a new organ, not a crutch",
            ha="center", fontsize=11)
    ax.text(5, 0.9, "Rule: train the substitute until attention is free again.",
            ha="center", fontsize=9, color="dimgrey")
    path = os.path.join(HERE, "man_who_mistook_fig4_compensation.png")
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    return path


def fig5_judgement():
    """Classification vs judgement: two routes to 'knowing' a thing.
    The machine route classifies by features; the human route judges
    the whole in relation to the self."""
    cats = ["features\nlisted", "category\nnamed", "whole\nrecognised",
            "related to\nself", "judged in\ncontext"]
    machine = [9, 9, 2, 1, 1]
    human = [6, 7, 9, 9, 8]
    x = range(len(cats))
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.bar([i - 0.2 for i in x], machine, width=0.4, label="machine route")
    ax.bar([i + 0.2 for i in x], human, width=0.4, label="human route")
    ax.set_xticks(list(x))
    ax.set_xticklabels(cats, fontsize=9)
    ax.set_ylabel("score / 10")
    ax.set_ylim(0, 10.5)
    ax.set_title("Classification is not judgement")
    ax.legend()
    path = os.path.join(HERE, "man_who_mistook_fig5_judgement.png")
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    return path


# ---------------------------------------------------------------- main
def main():
    # Worked examples through the procedures (illustrative numbers only).
    print("agnosia battery (features 9/10, wholes 1/10):",
          agnosia_battery(9, 1))
    print("agnosia battery (features 8/10, wholes 8/10):",
          agnosia_battery(8, 8))
    print("memory continuity (retention 20s, cut-off 30y):",
          memory_continuity(20, 30))
    print("compensation (proprioception -> vision/hearing/pose):",
          compensation_map("proprioception",
                           {"vision": True, "hearing": True,
                            "posed_posture": False}))
    print("judgement check (classified, not judged):",
          judgment_check(True, False))
    print("confabulation scan:",
          confabulation_scan([("c1", True, True), ("c2", False, False),
                               ("c3", False, False), ("c4", True, False)]))
    paths = [fig1_deficit_excess(), fig2_case_pipeline(),
             fig3_memory_curve(), fig4_compensation(), fig5_judgement()]
    for p in paths:
        size = os.path.getsize(p)
        assert size > 5000, f"figure too small: {p} ({size} bytes)"
        print(f"OK {os.path.basename(p)}  {size} bytes")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
