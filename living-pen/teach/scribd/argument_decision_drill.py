#!/usr/bin/env python3
"""Argument checker + decision drill + habit tracker — rebuilt from
"Critical Thinking & Logic Mastery" (Thinknetic / Shaiel Ben-Ephraim).

Three tools in one file (standard library only):

  1. TRUTH-TABLE VALIDITY: an argument is VALID iff there is no row of
     the truth table where all premises are true and the conclusion is
     false. Validity is about FORM, not content — exactly the book's
     distinction between validity and soundness.
        python3 argument_decision_drill.py validity "P -> Q" "P" "Q"
  2. PAUL-ELDER RUBRIC: score any argument 0-2 on the book's nine
     intellectual standards (clarity, accuracy, precision, relevance,
     depth, breadth, logic, significance, fairness) and get a verdict.
  3. DECISION DRILL + HABIT TRACKER: weighted decision matrix with
     expected values, a sunk-cost cut-loss check, and a habit-loop
     tracker (cue -> routine -> reward, habit stacking, 1% marginal
     gains, 66-day average formation time from the book). Plus the
     book-3 tools: the five-step Socratic method, Rosenshine's ~80%
     challenge level, and the Golden Rule validator for habit swaps
     (change the routine only; keep cue and reward).

Run with no arguments to execute the built-in test suite.
"""

import itertools
import json
import math
import os
import re
import sys
from dataclasses import dataclass, field

# ------------------------------------------------------- truth tables -----
# Formula syntax: variables are single capital letters (P, Q, R...).
# Operators:  ~ (not), & (and), | (or), -> (implies), <-> (iff).
# Parentheses allowed. Example: "(P -> Q) & P"  with conclusion "Q".

_TOKEN_RE = re.compile(r"\s*(<->|->|~|&|\||\(|\)|[A-Z])")


def tokenize(formula: str):
    tokens, i = [], 0
    while i < len(formula):
        if formula[i].isspace():
            i += 1
            continue
        m = _TOKEN_RE.match(formula, i)
        if not m:
            raise ValueError(f"Cannot parse at {formula[i:]!r} in {formula!r}")
        tokens.append(m.group(1))
        i = m.end()
    return tokens


class _Parser:
    def __init__(self, tokens):
        self.toks, self.pos = tokens, 0

    def peek(self):
        return self.toks[self.pos] if self.pos < len(self.toks) else None

    def eat(self, tok=None):
        t = self.peek()
        if tok is not None and t != tok:
            raise ValueError(f"Expected {tok!r}, got {t!r}")
        self.pos += 1
        return t

    def parse(self):
        node = self.iff()
        if self.pos != len(self.toks):
            raise ValueError(f"Trailing tokens: {self.toks[self.pos:]}")
        return node

    def iff(self):
        node = self.implies()
        while self.peek() == "<->":
            self.eat("<->")
            node = ("iff", node, self.implies())
        return node

    def implies(self):
        node = self.or_()
        while self.peek() == "->":
            self.eat("->")
            node = ("imp", node, self.or_())
        return node

    def or_(self):
        node = self.and_()
        while self.peek() == "|":
            self.eat("|")
            node = ("or", node, self.and_())
        return node

    def and_(self):
        node = self.unary()
        while self.peek() == "&":
            self.eat("&")
            node = ("and", node, self.unary())
        return node

    def unary(self):
        if self.peek() == "~":
            self.eat("~")
            return ("not", self.unary())
        if self.peek() == "(":
            self.eat("(")
            node = self.iff()
            self.eat(")")
            return node
        t = self.eat()
        if not re.fullmatch(r"[A-Z]", t or ""):
            raise ValueError(f"Expected a variable, got {t!r}")
        return ("var", t)


def parse_formula(formula: str):
    return _Parser(tokenize(formula)).parse()


