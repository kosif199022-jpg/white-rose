#!/usr/bin/env python3
"""Critical-thinking drills distilled from Christ Lewis,
*Critical Thinking: 50 Best Strategies to Think Smart and Clear*
(Scribd doc 641443369, text layer read 2026-12-02).

Runnable, dependency-free drills. Nothing here quotes the book at length:
each drill is our own implementation of a strategy from the lesson.

Usage:
    python3 critical_thinking_50_strategies.py --demo
    python3 critical_thinking_50_strategies.py --test
    python3 critical_thinking_50_strategies.py --claim "Everyone says this phone is the best"
"""
from __future__ import annotations

import argparse
import re
import sys

# --- Rule 9: the eight universal intellectual standards -------------------
STANDARDS = [
    ("clarity", "Can the point be stated plainly, in different words?"),
    ("accuracy", "Is it true? What evidence backs it?"),
    ("precision", "Is it specific enough — who, how many, when?"),
    ("relevance", "Does it bear on the question at hand?"),
    ("depth", "Does it face the underlying complexity?"),
    ("breadth", "Does it consider other viewpoints?"),
    ("logic", "Do the conclusions follow from the reasons?"),
    ("significance", "Is it the most important point, or a side issue?"),
]

VAGUE_WORDS = ["everyone", "always", "never", "best", "worst", "amazing",
               "terrible", "obviously", "clearly", "everybody", "nobody",
               "all", "none", "huge", "tiny"]
AUTHORITY_WORDS = ["celebrity", "star", "expert says", "famous", "influencer",
                   "politician", "athlete", "everyone says", "they say"]
EMOTION_WORDS = ["angry", "sad", "afraid", "anxious", "excited", "furious",
                 "happy", "worried", "frustrated", "ashamed"]


def standards_check(claim: str) -> dict:
    """Score a claim 0-2 on each intellectual standard (heuristic, honest
    about its limits: it flags what to check, it does not prove truth)."""
    text = claim.lower()
    vague = [w for w in VAGUE_WORDS if re.search(rf"\b{re.escape(w)}\b", text)]
    scores = {}
    scores["clarity"] = 0 if vague else (1 if len(claim.split()) < 6 else 2)
    scores["accuracy"] = 0 if "everyone says" in text or "they say" in text else 1
    scores["precision"] = 0 if vague else 1
    scores["relevance"] = 1  # cannot be judged without a question; flag it
    scores["depth"] = 1 if len(claim.split()) >= 10 else 0
    scores["breadth"] = 0 if re.search(r"\b(only|just|simply)\b", text) else 1
    scores["logic"] = 1
    scores["significance"] = 1
    return {"claim": claim, "vague_words": vague, "scores": scores,
            "total": sum(scores.values()), "max": 16}


def ambiguity_scan(text: str) -> list[str]:
    """Rule 42: flag vague / absolute wording that needs clarification."""
    found = [w for w in VAGUE_WORDS
             if re.search(rf"\b{re.escape(w)}\b", text.lower())]
    return found


def authority_scan(text: str) -> list[str]:
    """Rule 39: flag appeals to authority instead of evidence."""
    low = text.lower()
    return [w for w in AUTHORITY_WORDS if w in low]


def emotion_trace(emotion: str, situation: str) -> dict:
    """Rule 5: name the thinking behind an emotion, then reframe it."""
    reframes = {
        "sad": "What loss am I assuming? What is still true / still possible?",
        "angry": "What rule did I expect others to follow? Is the rule fair?",
        "afraid": "What exactly am I predicting? How likely is it, really?",
        "anxious": "What is the next small step I can control right now?",
        "frustrated": "Which step of the plan failed — the goal or only the route?",
    }
    key = emotion.lower().strip()
    return {"emotion": emotion, "situation": situation,
            "thinking_behind_it": f"What thought about '{situation}' produces '{key}'?",
            "reframe_question": reframes.get(key, "What other way could I see this?"),
            "emotion_words_present": [w for w in EMOTION_WORDS if w in situation.lower()]}


def perspectives(problem: str, n: int = 4) -> list[str]:
    """Rules 15-16: force N distinct viewpoints on one problem."""
    lenses = [
        "The person most affected by it",
        "A sceptic who doubts the usual story",
        "Someone from a different culture / generation",
        "Your future self, one year from now",
        "The person who must pay for the solution",
        "A beginner who knows nothing about it",
    ]
    return [f"{lens}: how would they see '{problem}'?" for lens in lenses[:n]]


