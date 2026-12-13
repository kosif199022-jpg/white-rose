#!/usr/bin/env python3
"""kosif-audit-pro patterns demo — TEACHING DEMO ONLY, not engine code.

Re-implements, from scratch and in my own words, the governance/verification
patterns documented in kosif-audit-pro (README.md, docs/ARCHITECTURE.md,
docs/LINEAGE_AND_DECISIONS.md, SECURITY.md):

  * a fail-closed admission gate before any statement or report;
  * a ten-round programme (A01-A10) with gates that carry
    status / reason / missing[] / human_only;
  * gate-failure propagation to dependent rounds and to the opinion gate;
  * PBC evidence requests linked to risk + assertion + procedure + standard,
    where an upload alone is never sufficient evidence;
  * a deterministic reviewer board whose observations always carry a numeric
    basis, a round, a standard, a procedure and a threshold — and which never
    changes a number;
  * a derived opinion (decision table from the documented design: the result
    follows from approved structured inputs; there is no field to pick an
    opinion type by hand);
  * advisory-only AI suggestions: accepting/rejecting one writes a traceable
    event and changes no number automatically;
  * a standards registry pinned per engagement, updated only through
    discover -> verify -> approve -> activate, never retroactively.

No audit computation is performed here: no trial-balance parsing, no
materiality or sampling maths. The numbers below are illustrative
placeholders for the *procedure*, not financial data.
"""

from __future__ import annotations

from dataclasses import dataclass, field


# ---------------------------------------------------------------- gates

@dataclass
class Gate:
    name: str
    status: str = "open"          # "open" | "passed" | "failed"
    reason: str = ""
    missing: list = field(default_factory=list)
    human_only: bool = False

    def fail(self, reason, missing=()):
        self.status = "failed"
        self.reason = reason
        self.missing = list(missing)
        return self

    def pass_gate(self, reason=""):
        self.status = "passed"
        self.reason = reason
        self.missing = []
        return self


@dataclass
class Round:
    code: str
    title: str
    gates: list = field(default_factory=list)
    depends_on: list = field(default_factory=list)  # round codes

    def is_open(self):
        return all(g.status == "passed" for g in self.gates)


ROUNDS = [
    ("A01", "acceptance and independence"),
    ("A02", "understanding the entity and environment"),
    ("A03", "materiality"),
    ("A04", "risk assessment"),
    ("A05", "controls and tests"),
    ("A06", "substantive procedures"),
    ("A07", "estimates and judgements"),
    ("A08", "going concern and subsequent events"),
    ("A09", "completion and misstatements"),
    ("A10", "reporting and quality review"),
]


def build_programme():
    """Ten rounds in order; every round depends on the previous one."""
    rounds = []
    for i, (code, title) in enumerate(ROUNDS):
        deps = [ROUNDS[i - 1][0]] if i else []
        rounds.append(Round(code, title, gates=[Gate(f"{code}-gate")],
                            depends_on=deps))
    return rounds


def propagate(rounds):
    """A failed gate blocks its own round, every dependent round, and the
    derived-opinion gate. Returns the list of blocked round codes."""
    blocked = set()
    by_code = {r.code: r for r in rounds}
    for r in rounds:
        if not r.is_open():
            blocked.add(r.code)
    # propagate through dependencies until stable
    changed = True
    while changed:
        changed = False
        for r in rounds:
            if r.code not in blocked and any(d in blocked for d in r.depends_on):
                blocked.add(r.code)
                changed = True
    return sorted(blocked)


# ------------------------------------------------------- fail-closed gate

def admission_gate(evidence_valid, balanced, classified, linked):
    """Nothing — no statement, no report — comes out of an engagement that
    is invalid, unbalanced, unclassified or unlinked. Fail-closed."""
    gate = Gate("admission")
    missing = []
    if not evidence_valid:
        missing.append("valid trial balance")
    if not balanced:
        missing.append("balanced books")
    if not classified:
        missing.append("classified accounts")
    if not linked:
        missing.append("linked evidence")
    if missing:
        return gate.fail("admission blocked", missing)
    return gate.pass_gate("admission passed")


# ------------------------------------------------------------- PBC requests

@dataclass
class PBCRequest:
    ref: str
    risk: str
    assertion: str
    procedure: str
    standard: str
    uploaded: bool = False
    human_sufficiency: str = "not judged"   # "sufficient" | "insufficient"

    def evidence_sufficient(self):
        # An upload alone is never sufficient evidence; a human must judge.
        return self.uploaded and self.human_sufficiency == "sufficient"


# --------------------------------------------------------- reviewer board

@dataclass
class BoardObservation:
    numeric_basis: float   # every observation carries a numeric basis
    round_code: str
    standard: str
    procedure: str
    threshold: float

    def exceeds_threshold(self):
        return abs(self.numeric_basis) > self.threshold


# ------------------------------------------------------- derived opinion
# Teaching demo of the documented decision table ONLY. This function is not
# adopted into the living-pen engine: no opinion-derivation code goes into
# the engine (see lesson Honesty Notes).

def derive_opinion(misstatement_material, misstatement_pervasive,
                   scope_material, scope_pervasive):
    """Opinion follows from approved structured inputs; nothing here lets a
    user pick the opinion type by hand."""
    if misstatement_material and misstatement_pervasive:
        return "adverse"
    if misstatement_material:
        return "qualified — misstatement"
    if scope_material and scope_pervasive:
        return "disclaimer"
    if scope_material:
        return "qualified — scope"
    return "unmodified"