def eval_ast(node, env):
    kind = node[0]
    if kind == "var":
        return env[node[1]]
    if kind == "not":
        return not eval_ast(node[1], env)
    if kind == "and":
        return eval_ast(node[1], env) and eval_ast(node[2], env)
    if kind == "or":
        return eval_ast(node[1], env) or eval_ast(node[2], env)
    if kind == "imp":
        return (not eval_ast(node[1], env)) or eval_ast(node[2], env)
    if kind == "iff":
        return eval_ast(node[1], env) == eval_ast(node[2], env)
    raise ValueError(f"Unknown node {node!r}")


def variables(node):
    if node[0] == "var":
        return {node[1]}
    out = set()
    for child in node[1:]:
        out |= variables(child)
    return out


@dataclass
class ValidityResult:
    valid: bool
    counterexamples: list  # assignments where premises true, conclusion false
    rows: int


def check_validity(premises, conclusion):
    """premises: list of formula strings; conclusion: formula string."""
    p_asts = [parse_formula(p) for p in premises]
    c_ast = parse_formula(conclusion)
    vars_ = sorted(set().union(*[variables(a) for a in p_asts], variables(c_ast)))
    counter = []
    for values in itertools.product([False, True], repeat=len(vars_)):
        env = dict(zip(vars_, values))
        if all(eval_ast(a, env) for a in p_asts) and not eval_ast(c_ast, env):
            counter.append(env)
    return ValidityResult(valid=not counter, counterexamples=counter,
                          rows=2 ** len(vars_))


def validity_report(premises, conclusion):
    r = check_validity(premises, conclusion)
    lines = [f"Premises:    {premises}",
             f"Conclusion:  {conclusion}",
             f"Truth-table rows checked: {r.rows}",
             f"VERDICT: {'VALID' if r.valid else 'INVALID'} — "
             + ("no assignment makes the premises true and the conclusion false."
                if r.valid else
                f"counterexample(s): {r.counterexamples[:3]}")]
    if not r.valid:
        lines.append("NOTE: an invalid argument can still have a TRUE conclusion — "
                     "validity is about the form, not the content. Check soundness "
                     "(valid form + true premises) separately.")
    return "\n".join(lines)


# ------------------------------------------------- Paul-Elder rubric ------
STANDARDS = [
    ("clarity", "Could a stranger restate the claim in their own words?"),
    ("accuracy", "Is each factual claim checkable and actually true?"),
    ("precision", "Are the key terms defined tightly enough to test?"),
    ("relevance", "Does every premise bear on the conclusion?"),
    ("depth", "Does it face the hardest objection, not the easiest?"),
    ("breadth", "Were other points of view seriously considered?"),
    ("logic", "Does the conclusion actually follow from the premises?"),
    ("significance", "Is this the most important question here, or a side issue?"),
    ("fairness", "Would the arguer accept the same standard applied to their own side?"),
]


def score_argument(scores: dict) -> str:
    """scores: {standard: 0, 1 or 2}. Returns a rubric report."""
    missing = [s for s, _ in STANDARDS if s not in scores]
    if missing:
        raise ValueError(f"Missing standards: {missing}")
    bad = {s: v for s, v in scores.items() if v not in (0, 1, 2)}
    if bad:
        raise ValueError(f"Scores must be 0/1/2, got {bad}")
    total = sum(scores.values())
    pct = total / (2 * len(STANDARDS)) * 100
    verdict = ("STRONG — worth acting on" if pct >= 80 else
               "WORKABLE — fix the weak standards first" if pct >= 55 else
               "WEAK — do not act on this argument yet")
    lines = [f"PAUL-ELDER SCORE: {total}/{2 * len(STANDARDS)} ({pct:.0f}%) — {verdict}", ""]
    for name, question in STANDARDS:
        mark = "OK " if scores[name] == 2 else ("~  " if scores[name] == 1 else "X  ")
        lines.append(f"  [{mark}] {name:<12} {scores[name]}/2 — {question}")
    weak = [n for n, _ in STANDARDS if scores[n] == 0]
    if weak:
        lines.append("")
        lines.append(f"Fix first: {', '.join(weak)}")
    return "\n".join(lines)


