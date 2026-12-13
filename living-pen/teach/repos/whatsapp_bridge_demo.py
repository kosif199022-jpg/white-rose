#!/usr/bin/env python3
"""Token-gated queue with pre-authorisation and a kill-switch.

Original code written from scratch for the Living Pen lesson
``whatsapp-personal-bridge.md``. It re-implements the *ideas* of the
owner's ``whatsapp-personal-bridge`` repository (a token-gated queue,
explicit pre-authorisation, an immediate stop that revokes and clears)
in our own words and code -- no code was copied from that repository,
and nothing from it is embedded in the engine.

The pattern, in one sentence: nothing is ever sent on first asking.
A caller must (1) prove who it is with a bearer token, (2) obtain an
explicit prior authorisation, and only then (3) stage work in a queue
that a separate executor drains. A kill-switch revokes the
authorisation *and* empties the queue in a single step.

Run:  python3 whatsapp_bridge_demo.py
"""

from __future__ import annotations

import hashlib
import hmac
import re
import secrets
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone


# ---------------------------------------------------------------- errors
class BridgeError(Exception):
    """An error carrying the HTTP-style status the bridge would return."""

    def __init__(self, status: int, message: str) -> None:
        super().__init__(message)
        self.status = status
        self.message = message


def unauthorized(msg: str = "Unauthorized") -> BridgeError:
    return BridgeError(401, msg)


def forbidden(msg: str = "Automatic sending is not authorized") -> BridgeError:
    return BridgeError(403, msg)


def bad_request(msg: str) -> BridgeError:
    return BridgeError(400, msg)


# ------------------------------------------------------- input handling
def normalize_phone(value: object) -> str:
    """Canonicalise a phone number to E.164-ish ``+<digits>`` form.

    Own re-implementation of the idea in the source repo: strip
    non-digits, map an 11-digit Egyptian ``01…`` number to ``+20…``,
    otherwise require 10-15 digits. Anything else is rejected *before*
    anything is queued.
    """
    digits = re.sub(r"\D", "", str(value or ""))
    if len(digits) == 11 and digits.startswith("01"):
        return "+20" + digits[1:]
    if 10 <= len(digits) <= 15:
        return "+" + digits
    raise bad_request("Invalid phone number")


# ------------------------------------------------------------- the queue
@dataclass
class QueuedItem:
    """One staged job: canonical recipient, trimmed text, id, timestamp."""

    to: str
    message: str
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )


class GatedQueue:
    """A token-gated, pre-authorised queue with a kill-switch.

    State: ``authorized`` starts False (default-deny); ``executor``
    starts ``"disconnected"``; the queue starts empty. The bearer
    token is held only in memory, compared in constant time, and is
    never written to the audit log or to any returned payload.
    """

    def __init__(self, token: str) -> None:
        if not token:
            raise ValueError("BRIDGE_TOKEN is required")
        self._token = token
        self._authorized = False
        self._executor = "disconnected"
        self._queue: list[QueuedItem] = []
        self._audit: list[dict] = []

    # -- internal helpers ------------------------------------------------
    def _now(self) -> str:
        return datetime.now(timezone.utc).isoformat()

    def _log(self, event: str, detail: str = "") -> None:
        # Audit trail: what happened and when -- never *who* (no token).
        self._audit.append({"at": self._now(), "event": event, "detail": detail})

    def _authenticate(self, token: str) -> None:
        # Constant-time compare: a wrong token must not leak, by timing,
        # how close it was to the real one.
        if not isinstance(token, str) or not hmac.compare_digest(token, self._token):
            self._log("auth_denied")
            raise unauthorized()

    # -- control plane ---------------------------------------------------
    def authorize(self, token: str) -> dict:
        """Explicit prior authorisation. This is a *separate* step from
        authenticating: the token proves identity, this call grants
        permission to stage sends. Idempotent."""
        self._authenticate(token)
        self._authorized = True
        self._log("authorized")
        return {"authorized": True, "at": self._now()}

    def stop(self, token: str) -> dict:
        """The kill-switch. One call revokes authorisation AND empties
        the queue, so nothing staged can leak out after the stop."""
        self._authenticate(token)
        self._authorized = False
        cleared = len(self._queue)
        self._queue.clear()
        self._log("stopped", f"cleared={cleared}")
        return {"authorized": False, "queued": 0, "cleared": cleared}

    def status(self, token: str) -> dict:
        """Observable state -- without exposing queue contents or the token."""
        self._authenticate(token)
        return {
            "authorized": self._authorized,
            "queued": len(self._queue),
            "executor": self._executor,
        }

    def set_executor_status(self, status: str) -> None:
        """The executor reports in separately (e.g. 'connected'); the
        bridge tracks whether anyone is actually draining the queue."""
        self._executor = status
        self._log("executor", status)

    # -- data plane ------------------------------------------------------
    def send(self, token: str, to: object, message: object) -> dict:
        """Stage a message. 202 means *queued*, not sent: a separate
        executor drains the queue. Order of checks matters: identity
        first (401), then permission (403), then input validity (400)."""
        self._authenticate(token)
        if not self._authorized:
            self._log("send_denied_not_authorized")
            raise forbidden()
        text = str(message or "").strip()
        if not text:
            raise bad_request("Message is required")
        recipient = normalize_phone(to)  # raises 400 on a bad number
        item = QueuedItem(to=recipient, message=text)
        self._queue.append(item)
        self._log("queued", f"to={recipient} id={item.id[:8]}")
        return {"queued": True, "to": item.to, "message": item.message}

    def pending(self, token: str) -> list[dict]:
        """What the executor reads: the staged items, oldest first."""
        self._authenticate(token)
        return [vars(item) for item in list(self._queue)]

    def claim_next(self, token: str) -> dict | None:
        """The executor takes the oldest item (FIFO). Claiming removes
        it, so a job is never executed twice by two executors."""
        self._authenticate(token)
        if not self._queue:
            return None
        item = self._queue.pop(0)
        self._log("claimed", f"id={item.id[:8]}")
        return vars(item)

    # -- audit -----------------------------------------------------------
    def audit_log(self, token: str) -> list[dict]:
        """Append-only record of control events, for after-the-fact review."""
        self._authenticate(token)
        return list(self._audit)


