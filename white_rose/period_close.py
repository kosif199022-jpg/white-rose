"""قائمة قفل فترة: تحققات قبل إغلاق فترة محاسبية.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة أشكال
``audit.trial_balance`` و``audit.reconcile`` الموجودة في
``white_rose/audit.py`` (أشكال المدخلات فقط — لا استيراد ولا
نسخ كود)؛ قائمة التحققات الخمس مأخوذة من مواصفات شريحة النقل
نفسها. لم تُقرأ مستودعات المصدر (``kosif199022-jpg/-`` و
``kosif-earth-ci-fork``) في هذه الشريحة لأن المواصفة كاملة،
ولم يُنسَخ منها شيء.

* توازن ميزان المراجعة: مجموع المدين = مجموع الدائن.
* لا بنود غير مطابَقة: مطابقة المراجع بالمبالغ المجمّعة
  بالمطابقة التامة للمرجع، بلا تخمين.
* لا نقد سالب: كل رصيد نقدي >= صفر.
* كل القيود مرحّلة: كل قيد في الفترة بحالة ``posted``.
* الفترة السابقة مقفلة: إشارة صريحة من المتصل.

كل تحقق ناجح/فاشل مع دليله (أرقام ومراجع)، وحكم إغلاق
إجمالي: يُسمَح بالإغلاق فقط إن نجحت التحققات الخمسة كلها.

قيد صريح: هذا نموذج قائمة تحقق حسابية فقط، وليس قرار قفل
محاسبي مهنيًا ولا رأي تدقيق؛ لا يغني عن مراجعة محاسب
مؤهل، ولا يثبت سلامة القوائم المالية.

المكتبة القياسية فقط. المبالغ سلاسل عشرية دقيقة
(``Decimal``)؛ النقد قد يكون سالبًا في المدخل ليفحصه
التحقق، أما ميزان المراجعة فمبالغه غير سالبة كالمعتاد.
"""

import re
from decimal import Decimal, localcontext

PERIOD_CLOSE_KIND = "white-rose-period-close/1"

_MONEY = re.compile(r"(?:0|[1-9][0-9]{0,14})(?:\.[0-9]{1,6})?")
_SIGNED_MONEY = re.compile(
    r"-?(?:0|[1-9][0-9]{0,14})(?:\.[0-9]{1,6})?")
_LIMIT = 10_000

_CHECKS = ("trial-balance-balanced", "no-unmatched-items",
           "no-negative-cash", "all-entries-posted",
           "previous-period-closed")

_LIMITATION = ("نموذج قائمة تحقق حسابية فقط — ليس قرار قفل محاسبي "
               "مهنيًا ولا رأي تدقيق، ولا يغني عن مراجعة محاسب مؤهل.")


def _label(value):
    """تسمية حساب أو مرجع أو قيد: نص غير فارغ بلا محارف تحكم."""
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= 120:
        raise ValueError("period_close: expected a nonempty label "
                         "string (1-120 chars)")
    label = value.strip()
    if not label.isprintable():
        raise ValueError("period_close: control characters are not "
                         "allowed in labels")
    return label


def _amount(value, signed=False):
    """مبلغ عشري دقيق من سلسلة؛ السالب مسموح للنقد فقط."""
    pattern = _SIGNED_MONEY if signed else _MONEY
    if (not isinstance(value, str) or len(value) > 23
            or not pattern.fullmatch(value)):
        raise ValueError("period_close: expected a decimal string "
                         "with at most six fractional digits"
                         + (" (sign allowed)" if signed else ""))
    return Decimal(value)


def _exact(number):
    return format(number, "f")


def _rows(payload, key):
    if not isinstance(payload, dict):
        raise ValueError("period_close: expected a JSON object")
    rows = payload.get(key)
    if not isinstance(rows, list) or len(rows) > _LIMIT:
        raise ValueError("period_close: %s must be an array with at "
                         "most %d rows" % (key, _LIMIT))
    return rows


