#!/usr/bin/env python3
"""Reasoning drills from Bradley & Price, *Critical Thinking* (2016).

Dependency-free Python drills implementing the book's own machinery, in our
own code (not the book's text):

- Ch 4/5: classify statements (fact / inference / judgement / opinion),
  inductive vs deductive checks.
- Ch 9: conditional logic — converse / inverse / contrapositive, and the
  necessary-vs-sufficient four-way classification.
- Ch 8: the five-step problem solver (identify, analyse, options, pick, act).
- Ch 11: weighted cost-benefit decision scoring.
- Ch 13: group decisions — win-win test, consensus check.
- Ch 14: Socratic five-bucket questions + Bloom-taxonomy question ladder.
- Ch 15: brain drills — ask-why tracker, novelty checklist.

Usage:
    python3 critical_thinking_bradley_price.py --test   # self-checks
    python3 critical_thinking_bradley_price.py --demo   # worked examples
    python3 critical_thinking_bradley_price.py --claim "If it rains, the match is cancelled."
"""

import argparse
import itertools
import sys

# ---------------------------------------------------------------- Ch 4: statements

FACT_MARKERS = (" is ", " are ", " was ", " were ", " has ", " have ")
OPINION_MARKERS = (
    "best", "worst", "should", "ought", "beautiful", "terrible", "great",
    "awful", "love", "hate", "i think", "in my opinion", "probably",
)
INFERENCE_MARKERS = ("must have", "therefore", "so ", "likely", "must be",
                     "probably", "seems", "suggests")
JUDGEMENT_MARKERS = ("did not", "failed", "because he", "because she",
                     "must have been")


def classify_statement(text):
    """Sort a sentence into fact / inference / judgement / opinion (Ch 4).

    Heuristic, not proof: the book's own point is that the categories are
    distinguished by *verifiability*, and a drill can only flag the wording.
    Returns (label, reason).
    """
    t = text.strip().lower()
    if any(m in t for m in OPINION_MARKERS):
        return ("opinion", "value word or personal stance — true for the speaker, not checkable as fact")
    if any(m in t for m in JUDGEMENT_MARKERS):
        return ("judgement", "explains a person's behaviour with an unverified cause")
    if any(m in t for m in INFERENCE_MARKERS):
        return ("inference", "draws a conclusion from earlier results — points toward a fact, is not one")
    if any(m in t for m in FACT_MARKERS):
        return ("fact", "states something verifiable, independent of who says it")
    return ("unclear", "no marker found — ask: can this be checked without the speaker?")


# ---------------------------------------------------------------- Ch 5: induction

def inductive_check(observations, generalisation):
    """Test a generalisation against its observations (Ch 5).

    observations: list of (case, has_property) pairs.
    Returns a dict: support rate, verdict, warning.
    The book's own example — "this tree has a shadow" -> "all trees have
    shadows" — generalises from one case; the drill flags exactly that.
    """
    n = len(observations)
    if n == 0:
        return {"n": 0, "support": None, "verdict": "no evidence",
                "warning": "A generalisation with zero observations is a guess."}
    positives = sum(1 for _, ok in observations if ok)
    support = positives / n
    if n < 3:
        verdict = "too thin — generalising from %d case(s) is the book's tree-shadow error" % n
    elif support == 1.0:
        verdict = "supported so far — but induction never proves; one counterexample kills it"
    elif support >= 0.5:
        verdict = "mixed evidence — the generalisation is shaky; look for the differing cases"
    else:
        verdict = "evidence runs against the generalisation — drop or narrow it"
    return {"n": n, "support": support, "verdict": verdict,
            "warning": "Leaving out facts or adding new ones changes the conclusion."}


# ---------------------------------------------------------------- Ch 9: conditionals

def conditional_forms(premise, conclusion):
    """The four forms of 'If P then Q' (Ch 9) and which are guaranteed true.

    Only the contrapositive is always true given the original. The converse
    and the inverse are the classic traps (the book's ruined-camera example).
    """
    return {
        "original": ("If %s, then %s." % (premise, conclusion), True,
                     "given"),
        "converse": ("If %s, then %s." % (conclusion, premise), False,
                     "NOT guaranteed — the result can happen another way"),
        "inverse": ("If not %s, then not %s." % (premise, conclusion), False,
                    "NOT guaranteed — avoiding one cause does not avoid all causes"),
        "contrapositive": ("If not %s, then not %s." % (conclusion, premise), True,
                           "always true if the original is — the only safe transform"),
    }


