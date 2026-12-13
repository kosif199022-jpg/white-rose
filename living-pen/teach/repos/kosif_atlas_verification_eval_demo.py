#!/usr/bin/env python3
"""kosif-atlas verification & evaluation cluster — demo.

Original code written from scratch for this lesson. It distils, in our own
words, the patterns of 16 kosif-atlas skills (see the companion lesson file
kosif-atlas-verification-evaluation.md): command resolution + evidence lines,
live verification, symbol fact-checking, a claims ledger, anchored judges with
calibration, golden sets, the eval ladder, pass@k / pass^k, the regression
gate, the gold-standard rubric loop, a static QA gate, composite scoring with
an anti-pattern penalty, cold-repo grading with honest n/a, and an agent-eval
harness with hardening. No skill code was copied.

Run:  python3 kosif_atlas_verification_eval_demo.py
Exit:  0 on success (all assertions pass); non-zero otherwise.
Figure: kosif_atlas_verification_eval_figure.png (written next to this file).
"""

from __future__ import annotations

import math
import statistics
import sys
from dataclasses import dataclass, field

HERE = __file__.rsplit("/", 1)[0] if "/" in __file__ else "."
FIGURE = f"{HERE}/kosif_atlas_verification_eval_figure.png"


def check(cond: bool, msg: str) -> None:
    if not cond:
        raise AssertionError(msg)


# ---------------------------------------------------------------------------
# 1. Command resolution (quiver: verification) + evidence lines
# ---------------------------------------------------------------------------
STACK_TABLE = {
    "python": ("python -m pytest", "python -m build"),
    "node": ("CI=true npm run test", "npm run build"),
    "go": ("go test ./...", "go build ./..."),
    "rust": ("cargo test", "cargo build"),
}


@dataclass
class Resolution:
    test: str | None
    build: str | None
    source: str  # 'docs' | 'stack' | 'none'
    reason: str = ""


def resolve_commands(docs_command: str | None, stack: str | None,
                     declared: bool, on_path: bool) -> Resolution:
    """Resolve once, before work: docs, then stack, then none (a value)."""
    if docs_command:
        cmd, source = docs_command, "docs"
    elif stack and stack in STACK_TABLE:
        cmd, source = STACK_TABLE[stack][0], "stack"
    else:
        return Resolution(None, None, "none", "no docs command and no known stack")
    # A command that fails confirmation resolves to none, never to a guess.
    if not declared:
        return Resolution(None, None, "none", "command not declared in the manifest")
    if not on_path:
        return Resolution(None, None, "none", "tool not on PATH")
    build = STACK_TABLE[stack][1] if stack in STACK_TABLE else None
    return Resolution(cmd, build, source)


def evidence_line(outcome: str, command: str, exit_code: int | None,
                  summary: str = "", failing_test: str = "",
                  error_line: str = "", reason: str = "") -> str:
    """One evidence line. Pass needs this run's exit code + summary line."""
    if outcome == "pass":
        check(exit_code == 0, "pass requires exit 0")
        check(summary.strip() != "", "pass requires the runner's summary line")
        return f"pass:    {command} -> exit 0: {summary}"
    if outcome == "fail":
        check(failing_test and error_line, "fail needs first failing test + first error line")
        return f"fail:    {command} -> exit {exit_code}: {failing_test} -- {error_line}"
    return f"skipped: {reason}"


def is_real_pass(exit_code: int, tests_executed: int) -> bool:
    """Exit 0 is not evidence: at least one test must have executed."""
    return exit_code == 0 and tests_executed > 0


# ---------------------------------------------------------------------------
# 2. Live verification (condux: live-verification)
# ---------------------------------------------------------------------------
@dataclass
class LiveClaim:
    text: str
    evidence: str = ""      # artifact path / observed response
    verdict: str = "unverified"  # 'verified' | 'failed' | 'unverified' | 'skipped'
    attempts: int = 0


