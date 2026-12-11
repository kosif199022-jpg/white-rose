"""Risk gate for Living Pen plans (Arabic + English).

Re-implements, in living-pen's own code, the portable pattern verified in
the deep analysis of the ``think`` framework (``core/risk_gate.py``):
classify a planned step LOW / MEDIUM / HIGH / CRITICAL from its intent,
description, value and target, and require a human checkpoint for anything
at HIGH or above before it may run.

Only the *pattern* is reused — every line here is original. No code was
copied from any source repository.
"""

from __future__ import annotations

import re
from enum import Enum


class RiskLevel(Enum):
    """Risk levels, lowest to highest."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class CheckpointRequired(Exception):
    """Raised when a step needs a human checkpoint and none was given."""


# ---------------------------------------------------------------------------
# Pattern lists. English patterns are word-boundary regexes; Arabic patterns
# are plain substrings (Arabic has no word boundaries in the same sense).
# ---------------------------------------------------------------------------

# Actions that move money, secrets or identity — always CRITICAL.
_CRITICAL_EN = [
    r"\bpay\b", r"\bpurchase\b", r"\bcheckout\b", r"\bbuy\b",
    r"\bsubscri(be|ption)\b", r"\bcharge\b", r"\bpayment\b",
    r"\bbilling\b", r"\bcard\s*number\b", r"\bcredit\s*card\b",
    r"\botp\b", r"\bone[- ]time\s*password\b", r"\b2fa\b",
    r"\btwo[- ]factor\b", r"\bverification\s*code\b",
    r"\bpassword\b", r"\bsecret\b", r"\bcredential",
    r"\bapi[-_ ]?key\b", r"\btoken\b",
]
_CRITICAL_AR = [
    "شراء", "دفع", "اشتراك", "بطاقة", "كلمة المرور", "كلمة السر",
    "رمز التحقق", "تحقق بخطوتين", "otp", "حساب بنكي",
]

# Actions that destroy work — HIGH.
_DESTRUCTIVE_EN = [
    r"\bdelete\b", r"\bdrop\s+database\b", r"\bformat\b",
    r"\brm\s+-rf\b", r"\bremove\s+permanently\b", r"\berase\b",
    r"\bwipe\b", r"\bdestroy\b", r"\bpurge\b",
]
_DESTRUCTIVE_AR = [
    "حذف", "مسح", "إتلاف", "اتلاف", "تهيئة", "حذف نهائي",
    "إزالة نهائية", "ازالة نهائية",
]

# Bot checks — a human must do them. HIGH.
_BOTCHECK_EN = [r"\bcaptcha\b", r"\bbot\s*check\b", r"\bprove\s+you'?re\s+human\b"]
_BOTCHECK_AR = ["كابتشا", "لست روبوت", "ليست روبوت", "تحقق بشري"]

# A numeric value at or above this (currency units) is a big spend: HIGH.
BIG_SPEND_THRESHOLD = 1000


def _matches(text: str, en_patterns, ar_substrings) -> bool:
    """True if any pattern matches *text* (case-insensitive)."""
    if not text:
        return False
    lowered = text.lower()
    for pattern in en_patterns:
        if re.search(pattern, lowered):
            return True
    return any(word in text for word in ar_substrings)


def classify(text: str) -> RiskLevel:
    """Classify a free-text description of a step."""
    if _matches(text, _CRITICAL_EN, _CRITICAL_AR):
        return RiskLevel.CRITICAL
    if _matches(text, _DESTRUCTIVE_EN, _DESTRUCTIVE_AR):
        return RiskLevel.HIGH
    if _matches(text, _BOTCHECK_EN, _BOTCHECK_AR):
        return RiskLevel.HIGH
    return RiskLevel.LOW


def evaluate_step(intent: str = "", description: str = "",
                  value=None, target: str = "",
                  is_external_send: bool = False) -> RiskLevel:
    """Classify one planned step.

    *intent* / *description* / *target* are matched against the pattern
    lists. A numeric *value* at or above :data:`BIG_SPEND_THRESHOLD` is a
    big spend (HIGH). An external send (publish / message / upload) is at
    least MEDIUM — nothing leaves the pen without a second look.
    """
    haystack = " ".join(part for part in (intent, description, target) if part)
    level = classify(haystack)
    if level is RiskLevel.CRITICAL:
        return level
    if isinstance(value, (int, float)) and value >= BIG_SPEND_THRESHOLD:
        return RiskLevel.HIGH
    if is_external_send and level is RiskLevel.LOW:
        return RiskLevel.MEDIUM
    return level


def require_checkpoint(level: RiskLevel, approved: bool,
                       step_name: str = "step") -> bool:
    """Enforce the checkpoint precondition.

    HIGH and CRITICAL steps need a human approval. Raises
    :class:`CheckpointRequired` when approval is missing; returns True
    when the step may proceed.
    """
    if level in (RiskLevel.HIGH, RiskLevel.CRITICAL) and not approved:
        raise CheckpointRequired(
            f"{step_name}: {level.value} risk needs a human checkpoint"
        )
    return True


def gate_step(intent: str = "", description: str = "", value=None,
              target: str = "", is_external_send: bool = False,
              approved: bool = False,
              step_name: str = "step") -> RiskLevel:
    """Classify a step and enforce its checkpoint in one call.

    Returns the level when the step may proceed; raises
    :class:`CheckpointRequired` otherwise.
    """
    level = evaluate_step(intent, description, value, target,
                          is_external_send)
    require_checkpoint(level, approved, step_name)
    return level
