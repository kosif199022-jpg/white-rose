"""SEE repo lesson demo — governance patterns re-implemented from scratch.

Patterns distilled (in our own words) from the SEE audit OS repo:
integer minor-unit trial balance, guarded lifecycle tables with named
blockers, append-only event log, evidence trace graph, readiness score,
score-band risk severity, role-based access. No repo code is copied.
Run: python3 see_repo_demo.py  -> exit 0, all checks pass.
"""

# --- Rule 2/3: trial balance in integer minor units -------------------------
def validate_trial_balance(lines):
    """lines: list of (code, name, debit_minor, credit_minor) ints."""
    debit = sum(d for _, _, d, _ in lines)
    credit = sum(c for _, _, _, c in lines)
    return {
        "balanced": debit == credit,
        "debit_minor": debit,
        "credit_minor": credit,
        "difference_minor": debit - credit,
    }


# --- Rules 4/5/6/7: guarded lifecycle tables --------------------------------
ENGAGEMENT_NEXT = {
    "draft": ["acceptance", "on_hold"],
    "acceptance": ["planning", "on_hold"],
    "planning": ["fieldwork", "on_hold"],
    "fieldwork": ["review", "on_hold"],
    "review": ["reporting", "fieldwork", "on_hold"],
    "reporting": ["archived", "review", "on_hold"],
    "archived": [],
    "on_hold": ["acceptance", "planning", "fieldwork", "review", "reporting"],
}
ARCHIVE_PREREQUISITES = [
    "REPORT_APPROVED",
    "EVIDENCE_SUFFICIENT",
    "OPEN_REVIEW_NOTES_ZERO",
    "OPEN_HIGH_RISKS_ZERO",
]
WORKPAPER_NEXT = {
    "draft": ["prepared"],
    "prepared": ["reviewer_open"],
    "reviewer_open": ["cleared", "draft"],
    "cleared": ["approved", "reviewer_open"],
    "approved": ["locked"],
    "locked": [],
}


def transition_engagement(frm, to, role, prerequisites=(), reason=""):
    """Returns (allowed, blockers)."""
    if frm == "archived":
        return False, ["ARCHIVE_IMMUTABLE"]
    if to not in ENGAGEMENT_NEXT[frm]:
        return False, ["ENGAGEMENT_INVALID_TRANSITION"]
    if to == "archived":
        blockers = []
        if role != "partner":
            blockers.append("ARCHIVE_PARTNER_REQUIRED")
        for p in ARCHIVE_PREREQUISITES:
            if p not in prerequisites:
                blockers.append("MISSING_" + p)
        return (not blockers), blockers
    if frm == "on_hold" and not reason.strip():
        return False, ["RESUME_REASON_REQUIRED"]
    return True, []


def transition_workpaper(frm, to, role):
    """Returns (allowed, blockers, requires_new_version)."""
    if frm in ("approved", "locked") and to == "draft":
        return False, ["WORKPAPER_NEW_VERSION_REQUIRED"], True
    if to not in WORKPAPER_NEXT[frm]:
        return False, ["WORKPAPER_INVALID_TRANSITION"], False
    if to in ("reviewer_open", "approved", "locked") and role == "ai_agent":
        return False, ["HUMAN_REVIEW_REQUIRED"], False
    if to == "approved" and role not in ("partner", "manager", "quality_reviewer"):
        return False, ["WORKPAPER_APPROVER_REQUIRED"], False
    if to == "locked" and role != "partner":
        return False, ["WORKPAPER_LOCK_PARTNER_REQUIRED"], False
    return True, [], False


# --- Rule 10: append-only event log ------------------------------------------
class AppendOnlyLog:
    def __init__(self):
        self._events = []

    def append(self, actor, action, target, timestamp):
        event = {"actor": actor, "action": action,
                 "target": target, "timestamp": timestamp}
        self._events.append(event)
        return event

    def events(self):
        return list(self._events)  # a copy, never the live list


