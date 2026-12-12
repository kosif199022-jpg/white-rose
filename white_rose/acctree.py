"""بوابة شجرة دليل الحسابات والتجميع
(audit.acctree).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من
دراسة عقد kosif199022-jpg/- @ a48db7e9
(ALTAREEQ؛ خريطة المصادر: «قائمة قفل الفترات
تم؛ بقي: محاسبة الأعمال الكاملة والشجرة» —
قفل الفترات نُقل في ``period_close.py`` وبقيت
الشجرة). لا كود ولا نص منقول؛ الشجرة بنية
محاسبية عامة: حسابات بأب وأبناء، ترحيل على
الأوراق فقط، وتجميع (rollup) حتى الجذور.

الفرق عن القدرات القريبة (تحقّق بالبحث في
white_rose: لا account tree ولا tree rollup):
``coa_map.py`` يعيّن أسماء حسابات على دليل
قياسي ولا يتحقق من شجرة ولا يجمعها، و``audit.py``
ميزان مراجعة مسطح، و``ledger_match.py`` مطابقة
قيود؛ لا شيء قبلها تحقق من سلامة الشجرة
(يتيم/دورة/ترحيل على غير ورقة/حساب معطّل)
وجمع المدين والدائن بدقة Decimal حتى الجذور
مع توازن الميزان.

- :func:`acctree_compile` تجميع الشجرة والتجميع.
- :func:`acctree_export_json_text` تصدير JSON.
- :func:`acctree_export_csv_text` تصدير CSV.
- البوابة ``acctree_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  accounts, postings, rendered, status,
  accepted} بسبع ضمانات. الإعفاءات بكود دقيق +
  سبب.

حد صريح: نموذج بنية وتجميع حسابي حتمي
(Decimal دقيق، stdlib فقط)؛ ليس نظام محاسبة
أعمال كاملًا ولا يرحّل قيودًا حقيقية ولا ينتج
قوائم مالية معتمدة.
"""

import csv
import hashlib
import io
import json
from decimal import Decimal, InvalidOperation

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

CAPABILITY = "audit.acctree"

ACCTREE_GUARANTEES = (
    ("declared", "board name and contract-only "
     "licence are declared; a claimed "
     "non-contract licence blocks"),
    ("tree", "every account code is unique, every "
     "parent is known, and the parent graph is "
     "acyclic; a duplicate, orphan or cycle "
     "blocks"),
    ("types", "every account carries a known type "
     "and a normal side (declared or the type "
     "default); a child whose type differs from "
     "its root warns"),
    ("postings", "postings land only on known, "
     "active leaf accounts with non-negative "
     "Decimal debit/credit; a posting on a "
     "parent, inactive or unknown account blocks"),
    ("rollup", "debit and credit roll up exactly "
     "from leaves to roots; every node total "
     "equals its own postings plus its children"),
    ("balance", "total debit equals total credit "
     "across the tree; an unbalanced trial "
     "balance blocks"),
    ("totals", "totals are measured: accounts, "
     "leaves, roots, max depth, posted leaves; "
     "compile and JSON/CSV exports are "
     "deterministic and hashed"),
)
ACCTREE_STATUSES = ("completed", "failed")
ACCTREE_MAX_ITEMS = 65536
ACCTREE_TYPES = ("asset", "liability", "equity",
                 "revenue", "expense")
ACCTREE_NORMAL_DEFAULT = {
    "asset": "debit", "expense": "debit",
    "liability": "credit", "equity": "credit",
    "revenue": "credit"}


def _amount(value):
    """Decimal دقيق من نص أو رقم؛ غير الصالح None."""
    if isinstance(value, bool) \
            or not isinstance(value, (int, float, str)):
        return None
    try:
        out = Decimal(str(value).strip())
    except (InvalidOperation, ValueError):
        return None
    if not out.is_finite() or out < 0:
        return None
    return out


def _fmt(value):
    return format(value.normalize(), "f") \
        if value else "0"


