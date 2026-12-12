"""بوابة التحليل المركب لميزان المراجعة
(audit.tbtrend).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من
دراسة عقد kosif199022-jpg/smart-trial-balance-
review @ 9b646fd7 (خريطة المصادر: «تعيين دليل
الحسابات تم؛ بقي: التحليل المركب» — تعيين الدليل
نُقل في ``coa_map.py`` وبقي التحليل المركب).
لا كود ولا نص منقول؛ التحليل إجراءات تحليلية
عامة: تحليل تدفق (flux) بين فترات، ونسب مالية
من مجاميع الفئات، وفحص بنفورد للرقم الأول.

الفرق عن القدرات القريبة (تحقّق بالبحث في
white_rose: لا benford ولا flux محاسبي ولا
current_ratio): ``audit.py`` ميزان فترة واحدة
وتسوية، و``materiality.py`` أهمية ودرجة مخاطر
من فترة سابقة واحدة، و``coa_map.py`` تعيين
أسماء الحسابات على دليل قياسي؛ لا شيء قبلها
جمع اتجاه متعدد الفترات وتدفقًا مشروحًا ونسبًا
لكل فترة وبنفورد في بوابة واحدة.

- :func:`tbtrend_compile` تجميع التحليل المركب.
- :func:`tbtrend_export_json_text` تصدير JSON.
- :func:`tbtrend_export_csv_text` تصدير CSV.
- البوابة ``tbtrend_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  periods, accounts, threshold_pct, materiality,
  rendered, status, accepted} بسبع ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: إجراءات تحليلية حسابية حتمية
(stdlib فقط) للفرز وترتيب الأولويات؛ انحراف
بنفورد أو تدفق كبير إشارة فحص لا إثبات خطأ،
ولا ينتج هذا رأي مراجعة.
"""

import csv
import hashlib
import io
import json
import math

from .gate_report import gate_plan as _gate_plan
from .gate_report import gate_check as _gate_check
from .gate_report import gate_report as _gate_report
from .gate_report import gate_text_fn as _gate_text_fn
from .gate_report import \
    gate_apply_accepted as _gate_apply_accepted
from .gate_report import \
    gate_evaluate as _gate_evaluate
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_finding_adder_declared as \
    _gate_finding_adder_declared
from .gate_report import \
    gate_normalise as _gate_normalise

CAPABILITY = "audit.tbtrend"

TBTREND_GUARANTEES = (
    ("declared", "board name and contract-only "
     "licence are declared; a claimed "
     "non-contract licence blocks"),
    ("periods", "at least two ordered period "
     "labels, unique; fewer or duplicated periods "
     "block"),
    ("accounts", "every account has a unique code, "
     "a known category and one finite balance per "
     "period; a duplicate, unknown category or "
     "length mismatch blocks"),
    ("flux", "last-vs-prior change is measured per "
     "account; a change at or over the threshold "
     "percent (and materiality, when declared) "
     "without a written explanation blocks"),
    ("ratios", "per-period category totals give "
     "debt, equity, margin, ROA and expense "
     "ratios; a zero denominator with a non-zero "
     "numerator is named, never silently zero"),
    ("benford", "first-digit distribution of "
     "non-zero balances is measured against "
     "log10(1+1/d) with MAD conformity bands; "
     "nonconformity warns, a thin sample warns"),
    ("totals", "totals are measured: accounts, "
     "flagged flux, trend directions, ratio rows; "
     "compile and JSON/CSV exports are "
     "deterministic and hashed"),
)
TBTREND_STATUSES = ("completed", "failed")
TBTREND_MAX_ITEMS = 65536
TBTREND_CATEGORIES = ("asset", "liability",
                      "equity", "revenue", "expense")
TBTREND_BENFORD_MIN_N = 50


def _num(value, what):
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError("tbtrend %s must be a "
                         "number" % what)
    out = float(value)
    if not math.isfinite(out):
        raise ValueError("tbtrend %s must be finite"
                         % what)
    return out