class LiveVerification:
    def __init__(self, target: str):
        self.target, self.claims = target, []

    def add(self, text: str) -> LiveClaim:
        claim = LiveClaim(text)
        self.claims.append(claim)
        return claim

    def drive(self, claim: LiveClaim, observed: str | None, max_attempts: int = 2) -> str:
        """Two failed attempts on the same claim is the ceiling."""
        claim.attempts += 1
        if claim.attempts > max_attempts:
            raise ValueError(f"attempt ceiling ({max_attempts}) hit on claim: {claim.text}")
        if observed is None:
            claim.verdict = "unverified"
        elif observed == "FAIL":
            claim.verdict = "failed"
        else:
            claim.verdict, claim.evidence = "verified", observed
        return claim.verdict

    def report(self) -> dict:
        verdicts = [c.verdict for c in self.claims]
        return {"target": self.target,
                "verified": verdicts.count("verified"),
                "failed": verdicts.count("failed"),
                "unverified": verdicts.count("unverified"),
                "skipped": verdicts.count("skipped"),
                "total": len(self.claims)}


# ---------------------------------------------------------------------------
# 3. Symbol fact-checker (bullpen: fact-checker)
# ---------------------------------------------------------------------------
class SymbolRegistry:
    """The installed code is the truth; memory is only a prior."""

    def __init__(self, real_symbols: dict[str, str]):
        self.real = real_symbols  # name -> where it was confirmed

    def check(self, name: str) -> tuple[str, str]:
        if name in self.real:
            return "confirmed", self.real[name]
        return "unverified", "no such symbol in the installed code"

    def use(self, name: str) -> str:
        status, where = self.check(name)
        if status != "confirmed":
            raise ValueError(f"refusing invented symbol {name!r} ({where})")
        return where


# ---------------------------------------------------------------------------
# 4. Claims ledger (digital-marketing-pro: verify-claims)
# ---------------------------------------------------------------------------
@dataclass
class Claim:
    text: str
    kind: str                      # statistical | ranking | award | citation | performance | temporal
    evidence_value: str | None = None
    evidence_date: str = ""        # YYYY-MM-DD
    verdict: str = "unverified"    # verified | partially | unverified | contradicted


class ClaimsLedger:
    STALE_AFTER_DAYS = 365

    def __init__(self):
        self.claims: list[Claim] = []

    def add(self, claim: Claim) -> None:
        self.claims.append(claim)

    def verify(self, claim: Claim, tolerance: float = 0.0) -> str:
        if claim.evidence_value is None:
            claim.verdict = "unverified"
            return claim.verdict
        # A numeric claim is verified only when the evidence value matches.
        try:
            claimed = float("".join(ch for ch in claim.text if ch.isdigit() or ch in ".-"))
            actual = float(claim.evidence_value)
            claim.verdict = "verified" if abs(claimed - actual) <= tolerance else "contradicted"
        except ValueError:
            claim.verdict = "partially" if claim.evidence_value in claim.text else "unverified"
        return claim.verdict

    def score(self) -> float:
        good = sum(1 for c in self.claims if c.verdict in ("verified", "partially"))
        return good / len(self.claims) if self.claims else 0.0

    def stale(self, claim: Claim, today: str) -> bool:
        if not claim.evidence_date:
            return False
        y0, m0, d0 = (int(x) for x in claim.evidence_date.split("-"))
        y1, m1, d1 = (int(x) for x in today.split("-"))
        days = (y1 - y0) * 365 + (m1 - m0) * 30 + (d1 - d0)
        return days > self.STALE_AFTER_DAYS


# ---------------------------------------------------------------------------
# 5. Anchored judge + calibration (llm-evaluation-engineering: build-llm-judge,
#    eval-ladder: judge-alignment, llm-application-dev: llm-evaluation)
# ---------------------------------------------------------------------------
@dataclass
class AnchoredCriterion:
    name: str
    anchors: dict[int, str]  # level -> what that level looks like
    hard_gate: bool = False

    def judge(self, level: int, reason: str) -> dict:
        check(level in self.anchors, f"level {level} has no anchor for {self.name}")
        check(reason.strip() != "", "a verdict without a reason is not auditable")
        verdict = "pass" if (level >= 1 and not self.hard_gate) or (self.hard_gate and level >= 1) else "fail"
        if self.hard_gate:
            verdict = "pass" if level >= 1 else "fail"
        return {"criterion": self.name, "level": level,
                "anchor": self.anchors[level], "reason": reason, "verdict": verdict}