# --- Rules 13/14: evidence trace graph + provenance --------------------------
class EvidenceGraph:
    def __init__(self):
        self.nodes = {}
        self.edges = []

    def add_node(self, node_id, kind, label):
        self.nodes[node_id] = {"id": node_id, "type": kind, "label": label}

    def link(self, frm, to, relation):
        self.edges.append({"from": frm, "to": to, "relation": relation})

    def trace(self, node_id):
        return [e for e in self.edges
                if e["from"] == node_id or e["to"] == node_id]


def provenance(source_ids, engine, engine_version, input_hash):
    return {"sourceIds": list(source_ids), "engine": engine,
            "engineVersion": engine_version, "inputHash": input_hash}


# --- Rule 15: readiness score from named checks ------------------------------
def readiness_score(checks):
    """checks: dict name -> bool. Returns (score_percent, failed_names)."""
    failed = [k for k, v in checks.items() if not v]
    score = round((len(checks) - len(failed)) / len(checks) * 100) if checks else 0
    return score, failed


# --- Rule 17: risk severity from explicit score bands ------------------------
def risk_severity(score):
    if score >= 80:
        return "HIGH"
    if score >= 50:
        return "MEDIUM"
    return "LOW"


# --- Rule 16: role-based access ----------------------------------------------
def can_access(role, action):
    if role == "partner":
        return True
    if action == "view":
        return True
    return role != "client"


# --- Rule 21: money parsing to integer minor units ---------------------------
ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "0123456789" * 2)


def parse_money_minor(value, decimals=2):
    """Parse Arabic/Western money text to integer minor units (no float).

    Parentheses mean negative; the last separator is the decimal point
    only when its suffix fits the decimals; thousands separators are
    dropped. Returns an int (bigint-style in Python).
    """
    if isinstance(value, int):
        return value
    if value is None or str(value).strip() == "":
        return 0
    raw = str(value).translate(ARABIC_DIGITS).strip()
    negative = False
    if raw.startswith("(") and raw.endswith(")"):
        negative = True
        raw = raw[1:-1]
    raw = raw.replace(" ", "").replace("\u00a0", "")
    raw = raw.replace("٬", ",").replace("٫", ".")
    raw = "".join(ch for ch in raw if ch.isdigit() or ch in ",.-")
    if raw.startswith("-"):
        negative = not negative
        raw = raw[1:]
    if not raw:
        return 0
    last_comma, last_dot = raw.rfind(","), raw.rfind(".")
    sep = max(last_comma, last_dot)
    integer_part, fraction_part = raw, ""
    if sep >= 0:
        suffix = raw[sep + 1:]
        if 0 < len(suffix) <= decimals:
            integer_part, fraction_part = raw[:sep], suffix
    integer_part = "".join(ch for ch in integer_part if ch.isdigit()) or "0"
    fraction_part = (fraction_part + "0" * decimals)[:decimals]
    minor = int(integer_part) * (10 ** decimals) + int(fraction_part or "0")
    return -minor if negative else minor


# --- Rule 22: canonical text normalization before matching -------------------
def normalize_audit_text(value):
    text = str(value or "").translate(ARABIC_DIGITS).strip().lower()
    for src in "أإآ":
        text = text.replace(src, "ا")
    text = text.replace("ة", "ه").replace("ى", "ي")
    text = "".join(ch for ch in text if not ("\u064b" <= ch <= "\u065f" or ch == "\u0670"))
    return " ".join(text.split())


# --- Rule 23: keyword classification is an indicator, first rule wins -------
CLASSIFICATION_RULES = [
    ("cash_and_banks", "debit", ["نقد", "صندوق", "بنك", "cash", "bank"],
     ["IAS 7"], ["الوجود", "الحقوق والالتزامات", "العرض"]),
    ("receivables", "debit", ["عملاء", "ذمم مدينه", "مدين", "receivable"],
     ["IFRS 9"], ["الوجود", "التقييم", "القطع", "الحقوق"]),
    ("revenue", "credit", ["ايراد", "مبيعات", "revenue", "sales"],
     ["IFRS 15"], ["الحدوث", "الاكتمال", "الدقة", "القطع", "التصنيف"]),
    ("equity", "credit", ["راس المال", "احتياطي", "ارباح مبقاه", "equity", "capital"],
     ["IAS 1"], ["الوجود", "الاكتمال", "العرض"]),
]


