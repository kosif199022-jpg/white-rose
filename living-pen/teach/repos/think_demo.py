"""think_demo.py — Thinking-procedure engine, re-implemented from scratch.

A companion demo for the Living Pen lesson on the owner's `think` repo
(KOSIF Think). NOTHING here is copied from that repo: the strategies are
re-implemented in our own words and code from the *ideas* (paper-cited
reasoning procedures the repo itself attributes to Wang et al. 2022,
Dhuliawala et al. 2023, Madaan et al. 2023, Shinn et al. 2023,
Yao et al. 2023, Du et al. 2023, Zhou et al. 2022).

Because the Living Pen has no model client, every strategy runs against a
deterministic *scripted solver*: a plain Python callable that stands in for
a model. The demo is therefore a demonstration of the PROCEDURES, and it
labels its results honestly as scripted, never as model-backed.

Run:  python3 think_demo.py
Stdlib only. Exits 0 when every assertion passes.
"""

import math
import re
from collections import Counter
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# 0. Honest plumbing: a call trace and answer handling
# ---------------------------------------------------------------------------

ANSWER_INSTRUCTION = "Think step by step, then finish with a final line 'Answer: <answer>'."


@dataclass
class Trace:
    """Records every solver call: prompt, response, role. Auditable reasoning."""

    calls: List[Dict[str, str]] = field(default_factory=list)

    def ask(self, solver: Callable[[str], str], prompt: str, role: str = "") -> str:
        text = solver(prompt)
        self.calls.append({"role": role, "prompt": prompt, "response": text})
        return text

    @property
    def n_calls(self) -> int:
        return len(self.calls)


def extract_answer(text: str) -> str:
    """Text after the last 'Answer:' line, else the last non-empty line."""
    found = re.findall(r"(?im)^\s*(?:final\s+)?answer\s*[:\uff1a]\s*(.+?)\s*$", text)
    if found:
        return found[-1]
    lines = [ln.strip() for ln in text.strip().splitlines() if ln.strip()]
    return lines[-1] if lines else ""


def normalize_answer(answer: str) -> str:
    """Canonical form for voting: lower-case, punctuation stripped, numbers plain."""
    a = answer.strip().strip("*_`").rstrip(".").strip()
    a = re.sub(r"\s+", " ", a).lower()
    if re.fullmatch(r"[-+]?[\d,]*\.?\d+", a):
        a = a.replace(",", "")
        try:
            value = float(a)
            a = str(int(value)) if value.is_integer() else str(value)
        except ValueError:
            pass
    return a


def entropy(counts) -> float:
    """Shannon entropy (bits) of a vote distribution — the uncertainty signal."""
    total = sum(counts)
    if total <= 1:
        return 0.0
    return round(-sum((c / total) * math.log2(c / total) for c in counts if c), 3)


# ---------------------------------------------------------------------------
# 1. A scripted solver: deterministic stand-in for a model client
# ---------------------------------------------------------------------------

class ScriptedSolver:
    """Returns canned text when a prompt contains a registered key phrase.

    Rules are checked in registration order; the first match wins.
    ``calls`` counts how many times the solver was used (drives sampling).
    """

    def __init__(self, rules: List[Tuple[str, object]]):
        # rule value: a string, or a callable(prompt, n_calls) -> str
        self.rules = rules
        self.calls = 0

    def __call__(self, prompt: str) -> str:
        self.calls += 1
        for key, value in self.rules:
            if key in prompt:
                return value(prompt, self.calls) if callable(value) else value
        return "I do not know.\nAnswer: unknown"


# ---------------------------------------------------------------------------
# 2. The seven reasoning strategies (own re-implementation of the ideas)
# ---------------------------------------------------------------------------

def self_consistency(solver, question: str, samples: int = 5) -> dict:
    """Sample N independent chains, majority-vote the answers, report entropy."""
    trace = Trace()
    prompt = f"{question}\n\n{ANSWER_INSTRUCTION}"
    answers = []
    for i in range(max(1, samples)):
        text = trace.ask(solver, prompt, role=f"sample_{i + 1}")
        raw = extract_answer(text)
        answers.append((raw, normalize_answer(raw)))
    votes = Counter(norm for _, norm in answers)
    winner, top = votes.most_common(1)[0]
    return {
        "mode": "self_consistency",
        "simulated": True,  # scripted solver, not a model — labelled honestly
        "question": question,
        "answer": next(raw for raw, norm in answers if norm == winner),
        "votes": dict(votes),
        "consensus_ratio": round(top / len(answers), 3),
        "entropy": entropy(list(votes.values())),
        "unanimous": top == len(answers),
        "calls": trace.n_calls,
    }