# ----------------------------------------------------------------- demo
def main() -> None:
    token = "demo-token-" + secrets.token_hex(4)  # demo-only, in memory
    wrong = "not-the-token"
    bridge = GatedQueue(token)

    # 1. Default-deny: a fresh bridge authorises nothing.
    assert bridge.status(token) == {
        "authorized": False,
        "queued": 0,
        "executor": "disconnected",
    }
    print("1. fresh bridge: default-deny (authorized=False, queued=0)")

    # 2. No token at all -> 401; wrong token -> 401 (same answer, no leak).
    for bad in ("", wrong):
        try:
            bridge.status(bad)
            raise AssertionError("unauthenticated call was allowed")
        except BridgeError as exc:
            assert exc.status == 401
    print("2. missing/wrong token -> 401, identical either way")

    # 3. Sending before authorisation -> 403, and nothing is queued.
    try:
        bridge.send(token, "+201000000000", "hello")
        raise AssertionError("send without authorisation was allowed")
    except BridgeError as exc:
        assert exc.status == 403
    assert bridge.status(token)["queued"] == 0
    print("3. send before authorize -> 403, queue still empty")

    # 4. Authorise, then send: 202, number canonicalised, text trimmed.
    bridge.authorize(token)
    result = bridge.send(token, "01000000000", "  hello from the pen  ")
    assert result == {
        "queued": True,
        "to": "+201000000000",
        "message": "hello from the pen",
    }
    assert bridge.status(token)["queued"] == 1
    print("4. authorize -> send: 202, 01000000000 normalised to +201000000000")

    # 5. Invalid input is rejected *before* enqueueing: 400, queue unchanged.
    for bad_to, bad_msg in (("abc", "hi"), ("+201000000000", "   "), ("123", "hi")):
        try:
            bridge.send(token, bad_to, bad_msg)
            raise AssertionError("invalid send was allowed")
        except BridgeError as exc:
            assert exc.status == 400
    assert bridge.status(token)["queued"] == 1
    print("5. bad number / empty message -> 400, queue unchanged (still 1)")

    # 6. The executor drains FIFO and claiming removes the item.
    bridge.set_executor_status("connected")
    bridge.send(token, "+442071234567", "second message")
    first = bridge.claim_next(token)
    assert first is not None and first["message"] == "hello from the pen"
    assert bridge.status(token)["queued"] == 1
    print("6. executor claims FIFO: oldest item first, claimed item removed")

    # 7. Kill-switch: one call revokes authorisation AND clears the queue.
    stopped = bridge.stop(token)
    assert stopped == {"authorized": False, "queued": 0, "cleared": 1}
    assert bridge.status(token) == {
        "authorized": False,
        "queued": 0,
        "executor": "connected",
    }
    print("7. stop: authorized=False AND queue cleared in one step")

    # 8. After the stop, sending is refused again (403) -- the gate stays shut.
    try:
        bridge.send(token, "+201000000000", "too late")
        raise AssertionError("send after stop was allowed")
    except BridgeError as exc:
        assert exc.status == 403
    print("8. send after stop -> 403: the kill-switch stays shut")

    # 9. The audit trail records every control event -- and no token.
    audit = bridge.audit_log(token)
    events = [entry["event"] for entry in audit]
    for expected in ("authorized", "stopped", "queued", "claimed"):
        assert expected in events, f"missing audit event: {expected}"
    blob = str(audit)
    assert token not in blob and wrong not in blob
    assert "auth_denied" in events and "send_denied_not_authorized" in events
    print(f"9. audit trail: {len(audit)} events, token never recorded")

    # 10. Re-authorising after a stop works: the gate can be opened again,
    #     deliberately, by the token holder -- it never re-opens by itself.
    bridge.authorize(token)
    assert bridge.status(token)["authorized"] is True
    assert bridge.status(token)["queued"] == 0  # cleared items stay cleared
    print("10. re-authorize works explicitly; cleared items stay cleared")

    print("\nchecks passed: token-gated queue + pre-authorisation + kill-switch")


if __name__ == "__main__":
    main()
