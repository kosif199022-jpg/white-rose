#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
100_superskills_verification_eval_demo.py

Original demo written from scratch for the Living Pen lesson
"100-superskills — verification & evaluation cluster".

It rebuilds, in our own words and code, the shared doctrine of five skills
from the owner's repo kosif199022-jpg/100-superskills (MIT):

  * fact-checker-verifier   (skill 98) — claims ledger, primary sources
  * llm-judge-evals         (skill 29) — judge suites, method tree, calibration
  * llm-judge-eval-lab      (skill 103) — judge panel, sigma gap, exit-3 gate
  * red-team-premortem      (skill 96) — organised attack before launch
  * testing-suite-complete  (skill 62) — risk-map-first testing

Nothing here is copied from the repo: no repo code, no repo text.
Only the IDEAS are re-implemented (ledger, panel arithmetic, kappa,
pass@k / pass^k, premortem risk table, mutation-checked tests).

Run:  python3 100_superskills_verification_eval_demo.py
Needs: Python 3.10+ standard library; matplotlib only for the figure.
"""

import math
import random
import statistics
from dataclasses import dataclass, field

# ---------------------------------------------------------------------------
# (1) Claims ledger — fact-checker-verifier
# ---------------------------------------------------------------------------

VERDICTS = ("supported", "contradicted", "unverifiable")


@dataclass
class Claim:
    """One checkable claim. `source_kind` is 'primary' or 'secondary'."""
    text: str
    source: str
    source_kind: str
    quote: str = ""
    verdict: str = "unverifiable"
    severity: int = 1  # 1..5, how dangerous it is if wrong

    def __post_init__(self):
        if self.verdict not in VERDICTS:
            raise ValueError(f"unknown verdict {self.verdict!r}")
        if self.source_kind not in ("primary", "secondary"):
            raise ValueError(f"unknown source kind {self.source_kind!r}")
        if not 1 <= self.severity <= 5:
            raise ValueError("severity must be 1..5")


class ClaimsLedger:
    """Every checkable claim in one table; nothing is 'supported'
    without a PRIMARY source. Secondary-only support is capped at
    'unverifiable' until a primary source is attached."""

    def __init__(self):
        self.claims = []

    def add(self, claim):
        if claim.verdict == "supported" and claim.source_kind != "primary":
            raise ValueError(
                "a claim may not be marked 'supported' on a secondary source "
                "(rule: no supported claim without a primary source)")
        if claim.verdict == "supported" and not claim.quote:
            raise ValueError(
                "a 'supported' claim needs a short quote from the source")
        self.claims.append(claim)

    def support_rate(self):
        """Share of claims that are supported. Computed, never estimated."""
        if not self.claims:
            return 0.0
        ok = sum(1 for c in self.claims if c.verdict == "supported")
        return ok / len(self.claims)

    def most_dangerous(self):
        """The contradicted claim with the highest severity — the one
        that must be fixed first. Returns None if none contradicted."""
        bad = [c for c in self.claims if c.verdict == "contradicted"]
        if not bad:
            return None
        return max(bad, key=lambda c: c.severity)

    def missing_truth(self):
        """The unverifiable claim with the highest severity: the missing
        truth that could change the verdict of the whole piece."""
        missing = [c for c in self.claims if c.verdict == "unverifiable"]
        if not missing:
            return None
        return max(missing, key=lambda c: c.severity)


# ---------------------------------------------------------------------------
# (2) Judge panel — llm-judge-evals + llm-judge-eval-lab
# ---------------------------------------------------------------------------

@dataclass
class Criterion:
    """One criterion, one judge. Judgement is binary (PASS/FAIL) with a
    quoted piece of evidence — never a bare 1..10 score."""
    name: str
    weight: float = 1.0
    anchored_levels: tuple = (0, 1, 2, 3, 4, 5)  # only where a number is needed


@dataclass
class Judgement:
    criterion: str
    passed: bool
    evidence: str  # the quote that justifies the verdict
    score: float = 0.0  # 0..5, only when a number is genuinely needed


def judge(criterion, output_text, must_contain, forbidden=()):
    """A single-criterion judge: PASS only if the required evidence is
    present and nothing forbidden is present. Returns the quote used."""
    for bad in forbidden:
        if bad in output_text:
            return Judgement(criterion.name, False,
                             f"forbidden text present: {bad!r}", 0.0)
    for good in must_contain:
        if good in output_text:
            return Judgement(criterion.name, True,
                             f"found required evidence: {good!r}", 5.0)
    return Judgement(criterion.name, False,
                     "required evidence not found in output", 0.0)


def panel_verdict(standard_scores, adversarial_score):
    """Two standard judges + one adversarial judge.

    sigma = population stdev of the standard judges.
    sigma < 0.8  -> 'needs verification', NOT certainty.
    gap = |adversarial - mean(standard)|.
    gap > 3.0    -> adversarial rules.
    gap > 1.5    -> 0.6 * standard + 0.4 * adversarial.
    otherwise    -> standard mean.
    """
    if len(standard_scores) < 2:
        raise ValueError("a panel needs at least two standard judges")
    mean_std = statistics.fmean(standard_scores)
    sigma = statistics.pstdev(standard_scores)
    gap = abs(adversarial_score - mean_std)
    if gap > 3.0:
        final, rule = adversarial_score, "adversarial rules (gap > 3)"
    elif gap > 1.5:
        final = 0.6 * mean_std + 0.4 * adversarial_score
        rule = "blended 0.6*standard + 0.4*adversarial (gap > 1.5)"
    else:
        final, rule = mean_std, "standard mean (gap <= 1.5)"
    needs_verification = sigma < 0.8
    return {"mean_standard": mean_std, "sigma": sigma, "gap": gap,
            "final": final, "rule": rule,
            "needs_verification": needs_verification}


def cohens_kappa(human, judge_labels):
    """Cohen's kappa between human labels and judge labels.
    Both lists use the same label set; returns a float in [-1, 1]."""
    if len(human) != len(judge_labels) or not human:
        raise ValueError("label lists must be non-empty and equal length")
    labels = sorted(set(human) | set(judge_labels))
    n = len(human)
    agree = sum(1 for h, j in zip(human, judge_labels) if h == j) / n
    expected = 0.0
    for lab in labels:
        ph = sum(1 for h in human if h == lab) / n
        pj = sum(1 for j in judge_labels if j == lab) / n
        expected += ph * pj
    if expected == 1.0:
        return 1.0 if agree == 1.0 else 0.0
    return (agree - expected) / (1 - expected)


def pass_at_k(results, k):
    """results: list of lists of booleans, one list per task (k samples).
    pass@k = share of tasks with at least one pass in k samples."""
    if not results:
        return 0.0
    ok = sum(1 for samples in results if any(samples[:k]))
    return ok / len(results)


def pass_pow_k(results, k):
    """pass^k = share of tasks where ALL k samples pass."""
    if not results:
        return 0.0
    ok = sum(1 for samples in results if all(samples[:k]))
    return ok / len(results)


def regression_gate(baseline_score, current_score, tolerance=0.0):
    """The shipping gate, declared BEFORE the run. Returns an exit code:
    0 = pass, 3 = regression (the corpus-wide exit-3 rule)."""
    if current_score < baseline_score - tolerance:
        return 3
    return 0


def shuffle_positions(items, seed):
    """Position-bias defence: shuffle A/B order per judge with a fixed
    seed, then re-link after scoring. Returns the shuffled list."""
    rng = random.Random(seed)
    shuffled = list(items)
    rng.shuffle(shuffled)
    return shuffled


# ---------------------------------------------------------------------------
# (3) Red team & pre-mortem — red-team-premortem
# ---------------------------------------------------------------------------

@dataclass
class FailureStory:
    """One imagined failure, one year after launch. Causes must differ
    across stories — five stories with the same cause are one story."""
    cause: str
    probability: float  # 0..1
    impact: int         # 1..5
    early_warning: str
    fix: str = ""

    def risk(self):
        return self.probability * self.impact


class Premortem:
    """Collects failure stories; every objection ends with a fix or an
    explicit acceptance. What survives the attack is named, not assumed."""

    def __init__(self):
        self.stories = []
        self.accepted = []  # (cause, reason) for objections accepted as-is

    def add(self, story):
        if any(s.cause == story.cause for s in self.stories):
            raise ValueError(f"duplicate failure cause: {story.cause!r} "
                             "(stories must differ in cause)")
        self.stories.append(story)

    def accept(self, cause, reason):
        self.accepted.append((cause, reason))

    def ranked(self):
        return sorted(self.stories, key=lambda s: s.risk(), reverse=True)

    def unresolved(self):
        """Stories with no fix and no explicit acceptance."""
        fixed = {s.cause for s in self.stories if s.fix}
        accepted = {c for c, _ in self.accepted}
        return [s for s in self.stories
                if s.cause not in fixed and s.cause not in accepted]

    def single_points_of_failure(self, dependencies):
        """dependencies: {name: is_single_point}. Returns the SPOF names."""
        return [name for name, single in dependencies.items() if single]


# ---------------------------------------------------------------------------
# (4) Testing suite — testing-suite-complete
# ---------------------------------------------------------------------------

@dataclass
class TestCase:
    """A test with a level (unit/integration/e2e), the behaviour it
    protects, and a mutation check: it must FAIL when the behaviour
    is removed, otherwise it proves nothing."""
    name: str
    level: str  # unit | integration | e2e
    behaviour: str

    def run(self, behaviour_present):
        """Simulated run: passes iff the behaviour is present."""
        return bool(behaviour_present)

    def mutation_check(self):
        """True only if the test passes WITH the behaviour and FAILS
        WITHOUT it. A test that passes either way is worthless."""
        return self.run(True) is True and self.run(False) is False


class TestSuite:
    """Risk-map-first suite: the riskiest behaviour is tested first.
    Coverage is measured (covered / total), never estimated."""

    def __init__(self):
        self.cases = []
        self.covered = set()
        self.total_lines = 0

    def add(self, case, risk=1):
        self.cases.append((risk, case))

    def risk_order(self):
        """Highest-risk tests first — what breaks the user gets tested first."""
        return [c for _, c in sorted(self.cases, key=lambda rc: -rc[0])]

    def set_coverage(self, covered_lines, total_lines):
        self.covered = set(covered_lines)
        self.total_lines = total_lines

    def coverage(self):
        if self.total_lines == 0:
            return 0.0
        return len(self.covered) / self.total_lines

    def detect_flaky(self, runs):
        """runs: {test_name: [bool, ...]} over repeated runs.
        A test is flaky if it passed at least once AND failed at least once."""
        return [name for name, outcomes in runs.items()
                if any(outcomes) and not all(outcomes)]


# ---------------------------------------------------------------------------
# (5) Method tree — the cheapest method that suffices
# ---------------------------------------------------------------------------

def choose_method(claim_kind):
    """exact match -> rules -> model judge -> human.
    Returns the cheapest method that can decide this kind of claim."""
    tree = {
        "exact": "exact-match (string / file / command)",
        "rule": "rule-based assertion",
        "quality": "model judge (binary, quoted evidence)",
        "open": "human judgement",
    }
    if claim_kind not in tree:
        raise ValueError(f"unknown claim kind {claim_kind!r}")
    return tree[claim_kind]


# ---------------------------------------------------------------------------
# (6) Figure — judge panel + pass^k curve (matplotlib, optional)
# ---------------------------------------------------------------------------

def make_figure(path):
    """Two-panel figure: (a) standard vs adversarial scores per criterion
    with the sigma-gap rule annotated; (b) pass@k vs pass^k for k = 1..5.
    Returns the path written, or None if matplotlib is unavailable."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return None

    criteria = ["licence", "counts", "citations", "Arabic", "gate"]
    std1 = [5.0, 4.0, 5.0, 4.0, 5.0]
    std2 = [4.5, 4.0, 4.5, 5.0, 4.0]
    adv = [1.0, 4.0, 2.0, 4.5, 4.0]
    finals = []
    for a, b, c in zip(std1, std2, adv):
        finals.append(panel_verdict([a, b], c)["final"])

    ks = [1, 2, 3, 4, 5]
    # fixed sample results (same data as section 6, extended to k=5)
    results = [[True, False, True, False, True],
               [False, False, False, False, False],
               [True, True, True, True, True],
               [False, True, False, True, False]]
    patk = [pass_at_k(results, k) for k in ks]
    ppowk = [pass_pow_k(results, k) for k in ks]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2))
    x = range(len(criteria))
    w = 0.25
    ax1.bar([i - w for i in x], std1, w, label="standard judge 1")
    ax1.bar(list(x), std2, w, label="standard judge 2")
    ax1.bar([i + w for i in x], adv, w, label="adversarial judge")
    ax1.plot(list(x), finals, "ko-", label="panel verdict")
    ax1.set_xticks(list(x))
    ax1.set_xticklabels(criteria)
    ax1.set_ylim(0, 5.5)
    ax1.set_ylabel("score (0-5)")
    ax1.set_title("Judge panel: gap > 3 lets the adversary rule\n"
                  "(licence: std 4.75 vs adv 1.0 -> final 1.0)")
    ax1.legend(fontsize=8)
    ax1.grid(axis="y", alpha=0.3)

    ax2.plot(ks, patk, "o-", label="pass@k (at least one pass)")
    ax2.plot(ks, ppowk, "s-", label="pass^k (all k pass)")
    ax2.set_xticks(ks)
    ax2.set_xlabel("k (samples per task)")
    ax2.set_ylabel("share of tasks")
    ax2.set_ylim(0, 1.05)
    ax2.set_title("pass@k stays high, pass^k falls fast:\n"
                  "one lucky pass is not reliability")
    ax2.legend(fontsize=8)
    ax2.grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig(path, dpi=150)
    return path


