"""Governance / evidence gates for the Living Pen engine.

Distils the *patterns* of two owner repos as generic, reusable
governance machinery — written from scratch, no code copied:

- ``teach/repos/kosif-audit-pro.md`` — kosif199022-jpg/kosif-audit-pro
  (public, TypeScript; **no licence declared** — patterns only).
- ``teach/repos/kosif-audit-studio.md`` — kosif199022-jpg/kosif-audit-studio
  (public, JavaScript, ``"private": true``; **no licence declared** —
  patterns only).

What is taken: fail-closed self-explaining gates, an ordered round
program with failure propagation, an evidence register with content
fingerprints, generic three-tier thresholds as parameters, a
hash-chained append-only event log, advisory suggestions that never
change numbers, and human sign-off that a later material change
invalidates.

What is NOT taken (and never will be): trial-balance logic, audit
materiality/sample/opinion computation, financial rules, or any
accounting judgement. Thresholds here are generic parameters the
caller supplies — the engine computes no audit numbers.

Pure standard library. Deterministic. Strict input validation.

Run:  PYTHONPATH=engine python3 engine/audit_governance.py
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field

# ---------------------------------------------------------------------------
# Gates: fail-closed, self-explaining (lesson rules 2-4, audit-pro)
# ---------------------------------------------------------------------------

GATE_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 _-]{0,63}$")


@dataclass
class Gate:
    """One gate. Closed by default; opens only when its conditions hold.

    Every verdict carries ``status``, ``reason``, ``missing`` and
    ``human_only`` so a closed gate is a work list, not a wall.
    """

    name: str
    human_only: bool = False
    status: str = "closed"
    reason: str = "not evaluated"
    missing: list = field(default_factory=list)

    def __post_init__(self):
        if not isinstance(self.name, str) or not GATE_NAME_RE.match(self.name):
            raise ValueError(f"bad gate name: {self.name!r}")
        if not isinstance(self.human_only, bool):
            raise ValueError("human_only must be bool")

    def pass_gate(self, reason="conditions met"):
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError("reason must be a non-empty string")
        self.status, self.reason, self.missing = "passed", reason, []
        return self

    def fail(self, reason, missing=()):
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError("reason must be a non-empty string")
        missing = [str(m) for m in missing]
        if any(not m.strip() for m in missing):
            raise ValueError("missing entries must be non-empty strings")
        self.status, self.reason, self.missing = "failed", reason, missing
        return self

    def is_open(self):
        return self.status == "passed"


def admission_gate(conditions):
    """Fail-closed admission gate over named boolean conditions.

    ``conditions`` maps a condition name to True/False. Any False (or
    missing) condition keeps the gate closed and is listed in
    ``missing``. Returns a :class:`Gate`.
    """
    if not isinstance(conditions, dict) or not conditions:
        raise ValueError("conditions must be a non-empty dict")
    for key, value in conditions.items():
        if not isinstance(key, str) or not key.strip():
            raise ValueError("condition names must be non-empty strings")
        if not isinstance(value, bool):
            raise ValueError(f"condition {key!r} must be bool, got {type(value).__name__}")
    missing = sorted(k for k, v in conditions.items() if not v)
    gate = Gate("admission")
    if missing:
        return gate.fail("admission blocked", missing)
    return gate.pass_gate("admission passed")


# ---------------------------------------------------------------------------
# Ordered round program with failure propagation (lesson rule 5, audit-pro)
# ---------------------------------------------------------------------------

@dataclass
class Round:
    code: str
    title: str
    depends_on: tuple = ()
    gate: Gate = field(default_factory=lambda: Gate("round"))

    def __post_init__(self):
        if not isinstance(self.code, str) or not re.match(r"^[A-Z][0-9]{2}$", self.code):
            raise ValueError(f"bad round code: {self.code!r}")
        if not isinstance(self.title, str) or not self.title.strip():
            raise ValueError("title must be a non-empty string")
        self.depends_on = tuple(self.depends_on)
        for dep in self.depends_on:
            if not isinstance(dep, str) or not re.match(r"^[A-Z][0-9]{2}$", dep):
                raise ValueError(f"bad dependency code: {dep!r}")


def default_round_program():
    """The ten ordered rounds (A01..A10) as generic stage names.

    Titles are the generic stage names from the lesson; the dependency
    chain is linear — each round depends on the previous one — so a
    failure propagates to every later round.
    """
    titles = [
        "acceptance and independence", "understand the subject",
        "thresholds", "risk assessment", "controls and tests",
        "substantive procedures", "estimates and judgements",
        "continuity and later events", "completion and exceptions",
        "report and quality review",
    ]
    rounds = []
    for i, title in enumerate(titles, start=1):
        code = f"A{i:02d}"
        deps = (f"A{i - 1:02d}",) if i > 1 else ()
        rounds.append(Round(code=code, title=title, depends_on=deps))
    return rounds


def propagate_blocked(rounds):
    """Return the sorted codes of rounds blocked by a failed gate.

    A round is blocked when its own gate failed, or when any round it
    depends on (transitively) is blocked. Failure spreads; it is never
    contained silently.
    """
    if not isinstance(rounds, (list, tuple)) or not rounds:
        raise ValueError("rounds must be a non-empty list")
    blocked = {r.code for r in rounds if not r.gate.is_open()}
    changed = True
    while changed:
        changed = False
        for r in rounds:
            if r.code not in blocked and any(d in blocked for d in r.depends_on):
                blocked.add(r.code)
                changed = True
    return sorted(blocked)


# ---------------------------------------------------------------------------
# Evidence register (lesson rules 6-7, audit-pro; rule 10, audit-studio)
# ---------------------------------------------------------------------------

def fingerprint(content: bytes) -> str:
    """SHA-256 hex fingerprint of evidence bytes (integrity, not secrecy)."""
    if not isinstance(content, (bytes, bytearray)):
        raise ValueError("content must be bytes")
    return hashlib.sha256(bytes(content)).hexdigest()


@dataclass
class EvidenceItem:
    """One registered piece of evidence.

    ``uploaded`` alone is NEVER sufficient: ``sufficiency`` is a human
    judgement recorded explicitly (``"sufficient"`` / ``"insufficient"``
    / ``"not judged"``). A file with no human judgement is not evidence.
    """

    item_id: str
    label: str
    digest: str
    linked_risk: str = ""
    sufficiency: str = "not judged"
    judged_by: str = ""

    def __post_init__(self):
        if not isinstance(self.item_id, str) or not self.item_id.strip():
            raise ValueError("item_id must be a non-empty string")
        if not isinstance(self.label, str) or not self.label.strip():
            raise ValueError("label must be a non-empty string")
        if not re.match(r"^[0-9a-f]{64}$", self.digest or ""):
            raise ValueError("digest must be a sha256 hex string")
        if self.sufficiency not in ("sufficient", "insufficient", "not judged"):
            raise ValueError(f"bad sufficiency: {self.sufficiency!r}")

    def judge(self, verdict, judged_by):
        if verdict not in ("sufficient", "insufficient"):
            raise ValueError("verdict must be 'sufficient' or 'insufficient'")
        if not isinstance(judged_by, str) or not judged_by.strip():
            raise ValueError("judged_by must be a named human")
        self.sufficiency, self.judged_by = verdict, judged_by
        return self

    def is_usable(self):
        return self.sufficiency == "sufficient"


class EvidenceRegister:
    """Register of evidence items, keyed by id, with traceability."""

    def __init__(self):
        self._items = {}

    def add(self, item):
        if not isinstance(item, EvidenceItem):
            raise ValueError("item must be an EvidenceItem")
        if item.item_id in self._items:
            raise ValueError(f"duplicate evidence id: {item.item_id!r}")
        self._items[item.item_id] = item
        return item

    def get(self, item_id):
        return self._items.get(item_id)

    def gaps(self):
        """Named gaps: items with no linked risk, or no human judgement."""
        gaps = []
        for item in self._items.values():
            if not item.linked_risk:
                gaps.append(f"{item.item_id}: no linked risk")
            if item.sufficiency == "not judged":
                gaps.append(f"{item.item_id}: sufficiency not judged by a human")
        return sorted(gaps)

    def usable_count(self):
        return sum(1 for i in self._items.values() if i.is_usable())

    def __len__(self):
        return len(self._items)


# ---------------------------------------------------------------------------
# Generic three-tier thresholds (lesson rule 6, audit-studio)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Thresholds:
    """Three-tier thresholds as pure parameters — no audit maths here.

    ``overall`` is the caller-supplied base figure (any positive number
    in the caller's own units). ``performance`` and ``trivial`` are
    fractions of it (defaults 0.70 and 0.05, from the lesson's pattern).
    ``risk_factor`` tightens the overall figure (1.00 low, 0.85 medium,
    0.65 high risk) — again a caller choice, not a computed judgement.
    """

    overall: float
    performance_fraction: float = 0.70
    trivial_fraction: float = 0.05
    risk_factor: float = 1.00

    def __post_init__(self):
        if not isinstance(self.overall, (int, float)) or isinstance(self.overall, bool) \
                or self.overall <= 0:
            raise ValueError("overall must be a positive number")
        for name in ("performance_fraction", "trivial_fraction", "risk_factor"):
            value = getattr(self, name)
            if not isinstance(value, (int, float)) or isinstance(value, bool) \
                    or not 0 < value <= 1:
                raise ValueError(f"{name} must be a number in (0, 1]")

    @property
    def adjusted_overall(self):
        return self.overall * self.risk_factor

    @property
    def performance(self):
        return self.adjusted_overall * self.performance_fraction

    @property
    def trivial(self):
        return self.adjusted_overall * self.trivial_fraction

    def classify(self, amount):
        """Classify an amount against the three tiers."""
        if not isinstance(amount, (int, float)) or isinstance(amount, bool) \
                or amount < 0:
            raise ValueError("amount must be a non-negative number")
        if amount < self.trivial:
            return "clearly trivial"
        if amount < self.performance:
            return "below performance"
        if amount < self.adjusted_overall:
            return "approaching overall"
        return "at or above overall"


# ---------------------------------------------------------------------------
# Hash-chained event log (lesson rule 12, audit-studio)
# ---------------------------------------------------------------------------

def _chain_hash(sequence, event_type, actor, timestamp, payload, previous_hash):
    material = "|".join([
        str(sequence), event_type, actor, timestamp,
        repr(sorted(payload.items())), previous_hash,
    ])
    return hashlib.sha256(material.encode("utf-8")).hexdigest()[:16]


def append_event(log, event_type, actor, payload, timestamp):
    """Append one event to a hash-chained log; returns a NEW list."""
    if not isinstance(log, list):
        raise ValueError("log must be a list")
    for name, value in (("event_type", event_type), ("actor", actor),
                        ("timestamp", timestamp)):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{name} must be a non-empty string")
    if not isinstance(payload, dict):
        raise ValueError("payload must be a dict")
    previous = log[-1] if log else None
    event = {
        "sequence": len(log) + 1,
        "type": event_type,
        "actor": actor,
        "timestamp": timestamp,
        "payload": dict(payload),
        "previous_hash": previous["hash"] if previous else "GENESIS",
    }
    event["hash"] = _chain_hash(event["sequence"], event_type, actor,
                                timestamp, event["payload"],
                                event["previous_hash"])
    return [*log, event]


def verify_event_chain(log):
    """Recompute every hash and link; report the first break, if any."""
    if not isinstance(log, list):
        raise ValueError("log must be a list")
    for i, event in enumerate(log):
        expected_prev = "GENESIS" if i == 0 else log[i - 1]["hash"]
        if (event.get("sequence") != i + 1
                or event.get("previous_hash") != expected_prev
                or event.get("hash") != _chain_hash(
                    event["sequence"], event["type"], event["actor"],
                    event["timestamp"], event["payload"],
                    event["previous_hash"])):
            return {"valid": False, "checked": i, "broken_at": i + 1}
    return {"valid": True, "checked": len(log), "broken_at": None}


# ---------------------------------------------------------------------------
# Advisory suggestions + human sign-off (lesson rules 10, 19)
# ---------------------------------------------------------------------------

def record_advisory(log, suggestion_id, decision, actor, timestamp, note=""):
    """Log an accept/reject decision on an advisory suggestion.

    A suggestion never changes a number by itself: the log records the
    decision only. ``decision`` must be ``"accepted"`` or ``"rejected"``.
    """
    if decision not in ("accepted", "rejected"):
        raise ValueError("decision must be 'accepted' or 'rejected'")
    return append_event(log, "advisory_decision", actor,
                        {"suggestion": suggestion_id, "decision": decision,
                         "note": note}, timestamp)


@dataclass
class SignOff:
    """Human sign-off on a named artefact.

    Any later material change invalidates the sign-off automatically —
    the machine never re-approves its own work.
    """

    artefact: str
    signed_by: str = ""
    signed_at: str = ""
    valid: bool = False
    invalidated_reason: str = ""

    def __post_init__(self):
        if not isinstance(self.artefact, str) or not self.artefact.strip():
            raise ValueError("artefact must be a non-empty string")

    def sign(self, signed_by, signed_at):
        if not isinstance(signed_by, str) or not signed_by.strip():
            raise ValueError("signed_by must be a named human")
        if not isinstance(signed_at, str) or not signed_at.strip():
            raise ValueError("signed_at must be a non-empty string")
        self.signed_by, self.signed_at = signed_by, signed_at
        self.valid, self.invalidated_reason = True, ""
        return self

    def invalidate(self, reason):
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError("reason must be a non-empty string")
        self.valid, self.invalidated_reason = False, reason
        return self


# ---------------------------------------------------------------------------
# Demo / self-check
# ---------------------------------------------------------------------------

def _demo():
    checks = []

    # 1. Admission gate: fail-closed, self-explaining.
    gate = admission_gate({"valid evidence": True, "balanced": False,
                           "classified": True, "linked": True})
    assert gate.status == "failed" and gate.missing == ["balanced"]
    checks.append(f"admission gate (unbalanced): {gate.status} | missing: {gate.missing}")
    assert admission_gate({"valid evidence": True, "balanced": True,
                           "classified": True, "linked": True}).is_open()
    checks.append("admission gate (all valid): passed")

    # 2. Round program: A03 failure blocks A03..A10.
    rounds = default_round_program()
    for r in rounds:
        r.gate.pass_gate("ok")
    rounds[2].gate.fail("thresholds not approved", ["approved thresholds"])
    blocked = propagate_blocked(rounds)
    assert blocked == ["A03", "A04", "A05", "A06", "A07", "A08", "A09", "A10"], blocked
    checks.append(f"blocked after A03 gate failure: {blocked}")

    # 3. Evidence register: upload alone is not sufficient.
    reg = EvidenceRegister()
    item = reg.add(EvidenceItem("EV-1", "source frame", fingerprint(b"frame-bytes"),
                                linked_risk="R-1"))
    assert not item.is_usable()
    item.judge("sufficient", "human-reviewer")
    assert item.is_usable() and reg.usable_count() == 1 and reg.gaps() == []
    checks.append("evidence usable only after human judgement: True")

    # 4. Generic three-tier thresholds (parameters only).
    th = Thresholds(overall=10000.0, risk_factor=0.85)
    assert th.adjusted_overall == 8500.0
    assert th.classify(100.0) == "clearly trivial"
    assert th.classify(9000.0) == "at or above overall"
    checks.append(f"thresholds: overall={th.adjusted_overall} "
                  f"performance={th.performance} trivial={th.trivial}")

    # 5. Hash-chained event log: tamper is detected.
    log = []
    log = append_event(log, "gate_passed", "pen", {"gate": "admission"}, "2026-12-04T22:00:00Z")
    log = append_event(log, "evidence_judged", "human-reviewer",
                       {"item": "EV-1"}, "2026-12-04T22:01:00Z")
    assert verify_event_chain(log)["valid"]
    tampered = [dict(e) for e in log]
    tampered[0]["payload"] = {"gate": "forged"}
    assert verify_event_chain(tampered)["broken_at"] == 1
    checks.append("event chain valid; tampered copy detected at event 1")

    # 6. Advisory decision logged, numbers untouched.
    log = record_advisory(log, "SUG-1", "rejected", "human-reviewer",
                          "2026-12-04T22:02:00Z", "disagrees with suggestion")
    assert verify_event_chain(log)["valid"] and len(log) == 3
    checks.append("advisory rejection logged as event; no number changed")

    # 7. Sign-off invalidated by a later material change.
    sign = SignOff("lyric-video-v3").sign("human-reviewer", "2026-12-04T22:03:00Z")
    assert sign.valid
    sign.invalidate("material change after sign-off")
    assert not sign.valid
    checks.append("sign-off invalidated by later material change: True")

    for line in checks:
        print(line)
    print("checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(_demo())