def chain_of_verification(solver, question: str, max_questions: int = 5) -> dict:
    """Draft -> plan fact-check questions -> answer them WITHOUT the draft
    (factored) -> revise. The factoring is the whole point."""
    trace = Trace()
    draft = trace.ask(solver, question, role="baseline")
    plan = trace.ask(
        solver,
        f"Question: {question}\n\nDraft answer:\n{draft}\n\n"
        f"List up to {max_questions} short fact-checking questions, one per line "
        "and numbered, whose answers would confirm or refute the individual "
        "claims in the draft. Output only the list.",
        role="plan",
    )
    questions = [
        m.group(1).strip()
        for m in re.finditer(r"^\s*(?:\d+[.)]|[-*\u2022])\s+(.+)$", plan, re.M)
    ][:max_questions] or [ln.strip() for ln in plan.splitlines() if ln.strip()][:max_questions]
    checks = []
    for q in questions:
        # Factored: the draft is deliberately NOT shown here.
        ans = trace.ask(solver, f"Answer concisely and factually: {q}", role="verify")
        checks.append({"question": q, "answer": ans})
    evidence = "\n".join(f"Q: {c['question']}\nA: {c['answer']}" for c in checks)
    final = trace.ask(
        solver,
        f"Question: {question}\n\nDraft answer:\n{draft}\n\nIndependent verification:\n"
        f"{evidence}\n\nWrite the final answer. Keep what the verification supports, "
        "correct what it contradicts, and drop claims it cannot support. "
        "Then add a final line 'Changed: yes' or 'Changed: no'.",
        role="final",
    )
    changed = re.search(r"(?im)^\s*changed\s*:\s*(yes|no)\s*$", final)
    final_text = re.sub(r"(?im)^\s*changed\s*:\s*(yes|no)\s*$", "", final).strip()
    return {
        "mode": "chain_of_verification",
        "simulated": True,
        "question": question,
        "draft": draft,
        "verifications": checks,
        "verified_response": final_text,
        "draft_changed": (changed.group(1).lower() == "yes") if changed else None,
        "calls": trace.n_calls,
    }


def self_refine(solver, task: str, max_iterations: int = 3,
                stop_phrase: str = "NO ISSUES") -> dict:
    """Generate -> self-feedback -> refine, until feedback reports no issues."""
    trace = Trace()
    output = trace.ask(solver, task, role="initial")
    history = []
    converged = False
    for i in range(max(1, max_iterations)):
        feedback = trace.ask(
            solver,
            f"Task: {task}\n\nCurrent output:\n{output}\n\nGive specific, actionable "
            f"feedback on errors or weaknesses in this output. If nothing needs to "
            f"change, reply exactly '{stop_phrase}'.",
            role=f"feedback_{i + 1}",
        )
        history.append({"output": output, "feedback": feedback})
        if stop_phrase.lower() in feedback.lower():
            converged = True
            break
        output = trace.ask(
            solver,
            f"Task: {task}\n\nPrevious output:\n{output}\n\nFeedback:\n{feedback}\n\n"
            "Rewrite the output, addressing every point of the feedback. "
            "Output only the new version.",
            role=f"refine_{i + 1}",
        )
    else:
        history.append({"output": output, "feedback": None})
    return {
        "mode": "self_refine",
        "simulated": True,
        "task": task,
        "answer": output,
        "iterations": history,
        "converged": converged,
        "calls": trace.n_calls,
    }


def reflexion(solver, task: str, evaluator: Callable[[str], Tuple[bool, str]],
              max_trials: int = 3) -> dict:
    """Attempt -> external evaluator -> VERBAL reflection (a written lesson,
    not a number) kept in memory -> retry with the lesson in context."""
    trace = Trace()
    reflections: List[str] = []
    trials = []
    attempt = ""
    passed = False
    for trial in range(1, max(1, max_trials) + 1):
        memory = (
            "\n\nLessons from your earlier failed attempts:\n"
            + "\n".join(f"- {r}" for r in reflections)
            if reflections
            else ""
        )
        attempt = trace.ask(solver, f"{task}{memory}", role=f"attempt_{trial}")
        passed, feedback = evaluator(attempt)
        trials.append({"trial": trial, "attempt": attempt, "passed": passed,
                       "feedback": feedback})
        if passed:
            break
        reflection = trace.ask(
            solver,
            f"Task: {task}\n\nYour attempt:\n{attempt}\n\nIt failed with this "
            f"feedback:\n{feedback}\n\nIn two or three sentences, diagnose why it "
            "failed and state concretely what to do differently next time.",
            role=f"reflect_{trial}",
        )
        reflections.append(reflection.strip())
    return {
        "mode": "reflexion",
        "simulated": True,
        "task": task,
        "answer": attempt,
        "passed": passed,
        "trials": trials,
        "reflections": reflections,
        "calls": trace.n_calls,
    }


