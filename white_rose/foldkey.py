"""بوابة إزالة التكرار بالمفتاح المطوي (film.foldkey).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``foldkey`` في القلم الحي (هبطت على main بعد ``50a4f67``
حتى ``7c9cc3a``، قبل shaping-oracle): ``text.arabic_fold``
تطوي نصًا واحدًا للبحث، لكن لا شيء كان يزيل تكرار مدونة
كاملة (أدعية/كلمات مجمعة) — النص نفسه مشكولًا وبلا تشكيل،
أو بتاء مربوطة وهاء، أو ألف مقصورة وياء، أو همزات مختلفة،
يبدو مختلفًا بايتًا ببايت وهو دعاء واحد. هنا يُشتق لكل عنصر
مفتاح مطوي (طيّ الوردة المحلي + حذف الترقيم وطيّ المسافات
وخفض اللاتيني)، وتُجمَّع العناصر ذات المفتاح نفسه تحت أول
ظهور، وتُعرض الأزواج القريبة بتشابه جاكارد على الكلمات
دون دمج آلي أبدًا، ونص العرض يبقى حرفيًا كما هو. الفكرة
والعتبات مدروسة من مرجع القلم (نموذج shamy-huruf عنده
نموذج فقط بلا كود منسوخ)؛ الكود هنا من الصفر بمكتبة
قياسية، والطيّ الوحيد المستعار هو ``arabic_fold`` المحلي.

الفرق عن القدرات القريبة: ``text.arabic_fold`` تطوي وتبحث
داخل نص واحد بخريطة إزاحات، و``film.arabic_spell`` تصحح
الإملاء. هذه تزيل تكرار مدونة بمفاتيح مطوية وتحكم على
الفهرس المشحون.

- :func:`arabic_fold_key` مفتاح المطابقة لعنصر واحد:
  طيّ عربي + ترقيم إلى مسافة + طيّ مسافات + خفض لاتيني.
  المفتاح للمطابقة فقط، لا للعرض أبدًا.
- :func:`arabic_dedupe_index` الفهرس نفسه: مداخل بمفتاح
  وممثل وعلامة تكرار، مجموعات المفتاح الواحد (الأول
  يمثل)، أزواج قريبة بين الممثلين بجاكارد كلمات عند
  العتبة المعلنة أو فوقها (تُعرض ولا تُدمج)، حصة التكرار
  وأكبر مجموعة، وهاش ``sha256`` يثبّت العناصر والمجموعات
  والعتبة والأزواج.
- البوابة ``foldkey_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source, items, near_threshold,
  measured, status, accepted} بست ضمانات: إعلان، مفاتيح
  مطوية لكل عنصر، مجموعات مفتاح دقيقة الأول يمثل، أزواج
  قريبة معروضة بعتبة سليمة، عرض حرفي لا يُعدَّل، ومخرج
  معاد اشتقاقه بهاش مثبّت. الإعفاءات ``accepted`` بكود
  دقيق + سبب مكتوب؛ التحذير وحده يسحب
  ``foldkey_verified`` وبالتالي الجاهزية، حتى لو أُعفي.

حد صريح: الحكم على الأزواج القريبة (متميزة فعلًا أم
تكرار مقنّع) يبقى بشريًا؛ البوابة تعرض ولا تدمج.
"""

import hashlib
import json
from . import arabic_fold as _fold

CAPABILITY = "film.foldkey"

FOLDKEY_GUARANTEES = (
    ("declared", "الفيلم والمصدر والعناصر معلنة"),
    ("keys", "مفتاح مطوي لكل عنصر"),
    ("duplicates", "مجموعات مفتاح دقيقة، الأول يمثل"),
    ("near", "أزواج جاكارد معروضة لا مدمجة"),
    ("display", "نص العرض الأصلي حرفيًا"),
    ("output", "المخرج معاد اشتقاقه والهاش مثبّت"),
)
FOLDKEY_STATUSES = ("completed", "failed")
FOLDKEY_NEAR_DEFAULT = 0.90
FOLDKEY_NEAR_WARN = 0.80
FOLDKEY_NEAR_MIN = 0.70
FOLDKEY_DUP_SHARE_WARN = 0.40
FOLDKEY_MIN_ITEMS = 2


