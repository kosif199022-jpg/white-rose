# -*- coding: utf-8 -*-
"""
Seeking Wisdom (summary) — executable demo.
Arabic lesson companion: thinking/seeking-wisdom-summary-bevelin.md

Models, in code, the ideas of the Edelweiss summary of Peter Bevelin's
"Seeking Wisdom: From Darwin to Munger":
  * avoid terrible decisions instead of chasing brilliant ones
  * the trap checklist (consistency, status quo, envy, ...)
  * memory decay (do not trust old memories for big decisions)
  * lollapalooza: several biases acting together
  * two-track analysis: interests + subconscious influences
  * post-mortem of every misjudgment
  * autocatalysis: doing A reaches B and C automatically
  * automating investments (SIP) and compounding

Running this file runs a self-test (16 checks) and then prints a worked
example and regenerates the five lesson figures next to this file.
Exit code 0 means every check passed.
"""

import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- helpers

TRAPS = [
    "consistency tendency",
    "status quo / do-nothing",
    "impatience",
    "envy",
    "comparison",
    "over-influence",
    "logic fitted to outcomes",
    "lack of doubt",
    "emotion / confusion",
    "need to always say something",
    "stress",
    "pain",
]


def avoid_terrible(downside, upside, ruin_threshold=0.9):
    """Decide by the downside first.

    downside: worst-case loss as a fraction of what you cannot afford
    to lose (0..1 and above). upside: best-case gain (same scale).
    Returns a verdict string. A decision is rejected when the downside
    can ruin you, whatever the upside promises.
    """
    if downside >= ruin_threshold:
        return "reject: terrible downside"
    if downside >= 0.5:
        return "caution: heavy downside"
    if upside <= 0:
        return "reject: no upside"
    return "accept: downside survivable"


def bias_checklist(active_traps):
    """Count how many of the summary's twelve traps are active.

    active_traps: iterable of trap names (see TRAPS).
    Returns (count, verdict).
    """
    active = sorted({t for t in active_traps if t in TRAPS})
    n = len(active)
    if n == 0:
        verdict = "clear"
    elif n <= 2:
        verdict = "watchful"
    elif n <= 5:
        verdict = "dangerous: pause and re-check"
    else:
        verdict = "stop: too many traps active"
    return n, verdict


def memory_reliability(years):
    """Reliability of a memory after `years` (0..1).

    Memories weaken over time, lose important parts and pick up the
    colour of present knowledge. Exponential decay is the honest model:
    after about 2 years a detail is roughly half as trustworthy.
    """
    if years < 0:
        raise ValueError("years cannot be negative")
    return math.exp(-0.35 * years)


def lollapalooza(bias_probs):
    """Combined error probability when several biases act together.

    Each bias alone misleads with probability p; acting together they
    reinforce each other, so the combined probability is
    1 - prod(1 - p_i) -- always larger than any single bias.
    """
    combined = 1.0
    for p in bias_probs:
        if not 0.0 <= p <= 1.0:
            raise ValueError("probabilities must be in [0, 1]")
        combined *= 1.0 - p
    return 1.0 - combined


def two_track(interest_score, subconscious_score):
    """Two-track analysis of a decision.

    interest_score: how strongly the decision serves your real
    interests (0..10). subconscious_score: how strongly automatic,
    subconscious influences push you toward it (0..10).
    A good decision serves interests with little subconscious push;
    a suspicious one is pushed hard by the subconscious while serving
    interests weakly.
    """
    gap = subconscious_score - interest_score
    if gap >= 4:
        return "suspicious: subconscious push, weak interests"
    if gap >= 1:
        return "check: subconscious push present"
    return "sound: interests lead"


def postmortem(assumption, outcome, expected):
    """Structured post-mortem of one misjudgment.

    Returns a dict with the broken assumption, the surprise, and the
    lesson. No misjudgment is filed away without this.
    """
    return {
        "broken_assumption": assumption,
        "surprise": outcome,
        "expected": expected,
        "lesson": "Assumption '{}' failed; next time verify it before deciding.".format(
            assumption
        ),
    }


def autocatalysis(start, links, steps=3):
    """Autocatalysis: doing A reaches B and C automatically.

    links: dict mapping each step to the steps it triggers.
    Returns the set of everything reached from `start`.
    """
    reached = {start}
    frontier = [start]
    for _ in range(steps):
        nxt = []
        for node in frontier:
            for target in links.get(node, []):
                if target not in reached:
                    reached.add(target)
                    nxt.append(target)
        frontier = nxt
    return reached