def cohens_kappa(human: list[int], judge: list[int]) -> float:
    check(len(human) == len(judge) and len(human) > 0, "kappa needs equal non-empty label lists")
    n = len(human)
    agree = sum(1 for h, j in zip(human, judge) if h == j) / n
    labels = sorted(set(human) | set(judge))
    expected = sum((human.count(l) / n) * (judge.count(l) / n) for l in labels)
    return (agree - expected) / (1 - expected) if expected < 1 else 1.0


def judge_tpr_tnr(human: list[int], judge: list[int]) -> tuple[float, float]:
    """TPR and TNR separately — never raw agreement alone."""
    tp = sum(1 for h, j in zip(human, judge) if h == 1 and j == 1)
    fn = sum(1 for h, j in zip(human, judge) if h == 1 and j == 0)
    tn = sum(1 for h, j in zip(human, judge) if h == 0 and j == 0)
    fp = sum(1 for h, j in zip(human, judge) if h == 0 and j == 1)
    tpr = tp / (tp + fn) if tp + fn else 0.0
    tnr = tn / (tn + fp) if tn + fp else 0.0
    return tpr, tnr


def pairwise_winner(a_score: float, b_score: float, swap: bool) -> str:
    """Pairwise verdict. The swap only changes which side is shown (it defeats
    position bias in presentation); the verdict names the winning item, so it
    must not change with the swap."""
    _ = swap  # presentation detail; the item names A/B are fixed
    return "A" if a_score >= b_score else "B"


# ---------------------------------------------------------------------------
# 6. Golden set (claude-app-engineering: eval-golden-set-builder)
# ---------------------------------------------------------------------------
STRATA = {"happy": 0.40, "edge": 0.30, "adversarial": 0.20, "regression": 0.10}


def golden_set_ok(counts: dict[str, int], binary: bool) -> tuple[bool, str]:
    total = sum(counts.values())
    minimum = 50 if binary else 100
    if total < minimum:
        return False, f"set of {total} is below the minimum {minimum}"
    for stratum, target in STRATA.items():
        share = counts.get(stratum, 0) / total
        if abs(share - target) > 0.10:
            return False, f"stratum {stratum} is {share:.0%}, target {target:.0%}"
    return True, f"set of {total} meets the strata mix and the minimum {minimum}"


def delta_is_noise(delta: float) -> bool:
    return abs(delta) < 0.02


# ---------------------------------------------------------------------------
# 7. Eval ladder (eval-ladder) + pass@k / pass^k + regression gate
# ---------------------------------------------------------------------------
LADDER = [
    (0, "structural", "broken plumbing"),
    (1, "discriminating corpus", "a gate that stopped gating"),
    (2, "code assertion", "anything a deterministic predicate can decide"),
    (3, "llm judge", "residual subjective failures"),
    (4, "trajectory / decision point", "wrong route, wrong tool, wrong order"),
    (5, "outcome / environment state", "it said done but nothing happened"),
    (6, "sandboxed cross-harness e2e", "harness-dependent behaviour"),
    (7, "human demonstration", "whether the change is worth having"),
]


def audit_tier(proves: str, cannot_prove: str, grader_validated: bool,
               metric: str, goes_red_how: str) -> dict:
    """The five audit questions; a tier that cannot answer #2 or #5 is decoration."""
    check(bool(proves), "a tier must state what it proves")
    check(bool(cannot_prove), "a tier with no blind spot is being over-claimed")
    check(bool(goes_red_how), "a tier that cannot go red is not a gate")
    return {"proves": proves, "blind_spot": cannot_prove,
            "grader_validated": grader_validated, "metric": metric,
            "goes_red_how": goes_red_how, "is_gate": True}