def arabic_fold_key(text):
    """مفتاح مطابقة مطوي لعنصر واحد.

    يطوي بالعربية المحلية (حركات/تطويل/ألف/تاء/مقصورة/
    أرقام)، ثم يحوّل كل ترقيم أو رمز إلى مسافة، ويخفض
    اللاتيني، ويطوي المسافات المتتالية. المفتاح للمطابقة
    والإزالة فقط؛ نص العرض الأصلي لا يتغير أبدًا."""
    folded = _fold.arabic_fold(
        "" if text is None else str(text))["folded"]
    chars = []
    for ch in folded:
        if ch.isalnum():
            chars.append(ch.lower())
        else:
            chars.append(" ")
    return " ".join("".join(chars).split())


def _items(items):
    if not isinstance(items, (list, tuple)):
        raise ValueError("items must be a list")
    out, seen = [], set()
    for raw in items:
        if isinstance(raw, dict):
            item_id = raw.get("id")
            text = raw.get("text", raw.get("display"))
        elif isinstance(raw, (list, tuple)) and len(raw) == 2:
            item_id, text = raw
        else:
            raise ValueError(
                "each item needs {id, text} or (id, text)")
        item_id = "" if item_id is None else str(item_id)
        text = "" if text is None else str(text)
        if not item_id.strip():
            raise ValueError("item id must not be empty")
        if item_id in seen:
            raise ValueError(
                "duplicate item id %r" % (item_id,))
        if not text.strip():
            raise ValueError(
                "item %r text must not be empty" % (item_id,))
        seen.add(item_id)
        out.append({"id": item_id, "text": text})
    return out


def arabic_dedupe_index(items,
                        near_threshold=FOLDKEY_NEAR_DEFAULT):
    """ابنِ فهرس إزالة تكرار بمفاتيح مطوية.

    ``items`` قائمة ``{id, text}`` (أو أزواج). العناصر
    ذات المفتاح المطوي نفسه مجموعة واحدة يمثلها أول ظهور؛
    الممثلون وحدهم يُقارنون بجاكارد مجموعات الكلمات،
    والأزواج عند ``near_threshold`` أو فوقها تُعرض في
    ``near_pairs`` ولا تُدمج أبدًا. نص العرض في كل مدخل
    هو الأصل حرفيًا. يرجع المداخل والمجموعات والأزواج
    وحصة التكرار وأكبر مجموعة وهاشًا يثبّت الكل."""
    declared = _items(items)
    if not declared:
        raise ValueError("items must not be empty")
    try:
        threshold = float(near_threshold)
    except (TypeError, ValueError):
        raise ValueError("near_threshold must be a number")
    if not 0.0 < threshold <= 1.0:
        raise ValueError("near_threshold must be in (0, 1]")
    entries, groups, by_key = [], [], {}
    for item in declared:
        key = arabic_fold_key(item["text"])
        if not key:
            raise ValueError(
                "item %r folds to an empty key"
                % (item["id"],))
        group = by_key.get(key)
        if group is None:
            group = {"key": key,
                     "representative_id": item["id"],
                     "member_ids": []}
            by_key[key] = group
            groups.append(group)
        group["member_ids"].append(item["id"])
        entries.append({
            "id": item["id"], "display": item["text"],
            "key": key,
            "representative_id": group["representative_id"],
            "is_duplicate":
                item["id"] != group["representative_id"]})
    reps = [(g["representative_id"],
             set(g["key"].split())) for g in groups]
    near_pairs = []
    for i in range(len(reps)):
        for j in range(i + 1, len(reps)):
            a_id, a_tokens = reps[i]
            b_id, b_tokens = reps[j]
            union = a_tokens | b_tokens
            if not union:
                continue
            jaccard = len(a_tokens & b_tokens) / len(union)
            if jaccard >= threshold:
                near_pairs.append({
                    "a": a_id, "b": b_id,
                    "jaccard": round(jaccard, 6)})
    item_count = len(declared)
    unique_count = len(groups)
    duplicate_count = item_count - unique_count
    measured = {
        "status": "completed",
        "near_threshold": threshold,
        "item_count": item_count,
        "unique_count": unique_count,
        "duplicate_count": duplicate_count,
        "duplicate_share": round(
            duplicate_count / item_count, 6),
        "multi_group_count": sum(
            1 for g in groups if len(g["member_ids"]) > 1),
        "largest_group": max(
            len(g["member_ids"]) for g in groups),
        "near_pair_count": len(near_pairs),
        "entries": entries,
        "groups": groups,
        "near_pairs": near_pairs,
    }
    canon = {
        "items": declared,
        "groups": [[g["key"], g["member_ids"]]
                   for g in groups],
        "near_threshold": threshold,
        "near_pairs": [[p["a"], p["b"], p["jaccard"]]
                       for p in near_pairs]}
    measured["sha256"] = hashlib.sha256(json.dumps(
        canon, ensure_ascii=False,
        sort_keys=True).encode("utf-8")).hexdigest()
    return measured