def truth_table(premise, conclusion):
    """Full truth table for P -> Q, with the converse/inverse/contrapositive."""
    rows = []
    for p, q in itertools.product([True, False], repeat=2):
        rows.append({
            "P": p, "Q": q,
            "P->Q": (not p) or q,
            "converse Q->P": (not q) or p,
            "inverse ~P->~Q": p or (not q),
            "contrapositive ~Q->~P": q or (not p),
        })
    return rows


def necessary_sufficient(condition_holds_when_result, result_holds_when_condition):
    """Classify a condition (Ch 9) from two observed directions.

    condition_holds_when_result: whenever the result happens, was the
        condition present? (result => condition: condition is necessary)
    result_holds_when_condition: whenever the condition happens, does the
        result follow? (condition => result: condition is sufficient)
    Returns one of the book's four boxes.
    """
    necessary = condition_holds_when_result
    sufficient = result_holds_when_condition
    if necessary and sufficient:
        return "necessary AND sufficient — the condition and the result always go together"
    if necessary and not sufficient:
        return "necessary but NOT sufficient — required, but other causes can still break it (camera kept dry can still be dropped)"
    if sufficient and not necessary:
        return "sufficient but NOT necessary — guarantees the result, but the result can happen another way (dropping in water ruins it; so does a car)"
    return "neither necessary nor sufficient — irrelevant to the result (the camera being brown)"


# ---------------------------------------------------------------- Ch 8: problem solving

PROBLEM_STEPS = [
    "1. Identify the problem — state the gist; check there is a real problem, not a misunderstanding.",
    "2. Analyse the problem — size, intensity, and whether you can solve it alone or need help.",
    "3. Generate plausible solutions — brainstorm; two heads beat trial-and-error.",
    "4. Pick the best option — weigh each against the circumstances; no one prescription fits all.",
    "5. Act — implement, or explicitly decide to do nothing and say why. 'Case closed' needs reasons.",
]


def solve_problem(problem, options):
    """Run the book's five steps over a problem with candidate options.

    options: list of dicts {name, pros: [...], cons: [...]}.
    Returns a dict with the steps and a scored ranking.
    """
    scored = []
    for opt in options:
        score = len(opt.get("pros", [])) - len(opt.get("cons", []))
        scored.append((score, opt["name"]))
    scored.sort(reverse=True)
    return {
        "problem": problem,
        "steps": PROBLEM_STEPS,
        "ranking": scored,
        "best": scored[0][1] if scored else None,
        "note": "A decision to do nothing is a decision — declare it with reasons.",
    }


# ---------------------------------------------------------------- Ch 11: cost-benefit

def decision_score(options, criteria):
    """Weighted cost-benefit scoring (Ch 11).

    options: {name: {criterion: 0-10}}; criteria: {criterion: weight}.
    Returns a ranking [(name, weighted_total)].
    """
    ranking = []
    for name, scores in options.items():
        total = sum(scores.get(c, 0) * w for c, w in criteria.items())
        ranking.append((round(total, 2), name))
    ranking.sort(reverse=True)
    return ranking


# ---------------------------------------------------------------- Ch 13: group decisions

def group_decision(votes):
    """Judge a group decision (Ch 13).

    votes: {member: ("for"/"against"/"abstain", outcome_for_them)} where
    outcome_for_them is "win"/"lose"/"neutral" — i.e. does the proposal
    serve that member? A win-win needs nobody losing.
    Returns (verdict, detail).
    """
    fors = sum(1 for v, _ in votes.values() if v == "for")
    losers = [m for m, (_, o) in votes.items() if o == "lose"]
    if losers:
        return ("win-lose — conflict risk",
                "%d for, but %s lose(s) out: %s. Rework the proposal toward win-win before voting."
                % (fors, len(losers), ", ".join(losers)))
    if fors > len(votes) / 2:
        return ("win-win consensus",
                "%d of %d for, nobody loses — proceed, and plan the details in advance to avoid later conflict." % (fors, len(votes)))
    return ("no consensus",
            "only %d of %d for — take charge: restate the options, or narrow them, instead of drifting." % (fors, len(votes)))


