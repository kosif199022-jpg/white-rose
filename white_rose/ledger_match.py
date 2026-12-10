"""مطابقة كشف البنك مع الدفتر، ومقارنة الأرقام الإجمالية المتعارضة.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء. الفكرة مدروسة (لا منسوخة ولا
مستوردة) من مهارة الوردة الحمراء المحلية: ‏accounting_v21.py (دالة
bank_reconcile: مطابقة المبلغ ثم نافذة التاريخ) و‏rose_metric_v68.py
(مقارنة رقم واحد من عدة مصادر دون متوسط). الإضافات هنا: مرحلة المرجع
المطابق، مرحلة «عدة قيود = حركة بنك واحدة» بحث محدود، الإبلاغ الصريح عن
الالتباس، وجسر حسابي يثبت أن الفرق بين الإجماليين يساوي فرق غير المطابق.

* ``audit.bank_match`` — ثلاث مراحل: (1) مبلغ مطابق + مرجع مطبَّع مطابق،
  (2) مبلغ مطابق داخل نافذة أيام، الأقرب تاريخًا أولًا، واحد لواحد،
  (3) حركة بنك واحدة = مجموع 2..max_group قيد من الدفتر داخل النافذة.
  التعادل بين مرشحين متساويين يظهر ``ambiguous=true`` مع البدائل، ولا يُقدَّم
  كأنه يقين.
* ``audit.metric_reconcile`` — يجمع الادعاءات حسب (المقياس، الوحدة، التعريف)،
  لا يحسب متوسطًا أبدًا، يبلغ التعارض داخل التعريف الواحد، ويعلّم التعريفات
  المختلفة «غير قابلة للمقارنة»، ويذكر الأدلة الناقصة.

الحدود: Decimal فقط، الأرقام العشرية float مرفوضة، لا قراءة ملفات ولا شبكة،
لا تسامح في المبلغ (المطابقة دقيقة، فيبقى الجسر صفريًا بالضبط)، والبحث في
المرحلة الثالثة محدود بعدد مرشحين وميزانية تركيبات ويُذكر أي حد تم بلوغه.
النتيجة فحص حسابي فقط، وليست رأيًا مهنيًا ولا اعتمادًا للأرصدة.
"""
from datetime import date
from decimal import Decimal, localcontext
from itertools import combinations
import re
import unicodedata

_ROW_LIMIT = 1000
_CLAIM_LIMIT = 1000
_AMOUNT = re.compile(r"-?(?:0|[1-9][0-9]{0,14})(?:\.[0-9]{1,6})?")
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_MAX_GROUP_CAP = 5
_GROUP_CANDIDATES = 24          # أقصى مرشحين من الدفتر لكل حركة بنك في المرحلة 3
_GROUP_BUDGET_PER_ROW = 20_000  # تركيبات لكل حركة بنك
_GROUP_BUDGET_TOTAL = 400_000   # تركيبات لكل الطلب
_SOLUTIONS_KEPT = 5
_ALTERNATIVES_SHOWN = 10


def _obj(payload):
    if not isinstance(payload, dict):
        raise ValueError("payload must be a JSON object")
    return payload


def _text(value, field, maximum=200, required=True):
    if value is None and not required:
        return ""
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a string")
    if len(value) > maximum * 2:
        raise ValueError(f"{field} is longer than {maximum} characters")
    value = unicodedata.normalize("NFC", value).strip()
    if len(value) > maximum or not value.isprintable():
        raise ValueError(f"{field} must be printable text up to {maximum} characters")
    if required and not value:
        raise ValueError(f"{field} must not be empty")
    return value


def _amount(value, field):
    if isinstance(value, bool) or isinstance(value, float):
        raise ValueError(f"{field}: floats/booleans are rejected; send a decimal string such as \"-1234.50\"")
    if isinstance(value, int):
        if abs(value) >= 10 ** 15:
            raise ValueError(f"{field}: integer out of range")
        return Decimal(value)
    if not isinstance(value, str) or len(value) > 24 or not _AMOUNT.fullmatch(value.strip()):
        raise ValueError(f"{field}: expected a signed decimal string with up to 6 fractional digits")
    return Decimal(value.strip())


def _date(value, field):
    if not isinstance(value, str) or not _DATE.fullmatch(value):
        raise ValueError(f"{field}: expected YYYY-MM-DD")
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise ValueError(f"{field}: not a real calendar date") from None


def _int_option(payload, key, default, low, high):
    value = payload.get(key, default)
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{key} must be an integer from {low} to {high}")
    return value