def _direction(balances):
    diffs = [b - a for a, b in
             zip(balances, balances[1:])]
    if all(d == 0 for d in diffs):
        return "flat"
    if all(d >= 0 for d in diffs):
        return "up"
    if all(d <= 0 for d in diffs):
        return "down"
    return "mixed"


def _ratio(num, den, name, period, bad):
    if den == 0:
        if num != 0:
            bad.append("%s@%s" % (name, period))
        return None
    return round(num / den, 6)


def tbtrend_compile(periods, accounts,
                    threshold_pct=20.0,
                    materiality=None):
    """تجمّع التحليل المركب: فترات مرتبة وحسابات
    بفئة ورصيد لكل فترة؛ تدفق آخر فترة مقابل
    سابقتها مع عتبة نسبة وأهمية اختيارية وشرح
    إلزامي للمُعلَّم، واتجاه ونمو مركب لكل حساب،
    ونسب لكل فترة من مجاميع الفئات، وبنفورد
    للرقم الأول مع MAD. ترجع مجاميع مقاسة وقوائم
    صفوف سيئة وبصمة محتوى. ترفع ValueError على
    أشكال مشوّهة؛ الانتهاكات الدلالية في stats."""
    if not isinstance(periods, list) \
            or not isinstance(accounts, list):
        raise ValueError("tbtrend periods and "
                         "accounts must be lists")
    if len(accounts) > TBTREND_MAX_ITEMS:
        raise ValueError("tbtrend accounts too many")
    threshold = _num(threshold_pct, "threshold_pct")
    floor = None
    if materiality is not None:
        floor = abs(_num(materiality, "materiality"))
    labels = [str(p or "").strip() for p in periods]
    bad_periods = len(labels) < 2 \
        or any(not p for p in labels) \
        or len(set(labels)) != len(labels)
    rows, bad_accounts, duplicates = [], [], []
    seen = set()
    flagged, unexplained = [], []
    totals = {c: [0.0] * len(labels)
              for c in TBTREND_CATEGORIES}
    digits = []
    for index, raw in enumerate(accounts):
        if not isinstance(raw, dict):
            bad_accounts.append("accounts[%d]" % index)
            continue
        code = str(raw.get("code") or "").strip()
        category = str(raw.get("category") or "") \
            .strip().lower()
        balances = raw.get("balances")
        ok = bool(code) \
            and category in TBTREND_CATEGORIES \
            and isinstance(balances, list) \
            and len(balances) == len(labels) \
            and all(isinstance(b, (int, float))
                    and not isinstance(b, bool)
                    and math.isfinite(float(b))
                    for b in balances)
        if not ok:
            bad_accounts.append(
                code or "accounts[%d]" % index)
            continue
        if code in seen:
            duplicates.append(code)
            continue
        seen.add(code)
        vals = [float(b) for b in balances]
        for i, v in enumerate(vals):
            totals[category][i] += v
            if v != 0:
                scaled = abs(v) / 10.0 ** math.floor(
                    math.log10(abs(v)))
                digits.append(min(9, max(
                    1, int(scaled))))
        prior = vals[-2] if len(vals) > 1 else vals[-1]
        last = vals[-1]
        change = last - prior
        pct = None if prior == 0 else \
            change / abs(prior) * 100.0
        is_flagged = (
            (pct is not None
             and abs(pct) >= threshold)
            or (prior == 0 and last != 0)) and (
            floor is None or abs(change) >= floor)
        explanation = str(
            raw.get("explanation") or "").strip()
        if is_flagged:
            flagged.append(code)
            if not explanation:
                unexplained.append(code)
        cagr = None
        if vals[0] > 0 and vals[-1] > 0 \
                and len(vals) > 1:
            cagr = round(((vals[-1] / vals[0])
                          ** (1.0 / (len(vals) - 1))
                          - 1.0) * 100.0, 6)
        rows.append({
            "code": code, "category": category,
            "balances": [round(v, 6) for v in vals],
            "change": round(change, 6),
            "change_pct": (round(pct, 6)
                           if pct is not None
                           else None),
            "flagged": is_flagged,
            "explained": bool(explanation),
            "direction": _direction(vals),
            "cagr_pct": cagr})
    rows.sort(key=lambda r: r["code"])
    bad_ratios, ratio_rows = [], []
    for i, period in enumerate(labels):
        asset = totals["asset"][i]
        liab = totals["liability"][i]
        equity = totals["equity"][i]
        revenue = totals["revenue"][i]
        expense = totals["expense"][i]
        profit = revenue - expense
        ratio_rows.append({
            "period": period,
            "debt_ratio": _ratio(liab, asset,
                                 "debt_ratio",
                                 period, bad_ratios),
            "equity_ratio": _ratio(equity, asset,
                                   "equity_ratio",
                                   period, bad_ratios),
            "net_margin": _ratio(profit, revenue,
                                 "net_margin",
                                 period, bad_ratios),
            "roa": _ratio(profit, asset, "roa",
                          period, bad_ratios),
            "expense_ratio": _ratio(expense, revenue,
                                    "expense_ratio",
                                    period,
                                    bad_ratios)})
    counts = {d: digits.count(d)
              for d in range(1, 10)}
    n = sum(counts.values())
    mad = None
    conformity = "insufficient"
    if n:
        mad = round(sum(
            abs(counts[d] / n
                - math.log10(1 + 1.0 / d))
            for d in range(1, 10)) / 9.0, 6)
        if n >= TBTREND_BENFORD_MIN_N:
            conformity = (
                "close" if mad <= 0.006 else
                "acceptable" if mad <= 0.008 else
                "marginal" if mad <= 0.010 else
                "nonconformity")
    stats = {
        "bad_periods": bad_periods,
        "bad_accounts": sorted(bad_accounts),
        "duplicate_accounts": sorted(duplicates),
        "flagged": sorted(flagged),
        "unexplained": sorted(unexplained),
        "bad_ratios": sorted(bad_ratios),
        "accounts": len(rows),
        "periods": len(labels),
        "directions": {d: sum(
            1 for r in rows if r["direction"] == d)
            for d in ("up", "down", "flat",
                      "mixed")},
        "benford_n": n, "benford_mad": mad,
        "benford_conformity": conformity}
    out = {"periods": labels,
           "threshold_pct": threshold,
           "materiality": floor,
           "accounts": rows, "ratios": ratio_rows,
           "category_totals": {
               c: [round(v, 6) for v in vals]
               for c, vals in totals.items()},
           "benford_counts": {str(d): counts[d]
                              for d in counts},
           "stats": stats}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def tbtrend_export_json_text(compiled):
    """تصدير JSON حتمي للمجمّع."""
    return json.dumps(compiled, sort_keys=True,
                      indent=1, ensure_ascii=False)