# ------------------------------------------------------ decision drill ----
@dataclass
class Option:
    name: str
    # criterion -> (score 0-10, probability the score holds 0-1)
    criteria: dict


def decision_matrix(options, weights):
    """Weighted expected-value matrix. weights: criterion -> weight (sum 1.0).
    Returns a ranked list of (option, expected value, breakdown)."""
    if abs(sum(weights.values()) - 1.0) > 1e-9:
        raise ValueError("Weights must sum to 1.0")
    ranked = []
    for opt in options:
        total, detail = 0.0, {}
        for crit, w in weights.items():
            score, prob = opt.criteria.get(crit, (0, 0.0))
            ev = w * score * prob
            total += ev
            detail[crit] = round(ev, 3)
        ranked.append((opt.name, round(total, 3), detail))
    ranked.sort(key=lambda t: -t[1])
    return ranked


def sunk_cost_check(already_spent, future_cost, future_benefit, cut_loss_limit):
    """The book's rule: judge only the FUTURE. Sunk money is gone.
    Returns a recommendation string."""
    future_net = future_benefit - future_cost
    lines = [f"Already spent (sunk, ignore it): {already_spent}",
             f"Future cost to continue:       {future_cost}",
             f"Future benefit if continued:   {future_benefit}",
             f"Future net value:              {future_net}",
             f"Cut-loss limit set in advance: {cut_loss_limit}"]
    if already_spent >= cut_loss_limit:
        lines.append("CUT-LOSS LIMIT REACHED: stop now, by your own rule — "
                     "do not let the spent money vote.")
    elif future_net <= 0:
        lines.append("RECOMMENDATION: STOP — the future alone does not pay. "
                     "Continuing only 'to get your money's worth' is the "
                     "sunk-cost fallacy (the Concorde trap).")
    else:
        lines.append("RECOMMENDATION: CONTINUE is defensible — but only because "
                     "the FUTURE net value is positive, not because of the past.")
    return "\n".join(lines)


def bloom_ladder(problem: str):
    """Bloom's Taxonomy as a working ladder for one problem (book ch. 2)."""
    steps = [
        ("Remember", "What are the plain facts? List them without interpretation."),
        ("Understand", "Restate the problem in your own words. What is it really asking?"),
        ("Apply", "What framework fits? (Paul-Elder elements, a decision matrix, a test.)"),
        ("Analyse", "Split it into parts: premises, assumptions, data, points of view."),
        ("Evaluate", "Score it against the Paul-Elder standards; steel-man the opposition."),
        ("Create", "Build the solution — and a fallback if the first plan fails."),
    ]
    lines = [f"BLOOM LADDER for: {problem}", ""]
    for i, (level, prompt) in enumerate(steps, 1):
        lines.append(f"  {i}. {level:<10} {prompt}")
    return "\n".join(lines)


def socratic_method(question: str):
    """The Socratic method in five steps (book 3, ch. 5): wonder, hypothesis,
    cross-examination (elenchus), verdict, what-next. Returns a checklist."""
    steps = [
        ("Wonder", "What is the question you are searching for an answer to?"),
        ("Hypothesis", "What do you think the answer may be, and why?"),
        ("Cross-examination (elenchus)", "Ask questions and draw out evidence to test the hypothesis — this is the bulk of the discussion."),
        ("Verdict", "Does the hypothesis stand up to scrutiny, or does it fall?"),
        ("What next", "Act on the verdict — or ask another question, or pose another hypothesis."),
    ]
    lines = [f"SOCRATIC METHOD for: {question}", ""]
    for i, (step, prompt) in enumerate(steps, 1):
        lines.append(f"  {i}. {step}: {prompt}")
    return "\n".join(lines)