def pass_at_k(results: list[list[bool]], k: int) -> float:
    """Share of tasks with at least one success in k trials (capability)."""
    return sum(1 for r in results if any(r[:k])) / len(results)


def pass_pow_k(results: list[list[bool]], k: int) -> float:
    """Share of tasks where ALL k trials succeed (reliability)."""
    return sum(1 for r in results if all(r[:k])) / len(results)


def regression_gate(baseline: float, current: float, tolerance: float = 0.0) -> int:
    """Exit 3 on regression — never a warning that can be ignored."""
    return 3 if current < baseline - tolerance else 0


# ---------------------------------------------------------------------------
# 8. Gold-standard rubric loop (report-regeneration: report-gold-standard-rubric)
# ---------------------------------------------------------------------------
@dataclass
class DimensionScore:
    name: str
    status: str            # 'pass' | 'fail' | 'unverified'
    anchor_pass: bool
    judged_score: float | None = None  # N=3 median, only when the anchor is green


def score_dimension(name: str, anchor_pass: bool, judged: list[float] | None,
                    hard_floor: bool = False) -> DimensionScore:
    """A judged score can never rescue a red anchor. The hard floor fails closed."""
    if hard_floor and not anchor_pass:
        return DimensionScore(name, "unverified", False)
    if not anchor_pass:
        return DimensionScore(name, "fail", False)
    if judged is None:
        return DimensionScore(name, "pass", True)
    return DimensionScore(name, "pass" if judged_median(judged) >= 0.8 else "fail",
                          True, judged_median(judged))


def judged_median(scores: list[float]) -> float:
    check(len(scores) >= 3, "a judged median needs N=3 samples")
    return statistics.median(scores)


def terminate(iterations: list[dict]) -> str:
    """PASS or plateau(2 consecutive no-improvement) or cap(6), whichever fires first."""
    if iterations and all(s.status == "pass" for s in iterations[-1]["scores"]):
        return "PASS"
    if len(iterations) >= 6:
        return "cap"
    if len(iterations) >= 2 and not iterations[-1]["improved"] and not iterations[-2]["improved"]:
        return "plateau"
    return "continue"


def accept_revision(prev: list[DimensionScore], new: list[DimensionScore],
                    target: str) -> bool:
    """Monotonic ratchet: accept only if the target improves and nothing drops."""
    prev_map = {s.name: s for s in prev}
    new_map = {s.name: s for s in new}
    order = {"fail": 0, "unverified": 1, "pass": 2}
    if order[new_map[target].status] <= order[prev_map[target].status]:
        return False
    if any(order[new_map[n].status] < order[prev_map[n].status] for n in prev_map):
        return False
    if prev_map["Accurate"].status == "pass" and new_map["Accurate"].status != "pass":
        return False  # the hard floor never regresses, whatever the target was
    return True


def node_budget_exceeded(edit_counts: dict[str, int], node: str, budget: int = 2) -> bool:
    return edit_counts.get(node, 0) >= budget


# ---------------------------------------------------------------------------
# 9. Static QA gate (skill-quality: check) + composite score (plugin-eval)
# ---------------------------------------------------------------------------
@dataclass
class StaticCheck:
    name: str
    severity: str  # 'FAIL' | 'WARN'
    passed: bool


def static_gate(checks: list[StaticCheck]) -> tuple[bool, list[str], list[str]]:
    fails = [c.name for c in checks if c.severity == "FAIL" and not c.passed]
    warns = [c.name for c in checks if c.severity == "WARN" and not c.passed]
    return (len(fails) == 0, fails, warns)


def validate_eval_case(case: dict) -> bool:
    """A case that cannot be graded is not an eval."""
    return bool(case.get("id")) and bool(case.get("prompt")) and any(
        case.get(k) for k in ("expected_output", "expectations", "assertions"))