def _norm_ref(ref):
    ref = unicodedata.normalize("NFKC", ref).upper()
    return "".join(ch for ch in ref if ch.isalnum())


def _s(number):
    return format(number, "f")


def _rows(payload, key):
    rows = payload.get(key)
    if not isinstance(rows, list):
        raise ValueError(f"{key} must be an array of row objects")
    if len(rows) > _ROW_LIMIT:
        raise ValueError(f"{key} has more than {_ROW_LIMIT} rows; split the period")
    out, seen = [], set()
    for i, row in enumerate(rows, 1):
        where = f"{key}[{i}]"
        if not isinstance(row, dict):
            raise ValueError(f"{where} must be an object")
        rid = row.get("id")
        if isinstance(rid, int) and not isinstance(rid, bool):
            rid = str(rid)
        rid = _text(rid, f"{where}.id", 120)
        if rid in seen:
            raise ValueError(f"{key}: duplicate id {rid!r}")
        seen.add(rid)
        ref = _text(row.get("ref"), f"{where}.ref", 200, required=False)
        out.append({"id": rid, "date": _date(row.get("date"), f"{where}.date"),
                    "amount": _amount(row.get("amount"), f"{where}.amount"),
                    "ref": ref, "nref": _norm_ref(ref),
                    "text": _text(row.get("text"), f"{where}.text", 300, required=False)})
    out.sort(key=lambda r: (r["date"], r["id"]))
    return out


def _brief(row):
    return {"id": row["id"], "date": row["date"].isoformat(), "amount": _s(row["amount"]),
            "ref": row["ref"]}


