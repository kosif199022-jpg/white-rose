"""Structured thinking framework for the Living Pen engine.

Distils the *ideas* of the owner's ``think`` repository
(kosif199022-jpg/think; lesson ``teach/repos/think-framework.md``,
18 rules) as original from-scratch Python. No code is copied from the
source repository, and no code from it is imported: the strategies
below re-implement reasoning procedures published in the academic
papers the repo itself cites (Wang et al. 2022 self-consistency;
Dhuliawala et al., Meta 2023 chain-of-verification; Madaan et al.
2023 self-refine; Shinn et al. 2023 reflexion; Yao et al., Princeton
2023 tree of thoughts; Du et al. 2023 multi-agent debate; Zhou et al.
2022 least-to-most).

Licence of the source repo: NONE DECLARED (no LICENSE file in the
repo root, no licence named in its README). The repo is therefore
treated as all-rights-reserved: only ideas are re-implemented here,
in our own words and code.

What this module adds over the engine's existing helpers
(``engine/thinking_v21.py`` covers first principles, alternatives,
causal graphs, decision matrices, premortem, plan gaps and gates;
``engine/cove.py`` covers the factored CoVe loop):
- the staged reasoning pipeline (plan -> decompose -> attempt ->
  verify -> reflect -> retry/debate -> decide),
- an assumption register and a decision log,
- a Bayesian thought map (beliefs, pruning that keeps history,
  critical path),
- a bilingual risk gate that stops dangerous steps at a checkpoint,
- the seven reasoning strategies as a deterministic, scripted-solver
  harness: every result is labelled ``simulated: True`` because the
  Pen has no model; the solvers stand in for one.

Pure standard library. Deterministic: no wall-clock time, no random
module state (seeds are explicit where sampling occurs).
"""

from __future__ import annotations

import hashlib
import json
import math
import re

# CheckpointRequired lives in risk_gate (single source; audit
# 2026-12-07 merged the identical class that used to be defined
# here, so a checkpoint raised by this module is caught by a
# handler written against risk_gate.CheckpointRequired).
from risk_gate import CheckpointRequired

__version__ = "pen.think-framework.v1"

# ---------------------------------------------------------------- validation

MAX_TEXT = 2000
MAX_ITEMS = 500
MAX_ROUNDS = 10
MAX_SAMPLES = 25
MAX_BEAM = 8
MAX_DEPTH = 6

PIPELINE_STAGES = (
    "plan",
    "decompose",
    "attempt",
    "verify",
    "reflect",
    "retry_or_debate",
    "decide",
)

NODE_CATEGORIES = (
    "goal",
    "subgoal",
    "hypothesis",
    "evidence",
    "counter_example",
    "invariant",
    "decision",
    "conclusion",
)

NODE_STATUSES = ("active", "verified", "refuted", "pruned")

# ToT value weights, as documented in the lesson (rule 8).
TOT_WEIGHTS = {"sure": 20.0, "likely": 1.0, "impossible": 0.001}

STOP_PHRASE = "NO ISSUES"

RISK_LEVELS = ("LOW", "MEDIUM", "HIGH", "CRITICAL")

# Bilingual keyword patterns for the risk gate (own simplified lists,
# inspired by the lesson's rule 17; not a semantic classifier).
_CRITICAL_PATTERNS = (
    "pay", "purchase", "buy", "transfer", "card", "withdraw",
    "otp", "2fa", "verification code", "دفع", "شراء", "تحويل",
    "بطاقة", "سحب", "كود تحقق", "رمز تحقق",
)
_DESTRUCTIVE_PATTERNS = (
    "rm -rf", "format", "delete permanently", "wipe",
    "حذف نهائي", "فورمات", "مسح",
)
_CAPTCHA_PATTERNS = ("captcha", "كابتشا", "captcha_anti_bot")
_HIGH_PATTERNS = (
    "publish", "post publicly", "send message", "whatsapp",
    "نشر", "إرسال", "واتساب",
)


