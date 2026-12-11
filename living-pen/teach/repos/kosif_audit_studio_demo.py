"""KOSIF Audit Studio — companion demo, written from scratch for the Living Pen lesson.

Own code only: no line was copied from kosif-audit-studio. The IDEAS re-implemented
here (learned from reading the repo's v3.2 files) are:

  * integer minor-unit money (Python ints play the role of JS BigInt — no floats
    ever touch accountable money);
  * a deterministic seeded demo ledger (paired debit/credit rows, always balanced);
  * materiality in three tiers (overall / performance / trivial) with a
    risk multiplier, and every tier stored as a versioned revision;
  * a rule-based risk engine (abnormal balance direction, material balance,
    round amount, suspense account, related party) with scored severities;
  * reproducible sampling (random / systematic / MUS) from one seed;
  * Benford first-digit analysis with Nigrini MAD bands;
  * evidence quality scoring with explicit gaps;
  * a hash-chained, tamper-evident event log (SHA-256 here; the repo used
    FNV-1a — the chaining discipline is the idea, the hash is our own choice);
  * an evidence graph  account -> risk -> procedure -> evidence -> conclusion
    with missing-link metrics;
  * a governed nine-seat council: explicit may/may-not contracts, four stance
    grades, positions derived only from engine outputs, conflicts raised as
    disputes resolved in a named reviewer's name and recorded in the event log;
  * a deterministic opinion decision tree (ISA 700/705/570 shape) whose output
    is always a DRAFT awaiting a human;
  * ten gated rounds (A01..A10) with explicit readiness checks, and an
    authority boundary: the machine recommends, only a human approves.

Run:  python3 kosif_audit_studio_demo.py
"""

from __future__ import annotations

import hashlib
import json
import random
from dataclasses import dataclass, field

# ---------------------------------------------------------------- money (int minor units)

MINOR = 100  # 2 decimals, e.g. halalah per riyal


def parse_money(value) -> int:
    """Parse '1,234.56', '(500)', Arabic-Indic digits, into integer minor units."""
    if isinstance(value, int):
        return value
    if value is None or value == "":
        return 0
    arabic = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
    raw = str(value).translate(arabic).strip()
    negative = False
    if raw.startswith("(") and raw.endswith(")"):
        negative, raw = True, raw[1:-1]
    raw = raw.replace(",", "").replace(" ", "")
    if raw.startswith("-"):
        negative, raw = not negative, raw[1:]
    whole, _, frac = raw.partition(".")
    minor = int(whole or 0) * MINOR + int((frac + "00")[:2] or 0)
    return -minor if negative else minor


def fmt_money(minor: int, currency: str = "SAR") -> str:
    sign = "-" if minor < 0 else ""
    return f"{sign}{abs(minor) // MINOR:,}.{abs(minor) % MINOR:02d} {currency}"


# ---------------------------------------------------------------- deterministic demo ledger

DEBIT_NAMES = ["الصندوق", "بنك جارٍ", "عملاء", "مخزون", "مبانٍ", "آلات", "تكلفة مبيعات", "رواتب"]
CREDIT_NAMES = ["موردون", "قرض بنكي", "رأس المال", "أرباح مبقاة", "إيرادات مبيعات", "إيرادات خدمات"]


