"""أهمية نسبية ودرجة مخاطر من ميزان مراجعة — نموذج حسابي حتمي.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذجَي
المستودعين (دراسة فقط، لا نسخ حرفي ولا استيراد):

* kosif199022-jpg/mafateeh-al-tharwa @ a182735f — «Trigger verified
  standalone book deployment» (2026-08-23).
* kosif199022-jpg/kosif-audit-studio @ 60352af4 — دمج PR #42
  «KOSIF EARTH: strict server-side company isolation» (2026-10-11).
* elkosif0-cmd/moon @ 52baec7a — مستودع فارغ، لا شيء يُنقَل منه.

ويُبنى على شكل ``trial_balance`` في ``white_rose/audit.py``
(صفوف ``rows[]`` بحساب ومبلغ — قراءة فقط، لا استيراد ولا نسخ):

* الأهمية الكلية = نسبة قابلة للضبط (افتراضيًا 5%) من أساس
  يختاره المُدخِل: إجمالي الإيرادات (``revenue``) أو إجمالي
  الأصول (``assets``)؛ والأهمية الأداء = نسبة قابلة للضبط
  (افتراضيًا 75%) من الأهمية الكلية.
* الإشارات: كل حساب رصيده ≥ أهمية الأداء يُعلَّم، وما ≥
  الأهمية الكلية يُعلَّم بشدة أكبر.
* درجة المخاطر لكل حساب (منخفض/متوسط/مرتفع): من حجم الرصيد
  مقارنةً بالحدّين، ومن التباين مع الفترة السابقة إن وُجدت
  (تغيّر ≥ 50% مرتفع، ≥ 20% متوسط)؛ بلا فترة سابقة تكون
  الدرجة من الحجم فقط وتُسجَّل ملاحظة بذلك.
* درجة المخاطر الكلية = أعلى درجة بين الحسابات.

**قيد صريح:** هذا نموذج حسابي حتمي (Decimal دقيق، stdlib
فقط) وليس قرار مراجعة مهنيًا؛ لا يغني عن حكم المراجع ولا
يُنتج رأي مراجعة. الأرقام هنا أدوات فرز وترتيب أولويات فقط.
"""

from decimal import Decimal, localcontext
import re

MATERIALITY_KIND = "white-rose-materiality/1"

_MONEY = re.compile(r"(?:0|[1-9][0-9]{0,14})(?:\.[0-9]{1,6})?")
_PCT = re.compile(r"(?:0|[1-9][0-9]{0,2})(?:\.[0-9]{1,4})?")
_LIMIT = 10_000

DEFAULT_OVERALL_PCT = "5"
DEFAULT_PERFORMANCE_PCT = "75"
HIGH_CHANGE_PCT = Decimal("50")
MEDIUM_CHANGE_PCT = Decimal("20")

BASES = ("revenue", "assets")
RISKS = ("low", "medium", "high")

_FINDING_CODES = ("above-overall", "above-performance", "high-risk",
                  "no-prior-period", "duplicate-account",
                  "new-account", "vanished-account")


def _label(value):
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= 120:
        raise ValueError("materiality: expected a nonempty account "
                         "string")
    label = value.strip()
    if not label.isprintable():
        raise ValueError("materiality: control characters are not "
                         "allowed in labels")
    return label


def _amount(value, what="amount"):
    if (not isinstance(value, str) or len(value) > 22
            or not _MONEY.fullmatch(value)):
        raise ValueError("materiality: %s must be a nonnegative "
                         "decimal string with at most six fractional "
                         "digits" % what)
    return Decimal(value)


def _pct(value, what):
    if (not isinstance(value, str) or len(value) > 10
            or not _PCT.fullmatch(value)):
        raise ValueError("materiality: %s must be a decimal "
                         "percentage string" % what)
    number = Decimal(value)
    if number <= 0 or number > 100:
        raise ValueError("materiality: %s must be over 0 and at most "
                         "100" % what)
    return number


def _rows(payload, key, required):
    if not isinstance(payload, dict):
        raise ValueError("materiality: expected a JSON object")
    rows = payload.get(key)
    if required and (not isinstance(rows, list) or not rows):
        raise ValueError("materiality: %s must be a nonempty array"
                         % key)
    if rows is not None and (not isinstance(rows, list)
                             or len(rows) > _LIMIT):
        raise ValueError("materiality: %s must be an array with at "
                         "most %d rows" % (key, _LIMIT))
    return rows or []


