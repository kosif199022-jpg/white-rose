"""Black Rose (SamakHub) capabilities, independently re-implemented
2026-12-13 from the owner's desktop hub concepts: statement audit
(running-balance breaks, duplicates, date order) and request routing
(quick / routine / analysis / heavy-write levels). Original code; no
SamakHub code, credentials, company data, or binaries embedded. The
desktop app itself stays on the owner's laptop; White Rose gains the
checkable gates only.
"""
import re
import statistics
from datetime import date


def _num(v):
    if isinstance(v, (int, float)):
        return float(v)
    if v is None:
        return None
    s = str(v).strip().replace(",", "").replace("٬", "")
    if s in ("", "-"):
        return None
    if s.startswith("(") and s.endswith(")"):
        s = "-" + s[1:-1]
    try:
        return float(s)
    except ValueError:
        return None


def statement_audit_gate(p):
    """Audit one account statement's rows.

    Input: {opening, closing?, lines:[{date, debit, credit, balance,
    ref, desc}], today?}. Findings: running-balance breaks, opening+
    movement != closing, exact duplicates, out-of-order/missing/future
    dates, unusually large amounts, large round amounts, large amount
    with empty description. Severity high = numbers wrong or doubled.
    """
    if not isinstance(p, dict):
        raise ValueError("payload must be an object")
    lines = p.get("lines") or []
    opening = _num(p.get("opening"))
    closing = _num(p.get("closing"))
    today = p.get("today") or date.today().isoformat()
    findings = []

    def add(sev, kind, idx, detail, amount=None):
        findings.append({"severity": sev, "kind": kind, "row": idx,
                         "detail": detail, "amount": amount})

    amounts = []
    prev_bal = opening
    prev_date = None
    seen = {}
    total_net = 0.0
    for i, l in enumerate(lines):
        debit = _num(l.get("debit")) or 0.0
        credit = _num(l.get("credit")) or 0.0
        net = debit - credit
        total_net += net
        amt = max(abs(debit), abs(credit))
        if amt:
            amounts.append(amt)
        bal = _num(l.get("balance"))
        if bal is not None and prev_bal is not None:
            gap = round(prev_bal + net - bal, 2)
            if abs(gap) > 0.05:
                add("high", "running_balance_break", i,
                    "prev %.2f + net %.2f != balance %.2f" % (prev_bal, net, bal), gap)
        if bal is not None:
            prev_bal = bal
        d = l.get("date")
        if not d:
            add("mid", "missing_date", i, "row has no date", amt or None)
        else:
            if prev_date and str(d) < str(prev_date):
                add("mid", "date_out_of_order", i, "date %s before previous %s" % (d, prev_date))
            if str(d) > str(today):
                add("mid", "future_date", i, "date %s after today %s" % (d, today))
            prev_date = d
        key = (str(d), round(debit, 2), round(credit, 2),
               str(l.get("ref", "")), str(l.get("desc", "")).strip())
        if key in seen and amt:
            add("high", "duplicate_entry", i, "same date/amount/ref/desc as row %d" % seen[key], amt)
        seen[key] = i
        if amt >= 10000 and amt == round(amt, -3):
            add("low", "large_round_amount", i, "large round amount %.2f" % amt, amt)
        if amt >= 10000 and not str(l.get("desc", "")).strip():
            add("mid", "large_no_description", i, "large amount with empty description", amt)
    if opening is not None and closing is not None:
        gap = round(opening + total_net - closing, 2)
        if abs(gap) > 0.05:
            add("high", "opening_closing_mismatch", None,
                "opening %.2f + movement %.2f != closing %.2f" % (opening, total_net, closing), gap)
    if len(amounts) >= 8:
        med = statistics.median(amounts)
        if med > 0:
            for i, l in enumerate(lines):
                amt = max(abs(_num(l.get("debit")) or 0), abs(_num(l.get("credit")) or 0))
                if amt > med * 20:
                    add("low", "unusual_amount", i,
                        "amount %.2f is >20x median %.2f" % (amt, med), amt)
    order = {"high": 0, "mid": 1, "low": 2}
    findings.sort(key=lambda f: order[f["severity"]])
    counts = {s: sum(1 for f in findings if f["severity"] == s) for s in order}
    return {"ok": counts["high"] == 0, "rows": len(lines),
            "total_net": round(total_net, 2), "counts": counts,
            "findings": findings,
            "rule": "audit only; never post, edit, or approve entries automatically"}


_LEVELS = (
    (3, "heavy_write", ("سجل", "قيد", "فاتورة", "احذف", "الغي", "ألغي", "عدل", "رحل", "ترحيل", "بعمق")),
    (2, "analysis", ("طابق", "مطابقة", "حلل", "قارن", "اكتشف", "اخطاء", "أخطاء", "تسوية", "سبب", "راجع")),
    (1, "routine", ("كشف حساب", "تقرير", "رصيد", "صدر", "طلع", "ابحث", "كام")),
    (0, "quick", ("افتح", "اعرض", "وريني", "فين", "شكرا", "السلام")),
)


def request_router_gate(p):
    """Route an Arabic work request to an effort level. Writes and
    heavy work rank highest; a bare follow-up keeps the prior level;
    near a usage limit the level steps down (never below routine for
    real work). Routing only: it executes nothing."""
    if not isinstance(p, dict):
        raise ValueError("payload must be an object")
    text = re.sub(r"[ً-ْـ]", "", str(p.get("text", ""))).strip()
    prior = p.get("prior_level")
    if re.fullmatch(r"(كمل|اكمل|نفذ|تمام|موافق|ايوه|أيوه|يلا|ok|yes)[\s.!؟?]*", text, re.I):
        level = int(prior) if isinstance(prior, int) and 0 <= prior <= 3 else 1
        why = ["follow-up keeps prior level"]
    else:
        level, why = 1, ["default routine"]
        for lv, name, words in _LEVELS:
            hits = [w for w in words if w in text]
            if hits:
                level, why = lv, ["%s: %s" % (name, "،".join(hits))]
                break
    usage = p.get("usage_fraction")
    if isinstance(usage, (int, float)):
        if usage >= 0.95 and level > 1:
            level, why = 1, why + ["near usage limit: capped at routine"]
        elif usage >= 0.85 and level > 0:
            level -= 1
            why = why + ["high usage: stepped down one level"]
    names = {0: "quick", 1: "routine", 2: "analysis", 3: "heavy_write"}
    return {"ok": True, "level": level, "name": names[level], "why": why,
            "parallel_companies_only": True,
            "rule": "routing advice only; writes still need explicit owner approval"}


HANDLERS = {
    "finance.statement_audit_gate": statement_audit_gate,
    "think.request_router_gate": request_router_gate,
}
INFO = {
    "finance.statement_audit_gate": (
        "بوابة تدقيق كشف الحساب من الوردة السوداء: رصيد جاري مكسور، مكرر، ترتيب تواريخ، مبالغ شاذة (statement audit running balance duplicate)",
        "opening, closing?, lines[{date,debit,credit,balance,ref,desc}], today?"),
    "think.request_router_gate": (
        "بوابة توجيه الطلبات من الوردة السوداء: سريع/روتيني/تحليل/كتابة ثقيلة مع خفض عند قرب حد الاستخدام (request router effort level)",
        "text, prior_level?, usage_fraction?"),
}
