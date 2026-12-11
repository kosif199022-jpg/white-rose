"""Token-gated job queue with pre-authorisation and a kill-switch.

Distils the *pattern* of the owner's repo
``teach/repos/whatsapp-personal-bridge.md`` —
kosif199022-jpg/whatsapp-personal-bridge (public, JavaScript,
``"private": true``; **no licence declared** — pattern only, written
from scratch, no code copied).

This is a GENERIC job queue for any outward effect (publish, send,
delete, render export). It is NOT a WhatsApp executor: there is no
network, no WhatsApp code, no message sending anywhere in this module.
The executor is a separate component that claims jobs from the queue;
this module only decides whether a job may be queued and whether it
may still be claimed.

Rules carried over (as a generic pattern):
- default-deny: authorisation starts False, queue starts empty;
- two gates: token authentication (who are you?) then explicit
  pre-authorisation (are you allowed to queue work?);
- missing and wrong tokens get the identical answer (no oracle);
- the kill-switch revokes authorisation AND clears the queue atomically;
- after a stop the gate stays shut until an explicit re-authorisation;
- jobs are validated and normalised at the gate, never at execution;
- every queued job has a unique id and a creation time; claiming a job
  removes it, so it cannot run twice;
- the status view never reveals job contents or the token;
- the audit trail records control events and never records the token.

Additions over the source pattern (documented, not source behaviour):
constant-time token comparison, a claiming executor (the source only
lets a reader list the queue), and an optional authorisation TTL.

Pure standard library. Deterministic. Strict input validation.

Run:  PYTHONPATH=engine python3 engine/whatsapp_queue.py
"""
from __future__ import annotations

import hashlib
import hmac
import re
import secrets
import time
from dataclasses import dataclass, field

# Error codes mirror the source pattern's HTTP-style statuses, as plain
# strings — this module has no HTTP layer of its own.
UNAUTHORISED = "401"   # missing or wrong token (identical either way)
FORBIDDEN = "403"      # authenticated but not authorised
BAD_REQUEST = "400"    # invalid job input

_TARGET_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 ._\-+@]{1,62}[A-Za-z0-9]$")
_JOB_KIND_RE = re.compile(r"^[a-z][a-z0-9_-]{0,31}$")
_MAX_PAYLOAD_CHARS = 10_000
_MAX_QUEUE = 1_000


class QueueError(Exception):
    """A gate rejection. ``code`` is one of 401 / 403 / 400."""

    def __init__(self, code, message):
        if code not in (UNAUTHORISED, FORBIDDEN, BAD_REQUEST):
            raise ValueError(f"bad error code: {code!r}")
        super().__init__(message)
        self.code = code


def _normalise_target(target):
    """Normalise a job target to one canonical form before storage.

    Strip surrounding whitespace, collapse internal runs of spaces and
    dashes, drop a leading '+'. Anything that does not look like a
    short identifier/address after normalisation is rejected.
    """
    if not isinstance(target, str):
        raise QueueError(BAD_REQUEST, "target must be a string")
    cleaned = re.sub(r"\s+", " ", target.strip()).strip()
    cleaned = cleaned.lstrip("+")
    if not _TARGET_RE.match(cleaned):
        raise QueueError(BAD_REQUEST, "target is not a valid address")
    return cleaned


@dataclass
class Job:
    """One queued job: an id, a kind, a normalised target, a payload."""

    job_id: str
    kind: str
    target: str
    payload: str
    created_at: float

    def __post_init__(self):
        if not isinstance(self.job_id, str) or not self.job_id:
            raise ValueError("job_id must be a non-empty string")
        if not _JOB_KIND_RE.match(self.kind or ""):
            raise ValueError(f"bad job kind: {self.kind!r}")
        if not isinstance(self.payload, str) or not self.payload.strip():
            raise ValueError("payload must be a non-empty string")
        if len(self.payload) > _MAX_PAYLOAD_CHARS:
            raise ValueError("payload too long")


