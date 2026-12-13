"""Multi-reviewer evidence council for the Living Pen engine.

Distils the *ideas* of two of the owner's repositories as original
from-scratch Python. No code is copied from either source, and nothing
from either is imported.

Sources:
- ``see`` (kosif199022-jpg/see; lesson ``teach/repos/see-repo.md``,
  40 rules; 230 files fully read for the lesson): the reviewer-council
  pattern — a council is a governance workflow, not a model call; a
  synthesis must be scanned for forbidden authority keys before it is
  accepted (lesson rule 30: ``COUNCIL_FORBIDDEN_AUTHORITY``); evidence
  has a five-state lifecycle (rule 11); findings carry severity,
  evidence ids and a state (rule 12); the council is advisory only
  and a human decides (rule 7); readiness is a ratio of named checks
  (rule 15); rounds are a named lens with a written rationale per
  round (rule 28). Licence: NONE DECLARED (no LICENSE file,
  package.json says ``"private": true``, no licence in README).
- ``smart-trial-balance-review`` (kosif199022-jpg/smart-trial-balance-review;
  README + ``js/board.js`` read for this integration): three reviewers
  (technical accountant, compliance & disclosure, risk & evidence)
  working in rounds until the status is ``complete``; each round
  produces findings with severity, a risk score (thresholds 70/40),
  board opinions per reviewer, requested documents with ids, and
  per-document verdicts (accepted / insufficient / rejected); rounds
  are capped by a maximum and the final report is a separate step.
  Licence: MIT (stated in its README). Even so, nothing is copied:
  only the round mechanics are re-implemented in our own words.

What is NOT taken from either repo: any audit/finance logic — no
trial balance, no materiality, no sampling, no IFRS/SOCPA mapping,
no audit opinion. The council here reviews PEN work (a scene, a
drawing pass, a lesson, a video cut): the reviewers are Pen roles,
the evidence is Pen artefacts, and the verdict is a production
verdict (approve / needs work / reject), never a financial opinion.

The council is advisory by design: it can recommend, it can never
approve for publication, and the human gate at the end is the only
approval that counts.
"""

from __future__ import annotations

import hashlib
import json

__version__ = "pen.see-review.v1"

# ---------------------------------------------------------------- constants

MAX_TEXT = 2000
MAX_ITEMS = 500
MAX_ROUNDS = 10
MAX_REVIEWERS = 12

# Pen review roles, adapted from see's six-agent council and STBR's
# three reviewers: each role owns one quality axis of Pen work.
REVIEWER_ROLES = {
    "composition": "Composition & staging — does the frame read?",
    "anatomy": "Anatomy & drawing — are the figures built right?",
    "colour": "Colour & light — palette, grading, harmony",
    "typography": "Typography — Arabic lettering first, legibility",
    "continuity": "Continuity — does the cut hold together?",
    "quality": "Quality gate — readiness, blockers, human handoff",
}

DEFAULT_REVIEWERS = (
    "composition", "anatomy", "colour", "typography", "continuity", "quality",
)

EVIDENCE_KINDS = ("sketch", "reference", "frame", "note", "render", "audio")
EVIDENCE_STATES = ("requested", "received", "reviewed", "accepted", "rejected")
EVIDENCE_TRANSITIONS = {
    "requested": ("received",),
    "received": ("reviewed",),
    "reviewed": ("accepted", "rejected"),
    "accepted": (),
    "rejected": (),
}