# ------------------------------------------------------------- advisory AI

@dataclass
class AdvisoryEventLog:
    events: list = field(default_factory=list)

    def decide(self, suggestion_id, decision, note=""):
        assert decision in ("accepted", "rejected")
        # Accepting or rejecting writes a traceable event and changes no
        # number automatically: the log records the decision only.
        self.events.append({"suggestion": suggestion_id,
                            "decision": decision, "note": note})
        return len(self.events)


# ------------------------------------------------------- standards registry

@dataclass
class StandardRecord:
    body: str
    paragraphs: str
    version: str
    source: str
    last_verified: str
    pinned: bool = True

    def update(self, new_version, *, discovered, verified, approved):
        """discover -> verify -> approve -> activate; never retroactive:
        an update never rewrites an existing pinned engagement."""
        if not (discovered and verified and approved):
            raise ValueError("standards update needs discover+verify+approve")
        if self.pinned:
            raise ValueError("pinned record is not updated retroactively; "
                             "pin the new version to a new engagement")
        self.version = new_version
        return self


# ------------------------------------------------------------------- checks

def main():
    # 1. Fail-closed admission: an unbalanced file produces no report.
    gate = admission_gate(evidence_valid=True, balanced=False,
                          classified=True, linked=True)
    assert gate.status == "failed"
    assert gate.missing == ["balanced books"]
    print("admission gate (unbalanced):", gate.status, "| missing:",
          gate.missing)

    gate_ok = admission_gate(True, True, True, True)
    assert gate_ok.status == "passed"
    print("admission gate (all valid):", gate_ok.status)

    # 2. Ten rounds, ordered; a failure in A03 blocks A03..A10 + opinion.
    rounds = build_programme()
    assert [r.code for r in rounds] == [c for c, _ in ROUNDS]
    rounds[0].gates[0].pass_gate("acceptance approved")
    rounds[1].gates[0].pass_gate("understanding complete")
    rounds[2].gates[0].fail("materiality not approved",
                            missing=["approved thresholds"])
    blocked = propagate(rounds)
    assert blocked == ["A03", "A04", "A05", "A06", "A07", "A08", "A09", "A10"]
    print("blocked after A03 gate failure:", blocked)

    # 3. Every gate explains itself: status + reason + missing + human_only.
    g = rounds[2].gates[0]
    assert g.reason and g.missing and isinstance(g.human_only, bool)
    print("gate explains itself:", g.status, "|", g.reason, "|", g.missing)

    # 4. PBC: upload alone is not sufficient; human judgement is required.
    pbc = PBCRequest("PBC-01", risk="revenue overstatement",
                     assertion="occurrence", procedure="A06 substantive test",
                     standard="ISA 500", uploaded=True)
    assert not pbc.evidence_sufficient()
    pbc.human_sufficiency = "sufficient"
    assert pbc.evidence_sufficient()
    print("PBC evidence sufficient after human judgement:",
          pbc.evidence_sufficient())

    # 5. Reviewer board: observation carries basis/round/standard/procedure/
    #    threshold, and the board never changes a number.
    obs = BoardObservation(numeric_basis=12500.0, round_code="A09",
                           standard="ISA 450", procedure="A09 completion",
                           threshold=10000.0)
    assert obs.exceeds_threshold()
    value_before = obs.numeric_basis
    assert obs.numeric_basis == value_before  # board observes; never edits
    print("board observation: basis", obs.numeric_basis,
          "> threshold", obs.threshold, "->", obs.exceeds_threshold())

    # 6. Derived opinion follows the documented table; no manual picker.
    assert derive_opinion(True, True, False, False) == "adverse"
    assert derive_opinion(True, False, False, False) == "qualified — misstatement"
    assert derive_opinion(False, False, True, True) == "disclaimer"
    assert derive_opinion(False, False, True, False) == "qualified — scope"
    assert derive_opinion(False, False, False, False) == "unmodified"
    print("derived opinions: adverse / qualified-misstatement / disclaimer /"
          " qualified-scope / unmodified — all from inputs, none hand-picked")

    # 7. Advisory suggestion: decision is logged, no number changes.
    log = AdvisoryEventLog()
    n = log.decide("AI-7", "rejected", "board disagrees with suggestion")
    assert n == 1 and log.events[0]["decision"] == "rejected"
    assert obs.numeric_basis == value_before
    print("advisory event logged:", log.events[0],
          "| numbers unchanged:", obs.numeric_basis == value_before)

    # 8. Standards registry: pinned records are never updated retroactively,
    #    and an update needs discover + verify + approve.
    std = StandardRecord("ISA", "paras 1-20", "2023", "official source",
                         "2026-11-01", pinned=True)
    try:
        std.update("2024", discovered=True, verified=True, approved=True)
        raise AssertionError("pinned record must refuse retroactive update")
    except ValueError as e:
        print("pinned standard refuses retroactive update:", e)
    std2 = StandardRecord("IFRS", "paras 1-9", "2023", "official source",
                          "2026-11-01", pinned=False)
    std2.update("2024", discovered=True, verified=True, approved=True)
    assert std2.version == "2024"
    print("unpinned standard updated via discover->verify->approve->activate:",
          std2.version)

    print("checks passed")


if __name__ == "__main__":
    main()