def _declared(bundle):
    """استخرج (label, items, threshold)."""
    if not isinstance(bundle, dict):
        return None, None, None
    source = bundle.get("source")
    measured = bundle.get("measured")
    measured = measured if isinstance(measured, dict) else {}
    if isinstance(source, dict):
        label = source.get("label") or source.get("name")
        items = bundle.get("items", source.get("items"))
        threshold = bundle.get(
            "near_threshold",
            source.get("near_threshold",
                       measured.get("near_threshold")))
    else:
        label = source
        items = bundle.get("items")
        threshold = bundle.get(
            "near_threshold", measured.get("near_threshold"))
    if threshold is None:
        threshold = FOLDKEY_NEAR_DEFAULT
    return label, items, threshold


def _raw_findings(bundle):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code,
                         "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    film = bundle.get("film") if isinstance(bundle, dict) else {}
    film = film if isinstance(film, dict) else {}
    measured = bundle.get("measured") \
        if isinstance(bundle, dict) else {}
    measured = measured if isinstance(measured, dict) else {}
    label, items, threshold = _declared(bundle)
    complete = True
    derived = None
    if items:
        try:
            derived = arabic_dedupe_index(items, threshold)
        except (ValueError, TypeError):
            derived = None
    facts = {
        "item_count": derived["item_count"] if derived else 0,
        "unique_count":
            derived["unique_count"] if derived else 0,
        "duplicate_count":
            derived["duplicate_count"] if derived else 0,
        "duplicate_share":
            derived["duplicate_share"] if derived else None,
        "near_pair_count":
            derived["near_pair_count"] if derived else 0,
        "largest_group":
            derived["largest_group"] if derived else 0,
        "sha256": measured.get("sha256")}
    if not str(film.get("name", "") or "").strip():
        add("foldkey-film-undeclared", "error",
            "film/corpus name not declared",
            "declare film.name", "declared")
        complete = False
    if not str(label or "").strip():
        add("foldkey-source-undeclared", "error",
            "corpus source not declared",
            "declare source (collection + date)", "declared")
        complete = False
    if not items:
        add("foldkey-items-undeclared", "error",
            "no corpus items declared",
            "declare items[{id, text}]", "declared")
        complete = False
    elif derived is None:
        add("foldkey-invalid-input", "error",
            "items invalid (id/text/empty folded key) or "
            "near_threshold outside (0, 1]",
            "unique ids, non-empty text, threshold in "
            "(0, 1]", "declared")
        complete = False
    elif derived["item_count"] < FOLDKEY_MIN_ITEMS:
        add("foldkey-too-few-items", "error",
            "only %d item(s); dedupe cannot be judged"
            % derived["item_count"],
            "declare at least %d items" % FOLDKEY_MIN_ITEMS,
            "declared")
        complete = False
    try:
        threshold_f = float(threshold)
    except (TypeError, ValueError):
        threshold_f = -1.0
    if 0.0 < threshold_f < FOLDKEY_NEAR_MIN:
        add("foldkey-threshold-loose", "error",
            "near threshold %.2f merges unlike texts by "
            "accident" % threshold_f,
            "keep near_threshold >= 0.70", "near")
    elif 0.0 < threshold_f < FOLDKEY_NEAR_WARN:
        add("foldkey-threshold-noticeable", "warning",
            "near threshold %.2f is loose" % threshold_f,
            "tighten toward 0.90", "near")
    if derived is not None:
        shipped_entries = measured.get("entries")
        shipped_entries = shipped_entries \
            if isinstance(shipped_entries, list) else []
        display_mutated = any(
            not isinstance(e, dict)
            or e.get("display") != d["display"]
            for e, d in zip(shipped_entries,
                            derived["entries"])) \
            or len(shipped_entries) != len(derived["entries"])
        grouping = (
            measured.get("groups") == derived["groups"]
            and measured.get("near_pairs")
            == derived["near_pairs"]
            and measured.get("item_count")
            == derived["item_count"]
            and measured.get("unique_count")
            == derived["unique_count"]
            and all(
                isinstance(e, dict)
                and e.get("id") == d["id"]
                and e.get("key") == d["key"]
                and e.get("representative_id")
                == d["representative_id"]
                and e.get("is_duplicate")
                == d["is_duplicate"]
                for e, d in zip(shipped_entries,
                                derived["entries"])))
        if not grouping:
            add("foldkey-measured-mismatch", "error",
                "shipped index is not the folded-key "
                "grouping of the declared items",
                "ship arabic_dedupe_index(...) verbatim",
                "output")
        if display_mutated:
            add("foldkey-display-mutated", "error",
                "display text differs from the declared "
                "items; folding must never edit display",
                "carry original text byte-identical",
                "display")
        if derived["near_pair_count"]:
            add("foldkey-near-pairs", "warning",
                "%d near-duplicate pair(s) surfaced, not "
                "auto-merged" % derived["near_pair_count"],
                "confirm each pair is truly distinct",
                "near")
        if derived["duplicate_share"] > FOLDKEY_DUP_SHARE_WARN:
            add("foldkey-many-duplicates", "warning",
                "%.0f%% of the corpus is folded-key "
                "duplicates" % (100
                                 * derived["duplicate_share"],),
                "check the collection for re-imports",
                "duplicates")
        if measured.get("sha256") != derived["sha256"]:
            add("foldkey-sha-mismatch", "error",
                "sha256 does not pin items+groups",
                "pin the exact shipped bundle", "output")
            complete = False
    statuses = []
    for status in (bundle.get("status")
                   if isinstance(bundle, dict) else None,
                   measured.get("status")):
        if status is not None and status not in statuses:
            statuses.append(status)
    if not statuses:
        statuses = [None]
    for status in statuses:
        if status not in FOLDKEY_STATUSES:
            add("foldkey-status-unknown", "error",
                "job status %r is not completed/failed"
                % (status,),
                "report the job status honestly", "output")
            complete = False
        elif status == "failed":
            add("foldkey-output-failed", "error",
                "the dedupe index job failed",
                "fix the job before shipping", "output")
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    verified = complete and errors == 0 and warnings == 0
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    raw_codes = {f["code"] for f in raw}
    waived, extra = [], []
    for entry in accepted or []:
        entry = entry if isinstance(entry, dict) else {}
        code = entry.get("code")
        reason = str(entry.get("reason", "") or "").strip()
        if not reason:
            extra.append({
                "code": "foldkey-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with "
                           "no reason" % (code,),
                "hint": "accept only with exact code + reason",
                "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "foldkey-accept-unknown-code",
                "severity": "error",
                "message": "accepted code %r matches no "
                           "finding" % (code,),
                "hint": "accept only a finding actually "
                        "raised",
                "guarantee": "accepted"})
        elif code not in waived:
            waived.append(code)
    final = [f for f in raw if f["code"] not in waived]
    return final + extra, waived