class ThinkError(ValueError):
    """Invalid input to a thinking-framework op."""


def _text(value, name, *, max_len=MAX_TEXT):
    if not isinstance(value, str) or not value.strip():
        raise ThinkError(f"{name} must be a non-empty string")
    if len(value) > max_len:
        raise ThinkError(f"{name} exceeds {max_len} characters")
    return value.strip()


def _num(value, name, low, high):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ThinkError(f"{name} must be a number")
    if not math.isfinite(value) or not (low <= value <= high):
        raise ThinkError(f"{name} must be within [{low}, {high}]")
    return float(value)


def _clamp_belief(value):
    return min(0.99, max(0.01, float(value)))


# ---------------------------------------------------------------- pipeline

def run_pipeline(goal, steps=None):
    """Run the staged reasoning pipeline for *goal*.

    *steps* maps stage names to short notes (what happened at each
    stage); missing stages are recorded as "not run". Returns a dict
    with the stage trace and ``simulated: True``.
    """
    goal = _text(goal, "goal")
    steps = steps or {}
    if not isinstance(steps, dict):
        raise ThinkError("steps must be a dict")
    trace = []
    for stage in PIPELINE_STAGES:
        note = steps.get(stage)
        if note is not None:
            note = _text(str(note), f"steps[{stage}]")
        trace.append({"stage": stage, "note": note, "ran": note is not None})
    return {"goal": goal, "stages": trace, "simulated": True}


# ---------------------------------------------------------------- registers

class AssumptionRegister:
    """Assumptions the plan rests on, each with a confidence and a state."""

    def __init__(self):
        self._items = []

    def add(self, text, confidence=0.5):
        text = _text(text, "assumption")
        confidence = _num(confidence, "confidence", 0.0, 1.0)
        item = {"id": len(self._items) + 1, "text": text,
                "confidence": confidence, "status": "open"}
        self._items.append(item)
        return dict(item)

    def challenge(self, item_id, *, upheld):
        """Mark an assumption upheld (True) or refuted (False)."""
        if not isinstance(item_id, int) or not 1 <= item_id <= len(self._items):
            raise ThinkError("unknown assumption id")
        if not isinstance(upheld, bool):
            raise ThinkError("upheld must be a bool")
        self._items[item_id - 1]["status"] = "upheld" if upheld else "refuted"
        return dict(self._items[item_id - 1])

    def open_items(self):
        return [dict(i) for i in self._items if i["status"] == "open"]

    def all_items(self):
        return [dict(i) for i in self._items]


class DecisionLog:
    """Append-only log of decisions; entries are never edited in place.

    Each entry carries a sequence number and a SHA-256 of its canonical
    JSON, so a later reader can prove the log was not rewritten.
    """

    def __init__(self):
        self._entries = []

    def record(self, decision, basis, alternatives=()):
        decision = _text(decision, "decision")
        basis = _text(basis, "basis")
        if isinstance(alternatives, str) or not hasattr(alternatives, "__iter__"):
            raise ThinkError("alternatives must be an iterable of strings")
        alternatives = [_text(str(a), "alternative") for a in alternatives]
        if len(alternatives) > MAX_ITEMS:
            raise ThinkError("too many alternatives")
        entry = {
            "seq": len(self._entries) + 1,
            "decision": decision,
            "basis": basis,
            "alternatives": alternatives,
        }
        payload = json.dumps(entry, sort_keys=True, ensure_ascii=False)
        entry["sha256"] = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        self._entries.append(entry)
        return dict(entry)

    def entries(self):
        return [dict(e) for e in self._entries]

    def verify(self):
        """True when every stored hash still matches its entry."""
        for entry in self._entries:
            check = {k: v for k, v in entry.items() if k != "sha256"}
            payload = json.dumps(check, sort_keys=True, ensure_ascii=False)
            if hashlib.sha256(payload.encode("utf-8")).hexdigest() != entry["sha256"]:
                return False
        return True