def challenge_level(success_rate: float) -> str:
    """Rosenshine's rule (book 3, ch. 5): we learn best at ~80% success.
    Below 70% the task is too hard; above 95% it is too easy."""
    if not 0.0 <= success_rate <= 1.0:
        raise ValueError("success_rate must be between 0 and 1")
    if success_rate < 0.70:
        return "TOO HARD — below 70% success: lower the challenge or break the task down."
    if success_rate > 0.95:
        return "TOO EASY — above 95% success: raise the challenge so the habit keeps its value."
    return "IN THE ZONE — aim for ~80% success: challenging enough to grow, easy enough to keep going."


def habit_swap_valid(cue_kept: bool, reward_kept: bool, routine_changed: bool) -> str:
    """The Golden Rule of habit swapping (book 3, ch. 2): change ONLY the
    routine; keep the cue and the reward. Otherwise the loop breaks."""
    if routine_changed and cue_kept and reward_kept:
        return "VALID SWAP — same cue, same reward, new routine: the loop survives."
    problems = []
    if not routine_changed:
        problems.append("the routine did not change — nothing was swapped")
    if not cue_kept:
        problems.append("the cue changed — the habit will not trigger")
    if not reward_kept:
        problems.append("the reward changed — the loop has no reason to repeat")
    return "INVALID SWAP — " + "; ".join(problems) + "."


# ------------------------------------------------------ habit tracker -----
@dataclass
class Habit:
    name: str
    cue: str
    routine: str
    reward: str
    stack_after: str = ""      # habit stacking: pin to an existing habit
    log: list = field(default_factory=list)  # list of True/False per day

    def streak(self):
        n = 0
        for done in reversed(self.log):
            if done:
                n += 1
            else:
                break
        return n

    def rate(self):
        return (sum(self.log) / len(self.log)) if self.log else 0.0

    def days_to_automatic(self):
        """Book: habits form in 18-254 days, average 66. Project from current rate."""
        if self.rate() <= 0:
            return None
        # crude model: effective practice days needed ~= 66 / adherence rate
        return math.ceil(66 / self.rate())

    def marginal_gains(self, days=365, daily=0.01):
        """1% better every day compounds: (1.01)^365 ~= 37.8x."""
        return round((1 + daily) ** days, 1)


def habit_report(habit: Habit) -> str:
    lines = [f"HABIT: {habit.name}",
             f"  Loop: cue '{habit.cue}' -> routine '{habit.routine}' -> reward '{habit.reward}'"]
    if habit.stack_after:
        lines.append(f"  Stacked after: {habit.stack_after} (make the cue obvious)")
    lines.append(f"  Logged days: {len(habit.log)}  |  adherence: {habit.rate():.0%}  |  "
                 f"current streak: {habit.streak()} days")
    proj = habit.days_to_automatic()
    lines.append(f"  Projected days to automatic (avg 66 practice days): "
                 f"{proj if proj else '— log some days first'}")
    lines.append(f"  1% better daily for a year compounds to: {habit.marginal_gains()}x")
    return "\n".join(lines)