# ---------------------------------------------------------------- Ch 14: questions

SOCRATIC_BUCKETS = {
    "assumptions": [
        "Are you right in thinking that this…?",
        "Do you think your supposition about this…?",
        "How come you assume this straightaway?",
        "Does this belief always hold true?",
    ],
    "evidence": [
        "Where did you get the evidence?",
        "What was the situation when you collected the evidence?",
        "How much is the situation likely to have changed since then?",
        "What are the reasons for assuming this evidence is right?",
    ],
    "problem": [
        "Can you make it into smaller questions?",
        "Is there any significance in the question?",
        "If somebody else stated the problem, how would it change?",
    ],
    "perspective": [
        "How would a person opposed to your stand view this problem?",
        "Is there a better or worse way of looking at things?",
        "Will the perspective change over time?",
    ],
    "consequences": [
        "What will happen in this situation?",
        "Is there a chance that this will not happen?",
        "What alternative solutions do we have at this point?",
    ],
}

BLOOM_LEVELS = {
    "knowledge": "What is the name of this? How would you classify it? When does it appear?",
    "comprehension": "How can you compare this idea with that one? What facts support this position?",
    "application": "What are the best examples for dealing with this? How would you demonstrate your understanding?",
    "analysis": "What inference can you make from this information? Can you distinguish the relevant parts?",
    "evaluation": "Which of these is better here — this one or that one? How would you rate this performance?",
    "synthesis": "What if this were the case? Do you see an alternative interpretation? Can you circumvent this hurdle?",
}


def socratic_questions(topic):
    """The book's five-bucket Socratic set (Ch 4), aimed at a topic."""
    return {bucket: [q for q in qs] for bucket, qs in SOCRATIC_BUCKETS.items()}


def bloom_questions(topic):
    """One starter question per Bloom level (Ch 14) for a topic."""
    return {level: q for level, q in BLOOM_LEVELS.items()}


# ---------------------------------------------------------------- Ch 15: brain drills

NOVELTY_IDEAS = [
    "Use your non-dominant hand for one routine task today.",
    "Take a new route to a familiar place.",
    "Notice a new smell, taste or texture deliberately.",
    "Read something outside your usual genre.",
    "Learn one new word and use it three times.",
]


def why_tracker(whys):
    """Ch 15: ask 'why' at least ten times a day. Returns progress."""
    n = len([w for w in whys if w.strip()])
    return {"asked": n, "target": 10,
            "done": n >= 10,
            "message": ("Target met — curiosity exercised." if n >= 10
                        else "Only %d/10 whys so far — keep asking." % n)}


def novelty_checklist(done):
    """Ch 15: novelty exercises. done: list of ideas completed."""
    return {"done": len(done), "of": len(NOVELTY_IDEAS),
            "remaining": [i for i in NOVELTY_IDEAS if i not in done]}


# ---------------------------------------------------------------- self-test / demo

def _check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    return bool(cond)