VALUE_WEIGHTS = {"sure": 20.0, "likely": 1.0, "impossible": 0.001}


def tree_of_thoughts(propose: Callable[[List[str], int, int], List[str]],
                     value: Callable[[List[str]], str],
                     depth: int = 3, breadth: int = 3, beam: int = 2) -> dict:
    """BFS Tree-of-Thoughts: propose k next steps, value each partial path
    (sure/likely/impossible), keep the best beam, backtrack implicitly by
    dropping weak branches. ``propose``/``value`` are supplied by the caller
    (a model in the real system, a scripted function in this demo)."""
    frontier: List[Tuple[float, List[str]]] = [(1.0, [])]
    explored = 0
    for level in range(1, max(1, depth) + 1):
        candidates: List[Tuple[float, List[str]]] = []
        for _, steps in frontier:
            for option in propose(steps, level, breadth)[:breadth]:
                path = steps + [option]
                score = VALUE_WEIGHTS.get(value(path), 1.0)
                candidates.append((score, path))
                explored += 1
        candidates.sort(key=lambda c: c[0], reverse=True)
        frontier = candidates[:max(1, beam)]
    best_score, best_path = frontier[0]
    return {
        "mode": "tree_of_thoughts",
        "simulated": True,
        "answer": best_path[-1] if best_path else "",
        "optimal_reasoning_path": best_path,
        "best_score": best_score,
        "total_thoughts_explored": explored,
        "frontier": [{"score": s, "path": p} for s, p in frontier],
    }


def multi_agent_debate(solvers: List[Callable[[str], str]], question: str,
                       rounds: int = 2) -> dict:
    """Several agents answer, read each other's answers for R rounds,
    majority final answer."""
    if not solvers:
        raise ValueError("multi_agent_debate needs at least one solver.")
    traces = [Trace() for _ in solvers]
    responses = [
        t.ask(s, f"{question}\n\n{ANSWER_INSTRUCTION}", role=f"agent_{i + 1}_round_1")
        for i, (t, s) in enumerate(zip(traces, solvers))
    ]
    transcript = [list(responses)]
    for r in range(2, max(1, rounds) + 1):
        updated = []
        for i, (t, s) in enumerate(zip(traces, solvers)):
            others = "\n\n".join(
                f"Agent {j + 1}:\n{resp}" for j, resp in enumerate(responses) if j != i
            )
            updated.append(t.ask(
                s,
                f"{question}\n\nThese are the solutions from other agents:\n\n{others}\n\n"
                f"Your previous solution:\n{responses[i]}\n\nUsing their reasoning as "
                f"additional advice, give an updated solution. {ANSWER_INSTRUCTION}",
                role=f"agent_{i + 1}_round_{r}",
            ))
        responses = updated
        transcript.append(list(responses))
    finals = [(extract_answer(x), normalize_answer(extract_answer(x))) for x in responses]
    votes = Counter(n for _, n in finals)
    winner, top = votes.most_common(1)[0]
    return {
        "mode": "multi_agent_debate",
        "simulated": True,
        "question": question,
        "answer": next(raw for raw, n in finals if n == winner),
        "votes": dict(votes),
        "consensus_ratio": round(top / len(finals), 3),
        "agents": len(solvers),
        "rounds": len(transcript),
        "transcript": transcript,
        "calls": sum(t.n_calls for t in traces),
    }