def _group(rows):
    """اجمع صفوف الحساب الواحد؛ يعيد (مبالغ، حسابات مكررة)."""
    amounts = {}
    counts = {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("materiality: each row must be an object")
        account = _label(row.get("account"))
        amounts[account] = (amounts.get(account, Decimal(0))
                            + _amount(row.get("amount")))
        counts[account] = counts.get(account, 0) + 1
    return amounts, sorted(k for k, n in counts.items() if n > 1)


def _exact(number):
    return format(number, "f")


def _risk(amount, overall, performance, change_pct):
    """درجة مخاطر حساب واحد: الحجم أولًا ثم التباين."""
    if amount >= overall:
        return "high"
    if change_pct is not None and abs(change_pct) >= HIGH_CHANGE_PCT:
        return "high"
    if amount >= performance:
        return "medium"
    if change_pct is not None and abs(change_pct) >= MEDIUM_CHANGE_PCT:
        return "medium"
    return "low"


def materiality_plan(payload):
    """احسب الأهمية ودرجات المخاطر من صفوف ميزان مراجعة.

    المدخل: ``rows`` (حساب/مبلغ) للفترة الحالية، و``basis``
    (``revenue`` أو ``assets``) مع ``basis_amount`` (إجمالي
    الأساس)، و``overall_pct``/``performance_pct`` اختياريان،
    و``prior_rows`` اختياري للفترة السابقة. المبالغ سلاسل
    عشرية غير سالبة؛ الحساب المكرر يُجمَع ويُسجَّل.
    """
    rows = _rows(payload, "rows", required=True)
    prior_rows = _rows(payload, "prior_rows", required=False)
    basis = payload.get("basis", "revenue")
    if basis not in BASES:
        raise ValueError("materiality: basis must be 'revenue' or "
                         "'assets', got %r" % (basis,))
    basis_amount = _amount(payload.get("basis_amount"), "basis_amount")
    if basis_amount <= 0:
        raise ValueError("materiality: basis_amount must be over 0")
    overall_pct = _pct(payload.get("overall_pct",
                                   DEFAULT_OVERALL_PCT), "overall_pct")
    performance_pct = _pct(payload.get("performance_pct",
                                       DEFAULT_PERFORMANCE_PCT),
                           "performance_pct")
    with localcontext() as ctx:
        ctx.prec = 32
        overall = basis_amount * overall_pct / Decimal(100)
        performance = overall * performance_pct / Decimal(100)
        amounts, duplicates = _group(rows)
        prior_amounts, _ = _group(prior_rows)
        has_prior = bool(prior_rows)
        accounts = []
        for account in sorted(amounts):
            amount = amounts[account]
            prior = prior_amounts.get(account)
            change = change_pct = None
            if prior is not None:
                change = amount - prior
                if prior != 0:
                    change_pct = ((change / prior * Decimal(100))
                                  .quantize(Decimal("0.01")))
            accounts.append({
                "account": account,
                "amount": _exact(amount),
                "prior_amount": (_exact(prior) if prior is not None
                                 else None),
                "change": _exact(change) if change is not None else None,
                "change_pct": (str(change_pct) if change_pct is not None
                               else None),
                "above_overall": amount >= overall,
                "above_performance": amount >= performance,
                "risk": _risk(amount, overall, performance,
                              change_pct),
            })
        new_accounts = sorted(a for a in amounts
                              if has_prior and a not in prior_amounts)
        vanished = sorted(a for a in prior_amounts
                          if a not in amounts)
        risk_counts = {r: sum(1 for a in accounts if a["risk"] == r)
                       for r in RISKS}
        overall_risk = ("high" if risk_counts["high"]
                        else "medium" if risk_counts["medium"]
                        else "low")
        return {
            "kind": MATERIALITY_KIND,
            "basis": basis,
            "basis_amount": _exact(basis_amount),
            "overall_pct": str(overall_pct),
            "performance_pct": str(performance_pct),
            "overall_materiality": _exact(overall),
            "performance_materiality": _exact(performance),
            "row_count": len(rows),
            "prior_row_count": len(prior_rows) if has_prior else None,
            "has_prior": has_prior,
            "accounts": accounts,
            "flagged_accounts": [a["account"] for a in accounts
                                 if a["above_performance"]],
            "above_overall_accounts": [a["account"] for a in accounts
                                       if a["above_overall"]],
            "overall_risk": overall_risk,
            "risk_counts": risk_counts,
            "duplicate_accounts": duplicates,
            "new_accounts": new_accounts,
            "vanished_accounts": vanished,
        }


def _require_plan(plan):
    if (not isinstance(plan, dict) or plan.get("kind") != MATERIALITY_KIND
            or "accounts" not in plan
            or "overall_materiality" not in plan):
        raise ValueError("not a materiality_plan dict")


def materiality_check(plan):
    """افحص خطة الأهمية؛ الأخطاء تمنع التسليم والتحذيرات تُسجَّل.

    كل حساب فوق الأهمية الكلية أو الأداء تحذير، وكل حساب
    مرتفع المخاطر تحذير، وغياب الفترة السابقة تحذير (الدرجة
    من الحجم فقط)، والحساب المكرر والجديد والمختفي تحذيرات.
    """
    _require_plan(plan)
    findings = []

    def add(code, severity, message, hint, account=None):
        findings.append({"account": account, "code": code,
                         "severity": severity, "message": message,
                         "hint": hint})

    overall = Decimal(plan["overall_materiality"])
    performance = Decimal(plan["performance_materiality"])
    if overall <= 0 or performance <= 0 or performance > overall:
        add("bad-thresholds", "error",
            "thresholds are inconsistent: overall %s, performance %s"
            % (plan["overall_materiality"],
               plan["performance_materiality"]),
            "overall must be over 0 and performance at most overall")
    if not plan.get("has_prior"):
        add("no-prior-period", "warning",
            "no prior-period rows: risk grades come from account "
            "size only, not from change",
            "pass prior_rows to grade risk from change as well")
    for account in plan.get("duplicate_accounts", []):
        add("duplicate-account", "warning",
            "account %r appears more than once; amounts were summed"
            % account,
            "keep one row per account in the trial balance", account)
    for account in plan.get("new_accounts", []):
        add("new-account", "warning",
            "account %r has no prior-period balance; change is "
            "undefined" % account,
            "confirm the account is genuinely new", account)
    for account in plan.get("vanished_accounts", []):
        add("vanished-account", "warning",
            "account %r had a prior-period balance but no current "
            "row" % account,
            "confirm the account was closed, not omitted", account)
    for a in plan["accounts"]:
        if a["above_overall"]:
            add("above-overall", "warning",
                "account %r at %s is at or above overall "
                "materiality %s" % (a["account"], a["amount"],
                                    plan["overall_materiality"]),
                "review this account first", a["account"])
        elif a["above_performance"]:
            add("above-performance", "warning",
                "account %r at %s is at or above performance "
                "materiality %s" % (a["account"], a["amount"],
                                    plan["performance_materiality"]),
                "include it in the detailed work", a["account"])
        if a["risk"] == "high" and not a["above_overall"]:
            add("high-risk", "warning",
                "account %r is high risk from its change "
                "(%s%% vs prior)" % (a["account"], a["change_pct"]),
                "check what moved it before relying on the balance",
                a["account"])
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings}


