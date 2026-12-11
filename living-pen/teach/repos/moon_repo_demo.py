#!/usr/bin/env python3
"""Moon repo lesson demo — deterministic audit patterns, rebuilt from scratch.

Re-implements the ideas of the `moon` repo (Arabic AI Audit Operating
System) in our own words: minor-unit money with Arabic-digit parsing and
half-up rounding, three-layer materiality, five-component risk scoring,
ISA 240 journal-entry flags, seeded reproducible sampling, misstatement
aggregation, the ISA 705 opinion path, the engagement state machine,
provenance envelopes, evidence quality, and a hash-chained audit log.

Run: python3 moon_repo_demo.py  -> exit 0, "checks passed".
"""
import hashlib
import re
from datetime import date

CHECKS = []


def check(name, cond):
    assert cond, f"FAILED: {name}"
    CHECKS.append(name)


# ---------------------------------------------------------------- Money
ARABIC_INDIC = "٠١٢٣٤٥٦٧٨٩"
EXTENDED_INDIC = "۰۱۲۳۴۵۶۷۸۹"


def normalize_digits(text):
    out = []
    for ch in text:
        if ch in ARABIC_INDIC:
            out.append(str(ARABIC_INDIC.index(ch)))
        elif ch in EXTENDED_INDIC:
            out.append(str(EXTENDED_INDIC.index(ch)))
        else:
            out.append(ch)
    return "".join(out)


def _round_half_up(numerator, denominator):
    """Round |numerator|/denominator half away from zero (integer math)."""
    assert denominator != 0
    negative = (numerator < 0) != (denominator < 0)
    n, d = abs(numerator), abs(denominator)
    q, r = divmod(n, d)
    if 2 * r >= d:
        q += 1
    return -q if negative else q


class Money:
    """Money in minor units only. exp is fixed at 2; currency is ISO-3."""

    def __init__(self, minor, currency="SAR"):
        assert isinstance(minor, int), "minor must be an int (never float)"
        currency = currency.strip().upper()
        assert re.fullmatch(r"[A-Z]{3}", currency), "currency must be ISO-3"
        self.minor, self.exp, self.currency = minor, 2, currency

    @classmethod
    def zero(cls, currency="SAR"):
        return cls(0, currency)

    @classmethod
    def from_major(cls, value, currency="SAR"):
        text = normalize_digits(str(value).strip())
        text = text.replace("٫", ".").replace("٬", "").replace(",", "")
        text = text.replace("_", "").replace(" ", "")
        m = re.fullmatch(r"([+-]?)(\d+)(?:\.(\d*))?(?:[eE]([+-]?\d+))?", text)
        assert m, f"invalid decimal value: {value!r}"
        sign = -1 if m.group(1) == "-" else 1
        integer, fraction = m.group(2), m.group(3) or ""
        exponent = int(m.group(4) or 0)
        assert abs(exponent) <= 100
        numerator = sign * int(integer + fraction)
        denominator = 10 ** len(fraction)
        if exponent > 0:
            numerator *= 10 ** exponent
        else:
            denominator *= 10 ** (-exponent)
        return cls(_round_half_up(numerator * 100, denominator), currency)

    def _compat(self, other):
        assert isinstance(other, Money) and other.currency == self.currency, \
            f"cannot mix {other.currency} with {self.currency}"

    def add(self, other):
        self._compat(other)
        return Money(self.minor + other.minor, self.currency)

    def subtract(self, other):
        self._compat(other)
        return Money(self.minor - other.minor, self.currency)

    def multiply(self, factor):
        f = Money.from_major(factor, self.currency)
        return Money(_round_half_up(self.minor * f.minor, 100), self.currency)

    def abs(self):
        return Money(abs(self.minor), self.currency)

    def __eq__(self, other):
        return isinstance(other, Money) and self.minor == other.minor \
            and self.currency == other.currency

    def __repr__(self):
        return f"{self.minor / 100:,.2f} {self.currency}"

    @classmethod
    def from_minor_text(cls, text, currency="SAR"):
        """Parse an integer minor-unit string (Arabic digits allowed).

        Mirrors fromMinor's string form: '١٬٢٣٤' -> 1234 minor units.
        """
        cleaned = normalize_digits(str(text).strip()).replace("٬", "").replace(",", "")
        assert re.fullmatch(r"[+-]?\d+", cleaned), \
            f"minor amount must be an integer string: {text!r}"
        return cls(int(cleaned), currency)

    def divide(self, divisor):
        """Divide by a number, truncating toward zero (1000 / 3 -> 333)."""
        assert divisor != 0, "cannot divide by zero"
        q = abs(self.minor) // abs(divisor)
        if (self.minor < 0) != (divisor < 0):
            q = -q
        return Money(q, self.currency)

    def apply_bp(self, bp):
        """Apply basis points: value * bp / 10000, half-up."""
        return Money(_round_half_up(self.minor * bp, 10_000), self.currency)