def run_tests():
    ok = True
    ok &= _check("fact classified", classify_statement("Today is Thursday.")[0] == "fact")
    ok &= _check("opinion classified", classify_statement("This is the best phone, I love it.")[0] == "opinion")
    ok &= _check("inference classified", classify_statement("The ground is wet, therefore it rained.")[0] == "inference")
    r = inductive_check([("tree1", True)], "All trees have shadows")
    ok &= _check("single-case induction flagged", "too thin" in r["verdict"])
    r2 = inductive_check([("a", True), ("b", True), ("c", True), ("d", True)], "All have shadows")
    ok &= _check("four-case induction supported-so-far", "supported so far" in r2["verdict"])
    forms = conditional_forms("you drop the camera in water", "the camera is ruined")
    ok &= _check("contrapositive only safe transform",
                 forms["contrapositive"][1] is True and forms["converse"][1] is False
                 and forms["inverse"][1] is False)
    rows = truth_table("P", "Q")
    ok &= _check("truth table: contrapositive == original",
                 all(row["P->Q"] == row["contrapositive ~Q->~P"] for row in rows))
    ok &= _check("necessary not sufficient",
                 "necessary but NOT sufficient" in necessary_sufficient(True, False))
    ok &= _check("sufficient not necessary",
                 "sufficient but NOT necessary" in necessary_sufficient(False, True))
    ok &= _check("neither",
                 "neither necessary nor sufficient" in necessary_sufficient(False, False))
    sol = solve_problem("Pick a laptop", [
        {"name": "A", "pros": ["cheap", "light"], "cons": ["slow"]},
        {"name": "B", "pros": ["fast"], "cons": ["heavy", "pricey", "noisy"]},
    ])
    ok &= _check("five problem steps", len(sol["steps"]) == 5 and sol["best"] == "A")
    rank = decision_score({"A": {"cost": 8, "quality": 5}, "B": {"cost": 4, "quality": 9}},
                          {"cost": 1, "quality": 2})
    ok &= _check("cost-benefit ranking", rank[0][1] == "B")
    verdict, _ = group_decision({"ana": ("for", "win"), "bo": ("for", "win"), "cy": ("against", "lose")})
    ok &= _check("win-lose detected", verdict.startswith("win-lose"))
    verdict2, _ = group_decision({"ana": ("for", "win"), "bo": ("for", "win")})
    ok &= _check("win-win consensus", verdict2.startswith("win-win"))
    ok &= _check("socratic five buckets", len(socratic_questions("x")) == 5)
    ok &= _check("bloom six levels", len(bloom_questions("x")) == 6)
    ok &= _check("why tracker target", why_tracker(["why?"] * 10)["done"] is True)
    ok &= _check("novelty checklist", len(novelty_checklist([])["remaining"]) == 5)
    print("%d/18 checks passed" % (18 if ok else 0) if ok else "SOME CHECKS FAILED")
    return 0 if ok else 1


def run_demo():
    print("== Ch 4: statement sorting ==")
    for s in ["Today is Thursday.",
              "Jonny did not come on Saturday. He must have been held up with work.",
              "This is the best camera ever made."]:
        print(" ", repr(s), "->", classify_statement(s))
    print("\n== Ch 5: the book's tree-shadow induction ==")
    print(" ", inductive_check([("this tree", True)], "All trees have shadows"))
    print("\n== Ch 9: the ruined camera ==")
    for name, (text, valid, note) in conditional_forms(
            "you drop the camera in water", "the camera is ruined").items():
        print("  %-15s %-70s valid=%s (%s)" % (name, text, valid, note))
    print("  keeping the camera dry:", necessary_sufficient(True, False))
    print("  dropping it in water:", necessary_sufficient(False, True))
    print("\n== Ch 8 + 11: problem + cost-benefit ==")
    sol = solve_problem("Choose a holiday", [
        {"name": "Beach", "pros": ["rest", "cheap"], "cons": ["crowded"]},
        {"name": "Mountains", "pros": ["quiet", "hiking"], "cons": ["pricey", "long drive"]},
    ])
    print("  best by pros-minus-cons:", sol["best"], "| steps:", len(sol["steps"]))
    print("  weighted:", decision_score(
        {"Beach": {"cost": 8, "rest": 9}, "Mountains": {"cost": 4, "rest": 7}},
        {"cost": 1, "rest": 2}))
    print("\n== Ch 13: group dinner ==")
    print(" ", group_decision({"ana": ("for", "win"), "bo": ("for", "win"), "cy": ("for", "neutral")}))
    print("\n== Ch 14: Bloom ladder for 'Should we move office?' ==")
    for level, q in bloom_questions("Should we move office?").items():
        print("  %-13s %s" % (level, q))
    print("\n== Ch 15: brain drills ==")
    print(" ", why_tracker(["why is the sky blue?"] * 7))
    print(" ", novelty_checklist(["Take a new route to a familiar place."]))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Critical-thinking drills (Bradley & Price, 2016)")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--claim", help="classify one statement, e.g. an if-then claim")
    args = ap.parse_args(argv)
    if args.test:
        return run_tests()
    if args.demo:
        run_demo()
        return 0
    if args.claim:
        print(classify_statement(args.claim))
        if args.claim.lower().startswith("if "):
            parts = args.claim[3:].split(", then ")
            if len(parts) == 2:
                for name, (text, valid, note) in conditional_forms(parts[0], parts[1]).items():
                    print("  %-15s %s valid=%s (%s)" % (name, text, valid, note))
        return 0
    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