class GatedJobQueue:
    """A token-gated, pre-authorised, kill-switchable job queue."""

    def __init__(self, token, *, authorisation_ttl_seconds=None):
        if not isinstance(token, str) or len(token) < 16:
            raise ValueError("token must be a string of at least 16 characters")
        if authorisation_ttl_seconds is not None:
            if not isinstance(authorisation_ttl_seconds, (int, float)) \
                    or authorisation_ttl_seconds <= 0:
                raise ValueError("authorisation_ttl_seconds must be positive")
        # The token is stored only as a digest; it is never logged.
        self._token_digest = hashlib.sha256(token.encode("utf-8")).digest()
        self._ttl = authorisation_ttl_seconds
        self._authorised = False
        self._authorised_at = None
        self._executor = "disconnected"
        self._queue: list[Job] = []
        self._audit: list[dict] = []
        self._counter = 0

    # -- internal ---------------------------------------------------------

    def _audit_event(self, event, detail=""):
        self._audit.append({
            "sequence": len(self._audit) + 1,
            "event": event,
            "detail": detail,
            "at": time.time(),
        })

    def _authenticate(self, token):
        """One comparison; missing and wrong tokens answer identically."""
        if not isinstance(token, str) or not token:
            self._audit_event("auth_rejected")
            raise QueueError(UNAUTHORISED, "unauthorised")
        given = hashlib.sha256(token.encode("utf-8")).digest()
        if not hmac.compare_digest(given, self._token_digest):
            self._audit_event("auth_rejected")
            raise QueueError(UNAUTHORISED, "unauthorised")

    def _authorisation_live(self):
        if not self._authorised:
            return False
        if self._ttl is not None and self._authorised_at is not None:
            if time.monotonic() - self._authorised_at > self._ttl:
                self._authorised = False
                self._authorised_at = None
                self._audit_event("authorisation_expired")
                return False
        return True

    # -- control gates ----------------------------------------------------

    def authorize(self, token):
        """Gate 2: grant permission to queue jobs. Requires the token."""
        self._authenticate(token)
        self._authorised = True
        self._authorised_at = time.monotonic()
        self._audit_event("authorised")
        return {"authorised": True}

    def stop(self, token):
        """Kill-switch: revoke authorisation AND clear the queue, atomically.

        After this the gate stays shut until an explicit ``authorize``.
        Cleared jobs are gone for good — they are not restored.
        """
        self._authenticate(token)
        cleared = len(self._queue)
        self._authorised = False
        self._authorised_at = None
        self._queue.clear()
        self._audit_event("stopped", f"cleared {cleared} job(s)")
        return {"authorised": False, "cleared": cleared}

    # -- queue ------------------------------------------------------------

    def submit(self, token, kind, target, payload):
        """Validate at the gate, then queue. Returns the queued job id.

        Raises 401 (bad token), 403 (not authorised), 400 (bad input).
        Nothing is queued on any rejection.
        """
        self._authenticate(token)
        if not self._authorisation_live():
            self._audit_event("submit_refused_not_authorised")
            raise QueueError(FORBIDDEN, "effect not authorised")
        if not _JOB_KIND_RE.match(kind or ""):
            raise QueueError(BAD_REQUEST, "bad job kind")
        if not isinstance(payload, str) or not payload.strip():
            raise QueueError(BAD_REQUEST, "payload is required")
        if len(payload) > _MAX_PAYLOAD_CHARS:
            raise QueueError(BAD_REQUEST, "payload too long")
        normalised_target = _normalise_target(target)
        if len(self._queue) >= _MAX_QUEUE:
            raise QueueError(BAD_REQUEST, "queue is full")
        self._counter += 1
        job = Job(job_id=f"job-{self._counter:06d}", kind=kind,
                  target=normalised_target, payload=payload.strip(),
                  created_at=time.time())
        self._queue.append(job)
        self._audit_event("job_queued", job.job_id)
        return {"queued": True, "job_id": job.job_id, "target": job.target}

    def claim_next(self, token):
        """Executor side: take the oldest job out of the queue (FIFO).

        Claiming removes the job, so it cannot be executed twice.
        Returns the Job, or None when the queue is empty.
        """
        self._authenticate(token)
        if not self._queue:
            return None
        job = self._queue.pop(0)
        self._audit_event("job_claimed", job.job_id)
        return job

    def pending(self, token):
        """Read-only view of queued job ids (no payloads, no targets)."""
        self._authenticate(token)
        return [job.job_id for job in self._queue]

    # -- observation ------------------------------------------------------

    def set_executor(self, state):
        """Record executor connectivity, separate from authorisation."""
        if state not in ("connected", "disconnected"):
            raise ValueError("executor state must be 'connected' or 'disconnected'")
        self._executor = state
        self._audit_event("executor_" + state)
        return {"executor": state}

    def status(self, token):
        """Three facts only: authorised?, queue depth, executor state."""
        self._authenticate(token)
        return {"authorised": self._authorisation_live(),
                "queued": len(self._queue), "executor": self._executor}

    def audit_trail(self, token):
        """Control-event trail. Never contains the token or job payloads."""
        self._authenticate(token)
        return [dict(event) for event in self._audit]


