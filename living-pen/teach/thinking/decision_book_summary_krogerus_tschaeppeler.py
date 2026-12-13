#!/usr/bin/env python3
"""The Decision Book (Bookey summary) - executable decision toolkit.

Companion to the lesson teach/thinking/decision-book-summary-krogerus-tschaeppeler.md.
Own code, written for this lesson from the Bookey summary of the book by
Mikael Krogerus and Roman Tschappeler (Scribd doc 842556617).
No code copied from any source.

Implements the summary's models as executable procedures:
  1. Eisenhower matrix   - urgent vs important quadrants.
  2. SWOT analysis       - strengths / weaknesses / opportunities / threats.
  3. BCG box             - Cash Cows, Stars, Question Marks, Dogs.
  4. Project portfolio   - keep what teaches AND advances the goal.
  5. Whitmore goals      - final goals vs performance goals.
  6. Rubber band         - holding forces vs pulling forces.
  7. Flow model          - challenge vs skill balance.
  8. Johari window       - four quadrants of self-knowledge.
  9. Cognitive dissonance - change behaviour or attitude, never justify.
 10. Hype cycle          - five phases of enthusiasm.
 11. Swiss cheese        - layered defences, aligned holes breach.
 12. Conflict resolution - six approaches, consensus wins.
 13. Drexler-Sibbet      - seven team stages. The summary names three
                           questions, but only the first is tied to a
                           stage (stage 1); the other two are kept as an
                           unnumbered list, NOT mapped to stages 2-3 -
                           in the model they belong to stages 4 and 7.
                           The other four questions are NOT invented
                           here - see the lesson honesty note.
 14. Hersey-Blanchard    - four leadership styles by competence/motivation.
 15. Pareto              - the 80/20 cut.

Run:  python3 decision_book_summary_krogerus_tschaeppeler.py
Writes 5 PNG figures next to this file and prints a worked example.
"""

from __future__ import annotations

import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


# ------------------------------------------------------------------ Eisenhower
def eisenhower(urgent: bool, important: bool) -> str:
    """Quadrant name for one task. Do important-not-urgent first."""
    if urgent and important:
        return "do now"
    if (not urgent) and important:
        return "schedule"
    if urgent and (not important):
        return "delegate"
    return "delete"


# ------------------------------------------------------------------ SWOT
def swot_assess(strengths, weaknesses, opportunities, threats) -> dict:
    """Score a project: each list holds short strings. Returns a verdict."""
    s, w, o, t = (len(strengths), len(weaknesses),
                  len(opportunities), len(threats))
    net = (s + o) - (w + t)
    if net >= 3 and s >= 2 and o >= 1:
        verdict = "go: strengths and openings outweigh the risks"
    elif net <= -2:
        verdict = "stop or redesign: weaknesses and threats dominate"
    else:
        verdict = "proceed with caution: fix one weakness first"
    return {"strengths": s, "weaknesses": w, "opportunities": o,
            "threats": t, "net": net, "verdict": verdict}


# ------------------------------------------------------------------ BCG box
def bcg(growth: float, share: float) -> str:
    """growth/share are 0..1. High growth >= 0.5, high share >= 0.5."""
    if growth >= 0.5 and share >= 0.5:
        return "Star"
    if growth < 0.5 and share >= 0.5:
        return "Cash Cow"
    if growth >= 0.5 and share < 0.5:
        return "Question Mark"
    return "Dog"


# ------------------------------------------------------------------ portfolio
def portfolio(projects):
    """projects: list of dicts with 'name', 'learning' (0..1), 'goal' (0..1).

    Keep what teaches AND advances the goal; drop what does neither.
    """
    keep, review, drop = [], [], []
    for p in projects:
        if p["learning"] >= 0.5 and p["goal"] >= 0.5:
            keep.append(p["name"])
        elif p["learning"] < 0.3 and p["goal"] < 0.3:
            drop.append(p["name"])
        else:
            review.append(p["name"])
    return {"keep": keep, "review": review, "drop": drop}