def composite_score(dimensions: dict[str, float | None],
                    weights: dict[str, float], anti_patterns: int) -> float:
    """Weighted sum, renormalised over measured dimensions only; penalty floor 50%."""
    measured = {k: v for k, v in dimensions.items() if v is not None}
    check(bool(measured), "no measured dimension: nothing to score")
    total_w = sum(weights[k] for k in measured)
    score = sum(measured[k] * weights[k] for k in measured) / total_w
    penalty = max(0.5, 1.0 - 0.05 * anti_patterns)
    return 100.0 * score * penalty


def letter_grade(score: float) -> str:
    if score >= 97: return "A+"
    if score >= 90: return "A"
    if score >= 80: return "B"
    if score >= 70: return "C"
    if score >= 60: return "D"
    return "F"


# ---------------------------------------------------------------------------
# 10. Cold-repo grade (shipwright-grade: grade) + agent harness (ai-agent-engineering)
# ---------------------------------------------------------------------------
@dataclass
class GradeDimension:
    name: str
    status: str  # 'ok' | 'gap' | 'n/a'
    detail: str


def cold_grade(dimensions: list[GradeDimension]) -> tuple[str, float, int]:
    """n/a dimensions are excluded from the score, never faked as zero."""
    measured = [d for d in dimensions if d.status != "n/a"]
    na_count = len(dimensions) - len(measured)
    if not measured:
        return "n/a", 0.0, na_count
    score = sum(1 for d in measured if d.status == "ok") / len(measured)
    return letter_grade(score * 100), score, na_count


@dataclass
class AgentTaskResult:
    task: str
    completed: bool
    steps: int
    tool_errors: int
    cost: float
    seconds: float


def agent_report(results: list[AgentTaskResult], step_cap: int = 25) -> dict:
    """Quality, trajectory and tool-use — with cost and latency beside quality."""
    check(all(r.steps <= step_cap for r in results), "a task breached the step cap")
    completion = sum(1 for r in results if r.completed) / len(results)
    looping = [r.task for r in results if r.steps > 15]
    costs = sorted(r.cost for r in results)
    lat = sorted(r.seconds for r in results)
    p95 = lambda xs: xs[math.ceil(0.95 * len(xs)) - 1]
    return {"completion": completion,
            "tool_error_rate": sum(r.tool_errors for r in results) / max(1, sum(r.steps for r in results)),
            "looping_tasks": looping,
            "mean_cost": statistics.fmean(costs), "p95_cost": p95(costs),
            "mean_latency_s": statistics.fmean(lat), "p95_latency_s": p95(lat)}