# ---------------------------------------------------------------------------
# Demo / self-check
# ---------------------------------------------------------------------------

def _demo():
    token = "demo-token-0123456789abcdef"
    q = GatedJobQueue(token, authorisation_ttl_seconds=3600)
    checks = []

    # 1. Fresh queue: default-deny.
    assert q.status(token) == {"authorised": False, "queued": 0,
                               "executor": "disconnected"}
    checks.append("1. fresh queue: default-deny (authorised=False, queued=0)")

    # 2. Missing/wrong token -> identical 401.
    for bad in (None, "", "wrong-token-0123456789"):
        try:
            q.status(bad)
            raise AssertionError("expected 401")
        except QueueError as exc:
            assert exc.code == "401" and str(exc) == "unauthorised"
    checks.append("2. missing/wrong token -> 401, identical either way")

    # 3. Submit before authorisation -> 403, queue still empty.
    try:
        q.submit(token, "publish", "reel-01", "publish the finished reel")
        raise AssertionError("expected 403")
    except QueueError as exc:
        assert exc.code == "403"
    assert q.status(token)["queued"] == 0
    checks.append("3. submit before authorize -> 403, queue still empty")

    # 4. Authorize -> submit accepted; target normalised.
    q.authorize(token)
    result = q.submit(token, "publish", "  reel-01  ", "publish the finished reel")
    assert result["queued"] and result["job_id"] == "job-000001"
    assert result["target"] == "reel-01"
    checks.append("4. authorize -> submit: queued job-000001, target normalised")

    # 5. Bad input -> 400, queue unchanged.
    for kind, target, payload in (("publish", "x", "ok"),
                                  ("publish", "reel-02", "   "),
                                  ("Bad Kind!", "reel-02", "ok")):
        try:
            q.submit(token, kind, target, payload)
            raise AssertionError("expected 400")
        except QueueError as exc:
            assert exc.code == "400"
    assert q.status(token)["queued"] == 1
    checks.append("5. bad target / empty payload / bad kind -> 400, queue unchanged (still 1)")

    # 6. Executor claims FIFO; claimed job is removed.
    q.set_executor("connected")
    job = q.claim_next(token)
    assert job is not None and job.job_id == "job-000001"
    assert q.claim_next(token) is None
    checks.append("6. executor claims FIFO: oldest job first, claimed job removed")

    # 7. Kill-switch: revoke AND clear in one step.
    q.submit(token, "publish", "reel-02", "second reel")
    q.submit(token, "delete", "draft-01", "delete the draft")
    stopped = q.stop(token)
    assert stopped == {"authorised": False, "cleared": 2}
    assert q.status(token) == {"authorised": False, "queued": 0,
                               "executor": "connected"}
    checks.append("7. stop: authorised=False AND queue cleared in one step")

    # 8. Submit after stop -> 403; the kill-switch stays shut.
    try:
        q.submit(token, "publish", "reel-03", "third reel")
        raise AssertionError("expected 403")
    except QueueError as exc:
        assert exc.code == "403"
    checks.append("8. submit after stop -> 403: the kill-switch stays shut")

    # 9. Audit trail: events recorded, token never recorded.
    trail = q.audit_trail(token)
    blob = repr(trail)
    assert token not in blob and "demo-token" not in blob
    assert len(trail) >= 10
    checks.append(f"9. audit trail: {len(trail)} events, token never recorded")

    # 10. Re-authorisation works explicitly; cleared jobs stay cleared.
    q.authorize(token)
    assert q.status(token)["queued"] == 0
    assert q.pending(token) == []
    checks.append("10. re-authorize works explicitly; cleared jobs stay cleared")

    for line in checks:
        print(line)
    print("checks passed: token-gated queue + pre-authorisation + kill-switch")
    return 0


if __name__ == "__main__":
    raise SystemExit(_demo())