def solve_problem(problem: str, options: list[str]) -> dict:
    """Rules 8 + 21: the book's 8-step problem-solving sequence."""
    steps = [
        "1. State the problem clearly and precisely (one problem at a time).",
        "2. Classify it; set aside what you cannot control.",
        "3. Gather enough information.",
        "4. Analyse and interpret that information.",
        "5. List your options for action.",
        "6. Evaluate each option's pros and cons.",
        "7. Adopt a strategy (direct action or wait-and-see).",
        "8. Monitor the results; be ready to restate the problem.",
    ]
    scored = []
    for opt in options:
        # Toy scoring: an option that names a cost/limit scores higher for
        # realism (Rule 41) — the point is the habit, not the number.
        realism = 1 if re.search(r"\b(cost|time|risk|limit|if)\b", opt.lower()) else 0
        scored.append({"option": opt, "realism_flag": realism})
    return {"problem": problem, "steps": steps, "options": scored}


def journal_entry(situation: str, response: str, analysis: str,
                  assessment: str) -> dict:
    """Rule 11: intellectual journal — situation / response / analysis /
    assessment. Returns the entry plus the book's daily review questions."""
    return {
        "situation": situation, "response": response,
        "analysis": analysis, "assessment": assessment,
        "daily_review": [
            "What was on my mind today? Did negative thoughts disturb me?",
            "When did I do my best thinking today? My worst?",
            "Did I do something beneficial to my goals today?",
            "If I could repeat today, what would I do differently — and why?",
        ],
    }


def thinker_stage(answers: dict) -> str:
    """Rule 20: the six stages, from unreflective to master thinker."""
    # answers: aware (bool), trying (bool), regular_practice (bool),
    # advanced (bool), second_nature (bool)
    if answers.get("second_nature"):
        return "Master thinker — skilled thinking is second nature."
    if answers.get("advanced"):
        return "Advanced thinker — improving in line with practice."
    if answers.get("regular_practice"):
        return "Practicing thinker — recognises the need for regular practice."
    if answers.get("trying"):
        return "Beginning thinker — trying to improve, without regular practice."
    if answers.get("aware"):
        return "Challenged thinker — aware of problems in thinking."
    return "Unreflective thinker — unaware of significant problems in thinking."


def demo() -> None:
    claim = "Everyone says this phone is the best, obviously."
    print("== Standards check (Rule 9) ==")
    print(standards_check(claim))
    print("\n== Ambiguity + authority scan (Rules 39, 42) ==")
    print("vague:", ambiguity_scan(claim))
    print("authority appeal:", authority_scan(claim))
    print("\n== Emotion trace (Rule 5) ==")
    print(emotion_trace("anxious", "I have a big presentation tomorrow"))
    print("\n== Four perspectives (Rules 15-16) ==")
    for p in perspectives("Should our team work from home three days a week?"):
        print(" -", p)
    print("\n== Problem solving (Rules 8, 21) ==")
    r = solve_problem("I keep missing deadlines",
                      ["Work longer hours", "Cut scope if the deadline is fixed, and renegotiate the rest"])
    print("\n".join(r["steps"]))
    print(r["options"])
    print("\n== Thinker stage (Rule 20) ==")
    print(thinker_stage({"aware": True, "trying": True, "regular_practice": True}))
    print("\n== Journal template (Rule 11) ==")
    print(journal_entry("A colleague dismissed my idea in a meeting.",
                        "I went quiet for the rest of the meeting.",
                        "I assumed dismissal meant the idea was worthless.",
                        "Next time: ask what part they objected to before judging."))


def test() -> int:
    checks = []
    c = standards_check("Everyone says this phone is the best, obviously.")
    checks.append(("vague words flagged", "everyone" in c["vague_words"] and "best" in c["vague_words"]))
    checks.append(("total in range", 0 <= c["total"] <= c["max"] == 16))
    checks.append(("ambiguity scan", ambiguity_scan("This is always terrible") == ["always", "terrible"]))
    checks.append(("authority scan", authority_scan("A famous star says it works") == ["star", "famous"]))
    checks.append(("emotion reframe exists", "?" in emotion_trace("afraid", "exam")["reframe_question"]))
    checks.append(("four perspectives", len(perspectives("x")) == 4))
    checks.append(("eight problem steps", len(solve_problem("p", [])["steps"]) == 8))
    j = journal_entry("s", "r", "a", "a2")
    checks.append(("journal has 4 fields + review", len(j["daily_review"]) == 4))
    checks.append(("stage ladder", thinker_stage({}) .startswith("Unreflective")
                   and thinker_stage({"second_nature": True}).startswith("Master")))
    checks.append(("eight standards", len(STANDARDS) == 8))
    failed = [name for name, ok in checks if not ok]
    for name, ok in checks:
        print(("PASS " if ok else "FAIL ") + name)
    print(f"{len(checks) - len(failed)}/{len(checks)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Critical-thinking drills (Lewis, 50 strategies)")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--claim", default=None, help="claim to run through the standards check")
    args = ap.parse_args()
    if args.test:
        sys.exit(test())
    if args.claim:
        print(standards_check(args.claim))
        print("vague:", ambiguity_scan(args.claim))
        print("authority appeal:", authority_scan(args.claim))
    else:
        demo()