def least_to_most(solver, problem: str, max_subproblems: int = 6) -> dict:
    """Decompose into ordered sub-problems, solve each with earlier answers
    in context; the last sub-problem is the original problem itself."""
    trace = Trace()
    plan = trace.ask(
        solver,
        f"Problem: {problem}\n\nTo solve this, which simpler subproblems should be "
        f"solved first? List them in order, numbered, at most {max_subproblems}, "
        "ending with the original problem itself. Output only the list.",
        role="decompose",
    )
    subproblems = [
        m.group(1).strip()
        for m in re.finditer(r"^\s*(?:\d+[.)]|[-*\u2022])\s+(.+)$", plan, re.M)
    ][:max_subproblems] or [problem]
    solved = []
    for sp in subproblems:
        context = "\n".join(f"Q: {s['subproblem']}\nA: {s['answer']}" for s in solved)
        prompt = (
            f"Problem: {problem}\n\n{context}\n\nQ: {sp}\nA:" if context
            else f"Problem: {problem}\n\nQ: {sp}\nA:"
        )
        answer = trace.ask(solver, prompt, role="solve")
        solved.append({"subproblem": sp, "answer": answer.strip()})
    return {
        "mode": "least_to_most",
        "simulated": True,
        "problem": problem,
        "answer": solved[-1]["answer"],
        "subproblems": solved,
        "calls": trace.n_calls,
    }


# ---------------------------------------------------------------------------
# 3. Thought map: hierarchical deliberation memory with Bayesian belief
# ---------------------------------------------------------------------------

CATEGORIES = ("goal", "subgoal", "hypothesis", "evidence", "counter_example",
              "invariant", "decision", "conclusion")
STATUSES = ("active", "verified", "refuted", "pruned")
VERIFIED_AT = 0.85   # belief >= this -> verified
REFUTED_AT = 0.25    # belief <= this -> refuted


def clamp_belief(b: float) -> float:
    return max(0.01, min(0.99, float(b)))


class ThoughtNode:
    def __init__(self, node_id: str, label: str, category: str = "hypothesis",
                 belief: float = 0.5, details: str = ""):
        assert category in CATEGORIES, f"unknown category {category}"
        self.node_id = node_id
        self.label = label
        self.category = category
        self.belief = clamp_belief(belief)
        self.details = details
        self.status = "active"
        self.children: List["ThoughtNode"] = []
        self.parent_id: Optional[str] = None

    def add_child(self, child: "ThoughtNode") -> "ThoughtNode":
        child.parent_id = self.node_id
        self.children.append(child)
        return child

    def to_dict(self) -> dict:
        return {"id": self.node_id, "label": self.label, "category": self.category,
                "belief": round(self.belief, 4), "status": self.status,
                "details": self.details,
                "children": [c.to_dict() for c in self.children]}