def bank_match(payload):
    """Three-pass exact-amount matching with explicit ambiguity and an arithmetic bridge."""
    payload = _obj(payload)
    window = _int_option(payload, "date_window_days", 3, 0, 60)
    max_group = _int_option(payload, "max_group", 3, 2, _MAX_GROUP_CAP)
    with localcontext() as ctx:
        ctx.prec = 40
        bank, ledger = _rows(payload, "bank"), _rows(payload, "ledger")
        used_b, used_l = set(), set()
        matches = []

        # المرحلة 1: مبلغ + مرجع مطبَّع.
        keyed_b, keyed_l = {}, {}
        for i, r in enumerate(bank):
            if r["nref"]:
                keyed_b.setdefault((r["amount"], r["nref"]), []).append(i)
        for j, r in enumerate(ledger):
            if r["nref"]:
                keyed_l.setdefault((r["amount"], r["nref"]), []).append(j)
        for key in sorted(keyed_b.keys() & keyed_l.keys(), key=lambda k: (k[1], k[0])):
            bs, ls = keyed_b[key], keyed_l[key]
            ambiguous = len(bs) > 1 or len(ls) > 1
            pairs = sorted((abs((bank[i]["date"] - ledger[j]["date"]).days), bank[i]["id"], ledger[j]["id"], i, j)
                           for i in bs for j in ls)
            for gap, _, _, i, j in pairs:
                if i in used_b or j in used_l:
                    continue
                used_b.add(i)
                used_l.add(j)
                m = {"rule": "exact_amount_and_reference", "bank_ids": [bank[i]["id"]],
                     "ledger_ids": [ledger[j]["id"]], "amount": _s(bank[i]["amount"]),
                     "days_apart": gap, "ambiguous": ambiguous}
                if ambiguous:
                    m["alternatives"] = {"bank_ids": [bank[x]["id"] for x in bs][:_ALTERNATIVES_SHOWN],
                                         "ledger_ids": [ledger[x]["id"] for x in ls][:_ALTERNATIVES_SHOWN]}
                    m["note"] = "عدة صفوف بنفس المبلغ والمرجع؛ الاقتران بالأقرب تاريخًا اختيار تقني يحتاج مراجعة"
                matches.append(m)

        # المرحلة 2: مبلغ مطابق داخل النافذة، الأقرب تاريخًا، واحد لواحد.
        l_by_amount = {}
        for j, r in enumerate(ledger):
            if j not in used_l:
                l_by_amount.setdefault(r["amount"], []).append(j)
        cand = []
        for i, r in enumerate(bank):
            if i in used_b:
                continue
            for j in l_by_amount.get(r["amount"], ()):
                gap = abs((r["date"] - ledger[j]["date"]).days)
                if gap <= window:
                    cand.append((gap, r["date"], r["id"], ledger[j]["id"], i, j))
        cand.sort()
        best_b, best_l = {}, {}
        for gap, _, _, _, i, j in cand:
            best_b.setdefault(i, []).append((gap, j))
            best_l.setdefault(j, []).append((gap, i))
        for gap, _, _, _, i, j in cand:
            if i in used_b or j in used_l:
                continue
            used_b.add(i)
            used_l.add(j)
            rivals_l = [ledger[x]["id"] for g, x in best_b[i] if g == gap and x != j]
            rivals_b = [bank[x]["id"] for g, x in best_l[j] if g == gap and x != i]
            m = {"rule": "exact_amount_within_window", "bank_ids": [bank[i]["id"]],
                 "ledger_ids": [ledger[j]["id"]], "amount": _s(bank[i]["amount"]),
                 "days_apart": gap, "ambiguous": bool(rivals_l or rivals_b)}
            if m["ambiguous"]:
                m["alternatives"] = {"bank_ids": rivals_b[:_ALTERNATIVES_SHOWN],
                                     "ledger_ids": rivals_l[:_ALTERNATIVES_SHOWN]}
                m["note"] = "مرشحون آخرون بنفس المبلغ ونفس بُعد التاريخ؛ الاختيار حسب ترتيب المعرّف فقط"
            matches.append(m)

        # المرحلة 3: حركة بنك واحدة = مجموع عدة قيود.
        limits_hit = []
        budget_total = _GROUP_BUDGET_TOTAL
        for i, r in enumerate(bank):
            if i in used_b or r["amount"] == 0:
                continue
            if budget_total <= 0:
                limits_hit.append({"limit": "group_budget_total", "value": _GROUP_BUDGET_TOTAL,
                                   "bank_id": r["id"], "effect": "لم يُبحث عن مجموعات لهذه الحركة وما بعدها"})
                break
            positive = r["amount"] > 0
            pool = []
            for j, l in enumerate(ledger):
                if j in used_l or l["amount"] == 0 or (l["amount"] > 0) != positive:
                    continue
                if abs(l["amount"]) > abs(r["amount"]):
                    continue
                gap = abs((r["date"] - l["date"]).days)
                if gap <= window:
                    pool.append((gap, l["id"], j))
            pool.sort()
            if len(pool) < 2:
                continue
            if len(pool) > _GROUP_CANDIDATES:
                limits_hit.append({"limit": "group_candidates", "value": _GROUP_CANDIDATES,
                                   "bank_id": r["id"], "available": len(pool),
                                   "effect": "بُحث في الأقرب تاريخًا فقط"})
                pool = pool[:_GROUP_CANDIDATES]
            solutions, tried, exhausted = [], 0, False
            for size in range(2, max_group + 1):
                for combo in combinations(pool, size):
                    tried += 1
                    if tried > _GROUP_BUDGET_PER_ROW or tried > budget_total:
                        exhausted = True
                        break
                    if sum((ledger[c[2]]["amount"] for c in combo), Decimal(0)) == r["amount"]:
                        solutions.append(combo)
                        if len(solutions) >= _SOLUTIONS_KEPT:
                            break
                if solutions or exhausted:
                    break  # أصغر حجم مجموعة يكفي
            budget_total -= tried
            if exhausted:
                limits_hit.append({"limit": "group_budget_per_row", "value": min(_GROUP_BUDGET_PER_ROW, tried),
                                   "bank_id": r["id"], "effect": "البحث توقف قبل اكتمال كل التركيبات"})
            if not solutions:
                continue
            solutions.sort(key=lambda c: (sum(x[0] for x in c), [x[1] for x in c]))
            chosen = solutions[0]
            for c in chosen:
                used_l.add(c[2])
            used_b.add(i)
            m = {"rule": "many_ledger_to_one_bank", "bank_ids": [r["id"]],
                 "ledger_ids": [c[1] for c in chosen], "amount": _s(r["amount"]),
                 "days_apart": max(c[0] for c in chosen), "ambiguous": len(solutions) > 1}
            if m["ambiguous"]:
                m["alternatives"] = {"ledger_id_groups": [[x[1] for x in s] for s in solutions[1:]],
                                     "more_may_exist": len(solutions) >= _SOLUTIONS_KEPT}
                m["note"] = "أكثر من مجموعة قيود تساوي نفس الحركة؛ المختارة الأقرب تاريخًا وتحتاج مراجعة"
            if exhausted:
                m["search_incomplete"] = True
            matches.append(m)

        unmatched_b = [bank[i] for i in range(len(bank)) if i not in used_b]
        unmatched_l = [ledger[j] for j in range(len(ledger)) if j not in used_l]
        tot_b = sum((r["amount"] for r in bank), Decimal(0))
        tot_l = sum((r["amount"] for r in ledger), Decimal(0))
        un_b = sum((r["amount"] for r in unmatched_b), Decimal(0))
        un_l = sum((r["amount"] for r in unmatched_l), Decimal(0))
        matched_b = tot_b - un_b
        matched_l = tot_l - un_l
        counts = {}
        for m in matches:
            counts[m["rule"]] = counts.get(m["rule"], 0) + 1
        bridge_ok = (tot_b - tot_l) == (un_b - un_l)
        return {
            "matches": matches,
            "unmatched_bank": [_brief(r) for r in unmatched_b],
            "unmatched_ledger": [_brief(r) for r in unmatched_l],
            "counts": {"bank_rows": len(bank), "ledger_rows": len(ledger), "matches": len(matches),
                       "by_rule": counts, "ambiguous_matches": sum(1 for m in matches if m["ambiguous"]),
                       "unmatched_bank": len(unmatched_b), "unmatched_ledger": len(unmatched_l)},
            "totals": {"bank": _s(tot_b), "ledger": _s(tot_l), "difference_bank_minus_ledger": _s(tot_b - tot_l),
                       "matched_bank": _s(matched_b), "matched_ledger": _s(matched_l)},
            "bridge": {"bank_total_minus_ledger_total": _s(tot_b - tot_l),
                       "unmatched_bank_sum": _s(un_b), "unmatched_ledger_sum": _s(un_l),
                       "unmatched_bank_minus_unmatched_ledger": _s(un_b - un_l),
                       "matched_difference": _s(matched_b - matched_l),
                       "requires_human_review": True,
                       "tolerance_differences": "0",
                       "holds": bridge_ok},
            "settings": {"date_window_days": window, "max_group": max_group,
                         "group_candidates_cap": _GROUP_CANDIDATES,
                         "group_budget_per_row": _GROUP_BUDGET_PER_ROW,
                         "group_budget_total": _GROUP_BUDGET_TOTAL, "amount_tolerance": "0"},
            "limits_hit": limits_hit,
            "assumptions": ["الإشارة بنفس الاصطلاح في الجانبين (المقبوضات موجبة)",
                            "المطابقة دقيقة في المبلغ؛ لا تسامح",
                            "الاختيار في المراحل جشع حتمي وليس أمثلية شاملة",
                            "المرجع المطبَّع = حروف وأرقام فقط بحروف كبيرة"],
            "scope": "arithmetic_matching_only_not_an_audit_opinion",
        }