def accttree_compile(accounts, postings=None):
    """تجمّع شجرة دليل الحسابات: حسابات بكود وأب
    ونوع وجانب طبيعي ونشاط، وترحيلات مدين/دائن
    على الأوراق؛ تحقق من اليتيم والدورة والتكرار،
    وتجميع Decimal دقيق حتى الجذور، ورصيد موقع
    بالجانب الطبيعي، وتوازن إجمالي. ترجع مجاميع
    مقاسة وقوائم صفوف سيئة وبصمة محتوى. ترفع
    ValueError على أشكال مشوّهة؛ الانتهاكات
    الدلالية تهبط في ``stats``."""
    if not isinstance(accounts, list):
        raise ValueError("acctree accounts must be "
                         "a list")
    if postings is not None \
            and not isinstance(postings, list):
        raise ValueError("acctree postings must be "
                         "a list")
    if len(accounts) > ACCTREE_MAX_ITEMS \
            or len(postings or []) > ACCTREE_MAX_ITEMS:
        raise ValueError("acctree too many items")
    nodes, bad_accounts, duplicates = {}, [], []
    for index, raw in enumerate(accounts):
        if not isinstance(raw, dict):
            bad_accounts.append("accounts[%d]" % index)
            continue
        code = str(raw.get("code") or "").strip()
        parent = raw.get("parent")
        parent = str(parent).strip() \
            if parent not in (None, "") else None
        kind = str(raw.get("type") or "") \
            .strip().lower()
        normal = raw.get("normal")
        normal = str(normal).strip().lower() \
            if normal else ACCTREE_NORMAL_DEFAULT.get(
                kind)
        active = raw.get("active", True)
        if not code or kind not in ACCTREE_TYPES \
                or normal not in ("debit", "credit") \
                or not isinstance(active, bool):
            bad_accounts.append(
                code or "accounts[%d]" % index)
            continue
        if code in nodes:
            duplicates.append(code)
            continue
        nodes[code] = {
            "code": code, "parent": parent,
            "type": kind, "normal": normal,
            "active": active, "children": [],
            "own_debit": Decimal(0),
            "own_credit": Decimal(0)}
    orphans = []
    for node in nodes.values():
        parent = node["parent"]
        if parent is None:
            continue
        if parent not in nodes:
            orphans.append(node["code"])
        else:
            nodes[parent]["children"].append(
                node["code"])
    # دورات: تتبع الأب من كل عقدة بحد طول الشجرة
    cycles = []
    for code in nodes:
        seen, cur = set(), code
        while cur is not None and cur in nodes:
            if cur in seen:
                cycles.append(code)
                break
            seen.add(cur)
            cur = nodes[cur]["parent"]
    cycle_set = set(cycles)
    bad_postings, non_leaf, inactive = [], [], []
    unknown_postings = []
    posted = set()
    for index, raw in enumerate(postings or []):
        if not isinstance(raw, dict):
            bad_postings.append("postings[%d]" % index)
            continue
        code = str(raw.get("code") or "").strip()
        debit = _amount(raw.get("debit", 0))
        credit = _amount(raw.get("credit", 0))
        if not code or debit is None \
                or credit is None \
                or (debit == 0 and credit == 0):
            bad_postings.append(
                code or "postings[%d]" % index)
            continue
        if code not in nodes:
            unknown_postings.append(code)
            continue
        node = nodes[code]
        if node["children"]:
            non_leaf.append(code)
            continue
        if not node["active"]:
            inactive.append(code)
            continue
        node["own_debit"] += debit
        node["own_credit"] += credit
        posted.add(code)
    # تجميع من الأوراق صعودًا (ترتيب عمق تنازلي)
    depth = {}

    def _depth(code, guard):
        if code in depth:
            return depth[code]
        if code in guard or code not in nodes:
            return 0
        parent = nodes[code]["parent"]
        value = 0 if parent is None \
            or parent not in nodes else \
            _depth(parent, guard | {code}) + 1
        depth[code] = value
        return value

    for code in nodes:
        _depth(code, set())
    totals = {c: [n["own_debit"], n["own_credit"]]
              for c, n in nodes.items()}
    for code in sorted(nodes,
                       key=lambda c: -depth[c]):
        parent = nodes[code]["parent"]
        if parent in totals and code not in cycle_set:
            totals[parent][0] += totals[code][0]
            totals[parent][1] += totals[code][1]
    roots = sorted(c for c, n in nodes.items()
                   if n["parent"] is None)
    type_mismatch = []
    for code, node in nodes.items():
        cur, guard = code, set()
        while nodes[cur]["parent"] in nodes \
                and cur not in guard:
            guard.add(cur)
            cur = nodes[cur]["parent"]
        if nodes[cur]["type"] != node["type"]:
            type_mismatch.append(code)
    total_debit = sum((n["own_debit"]
                       for n in nodes.values()),
                      Decimal(0))
    total_credit = sum((n["own_credit"]
                        for n in nodes.values()),
                       Decimal(0))
    rows = []
    for code in sorted(nodes):
        node = nodes[code]
        debit, credit = totals[code]
        signed = debit - credit \
            if node["normal"] == "debit" \
            else credit - debit
        rows.append({
            "code": code, "parent": node["parent"],
            "type": node["type"],
            "normal": node["normal"],
            "active": node["active"],
            "leaf": not node["children"],
            "depth": depth[code],
            "debit": _fmt(debit),
            "credit": _fmt(credit),
            "balance": _fmt(signed)})
    stats = {
        "bad_accounts": sorted(bad_accounts),
        "duplicate_accounts": sorted(duplicates),
        "orphans": sorted(orphans),
        "cycles": sorted(cycle_set),
        "bad_postings": sorted(bad_postings),
        "unknown_postings": sorted(
            set(unknown_postings)),
        "non_leaf_postings": sorted(set(non_leaf)),
        "inactive_postings": sorted(set(inactive)),
        "type_mismatch": sorted(type_mismatch),
        "accounts": len(nodes),
        "leaves": sum(1 for n in nodes.values()
                      if not n["children"]),
        "roots": roots,
        "max_depth": max(depth.values(), default=0),
        "posted_leaves": len(posted),
        "total_debit": _fmt(total_debit),
        "total_credit": _fmt(total_credit),
        "balanced": total_debit == total_credit}
    out = {"accounts": rows, "stats": stats}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def accttree_export_json_text(compiled):
    """تصدير JSON حتمي للمجمّع."""
    return json.dumps(compiled, sort_keys=True,
                      indent=1, ensure_ascii=False)