def _evaluate(bundle):
    raw, complete, verified, facts = _raw_findings(bundle)
    accepted = bundle.get("accepted") \
        if isinstance(bundle, dict) else []
    accepted = accepted if isinstance(accepted, list) \
        else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(bundle):
    if not isinstance(bundle, dict):
        raise ValueError("foldkey bundle must be a dict")
    film = bundle.get("film") \
        if isinstance(bundle.get("film"), dict) else {}
    label, items, threshold = _declared(bundle)
    measured = dict(bundle.get("measured") or {})
    accepted = []
    for a in bundle.get("accepted", []) or []:
        a = a if isinstance(a, dict) else {}
        accepted.append({"code": a.get("code"),
                         "reason": a.get("reason")})
    return {"film": {"name": film.get("name")},
            "source": label,
            "items": items,
            "near_threshold": threshold,
            "status": bundle.get("status",
                                 measured.get("status")),
            "measured": measured,
            "accepted": accepted}


def foldkey_plan(bundle):
    """خطّط بوابة foldkey. ``bundle`` هو ``{"film":
    {"name"}, "source": <label>, "items": [{id, text}],
    "near_threshold": 0.90, "measured": <مخرج
    arabic_dedupe_index>, "status", "accepted": [...]}``.
    الجاهزية تحتاج صفر أخطاء واكتمالًا وتحققًا (مفاتيح
    ومجموعات وأزواج وعرض وهاش معاد اشتقاقها)."""
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "foldkey", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "foldkey_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "foldkey_verified": verified,
        "facts": facts})
    return normalised