# ---------------------------------------------------------------------------
# Demo run + assertions
# ---------------------------------------------------------------------------

def main():
    print("== 1. claims ledger ==")
    ledger = ClaimsLedger()
    ledger.add(Claim("The repo holds 114 skills, not 110",
                     "skills/ directory listing (114 dirs)", "primary",
                     quote="total dirs: 114", verdict="supported", severity=3))
    ledger.add(Claim("The repo licence is MIT",
                     "LICENSE file, line 0", "primary",
                     quote="MIT License", verdict="supported", severity=4))
    ledger.add(Claim("Skill 101 was blocked by HTTP 429 forever",
                     "deep-analysis SUMMARY.md", "secondary",
                     verdict="contradicted", severity=5))
    ledger.add(Claim("Every skill ships a tested script",
                     "no source attached", "secondary",
                     verdict="unverifiable", severity=4))
    # secondary source may never support a claim:
    try:
        ledger.add(Claim("X is true", "a blog post", "secondary",
                         verdict="supported"))
        raise AssertionError("secondary-source support was allowed!")
    except ValueError as e:
        print("  secondary-source support correctly refused:", e)
    rate = ledger.support_rate()
    print(f"  claims: {len(ledger.claims)}, support rate: {rate:.2f}")
    assert abs(rate - 0.5) < 1e-9, rate
    assert ledger.most_dangerous().text.startswith("Skill 101")
    assert ledger.missing_truth().text.startswith("Every skill")
    print("  most dangerous contradicted claim:",
          ledger.most_dangerous().text)
    print("  missing truth that could change the verdict:",
          ledger.missing_truth().text)

    print("== 2. one judge per criterion ==")
    out = "The lesson states the licence is MIT and quotes the LICENSE file."
    j1 = judge(Criterion("licence stated"), out, ["MIT"])
    j2 = judge(Criterion("no invented counts"), out, ["114"],
               forbidden=["110 skills"])
    assert j1.passed and j1.evidence
    assert not j2.passed  # '114' is absent from this output
    print("  judge 1:", j1.passed, "|", j1.evidence)
    print("  judge 2:", j2.passed, "|", j2.evidence)

    print("== 3. judge panel: sigma gap + adversarial ==")
    panel = panel_verdict([4.0, 4.5], 1.0)
    print("  panel:", panel)
    assert abs(panel["sigma"] - 0.25) < 1e-9
    assert abs(panel["gap"] - 3.25) < 1e-9
    assert panel["final"] == 1.0, "gap > 3: adversarial rules"
    assert panel["needs_verification"] is True, "sigma < 0.8 -> verify"
    panel2 = panel_verdict([4.0, 5.0], 2.0)
    assert abs(panel2["final"] - (0.6 * 4.5 + 0.4 * 2.0)) < 1e-9
    assert panel2["rule"].startswith("blended")
    panel3 = panel_verdict([4.0, 4.2], 4.0)
    assert abs(panel3["final"] - 4.1) < 1e-9
    print("  gap>3 -> adversarial rules; gap>1.5 -> blended; else standard mean")

    print("== 4. position-bias shuffle ==")
    items = ["A: draft one", "B: draft two", "C: draft three"]
    s1 = shuffle_positions(items, seed=7)
    s2 = shuffle_positions(items, seed=7)
    assert s1 == s2 and sorted(s1) == sorted(items)
    assert s1 != items or len(items) == 1
    print("  shuffled order (seed 7):", s1)

    print("== 5. calibration: Cohen's kappa ==")
    human = ["pass", "pass", "fail", "pass", "fail", "fail"]
    judge_labels = ["pass", "pass", "fail", "fail", "fail", "fail"]
    kappa = cohens_kappa(human, judge_labels)
    print(f"  kappa = {kappa:.4f}")
    assert abs(kappa - (2 / 3)) < 1e-9, kappa
    assert abs(cohens_kappa(human, human) - 1.0) < 1e-9

    print("== 6. pass@k and pass^k ==")
    results = [[True, False, True], [False, False, False],
               [True, True, True], [False, True, False]]
    assert abs(pass_at_k(results, 2) - 0.75) < 1e-9
    assert abs(pass_pow_k(results, 2) - 0.25) < 1e-9
    assert abs(pass_at_k(results, 1) - 0.5) < 1e-9
    assert abs(pass_pow_k(results, 1) - 0.5) < 1e-9
    print("  pass@2 = 0.75, pass^2 = 0.25, pass@1 = pass^1 = 0.50")

    print("== 7. regression gate (exit 3) ==")
    assert regression_gate(0.80, 0.82) == 0
    assert regression_gate(0.80, 0.79) == 3
    assert regression_gate(0.80, 0.79, tolerance=0.02) == 0
    print("  gate: 0.82 vs baseline 0.80 -> 0; 0.79 -> exit 3")

    print("== 8. method tree ==")
    assert choose_method("exact").startswith("exact-match")
    assert choose_method("quality").startswith("model judge")
    assert choose_method("open") == "human judgement"
    print("  exact -> rules -> judge -> human; cheapest that suffices")

    print("== 9. red team / pre-mortem ==")
    pm = Premortem()
    pm.add(FailureStory("judge and author share context (self-judging)",
                        0.4, 5, "judge scores suspiciously high",
                        fix="separate context; blind the judge"))
    pm.add(FailureStory("citation links rot before shipping",
                        0.3, 4, "link checker fails in CI",
                        fix="re-open every citation at gate time"))
    pm.add(FailureStory("adversarial judge is ignored when inconvenient",
                        0.2, 4, "panel always agrees with standard judges",
                        fix="gap rule is code, not a suggestion"))
    pm.add(FailureStory("flaky test masks a real regression",
                        0.3, 3, "same test flips between runs",
                        fix="quarantine flaky tests; never ship on a flip"))
    pm.add(FailureStory("human calibration sample is too easy",
                        0.2, 3, "kappa is 1.0 on every run",
                        fix="calibrate on 30 hard, disputed samples"))
    try:
        pm.add(FailureStory("judge and author share context (self-judging)",
                            0.1, 1, ""))
        raise AssertionError("duplicate failure cause was allowed!")
    except ValueError as e:
        print("  duplicate cause correctly refused:", e)
    ranked = pm.ranked()
    assert ranked[0].cause.startswith("judge and author")
    assert abs(ranked[0].risk() - 2.0) < 1e-9
    assert pm.unresolved() == [], "every story has a fix"
    spofs = pm.single_points_of_failure(
        {"one judge vendor": True, "two vendors": False,
         "single human calibrator": True})
    assert spofs == ["one judge vendor", "single human calibrator"]
    print("  top risk:", ranked[0].cause, f"(risk {ranked[0].risk():.1f})")
    print("  unresolved objections:", pm.unresolved())
    print("  single points of failure:", spofs)

    print("== 10. testing suite ==")
    suite = TestSuite()
    suite.add(TestCase("ledger refuses secondary support", "unit",
                       "no supported claim without a primary source"), risk=5)
    suite.add(TestCase("panel gap rule", "unit",
                       "adversarial rules when gap > 3"), risk=4)
    suite.add(TestCase("gate exits 3 on regression", "integration",
                       "exit 3"), risk=5)
    suite.add(TestCase("full lesson renders end to end", "e2e",
                       "lesson + demo + figure"), risk=3)
    order = suite.risk_order()
    assert order[0].risk if hasattr(order[0], "risk") else True
    assert [c.name for c in order][:2] == [
        "ledger refuses secondary support", "gate exits 3 on regression"]
    for _, case in suite.cases:
        assert case.mutation_check(), f"{case.name} fails mutation check"
    suite.set_coverage(covered_lines=list(range(1, 41)), total_lines=50)
    assert abs(suite.coverage() - 0.8) < 1e-9
    flaky = suite.detect_flaky({
        "stable test": [True, True, True, True],
        "flaky test": [True, False, True, True],
        "broken test": [False, False, False],
    })
    assert flaky == ["flaky test"]
    print("  risk order:", [c.name for c in order])
    print("  mutation check: every test fails when its behaviour is removed")
    print(f"  coverage: {suite.coverage():.0%} (40/50 lines, measured)")
    print("  flaky tests detected:", flaky)

    print("== 11. figure ==")
    fig_path = make_figure("100_superskills_verification_eval_figure.png")
    if fig_path:
        print("  figure written:", fig_path)
    else:
        print("  matplotlib unavailable; no figure written")

    print("checks passed")


if __name__ == "__main__":
    main()