def classify_account(code, name, debit_minor, credit_minor):
    text = normalize_audit_text(f"{code or ''} {name}")
    for category, normal, keywords, standards, assertions in CLASSIFICATION_RULES:
        matched = [k for k in keywords if normalize_audit_text(k) in text]
        if matched:
            return {"category": category, "normalBalance": normal,
                    "standards": standards, "assertions": assertions,
                    "matchedSignals": matched, "authority": "indicator"}
    if debit_minor > 0 and credit_minor == 0:
        balance = "debit"
    elif credit_minor > 0 and debit_minor == 0:
        balance = "credit"
    else:
        balance = "mixed"
    return {"category": "unclassified", "normalBalance": balance,
            "standards": [], "assertions": [], "matchedSignals": [],
            "authority": "indicator"}


# --- Rule 24: seeded sampling is reproducible --------------------------------
def _seeded_random(seed):
    state = seed & 0xFFFFFFFF

    def nxt():
        nonlocal state
        state = (state + 0x6D2B79F5) & 0xFFFFFFFF
        value = state
        value = ((value ^ (value >> 15)) * (value | 1)) & 0xFFFFFFFF
        value ^= value + ((value ^ (value >> 7)) * (value | 61) & 0xFFFFFFFF)
        value &= 0xFFFFFFFF
        return ((value ^ (value >> 14)) & 0xFFFFFFFF) / 4294967296
    return nxt


def select_sample(population_ids, method, size, seed, amounts_minor=None):
    if size < 1 or size > len(population_ids):
        raise ValueError("size must fit the population")
    if len(set(population_ids)) != len(population_ids):
        raise ValueError("population ids must be unique")
    if method == "random":
        rnd = _seeded_random(seed)
        pool = list(population_ids)
        for i in range(len(pool) - 1, 0, -1):
            j = int(rnd() * (i + 1))
            pool[i], pool[j] = pool[j], pool[i]
        return pool[:size]
    if method == "systematic":
        interval = len(population_ids) / size
        start = _seeded_random(seed)() * interval
        selected = []
        for i in range(size):
            idx = min(len(population_ids) - 1, int(start + i * interval))
            if population_ids[idx] not in selected:
                selected.append(population_ids[idx])
        for pid in population_ids:
            if len(selected) >= size:
                break
            if pid not in selected:
                selected.append(pid)
        return selected
    if method == "mus" and amounts_minor:
        weighted = [(pid, amounts_minor.get(pid, 0))
                    for pid in population_ids if amounts_minor.get(pid, 0) > 0]
        if weighted:
            total = sum(a for _, a in weighted)
            interval = total // size
            if interval > 0:
                start = int(_seeded_random(seed)() * interval)
                selected, cumulative, target, ti = [], 0, start, 0
                for pid, amount in weighted:
                    cumulative += amount
                    while ti < size and cumulative > target:
                        if pid not in selected:
                            selected.append(pid)
                        ti += 1
                        target = start + interval * ti
                    if ti >= size:
                        break
                for pid in population_ids:
                    if len(selected) >= size:
                        break
                    if pid not in selected:
                        selected.append(pid)
                return selected[:size]
    return select_sample(population_ids, "systematic", size, seed)


# --- Rule 25: journal signals are indicators, never conclusions --------------
def analyze_journal_entry(entry, period_end=None, low_frequency_users=(),
                          weekend_days=(5, 6)):
    signals = []
    if entry.get("is_manual") is True:
        signals.append(("MANUAL_ENTRY", "attention"))
    amount = max(abs(entry.get("debit_minor", 0)), abs(entry.get("credit_minor", 0)))
    if amount >= 100000 and amount % 10000 == 0:
        signals.append(("ROUNDED_AMOUNT", "attention"))
    date = entry.get("entry_date")
    if date and period_end and date == period_end:
        signals.append(("PERIOD_END", "high"))
    if date:
        import datetime
        day = datetime.date.fromisoformat(date).weekday()  # Mon=0..Sun=6
        # repo weekend days are JS getUTCDay: 5=Fri, 6=Sat -> weekday()+1 mod 7
        js_day = (day + 1) % 7
        if js_day in weekend_days:
            signals.append(("WEEKEND_ENTRY", "attention"))
    if entry.get("user_name") and entry["user_name"] in low_frequency_users:
        signals.append(("LOW_FREQUENCY_USER", "attention"))
    return {"signals": signals, "authority": "indicator",
            "engineVersion": "SEE-JOURNAL-v1"}