def tbtrend_export_csv_text(compiled):
    """تصدير CSV حتمي: سطر لكل حساب."""
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["code", "category", "change",
                     "change_pct", "flagged",
                     "explained", "direction",
                     "cagr_pct"])
    for row in compiled["accounts"]:
        writer.writerow([
            row["code"], row["category"],
            row["change"], row["change_pct"],
            row["flagged"], row["explained"],
            row["direction"], row["cagr_pct"]])
    return buf.getvalue()


def _tbtrend_kwargs(d):
    return {"threshold_pct": d.get(
                "threshold_pct", 20.0),
            "materiality": d.get("materiality")}


def _tbtrend_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    name = board.get("name") if isinstance(
        board, dict) else None
    if not str(name or "").strip():
        add("tbtrend-board-missing", "error",
            "board name is not declared",
            "declare board{name}")
    licence = d.get("licence") \
        if isinstance(d, dict) else None
    if licence != "contract-only":
        add("tbtrend-licence", "error",
            "licence %r is not contract-only"
            % (licence,),
            "declare licence contract-only")
    rendered = d.get("rendered") \
        if isinstance(d, dict) else None
    periods = d.get("periods") \
        if isinstance(d, dict) else None
    accounts = d.get("accounts") \
        if isinstance(d, dict) else None
    complete = isinstance(rendered, dict) \
        and isinstance(periods, list) \
        and isinstance(accounts, list) \
        and bool(accounts)
    verified = False
    facts = {}
    if isinstance(periods, list) \
            and isinstance(accounts, list) \
            and accounts:
        try:
            proof = tbtrend_compile(
                periods, accounts,
                **_tbtrend_kwargs(d))
        except ValueError as exc:
            add("tbtrend-shape", "error", str(exc),
                "fix the declared periods/accounts "
                "shape", "accounts")
            proof = None
        if proof is not None:
            st = proof["stats"]
            facts = {"accounts": st["accounts"],
                     "periods": st["periods"],
                     "flagged": len(st["flagged"]),
                     "benford_mad":
                         st["benford_mad"],
                     "benford_conformity":
                         st["benford_conformity"],
                     "sha256": proof["sha256"]}
            checks = [
                (st["bad_periods"],
                 "tbtrend-periods",
                 "periods must be at least two "
                 "unique ordered labels",
                 "declare two or more unique "
                 "periods", "periods"),
                (st["bad_accounts"],
                 "tbtrend-bad-account",
                 "bad account %s (code, category, "
                 "one balance per period)"
                 % (st["bad_accounts"],),
                 "fix each account declaration",
                 "accounts"),
                (st["duplicate_accounts"],
                 "tbtrend-duplicate-account",
                 "duplicate account code %s"
                 % (st["duplicate_accounts"],),
                 "one row per account code",
                 "accounts"),
                (st["unexplained"],
                 "tbtrend-flux-unexplained",
                 "flagged flux without a written "
                 "explanation: %s"
                 % (st["unexplained"],),
                 "explain every flagged movement "
                 "or waive with a reason", "flux"),
                (st["bad_ratios"],
                 "tbtrend-ratio-denominator",
                 "ratio with zero denominator and "
                 "non-zero numerator: %s"
                 % (st["bad_ratios"],),
                 "check category totals for that "
                 "period", "ratios"),
            ]
            for hit, code, message, fix, stage \
                    in checks:
                if hit:
                    add(code, "error", message, fix,
                        stage)
            if st["benford_conformity"] == \
                    "nonconformity":
                add("tbtrend-benford-nonconformity",
                    "warning",
                    "Benford MAD %s is in the "
                    "nonconformity band (n=%d); a "
                    "screening signal, not proof"
                    % (st["benford_mad"],
                       st["benford_n"]),
                    "inspect first-digit sources "
                    "before relying on the balances",
                    "benford")
            elif st["benford_conformity"] == \
                    "insufficient":
                add("tbtrend-benford-thin",
                    "warning",
                    "Benford sample n=%d under %d; "
                    "conformity not judged"
                    % (st["benford_n"],
                       TBTREND_BENFORD_MIN_N),
                    "add balances or accept the "
                    "thin sample explicitly",
                    "benford")
            if complete:
                if rendered != proof:
                    add("tbtrend-rendered-mismatch",
                        "error",
                        "rendered tbtrend compile "
                        "differs from tbtrend_compile "
                        "output",
                        "ship tbtrend_compile(...) "
                        "verbatim", "totals")
                else:
                    verified = True
    elif accounts is not None:
        add("tbtrend-accounts-empty", "error",
            "accounts must be a non-empty list",
            "declare at least one account",
            "accounts")
    status = d.get("status", "completed") \
        if isinstance(d, dict) else "completed"
    if status not in TBTREND_STATUSES:
        add("tbtrend-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed")
    elif status == "failed":
        add("tbtrend-output-failed", "error",
            "tbtrend marked failed",
            "recompile the analysis; do not ship")
    return findings, complete, verified, facts