# ---------------------------------------------------------------- strategies

def normalize_answer(text):
    """Normalise an answer for voting: lowercase, strip punctuation and
    thousands separators, collapse whitespace."""
    text = str(text).strip().lower()
    text = text.replace(",", "")
    text = re.sub(r"[^\w\s.\-+]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def extract_answer(chain):
    """Answer of a reasoning chain: text after the last ``Answer:``,
    else the last non-empty line."""
    lines = [ln.strip() for ln in str(chain).splitlines() if ln.strip()]
    for line in reversed(lines):
        if line.lower().startswith("answer:"):
            return line.split(":", 1)[1].strip()
    return lines[-1] if lines else ""


def entropy(votes):
    """Shannon entropy (bits) of a vote distribution dict."""
    total = sum(votes.values())
    if total <= 0:
        raise ThinkError("votes must not be empty")
    return -sum((c / total) * math.log2(c / total) for c in votes.values() if c)


def self_consistency(solver, question, samples=5):
    """Sample N chains, extract each answer, majority vote.

    *solver* is a callable(question) -> chain text. Returns the winning
    answer, the vote counts, consensus share and entropy (the doubt
    signal: 0 means unanimous).
    """
    question = _text(question, "question")
    if not callable(solver):
        raise ThinkError("solver must be callable")
    if not isinstance(samples, int) or not 1 <= samples <= MAX_SAMPLES:
        raise ThinkError(f"samples must be an int in [1, {MAX_SAMPLES}]")
    votes = {}
    chains = []
    for _ in range(samples):
        chain = solver(question)
        chains.append(str(chain))
        ans = normalize_answer(extract_answer(chain))
        votes[ans] = votes.get(ans, 0) + 1
    winner = max(votes.items(), key=lambda kv: (kv[1], kv[0]))[0]
    return {
        "answer": winner,
        "votes": votes,
        "consensus": votes[winner] / samples,
        "entropy_bits": entropy(votes),
        "simulated": True,
    }


def self_refine(solver, task, max_rounds=3):
    """Generate, critique, rewrite until the critique says NO ISSUES
    or the round cap is hit. *solver* takes (role, text) and returns
    text; roles are "draft", "critique" and "revise"."""
    task = _text(task, "task")
    if not callable(solver):
        raise ThinkError("solver must be callable")
    if not isinstance(max_rounds, int) or not 1 <= max_rounds <= MAX_ROUNDS:
        raise ThinkError(f"max_rounds must be an int in [1, {MAX_ROUNDS}]")
    draft = str(solver("draft", task))
    rounds = 0
    converged = False
    critique = ""
    for rounds in range(1, max_rounds + 1):
        critique = str(solver("critique", draft))
        if STOP_PHRASE in critique:
            converged = True
            break
        draft = str(solver("revise", draft + "\nCritique: " + critique))
    return {
        "answer": draft,
        "rounds": rounds,
        "converged": converged,
        "last_critique": critique,
        "simulated": True,
    }


def reflexion(attempt, evaluate, max_trials=3):
    """Attempt, evaluate with an EXTERNAL evaluator, write a verbal
    lesson, retry with the lesson in context. *attempt* takes a lesson
    string ("" first); *evaluate* takes the attempt output and returns
    (passed: bool, note: str)."""
    if not callable(attempt) or not callable(evaluate):
        raise ThinkError("attempt and evaluate must be callables")
    if not isinstance(max_trials, int) or not 1 <= max_trials <= MAX_ROUNDS:
        raise ThinkError(f"max_trials must be an int in [1, {MAX_ROUNDS}]")
    lesson = ""
    trials = 0
    passed = False
    output = ""
    for trials in range(1, max_trials + 1):
        output = str(attempt(lesson))
        passed, note = evaluate(output)
        if not isinstance(passed, bool):
            raise ThinkError("evaluate must return (bool, note)")
        if passed:
            break
        lesson = (
            "Lesson from failure: " + str(note)
            + " Next time, do it differently: avoid the failed step."
        )
    return {
        "output": output,
        "passed": passed,
        "trials": trials,
        "lesson": lesson,
        "simulated": True,
    }


def tree_of_thoughts(propose, value, start, depth=3, beam=2):
    """Beam search over reasoning steps.

    *propose(state)* returns candidate next steps (strings);
    *value(state, step)* returns "sure" | "likely" | "impossible".
    Keeps the best *beam* partial paths per level; weak branches are
    dropped from the beam but counted in ``explored``.
    """
    if not callable(propose) or not callable(value):
        raise ThinkError("propose and value must be callables")
    if not isinstance(depth, int) or not 1 <= depth <= MAX_DEPTH:
        raise ThinkError(f"depth must be an int in [1, {MAX_DEPTH}]")
    if not isinstance(beam, int) or not 1 <= beam <= MAX_BEAM:
        raise ThinkError(f"beam must be an int in [1, {MAX_BEAM}]")
    start = _text(str(start), "start")
    paths = [([], 0.0)]
    explored = 0
    for _ in range(depth):
        candidates = []
        for steps, score in paths:
            state = start if not steps else steps[-1]
            for step in propose(state):
                step = _text(str(step), "proposed step")
                verdict = value(state, step)
                if verdict not in TOT_WEIGHTS:
                    raise ThinkError("value must return sure/likely/impossible")
                explored += 1
                candidates.append((steps + [step], score + TOT_WEIGHTS[verdict]))
        if not candidates:
            break
        candidates.sort(key=lambda item: item[1], reverse=True)
        paths = candidates[:beam]
    best_steps, best_score = max(paths, key=lambda item: item[1])
    return {
        "best": best_steps,
        "score": best_score,
        "explored": explored,
        "simulated": True,
    }


def multi_agent_debate(solvers, question, rounds=2):
    """Independent answers, then each agent reads the others and may
    update, for R rounds; final majority vote. *solvers* is a list of
    callables (question, others) -> answer text."""
    question = _text(question, "question")
    if not isinstance(solvers, (list, tuple)) or not 2 <= len(solvers) <= 12:
        raise ThinkError("solvers must be a list of 2-12 callables")
    if not all(callable(s) for s in solvers):
        raise ThinkError("every solver must be callable")
    if not isinstance(rounds, int) or not 0 <= rounds <= MAX_ROUNDS:
        raise ThinkError(f"rounds must be an int in [0, {MAX_ROUNDS}]")
    answers = [normalize_answer(extract_answer(str(s(question, [])))) for s in solvers]
    for _ in range(rounds):
        updated = []
        for i, solver in enumerate(solvers):
            others = [a for j, a in enumerate(answers) if j != i]
            updated.append(normalize_answer(extract_answer(str(solver(question, others)))))
        if updated == answers:
            answers = updated
            break
        answers = updated
    votes = {}
    for ans in answers:
        votes[ans] = votes.get(ans, 0) + 1
    winner = max(votes.items(), key=lambda kv: (kv[1], kv[0]))[0]
    return {
        "answer": winner,
        "votes": votes,
        "consensus": votes[winner] / len(answers),
        "simulated": True,
    }


def least_to_most(decompose, solve, problem):
    """Split a hard problem into ordered subproblems ending with the
    original, solve each in the context of the previous answers."""
    problem = _text(problem, "problem")
    if not callable(decompose) or not callable(solve):
        raise ThinkError("decompose and solve must be callables")
    subs = [_text(str(s), "subproblem") for s in decompose(problem)]
    if not subs or len(subs) > MAX_ITEMS:
        raise ThinkError("decompose must return 1-500 subproblems")
    context = []
    answers = []
    for sub in subs:
        ans = str(solve(sub, list(context)))
        answers.append(ans)
        context.append((sub, ans))
    return {
        "answer": answers[-1] if answers else "",
        "subproblems": subs,
        "answers": answers,
        "simulated": True,
    }


# ---------------------------------------------------------------- thought map

class ThoughtMap:
    """Goal tree with Bayesian beliefs (lesson rules 11-14).

    Nodes: category, belief in [0.01, 0.99], status active/verified/
    refuted/pruned. New evidence updates beliefs by Bayes' rule;
    beliefs >= 0.85 become verified, <= 0.25 refuted. Pruned branches
    are kept in a separate history list, never deleted.
    """

    def __init__(self, goal):
        self.root = _text(goal, "goal")
        self._nodes = {}
        self._children = {}
        self._next_id = 0
        self.pruned = []
        self._add("goal", self.root, 0.99, parent=None, invariant=True)

    def _add(self, category, text, belief, parent, invariant=False):
        self._next_id += 1
        node_id = self._next_id
        self._nodes[node_id] = {
            "id": node_id,
            "category": category,
            "text": _text(text, "node text"),
            "belief": _clamp_belief(belief),
            "status": "active",
            "parent": parent,
            "invariant": bool(invariant),
        }
        if parent is not None:
            self._children.setdefault(parent, []).append(node_id)
        return node_id

    def add_node(self, category, text, belief=0.5, parent=1, invariant=False):
        if category not in NODE_CATEGORIES:
            raise ThinkError(f"unknown node category: {category}")
        if parent not in self._nodes:
            raise ThinkError("unknown parent node id")
        belief = _clamp_belief(_num(belief, "belief", 0.01, 0.99))
        return self._add(category, text, belief, parent, invariant)

    def update_belief(self, node_id, likelihood):
        """Bayes: P(H|E) = P(E|H)*P(H) / P(E), with
        P(E) = P(E|H)*P(H) + 0.5*(1-P(H))."""
        if node_id not in self._nodes:
            raise ThinkError("unknown node id")
        likelihood = _num(likelihood, "likelihood", 0.0, 1.0)
        node = self._nodes[node_id]
        prior = node["belief"]
        evidence = likelihood * prior + 0.5 * (1 - prior)
        posterior = likelihood * prior / evidence if evidence else prior
        node["belief"] = _clamp_belief(posterior)
        if node["belief"] >= 0.85:
            node["status"] = "verified"
        elif node["belief"] <= 0.25:
            node["status"] = "refuted"
        else:
            node["status"] = "active"
        return dict(node)

    def prune(self, threshold=0.25):
        """Mark refuted branches pruned; keep them in history."""
        threshold = _num(threshold, "threshold", 0.01, 0.99)
        pruned_now = []
        for node in self._nodes.values():
            if node["status"] == "refuted" and node["belief"] <= threshold:
                node["status"] = "pruned"
                self.pruned.append(dict(node))
                pruned_now.append(node["id"])
        return pruned_now

    def critical_path(self):
        """Highest-belief active child at each step, root to leaf."""
        path = [1]
        current = 1
        while self._children.get(current):
            active = [c for c in self._children[current]
                      if self._nodes[c]["status"] in ("active", "verified")]
            if not active:
                break
            current = max(active, key=lambda c: self._nodes[c]["belief"])
            path.append(current)
        return [dict(self._nodes[i]) for i in path]

    def nodes(self):
        return [dict(n) for n in self._nodes.values()]

    def to_ascii(self):
        lines = []

        def walk(node_id, prefix, last):
            node = self._nodes[node_id]
            mark = {"verified": "[v]", "refuted": "[x]",
                    "pruned": "[p]", "active": "[ ]"}[node["status"]]
            lines.append(f"{prefix}{'└── ' if last else '├── '}{mark} "
                         f"{node['text']} ({node['belief']:.2f})")
            kids = self._children.get(node_id, [])
            for i, kid in enumerate(kids):
                walk(kid, prefix + ("    " if last else "│   "), i == len(kids) - 1)

        walk(1, "", True)
        return "\n".join(lines)


# ---------------------------------------------------------------- risk gate

def classify_step(text, approved=False):
    """Classify a planned step LOW/MEDIUM/HIGH/CRITICAL from its text.

    HIGH/CRITICAL without explicit approval must not run: use
    :func:`check_checkpoint` to enforce that.
    """
    text = _text(text, "step")
    lowered = text.lower()
    if any(p in lowered for p in _CRITICAL_PATTERNS):
        level = "CRITICAL"
    elif any(p in lowered for p in _DESTRUCTIVE_PATTERNS):
        level = "CRITICAL"
    elif any(p in lowered for p in _CAPTCHA_PATTERNS):
        level = "HIGH"
    elif any(p in lowered for p in _HIGH_PATTERNS):
        level = "HIGH"
    else:
        level = "MEDIUM" if len(text) > 120 else "LOW"
    return {"level": level, "approved": bool(approved), "step": text}


def check_checkpoint(step, approved=False):
    """Raise CheckpointRequired for an unapproved HIGH/CRITICAL step."""
    result = classify_step(step, approved=approved)
    if result["level"] in ("HIGH", "CRITICAL") and not approved:
        raise CheckpointRequired(
            f"{result['level']} step requires explicit approval: {step!r}")
    return result


# ---------------------------------------------------------------- demo

def _demo():
    checks = []

    def check(name, ok):
        checks.append((name, bool(ok)))
        print(("PASS " if ok else "FAIL ") + name)
        return ok

    # --- staged pipeline
    pipe = run_pipeline("Plan a 32-second lyric video", {
        "plan": "typography-only, 9:16",
        "decompose": "title, verses, outro",
        "attempt": "draft v1",
        "verify": "CoVe pass",
        "reflect": "gold Naskh works",
        "decide": "ship v3",
    })
    check("pipeline has 7 stages", len(pipe["stages"]) == 7)
    check("pipeline simulated label", pipe["simulated"] is True)

    # --- assumption register + decision log
    reg = AssumptionRegister()
    reg.add("Gold Naskh reads well at 9:16", 0.8)
    reg.add("Motion graphics are wanted", 0.3)
    reg.challenge(2, upheld=False)
    check("assumption refuted", reg.all_items()[1]["status"] == "refuted")
    check("one open assumption", len(reg.open_items()) == 1)
    log = DecisionLog()
    log.record("Ship typography-only v3", "v3 accepted; no motion graphics",
               alternatives=["v2 with overlays", "v1 with motion"])
    check("decision log verifies", log.verify())

    # --- self-consistency: 4 vs 1 -> entropy 0.722 bits
    def sc_solver(question):
        sc_solver.calls += 1
        return ("Reasoning...\nAnswer: 395" if sc_solver.calls < 5
                else "Reasoning...\nAnswer: 396")
    sc_solver.calls = 0
    sc = self_consistency(sc_solver, "17 * 24 - 13", samples=5)
    check("self-consistency answer 395", sc["answer"] == "395")
    check("self-consistency entropy ~0.722",
          abs(sc["entropy_bits"] - 0.722) < 0.001)

    # --- self-refine converges on the stop phrase
    def sr_solver(role, text):
        if role == "draft":
            return "s = reversed(text)"
        if role == "critique":
            return "NO ISSUES" if "[::-1]" in text else "use slicing, not reversed()"
        return "s = text[::-1]"
    sr = self_refine(sr_solver, "reverse a string in Python", max_rounds=3)
    check("self-refine converged", sr["converged"] and "[::-1]" in sr["answer"])

    # --- reflexion: external evaluator, verbal lesson, retry passes
    def attempt(lesson):
        return "call .reverse() on the string" if not lesson else "use slicing [::-1]"
    def evaluate(output):
        return ("[::-1]" in output, "strings have no .reverse() method")
    rf = reflexion(attempt, evaluate, max_trials=3)
    check("reflexion passed on trial 2", rf["passed"] and rf["trials"] == 2)
    check("reflexion lesson written", "Lesson from failure" in rf["lesson"])

    # --- tree of thoughts: make 24 from 4, 9, 10, 13
    def propose(state):
        table = {
            "start": ["(13 - 9) = 4", "(10 - 4) = 6", "(13 - 10) = 3"],
            "(13 - 9) = 4": ["(10 - 4) = 6", "(13 - 4) = 9"],
            "(10 - 4) = 6": ["4 * 6 = 24", "(13 - 6) = 7"],
        }
        return table.get(state, ["4 * 6 = 24"])
    def value(state, step):
        return "sure" if step == "4 * 6 = 24" else ("likely" if "=" in step else "impossible")
    tot = tree_of_thoughts(propose, value, "start", depth=3, beam=2)
    check("tree of thoughts finds 24", tot["best"][-1] == "4 * 6 = 24")
    check("tree of thoughts explored > 0", tot["explored"] > 0)

    # --- debate: one wrong agent corrected after reading the others
    def make_agent(first, fixed):
        def agent(question, others):
            if others and "395" in others:
                return "Answer: 395"
            return f"Answer: {first}"
        return agent
    debate = multi_agent_debate(
        [make_agent("395", True), make_agent("396", True), make_agent("395", True)],
        "17 * 24 - 13", rounds=2)
    check("debate consensus 395", debate["answer"] == "395" and debate["consensus"] == 1.0)

    # --- least-to-most
    def decompose(problem):
        return ["small case: 2 x 3", "medium case: 6 x 10", problem]
    def solve(sub, ctx):
        return {"small case: 2 x 3": "6", "medium case: 6 x 10": "60"}.get(sub, "60")
    ltm = least_to_most(decompose, solve, "final case: 6 x 10")
    check("least-to-most answer 60", ltm["answer"] == "60")

    # --- thought map: Bayesian update, prune keeps history, critical path
    tm = ThoughtMap("Plan a 32-second lyric video")
    inv = tm.add_node("invariant", "no motion graphics, 9:16, typography first",
                      belief=0.99, parent=1, invariant=True)
    hyp = tm.add_node("hypothesis", "Gold Naskh typography only", belief=0.8, parent=1)
    tm.add_node("evidence", "v3 delivered and accepted", belief=0.9, parent=hyp)
    bad = tm.add_node("hypothesis", "Animated overlays", belief=0.5, parent=1)
    tm.update_belief(hyp, 0.97)
    tm.update_belief(bad, 0.05)
    check("thought map verifies hypothesis", tm._nodes[hyp]["status"] == "verified")
    check("thought map refutes bad branch", tm._nodes[bad]["status"] == "refuted")
    pruned = tm.prune()
    check("prune keeps history", bad in pruned and len(tm.pruned) == 1)
    path = tm.critical_path()
    check("critical path starts at goal, length >= 2",
          len(path) >= 2 and path[0]["category"] == "goal")
    print(tm.to_ascii())

    # --- risk gate
    check("risk gate LOW for plain step", classify_step("sketch the frame")["level"] == "LOW")
    check("risk gate CRITICAL for payment", classify_step("pay the invoice")["level"] == "CRITICAL")
    try:
        check_checkpoint("pay the invoice")
        check("risk gate stops unapproved payment", False)
    except CheckpointRequired:
        check("risk gate stops unapproved payment", True)
    check("risk gate allows approved payment",
          check_checkpoint("pay the invoice", approved=True)["level"] == "CRITICAL")

    failed = [name for name, ok in checks if not ok]
    print(f"\nthink_framework demo: {len(checks) - len(failed)}/{len(checks)} checks passed")
    if failed:
        print("FAILED:", ", ".join(failed))
        raise SystemExit(1)
    print("All think_framework checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(_demo())