# --- Rule 26: weighted readiness (SEE-READINESS-v1) --------------------------
def weighted_readiness(tb_balanced, unmapped, unapproved_materiality,
                       open_high_risks, open_pbc, open_review_notes,
                       open_findings, evidence_count, report_approved):
    blockers = []
    if not tb_balanced:
        blockers.append("TB_NOT_BALANCED")
    if unmapped > 0:
        blockers.append("UNMAPPED_ACCOUNTS")
    if unapproved_materiality > 0:
        blockers.append("MATERIALITY_NOT_APPROVED")
    if open_high_risks > 0:
        blockers.append("OPEN_HIGH_RISKS")
    if open_pbc > 0:
        blockers.append("PBC_INCOMPLETE")
    if open_review_notes > 0:
        blockers.append("OPEN_REVIEW_NOTES")
    if open_findings > 0:
        blockers.append("OPEN_FINDINGS")
    if evidence_count == 0:
        blockers.append("NO_EVIDENCE")
    score = 100
    if not tb_balanced:
        score -= 30
    score -= min(20, unmapped * 4)
    if unapproved_materiality > 0:
        score -= 10
    score -= min(20, open_high_risks * 10)
    score -= min(10, open_pbc * 2)
    score -= min(10, open_review_notes * 2)
    score = max(0, min(100, score))
    professional = list(blockers)
    if not report_approved:
        blockers.append("REPORT_NOT_APPROVED")
    label = ("blocked" if not tb_balanced else
             "in_progress" if professional else "ready_for_human_review")
    return {"score": score, "label": label,
            "readyForArchive": not professional and report_approved,
            "blockers": blockers, "method": "SEE-READINESS-v1"}


# --- Rule 28: ten audit rounds A01-A10 ---------------------------------------
AUDIT_ROUNDS = ["A01", "A02", "A03", "A04", "A05", "A06", "A07", "A08",
                "A09", "A10"]


def validate_round_decision(status, actor_role, actor, rationale):
    blockers = []
    if not actor.strip():
        blockers.append("ROUND_ACTOR_REQUIRED")
    if actor_role in ("ai_agent", "client"):
        blockers.append("ROUND_HUMAN_REQUIRED")
    if status == "complete" and not rationale.strip():
        blockers.append("ROUND_COMPLETION_RATIONALE_REQUIRED")
    return (not blockers), blockers


# --- Rule 31/32: report approval gate + trace health -------------------------
def can_approve_report(actor_role, professional_blockers):
    if actor_role != "partner":
        return False, ["REPORT_PARTNER_APPROVAL_REQUIRED"]
    if professional_blockers:
        return False, ["REPORT_APPROVAL_BLOCKED"]
    return True, []


def trace_health(evidence_count, linked_count):
    linked = min(evidence_count, linked_count)
    return {"evidence": evidence_count, "linked": linked,
            "gaps": max(0, evidence_count - linked)}


# --- Rule 27: materiality + risk score (deterministic formulas) --------------
def calculate_materiality(benchmark_minor, basis_points):
    if not (1 <= basis_points <= 10000):
        raise ValueError("basisPoints must be 1..10000")
    return {"amount": benchmark_minor * basis_points // 10000,
            "version": "SEE-MATERIALITY-v2"}


def score_risk(likelihood, magnitude, control_reliance, rationale):
    for v in (likelihood, magnitude, control_reliance):
        if not (1 <= v <= 5):
            raise ValueError("risk inputs must be 1..5")
    if not rationale.strip():
        raise ValueError("risk rationale is required")
    score = max(0, min(100, likelihood * magnitude * 5 - (control_reliance - 1) * 10))
    level = "high" if score >= 75 else "medium" if score >= 40 else "low"
    return {"score": score, "level": level, "version": "SEE-RISK-v1"}