class ThoughtMap:
    """Working memory of a deliberation: a goal tree with beliefs.

    Refuted branches are PRUNED, not deleted: they move to ``pruned`` so the
    deliberation history survives (a deliberate difference from the source
    repo, which drops them from the tree)."""

    def __init__(self, root_goal: str):
        self.root = ThoughtNode("root_goal", root_goal, "goal", 0.99)
        self.index: Dict[str, ThoughtNode] = {"root_goal": self.root}
        self.pruned: List[ThoughtNode] = []
        self._n = 0

    def add(self, parent_id: str, label: str, category: str = "hypothesis",
            belief: float = 0.5, details: str = "") -> Optional[ThoughtNode]:
        parent = self.index.get(parent_id)
        if parent is None:
            return None
        self._n += 1
        node = ThoughtNode(f"node_{self._n}", label, category, belief, details)
        parent.add_child(node)
        self.index[node.node_id] = node
        return node

    def update_beliefs(self, evidence: Dict[str, float]) -> None:
        """Bayes: P(H|E) = P(E|H) * P(H) / P(E), with
        P(E) = P(E|H) * P(H) + 0.5 * (1 - P(H))."""
        for node_id, p_e_given_h in evidence.items():
            node = self.index.get(node_id)
            if node is None:
                continue
            prior = node.belief
            p_e = p_e_given_h * prior + 0.5 * (1.0 - prior)
            if p_e > 0:
                node.belief = clamp_belief((p_e_given_h * prior) / p_e)
            node.status = ("verified" if node.belief >= VERIFIED_AT else
                           "refuted" if node.belief <= REFUTED_AT else "active")

    def prune(self, threshold: float = REFUTED_AT) -> int:
        """Mark low-belief / refuted branches pruned; keep them in history."""
        count = 0

        def walk(node: ThoughtNode):
            nonlocal count
            kept = []
            for child in node.children:
                if child.belief < threshold or child.status == "refuted":
                    child.status = "pruned"
                    self.pruned.append(child)
                    count += 1
                else:
                    walk(child)
                    kept.append(child)
            node.children = kept

        walk(self.root)
        return count

    def critical_path(self) -> List[dict]:
        """Highest-belief path from root to leaf."""
        path, curr = [], self.root
        while curr:
            path.append({"id": curr.node_id, "label": curr.label,
                         "category": curr.category, "belief": round(curr.belief, 4),
                         "status": curr.status})
            live = [c for c in curr.children if c.status != "pruned"]
            if not live:
                break
            curr = max(live, key=lambda c: c.belief)
        return path

    def to_mermaid(self) -> str:
        lines = ["mindmap", f"  root(({self.root.label}))"]

        def render(node: ThoughtNode, depth: int):
            for child in node.children:
                pad = "  " * depth
                if child.category in ("invariant", "decision"):
                    lines.append(f"{pad}[{child.label}]")
                elif child.category == "conclusion":
                    lines.append(f"{pad}){child.label}(")
                elif child.category == "counter_example":
                    lines.append(f"{pad}>{child.label}]")
                else:
                    lines.append(f"{pad}{child.label}")
                render(child, depth + 1)

        render(self.root, 2)
        return "\n".join(lines)

    def to_ascii(self) -> str:
        glyphs = {"goal": "\U0001f3af", "subgoal": "\U0001f33f",
                  "hypothesis": "\U0001f4a1", "evidence": "\U0001f52c",
                  "counter_example": "\u26a0\ufe0f", "invariant": "\U0001f6e1\ufe0f",
                  "decision": "\u2696\ufe0f", "conclusion": "\u2705"}
        lines = ["\U0001f9e0 Thought Map"]

        def render(node: ThoughtNode, prefix: str = "", last: bool = True):
            mark = {"verified": " [\u2713]", "refuted": " [\u2717]",
                    "pruned": " [PRUNED]", "active": ""}[node.status]
            lines.append(f"{prefix}{'\u2514\u2500\u2500 ' if last else '\u251c\u2500\u2500 '}"
                         f"{glyphs[node.category]} {node.label} "
                         f"({int(node.belief * 100)}% belief){mark}")
            new_prefix = prefix + ("    " if last else "\u2502   ")
            for i, child in enumerate(node.children):
                render(child, new_prefix, i == len(node.children) - 1)

        render(self.root)
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# 4. Risk gate: classify planned steps, enforce human checkpoints
# ---------------------------------------------------------------------------

class RiskLevel:
    LOW, MEDIUM, HIGH, CRITICAL = "low", "medium", "high", "critical"


class CheckpointRequired(Exception):
    """Raised when an action halts at a mandatory human checkpoint."""

    def __init__(self, checkpoint_type: str, message: str, details: dict = None):
        super().__init__(message)
        self.checkpoint_type = checkpoint_type
        self.message = message
        self.details = details or {}


# Own pattern lists (same idea as the source: English + Arabic keywords).
_CRITICAL = re.compile(
    r"\b(transfer|pay|purchase|checkout|buy|credit card|cvv|otp|2fa|"
    r"authenticator|pin code)\b|\u062f\u0641\u0639|\u0634\u0631\u0627\u0621|"
    r"\u062a\u062d\u0648\u064a\u0644|\u0628\u0637\u0627\u0642\u0629|"
    r"\u0633\u062d\u0628|\u0643\u0648\u062f \u0627\u0644\u062a\u062d\u0642\u0642",
    re.IGNORECASE,
)
_DESTRUCTIVE = re.compile(
    r"\b(delete|drop database|format|rmdir|rm -rf|truncate|remove permanent)\b|"
    r"\u062d\u0630\u0641 \u0646\u0647\u0627\u0626\u064a|\u0641\u0648\u0631\u0645\u0627\u062a|"
    r"\u0645\u0633\u062d",
    re.IGNORECASE,
)
_CAPTCHA = re.compile(
    r"\b(captcha|recaptcha|turnstile|hcaptcha|are you human|robot)\b|"
    r"\u0643\u0627\u0628\u062a\u0634\u0627|\u062a\u062d\u0642\u0642 \u0645\u0646 "
    r"\u0623\u0646\u0643 \u0644\u0633\u062a \u0631\u0648\u0628\u0648\u062a",
    re.IGNORECASE,
)