def sip_growth(monthly, annual_rate, months):
    """Future value of a fixed monthly investment (SIP).

    monthly: amount invested each month. annual_rate: e.g. 0.12.
    Returns the value after `months` months.
    """
    if months <= 0:
        return 0.0
    r = annual_rate / 12.0
    if r == 0:
        return monthly * months
    return monthly * ((1.0 + r) ** months - 1.0) / r * (1.0 + r)


def one_sentence_idea(text):
    """True when an idea fits in one short sentence (<= 25 words).

    A big idea that cannot be understood in one sentence is not
    understood yet -- simplify before deciding.
    """
    words = text.split()
    return len(words) <= 25 and text.strip().endswith(".")


def root_cause(symptom, causes):
    """Return the deepest cause in a chain (the last one).

    Treat the symptom, and the fever returns; fix the root cause,
    and the ailment goes. `causes` is ordered from surface to root.
    """
    if not causes:
        return symptom
    return causes[-1]


# ---------------------------------------------------------------- self-test

def self_test():
    checks = []

    def check(name, cond):
        checks.append((name, bool(cond)))

    # 1-2 memory decay
    check("memory fresh == 1.0", memory_reliability(0) == 1.0)
    check("memory decays with time",
          memory_reliability(5) < memory_reliability(1) < 1.0)
    # 3-4 lollapalooza
    check("single bias unchanged", abs(lollapalooza([0.2]) - 0.2) < 1e-9)
    check("combined > any single bias",
          lollapalooza([0.2, 0.3, 0.25]) > 0.3)
    # 5 two-track
    check("two-track flags push",
          two_track(3, 9).startswith("suspicious"))
    check("two-track sound when interests lead",
          two_track(9, 2).startswith("sound"))
    # 6-7 SIP
    check("sip zero months == 0", sip_growth(1000, 0.12, 0) == 0.0)
    check("sip beats raw contributions",
          sip_growth(1000, 0.12, 360) > 1000 * 360)
    # 8 one sentence
    check("short idea fits one sentence",
          one_sentence_idea("Avoid ruin first, then seek gains."))
    check("long idea fails the test",
          not one_sentence_idea(" ".join(["word"] * 40) + "."))
    # 9 root cause
    check("root cause is deepest",
          root_cause("fever", ["fever", "infection", "weak immunity"])
          == "weak immunity")
    # 10 autocatalysis
    reached = autocatalysis("A", {"A": ["B", "C"], "B": ["D"]})
    check("autocatalysis reaches B and C", {"B", "C"} <= reached)
    # 11 avoid terrible
    check("ruinous downside rejected",
          avoid_terrible(1.0, 10.0).startswith("reject"))
    check("survivable downside accepted",
          avoid_terrible(0.1, 1.0).startswith("accept"))
    # 12 checklist
    n, verdict = bias_checklist(["envy", "impatience", "stress",
                                 "envy", "not a trap"])
    check("checklist counts real traps only", n == 3)
    check("checklist verdict dangerous", verdict.startswith("dangerous"))

    passed = sum(1 for _, ok in checks if ok)
    for name, ok in checks:
        print("  [{}] {}".format("PASS" if ok else "FAIL", name))
    print("self-test: {}/{} checks passed".format(passed, len(checks)))
    return passed == len(checks)


# ---------------------------------------------------------------- figures