# ------------------------------------------------------------------ Whitmore
def whitmore_goal(kind: str) -> str:
    """'final' = the outcome (run a marathon); 'performance' = the daily
    behaviour that gets you there (jog 30 minutes a day)."""
    if kind == "final":
        return "final goal: the outcome you want, stated once, simply"
    if kind == "performance":
        return "performance goal: the repeatable behaviour, measured daily"
    raise ValueError("kind must be 'final' or 'performance'")


# ------------------------------------------------------------------ rubber band
def rubber_band(holding: float, pulling: float) -> dict:
    """holding = what keeps them back, pulling = what draws them forward
    (both 0..10). Positive net means the pull wins."""
    net = pulling - holding
    if net >= 3:
        advice = "go: the pull is clearly stronger"
    elif net <= -3:
        advice = "stay: the hold is clearly stronger"
    else:
        advice = "undecided: name one more force on each side"
    return {"holding": holding, "pulling": pulling, "net": net,
            "advice": advice}


# ------------------------------------------------------------------ flow
def flow_state(challenge: float, skill: float) -> str:
    """challenge/skill are 0..10. Flow needs both high and balanced."""
    if abs(challenge - skill) <= 1.5 and challenge >= 6:
        return "flow"
    if challenge > skill + 1.5:
        return "anxiety"
    if skill > challenge + 1.5:
        return "boredom"
    return "apathy"


# ------------------------------------------------------------------ Johari
def johari(known_to_self: bool, known_to_others: bool) -> str:
    """Four quadrants of the Johari window."""
    if known_to_self and known_to_others:
        return "open: known and shared"
    if known_to_self and not known_to_others:
        return "hidden: known but not shared"
    if (not known_to_self) and known_to_others:
        return "blind spot: others see it, you do not"
    return "unknown: hidden from self and others"


# ------------------------------------------------------------------ dissonance
def dissonance(behaviour: str, belief: str) -> str:
    """When action contradicts belief, change the behaviour or the belief.
    Self-justification is the trap, never the cure."""
    return ("dissonance: behaviour (%s) contradicts belief (%s); "
            "change one of them, do not justify the gap"
            % (behaviour, belief))


# ------------------------------------------------------------------ hype cycle
HYPE_PHASES = ["trigger", "peak of inflated expectations",
               "trough of disillusionment", "slope of enlightenment",
               "plateau of productivity"]


def hype_phase(t: float) -> str:
    """t is 0..1 along the adoption curve."""
    idx = min(int(t * len(HYPE_PHASES)), len(HYPE_PHASES) - 1)
    return HYPE_PHASES[idx]


# ------------------------------------------------------------------ Swiss cheese
def swiss_cheese(hole_rates) -> float:
    """hole_rates: per-layer probability that a hole is open (0..1).
    A breach needs holes to align across ALL layers."""
    p = 1.0
    for r in hole_rates:
        p *= r
    return p


# ------------------------------------------------------------------ conflict
CONFLICT_APPROACHES = ["escape", "fight", "give up",
                       "evade responsibility", "compromise", "consensus"]


def conflict(approach: str) -> str:
    if approach not in CONFLICT_APPROACHES:
        raise ValueError("unknown approach: %s" % approach)
    if approach == "consensus":
        return "consensus: win-win, the aim of the model"
    if approach == "compromise":
        return "compromise: both sides give something up"
    return "%s: one-sided, use only when consensus is impossible" % approach


# ------------------------------------------------------------------ Drexler-Sibbet
# The summary names three questions, but only the first is tied to a
# stage (stage 1, "Why am I here?"). The other two questions are kept
# here as an UNNUMBERED list: in the Drexler-Sibbet model "How will we
# do it?" belongs to stage 4 (Commitment) and "Why continue?" to stage 7
# (Renewal), so mapping them to stages 2 and 3 would be wrong. The
# questions of the other stages are NOT invented here (see the lesson
# honesty note).
DREXLER_SIBBET_KNOWN = {
    1: "Why am I here?",
}

DREXLER_SIBBET_KNOWN_QUESTIONS = [
    "How will we do it?",
    "Why continue?",
]


def drexler_sibbet(stage: int) -> str:
    if stage in DREXLER_SIBBET_KNOWN:
        return DREXLER_SIBBET_KNOWN[stage]
    return "stage %d: question not given in the summary - ask the team" % stage