def _tolerance(payload):
    tol = payload.get("tolerance", {})
    if tol is None:
        tol = {}
    if not isinstance(tol, dict) or set(tol) - {"absolute", "percent"}:
        raise ValueError("tolerance must be an object with optional absolute and percent")
    out = {}
    for k in ("absolute", "percent"):
        if k in tol and tol[k] is not None:
            v = _amount(tol[k], f"tolerance.{k}")
            if v < 0:
                raise ValueError(f"tolerance.{k} must not be negative")
            out[k] = v
    return out


def _norm_basis(text):
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def _within(a, b, tol):
    diff = abs(a - b)
    if diff == 0:
        return True
    if "absolute" in tol and diff <= tol["absolute"]:
        return True
    if "percent" in tol:
        scale = max(abs(a), abs(b))
        if diff * 100 <= tol["percent"] * scale:
            return True
    return False


def metric_reconcile(payload):
    """Group claims by (metric, unit, basis); report conflicts, never average."""
    payload = _obj(payload)
    claims = payload.get("claims")
    if not isinstance(claims, list) or not claims:
        raise ValueError("claims must be a non-empty array of objects")
    if len(claims) > _CLAIM_LIMIT:
        raise ValueError(f"claims has more than {_CLAIM_LIMIT} entries")
    tol = _tolerance(payload)
    primary = payload.get("primary_basis", {})
    if primary is None:
        primary = {}
    if not isinstance(primary, dict) or len(primary) > _CLAIM_LIMIT:
        raise ValueError("primary_basis must be an object {metric: basis}")
    primary = {_text(k, "primary_basis metric"): _norm_basis(_text(v, "primary_basis value", 500))
               for k, v in primary.items()}
    with localcontext() as ctx:
        ctx.prec = 40
        parsed, missing_evidence = [], []
        for n, c in enumerate(claims, 1):
            where = f"claims[{n}]"
            if not isinstance(c, dict):
                raise ValueError(f"{where} must be an object")
            item = {"index": n, "metric": _text(c.get("metric"), f"{where}.metric"),
                    "source": _text(c.get("source"), f"{where}.source"),
                    "value": _amount(c.get("value"), f"{where}.value"),
                    "unit": _text(c.get("unit"), f"{where}.unit", 40),
                    "basis": _text(c.get("basis"), f"{where}.basis", 500),
                    "evidence": _text(c.get("evidence"), f"{where}.evidence", 500, required=False)}
            item["basis_key"] = _norm_basis(item["basis"])
            if not item["evidence"]:
                missing_evidence.append({"index": n, "metric": item["metric"], "source": item["source"]})
            parsed.append(item)
        by_metric = {}
        for it in parsed:
            by_metric.setdefault(it["metric"], {}).setdefault((it["unit"], it["basis_key"]), []).append(it)
        metrics = []
        for metric in sorted(by_metric):
            groups_out = []
            groups = by_metric[metric]
            for (unit, bkey) in sorted(groups):
                items = groups[(unit, bkey)]
                conflicts = []
                pair_count = 0
                for a, b in combinations(items, 2):
                    if not _within(a["value"], b["value"], tol):
                        pair_count += 1
                        if len(conflicts) < 100:
                            conflicts.append({"a": {"index": a["index"], "source": a["source"], "value": _s(a["value"])},
                                              "b": {"index": b["index"], "source": b["source"], "value": _s(b["value"])},
                                              "difference": _s(a["value"] - b["value"])})
                values = sorted({it["value"] for it in items})
                status = ("single_claim" if len(items) == 1 else
                          "conflict" if pair_count else
                          "identical" if len(values) == 1 else "within_tolerance")
                groups_out.append({
                    "unit": unit, "basis": items[0]["basis"], "status": status,
                    "claims": [{"index": it["index"], "source": it["source"], "value": _s(it["value"]),
                                "evidence": it["evidence"] or None} for it in items],
                    "distinct_values": [_s(v) for v in values],
                    "min": _s(values[0]), "max": _s(values[-1]), "spread": _s(values[-1] - values[0]),
                    "conflicting_pairs": conflicts, "conflicting_pair_count": pair_count,
                    "is_primary_basis": metric in primary and primary[metric] == bkey,
                })
            entry = {"metric": metric, "groups": groups_out,
                     "comparable": len(groups_out) == 1,
                     "final_value": None, "no_average": True}
            if len(groups_out) > 1:
                entry["not_comparable_note"] = ("الادعاءات بتعريفات أو وحدات مختلفة؛ لا تُقارن أرقامها "
                                                "ببعض ولا يُختار منها رقم آليًا")
            if metric in primary:
                hit = [g for g in groups_out if g["is_primary_basis"]]
                if not hit:
                    entry["primary"] = {"status": "primary_basis_not_found"}
                elif len(hit) != 1:
                    entry["primary"] = {"status": "primary_basis_multiple_units",
                                        "units": [g["unit"] for g in hit]}
                else:
                    g = hit[0]
                    entry["primary"] = {"status": "primary_basis_has_conflict" if g["status"] == "conflict" else "primary_basis_found",
                                        "unit": g["unit"], "basis": g["basis"],
                                        "claims": g["claims"],
                                        "single_value": g["distinct_values"][0] if len(g["distinct_values"]) == 1 else None}
            metrics.append(entry)
        return {
            "metrics": metrics,
            "missing_evidence": missing_evidence,
            "tolerance": {k: _s(v) for k, v in tol.items()},
            "evidence_independently_verified": False,
            "scope": "comparison_of_supplied_claims_only_not_verification_or_audit_opinion",
            "note": "الأدلة المذكورة ادعاءات من المرسل ولم يُتحقق منها. لا متوسط ولا رقم نهائي معتمد.",
        }


HANDLERS = {"audit.bank_match": bank_match, "audit.metric_reconcile": metric_reconcile}
INFO = {
    "audit.bank_match": ("مطابقة كشف البنك مع الدفتر على ثلاث مراحل مع الالتباس وجسر الفروق",
                         "bank[{id,date,amount,ref?,text?}], ledger[{id,date,amount,ref?,text?}], date_window_days?, max_group?"),
    "audit.metric_reconcile": ("مقارنة أرقام إجمالية متعارضة حسب التعريف دون متوسط",
                               "claims[{metric,source,value,unit,basis,evidence?}], tolerance{absolute?,percent?}?, primary_basis{metric:basis}?"),
}