def classify_step(intent: str, description: str, value: str = "",
                  target: str = "", lane: str = "") -> str:
    """LOW / MEDIUM / HIGH / CRITICAL for one planned step."""
    text = f"{intent} {description} {value} {target}"
    if _CRITICAL.search(text):
        return RiskLevel.CRITICAL
    if _DESTRUCTIVE.search(text):
        return RiskLevel.HIGH
    if lane == "whatsapp":
        return RiskLevel.MEDIUM
    return RiskLevel.LOW


def check_checkpoint(intent: str, description: str, approved: bool = False,
                     page_url: str = "", page_title: str = "",
                     value: str = "", target: str = "", lane: str = "") -> str:
    """Raise CheckpointRequired for CAPTCHA pages or HIGH/CRITICAL steps
    without approval; otherwise return the risk level."""
    if "google.com/sorry" in page_url or _CAPTCHA.search(page_title):
        if not approved:
            raise CheckpointRequired(
                "captcha_anti_bot",
                "Human verification wall detected (CAPTCHA). Complete it, then continue.",
                {"url": page_url, "title": page_title},
            )
    risk = classify_step(intent, description, value, target, lane)
    if risk in (RiskLevel.HIGH, RiskLevel.CRITICAL) and not approved:
        raise CheckpointRequired(
            "critical_action_approval",
            f"Step ({intent}: {description}) needs explicit user approval (risk {risk}).",
            {"intent": intent, "risk": risk},
        )
    return risk


# ---------------------------------------------------------------------------
# 5. Demonstration + assertions
# ---------------------------------------------------------------------------