def materiality_report(plan):
    """تقرير الخطة: الحدود + الحسابات + الملاحظات، جاهز لـ JSON."""
    _require_plan(plan)
    check = materiality_check(plan)
    result = {"capability": "audit.materiality",
              "kind": MATERIALITY_KIND,
              "basis": plan["basis"],
              "basis_amount": plan["basis_amount"],
              "overall_pct": plan["overall_pct"],
              "performance_pct": plan["performance_pct"],
              "overall_materiality": plan["overall_materiality"],
              "performance_materiality":
                  plan["performance_materiality"],
              "overall_risk": plan["overall_risk"],
              "risk_counts": plan["risk_counts"],
              "flagged_accounts": plan["flagged_accounts"],
              "above_overall_accounts": plan["above_overall_accounts"],
              "duplicate_accounts": plan["duplicate_accounts"],
              "new_accounts": plan["new_accounts"],
              "vanished_accounts": plan["vanished_accounts"],
              "has_prior": plan["has_prior"],
              "row_count": plan["row_count"],
              "errors": check["errors"],
              "warnings": check["warnings"],
              "ok": check["ok"], "findings": check["findings"],
              "accounts": plan["accounts"],
              "scope": "arithmetic_model_only",
              "limitation": ("نموذج حسابي حتمي لفرز الحسابات "
                             "وترتيب أولوياتها، وليس قرار مراجعة "
                             "مهنيًا ولا رأي مراجعة.")}
    result["text"] = materiality_text(plan)
    return result


def materiality_text(plan):
    """سطور ملخصة: سطر للخطة وسطر لكل ملاحظة."""
    _require_plan(plan)
    check = materiality_check(plan)
    status = ("تُسلَّم" if check["ok"]
              else "%d خطأ — ممنوعة التسليم" % check["errors"])
    lines = ["أهمية نسبية (%s %s): كلية %s، أداء %s، مخاطر كلية "
             "%s، %d حساب مُعلَّم، %s"
             % (plan["basis"], plan["basis_amount"],
                plan["overall_materiality"],
                plan["performance_materiality"], plan["overall_risk"],
                len(plan["flagged_accounts"]), status)]
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _materiality_handler(payload):
    if not isinstance(payload, dict) or "rows" not in payload:
        raise ValueError("materiality needs {'rows': [...], "
                         "'basis_amount': ...}")
    if "basis_amount" not in payload:
        raise ValueError("materiality needs 'basis_amount'")
    return materiality_report(materiality_plan(payload))


HANDLERS = {"audit.materiality": _materiality_handler}
INFO = {
    "audit.materiality": ("احسب الأهمية النسبية والأداء ودرجة "
                          "مخاطر كل حساب من ميزان مراجعة — نموذج "
                          "حسابي لا قرار مراجعة",
                          "rows, basis, basis_amount"),
}