# ------------------------------------------------------------------ tests ---
def _run_tests():
    passed = failed = 0

    def check(label, cond, extra=""):
        nonlocal passed, failed
        print(f"  {'PASS' if cond else 'FAIL'}  {label} {extra}")
        if cond:
            passed += 1
        else:
            failed += 1

    print("VALIDITY (book's valid forms must pass, fallacies must fail):")
    check("modus ponens valid",
          check_validity(["P -> Q", "P"], "Q").valid)
    check("modus tollens valid",
          check_validity(["P -> Q", "~Q"], "~P").valid)
    check("hypothetical syllogism valid",
          check_validity(["P -> Q", "Q -> R"], "P -> R").valid)
    check("disjunctive syllogism valid",
          check_validity(["P | Q", "~P"], "Q").valid)
    check("affirming the consequent INVALID",
          not check_validity(["P -> Q", "Q"], "P").valid)
    check("denying the antecedent INVALID",
          not check_validity(["P -> Q", "~P"], "~Q").valid)
    check("undistributed-middle shape INVALID",
          not check_validity(["P -> Q", "R -> Q"], "R -> P").valid)
    check("true premises + false conclusion impossible in valid arg",
          check_validity(["P", "P -> Q"], "Q").valid
          and not check_validity(["P", "P -> Q"], "~Q").valid)

    print("PAUL-ELDER RUBRIC:")
    strong = {s: 2 for s, _ in STANDARDS}
    weak = {s: 0 for s, _ in STANDARDS}
    check("strong argument scores 100%",
          "100%" in score_argument(strong))
    check("weak argument flagged WEAK",
          "WEAK" in score_argument(weak))
    mixed = dict(strong); mixed["fairness"] = 0; mixed["breadth"] = 1
    check("mixed report names the weak standard",
          "fairness" in score_argument(mixed))

    print("DECISION DRILL:")
    opts = [Option("Stay in current job", {"pay": (6, 0.9), "growth": (4, 0.8), "life": (7, 0.9)}),
            Option("Take the new offer", {"pay": (8, 0.7), "growth": (9, 0.6), "life": (5, 0.7)})]
    ranked = decision_matrix(opts, {"pay": 0.4, "growth": 0.35, "life": 0.25})
    check("matrix ranks an option first", ranked[0][0] in ("Stay in current job", "Take the new offer"))
    check("matrix EV is a number", isinstance(ranked[0][1], float))
    sc = sunk_cost_check(already_spent=5000, future_cost=2000, future_benefit=500,
                         cut_loss_limit=4000)
    check("sunk-cost: cut-loss limit reached -> stop", "CUT-LOSS" in sc)
    sc2 = sunk_cost_check(already_spent=100, future_cost=2000, future_benefit=500,
                          cut_loss_limit=4000)
    check("sunk-cost: negative future net -> stop", "STOP" in sc2)
    sc3 = sunk_cost_check(already_spent=100, future_cost=500, future_benefit=2000,
                          cut_loss_limit=4000)
    check("sunk-cost: positive future net -> continue defensible", "CONTINUE" in sc3)
    check("Bloom ladder has 6 levels", bloom_ladder("test").count("\n") >= 6)

    print("HABIT TRACKER:")
    h = Habit("Daily fallacy drill", cue="morning coffee", routine="analyse one argument",
              reward="tick the calendar", stack_after="making coffee",
              log=[True] * 30 + [False, True, True])
    check("streak counts trailing trues", h.streak() == 2)
    check("adherence ~94%", abs(h.rate() - 32 / 33) < 1e-9)
    check("1% daily compounds to ~37.8x in a year", abs(h.marginal_gains() - 37.8) < 0.1)
    check("projection is a positive int", isinstance(h.days_to_automatic(), int)
          and h.days_to_automatic() > 0)

    print("SOCRATIC METHOD + CHALLENGE LEVEL + HABIT SWAP (book 3, ch. 2 & 5):")
    check("Socratic method has 5 steps", socratic_method("test").count("\n") >= 5)
    check("80% success is in the zone", "IN THE ZONE" in challenge_level(0.80))
    check("60% success is too hard", "TOO HARD" in challenge_level(0.60))
    check("98% success is too easy", "TOO EASY" in challenge_level(0.98))
    check("golden-rule swap valid", habit_swap_valid(True, True, True).startswith("VALID SWAP"))
    check("swap that changes the cue is invalid", habit_swap_valid(False, True, True).startswith("INVALID SWAP"))
    check("swap that changes nothing is invalid", habit_swap_valid(True, True, False).startswith("INVALID SWAP"))

    print(f"\nRESULT: {passed} passed, {failed} failed")
    return failed == 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "validity":
        print(validity_report(sys.argv[2:-1], sys.argv[-1]))
    elif len(sys.argv) > 1 and sys.argv[1] == "bloom":
        print(bloom_ladder(" ".join(sys.argv[2:])))
    else:
        ok = _run_tests()
        sys.exit(0 if ok else 1)