def _trial_balance(rows):
    """اجمع ميزان المراجعة: مدين/دائن/فرق + صفوف بجانبين."""
    with localcontext() as ctx:
        ctx.prec = 32
        debit = credit = Decimal(0)
        both_sides = []
        for index, row in enumerate(rows, 1):
            if not isinstance(row, dict):
                raise ValueError("period_close: each trial-balance "
                                 "row must be an object")
            _label(row.get("account"))
            d = _amount(row.get("debit"))
            c = _amount(row.get("credit"))
            debit += d
            credit += c
            if d and c:
                both_sides.append(index)
        difference = debit - credit
        return {"row_count": len(rows),
                "total_debit": _exact(debit),
                "total_credit": _exact(credit),
                "difference": _exact(difference),
                "balanced": difference == 0,
                "rows_with_both_sides": both_sides}


def _group(rows):
    """اجمع المبالغ حسب المرجع التام؛ يعيد (المجاميع، المكررات)."""
    amounts, counts = {}, {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("period_close: each reconciliation row "
                             "must be an object")
        key = _label(row.get("reference"))
        amount = _amount(row.get("amount"))
        amounts[key] = amounts.get(key, Decimal(0)) + amount
        counts[key] = counts.get(key, 0) + 1
    return amounts, sorted(k for k, n in counts.items() if n > 1)


def _reconcile(left, right):
    """قارن مجموعي الطرفين بالمرجع التام بلا تخمين مطابقة."""
    with localcontext() as ctx:
        ctx.prec = 32
        l_values, l_dupes = _group(left)
        r_values, r_dupes = _group(right)
        shared = l_values.keys() & r_values.keys()
        mismatch = [
            {"reference": key, "left": _exact(l_values[key]),
             "right": _exact(r_values[key]),
             "difference": _exact(l_values[key] - r_values[key])}
            for key in sorted(shared) if l_values[key] != r_values[key]
        ]
        return {
            "matched_reference_count": len(shared) - len(mismatch),
            "left_only": sorted(l_values.keys() - r_values.keys()),
            "right_only": sorted(r_values.keys() - l_values.keys()),
            "amount_mismatches": mismatch,
            "left_duplicate_references": l_dupes,
            "right_duplicate_references": r_dupes,
            "unmatched_count": (len(l_values.keys() - r_values.keys())
                                + len(r_values.keys() - l_values.keys())
                                + len(mismatch)),
        }


def _cash(rows):
    """اقرأ أرصدة النقد؛ السالب مسموح هنا ليفحصه التحقق."""
    out = []
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("period_close: each cash row must be "
                             "an object")
        account = _label(row.get("account"))
        balance = _amount(row.get("balance"), signed=True)
        out.append({"account": account, "balance": _exact(balance),
                    "negative": balance < 0})
    return out


def _entries(rows):
    """اقرأ القيود؛ كل قيد يحمل معرّفًا وحالة ترحيل صريحة."""
    out = []
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("period_close: each entry must be "
                             "an object")
        entry_id = _label(row.get("id"))
        posted = row.get("posted")
        if not isinstance(posted, bool):
            raise ValueError("period_close: entry %r needs a boolean "
                             "'posted' flag" % entry_id)
        out.append({"id": entry_id, "posted": posted})
    return out


def period_close_plan(payload):
    """حوّل مدخل قفل الفترة إلى خطة تحقق.

    المدخل: ``{"period", "previous_period_closed",
    "trial_balance": {"rows": [...]},
    "reconciliation": {"left": [...], "right": [...]},
    "cash": [...], "entries": [...]}``. كل الحقول مطلوبة
    عدا ``cash`` و``entries`` (قائمتان فارغتان إن غابتا).
    """
    if not isinstance(payload, dict):
        raise ValueError("period_close: expected a JSON object")
    period = payload.get("period")
    if not isinstance(period, str) or not period.strip():
        raise ValueError("period_close: 'period' must be a nonempty "
                         "string, e.g. '2026-12'")
    previous = payload.get("previous_period_closed")
    if not isinstance(previous, bool):
        raise ValueError("period_close: 'previous_period_closed' "
                         "must be a boolean")
    trial = payload.get("trial_balance")
    if not isinstance(trial, dict):
        raise ValueError("period_close: 'trial_balance' must be an "
                         "object with 'rows'")
    recon = payload.get("reconciliation")
    if not isinstance(recon, dict):
        raise ValueError("period_close: 'reconciliation' must be an "
                         "object with 'left' and 'right'")
    tb = _trial_balance(_rows(trial, "rows"))
    rc = _reconcile(_rows(recon, "left"), _rows(recon, "right"))
    cash_in = payload.get("cash", [])
    if not isinstance(cash_in, list):
        raise ValueError("period_close: 'cash' must be an array")
    cash = _cash(cash_in)
    entries_in = payload.get("entries", [])
    if not isinstance(entries_in, list):
        raise ValueError("period_close: 'entries' must be an array")
    entries = _entries(entries_in)
    return {"kind": PERIOD_CLOSE_KIND,
            "period": period.strip(),
            "previous_period_closed": previous,
            "trial_balance": tb, "reconciliation": rc,
            "cash": cash, "entries": entries,
            "cash_account_count": len(cash),
            "entry_count": len(entries),
            "unposted_entry_ids": [e["id"] for e in entries
                                   if not e["posted"]],
            "negative_cash_accounts": [c["account"] for c in cash
                                       if c["negative"]]}


def _require_plan(plan):
    if (not isinstance(plan, dict) or plan.get("kind") != PERIOD_CLOSE_KIND
            or "trial_balance" not in plan
            or "reconciliation" not in plan):
        raise ValueError("not a period_close_plan dict")


def period_close_check(plan):
    """افحص خطة قفل الفترة: 5 تحققات، كل واحد بدليله.

    الفشل في أي تحقق يمنع الإغلاق (``close_allowed`` خطأ).
    """
    _require_plan(plan)
    checks = []
    tb = plan["trial_balance"]
    checks.append({
        "code": "trial-balance-balanced",
        "passed": bool(tb["balanced"]),
        "message": ("trial balance balanced: debit %s = credit %s"
                    % (tb["total_debit"], tb["total_credit"]))
        if tb["balanced"] else
        ("trial balance out of balance: debit %s, credit %s, "
         "difference %s" % (tb["total_debit"], tb["total_credit"],
                            tb["difference"])),
        "hint": ("no action needed" if tb["balanced"] else
                 "post the correcting entries before closing"),
        "evidence": {"total_debit": tb["total_debit"],
                     "total_credit": tb["total_credit"],
                     "difference": tb["difference"],
                     "row_count": tb["row_count"],
                     "rows_with_both_sides":
                         tb["rows_with_both_sides"]},
    })
    rc = plan["reconciliation"]
    checks.append({
        "code": "no-unmatched-items",
        "passed": rc["unmatched_count"] == 0,
        "message": ("all references matched (%d)"
                    % rc["matched_reference_count"])
        if rc["unmatched_count"] == 0 else
        ("%d unmatched item(s): %d left-only, %d right-only, "
         "%d amount mismatch(es)"
         % (rc["unmatched_count"], len(rc["left_only"]),
            len(rc["right_only"]), len(rc["amount_mismatches"]))),
        "hint": ("no action needed" if rc["unmatched_count"] == 0
                 else "clear or investigate every unmatched item "
                 "before closing"),
        "evidence": {"matched_reference_count":
                     rc["matched_reference_count"],
                     "left_only": rc["left_only"],
                     "right_only": rc["right_only"],
                     "amount_mismatches": rc["amount_mismatches"],
                     "left_duplicate_references":
                     rc["left_duplicate_references"],
                     "right_duplicate_references":
                     rc["right_duplicate_references"]},
    })
    neg = plan["negative_cash_accounts"]
    checks.append({
        "code": "no-negative-cash",
        "passed": not neg,
        "message": ("no negative cash in %d account(s)"
                    % plan["cash_account_count"]) if not neg else
        ("negative cash in %d account(s): %s"
         % (len(neg), ", ".join(neg))),
        "hint": ("no action needed" if not neg else
                 "investigate the negative cash balance(s) before "
                 "closing"),
        "evidence": {"cash_account_count": plan["cash_account_count"],
                     "negative_cash_accounts": neg},
    })
    unposted = plan["unposted_entry_ids"]
    checks.append({
        "code": "all-entries-posted",
        "passed": not unposted,
        "message": ("all %d entries posted"
                    % plan["entry_count"]) if not unposted else
        ("%d unposted entr(ies): %s"
         % (len(unposted), ", ".join(unposted))),
        "hint": ("no action needed" if not unposted else
                 "post or void the unposted entries before closing"),
        "evidence": {"entry_count": plan["entry_count"],
                     "unposted_entry_ids": unposted},
    })
    checks.append({
        "code": "previous-period-closed",
        "passed": bool(plan["previous_period_closed"]),
        "message": ("previous period is closed"
                    if plan["previous_period_closed"] else
                    "previous period is still open"),
        "hint": ("no action needed"
                 if plan["previous_period_closed"] else
                 "close the previous period first"),
        "evidence": {"previous_period_closed":
                     bool(plan["previous_period_closed"])},
    })
    failed = [c["code"] for c in checks if not c["passed"]]
    return {"ok": not failed, "passed": len(checks) - len(failed),
            "failed": len(failed), "failed_codes": failed,
            "close_allowed": not failed, "checks": checks}


def period_close_report(plan):
    """تقرير قفل الفترة: التحققات + الأدلة + حكم الإغلاق."""
    _require_plan(plan)
    check = period_close_check(plan)
    result = {"capability": "audit.period_close",
              "kind": PERIOD_CLOSE_KIND,
              "period": plan["period"],
              "close_allowed": check["close_allowed"],
              "passed": check["passed"], "failed": check["failed"],
              "failed_codes": check["failed_codes"],
              "ok": check["ok"], "checks": check["checks"],
              "trial_balance": plan["trial_balance"],
              "reconciliation": plan["reconciliation"],
              "cash_account_count": plan["cash_account_count"],
              "entry_count": plan["entry_count"],
              "limitation": _LIMITATION}
    result["text"] = period_close_text(plan)
    return result


def period_close_text(plan):
    """سطور ملخصة: سطر للحكم وسطر لكل تحقق."""
    _require_plan(plan)
    check = period_close_check(plan)
    status = ("يُسمَح بالإغلاق" if check["close_allowed"]
              else "%d تحقق فاشل — الإغلاق ممنوع"
              % check["failed"])
    lines = ["قفل فترة %s: %d/%d تحققات ناجحة — %s"
             % (plan["period"], check["passed"],
                len(check["checks"]), status)]
    for c in check["checks"]:
        mark = "✓" if c["passed"] else "✗"
        lines.append("%s [%s] %s" % (mark, c["code"], c["message"]))
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _period_close_handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("period_close needs a payload object")
    return period_close_report(period_close_plan(payload))


HANDLERS = {"audit.period_close": _period_close_handler}
INFO = {
    "audit.period_close": ("قائمة قفل فترة مع تحققات: توازن ميزان "
                           "المراجعة، لا بنود غير مطابَقة، لا نقد "
                           "سالب، كل القيود مرحّلة، الفترة السابقة "
                           "مقفلة — نموذج تحقق وليس قرار قفل مهنيًا",
                           "period, trial_balance, reconciliation"),
}