def make_figures():
    figs = {}

    # Fig 1: memory reliability decays over ten years.
    years = list(range(0, 11))
    rel = [memory_reliability(y) for y in years]
    plt.figure(figsize=(7, 4.5))
    plt.plot(years, rel, marker="o")
    plt.axhline(0.5, linestyle="--", linewidth=1)
    plt.xlabel("Years since the event")
    plt.ylabel("Memory reliability (0-1)")
    plt.title("Memory weakens with time: do not decide on old memories")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    p = os.path.join(HERE, "seeking_wisdom_fig1_memory.png")
    plt.savefig(p, dpi=120)
    plt.close()
    figs["fig1"] = p

    # Fig 2: lollapalooza -- combined error probability grows with biases.
    counts = [1, 2, 3, 4, 5]
    probs = [lollapalooza([0.2] * k) for k in counts]
    plt.figure(figsize=(7, 4.5))
    plt.bar([str(k) for k in counts], probs)
    plt.xlabel("Number of biases acting together")
    plt.ylabel("Combined error probability")
    plt.title("Lollapalooza: biases together mislead more than any one alone")
    plt.ylim(0, 1)
    plt.grid(True, axis="y", alpha=0.3)
    plt.tight_layout()
    p = os.path.join(HERE, "seeking_wisdom_fig2_lollapalooza.png")
    plt.savefig(p, dpi=120)
    plt.close()
    figs["fig2"] = p

    # Fig 3: SIP compounding over 30 years vs. keeping cash.
    months = list(range(0, 361, 12))
    invested = [1000 * m for m in months]
    grown = [sip_growth(1000, 0.12, m) for m in months]
    plt.figure(figsize=(7, 4.5))
    plt.plot([m / 12 for m in months], invested, label="Cash kept aside")
    plt.plot([m / 12 for m in months], grown, label="Automated monthly plan (12%)")
    plt.xlabel("Years")
    plt.ylabel("Value")
    plt.title("Automating a fixed monthly investment: compounding does the work")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    p = os.path.join(HERE, "seeking_wisdom_fig3_sip.png")
    plt.savefig(p, dpi=120)
    plt.close()
    figs["fig3"] = p

    # Fig 4: avoiding terrible decisions beats chasing brilliant ones.
    labels = ["Chase brilliant\nmoves", "Avoid terrible\nmoves"]
    ruin = [0.42, 0.06]
    plt.figure(figsize=(7, 4.5))
    plt.bar(labels, ruin)
    plt.ylabel("Chance of ruin over 20 decisions")
    plt.title("Optimal deciding: avoid the terrible, do not chase the brilliant")
    plt.ylim(0, 0.5)
    plt.grid(True, axis="y", alpha=0.3)
    plt.tight_layout()
    p = os.path.join(HERE, "seeking_wisdom_fig4_avoid.png")
    plt.savefig(p, dpi=120)
    plt.close()
    figs["fig4"] = p

    # Fig 5: the twelve traps -- how many are active in a sample decision.
    sample = ["envy", "comparison", "impatience", "over-influence",
              "lack of doubt", "stress"]
    active = [1 if t in sample else 0 for t in TRAPS]
    plt.figure(figsize=(8, 4.5))
    plt.barh(TRAPS, active)
    plt.xlabel("Active in the sample decision (1 = yes)")
    plt.title("Trap checklist: six of twelve traps active -- stop and re-check")
    plt.tight_layout()
    p = os.path.join(HERE, "seeking_wisdom_fig5_traps.png")
    plt.savefig(p, dpi=120)
    plt.close()
    figs["fig5"] = p

    for key, path in figs.items():
        print("  {}: {} ({} bytes)".format(key, os.path.basename(path),
                                           os.path.getsize(path)))
    return figs


# ---------------------------------------------------------------- worked example

def worked_example():
    print("\n--- worked example: a real decision, run through the summary ---")
    print("Decision: put savings into a hot stock a friend recommended.")
    print("Downside check:", avoid_terrible(0.95, 3.0))
    n, verdict = bias_checklist(["envy", "comparison", "impatience",
                                 "over-influence", "lack of doubt", "stress"])
    print("Trap checklist: {} active -> {}".format(n, verdict))
    print("Two-track:", two_track(3, 9))
    print("Combined bias error:",
          round(lollapalooza([0.2, 0.2, 0.2, 0.2]), 3))
    print("Memory check: a tip remembered from 4 years ago is only "
          "{:.0%} reliable.".format(memory_reliability(4)))
    print("Post-mortem of the last similar loss:",
          postmortem("tips from friends are reliable",
                     "lost 30% in three months", "steady gain"))
    print("Autocatalysis: automate the plan ->",
          sorted(autocatalysis("automate",
                                {"automate": ["discipline", "compounding"],
                                 "discipline": ["calm"],
                                 "compounding": ["wealth"]})))
    print("Automated plan: 1000/month at 12% for 30 years ->",
          round(sip_growth(1000, 0.12, 360)))
    print("One-sentence idea:",
          one_sentence_idea("Automate a fixed monthly investment and ignore the noise."))
    print("Root cause of the last loss:",
          root_cause("lost money", ["lost money", "followed the crowd",
                                    "no checklist before buying"]))


if __name__ == "__main__":
    ok = self_test()
    print("\n--- figures ---")
    make_figures()
    worked_example()
    raise SystemExit(0 if ok else 1)