def main():
    # Trial balance: balanced, then one line changed -> exact difference.
    lines = [("101", "Cash", 150000, 0), ("201", "Payables", 0, 90000),
             ("301", "Capital", 0, 60000), ("401", "Revenue", 0, 0)]
    r = validate_trial_balance(lines)
    assert r["balanced"] and r["debit_minor"] == 150000
    assert r["credit_minor"] == 150000 and r["difference_minor"] == 0
    lines2 = [("101", "Cash", 150001, 0), ("201", "Payables", 0, 90000),
              ("301", "Capital", 0, 60000)]
    r2 = validate_trial_balance(lines2)
    assert not r2["balanced"] and r2["difference_minor"] == 1

    # Guarded transitions.
    ok, blockers = transition_engagement("draft", "review", "partner")
    assert not ok and blockers == ["ENGAGEMENT_INVALID_TRANSITION"]
    ok, blockers = transition_engagement("reporting", "archived", "manager",
                                         ARCHIVE_PREREQUISITES)
    assert not ok and blockers == ["ARCHIVE_PARTNER_REQUIRED"]
    ok, blockers = transition_engagement("reporting", "archived", "partner",
                                         ["REPORT_APPROVED"])
    assert not ok and len(blockers) == 3
    assert "MISSING_EVIDENCE_SUFFICIENT" in blockers
    ok, blockers = transition_engagement("reporting", "archived", "partner",
                                         ARCHIVE_PREREQUISITES)
    assert ok and blockers == []
    ok, blockers = transition_engagement("archived", "review", "partner")
    assert not ok and blockers == ["ARCHIVE_IMMUTABLE"]
    ok, blockers = transition_engagement("on_hold", "planning", "partner")
    assert not ok and blockers == ["RESUME_REASON_REQUIRED"]

    # No silent mutation of approved records: new version required.
    ok, blockers, new_version = transition_workpaper("approved", "draft", "partner")
    assert not ok and blockers == ["WORKPAPER_NEW_VERSION_REQUIRED"] and new_version
    # Human gate: AI agent cannot approve or lock.
    ok, blockers, _ = transition_workpaper("cleared", "approved", "ai_agent")
    assert not ok and blockers == ["HUMAN_REVIEW_REQUIRED"]
    ok, blockers, _ = transition_workpaper("cleared", "approved", "manager")
    assert ok
    ok, blockers, _ = transition_workpaper("approved", "locked", "manager")
    assert not ok and blockers == ["WORKPAPER_LOCK_PARTNER_REQUIRED"]
    ok, blockers, _ = transition_workpaper("approved", "locked", "partner")
    assert ok

    # Append-only log: readers get a copy; nothing is edited or deleted.
    log = AppendOnlyLog()
    log.append("partner-1", "APPROVE_REPORT", "report-7", "2026-12-02T18:00:00Z")
    log.append("manager-2", "CLOSE_RISK", "risk-3", "2026-12-02T18:05:00Z")
    snapshot = log.events()
    snapshot.clear()
    assert len(log.events()) == 2
    assert log.events()[0]["action"] == "APPROVE_REPORT"

    # Evidence graph trace.
    graph = EvidenceGraph()
    for nid, kind, label in [("doc-1", "document", "Bank statement"),
                             ("acc-1", "account", "Cash 101"),
                             ("risk-1", "risk", "Cash existence"),
                             ("proc-1", "procedure", "Bank confirmation"),
                             ("find-1", "finding", "Unreconciled item")]:
        graph.add_node(nid, kind, label)
    graph.link("doc-1", "acc-1", "supports")
    graph.link("acc-1", "risk-1", "exposes")
    graph.link("risk-1", "proc-1", "tested_by")
    graph.link("proc-1", "find-1", "produced")
    traced = graph.trace("risk-1")
    assert len(traced) == 2
    assert {e["relation"] for e in traced} == {"exposes", "tested_by"}

    # Provenance + readiness + severity + RBAC.
    prov = provenance(["doc-1"], "trial-balance-engine", "1.4.0", "sha256:abc123")
    assert prov["engineVersion"] == "1.4.0" and prov["inputHash"] == "sha256:abc123"
    score, failed = readiness_score({"evidence_complete": True,
                                     "findings_reviewed": True,
                                     "quality_approved": False})
    assert score == 67 and failed == ["quality_approved"]
    assert risk_severity(95) == "HIGH" and risk_severity(80) == "HIGH"
    assert risk_severity(79) == "MEDIUM" and risk_severity(10) == "LOW"
    assert can_access("partner", "approve")
    assert can_access("client", "view") and not can_access("client", "approve")
    assert can_access("auditor", "edit")

    # Rule 21: money parsing — Arabic digits, parentheses, last separator.
    assert parse_money_minor("١٬٢٣٤٫٥٠") == 123450
    assert parse_money_minor("(1,250.25)") == -125025
    assert parse_money_minor("1,250") == 125000
    assert parse_money_minor("1250,25") == 125025
    assert parse_money_minor("") == 0

    # Rule 22: canonical text — hamza/alef, ta marbuta, diacritics, digits.
    assert normalize_audit_text("  إيرادات ٢٠٢٦  ") == "ايرادات 2026"
    assert normalize_audit_text("ذِمَم مَدينة") == "ذمم مدينه"

    # Rule 23: classification is an indicator; first matching rule wins.
    c = classify_account("1101", "البنك الرئيسي", 10000, 0)
    assert c["category"] == "cash_and_banks" and "IAS 7" in c["standards"]
    assert "الوجود" in c["assertions"] and c["authority"] == "indicator"
    c2 = classify_account("9999", "حساب غامض", 500, 0)
    assert c2["category"] == "unclassified" and c2["normalBalance"] == "debit"
    assert classify_account("4100", "إيرادات المبيعات", 0, 250000)["category"] == "revenue"

    # Rule 24: seeded sampling is reproducible; MUS falls back without amounts.
    pop = ["1", "2", "3", "4", "5"]
    a = select_sample(pop, "random", 3, 380019)
    b = select_sample(pop, "random", 3, 380019)
    assert a == b and len(set(a)) == 3
    s = select_sample(["a", "b", "c", "d", "e", "f"], "systematic", 3, 7)
    assert len(s) == 3 and len(set(s)) == 3
    m = select_sample(pop, "mus", 2, 380019,
                      {"1": 1000, "2": 2000, "3": 3000, "4": 4000, "5": 5000})
    assert len(m) == 2 and len(set(m)) == 2
    try:
        select_sample(pop, "random", 9, 1)
        raise AssertionError("oversized sample must fail")
    except ValueError:
        pass

    # Rule 25: journal signals — deterministic indicators, not conclusions.
    entry = {"id": "JE-1", "entry_date": "2026-12-31", "debit_minor": 500000,
             "credit_minor": 0, "is_manual": True, "user_name": "rare-user"}
    j1 = analyze_journal_entry(entry, period_end="2026-12-31",
                               low_frequency_users=["rare-user"])
    j2 = analyze_journal_entry(entry, period_end="2026-12-31",
                               low_frequency_users=["rare-user"])
    assert j1 == j2 and j1["authority"] == "indicator"
    codes = {code for code, _ in j1["signals"]}
    assert {"MANUAL_ENTRY", "ROUNDED_AMOUNT", "PERIOD_END",
            "LOW_FREQUENCY_USER"} <= codes
    sat = analyze_journal_entry({"id": "JE-2", "entry_date": "2026-09-05",
                                 "debit_minor": 100, "credit_minor": 0}, {})
    assert ("WEEKEND_ENTRY", "attention") in sat["signals"]  # 2026-09-05 is Sat
    nodate = analyze_journal_entry({"id": "JE-3", "debit_minor": 100,
                                    "credit_minor": 0}, {})
    assert not any(code == "WEEKEND_ENTRY" for code, _ in nodate["signals"])

    # Rule 26: weighted readiness — fixed weights, named blockers.
    r = weighted_readiness(True, 0, 0, 1, 2, 0, 0, 3, False)
    assert r["score"] == 86 and not r["readyForArchive"]
    assert r["blockers"] == ["OPEN_HIGH_RISKS", "PBC_INCOMPLETE",
                             "REPORT_NOT_APPROVED"]
    assert r["method"] == "SEE-READINESS-v1"
    r2 = weighted_readiness(False, 0, 0, 0, 0, 0, 0, 1, False)
    assert r2["label"] == "blocked" and r2["score"] == 70
    r3 = weighted_readiness(True, 0, 0, 0, 0, 0, 0, 2, True)
    assert r3["label"] == "ready_for_human_review" and r3["readyForArchive"]
    assert r3["score"] == 100 and r3["blockers"] == []

    # Rule 27: materiality v2 + risk score formulas.
    assert calculate_materiality(10_000_000, 500)["amount"] == 500_000
    assert calculate_materiality(10_000_000, 500)["version"] == "SEE-MATERIALITY-v2"
    risk = score_risk(4, 5, 2, "Revenue recognition complexity")
    assert risk["score"] == 90 and risk["level"] == "high"
    assert score_risk(1, 1, 5, "trivial")["level"] == "low"

    # Rule 28: ten rounds, human-only completion with rationale.
    assert AUDIT_ROUNDS == ["A01", "A02", "A03", "A04", "A05", "A06", "A07",
                            "A08", "A09", "A10"]
    ok, blk = validate_round_decision("complete", "ai_agent", "see-council", "done")
    assert not ok and "ROUND_HUMAN_REQUIRED" in blk
    ok, blk = validate_round_decision("complete", "manager", "pilot-manager", "")
    assert not ok and "ROUND_COMPLETION_RATIONALE_REQUIRED" in blk
    ok, blk = validate_round_decision("complete", "manager", "pilot-manager",
                                      "Gate evidence reviewed.")
    assert ok

    # Rules 31/32: report approval gate + trace health gaps.
    ok, blk = can_approve_report("manager", [])
    assert not ok and blk == ["REPORT_PARTNER_APPROVAL_REQUIRED"]
    ok, blk = can_approve_report("partner", ["OPEN_HIGH_RISKS"])
    assert not ok and blk == ["REPORT_APPROVAL_BLOCKED"]
    ok, _ = can_approve_report("partner", [])
    assert ok
    th = trace_health(5, 4)
    assert th == {"evidence": 5, "linked": 4, "gaps": 1}
    assert trace_health(2, 2)["gaps"] == 0

    _draw_figure()

    print("checks passed")