# ---------------------------------------------------------------------------
# Main: run every section and assert the expected outcomes
# ---------------------------------------------------------------------------
def main() -> int:
    print("== 1. command resolution + evidence ==")
    res = resolve_commands("pytest -q", "python", declared=True, on_path=True)
    print("  resolved:", res)
    check(res.source == "docs" and res.test == "pytest -q", "docs command must win")
    check(resolve_commands(None, "cobol", True, True).source == "none", "unknown stack is none, not a guess")
    check(resolve_commands("pytest -q", "python", False, True).source == "none",
          "an undeclared command resolves to none")
    line = evidence_line("pass", "python -m pytest", 0, "12 passed in 0.8s")
    print(" ", line)
    check(is_real_pass(0, 12) and not is_real_pass(0, 0), "exit 0 with zero tests is skipped, not pass")
    check(evidence_line("fail", "go test ./...", 1, failing_test="TestRender",
                        error_line="nil pointer") .startswith("fail:"), "fail line shape")
    try:
        evidence_line("pass", "python -m pytest", 0, "")
        raise SystemExit("pass without a summary line must be refused")
    except AssertionError as e:
        print("  pass without a summary line correctly refused:", e)

    print("== 2. live verification ==")
    live = LiveVerification("upload dialog")
    c1 = live.add("Save is disabled while the mutation is in flight")
    c2 = live.add("Escape closes the dialog and returns focus to the trigger")
    live.drive(c1, "screenshot dialog-save-disabled.png")
    live.drive(c2, "FAIL")
    print(" ", live.report())
    check(live.report() == {"target": "upload dialog", "verified": 1, "failed": 1,
                            "unverified": 0, "skipped": 0, "total": 2}, "claim table counts")
    c3 = live.add("a claim that cannot be driven here")
    live.drive(c3, None)
    check(c3.verdict == "unverified", "undrivable claim is unverified, never invented")
    try:
        live.drive(c3, None); live.drive(c3, None)
        raise SystemExit("third attempt must hit the ceiling")
    except ValueError as e:
        print("  attempt ceiling correctly enforced:", e)

    print("== 3. symbol fact-checker ==")
    registry = SymbolRegistry({"fs.readFileSync": "node fs docs, signature (path, encoding)",
                               "statistics.fmean": "python 3.12 stdlib"})
    print("  fs.readFileSync ->", registry.use("fs.readFileSync"))
    try:
        registry.use("fs.readFileLines")
        raise SystemExit("invented symbol must be refused")
    except ValueError as e:
        print("  invented symbol correctly refused:", e)
    check(registry.check("fs.readFileLines")[0] == "unverified", "unverified is written, not asserted")

    print("== 4. claims ledger ==")
    ledger = ClaimsLedger()
    ledger.add(Claim("conversions rose 73%", "statistical", "73", "2026-01-15"))
    ledger.add(Claim("conversions rose 61%", "statistical", "73", "2026-01-15"))
    ledger.add(Claim("we are the #1 rated tool", "ranking"))
    ledger.add(Claim("ISO 27001 certified", "award", "ISO 27001", "2024-06-01"))
    for claim in ledger.claims:
        ledger.verify(claim)
    print("  verdicts:", [(c.text, c.verdict) for c in ledger.claims])
    print("  verification score:", ledger.score())
    check(ledger.score() == 0.5, "2 of 4 claims verified/partially")
    check([c.verdict for c in ledger.claims] == ["verified", "contradicted", "unverified", "partially"],
          "four verdicts, one of each")
    check(ledger.stale(ledger.claims[3], "2026-12-02"), "evidence older than 12 months is stale")

    print("== 5. anchored judge + calibration ==")
    grounded = AnchoredCriterion("groundedness", {0: "fabricates", 1: "answers but no source",
                                                  2: "cites a real source and answers"})
    verdict = grounded.judge(2, "the answer quotes the LICENSE file, line 1")
    print(" ", verdict)
    check(verdict["verdict"] == "pass", "anchored level 2 passes")
    try:
        grounded.judge(5, "looks great")
        raise SystemExit("an unanchored level must be refused")
    except AssertionError as e:
        print("  unanchored level correctly refused:", e)
    human = [1, 1, 0, 1, 0, 0, 1, 0, 1, 1]
    judge = [1, 0, 0, 1, 0, 1, 1, 0, 1, 1]
    kappa = cohens_kappa(human, judge)
    tpr, tnr = judge_tpr_tnr(human, judge)
    print(f"  kappa = {kappa:.4f}, TPR = {tpr:.2f}, TNR = {tnr:.2f}")
    check(abs(kappa - 0.5833) < 0.001, "kappa on the ten-label sample")
    check(abs(tpr - 0.8333) < 0.001 and abs(tnr - 0.75) < 0.001, "TPR/TNR separately")
    check(pairwise_winner(4.0, 3.0, swap=False) == "A" and pairwise_winner(4.0, 3.0, swap=True) == "A",
          "the swap changes the presentation, never the winner")

    print("== 6. golden set ==")
    ok, why = golden_set_ok({"happy": 40, "edge": 30, "adversarial": 20, "regression": 10}, binary=True)
    print(" ", why)
    check(ok, "100-case set meets the 40/30/20/10 mix and the minimum 50")
    ok_small, why_small = golden_set_ok({"happy": 20, "edge": 10}, binary=False)
    print("  small scored set:", why_small)
    check(not ok_small, "30 cases cannot ground a scored rubric")
    check(delta_is_noise(0.015) and not delta_is_noise(0.03), "delta < 0.02 is noise")

    print("== 7. eval ladder + pass@k / pass^k + regression gate ==")
    tier = audit_tier("a gate that stopped gating is caught", "defects it has no fixture for",
                      True, "pass^k", "mutate the gate to always pass and watch it stay green")
    print(" ", tier)
    check(tier["is_gate"], "a tier that can go red is a gate")
    try:
        audit_tier("catches X", "", True, "pass rate", "break the code")
        raise SystemExit("a tier with no blind spot must be refused")
    except AssertionError as e:
        print("  tier without a blind spot correctly refused:", e)
    trials = [[True, False, True, False, True], [True, True, True, True, True],
              [False, False, True, False, False], [False, False, False, False, False]]
    print(f"  pass@3 = {pass_at_k(trials, 3):.2f}, pass^3 = {pass_pow_k(trials, 3):.2f}")
    check(pass_at_k(trials, 3) == 0.75 and pass_pow_k(trials, 3) == 0.25,
          "pass@k is luck, pass^k is reliability")
    check(regression_gate(0.80, 0.79) == 3 and regression_gate(0.80, 0.82) == 0,
          "regression exits 3, improvement exits 0")

    print("== 8. gold-standard rubric loop ==")
    dims = [score_dimension("Accurate", True, None, hard_floor=True),
            score_dimension("Dynamic", True, [0.90, 0.92, 0.88]),
            score_dimension("Inclusive", False, None),
            score_dimension("Polished", True, [0.95, 0.93, 0.94])]
    print("  statuses:", [(d.name, d.status) for d in dims])
    check([d.status for d in dims] == ["pass", "pass", "fail", "pass"], "anchor-red dimension fails")
    check(score_dimension("Accurate", False, None, hard_floor=True).status == "unverified",
          "the hard floor fails closed to unverified, never to pass")
    check(score_dimension("Dynamic", True, [0.95, 0.60, 0.93]).judged_score == 0.93,
          "judged dimensions use the N=3 median")
    zero_diff = [{"scores": [DimensionScore("Accurate", "pass", True),
                             DimensionScore("Dynamic", "pass", True)],
                  "improved": False, "content_diff_count": 0}]
    check(terminate(zero_diff) == "PASS", "an input already at the bar exits at iteration 1 untouched")
    plateau = [{"scores": dims, "improved": False}, {"scores": dims, "improved": False}]
    check(terminate(plateau) == "plateau", "two no-improvement iterations stop the loop")
    cap = [{"scores": dims, "improved": True}] * 6
    check(terminate(cap) == "cap", "six iterations is the cap")
    prev = [DimensionScore("Accurate", "pass", True), DimensionScore("Polished", "fail", True)]
    better = [DimensionScore("Accurate", "pass", True), DimensionScore("Polished", "pass", True)]
    worse = [DimensionScore("Accurate", "fail", True), DimensionScore("Polished", "pass", True)]
    check(accept_revision(prev, better, "Polished"), "ratchet accepts a clean improvement")
    check(not accept_revision(prev, worse, "Polished"), "ratchet rejects a trade that breaks Accurate")
    check(node_budget_exceeded({"node-7": 2}, "node-7"), "a node revised twice is frozen")

    print("== 9. static QA gate + composite score ==")
    checks = [StaticCheck("frontmatter has name + description", "FAIL", True),
              StaticCheck("description/verb polarity", "FAIL", False),
              StaticCheck("line caps", "FAIL", True),
              StaticCheck("gotchas surface present", "WARN", False)]
    passed, fails, warns = static_gate(checks)
    print("  gate passed:", passed, "| FAIL:", fails, "| WARN:", warns)
    check(not passed and fails == ["description/verb polarity"], "one FAIL blocks the gate")
    check(validate_eval_case({"id": "c1", "prompt": "p", "expected_output": "x"}),
          "a gradable case is an eval")
    check(not validate_eval_case({"id": "c2", "prompt": "p"}),
          "a case with no grading criterion is not an eval")
    dims_scores = {"triggering_accuracy": 0.80, "orchestration_fitness": 0.70,
                   "output_quality": 0.90, "code_template_quality": None}
    weights = {"triggering_accuracy": 0.25, "orchestration_fitness": 0.20,
               "output_quality": 0.15, "code_template_quality": 0.02}
    score = composite_score(dims_scores, weights, anti_patterns=2)
    print(f"  composite = {score:.1f} ({letter_grade(score)}) with 2 anti-patterns")
    check(abs(score - 71.25) < 0.01, "weighted, renormalised, penalty 0.9")
    check(composite_score({"a": 0.5}, {"a": 1.0}, 12) == 25.0, "anti-pattern penalty floors at 50%")

    print("== 10. cold-repo grade + agent harness ==")
    grade_dims = [GradeDimension("requirement traceability", "ok", "git history links 41/50 commits"),
                  GradeDimension("size / maintainability", "gap", "3 files over the size cap"),
                  GradeDimension("change reconciliation", "n/a", "Shipwright-only dimension"),
                  GradeDimension("security", "n/a", "no code-scanning SARIF without network")]
    grade, gscore, na = cold_grade(grade_dims)
    print(f"  grade {grade} ({gscore:.2f}), n/a dimensions: {na}")
    check((grade, gscore, na) == ("F", 0.5, 2), "n/a excluded: 1 ok of 2 measured is 0.50")
    tasks = [AgentTaskResult("book a flight", True, 8, 0, 0.42, 12.0),
             AgentTaskResult("refund a ticket", True, 14, 1, 0.61, 31.0),
             AgentTaskResult("cancel a booking", False, 22, 3, 1.05, 58.0),
             AgentTaskResult("change a seat", True, 6, 0, 0.30, 9.0)]
    rep = agent_report(tasks)
    print(" ", rep)
    check(abs(rep["completion"] - 0.75) < 1e-9, "3 of 4 tasks completed")
    check(rep["looping_tasks"] == ["cancel a booking"], "a 22-step task is a latent failure")
    check(abs(rep["p95_latency_s"] - 58.0) < 1e-9, "p95 latency, not just the mean")

    print("== 11. figure ==")
    write_figure()
    print("  figure written:", FIGURE)
    print("checks passed")
    return 0


