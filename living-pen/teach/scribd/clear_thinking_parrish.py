#!/usr/bin/env python3
"""Clear-thinking decision tools distilled from the Bookey summary of
Shane Parrish, *Clear Thinking* (Scribd doc 826941669, summary text layer
read 2026-12-02).

Runnable, dependency-free. Every function is our own implementation of an
idea from the lesson — no text copied from the book or its summary.

Tools:
  1. defaults_check()   — HALT + the four defaults (emotion, ego, social,
                           inertia) pre-decision checklist.
  2. margin_of_safety() — buffer calculator (runway, load factor).
  3. evaluate_options() — weighted criteria with ONE most-important thing.
  4. timing()           — ASAP / ALAP / Stop-FLOP-Know classifier.
  5. premortem()        — imagine failure, list causes, plan responses.
  6. opportunity_cost() — the three lenses (compared with what? and then
                           what? at the expense of what?).
  7. DecisionJournal    — write reasoning down at decision time; review
                           process vs outcome later (transparency principle).

Usage:
    python3 clear_thinking_parrish.py --demo
    python3 clear_thinking_parrish.py --test
    python3 clear_thinking_parrish.py --check --hungry --angry --tired
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import dataclass, field

# ---------------------------------------------------------------------------
# 1. The four defaults + HALT — pre-decision checklist
# ---------------------------------------------------------------------------

HALT = {
    "hungry": "Hungry — eat first; hunger narrows judgment.",
    "angry": "Angry / emotional — strong feeling is a signal to pause, not act.",
    "lonely": "Lonely / stressed — social pressure and stress distort the call.",
    "tired": "Tired / sleep-deprived — fatigue multiplies every other default.",
}

DEFAULT_QUESTIONS = {
    "emotion": "Am I reacting to a feeling rather than to facts?",
    "ego": "Am I defending my self-image instead of seeking what is right?",
    "social": "Am I choosing this because everyone else would?",
    "inertia": "Am I choosing this only because it is what I did before?",
}


def defaults_check(flags: dict[str, bool]) -> dict:
    """Score a decision moment. `flags` may name HALT states and/or any of
    the four defaults (True = that default is active right now).

    Returns a verdict: PROCEED / PAUSE / DO NOT DECIDE NOW.
    """
    halt_hits = [k for k in HALT if flags.get(k)]
    default_hits = [k for k in DEFAULT_QUESTIONS if flags.get(k)]
    risk = len(halt_hits) * 2 + len(default_hits)
    if risk >= 4:
        verdict = "DO NOT DECIDE NOW"
    elif risk >= 2:
        verdict = "PAUSE — create space first"
    else:
        verdict = "PROCEED — with the checklist in mind"
    return {
        "halt": [HALT[k] for k in halt_hits],
        "defaults_active": default_hits,
        "risk_score": risk,
        "verdict": verdict,
    }


# ---------------------------------------------------------------------------
# 2. Margin of safety
# ---------------------------------------------------------------------------

def margin_of_safety(expected: float, capacity: float) -> dict:
    """Buffer between what you expect and what you can survive.

    capacity / expected: 1.0 = no margin at all; 2.0 = the book's bridge
    rule of thumb (design for twice the expected load).
    """
    if expected <= 0 or capacity <= 0:
        raise ValueError("expected and capacity must be positive")
    ratio = capacity / expected
    if ratio >= 2.0:
        grade = "STRONG — designed for twice the expected load"
    elif ratio >= 1.5:
        grade = "ADEQUATE — a real buffer, but thin for high stakes"
    elif ratio >= 1.0:
        grade = "FRAGILE — any surprise breaks the plan"
    else:
        grade = "NEGATIVE — the plan fails even if things go as expected"
    return {"expected": expected, "capacity": capacity,
            "ratio": round(ratio, 2), "grade": grade}


def runway_months(savings: float, monthly_burn: float) -> dict:
    """Financial margin of safety: how many months you can last, and how
    many the book suggests holding (twice the expected unemployment)."""
    if monthly_burn <= 0:
        raise ValueError("monthly_burn must be positive")
    months = savings / monthly_burn
    return {"months": round(months, 1),
            "recommended_minimum": 6,
            "verdict": "OK" if months >= 6 else "THIN — build the buffer first"}


# ---------------------------------------------------------------------------
# 3. Evaluate options — criteria, one most important thing
# ---------------------------------------------------------------------------

@dataclass
class Option:
    name: str
    scores: dict[str, float]  # criterion -> 0..10


def evaluate_options(options: list[Option], weights: dict[str, float],
                     most_important: str) -> list[dict]:
    """Weighted scoring with a hard rule from the book: criteria must
    decisively lead to ONE option. The most-important criterion acts as a
    tie-breaker and a veto: an option scoring below 4/10 on it cannot win,
    no matter how good its weighted total is."""
    if most_important not in weights:
        raise ValueError("most_important must be one of the criteria")
    total_w = sum(weights.values())
    ranked = []
    for opt in options:
        weighted = sum(opt.scores.get(c, 0) * w
                       for c, w in weights.items()) / total_w
        vetoed = opt.scores.get(most_important, 0) < 4
        ranked.append({"option": opt.name,
                       "weighted_score": round(weighted, 2),
                       "most_important_score": opt.scores.get(most_important, 0),
                       "vetoed": vetoed})
    ranked.sort(key=lambda r: (r["vetoed"], -r["weighted_score"]))
    return ranked


# ---------------------------------------------------------------------------
# 4. When to act — ASAP / ALAP / Stop-FLOP-Know
# ---------------------------------------------------------------------------

def timing(consequential: bool, reversible: bool,
           info_still_helpful: bool, opportunity_fading: bool) -> str:
    """consequential = big impact on life; reversible = cheap to undo.

    Stop-FLOP-Know takes precedence: once you stop gaining useful
    information, or the opportunity is fading, waiting no longer helps —
    even for big irreversible decisions."""
    if not info_still_helpful or opportunity_fading:
        return "STOP-FLOP-KNOW — act now: no more useful info, or the window is closing"
    if not consequential and reversible:
        return "ASAP — act now; cheap to undo, expensive to delay"
    if consequential and not reversible:
        return "ALAP — delay until necessary; keep options open, gather info"
    return "STOP-FLOP-KNOW — act when you know the best option; do not over-research"


# ---------------------------------------------------------------------------
# 5. Premortem + opportunity cost
# ---------------------------------------------------------------------------

def premortem(plan: str, failure_modes: list[str]) -> dict:
    """Imagine the plan has already failed, one year from now. For each
    failure mode, name the cause and the safeguard you will install now."""
    return {"plan": plan,
            "assumed_outcome": "FAILED — one year later",
            "failure_modes": [
                {"mode": m,
                 "ask": f"What would have to be true for '{m}' to happen?",
                 "safeguard": "Install a trip wire or automatic rule now, "
                              "before the failure, not after."}
                for m in failure_modes]}


def opportunity_cost(choice: str, alternatives: list[str]) -> dict:
    """The three lenses: compared with what? and then what? at the
    expense of what?"""
    return {"choice": choice,
            "compared_with_what": alternatives,
            "and_then_what": "Trace the second-order effects: what does "
                             "this choice make easier or harder next year?",
            "at_the_expense_of_what": "Every alternative not chosen is the "
                                       "real price of this one."}


# ---------------------------------------------------------------------------
# 6. Decision journal — transparency + process principle
# ---------------------------------------------------------------------------

@dataclass
class DecisionJournal:
    path: str
    entries: list = field(default_factory=list)

    def __post_init__(self):
        if os.path.exists(self.path):
            with open(self.path, encoding="utf-8") as f:
                self.entries = json.load(f)

    def record(self, decision: str, problem: str, options: list[str],
               chosen: str, reasoning: str, expected: str) -> dict:
        entry = {"decision": decision, "problem": problem,
                 "options": options, "chosen": chosen,
                 "reasoning": reasoning, "expected_outcome": expected,
                 "actual_outcome": None, "process_rating": None}
        self.entries.append(entry)
        self._save()
        return entry

    def review(self, index: int, actual: str, process_rating: int) -> dict:
        """Rate the PROCESS (1-10), never just the outcome. A good process
        can produce a bad outcome, and a bad process a lucky one."""
        entry = self.entries[index]
        entry["actual_outcome"] = actual
        entry["process_rating"] = process_rating
        entry["lesson"] = ("Process was sound; outcome was luck — keep the "
                           "process." if process_rating >= 7 else
                           "Process needs work, whatever the outcome was.")
        self._save()
        return entry

    def _save(self):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.entries, f, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------------------
# Demo + self-test
# ---------------------------------------------------------------------------

def demo() -> None:
    print("== 1. Defaults check: tired + ego active ==")
    print(json.dumps(defaults_check({"tired": True, "ego": True}),
                     ensure_ascii=False, indent=2))
    print("\n== 2. Margin of safety: bridge rule ==")
    print(margin_of_safety(expected=100, capacity=200))
    print(runway_months(savings=18000, monthly_burn=3000))
    print("\n== 3. Evaluate options (most important = safety) ==")
    opts = [Option("Launch now", {"safety": 3, "speed": 9, "cost": 8}),
            Option("Delay a week", {"safety": 8, "speed": 5, "cost": 6}),
            Option("Redesign", {"safety": 9, "speed": 2, "cost": 3})]
    for row in evaluate_options(opts, {"safety": 3, "speed": 1, "cost": 1},
                                most_important="safety"):
        print(row)
    print("\n== 4. Timing ==")
    print("reversible + small:", timing(False, True, True, False))
    print("irreversible + big:", timing(True, False, True, False))
    print("no more info to gain:", timing(True, False, False, False))
    print("\n== 5. Premortem ==")
    print(json.dumps(premortem("Quit my job to freelance",
                               ["no clients in 3 months", "burnout"]),
                     ensure_ascii=False, indent=2))
    print("\n== 6. Decision journal (temp file) ==")
    j = DecisionJournal("/tmp/clear_thinking_journal.json")
    j.record("Take the new job?", "Income vs time with family",
             ["stay", "take it", "negotiate part-time"], "negotiate part-time",
             "Time with family is the most important criterion.",
             "Better balance, slightly lower pay.")
    print(j.review(0, "Balance improved; pay dip smaller than feared.", 8))


def self_test() -> None:
    # defaults check
    assert defaults_check({})["verdict"].startswith("PROCEED")
    assert defaults_check({"hungry": True, "angry": True})["verdict"] == \
        "DO NOT DECIDE NOW"
    assert defaults_check({"tired": True})["verdict"].startswith("PAUSE")
    # margin of safety
    assert margin_of_safety(100, 200)["ratio"] == 2.0
    assert "STRONG" in margin_of_safety(100, 200)["grade"]
    assert "NEGATIVE" in margin_of_safety(100, 50)["grade"]
    try:
        margin_of_safety(0, 10)
        raise AssertionError("expected validation")
    except ValueError:
        pass
    assert runway_months(18000, 3000)["months"] == 6.0
    assert runway_months(3000, 3000)["verdict"].startswith("THIN")
    # evaluate: veto on the most important criterion
    opts = [Option("Fast", {"safety": 2, "speed": 10}),
            Option("Safe", {"safety": 9, "speed": 4})]
    ranked = evaluate_options(opts, {"safety": 1, "speed": 1}, "safety")
    assert ranked[0]["option"] == "Safe" and ranked[1]["vetoed"] is True
    # timing
    assert timing(False, True, True, False).startswith("ASAP")
    assert timing(True, False, True, False).startswith("ALAP")
    assert timing(True, False, False, False).startswith("STOP-FLOP-KNOW")
    assert timing(True, True, False, False).startswith("STOP-FLOP-KNOW")
    # premortem / opportunity cost
    assert len(premortem("X", ["a", "b"])["failure_modes"]) == 2
    assert opportunity_cost("A", ["B"])["choice"] == "A"
    # journal round-trip
    path = "/tmp/clear_thinking_journal_test.json"
    if os.path.exists(path):
        os.remove(path)
    j = DecisionJournal(path)
    j.record("D", "P", ["a", "b"], "a", "r", "e")
    rev = j.review(0, "good", 9)
    assert rev["lesson"].startswith("Process was sound")
    j2 = DecisionJournal(path)
    assert len(j2.entries) == 1 and j2.entries[0]["actual_outcome"] == "good"
    os.remove(path)
    print("ALL TESTS PASSED")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Clear-thinking decision tools")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--check", action="store_true",
                    help="run a defaults check from flags")
    for flag in list(HALT) + list(DEFAULT_QUESTIONS):
        ap.add_argument(f"--{flag}", action="store_true")
    args = ap.parse_args()
    if args.test:
        self_test()
    elif args.check:
        flags = {f: getattr(args, f) for f in list(HALT) + list(DEFAULT_QUESTIONS)}
        print(json.dumps(defaults_check(flags), ensure_ascii=False, indent=2))
    else:
        demo()