def _draw_figure():
    """Figure: readiness weights (SEE-READINESS-v1) and a worked example."""
    import os
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    weights = [("TB غير متوازن", 30), ("حسابات غير مربوطة\n(4 لكل حساب، حد 20)", 20),
               ("أهمية غير معتمدة", 10), ("مخاطر عالية\n(10 لكل خطر، حد 20)", 20),
               ("PBC مفتوح\n(2 لكل طلب، حد 10)", 10),
               ("ملاحظات مراجعة\n(2 لكل ملاحظة، حد 10)", 10)]
    labels = [w[0] for w in weights]
    values = [w[1] for w in weights]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    axes[0].barh(labels[::-1], values[::-1], color="#5b21b6")
    axes[0].set_xlabel("weight (points off 100)")
    axes[0].set_title("SEE-READINESS-v1 — fixed deduction weights")
    for i, v in enumerate(values[::-1]):
        axes[0].text(v + 0.6, i, str(v), va="center")
    axes[0].set_xlim(0, 35)
    example = weighted_readiness(True, 0, 0, 1, 2, 0, 0, 3, False)
    axes[1].bar(["score"], [example["score"]], color="#0f766e")
    axes[1].bar(["score"], [100 - example["score"]], bottom=[example["score"]],
                color="#e5dfeb")
    axes[1].set_ylim(0, 100)
    axes[1].set_ylabel("readiness / 100")
    axes[1].set_title("worked example: 1 high risk + 2 open PBC = 86\n"
                      "blockers: OPEN_HIGH_RISKS, PBC_INCOMPLETE, "
                      "REPORT_NOT_APPROVED")
    axes[1].text(0, example["score"] / 2, "86", ha="center", va="center",
                 fontsize=16, color="white", fontweight="bold")
    fig.tight_layout()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "see_repo_figure.png")
    fig.savefig(out, dpi=110)
    plt.close(fig)
    print(f"figure saved: {out}")


if __name__ == "__main__":
    main()