def accttree_export_csv_text(compiled):
    """تصدير CSV حتمي: سطر لكل حساب."""
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["code", "parent", "type",
                     "normal", "active", "leaf",
                     "depth", "debit", "credit",
                     "balance"])
    for row in compiled["accounts"]:
        writer.writerow([
            row["code"], row["parent"], row["type"],
            row["normal"], row["active"],
            row["leaf"], row["depth"], row["debit"],
            row["credit"], row["balance"]])
    return buf.getvalue()


def _accttree_kwargs(d):
    return {"postings": d.get("postings")}


def _accttree_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    name = board.get("name") if isinstance(
        board, dict) else None
    if not str(name or "").strip():
        add("accttree-board-missing", "error",
            "board name is not declared",
            "declare board{name}")
    licence = d.get("licence") \
        if isinstance(d, dict) else None
    if licence != "contract-only":
        add("accttree-licence", "error",
            "licence %r is not contract-only"
            % (licence,),
            "declare licence contract-only")
    rendered = d.get("rendered") \
        if isinstance(d, dict) else None
    accounts = d.get("accounts") \
        if isinstance(d, dict) else None
    complete = isinstance(rendered, dict) \
        and isinstance(accounts, list) \
        and bool(accounts)
    verified = False
    facts = {}
    if isinstance(accounts, list) and accounts:
        try:
            proof = accttree_compile(
                accounts, **_accttree_kwargs(d))
        except ValueError as exc:
            add("accttree-shape", "error", str(exc),
                "fix the declared accounts/postings "
                "shape", "tree")
            proof = None
        if proof is not None:
            st = proof["stats"]
            facts = {"accounts": st["accounts"],
                     "leaves": st["leaves"],
                     "roots": len(st["roots"]),
                     "max_depth": st["max_depth"],
                     "balanced": st["balanced"],
                     "sha256": proof["sha256"]}
            checks = [
                (st["bad_accounts"],
                 "accttree-bad-account",
                 "bad account %s (code, type, "
                 "normal side, active flag)"
                 % (st["bad_accounts"],),
                 "fix each account declaration",
                 "tree"),
                (st["duplicate_accounts"],
                 "accttree-duplicate-account",
                 "duplicate account code %s"
                 % (st["duplicate_accounts"],),
                 "one node per account code", "tree"),
                (st["orphans"], "accttree-orphan",
                 "account(s) with unknown parent: %s"
                 % (st["orphans"],),
                 "point every parent at a known "
                 "account or a root", "tree"),
                (st["cycles"], "accttree-cycle",
                 "parent cycle through %s"
                 % (st["cycles"],),
                 "break the parent cycle", "tree"),
                (st["bad_postings"],
                 "accttree-bad-posting",
                 "bad posting %s (code, "
                 "non-negative debit/credit, not "
                 "both zero)" % (st["bad_postings"],),
                 "fix each posting", "postings"),
                (st["unknown_postings"],
                 "accttree-unknown-posting",
                 "posting on unknown account %s"
                 % (st["unknown_postings"],),
                 "post only on declared accounts",
                 "postings"),
                (st["non_leaf_postings"],
                 "accttree-non-leaf-posting",
                 "posting on parent account %s; "
                 "postings land on leaves only"
                 % (st["non_leaf_postings"],),
                 "move the posting to a leaf",
                 "postings"),
                (st["inactive_postings"],
                 "accttree-inactive-posting",
                 "posting on inactive account %s"
                 % (st["inactive_postings"],),
                 "reactivate or repost elsewhere",
                 "postings"),
                (not st["balanced"],
                 "accttree-unbalanced",
                 "total debit %s != total credit %s"
                 % (st["total_debit"],
                    st["total_credit"]),
                 "balance the postings before "
                 "shipping the tree", "balance"),
            ]
            for hit, code, message, fix, stage \
                    in checks:
                if hit:
                    add(code, "error", message, fix,
                        stage)
            if st["type_mismatch"]:
                add("accttree-type-mismatch", "warning",
                    "account(s) whose type differs "
                    "from their root: %s"
                    % (st["type_mismatch"],),
                    "align the type with the root or "
                    "accept explicitly", "types")
            if complete:
                if rendered != proof:
                    add("accttree-rendered-mismatch",
                        "error",
                        "rendered accttree compile "
                        "differs from accttree_compile "
                        "output",
                        "ship accttree_compile(...) "
                        "verbatim", "totals")
                else:
                    verified = True
    elif accounts is not None:
        add("accttree-accounts-empty", "error",
            "accounts must be a non-empty list",
            "declare at least one account", "tree")
    status = d.get("status", "completed") \
        if isinstance(d, dict) else "completed"
    if status not in ACCTREE_STATUSES:
        add("accttree-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed")
    elif status == "failed":
        add("accttree-output-failed", "error",
            "acctree marked failed",
            "recompile the tree; do not ship")
    return findings, complete, verified, facts