def foldkey_check(plan):
    """تحقق من قاموس :func:`foldkey_plan`؛ النتائج يعاد
    اشتقاقها ولا تُؤخذ من الخطة أبدًا."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "foldkey":
        raise ValueError("not a foldkey_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "foldkey_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "foldkey_verified": verified,
            "facts": facts,
            "coverage": foldkey_coverage()}


def foldkey_report(plan):
    """نتيجة البوابة + عدّ لكل كود لتشكيل واحد."""
    result = foldkey_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = foldkey_text(plan)
    return result


def foldkey_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = foldkey_check(plan)
    lines = ["foldkey: %d error(s), %d warning(s), "
             "foldkey_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["foldkey_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def foldkey_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة:
    arabic_dedupe_index يطوي مفاتيح العناصر المعلنة
    ويجمعها ويعرض القريب؛ الحكم على الأزواج القريبة
    يبقى بشريًا ولا يُخترع هنا."""
    pipeline = [
        ("declared", "covered", "film, source, items"),
        ("keys", "covered", "folded key per item"),
        ("duplicates", "covered",
         "exact-key groups, first wins"),
        ("near", "covered", "Jaccard pairs surfaced"),
        ("display", "covered",
         "original text byte-identical"),
        ("output", "covered", "output re-derived, sha"),
    ]
    return {"total": len(FOLDKEY_GUARANTEES),
            "enforced": len(FOLDKEY_GUARANTEES),
            "guarantees": [g[0] for g in FOLDKEY_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {items, near_threshold?, film,
    source} فيُبنى الفهرس هنا (mode: "measure")؛ بلا
    قياس وبلا عناصر تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("foldkey needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("measured"), dict):
        label, items, threshold = _declared(bundle)
        if not items:
            raise ValueError(
                "foldkey needs measured, or items")
        bundle["measured"] = arabic_dedupe_index(
            items, threshold)
        bundle.setdefault("status",
                          bundle["measured"]["status"])
        mode = "measure"
    report = foldkey_report(foldkey_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["measured"] = bundle["measured"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة إزالة التكرار بالمفتاح المطوي: اشتق لكل "
        "عنصر مدونة مفتاحًا مطويًا (تشكيل/تاء/مقصورة/"
        "همزات/تطويل/أرقام/ترقيم) وجمّع المتطابق تحت "
        "أول ظهور، واعرض الأزواج القريبة بجاكارد "
        "الكلمات دون دمج آلي، ونص العرض حرفيًا بهاش "
        "مثبّت — بخلاف text.arabic_fold التي تطوي "
        "وتبحث داخل نص واحد، هذه تزيل تكرار المدونة "
        "كلها قبل الشحن",
        "film{name}, source, items[{id, text}], "
        "near_threshold?, measured? | items[] + "
        "near_threshold?, accepted?"),
}