# --------------------------------------------------------- Materiality
def materiality(base, bp, pm_bp, ctt_bp):
    """Three layers from one base: overall / performance / trivial."""
    overall = base.abs().apply_bp(bp)
    return {
        "overall": overall,
        "performance": overall.apply_bp(pm_bp),
        "trivial": overall.apply_bp(ctt_bp),
        "engine": "moon.materiality.v1",
    }


# -------------------------------------------------------------- Risk
ESTIMATE_TYPES = {"receivable", "inventory", "ppe", "provision"}
HIGH_NATURE = {"revenue", "receivable", "inventory"}


def risk_score(balance, prior, performance, account_type, has_evidence):
    absolute = abs(balance)
    size = min(35, (absolute * 35) // performance) if performance > 0 else 0
    estimate = 15 if account_type in ESTIMATE_TYPES else 4
    if prior is None:
        change = 10
    else:
        change = min(15, (abs(absolute - abs(prior)) * 15) // (abs(prior) or 1))
    evidence_gap = 0 if has_evidence else 25
    nature = 10 if account_type in HIGH_NATURE else 4
    score = min(100, size + estimate + change + evidence_gap + nature)
    return {
        "score": score, "significant_browser": score >= 70,
        "significant_domain": score > 60,
        "breakdown": {"size": size, "estimate": estimate, "change": change,
                      "evidence_gap": evidence_gap, "nature": nature},
    }


def risk_level(score):
    if score < 30:
        return "Low"
    if score < 60:
        return "Medium"
    if score < 80:
        return "High"
    return "Very High"


# --------------------------------------------------- ISA 240 journal tests
def journal_flags(entries, period_end, threshold_minor=1_000_000_000):
    """entries: dicts with id, journal_id, date (YYYY-MM-DD), amount_minor,
    source ('manual'|'system'), reversal (bool). Returns list of flags."""
    flags = []

    def add(entry, rule, detail, severity="medium"):
        flags.append({"id": f"{rule}:{entry['id']}", "entry_id": entry["id"],
                      "rule": rule, "detail": detail, "severity": severity})

    totals = {}
    for e in entries:
        totals[e["journal_id"]] = totals.get(e["journal_id"], 0) + e["amount_minor"]
    for e in entries:
        amount = abs(e["amount_minor"])
        day = date.fromisoformat(e["date"]).weekday()  # Mon=0 .. Sun=6
        if day in (4, 5):  # Friday / Saturday weekend
            add(e, "WEEKEND", "posting on the weekend")
        if e["date"] > period_end:
            add(e, "AFTER_END", "posting after period end", "high")
        if amount >= 5_000_000 and amount % 100_000 == 0:
            add(e, "ROUND", "large round amount", "low")
        if threshold_minor * 9500 // 10000 <= amount < threshold_minor:
            add(e, "THRESHOLD", "just below approval threshold", "high")
        if e["source"] == "manual" and e["reversal"]:
            add(e, "MANUAL_REV", "manual reversed entry", "high")
    for journal_id, net in totals.items():
        if net != 0:
            first = next(e for e in entries if e["journal_id"] == journal_id)
            add(first, "UNBALANCED", f"journal out of balance by {net}", "high")
    return flags


# ------------------------------------------------- Seeded reproducible sample
def _fnv1a(text):
    h = 0x811C9DC5
    for b in text.encode("utf-8"):
        h ^= b
        h = (h * 0x01000193) & 0xFFFFFFFF
    return h


def _xorshift32(seed):
    value = seed or 1

    def rnd():
        nonlocal value
        value ^= (value << 13) & 0xFFFFFFFF
        value ^= value >> 17
        value ^= (value << 5) & 0xFFFFFFFF
        return (value & 0xFFFFFFFF) / 4294967296
    return rnd


def draw_sample(items, size, seed):
    rnd = _xorshift32(_fnv1a(seed))
    keyed = sorted(
        ((rnd(), i, item) for i, item in enumerate(items)),
        key=lambda row: (row[0], row[1]),
    )
    selected = [row[2] for row in keyed[: min(size, len(items))]]
    pop_hash = hashlib.sha256("|".join(map(str, items)).encode()).hexdigest()
    sel_hash = hashlib.sha256(
        f"{seed}|{size}|{pop_hash}".encode()).hexdigest()
    return {"method": "random", "seed": seed, "selected": selected,
            "population_hash": pop_hash, "selection_hash": sel_hash,
            "engine": "moon.sampling.v1"}


# ------------------------------------------- Misstatements + ISA 705 opinion
def evaluate_misstatements(misstatements, trivial_minor, overall_minor):
    relevant = [m for m in misstatements
                if abs(m["amount_minor"]) > trivial_minor and not m["corrected"]]
    aggregate = sum(m["amount_minor"] for m in relevant)
    gross = sum(abs(m["amount_minor"]) for m in relevant)
    return {
        "count": len(relevant),
        "aggregate_minor": aggregate,
        "gross_minor": gross,
        "exceeds_overall": abs(aggregate) > overall_minor,
        "pervasive": any(m.get("pervasive") for m in relevant),
    }


def derive_opinion(evaluation, sufficient, scope, pervasive):
    """scope: 'none' | 'material' | 'pervasive'. Returns (type, label, isa)."""
    if scope == "pervasive" or (not sufficient and pervasive):
        return ("disclaimer", "عدم إبداء رأي", "ISA 705.9")
    if scope == "material" or not sufficient:
        return ("qualified", "رأي متحفظ", "ISA 705.7")
    if evaluation["exceeds_overall"] and (evaluation["pervasive"] or pervasive):
        return ("adverse", "رأي معارض", "ISA 705.8")
    if evaluation["exceeds_overall"]:
        return ("qualified", "رأي متحفظ", "ISA 705.7")
    return ("unmodified", "رأي غير معدّل", "ISA 700")


# ------------------------------------------------- Engagement state machine
TRANSITIONS = {
    "draft": ["acceptance", "on_hold"],
    "acceptance": ["planning", "draft", "on_hold"],
    "planning": ["fieldwork", "draft", "on_hold"],
    "fieldwork": ["review", "on_hold"],
    "review": ["reporting", "fieldwork", "on_hold"],
    "reporting": ["archived", "on_hold"],
    "archived": [],
    "on_hold": ["draft", "acceptance", "planning", "fieldwork",
                "review", "reporting"],
}


class Engagement:
    def __init__(self, client, period_start, period_end, framework="IFRS"):
        assert client.strip(), "client name is required"
        assert period_end > period_start, "period end must be after start"
        assert framework in ("IFRS", "IFRS_SME", "Other")
        self.client, self.framework = client, framework
        self.state, self.revision = "draft", 1
        self.blocked_reason = None

    def can_transition(self, new):
        return new in TRANSITIONS[self.state]

    def transition(self, new):
        assert self.can_transition(new), \
            f"cannot transition from {self.state} to {new}"
        self.state = new
        self.revision += 1

    def hold(self, reason):
        assert self.state != "archived", "cannot hold archived engagement"
        self.state, self.blocked_reason = "on_hold", reason

    def resume(self, previous):
        assert self.state == "on_hold", "engagement is not on hold"
        self.transition(previous)


# ------------------------------------------------- Provenance + evidence
def provenance(source_ids, engine, version, input_hash, actor):
    assert source_ids, "provenance requires at least one source ID"
    assert engine in ("moon", "kosif-v2", "ai")
    assert version.strip() and input_hash.strip() and actor.strip()
    return {"source_ids": list(source_ids), "engine": engine,
            "engine_version": version, "input_hash": input_hash,
            "actor_id": actor, "review_state": "draft"}


def merge_provenance(provenances):
    assert provenances, "cannot merge empty provenance list"
    engines = {p["engine"] for p in provenances}
    assert len(engines) == 1, "cannot merge provenances from different engines"
    sources = list(dict.fromkeys(s for p in provenances for s in p["source_ids"]))
    order = {"draft": 0, "reviewed": 1, "approved": 2}
    min_state = min((p["review_state"] for p in provenances), key=order.get)
    combined = hashlib.sha256(
        "|".join(p["input_hash"] for p in provenances).encode()).hexdigest()
    return {"source_ids": sources, "engine": provenances[0]["engine"],
            "engine_version": provenances[0]["engine_version"],
            "input_hash": combined, "actor_id": provenances[0]["actor_id"],
            "review_state": min_state}


def evidence_quality(relevance, reliability):
    assert 1 <= relevance <= 5 and 1 <= reliability <= 5
    return {"quality": (relevance + reliability) / 2,
            "sufficient": relevance >= 4 and reliability >= 4}


# ------------------------------------------------- Hash-chained audit log
class AuditLog:
    def __init__(self):
        self.records = []

    def append(self, action, target, payload):
        prev = self.records[-1]["hash"] if self.records else "0" * 64
        body = {"seq": len(self.records) + 1, "action": action,
                "target": target,
                "payload_hash": hashlib.sha256(
                    repr(sorted(payload.items())).encode()).hexdigest(),
                "previous_hash": prev}
        digest = hashlib.sha256(repr(sorted(body.items())).encode()).hexdigest()
        self.records.append({**body, "hash": digest})

    def verify(self):
        prev = "0" * 64
        for rec in self.records:
            if rec["previous_hash"] != prev:
                return {"ok": False, "seq": rec["seq"], "reason": "broken chain"}
            body = {k: v for k, v in rec.items() if k != "hash"}
            if hashlib.sha256(repr(sorted(body.items())).encode()).hexdigest() \
                    != rec["hash"]:
                return {"ok": False, "seq": rec["seq"],
                        "reason": "record content changed"}
            prev = rec["hash"]
        return {"ok": True, "count": len(self.records)}


class Calc:
    """Fluent money calculator: chain add/multiply/divide/abs, then result."""

    def __init__(self, money):
        self._value = money

    def add(self, other):
        self._value = self._value.add(other)
        return self

    def multiply(self, factor):
        self._value = self._value.multiply(factor)
        return self

    def divide(self, divisor):
        self._value = self._value.divide(divisor)
        return self

    def abs(self):
        self._value = self._value.abs()
        return self

    def result(self):
        return self._value


def stable_json(value):
    """Canonical JSON: sorted keys, recursive (mirrors the API's stableJson)."""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return repr(value) if isinstance(value, float) else str(value)
    if isinstance(value, str):
        return json_dumps(value)
    if isinstance(value, (list, tuple)):
        return "[" + ",".join(stable_json(v) for v in value) + "]"
    if isinstance(value, dict):
        parts = [json_dumps(str(k)) + ":" + stable_json(value[k])
                 for k in sorted(value, key=str)]
        return "{" + ",".join(parts) + "}"
    raise TypeError(f"not JSON-stable: {type(value)!r}")


def json_dumps(text):
    import json as _json
    return _json.dumps(text, ensure_ascii=False)


def integrity_hash(value):
    """SHA-256 of the canonical JSON (mirrors the API's integrityHash)."""
    return hashlib.sha256(stable_json(value).encode("utf-8")).hexdigest()


class RevisionConflict(Exception):
    pass


class TransitionNotAllowed(Exception):
    pass


def apply_status_change(state, revision, expected_revision, new_state, reason="", now="2025-06-02T00:00:00Z"):
    """Optimistic-concurrency status change (mirrors PUT /engagements/:id/status).

    Returns (new_state, new_revision, blocked_info); raises RevisionConflict
    on a stale expected revision and TransitionNotAllowed on an illegal move.
    """
    if revision != expected_revision:
        raise RevisionConflict(
            f"expected revision {expected_revision}, current is {revision}")
    if new_state not in TRANSITIONS[state]:
        raise TransitionNotAllowed(f"cannot transition from {state} to {new_state}")
    blocked = {"reason": reason, "since": now} if new_state == "on_hold" else None
    return new_state, revision + 1, blocked


def gate_blockers(gate, *, g4_approved=False, g5_approved=False, procedures=(),
                  risks=(), evidence=(), materiality=None, misstatements=()):
    """Computed gate blockers for G5/G6 (mirrors the browser's gateBlockers)."""
    blockers = []
    if gate == "G5":
        if not g4_approved:
            blockers.append("G4 not approved")
        if any(p["status"] != "completed" for p in procedures):
            blockers.append("open procedures remain")
        accepted = {e["risk_code"] for e in evidence if e["accepted"]}
        gaps = [r for r in risks if r["significant"] and r["code"] not in accepted]
        if gaps:
            blockers.append(f"{len(gaps)} significant risks without accepted evidence")
    if gate == "G6":
        if not g5_approved:
            blockers.append("G5 not approved")
        if materiality is None:
            blockers.append("materiality required")
        if any(not m.get("classification") for m in misstatements):
            blockers.append("unclassified misstatement")
    return blockers


def readiness_percent(done, total=8):
    return round(done / total * 100)


def demo_trial_balance():
    """The repo's 13-line demo trial balance (major units), rebuilt here."""
    return [
        ("1101", "bank", 2_500_000, 0), ("1201", "receivables", 1_800_000, 0),
        ("1301", "inventory", 1_450_000, 0), ("1501", "ppe", 3_900_000, 0),
        ("1502", "accum. depreciation", 0, 1_100_000),
        ("2101", "suppliers", 0, 2_100_000),
        ("2201", "murabaha finance", 0, 1_700_000),
        ("2301", "employee benefits provision", 0, 650_000),
        ("3101", "capital", 0, 2_500_000),
        ("3201", "retained earnings", 0, 600_000),
        ("4101", "sales revenue", 0, 7_200_000),
        ("5101", "cost of sales", 4_900_000, 0),
        ("5201", "operating expenses", 1_300_000, 0),
    ]


def demo_journal_population():
    """The repo's demo journal population: 30 journals x 2 lines + 1 orphan.

    Amounts are minor units, exactly as the repo builds them: journal 7 is
    9,700,000 (97% of the 10,000,000 threshold), every 6th journal is
    5,000,000 (large and round), journal 15 is a manual reversal, and
    journal 29 is dated 2026-01-03, after the 2025-12-31 period end.
    """
    accounts = ["1101", "1201", "1301", "2101", "4101", "5101"]
    entries = []
    for index in range(1, 31):
        journal_id = f"JE-{index:03d}"
        day = f"2025-{((index % 12) + 1):02d}-{((index % 25) + 1):02d}"
        if index == 29:
            day = "2026-01-03"
        amount = 9_700_000 if index == 7 else (
            5_000_000 if index % 6 == 0 else 120_000 + index * 17_300)
        source = "manual" if index % 5 == 0 else "system"
        entries.append({"id": f"{journal_id}-D", "journal_id": journal_id,
                        "date": day, "amount_minor": amount,
                        "source": source, "reversal": index == 15})
        entries.append({"id": f"{journal_id}-C", "journal_id": journal_id,
                        "date": day, "amount_minor": -amount,
                        "source": source, "reversal": index == 15})
    entries.append({"id": "JE-999-X", "journal_id": "JE-999",
                    "date": "2025-12-27", "amount_minor": 1_250_000,
                    "source": "manual", "reversal": False})
    return entries


# ------------------------------------------------------------------ checks
def main():
    # 1. Money: Arabic digits + half-up rounding + currency guard
    m = Money.from_major("١٢٬٣٤٥٫٦٧")           # 12,345.67 SAR
    check("arabic parse", m.minor == 1_234_567)
    total = m.add(Money.from_major("100.005"))  # 100.005 -> 100.01 (half-up)
    check("half-up add", total.minor == 1_244_568)  # 12,445.68 SAR
    try:
        m.add(Money(100, "USD"))
        check("currency guard", False)
    except AssertionError as e:
        check("currency guard", "cannot mix" in str(e))
    check("zero/neg", Money.zero().minor == 0 and Money(-5).abs().minor == 5)

    # 2. Materiality: 40,000,000 base, 50bp overall, 75% performance, 5% trivial
    base = Money.from_major("40000000")
    mat = materiality(base, 50, 7500, 500)
    check("overall 200k", mat["overall"].minor == 20_000_000)   # 200,000.00
    check("performance 150k", mat["performance"].minor == 15_000_000)
    check("trivial 10k", mat["trivial"].minor == 1_000_000)     # 10,000.00

    # 3. Risk scoring: revenue 8,000,000, no prior, no evidence, PM 1,500,000
    r = risk_score(800_000_000, None, 150_000_000, "revenue", False)
    check("risk breakdown", r["breakdown"] == {"size": 35, "estimate": 4,
                                                "change": 10, "evidence_gap": 25,
                                                "nature": 10})
    check("risk score 84", r["score"] == 84 and r["significant_browser"])
    r2 = risk_score(800_000_000, None, 150_000_000, "revenue", True)
    check("evidence closes gap", r2["score"] == 59)
    check("risk levels", risk_level(25) == "Low" and risk_level(84) == "Very High")

    # 4. ISA 240 journal flags — one entry per rule
    entries = [
        {"id": "J1", "journal_id": "A", "date": "2025-01-03",
         "amount_minor": 100_000, "source": "system", "reversal": False},  # Fri
        {"id": "J2", "journal_id": "B", "date": "2026-01-05",
         "amount_minor": 200_000, "source": "system", "reversal": False},  # after end
        {"id": "J3", "journal_id": "C", "date": "2025-06-02",
         "amount_minor": 5_000_000, "source": "system", "reversal": False},  # round
        {"id": "J4", "journal_id": "D", "date": "2025-06-02",
         "amount_minor": 960_000_000, "source": "system", "reversal": False},  # 9.6m < 10m
        {"id": "J5", "journal_id": "E", "date": "2025-06-02",
         "amount_minor": 300_000, "source": "manual", "reversal": True},
        {"id": "J6", "journal_id": "F", "date": "2025-06-02",
         "amount_minor": 400_000, "source": "system", "reversal": False},
        {"id": "J7", "journal_id": "F", "date": "2025-06-02",
         "amount_minor": -100_000, "source": "system", "reversal": False},  # unbalanced
    ]
    flags = journal_flags(entries, "2025-12-31", threshold_minor=1_000_000_000)
    rules = {f["rule"] for f in flags}
    check("all six JE rules fire",
          rules == {"WEEKEND", "AFTER_END", "ROUND", "THRESHOLD",
                    "MANUAL_REV", "UNBALANCED"})
    check("threshold is high severity",
          next(f for f in flags if f["rule"] == "THRESHOLD")["severity"] == "high")

    # 5. Seeded sampling is reproducible
    items = [f"item-{i:02d}" for i in range(50)]
    s1 = draw_sample(items, 5, "ENG-2025-A")
    s2 = draw_sample(items, 5, "ENG-2025-A")
    check("same seed same sample", s1["selected"] == s2["selected"]
          and s1["selection_hash"] == s2["selection_hash"])
    s3 = draw_sample(items, 5, "ENG-2025-B")
    check("different seed differs", s3["selected"] != s1["selected"])
    check("sample size", len(s1["selected"]) == 5)

    # 6. Misstatements + opinion path
    mis = [{"amount_minor": 12_000_000, "corrected": False, "pervasive": True},
           {"amount_minor": 6_000_000, "corrected": False},
           {"amount_minor": 400_000, "corrected": False},   # below trivial
           {"amount_minor": 9_000_000, "corrected": True}]  # corrected: ignored
    ev = evaluate_misstatements(mis, trivial_minor=500_000,
                                overall_minor=15_000_000)
    check("relevant count 2", ev["count"] == 2)
    check("aggregate 180k", ev["aggregate_minor"] == 18_000_000)
    check("exceeds overall", ev["exceeds_overall"] is True)
    check("adverse when pervasive",
          derive_opinion(ev, True, "none", False)[0] == "adverse")
    check("disclaimer when insufficient+pervasive",
          derive_opinion(ev, False, "none", True)[0] == "disclaimer")
    check("unmodified when clean",
          derive_opinion(
              evaluate_misstatements([], 500_000, 15_000_000),
              True, "none", False)[0] == "unmodified")

    # 7. Engagement state machine
    eng = Engagement("Acme Co", date(2025, 1, 1), date(2025, 12, 31))
    for nxt in ("acceptance", "planning", "fieldwork", "review",
                "reporting", "archived"):
        eng.transition(nxt)
    check("archived terminal", eng.state == "archived" and eng.revision == 7)
    try:
        eng.transition("draft")
        check("archived cannot move", False)
    except AssertionError:
        check("archived cannot move", True)
    eng2 = Engagement("Beta LLC", date(2025, 1, 1), date(2025, 12, 31))
    eng2.hold("waiting for client data")
    check("hold stores reason", eng2.blocked_reason == "waiting for client data")
    eng2.resume("draft")
    check("resume works", eng2.state == "draft")

    # 8. Provenance merge keeps the minimum review state
    p1 = provenance(["TB-1"], "moon", "1.0", "hash-a", "auditor-1")
    p2 = provenance(["TB-2", "TB-1"], "moon", "1.0", "hash-b", "auditor-1")
    p2["review_state"] = "reviewed"
    merged = merge_provenance([p1, p2])
    check("merged sources deduped", merged["source_ids"] == ["TB-1", "TB-2"])
    check("merged state is minimum", merged["review_state"] == "draft")
    try:
        merge_provenance([p1, provenance(["X"], "ai", "1.0", "h", "a")])
        check("cross-engine merge refused", False)
    except AssertionError:
        check("cross-engine merge refused", True)

    # 9. Evidence quality: mean is not the verdict
    check("sufficient evidence", evidence_quality(5, 4)["sufficient"] is True)
    check("mean 4 but insufficient", evidence_quality(3, 5)["sufficient"] is False
          and evidence_quality(3, 5)["quality"] == 4.0)

    # 10. Hash-chained log detects tampering at the right record
    log = AuditLog()
    log.append("TB_IMPORTED", "eng-1", {"lines": 42})
    log.append("RISK_ASSESSED", "eng-1", {"risks": 5})
    log.append("GATE_APPROVED", "eng-1", {"gate": "G2"})
    check("log verifies", log.verify()["ok"] is True
          and log.verify()["count"] == 3)
    log.records[1]["action"] = "RISK_EDITED"  # tamper
    bad = log.verify()
    check("tamper detected at seq 2",
          bad["ok"] is False and bad["seq"] == 2
          and bad["reason"] == "record content changed")

    # 11. The repo's own demo file, rebuilt and verified end to end
    tb_lines = demo_trial_balance()
    debit = sum(Money.from_major(d).minor for _, _, d, _ in tb_lines)
    credit = sum(Money.from_major(c).minor for _, _, _, c in tb_lines)
    check("demo TB balanced 15.85m",
          debit == credit == 1_585_000_000)  # 15,850,000.00 each side
    revenue = Money.from_major(7_200_000)
    demo_mat = materiality(revenue, 75, 6500, 400)
    check("demo materiality 54k/35.1k/2.16k",
          demo_mat["overall"].minor == 5_400_000
          and demo_mat["performance"].minor == 3_510_000
          and demo_mat["trivial"].minor == 216_000)
    population = demo_journal_population()
    check("demo population 61 entries", len(population) == 61)
    demo_flags = journal_flags(population, "2025-12-31", threshold_minor=10_000_000)
    demo_rules = {f["rule"] for f in demo_flags}
    check("demo population trips all six JE rules",
          demo_rules == {"WEEKEND", "AFTER_END", "ROUND", "THRESHOLD",
                         "MANUAL_REV", "UNBALANCED"})
    check("orphan JE-999 unbalanced by 12500",
          next(f for f in demo_flags if f["rule"] == "UNBALANCED")["detail"]
          == "journal out of balance by 1250000")
    demo_mis = [{"amount_minor": 8_500_000, "corrected": False,
                 "pervasive": False, "classification": "factual"}]
    demo_ev = evaluate_misstatements(demo_mis, trivial_minor=216_000,
                                     overall_minor=5_400_000)
    check("demo opinion is qualified, not adverse",
          derive_opinion(demo_ev, True, "none", False)[0] == "qualified")

    # 12. Canonical JSON + integrity hash: key order must not matter
    a = {"b": 2, "a": {"y": 1, "x": [3, 1]}}
    b = {"a": {"x": [3, 1], "y": 1}, "b": 2}
    check("stable JSON ignores key order", stable_json(a) == stable_json(b))
    check("integrity hash order-insensitive",
          integrity_hash(a) == integrity_hash(b))
    check("integrity hash value-sensitive",
          integrity_hash({"a": 1}) != integrity_hash({"a": 2}))
    check("integrity hash is sha256 hex",
          len(integrity_hash(a)) == 64
          and integrity_hash({"a": 1}) == hashlib.sha256(
              b'{"a":1}').hexdigest())

    # 13. Optimistic concurrency on the status route
    state, rev, blocked = apply_status_change("draft", 3, 3, "acceptance")
    check("status change bumps revision",
          (state, rev, blocked) == ("acceptance", 4, None))
    try:
        apply_status_change("acceptance", 4, 3, "planning")
        check("stale revision rejected", False)
    except RevisionConflict as e:
        check("stale revision rejected", "expected revision 3" in str(e))
    try:
        apply_status_change("archived", 7, 7, "draft")
        check("illegal transition rejected", False)
    except TransitionNotAllowed:
        check("illegal transition rejected", True)
    _, _, held = apply_status_change("fieldwork", 5, 5, "on_hold",
                                     reason="waiting for client data")
    check("hold stores reason and time",
          held == {"reason": "waiting for client data",
                   "since": "2025-06-02T00:00:00Z"})

    # 14. Money extras from the test suite: divide truncates, chain, minor text
    check("divide truncates toward zero",
          Money(1000).divide(3).minor == 333)
    chained = Calc(Money(10000)).add(Money(5000)) \
        .multiply(2).divide(2).result()
    check("calculator chain 10000 -> 15000", chained.minor == 15000)
    check("arabic minor text", Money.from_minor_text("١٬٢٣٤").minor == 1234)
    check("chained abs",
          Calc(Money(-10000)).abs().result().minor == 10000)

    # 15. Gate blockers G5/G6 and readiness percent
    risks = [{"code": "R1", "significant": True},
             {"code": "R2", "significant": False}]
    procs = [{"status": "completed"}, {"status": "planned"}]
    ev_ok = [{"risk_code": "R1", "accepted": True}]
    check("G5 blocked by open procedure",
          gate_blockers("G5", g4_approved=True, procedures=procs,
                        risks=risks, evidence=ev_ok)
          == ["open procedures remain"])
    check("G5 blocked by evidence gap",
          gate_blockers("G5", g4_approved=True,
                        procedures=[{"status": "completed"}],
                        risks=risks, evidence=[])
          == ["1 significant risks without accepted evidence"])
    check("G5 clear when covered",
          gate_blockers("G5", g4_approved=True,
                        procedures=[{"status": "completed"}],
                        risks=risks, evidence=ev_ok) == [])
    check("G6 blocked by unclassified misstatement",
          gate_blockers("G6", g5_approved=True,
                        materiality=demo_mat,
                        misstatements=[{"amount_minor": 1}])
          == ["unclassified misstatement"])
    check("G6 clear when classified",
          gate_blockers("G6", g5_approved=True, materiality=demo_mat,
                        misstatements=demo_mis) == [])
    check("readiness percent", readiness_percent(3) == 38
          and readiness_percent(8) == 100)

    print(f"checks passed ({len(CHECKS)} checks)")


if __name__ == "__main__":
    main()