SEVERITIES = ("LOW", "MEDIUM", "HIGH", "CRITICAL")
SEVERITY_RANK = {"LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}
FINDING_STATES = ("OPEN", "UNDER_REVIEW", "RESOLVED", "CLOSED")

ROUND_STATUSES = ("running", "needs_evidence", "complete", "error")
VERDICTS = ("approve", "needs_work", "reject")

# A council synthesis must never claim these authorities (see rule 30):
# the council advises; only a named human approves, and there is no
# financial opinion anywhere in the Pen.
FORBIDDEN_AUTHORITY_KEYS = (
    "approved_for_publication",
    "final_opinion",
    "approved_adjustment",
    "posted_entry",
    "archive_lock",
    "calculated_materiality",
)

HUMAN_ROLES = ("partner", "manager", "quality_reviewer")


class CouncilError(ValueError):
    """Invalid input or illegal council operation."""


# ---------------------------------------------------------------- validation

def _text(value, name, *, max_len=MAX_TEXT):
    if not isinstance(value, str) or not value.strip():
        raise CouncilError(f"{name} must be a non-empty string")
    if len(value) > max_len:
        raise CouncilError(f"{name} exceeds {max_len} characters")
    return value.strip()


def _score(value, name):
    if isinstance(value, bool) or not isinstance(value, int) \
            or not 1 <= value <= 5:
        raise CouncilError(f"{name} must be an int in [1, 5]")
    return value


# ---------------------------------------------------------------- evidence

class Evidence:
    """One evidence item with the five-state lifecycle (see rule 11).

    Relevance and reliability are 1-5 (default 3/4); quality is their
    mean; an item is *sufficient* only when both reach 4 — the mean
    alone is not enough (see lesson rule on moon evidence; same bar).
    """

    def __init__(self, evidence_id, kind, title, *, relevance=3, reliability=4):
        self.id = _text(evidence_id, "evidence id", max_len=120)
        if kind not in EVIDENCE_KINDS:
            raise CouncilError(f"unknown evidence kind: {kind}")
        self.kind = kind
        self.title = _text(title, "evidence title")
        self.relevance = _score(relevance, "relevance")
        self.reliability = _score(reliability, "reliability")
        self.state = "requested"
        self.content_hash = None

    def attach(self, content):
        """Attach content (bytes/str); stores its SHA-256, moves to received."""
        if self.state != "requested":
            raise CouncilError(f"cannot attach in state {self.state}")
        if isinstance(content, str):
            content = content.encode("utf-8")
        if not isinstance(content, (bytes, bytearray)):
            raise CouncilError("content must be bytes or str")
        self.content_hash = hashlib.sha256(bytes(content)).hexdigest()
        self.state = "received"
        return self.state

    def move(self, new_state):
        if new_state not in EVIDENCE_TRANSITIONS.get(self.state, ()):
            raise CouncilError(
                f"illegal evidence transition {self.state} -> {new_state}")
        self.state = new_state
        return self.state

    @property
    def quality(self):
        return (self.relevance + self.reliability) / 2

    @property
    def sufficient(self):
        return self.relevance >= 4 and self.reliability >= 4

    def as_dict(self):
        return {
            "id": self.id, "kind": self.kind, "title": self.title,
            "relevance": self.relevance, "reliability": self.reliability,
            "quality": self.quality, "sufficient": self.sufficient,
            "state": self.state, "content_hash": self.content_hash,
        }


# ---------------------------------------------------------------- findings

class Finding:
    """A review finding: title, severity, linked evidence, state."""

    def __init__(self, title, severity, evidence_ids=()):
        self.title = _text(title, "finding title")
        if severity not in SEVERITIES:
            raise CouncilError(f"unknown severity: {severity}")
        self.severity = severity
        if isinstance(evidence_ids, str) or not hasattr(evidence_ids, "__iter__"):
            raise CouncilError("evidence_ids must be an iterable of ids")
        self.evidence_ids = [_text(str(e), "evidence id", max_len=120)
                             for e in evidence_ids]
        if not self.evidence_ids:
            raise CouncilError("a finding without evidence is an opinion, not a finding")
        self.state = "OPEN"

    def move(self, new_state):
        if new_state not in FINDING_STATES:
            raise CouncilError(f"unknown finding state: {new_state}")
        order = FINDING_STATES.index(new_state)
        if order < FINDING_STATES.index(self.state):
            raise CouncilError("findings never move backwards")
        self.state = new_state
        return self.state

    def as_dict(self):
        return {"title": self.title, "severity": self.severity,
                "evidence_ids": list(self.evidence_ids), "state": self.state}


# ---------------------------------------------------------------- council

def scan_forbidden_authority(synthesis):
    """Reject a council synthesis that claims an authority it lacks.

    Returns the list of forbidden keys found (empty = clean). The
    check runs on the canonical JSON text, so nesting cannot hide a key.
    """
    if not isinstance(synthesis, dict):
        raise CouncilError("synthesis must be a dict")
    text = json.dumps(synthesis, sort_keys=True, ensure_ascii=False)
    return [key for key in FORBIDDEN_AUTHORITY_KEYS if f'"{key}"' in text]


class ReviewRound:
    """One council round: per-reviewer opinions, findings, evidence
    requests, and a status. Mirrors STBR's round mechanics."""

    def __init__(self, number, reviewers):
        self.number = number
        self.reviewers = tuple(reviewers)
        self.opinions = {}
        self.findings = []
        self.requested_evidence = []
        self.status = "running"
        self.summary = ""

    def record_opinion(self, reviewer, verdict, note):
        if reviewer not in self.reviewers:
            raise CouncilError(f"{reviewer} is not on this council")
        if verdict not in VERDICTS:
            raise CouncilError(f"unknown verdict: {verdict}")
        self.opinions[reviewer] = {"verdict": verdict, "note": _text(note, "opinion note")}

    def add_finding(self, finding):
        if not isinstance(finding, Finding):
            raise CouncilError("finding must be a Finding")
        self.findings.append(finding)

    def request_evidence(self, evidence_id, title):
        item = {"id": _text(evidence_id, "evidence id", max_len=120),
                "title": _text(title, "evidence title")}
        self.requested_evidence.append(item)
        return item

    def risk_score(self):
        """0-100 from open findings: CRITICAL 40, HIGH 25, MEDIUM 10,
        LOW 3; capped at 100. Thresholds follow STBR: >= 70 stop,
        >= 40 caution."""
        total = 0
        for finding in self.findings:
            if finding.state in ("OPEN", "UNDER_REVIEW"):
                total += {"CRITICAL": 40, "HIGH": 25, "MEDIUM": 10, "LOW": 3}[finding.severity]
        return min(100, total)

    def dissent(self):
        """Minority opinions: reviewers whose verdict differs from the
        majority verdict. Dissent is recorded, never erased."""
        if not self.opinions:
            return []
        counts = {}
        for opinion in self.opinions.values():
            counts[opinion["verdict"]] = counts.get(opinion["verdict"], 0) + 1
        majority = max(counts.items(), key=lambda kv: (kv[1], kv[0]))[0]
        return [{"reviewer": r, "verdict": o["verdict"], "note": o["note"],
                 "majority": majority}
                for r, o in self.opinions.items() if o["verdict"] != majority]

    def close(self, summary):
        """Close the round: complete only when no open HIGH/CRITICAL
        finding remains and no evidence is still requested; otherwise
        needs_evidence."""
        self.summary = _text(summary, "round summary")
        open_blockers = [f for f in self.findings
                         if f.state in ("OPEN", "UNDER_REVIEW")
                         and SEVERITY_RANK[f.severity] >= SEVERITY_RANK["HIGH"]]
        self.status = "complete" if not open_blockers and not self.requested_evidence \
            else "needs_evidence"
        return self.status


class Council:
    """The reviewer council: rounds until verdict, dissent record,
    readiness as a ratio of named checks, human-only approval."""

    def __init__(self, subject, reviewers=DEFAULT_REVIEWERS, max_rounds=5):
        self.subject = _text(subject, "subject")
        if not isinstance(reviewers, (list, tuple)) or not 1 <= len(reviewers) <= MAX_REVIEWERS:
            raise CouncilError("reviewers must be 1-12 roles")
        for role in reviewers:
            if role not in REVIEWER_ROLES:
                raise CouncilError(f"unknown reviewer role: {role}")
        if len(set(reviewers)) != len(reviewers):
            raise CouncilError("reviewer roles must be unique")
        self.reviewers = tuple(reviewers)
        if not isinstance(max_rounds, int) or not 1 <= max_rounds <= MAX_ROUNDS:
            raise CouncilError(f"max_rounds must be an int in [1, {MAX_ROUNDS}]")
        self.max_rounds = max_rounds
        self.rounds = []
        self.evidence = {}
        self.dissent_record = []
        self.approval = None

    def add_evidence(self, evidence):
        if not isinstance(evidence, Evidence):
            raise CouncilError("evidence must be an Evidence")
        if evidence.id in self.evidence:
            raise CouncilError(f"duplicate evidence id: {evidence.id}")
        self.evidence[evidence.id] = evidence
        return evidence.as_dict()

    def run_round(self, opinions, findings=(), requested=(), summary=""):
        """Run one round. *opinions*: {reviewer: (verdict, note)}.
        *findings*: Finding objects. *requested*: [(id, title)] evidence
        requests. Returns the closed round as a dict."""
        if len(self.rounds) >= self.max_rounds:
            raise CouncilError(f"max rounds ({self.max_rounds}) reached — finalise instead")
        if self.rounds and self.rounds[-1].status == "complete":
            raise CouncilError("council already reached complete — finalise instead")
        if not isinstance(opinions, dict) or not opinions:
            raise CouncilError("opinions must be a non-empty dict")
        round_ = ReviewRound(len(self.rounds) + 1, self.reviewers)
        for reviewer, (verdict, note) in opinions.items():
            round_.record_opinion(reviewer, verdict, note)
        for finding in findings:
            round_.add_finding(finding)
        for evidence_id, title in requested:
            round_.request_evidence(evidence_id, title)
        status = round_.close(summary or f"Round {round_.number} of review: {self.subject}")
        self.dissent_record.extend(
            {**d, "round": round_.number} for d in round_.dissent())
        self.rounds.append(round_)
        return self._round_dict(round_)

    def _round_dict(self, round_):
        return {
            "round": round_.number,
            "status": round_.status,
            "risk_score": round_.risk_score(),
            "opinions": dict(round_.opinions),
            "findings": [f.as_dict() for f in round_.findings],
            "requested_evidence": list(round_.requested_evidence),
            "dissent": round_.dissent(),
            "summary": round_.summary,
        }

    def readiness(self):
        """Readiness = named checks passed / named checks total.
        Checks: the last round closed complete (earlier rounds may
        legitimately have ended needs_evidence — that is why a second
        round ran); no open HIGH/CRITICAL finding; every requested
        evidence item accepted; every reviewer gave an opinion in the
        last round."""
        checks = {}
        checks["rounds_complete"] = bool(self.rounds) and \
            self.rounds[-1].status == "complete"
        checks["no_open_blockers"] = not any(
            f.state in ("OPEN", "UNDER_REVIEW")
            and SEVERITY_RANK[f.severity] >= SEVERITY_RANK["HIGH"]
            for r in self.rounds for f in r.findings)
        checks["evidence_accepted"] = all(
            ev.state == "accepted" for ev in self.evidence.values())
        last = self.rounds[-1] if self.rounds else None
        checks["all_reviewers_heard"] = bool(last) and set(last.opinions) == set(self.reviewers)
        passed = sum(checks.values())
        return {"checks": checks, "passed": passed, "total": len(checks),
                "percent": round(100 * passed / len(checks))}

    def finalise(self, synthesis):
        """Produce the council synthesis. Forbidden-authority keys are
        rejected outright; the synthesis is advisory only and carries
        no approval — approval is a separate human act."""
        forbidden = scan_forbidden_authority(synthesis)
        if forbidden:
            raise CouncilError(
                "COUNCIL_FORBIDDEN_AUTHORITY: synthesis claims authority "
                f"the council lacks: {', '.join(forbidden)}")
        ready = self.readiness()
        return {
            "subject": self.subject,
            "synthesis": synthesis,
            "readiness": ready,
            "dissent_record": list(self.dissent_record),
            "rounds": len(self.rounds),
            "authority": "advisory only — human approval required",
        }

    def approve(self, actor, role, rationale):
        """Human-only approval. The AI council and client roles cannot
        approve; a rationale is required and recorded."""
        actor = _text(actor, "actor", max_len=120)
        if role not in HUMAN_ROLES:
            raise CouncilError(
                f"HUMAN_REVIEW_REQUIRED: role {role!r} cannot approve")
        rationale = _text(rationale, "rationale")
        if len(rationale) < 10:
            raise CouncilError("approval rationale must be at least 10 characters")
        ready = self.readiness()
        if ready["passed"] < ready["total"]:
            raise CouncilError(
                f"cannot approve: readiness {ready['passed']}/{ready['total']} — "
                "open blockers remain")
        self.approval = {"actor": actor, "role": role, "rationale": rationale,
                         "rounds": len(self.rounds)}
        return dict(self.approval)


# ---------------------------------------------------------------- demo

def _demo():
    checks = []

    def check(name, ok):
        checks.append((name, bool(ok)))
        print(("PASS " if ok else "FAIL ") + name)
        return ok

    # Evidence lifecycle + sufficiency bar (both >= 4).
    ev = Evidence("ref-01", "reference", "Loomis head construction plate",
                  relevance=5, reliability=4)
    check("evidence starts requested", ev.state == "requested")
    ev.attach(b"plate-bytes")
    check("evidence received with hash", ev.state == "received" and ev.content_hash)
    ev.move("reviewed")
    ev.move("accepted")
    check("evidence sufficient (5/4)", ev.sufficient and ev.quality == 4.5)
    weak = Evidence("ref-02", "note", "a vague memory", relevance=3, reliability=5)
    check("mean alone is not sufficient", not weak.sufficient)
    try:
        ev.move("requested")
        check("evidence never moves backwards", False)
    except CouncilError:
        check("evidence never moves backwards", True)

    # Council: round 1 finds a HIGH blocker and requests evidence.
    council = Council("Title card for the 32-second lyric video",
                      reviewers=("composition", "typography", "quality"),
                      max_rounds=5)
    council.add_evidence(ev)
    finding = Finding("Title sits too low; clashes with the lyric line",
                      "HIGH", ["ref-01"])
    round1 = council.run_round(
        {"composition": ("needs_work", "raise the title by one line"),
         "typography": ("needs_work", "Naskh weight too light at this size"),
         "quality": ("approve", "layout otherwise clean")},
        findings=[finding],
        requested=[("ref-03", "Revised title card render")],
        summary="Title placement must be fixed before approval.")
    check("round 1 needs evidence", round1["status"] == "needs_evidence")
    check("round 1 risk score 25", round1["risk_score"] == 25)
    check("dissent recorded (quality vs majority)",
          len(round1["dissent"]) == 1
          and round1["dissent"][0]["reviewer"] == "quality")

    # Round 2: evidence supplied and accepted, finding resolved.
    ev2 = Evidence("ref-03", "render", "Revised title card render",
                   relevance=5, reliability=5)
    council.add_evidence(ev2)
    ev2.attach(b"revised-render")
    ev2.move("reviewed")
    ev2.move("accepted")
    finding.move("RESOLVED")
    finding.move("CLOSED")
    round2 = council.run_round(
        {"composition": ("approve", "title now clears the lyric line"),
         "typography": ("approve", "weight fixed"),
         "quality": ("approve", "no blockers remain")},
        summary="All blockers closed; evidence accepted.")
    check("round 2 complete", round2["status"] == "complete")
    check("round 2 risk score 0", round2["risk_score"] == 0)
    check("dissent record kept across rounds",
          len(council.dissent_record) == 1
          and council.dissent_record[0]["round"] == 1)

    ready = council.readiness()
    check("readiness 4/4", ready["passed"] == 4 and ready["percent"] == 100)

    # Forbidden-authority scan rejects a synthesis claiming approval.
    try:
        council.finalise({"summary": "good", "approved_for_publication": True})
        check("forbidden authority rejected", False)
    except CouncilError as exc:
        check("forbidden authority rejected", "COUNCIL_FORBIDDEN_AUTHORITY" in str(exc))
    final = council.finalise({"summary": "Title card is ready for human approval.",
                              "recommendation": "approve"})
    check("final synthesis is advisory only",
          final["authority"].startswith("advisory only"))

    # Human gate: ai_agent cannot approve; partner can, with rationale.
    try:
        council.approve("council-bot", "ai_agent", "looks fine to me")
        check("ai_agent cannot approve", False)
    except CouncilError as exc:
        check("ai_agent cannot approve", "HUMAN_REVIEW_REQUIRED" in str(exc))
    approval = council.approve("elkosif", "partner",
                               "Title card reviewed and accepted for publishing.")
    check("partner approval recorded", approval["actor"] == "elkosif")

    failed = [name for name, ok in checks if not ok]
    print(f"\nsee_review demo: {len(checks) - len(failed)}/{len(checks)} checks passed")
    if failed:
        print("FAILED:", ", ".join(failed))
        raise SystemExit(1)
    print("All see_review checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(_demo())