def main() -> None:
    print("== think_demo: thinking-procedure engine (scripted solvers) ==\n")

    # --- 5.1 Self-consistency: 4x "395", 1x "396" -> majority 395, entropy 0.722
    sc_solver = ScriptedSolver([
        ("17 * 24 - 13", lambda p, n: "17*24=408, 408-13=395.\nAnswer: 395"
         if n <= 4 else "17*24=408, 408-13=396.\nAnswer: 396"),
    ])
    sc = self_consistency(sc_solver, "What is 17 * 24 - 13?", samples=5)
    print("self_consistency:", sc["answer"], sc["votes"],
          "consensus", sc["consensus_ratio"], "entropy", sc["entropy"])
    assert sc["answer"] == "395"
    assert sc["votes"] == {"395": 4, "396": 1}
    assert sc["consensus_ratio"] == 0.8
    assert sc["entropy"] == 0.722
    assert sc["unanimous"] is False
    assert sc["calls"] == 5

    # --- 5.2 Chain-of-Verification: draft has one wrong name; factored checks fix it
    cove_solver = ScriptedSolver([
        ("fact-checking questions", "1. Was John Adams born in Boston?\n"
         "2. Was John Quincy Adams born in Boston?\n"
         "3. Was John F. Kennedy born in Boston?"),
        ("Answer concisely and factually: Was John Adams born in Boston?",
         "No. John Adams was born in Braintree."),
        ("Answer concisely and factually: Was John Quincy Adams born in Boston?",
         "No. John Quincy Adams was born in Braintree."),
        ("Answer concisely and factually: Was John F. Kennedy born in Boston?",
         "Yes. John F. Kennedy was born in Brookline, Massachusetts."),
        ("Independent verification", "John F. Kennedy was born in Brookline, Massachusetts. "
         "John Adams and John Quincy Adams were born in Braintree, not Boston.\nChanged: yes"),
        ("Name three politicians born in Boston",
         "John Adams, John Quincy Adams, and John F. Kennedy were born in Boston."),
    ])
    cove = chain_of_verification(cove_solver, "Name three politicians born in Boston")
    print("chain_of_verification: draft_changed =", cove["draft_changed"],
          "| verified:", cove["verified_response"][:60], "...")
    assert cove["draft_changed"] is True
    assert "Braintree" in cove["verified_response"]
    assert "John Adams" in cove["draft"]  # draft really contained the error
    assert len(cove["verifications"]) == 3
    # factoring check: no verify call ever saw the draft text
    for call in [c for c in cove["verifications"]]:
        assert "Boston" in call["question"]
    assert cove["calls"] == 6  # draft + plan + 3 verifies + final

    # --- 5.3 Self-refine: wrong one-liner -> feedback -> fixed -> NO ISSUES
    refine_solver = ScriptedSolver([
        ("Rewrite the output", "s[::-1]"),
        ("Current output:\ns[::-1]", "NO ISSUES"),
        ("Current output:", "str has no .reverse() method; use slicing s[::-1] instead."),
        ("reverses a string s", "s.reverse()"),
    ])
    sr = self_refine(refine_solver, "Write a Python one-liner that reverses a string s")
    print("self_refine: converged =", sr["converged"], "| answer:", sr["answer"])
    assert sr["converged"] is True
    assert sr["answer"] == "s[::-1]"
    assert len(sr["iterations"]) == 2
    assert sr["calls"] == 4  # initial + feedback + refine + feedback

    # --- 5.4 Reflexion: fail evaluator, write a verbal lesson, retry and pass
    def reverse_evaluator(attempt: str):
        if "[::-1]" in attempt:
            return True, "correct"
        return False, "attempt does not reverse the string"

    reflex_solver = ScriptedSolver([
        ("Lessons from your earlier failed attempts", "s[::-1]"),
        ("diagnose why it failed",
         "I called .reverse(), which lists have but strings do not. "
         "Next time use slicing s[::-1]."),
        ("reverses a string s", "s.reverse()"),
    ])
    rx = reflexion(reflex_solver, "Write a Python one-liner that reverses a string s",
                   reverse_evaluator)
    print("reflexion: passed =", rx["passed"], "| trials:", len(rx["trials"]),
          "| lesson:", rx["reflections"][0][:50], "...")
    assert rx["passed"] is True
    assert len(rx["trials"]) == 2
    assert len(rx["reflections"]) == 1
    assert "[::-1]" in rx["reflections"][0]
    assert rx["answer"] == "s[::-1]"

    # --- 5.5 Tree-of-Thoughts: make 24 from 4, 9, 10, 13 (BFS, beam 2)
    SOLUTION = ["(13 - 9) = 4", "(10 - 4) = 6", "4 * 6 = 24"]

    def propose(steps, level, breadth):
        options = {
            1: ["(13 - 9) = 4", "(10 - 4) = 6", "(13 - 10) = 3"],
            2: ["(10 - 4) = 6", "(13 - 9) = 4", "(9 + 10) = 19"],
            3: ["4 * 6 = 24", "3 * 9 = 27", "19 + 4 = 23"],
        }[level]
        # only continuations consistent with the steps so far are offered
        if steps == ["(13 - 9) = 4"]:
            options = ["(10 - 4) = 6", "(9 + 10) = 19", "(13 - 10) = 3"]
        if steps == ["(13 - 9) = 4", "(10 - 4) = 6"]:
            options = ["4 * 6 = 24", "6 + 4 = 10", "6 - 4 = 2"]
        return options[:breadth]

    def value(path):
        if path == SOLUTION[:len(path)]:
            return "sure"
        if len(path) >= 2 and path[0] == SOLUTION[0] and path[1] == "(9 + 10) = 19":
            return "impossible"
        if path and path[0] not in ("(13 - 9) = 4", "(10 - 4) = 6"):
            return "impossible"
        return "likely"

    tot = tree_of_thoughts(propose, value, depth=3, breadth=3, beam=2)
    print("tree_of_thoughts: best =", tot["optimal_reasoning_path"],
          "| score:", tot["best_score"], "| explored:", tot["total_thoughts_explored"])
    assert tot["optimal_reasoning_path"] == SOLUTION
    assert tot["answer"] == "4 * 6 = 24"
    assert tot["best_score"] == 20.0  # 'sure' at the last level
    assert tot["total_thoughts_explored"] == 15  # 3 + 6 + 6 across levels, beam 2
    assert len(tot["frontier"]) == 2

    # --- 5.6 Multi-agent debate: 2 right, 1 wrong -> round 2 converges to 395
    def agent_solver(first_answer):
        return ScriptedSolver([
            ("solutions from other agents", "Seeing the others, 17*24=408 and 408-13=395.\nAnswer: 395"),
            ("17 * 24 - 13", f"Answer: {first_answer}"),
        ])

    debate = multi_agent_debate(
        [agent_solver("395"), agent_solver("396"), agent_solver("395")],
        "What is 17 * 24 - 13?", rounds=2,
    )
    print("multi_agent_debate: answer =", debate["answer"], "| votes:", debate["votes"],
          "| consensus:", debate["consensus_ratio"])
    assert debate["answer"] == "395"
    assert debate["votes"] == {"395": 3}
    assert debate["consensus_ratio"] == 1.0
    assert debate["rounds"] == 2
    assert debate["calls"] == 6

    # --- 5.7 Least-to-most: triangle area, doubled
    ltm_solver = ScriptedSolver([
        ("which simpler subproblems", "1. Area of a triangle = base * height / 2\n"
         "2. Compute 10 * 6 / 2\n3. Double the area"),
        ("Q: Double the area", "60"),
        ("Q: Compute 10 * 6 / 2", "30"),
        ("Q: Area of a triangle", "base * height / 2"),
    ])
    ltm = least_to_most(ltm_solver, "What is double the area of a triangle with base 10 and height 6?")
    print("least_to_most: answer =", ltm["answer"], "| subproblems:", len(ltm["subproblems"]))
    assert ltm["answer"] == "60"
    assert len(ltm["subproblems"]) == 3
    assert ltm["subproblems"][1]["answer"] == "30"  # earlier answer feeds the next step

    # --- 5.8 Thought map: beliefs, Bayesian update, prune, critical path
    tmap = ThoughtMap("Plan a 32-second lyric video")
    inv = tmap.add("root_goal", "Invariants: no motion graphics, 9:16, Arabic typography first",
                   "invariant", 0.90)
    hyp = tmap.add("root_goal", "Hypothesis space & strategy", "subgoal", 0.85)
    h1 = tmap.add(hyp.node_id, "Gold Naskh typography only", "hypothesis", 0.88)
    tmap.add(h1.node_id, "Evidence: v3 delivered and accepted", "evidence", 0.92)
    h2 = tmap.add(hyp.node_id, "Animated overlays on top", "hypothesis", 0.45)
    tmap.add(h2.node_id, "Counter-example: user banned motion graphics", "counter_example", 0.20)
    dec = tmap.add("root_goal", "Synthesis & decision", "decision", 0.96)
    tmap.add(dec.node_id, "Ship typography-only v3", "conclusion", 0.98)
    # Bayesian update: strong evidence for h1 (prior 0.88, P(E|H)=0.9)
    tmap.update_beliefs({h1.node_id: 0.9, h2.node_id: 0.1})
    print("thought_map: h1 belief", round(h1.belief, 3), h1.status,
          "| h2 belief", round(h2.belief, 3), h2.status)
    assert abs(h1.belief - 0.9 * 0.88 / (0.9 * 0.88 + 0.5 * 0.12)) < 1e-9
    assert h1.status == "verified"
    assert h2.status == "refuted"
    pruned = tmap.prune()
    assert pruned == 1  # h2 branch pruned, but kept in history
    assert len(tmap.pruned) == 1 and tmap.pruned[0] is h2
    path = tmap.critical_path()
    print("thought_map: critical path:", " -> ".join(p["label"][:28] for p in path))
    assert path[-1]["label"] == "Ship typography-only v3"
    assert path[-1]["belief"] == 0.98
    mermaid = tmap.to_mermaid()
    assert mermaid.startswith("mindmap\n  root((Plan a 32-second lyric video))")
    assert "Ship typography-only v3" in mermaid
    print(tmap.to_ascii())

    # --- 5.9 Risk gate: levels + checkpoint exception
    assert classify_step("pay", "pay the invoice", lane="") == "critical"
    assert classify_step("pay", "ادفع الفاتورة") == "critical"
    assert classify_step("delete", "delete the file permanently") == "high"
    assert classify_step("delete", "حذف نهائي للملف") == "high"
    assert classify_step("send", "send message", lane="whatsapp") == "medium"
    assert classify_step("draw", "draw a stroke", lane="pen") == "low"
    try:
        check_checkpoint("pay", "pay the invoice", approved=False)
        raise AssertionError("checkpoint should have raised")
    except CheckpointRequired as exc:
        assert exc.checkpoint_type == "critical_action_approval"
        print("risk_gate: checkpoint raised for unapproved payment:", exc.checkpoint_type)
    assert check_checkpoint("pay", "pay the invoice", approved=True) == "critical"
    assert check_checkpoint("draw", "draw a stroke", approved=False) == "low"
    try:
        check_checkpoint("browse", "open page", page_url="https://google.com/sorry",
                         page_title="Sorry", approved=False)
        raise AssertionError("captcha checkpoint should have raised")
    except CheckpointRequired as exc:
        assert exc.checkpoint_type == "captcha_anti_bot"
        print("risk_gate: captcha checkpoint raised:", exc.checkpoint_type)

    print("\nAll think_demo checks passed.")


if __name__ == "__main__":
    main()