def _tbtrend_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "tbtrend", raw, accepted, errors_first=True)


def _tbtrend_evaluate(d):
    return _gate_evaluate(_tbtrend_raw_findings,
                          _tbtrend_apply_accepted, d)


def _tbtrend_normalise(d):
    return _gate_normalise(
        d, "tbtrend",
        ("board", "licence", "periods", "accounts"),
        _tbtrend_kwargs)


def tbtrend_plan(d):
    """تخطّط بوابة tbtrend. ``d`` هي {"board":
    {"name"}, "licence": "contract-only",
    "periods", "accounts", "threshold_pct"?,
    "materiality"?, "rendered": <tbtrend_compile
    output>, "status", "accepted": [...]}.
    الجاهزية تحتاج صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("tbtrend", _tbtrend_normalise,
                      _tbtrend_evaluate, d)


def tbtrend_check(plan):
    """تتحقق من قاموس :func:`tbtrend_plan`؛
    النتائج تُشتق من جديد ولا تُوثق."""
    return _gate_check("tbtrend", "a",
                       _tbtrend_evaluate,
                       tbtrend_coverage, plan)


def tbtrend_report(plan):
    """نتيجة البوابة + عدّات لكل كود."""
    return _gate_report(tbtrend_check, tbtrend_text,
                        plan)


tbtrend_text = _gate_text_fn(
    "tbtrend", tbtrend_check,
    doc="ملخص سطر واحد + سطر لكل نتيجة.")


def tbtrend_coverage():
    """ضمانات tbtrend السبع، كلها مفروضة: الوردة
    البيضاء تحسب التدفق والنسب وبنفورد محليًا من
    أرصدة معلنة؛ حكم المراجع على الإشارات يبقى
    خارجًا."""
    return _gate_coverage(
        TBTREND_GUARANTEES,
        [("declared", "covered",
          "board, contract-only licence"),
         ("periods", "covered",
          "two or more unique periods"),
         ("accounts", "covered",
          "unique codes, category, balances"),
         ("flux", "covered",
          "flagged movement needs explanation"),
         ("ratios", "covered",
          "per-period ratios, named zero "
          "denominators"),
         ("benford", "covered",
          "first-digit MAD conformity"),
         ("totals", "covered",
          "measured totals, hashed exports")])


def _handler(payload):
    """حكم audit.tbtrend على حزمة معلنة.

    بحمولة فيها periods وaccounts بلا rendered
    يُجمَّع التحليل هنا أولًا (mode: "measure")؛
    بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("tbtrend needs a dict "
                         "payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if bundle.get("periods") is None \
                or bundle.get("accounts") is None:
            raise ValueError("tbtrend needs "
                             "rendered, or "
                             "periods+accounts")
        bundle["rendered"] = tbtrend_compile(
            bundle["periods"], bundle["accounts"],
            **_tbtrend_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = tbtrend_report(tbtrend_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة التحليل المركب لميزان المراجعة: "
        "تدفق آخر فترة مقابل سابقتها بعتبة نسبة "
        "وأهمية وشرح إلزامي للمُعلَّم، واتجاه ونمو "
        "مركب لكل حساب، ونسب دين وحقوق وهامش وعائد "
        "ومصروف لكل فترة، وبنفورد للرقم الأول "
        "بـMAD، وتصدير JSON وCSV مبصوم قبل الشحن "
        "(tbtrend trial balance composite analysis "
        "flux ratios benford trend cagr analytical "
        "procedures smart-trial-balance-review)",
        "board{name}, licence, periods, accounts, "
        "threshold_pct?, materiality?, rendered? | "
        "periods+accounts, accepted?"),
}