def write_figure() -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2))

    # Left: per-dimension rubric scores; Accurate is a hard floor, not a number.
    dims = ["Accurate\n(hard floor)", "Dynamic", "Inclusive", "Polished"]
    judged = [None, 0.90, None, 0.94]
    bars = ax1.bar([0, 1, 2, 3], [1.0, 0.90, 0.0, 0.94],
                   color=["#2e7d32", "#4caf50", "#c62828", "#4caf50"])
    bars[2].set_color("#c62828")
    ax1.axhline(0.8, color="#c62828", linestyle="--", linewidth=1)
    ax1.text(3.35, 0.82, "bar 0.80", fontsize=8, color="#c62828")
    ax1.set_xticks([0, 1, 2, 3])
    ax1.set_xticklabels(dims, fontsize=8)
    ax1.set_ylim(0, 1.15)
    ax1.set_ylabel("judged median (N=3)")
    ax1.set_title("Gold-standard rubric: anchor-red Inclusive fails;\n"
                  "Accurate is a floor, never a judged number", fontsize=9)
    ax1.text(0, 1.05, "PASS", ha="center", fontsize=9, color="#2e7d32", weight="bold")

    # Right: pass@k stays high while pass^k falls — luck is not reliability.
    ks = [1, 2, 3, 4, 5]
    trials = [[True, False, True, False, True], [True, True, True, True, True],
              [False, False, True, False, False], [False, False, False, False, False]]
    ax2.plot(ks, [pass_at_k(trials, k) for k in ks], "o-", label="pass@k (capability)")
    ax2.plot(ks, [pass_pow_k(trials, k) for k in ks], "s-", label="pass^k (reliability)")
    ax2.set_xticks(ks)
    ax2.set_xlabel("k trials")
    ax2.set_ylabel("share of tasks")
    ax2.set_ylim(0, 1.05)
    ax2.set_title("pass@k vs pass^k on the same four tasks", fontsize=9)
    ax2.legend(fontsize=8)
    ax2.grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig(FIGURE, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    sys.exit(main())