def generate_demo_accounts(count: int = 500, seed: int = 380019) -> list[dict]:
    """Paired debit/credit rows: every pair shares one amount, so the ledger
    is balanced by construction. Same seed -> identical ledger, always."""
    rng = random.Random(seed)
    rows = []
    for i in range(count // 2):
        amount = rng.randrange(1_000, 2_500_000) * MINOR
        suffix = f"{i + 1:04d}"
        rows.append({"code": f"1{i:03d}{suffix}", "name": f"{rng.choice(DEBIT_NAMES)} {suffix}",
                     "debit": amount, "credit": 0})
        rows.append({"code": f"2{i:03d}{suffix}", "name": f"{rng.choice(CREDIT_NAMES)} {suffix}",
                     "debit": 0, "credit": amount})
    # Two planted signals, as the repo's demo does with suspense / related-party rows.
    rows.append({"code": "199999", "name": "حساب معلّق 9999", "debit": 900_000 * MINOR, "credit": 0})
    rows.append({"code": "299999", "name": "طرف ذو علاقة 9999", "debit": 0, "credit": 900_000 * MINOR})
    return rows


def validate_trial_balance(rows: list[dict]) -> dict:
    total_debit = sum(r["debit"] for r in rows)
    total_credit = sum(r["credit"] for r in rows)
    imbalance = total_debit - total_credit
    issues = []
    codes: dict[str, int] = {}
    for r in rows:
        codes[r["code"]] = codes.get(r["code"], 0) + 1
        if not r["name"]:
            issues.append((r["code"], "high", "اسم الحساب مفقود"))
        if r["debit"] and r["credit"]:
            issues.append((r["code"], "medium", "رصيد مدين ودائن في الصف نفسه"))
        if r["debit"] == 0 and r["credit"] == 0:
            issues.append((r["code"], "low", "الحساب بلا رصيد"))
    for code, n in codes.items():
        if n > 1:
            issues.append((code, "medium", f"كود مكرر {n} مرات"))
    return {"rows": rows, "total_debit": total_debit, "total_credit": total_credit,
            "imbalance": imbalance, "balanced": abs(imbalance) <= 1,
            "issues": issues, "accounts": len(rows)}


# ---------------------------------------------------------------- materiality (versioned)

BENCHMARK_RATES = {"revenue": 0.01, "profit": 0.05, "assets": 0.01, "equity": 0.02, "expenses": 0.01}
RISK_MULTIPLIERS = {"low": 1.0, "medium": 0.85, "high": 0.65}


def calculate_materiality(benchmark: str, amount_minor: int, risk: str = "medium") -> dict:
    rate = BENCHMARK_RATES[benchmark]
    overall = int(abs(amount_minor) * rate * RISK_MULTIPLIERS[risk] + 0.5)  # half-up, integer only
    return {"benchmark": benchmark, "rate": rate, "risk": risk,
            "overall": overall,
            "performance": int(overall * 0.70),
            "trivial": int(overall * 0.05),
            "rationale": f"نسبة {rate:.2%} مع معامل مخاطر {RISK_MULTIPLIERS[risk]}. يلزم اعتماد المراجع."}


def create_materiality_revision(revisions: list, materiality: dict, actor: str, rationale: str) -> list:
    rev = {"id": f"MAT-{len(revisions) + 1:03d}", "version": len(revisions) + 1,
           "actor": actor, "rationale": rationale,
           "overall": materiality["overall"], "performance": materiality["performance"],
           "trivial": materiality["trivial"]}
    return [*revisions, rev]


# ---------------------------------------------------------------- risk engine

def _severity(score: int) -> str:
    return "critical" if score >= 80 else "high" if score >= 60 else "medium" if score >= 35 else "low"


@dataclass
class Risk:
    id: str
    rule: str
    title: str
    score: int
    account_code: str
    account_name: str
    amount: int
    standards: list
    rationale: str
    procedure: str
    evidence: str
    status: str = "open"

    @property
    def severity(self) -> str:
        return _severity(self.score)


def detect_risks(rows: list[dict], materiality_minor: int) -> list[Risk]:
    threshold = materiality_minor if materiality_minor > 0 else 100_000 * MINOR
    risks: list[Risk] = []
    for r in rows:
        net = r["debit"] - r["credit"]
        amount = abs(net)
        name = r["name"]
        ratio = amount * 100 // threshold if threshold else 0
        large = min(95, 35 + ratio // 2)
        if amount >= threshold:
            risks.append(Risk(f"R-{r['code']}-MAT", "MATERIAL-BALANCE", "رصيد جوهري",
                              max(60, large), r["code"], name, amount, ["ISA 320", "ISA 330"],
                              "الرصيد يساوي أو يتجاوز الأهمية النسبية.",
                              "إجراءات جوهرية مخصصة: تحليلات، تفاصيل، قطع، تقييم.",
                              "تفصيل الرصيد، عينات، مصادقات، إعادة احتساب."))
        elif amount >= threshold * 60 // 100:
            risks.append(Risk(f"R-{r['code']}-NEAR", "NEAR-MATERIAL", "رصيد قريب من الأهمية",
                              48, r["code"], name, amount, ["ISA 320", "ISA 530"],
                              "كبير بما يكفي لتغطية مستقلة.", "أدرجه في النطاق وعينة موجهة.",
                              "تحليل حساب، مقارنة، عينة مستندية."))
        if amount >= 1_000_000 * MINOR and amount % (10_000_000 * MINOR) == 0:
            risks.append(Risk(f"R-{r['code']}-ROUND", "ROUND-AMOUNT", "مبلغ كبير مستدير",
                              44, r["code"], name, amount, ["ISA 240"],
                              "قد ينتج عن قيد يدوي أو تقدير أو تسوية ختامية.",
                              "استخرج القيود المكوّنة وحدد المستخدم والتوقيت والمستند.",
                              "سجل القيود، سجل المستخدمين، مستندات التفويض."))
        if any(t in name for t in ("معلّق", "تسويه", "وسيط", "suspense")):
            risks.append(Risk(f"R-{r['code']}-SUSP", "SUSPENSE", "حساب وسيط أو معلّق",
                              82 if amount >= threshold else 68, r["code"], name, amount,
                              ["ISA 240", "ISA 450"], "قد يخفي أخطاء تصنيف أو قيودًا غير مكتملة.",
                              "حلّل الحركة بندًا بندًا وصفّر البنود القديمة.",
                              "كشف تفصيلي، مستندات تسوية، أعمار بنود."))
        if "طرف ذو علاقة" in name or "related party" in name.lower():
            risks.append(Risk(f"R-{r['code']}-REL", "RELATED-PARTY", "رصيد طرف ذي علاقة",
                              74, r["code"], name, amount, ["IAS 24", "ISA 550"],
                              "مخاطر اكتمال وإفصاح وتسعير غير اعتيادية.",
                              "طابق سجل الأطراف وافحص الاعتمادات والشروط والتسعير.",
                              "سجل الأطراف، محاضر، عقود، مصادقات."))
    seen: dict[str, Risk] = {}
    for risk in risks:
        seen.setdefault(risk.id, risk)
    return sorted(seen.values(), key=lambda x: (-x.score, -x.amount))


# ---------------------------------------------------------------- sampling (seeded, reproducible)

def select_sample(rows: list[dict], method: str = "risk", size: int = 25, seed: int = 380019,
                  risks: list[Risk] | None = None) -> list[dict]:
    rng = random.Random(seed)
    if not rows:
        return []
    size = max(1, min(len(rows), size))
    if method == "systematic":
        ordered = sorted(rows, key=lambda r: r["code"])
        interval = max(1, len(ordered) // size)
        start = rng.randrange(interval)
        return [ordered[i] for i in range(start, len(ordered), interval)][:size]
    if method == "random":
        pool = list(rows)
        rng.shuffle(pool)
        return pool[:size]
    if method == "mus":  # monetary-unit sampling: probability ∝ amount
        positive = [r for r in rows if abs(r["debit"] - r["credit"]) > 0]
        total = sum(abs(r["debit"] - r["credit"]) for r in positive)
        interval = total // size or 1
        cursor = rng.randrange(interval)
        picked, cumulative = [], 0
        for r in sorted(positive, key=lambda x: x["code"], reverse=True):
            cumulative += abs(r["debit"] - r["credit"])
            while cumulative >= cursor and len(picked) < size:
                if r not in picked:
                    picked.append(r)
                cursor += interval
            if len(picked) >= size:
                break
        return picked
    # risk-based: highest risk score first, then largest amount
    scores = {r["code"]: max((x.score for x in (risks or []) if x.account_code == r["code"]),
                             default=0) for r in rows}
    return sorted(rows, key=lambda r: (-scores[r["code"]], -abs(r["debit"] - r["credit"])))[:size]


# ---------------------------------------------------------------- Benford (Nigrini MAD bands)

BENFORD_EXPECTED = [0.301, 0.176, 0.125, 0.097, 0.079, 0.067, 0.058, 0.051, 0.046]


def benford_analysis(amounts: list[int]) -> dict:
    counts = [0] * 9
    total = 0
    for minor in amounts:
        digits = str(abs(minor // MINOR)) if abs(minor) >= MINOR else ""
        first = digits.lstrip("0")[:1]
        if first:
            counts[int(first) - 1] += 1
            total += 1
    if total == 0:
        return {"total": 0, "mad": 0.0, "conformity": "insufficient", "suspicious": []}
    mad = sum(abs(c / total - e) for c, e in zip(counts, BENFORD_EXPECTED)) / 9
    conformity = ("insufficient" if total < 100 else "close" if mad <= 0.006 else
                  "acceptable" if mad <= 0.012 else "marginal" if mad <= 0.015 else "nonconformity")
    suspicious = [i + 1 for i, (c, e) in enumerate(zip(counts, BENFORD_EXPECTED))
                  if total >= 100 and (c / total - e) * 100 > 3]
    return {"total": total, "mad": round(mad, 4), "conformity": conformity, "suspicious": suspicious}


# ---------------------------------------------------------------- evidence quality

def score_evidence_quality(item: dict) -> dict:
    score, gaps = 0, []
    source = item.get("source_type", "")
    if source == "external":
        score += 25
    elif source == "internal":
        score += 15
    elif source == "management":
        score += 8
    else:
        gaps.append("مصدر الدليل غير محدد.")
    if item.get("obtained_directly"):
        score += 20
    else:
        gaps.append("لم يُسجل الحصول المباشر على الدليل.")
    if item.get("file_hash"):
        score += 15
    else:
        gaps.append("لا توجد بصمة تحقق للمستند.")
    if item.get("risk_ids"):
        score += 15
    else:
        gaps.append("الدليل غير مرتبط بخطر مراجعة.")
    if item.get("status") == "reviewed":
        score += 15
    elif item.get("status") == "received":
        score += 6
    else:
        gaps.append("حالة مراجعة الدليل غير مكتملة.")
    if item.get("document_date"):
        score += 10
    else:
        gaps.append("تاريخ المستند غير مسجل.")
    grade = "strong" if score >= 80 else "adequate" if score >= 55 else "limited" if score >= 30 else "weak"
    return {"score": score, "grade": grade, "gaps": gaps}


# ---------------------------------------------------------------- hash-chained event log

def _chain_hash(event: dict) -> str:
    payload = json.dumps({"sequence": event["sequence"], "type": event["type"],
                          "actor": event["actor"], "timestamp": event["timestamp"],
                          "payload": event["payload"], "previous_hash": event["previous_hash"]},
                         sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(payload.encode()).hexdigest()[:16]


def append_event(log: list, event_type: str, actor: str, payload: dict, timestamp: str) -> list:
    previous = log[-1] if log else None
    event = {"sequence": len(log) + 1, "type": event_type, "actor": actor,
             "timestamp": timestamp, "payload": payload,
             "previous_hash": previous["hash"] if previous else "GENESIS"}
    event["hash"] = _chain_hash(event)
    return [*log, event]


def verify_event_chain(log: list) -> dict:
    for i, event in enumerate(log):
        expected_prev = "GENESIS" if i == 0 else log[i - 1]["hash"]
        if (event["sequence"] != i + 1 or event["previous_hash"] != expected_prev
                or event["hash"] != _chain_hash(event)):
            return {"valid": False, "checked": i, "broken_at": i + 1}
    return {"valid": True, "checked": len(log), "broken_at": None}


# ---------------------------------------------------------------- evidence graph (missing-link detection)

def build_evidence_graph(rows, risks, workpapers, evidence, findings) -> dict:
    risk_ids = {r.id for r in risks}
    addressed = {w["risk_id"] for w in workpapers if w.get("risk_id")}
    supported = {e["risk_id"] for e in evidence if e.get("risk_id")}
    linked_evidence = {e["id"] for e in evidence if e.get("risk_id") or e.get("workpaper_id")}
    return {"nodes": len(rows) + len(risks) + len(workpapers) + len(evidence) + len(findings),
            "metrics": {
                "risks": len(risk_ids),
                "risks_without_procedure": len(risk_ids - addressed),
                "risks_without_evidence": len(risk_ids - supported),
                "findings_without_workpaper": sum(1 for f in findings if not f.get("workpaper_id")),
                "orphan_evidence": sum(1 for e in evidence if e["id"] not in linked_evidence),
            }}


# ---------------------------------------------------------------- governed nine-seat council

SEAT_CONTRACTS = [
    ("engagement", "مدير الارتباط", ["تحديد الخطوة التالية", "تلخيص حالة الملف"],
     ["فتح بوابة مغلقة", "اعتماد الاستنتاجات"]),
    ("ifrs", "خبير IFRS", ["ربط الرصيد بالمعيار", "اقتراح مذكرة فنية"],
     ["اعتماد المعالجة", "تجاوز النص المحلي المعتمد"]),
    ("isa", "خبير ISA", ["ربط الخطر بالتأكيد والإجراء", "طلب أدلة إضافية"],
     ["إغلاق نتيجة", "تخفيض خطر بلا دليل"]),
    ("fraud", "محلل الاحتيال", ["تفسير الإشارات", "تصميم اختبارات إضافية"],
     ["وصف واقعة بأنها احتيال", "تعديل القيود"]),
    ("data", "محلل البيانات", ["توضيح مصدر كل رقم", "الإشارة إلى فجوات التصنيف"],
     ["إعادة احتساب المصدر المالي خارج المحرك"]),
    ("quality", "مراجع الجودة", ["الاعتراض على أي موقف", "إظهار التناقض"],
     ["فتح بوابة بشرية", "إصدار رأي"]),
    ("controls", "خبير الرقابة الداخلية", ["رصد أوجه القصور", "اقتراح استعراض ضوابط"],
     ["الاعتماد على ضابط غير مختبر"]),
    ("tax", "خبير الزكاة والضريبة", ["فحص المعقولية", "طلب الإقرارات"],
     ["احتساب الوعاء النهائي", "الجزم بمخالفة نظامية"]),
    ("going-concern", "خبير الاستمرارية والتقييم", ["قراءة المؤشرات", "اختبار الفرضيات"],
     ["الاستنتاج بشأن الاستمرارية", "اعتماد تقييم"]),
]
STANCE_LABELS = {"clear": "لا اعتراض", "caution": "تحفظ", "objection": "اعتراض", "blocked": "يمنع الإكمال"}


def convene_council(*, balanced, materiality_set, open_high, risks_without_evidence,
                    unclassified, opinion_code, open_findings, now: str) -> dict:
    """Positions are DERIVED from engine outputs only; the council never computes money."""
    def pos(seat_id, stance, statement, basis, asks):
        contract = next(s for s in SEAT_CONTRACTS if s[0] == seat_id)
        return {"seat_id": seat_id, "title": contract[1], "stance": stance,
                "statement": statement, "basis": basis, "asks": asks,
                "may": contract[2], "may_not": contract[3]}

    positions = [
        pos("engagement",
            "blocked" if not balanced else "objection" if not materiality_set
            else "caution" if open_high else "clear",
            "لا يمكن تقدم الملف قبل حل فرق الميزان." if not balanced else
            "الأهمية النسبية غير معتمدة." if not materiality_set else
            f"اربط {open_high} خطرًا مرتفعًا مفتوحًا بإجراء ودليل قبل الإكمال." if open_high else
            "لا مانع من التقدم؛ الخطوة التالية الإكمال.",
            ["الميزان متزن" if balanced else "الميزان غير متزن"], []),
        pos("ifrs", "caution" if unclassified else "clear",
            f"{unclassified} حساب خارج بنود القوائم." if unclassified else "لا فجوة معيارية مرتفعة.",
            [], ["تصنيف الحسابات غير المصنفة يدويًا"] if unclassified else []),
        pos("isa", "objection" if risks_without_evidence > 5 else
            "caution" if risks_without_evidence else "clear",
            f"{risks_without_evidence} خطر بلا دليل مستلم." if risks_without_evidence else
            "كل خطر مربوط بدليل.",
            [], ["دليل من مصدر مستقل لكل خطر بلا دليل"] if risks_without_evidence else []),
        pos("fraud", "clear", "لا إشارات قيود في هذا الملف المختصر؛ فحص ISA 240 يلزم قيودًا فعلية.",
            ["لا قيود يومية في العرض"], []),
        pos("data", "blocked" if not balanced else "clear",
            "الميزان غير متزن؛ أرفض بناء أي قائمة عليه." if not balanced else
            "كل رقم يتتبع إلى حساب في الميزان.",
            [], []),
        pos("quality",
            "objection" if opinion_code == "unmodified" and open_findings else
            "caution" if open_findings else "clear",
            "مسودة الرأي غير المعدل تتعارض مع نتائج مفتوحة." if opinion_code == "unmodified" and open_findings else
            f"{open_findings} نتيجة غير مغلقة." if open_findings else
            "لا تناقض بين المواقف والبوابات.",
            [], ["إغلاق النتائج قبل إعادة توليد مسودة الرأي"] if open_findings else []),
        pos("controls", "clear", "لا بيانات قيود لتقييم الضوابط في هذا العرض.",
            ["لا قيود"], []),
        pos("tax", "clear", "لا قوائم لفحص المعقولية في هذا العرض.", [], []),
        pos("going-concern", "clear", "لا مؤشرات مالية من القوائم المشتقة في هذا العرض.", [], []),
    ]
    # Conflicts are detected between SPECIFIC seat pairs, never by blind comparison.
    by_id = {p["seat_id"]: p for p in positions}
    conflicts = []
    if by_id["quality"]["stance"] == "objection" and by_id["engagement"]["stance"] == "clear":
        conflicts.append({"id": "C-1", "seats": ["quality", "engagement"],
                          "reason": "مدير الارتباط يرى الملف جاهزًا بينما الجودة تعترض على مسودة الرأي.",
                          "resolution": None})
    weights = {"clear": 0, "caution": 1, "objection": 2, "blocked": 3}
    tension = sum(weights[p["stance"]] for p in positions)
    consensus = round(100 - tension / (len(positions) * 3) * 100)
    blocked = [p for p in positions if p["stance"] == "blocked"]
    objections = [p for p in positions if p["stance"] == "objection"]
    verdict = ("blocked" if blocked else "objections" if objections else
               "cautions" if any(p["stance"] == "caution" for p in positions) else "clear")
    return {"created_at": now, "consensus": consensus, "verdict": verdict,
            "positions": positions, "conflicts": conflicts,
            "asks": sorted({a for p in positions for a in p["asks"]}),
            "authority": "استشاري — لا اعتماد ولا رأي ولا ترحيل"}


def resolve_conflict(session: dict, conflict_id: str, reviewer: str, decision: str, note: str) -> dict:
    conflicts = [{**c, "resolution": {"reviewer": reviewer, "decision": decision,
                                      "note": note}} if c["id"] == conflict_id else c
                 for c in session["conflicts"]]
    return {**session, "conflicts": conflicts}


# ---------------------------------------------------------------- opinion decision tree (draft only)

def opinion_decision_tree(*, balanced, misstatement_verdict, scope_limitation="none",
                          going_concern="none", pervasive=False) -> dict:
    """Deterministic tree in the shape of ISA 700/705/570. Output is a DRAFT;
    the final opinion is always the human reviewer's, by signature, outside the tool."""
    if not balanced:
        return {"code": "blocked", "label": "لا يمكن الاستنتاج", "standard": "ISA 700.10",
                "basis": ["ميزان المراجعة غير متزن؛ لا يمكن بناء رأي قبل حل الفرق."],
                "requires_human": True}
    if going_concern == "unable-to-conclude" or scope_limitation == "pervasive":
        code, basis = "disclaimer", ["قيد منتشر على النطاق أو تعذر الاستنتاج بشأن الاستمرارية."]
    elif (misstatement_verdict == "material" and pervasive) or going_concern == "inadequate-disclosure":
        code, basis = "adverse", ["تحريف جوهري منتشر الأثر أو إفصاح غير كافٍ عن الاستمرارية."]
    elif misstatement_verdict == "material" or scope_limitation == "material":
        code, basis = "qualified", ["تحريف جوهري غير منتشر أو قيد نطاق جوهري غير منتشر."]
    else:
        code, basis = "unmodified", ["لا تحريفات جوهرية غير مصححة ولا قيود نطاق جوهرية."]
    labels = {"unmodified": "رأي غير معدل", "qualified": "رأي متحفظ",
              "adverse": "رأي معارض", "disclaimer": "الامتناع عن إبداء الرأي"}
    return {"code": code, "label": labels[code],
            "standard": "ISA 700" if code == "unmodified" else "ISA 705",
            "basis": basis, "requires_human": True}


# ---------------------------------------------------------------- ten gated rounds

ROUND_DEFINITIONS = [
    ("A01", "قبول الارتباط والاستقلال"), ("A02", "فهم المنشأة والبيئة"),
    ("A03", "الأهمية النسبية"), ("A04", "تقييم المخاطر"),
    ("A05", "الضوابط والاختبارات"), ("A06", "الإجراءات الجوهرية"),
    ("A07", "التقديرات والأحكام"), ("A08", "الاستمرارية والأحداث اللاحقة"),
    ("A09", "الإكمال والتحريفات"), ("A10", "التقرير ومراجعة الجودة"),
]


def build_round_readiness(*, analysis, materiality, risks, workpapers, findings, report_approved) -> list:
    checks = [
        bool(analysis), analysis["accounts"] > 0, bool(materiality and materiality["overall"] > 0),
        len(risks) > 0, len(workpapers) > 0,
        any(w["status"] == "completed" for w in workpapers),
        any(w.get("estimate_related") for w in workpapers),
        any("استمراري" in f.get("title", "") for f in findings),
        all(f["status"] != "open" for f in findings) and bool(analysis),
        bool(report_approved),
    ]
    return [{"code": c, "title": t, "ready": checks[i], "status": "ready" if checks[i] else "pending"}
            for i, (c, t) in enumerate(ROUND_DEFINITIONS)]


# ---------------------------------------------------------------- demo run + assertions

def main() -> None:
    rows = generate_demo_accounts(500, seed=380019)
    rows2 = generate_demo_accounts(500, seed=380019)
    assert rows == rows2, "seeded demo must be reproducible"
    analysis = validate_trial_balance(rows)
    assert analysis["balanced"] and analysis["imbalance"] == 0, "demo ledger must balance"
    assert analysis["accounts"] == 502, "500 paired rows + 2 planted signals"

    revenue = sum(r["credit"] for r in rows if "إيراد" in r["name"])
    materiality = calculate_materiality("revenue", revenue or 100_000_000 * MINOR, risk="medium")
    revisions = create_materiality_revision([], materiality, "مراجع أول", "اعتماد أولي")
    revisions = create_materiality_revision(revisions, materiality, "شريك", "مراجعة سنوية")
    assert [r["version"] for r in revisions] == [1, 2]
    assert materiality["overall"] > materiality["performance"] > materiality["trivial"] > 0

    risks = detect_risks(rows, materiality["overall"])
    assert any(r.rule == "SUSPENSE" for r in risks), "planted suspense account must be flagged"
    assert any(r.rule == "RELATED-PARTY" for r in risks), "planted related party must be flagged"
    assert risks == sorted(risks, key=lambda x: (-x.score, -x.amount)), "risks sorted by score"

    for method in ("random", "systematic", "mus", "risk"):
        sample = select_sample(rows, method=method, size=25, seed=380019, risks=risks)
        assert len(sample) == 25, method
        assert select_sample(rows, method=method, size=25, seed=380019, risks=risks) == sample, \
            f"{method} sampling must be reproducible"

    benford = benford_analysis([r["debit"] - r["credit"] for r in rows])
    assert benford["total"] > 100 and benford["conformity"] in (
        "close", "acceptable", "marginal", "nonconformity")

    strong = score_evidence_quality({"source_type": "external", "obtained_directly": True,
                                     "file_hash": "sha256:abc", "risk_ids": ["R-1"],
                                     "status": "reviewed", "document_date": "2026-01-15"})
    assert strong["score"] == 100 and strong["grade"] == "strong" and not strong["gaps"]
    weak = score_evidence_quality({})
    assert weak["score"] == 0 and weak["grade"] == "weak" and len(weak["gaps"]) == 6

    log: list = []
    log = append_event(log, "MATERIALITY_SET", "مراجع أول", {"overall": materiality["overall"]}, "2026-12-02T10:00:00Z")
    log = append_event(log, "COUNCIL_CONVENED", "مدير الارتباط", {"seats": 9}, "2026-12-02T10:05:00Z")
    assert verify_event_chain(log)["valid"]
    tampered = [dict(log[0], payload={"overall": 1}), log[1]]
    assert not verify_event_chain(tampered)["valid"], "tampered payload must break the chain"
    tampered2 = [dict(log[0]), dict(log[1], previous_hash="WRONG")]
    assert not verify_event_chain(tampered2)["valid"], "broken link must be detected"

    workpapers = [{"id": "WP-1", "risk_id": risks[0].id, "status": "completed"}]
    evidence = [{"id": "EV-1", "risk_id": risks[0].id, "workpaper_id": "WP-1"}]
    findings = [{"id": "F-1", "title": "تحريف تقديري", "status": "open", "workpaper_id": "WP-1"}]
    graph = build_evidence_graph(rows, risks, workpapers, evidence, findings)
    assert graph["metrics"]["risks_without_evidence"] == len(risks) - 1
    assert graph["metrics"]["orphan_evidence"] == 0

    session = convene_council(balanced=analysis["balanced"], materiality_set=True,
                              open_high=sum(1 for r in risks if r.severity in ("critical", "high")),
                              risks_without_evidence=graph["metrics"]["risks_without_evidence"],
                              unclassified=0, opinion_code="unmodified",
                              open_findings=1, now="2026-12-02T10:05:00Z")
    assert len(session["positions"]) == 9, "nine seats"
    assert all("may" in p and "may_not" in p for p in session["positions"])
    assert session["authority"].startswith("استشاري")
    assert session["verdict"] in ("blocked", "objections", "cautions", "clear")
    resolved = resolve_conflict({**session, "conflicts": [
        {"id": "C-1", "seats": ["quality", "engagement"], "reason": "اختبار", "resolution": None}]},
        "C-1", reviewer="شريك الجودة", decision="تأييد اعتراض الجودة", note="أغلق النتائج أولًا")
    assert resolved["conflicts"][0]["resolution"]["reviewer"] == "شريك الجودة"

    opinion = opinion_decision_tree(balanced=True, misstatement_verdict="below")
    assert opinion["code"] == "unmodified" and opinion["requires_human"] is True
    assert opinion_decision_tree(balanced=False, misstatement_verdict="below")["code"] == "blocked"
    assert opinion_decision_tree(balanced=True, misstatement_verdict="material",
                                 pervasive=True)["code"] == "adverse"
    assert opinion_decision_tree(balanced=True, misstatement_verdict="material",
                                 scope_limitation="pervasive")["code"] == "disclaimer"

    rounds = build_round_readiness(analysis=analysis, materiality=materiality, risks=risks,
                                   workpapers=workpapers, findings=findings, report_approved=False)
    assert len(rounds) == 10 and rounds[0]["ready"] and not rounds[9]["ready"]

    print(f"ledger: {analysis['accounts']} accounts, balanced={analysis['balanced']}, "
          f"debit={fmt_money(analysis['total_debit'])}")
    print(f"materiality: overall={fmt_money(materiality['overall'])} "
          f"performance={fmt_money(materiality['performance'])} trivial={fmt_money(materiality['trivial'])}")
    print(f"risks: {len(risks)} (top: {risks[0].rule} {risks[0].severity} {risks[0].score})")
    print(f"benford: total={benford['total']} mad={benford['mad']} conformity={benford['conformity']}")
    print(f"evidence: strong={strong['score']} weak={weak['score']}")
    print(f"event chain: {verify_event_chain(log)}")
    print(f"graph: risks_without_evidence={graph['metrics']['risks_without_evidence']} "
          f"orphan_evidence={graph['metrics']['orphan_evidence']}")
    print(f"council: verdict={session['verdict']} consensus={session['consensus']}% "
          f"conflicts={len(session['conflicts'])}")
    print(f"opinion draft: {opinion['label']} ({opinion['standard']}) — requires human")
    print(f"rounds ready: {sum(1 for r in rounds if r['ready'])}/10")
    print("checks passed")


if __name__ == "__main__":
    main()