def _accttree_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "accttree", raw, accepted, errors_first=True)


def _accttree_evaluate(d):
    return _gate_evaluate(_accttree_raw_findings,
                          _accttree_apply_accepted, d)


def _accttree_normalise(d):
    return _gate_normalise(
        d, "accttree", ("board", "licence",
                       "accounts"),
        _accttree_kwargs)


def accttree_plan(d):
    """تخطّط بوابة accttree. ``d`` هي {"board":
    {"name"}, "licence": "contract-only",
    "accounts", "postings"?, "rendered":
    <accttree_compile output>, "status",
    "accepted": [...]}. الجاهزية تحتاج صفر أخطاء
    واكتمالًا وتحققًا."""
    return _gate_plan("accttree", _accttree_normalise,
                      _accttree_evaluate, d)


def accttree_check(plan):
    """تتحقق من قاموس :func:`accttree_plan`؛
    النتائج تُشتق من جديد ولا تُوثق."""
    return _gate_check("accttree", "an",
                       _accttree_evaluate,
                       accttree_coverage, plan)


def accttree_report(plan):
    """نتيجة البوابة + عدّات لكل كود."""
    return _gate_report(accttree_check, accttree_text,
                        plan)


accttree_text = _gate_text_fn(
    "accttree", accttree_check,
    doc="ملخص سطر واحد + سطر لكل نتيجة.")


def accttree_coverage():
    """ضمانات accttree السبع، كلها مفروضة: الوردة
    البيضاء تتحقق من الشجرة وتجمعها محليًا بدقة
    Decimal؛ نظام محاسبة الأعمال الكامل يبقى
    خارجًا."""
    return _gate_coverage(
        ACCTREE_GUARANTEES,
        [("declared", "covered",
          "board, contract-only licence"),
         ("tree", "covered",
          "unique codes, known parents, acyclic"),
         ("types", "covered",
          "known type, normal side"),
         ("postings", "covered",
          "active leaves only"),
         ("rollup", "covered",
          "exact Decimal rollup to roots"),
         ("balance", "covered",
          "debit equals credit"),
         ("totals", "covered",
          "measured totals, hashed exports")])


def _handler(payload):
    """حكم audit.acctree على حزمة معلنة.

    بحمولة فيها accounts بلا rendered تُجمَّع
    الشجرة هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("accttree needs a dict "
                         "payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if bundle.get("accounts") is None:
            raise ValueError("accttree needs "
                             "rendered, or accounts")
        bundle["rendered"] = accttree_compile(
            bundle["accounts"],
            **_accttree_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = accttree_report(accttree_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة شجرة دليل الحسابات والتجميع: تحقق "
        "من الأكواد الفريدة والأب المعروف وغياب "
        "الدورات، وترحيل مدين/دائن على الأوراق "
        "النشطة فقط، وتجميع Decimal دقيق حتى "
        "الجذور، ورصيد بالجانب الطبيعي، وتوازن "
        "إجمالي، وتصدير JSON وCSV مبصوم قبل الشحن "
        "(acctree chart of accounts tree rollup "
        "parent leaf posting trial balance debit "
        "credit altareeq)",
        "board{name}, licence, accounts, "
        "postings?, rendered? | accounts, "
        "accepted?"),
}