# ------------------------------------------------------------------ Hersey-Blanchard
def hersey_blanchard(competence: float, motivation: float) -> str:
    """competence/motivation are 0..1. Four styles, matched to development."""
    if competence < 0.5 and motivation < 0.5:
        return "instructing"
    if competence < 0.5 and motivation >= 0.5:
        return "coaching"
    if competence >= 0.5 and motivation < 0.5:
        return "supporting"
    return "delegating"


# ------------------------------------------------------------------ Pareto
def pareto(efforts):
    """efforts: list of (name, result). Returns the top fifth by result."""
    ranked = sorted(efforts, key=lambda e: e[1], reverse=True)
    n = max(1, len(ranked) // 5)
    return [name for name, _ in ranked[:n]]


# ------------------------------------------------------------------ figures
def _fig_eisenhower(path):
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axvline(5, color="black", lw=1)
    ax.axhline(5, color="black", lw=1)
    boxes = [(7.5, 7.5, "DO NOW\nurgent + important", "#c0392b"),
             (2.5, 7.5, "SCHEDULE\nimportant,\nnot urgent", "#27ae60"),
             (7.5, 2.5, "DELEGATE\nurgent,\nnot important", "#f39c12"),
             (2.5, 2.5, "DELETE\nneither", "#7f8c8d")]
    for x, y, label, color in boxes:
        ax.add_patch(plt.Rectangle((x - 2.4, y - 2.0), 4.8, 4.0,
                                   facecolor=color, alpha=0.25,
                                   edgecolor=color))
        ax.text(x, y, label, ha="center", va="center", fontsize=10)
    ax.set_xlabel("urgent ->")
    ax.set_ylabel("important ->")
    ax.set_title("Eisenhower matrix: do the important before it is urgent")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def _fig_bcg(path):
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axvline(5, color="black", lw=1)
    ax.axhline(5, color="black", lw=1)
    boxes = [(7.5, 7.5, "STAR\nhigh growth\n high share", "#27ae60"),
             (2.5, 7.5, "CASH COW\nlow growth\n high share", "#2980b9"),
             (7.5, 2.5, "QUESTION MARK\nhigh growth\n low share", "#f39c12"),
             (2.5, 2.5, "DOG\nlow growth\n low share", "#7f8c8d")]
    for x, y, label, color in boxes:
        ax.add_patch(plt.Rectangle((x - 2.4, y - 2.0), 4.8, 4.0,
                                   facecolor=color, alpha=0.25,
                                   edgecolor=color))
        ax.text(x, y, label, ha="center", va="center", fontsize=10)
    ax.set_xlabel("market share ->")
    ax.set_ylabel("market growth ->")
    ax.set_title("BCG box: where to put the next coin")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def _fig_swot(path):
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axvline(5, color="black", lw=1)
    ax.axhline(5, color="black", lw=1)
    boxes = [(2.5, 7.5, "STRENGTHS\ninside, helpful", "#27ae60"),
             (7.5, 7.5, "WEAKNESSES\ninside, harmful", "#c0392b"),
             (2.5, 2.5, "OPPORTUNITIES\noutside, helpful", "#2980b9"),
             (7.5, 2.5, "THREATS\noutside, harmful", "#f39c12")]
    for x, y, label, color in boxes:
        ax.add_patch(plt.Rectangle((x - 2.4, y - 2.0), 4.8, 4.0,
                                   facecolor=color, alpha=0.25,
                                   edgecolor=color))
        ax.text(x, y, label, ha="center", va="center", fontsize=10)
    ax.set_title("SWOT: inside vs outside, helpful vs harmful")
    ax.set_xticks([])
    ax.set_yticks([])
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def _fig_flow(path):
    xs = [i * 0.5 for i in range(21)]
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.fill_between(xs, [max(0, x - 1.5) for x in xs],
                    [min(10, x + 1.5) for x in xs],
                    color="#27ae60", alpha=0.25, label="flow channel")
    ax.plot(xs, xs, color="#27ae60", lw=2)
    ax.text(7.6, 8.6, "FLOW", fontsize=13, color="#1e8449")
    ax.text(1.0, 8.6, "ANXIETY\nchallenge > skill", fontsize=10,
            color="#c0392b")
    ax.text(7.6, 1.2, "BOREDOM\nskill > challenge", fontsize=10,
            color="#7f8c8d")
    ax.text(1.0, 1.2, "APATHY\nboth low", fontsize=10, color="#7f8c8d")
    ax.scatter([8.0], [8.0], color="#1e8449", s=60, zorder=5)
    ax.set_xlabel("skill ->")
    ax.set_ylabel("challenge ->")
    ax.set_title("Flow: high challenge, high skill, in balance")
    ax.legend(loc="upper left")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def _hype_y(x):
    """Illustrative hype-curve value at t in 0..1 (NOT measured data)."""
    return (math.exp(-((x - 0.15) ** 2) / 0.004) * 0.9
            - math.exp(-((x - 0.4) ** 2) / 0.01) * 0.55
            + 0.35 * x + 0.25)


def _fig_hype(path):
    xs = [i * 0.01 for i in range(101)]
    ys = [_hype_y(x) for x in xs]
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(xs, ys, color="#8e44ad", lw=2)
    ax.set_xlim(0, 1)
    ax.set_ylim(-0.3, 1.5)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
    # Staggered annotations: alternate above/below the curve so no two
    # labels overlap. (x, label, vertical offset in points, ha)
    marks = [(0.15, "trigger", (0, 14), "center"),
             (0.22, "peak of inflated\nexpectations", (0, 34), "center"),
             (0.42, "trough of\ndisillusionment", (0, 14), "center"),
             (0.68, "slope of\nenlightenment", (0, 14), "center"),
             (0.92, "plateau of\nproductivity", (0, -30), "center")]
    for x, label, offset, ha in marks:
        y = _hype_y(x)
        ax.scatter([x], [y], color="#8e44ad", s=40, zorder=5)
        ax.annotate(label, (x, y), textcoords="offset points",
                    xytext=offset, ha=ha, fontsize=8)
    ax.set_xlabel("time ->")
    ax.set_ylabel("expectations ->")
    ax.set_title("Hype cycle: do not buy at the peak of excitement")
    fig.tight_layout()
    fig.text(0.5, 0.01, "illustrative curve \u2014 not measured data",
             ha="center", fontsize=8, style="italic")
    fig.savefig(path, dpi=120)
    plt.close(fig)


def make_figures():
    paths = {
        "eisenhower": os.path.join(HERE, "decision_book_fig1_eisenhower.png"),
        "bcg": os.path.join(HERE, "decision_book_fig2_bcg.png"),
        "swot": os.path.join(HERE, "decision_book_fig3_swot.png"),
        "flow": os.path.join(HERE, "decision_book_fig4_flow.png"),
        "hype": os.path.join(HERE, "decision_book_fig5_hype.png"),
    }
    _fig_eisenhower(paths["eisenhower"])
    _fig_bcg(paths["bcg"])
    _fig_swot(paths["swot"])
    _fig_flow(paths["flow"])
    _fig_hype(paths["hype"])
    return paths


# ------------------------------------------------------------------ self-test
def self_test():
    checks = []

    def check(name, got, want):
        ok = got == want
        checks.append((name, ok, got, want))
        return ok

    check("eisenhower do-now", eisenhower(True, True), "do now")
    check("eisenhower schedule", eisenhower(False, True), "schedule")
    check("eisenhower delegate", eisenhower(True, False), "delegate")
    check("eisenhower delete", eisenhower(False, False), "delete")
    check("bcg star", bcg(0.8, 0.8), "Star")
    check("bcg cash cow", bcg(0.2, 0.8), "Cash Cow")
    check("bcg question mark", bcg(0.8, 0.2), "Question Mark")
    check("bcg dog", bcg(0.2, 0.2), "Dog")
    check("flow", flow_state(8, 8), "flow")
    check("flow anxiety", flow_state(9, 4), "anxiety")
    check("flow boredom", flow_state(3, 9), "boredom")
    check("johari open", johari(True, True), "open: known and shared")
    check("johari blind", johari(False, True),
          "blind spot: others see it, you do not")
    check("rubber band go", rubber_band(2, 8)["advice"],
          "go: the pull is clearly stronger")
    check("swiss cheese aligns", abs(swiss_cheese([0.5, 0.5, 0.5]) - 0.125) < 1e-9,
          True)
    check("conflict consensus", conflict("consensus"),
          "consensus: win-win, the aim of the model")
    check("hersey delegating", hersey_blanchard(0.9, 0.9), "delegating")
    check("hersey instructing", hersey_blanchard(0.2, 0.2), "instructing")
    check("pareto top fifth",
          pareto([("a", 10), ("b", 9), ("c", 8), ("d", 7), ("e", 6),
                  ("f", 5), ("g", 4), ("h", 3), ("i", 2), ("j", 1)]),
          ["a", "b"])
    check("hype peak", hype_phase(0.22), "peak of inflated expectations")
    check("drexler stage 1", drexler_sibbet(1), "Why am I here?")
    check("drexler stage 4 honest",
          drexler_sibbet(4).startswith("stage 4: question not given"),
          True)
    check("drexler stage 7 honest",
          drexler_sibbet(7).startswith("stage 7: question not given"),
          True)
    check("drexler unknown stage honest",
          drexler_sibbet(5).startswith("stage 5: question not given"),
          True)
    check("drexler known questions unnumbered",
          DREXLER_SIBBET_KNOWN_QUESTIONS,
          ["How will we do it?", "Why continue?"])
    check("whitmore final", whitmore_goal("final"),
          "final goal: the outcome you want, stated once, simply")
    sw = swot_assess(["team", "cash"], ["slow"], ["new market"], ["rival"])
    check("swot verdict", sw["verdict"],
          "proceed with caution: fix one weakness first")
    pf = portfolio([{"name": "course", "learning": 0.9, "goal": 0.8},
                    {"name": "busywork", "learning": 0.1, "goal": 0.1}])
    check("portfolio keep/drop", (pf["keep"], pf["drop"]),
          (["course"], ["busywork"]))

    passed = sum(1 for _, ok, _, _ in checks if ok)
    for name, ok, got, want in checks:
        status = "PASS" if ok else "FAIL"
        print("[%s] %s (got=%r want=%r)" % (status, name, got, want))
    print("self-test: %d/%d checks passed" % (passed, len(checks)))
    return passed == len(checks)


# ------------------------------------------------------------------ worked example
def worked_example():
    print("\n--- worked example: launch a small drawing course ---")
    tasks = [("answer angry client email", True, False),
             ("design the course syllabus", False, True),
             ("pay the electricity bill", True, True),
             ("scroll feeds", False, False)]
    for name, urgent, important in tasks:
        print("task %-28s -> %s" % (name, eisenhower(urgent, important)))
    print("BCG of three offers: book(0.3,0.9)=%s, app(0.8,0.2)=%s, "
          "merch(0.1,0.1)=%s" % (bcg(0.3, 0.9), bcg(0.8, 0.2),
                                 bcg(0.1, 0.1)))
    print("flow at challenge 8, skill 8: %s" % flow_state(8, 8))
    print("flow at challenge 9, skill 4: %s" % flow_state(9, 4))
    print("rubber band: holding 7, pulling 8 -> %s"
          % rubber_band(7, 8)["advice"])
    print("team member (competence 0.8, motivation 0.3): %s"
          % hersey_blanchard(0.8, 0.3))
    print("four cheese layers at 0.4 each: breach chance %.3f"
          % swiss_cheese([0.4, 0.4, 0.4, 0.4]))
    print("dissonance: %s" % dissonance("smoking", "health matters"))
    print("hype at t=0.22: %s" % hype_phase(0.22))


def main():
    ok = self_test()
    worked_example()
    paths = make_figures()
    for name, path in paths.items():
        print("figure %-10s -> %s (%d bytes)"
              % (name, os.path.basename(path), os.path.getsize(path)))
    print("demo exit: %s" % ("0 - all checks passed" if ok else "1 - FAILED"))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
