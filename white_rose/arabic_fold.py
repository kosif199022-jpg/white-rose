"""بوابة طيّ العربية للمطابقة والبحث (text.arabic_fold).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``arabic_fold`` في القلم الحي (كوميت ``5eb25e7`` بعد نقطة
التثبيت ``f4be9cd``): بحث استعلام غير مشكَّل داخل نص دعاء/
ترجمة مشكَّل يفشل بايتًا ببايت لأن الحركات والتطويل وبدائل
الألف/التاء وأنظمة الأرقام تختلف. هنا يُطوى النص للمطابقة
فقط — لا للعرض أبدًا — مع خريطة إزاحات تعيد كل حرف مطوي
إلى موضعه الأصلي، فيُبرَز النطاق الأصلي المشكَّل حرفيًا.
كل قاعدة طيّ قابلة للإيقاف على حدة، وأشكال العرض
(presentation forms) تُكشف وتُبلَّغ ولا تُطوى. الفكرة
والعتبات مدروسة من القلم؛ الكود هنا من الصفر بمكتبة قياسية
فقط، بلا استيراد من القلم وبلا نسخ حرفي.

الفرق عن القائم: ``film.arabic_spell`` يصحّح الإملاء بهامش
مرشحين، و``arabic_copy``/``arabic_justify`` يحكمان على نسخ
النص وتبريره، وطيّ ``promo_mj._fold_word`` مفتاح مطابقة
كلمات بوابة بلا خريطة إزاحات ولا استرجاع نطاق؛ هذه الوحدة
طيّ للمطابقة فقط مع خريطة إزاحات واسترجاع نطاق الأصل
بالتشكيل، و``display`` هو الأصل دائمًا.

- :func:`arabic_fold` نص مطوي + ``offset_map`` (مطوي ← أصلي)
  + ``dropped`` + عدّ لكل قاعدة + أشكال عرض مكشوفة، مثبّت
  بهاش sha256 قانوني.
- :func:`arabic_fold_search` مطابقات غير متداخلة تُعاد إلى
  نطاقات أصلية تشمل حركات الحرف الأخير.
- البوابة ``arabic_fold_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source{text, query, rules, display},
  measured, accepted} بست ضمانات: إعلان، طيّ سليم بلا أشكال
  عرض، إزاحات متزايدة تبلّط وتدور round-trip، بحث يطوي
  نطاقه إلى الاستعلام، عرض حرفي هو الأصل، ومخرج مكتمل
  بهاش. الإعفاءات ``accepted`` بكود دقيق + سبب مكتوب؛
  التحذير وحده يسحب ``arabic_fold_verified`` وبالتالي
  الجاهزية، حتى لو أُعفي.

حد صريح: الوحدة تطوي وتبحث وتحكم؛ إبراز النطاق داخل
الترجمة/الكابشن خطوة لاحقة خارجها، والنص المطوي لا يُعرض
على الشاشة أبدًا.
"""

import hashlib
import json

CAPABILITY = "text.arabic_fold"

ARABIC_FOLD_GUARANTEES = (
    ("declared", "الفيلم والنص والاستعلام مُعلنة"),
    ("fold", "المطوي غير فارغ ولا أطول ولا أشكال عرض"),
    ("offsets", "خريطة الإزاحات متزايدة وفي المدى وتدور"),
    ("search", "المطابقات موجودة ونطاقاتها تطوي للاستعلام"),
    ("verbatim", "نص العرض هو الأصل لا المطوي أبدًا"),
    ("output", "الطيّ اكتمل وهاشه مثبّت"),
)
ARABIC_FOLD_STATUSES = ("completed", "failed")
MATCH_RATIO_WARN = 0.10
ARABIC_FOLD_RULES = ("harakat", "tatweel", "invisibles", "alef",
                     "taa_marbuta", "alef_maqsura", "persian",
                     "digits")

# قواعد الحذف: حركات/تشكيل (فتحتان..سكون، مدة، همزات، ألف
# خنجرية، علامات قرآنية)، تطويل، وخفيّات ZWNJ/ZWJ/BOM.
_DROP = {
    "harakat": frozenset(
        [chr(c) for c in range(0x064B, 0x0660)]
        + ["\u0670"]
        + [chr(c) for c in range(0x06D6, 0x06DD)]
        + [chr(c) for c in range(0x06DF, 0x06E5)]
        + ["\u06e7", "\u06e8"]
        + [chr(c) for c in range(0x06EA, 0x06EE)]),
    "tatweel": frozenset("\u0640"),
    "invisibles": frozenset("\u200c\u200d\ufeff"),
}
# قواعد الإبدال حرفًا بحرف (فلا يتغير طول ما بقي).
_MAP = {
    "alef": {"\u0622": "\u0627", "\u0623": "\u0627",
             "\u0625": "\u0627", "\u0671": "\u0627"},
    "taa_marbuta": {"\u0629": "\u0647"},
    "alef_maqsura": {"\u0649": "\u064a"},
    "persian": {"\u06cc": "\u064a", "\u06a9": "\u0643"},
    "digits": {**{chr(0x0660 + i): str(i) for i in range(10)},
               **{chr(0x06F0 + i): str(i) for i in range(10)}},
}


def _effective_rules(rules):
    effective = {name: True for name in ARABIC_FOLD_RULES}
    if rules is None:
        return effective
    if not isinstance(rules, dict):
        raise ValueError("arabic_fold rules must be a dict")
    for name, on in rules.items():
        if name not in effective:
            raise ValueError(
                "unknown arabic_fold rule %r" % (name,))
        effective[name] = bool(on)
    return effective


def _presentation_forms(text):
    return [{"index": i, "char": ch,
             "codepoint": "U+%04X" % ord(ch)}
            for i, ch in enumerate(text)
            if 0xFB50 <= ord(ch) <= 0xFDFF
            or 0xFE70 <= ord(ch) <= 0xFEFE]


def _fold_hash(text, folded, offset_map, dropped, rules):
    canonical = json.dumps(
        {"text": text, "folded": folded,
         "offset_map": offset_map, "dropped": dropped,
         "rules": rules},
        sort_keys=True, separators=(",", ":"),
        ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def arabic_fold(text, rules=None):
    """اطوِ نصًا عربيًا للمطابقة مع خريطة إزاحات للأصل.

    يحذف الحركات والتطويل والخفيّات، ويبدّل بدائل الألف إلى
    ألف مجردة، والتاء المربوطة هاءً، والألف المقصورة ياءً،
    والياء/الكاف الفارسيتين عربيتين، والأرقام العربية
    المشرقية والممتدة إلى 0-9. كل قاعدة تُطفأ عبر ``rules``
    ({"harakat": False, ...}). يعيد النص المطوي و
    ``offset_map`` (موضع مطوي ← موضع أصلي) و``dropped``
    وعدّ كل قاعدة وأشكال العرض المكشوفة (تبقى ولا تُطوى)
    وهاشًا مثبّتًا. المطوي للمطابقة فقط؛ ``display`` الأصل.
    """
    text = "" if text is None else str(text)
    effective = _effective_rules(rules)
    chars, offset_map, dropped = [], [], []
    counts = {name: 0 for name in ARABIC_FOLD_RULES}
    for i, ch in enumerate(text):
        hit = None
        for name in ARABIC_FOLD_RULES:
            if not effective[name]:
                continue
            if ch in _DROP.get(name, ()):
                hit = (name, None)
                break
            mapped = _MAP.get(name, {}).get(ch)
            if mapped is not None:
                hit = (name, mapped)
                break
        if hit is None:
            chars.append(ch)
            offset_map.append(i)
        elif hit[1] is None:
            dropped.append(i)
            counts[hit[0]] += 1
        else:
            chars.append(hit[1])
            offset_map.append(i)
            counts[hit[0]] += 1
    folded = "".join(chars)
    return {"status": "completed", "original": text,
            "display": text, "folded": folded,
            "offset_map": offset_map, "dropped": dropped,
            "counts": counts, "rules": effective,
            "presentation_forms": _presentation_forms(text),
            "original_len": len(text),
            "folded_len": len(folded),
            "sha256": _fold_hash(text, folded, offset_map,
                                 dropped, effective)}


def arabic_fold_search(text, query, rules=None):
    """ابحث عن ``query`` في ``text`` متجاهلًا التشكيل.

    يُطوى الطرفان بالقواعد نفسها؛ المطابقات غير متداخلة من
    اليسار، وتُعاد نطاقات أصلية {start, end, original,
    folded_match, folded_start, folded_end} تغطي الحروف
    المشكَّلة بما فيها حركات الحرف الأخير، فيصمد الإبراز.
    استعلام يطوي إلى لا شيء لا يطابق شيئًا.
    """
    text = "" if text is None else str(text)
    query = "" if query is None else str(query)
    folded_text = arabic_fold(text, rules)
    folded_query = arabic_fold(query, rules)["folded"]
    matches = []
    if not folded_query:
        return matches
    haystack = folded_text["folded"]
    offset_map = folded_text["offset_map"]
    dropped = set(folded_text["dropped"])
    pos = 0
    while True:
        at = haystack.find(folded_query, pos)
        if at < 0:
            break
        end_at = at + len(folded_query)
        start = offset_map[at]
        end = offset_map[end_at - 1] + 1
        while end in dropped:
            end += 1
        matches.append({
            "start": start, "end": end,
            "original": text[start:end],
            "folded_match": folded_query,
            "folded_start": at, "folded_end": end_at})
        pos = end_at
    return matches


def _findings(bundle):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    film = bundle.get("film") if isinstance(bundle, dict) else {}
    film = film if isinstance(film, dict) else {}
    source = bundle.get("source") \
        if isinstance(bundle, dict) else {}
    source = source if isinstance(source, dict) else {}
    measured = bundle.get("measured") \
        if isinstance(bundle, dict) else {}
    measured = measured if isinstance(measured, dict) else {}
    text = source.get("text")
    text = text if isinstance(text, str) else ""
    query = source.get("query")
    query = query if isinstance(query, str) else ""
    rules = source.get("rules")
    complete = True
    if not str(film.get("name", "") or "").strip():
        add("arabic-fold-film-undeclared", "error",
            "film name not declared", "declare film.name",
            "declared")
        complete = False
    if not text.strip():
        add("arabic-fold-text-undeclared", "error",
            "source text not declared",
            "declare source.text", "declared")
        complete = False
    if not query.strip():
        add("arabic-fold-query-undeclared", "error",
            "search query not declared",
            "declare source.query", "declared")
        complete = False
    try:
        expected = arabic_fold(text, rules)
        expected_matches = arabic_fold_search(text, query, rules)
        folded_query = arabic_fold(query, rules)["folded"]
    except ValueError as exc:
        add("arabic-fold-rules-bad", "error", str(exc),
            "use only the named fold rules", "declared")
        complete = False
        rules = None
        expected = arabic_fold(text)
        expected_matches = []
        folded_query = ""
    if query.strip() and not folded_query:
        add("arabic-fold-query-empty", "error",
            "query folds to nothing (only marks/invisibles)",
            "query at least one real letter", "declared")
        complete = False
    folded = measured.get("folded")
    folded = folded if isinstance(folded, str) else ""
    if not folded or len(folded) > len(text) \
            or folded != expected["folded"]:
        add("arabic-fold-folded-bad", "error",
            "folded text empty, longer than the original, "
            "or not the fold of source.text",
            "ship arabic_fold(source.text) verbatim", "fold")
        complete = False
    presentation = expected["presentation_forms"]
    if presentation:
        add("arabic-fold-presentation-forms", "error",
            "%d presentation-form codepoint(s), first %s "
            "at %d — detected, never folded"
            % (len(presentation),
               presentation[0]["codepoint"],
               presentation[0]["index"]),
            "retype with standard Arabic codepoints", "fold")
    offset_map = measured.get("offset_map")
    offset_map = offset_map if isinstance(offset_map, list) else []
    dropped = measured.get("dropped")
    dropped = dropped if isinstance(dropped, list) else []
    offsets_ok = (
        len(offset_map) == len(folded)
        and all(isinstance(v, int) and 0 <= v < len(text)
                for v in offset_map)
        and all(offset_map[i] < offset_map[i + 1]
                for i in range(len(offset_map) - 1))
        and sorted(offset_map + dropped) == list(range(len(text)))
        and offset_map == expected["offset_map"]
        and dropped == expected["dropped"]
        and all(arabic_fold(text[v], rules)["folded"] == folded[i]
                for i, v in enumerate(offset_map)
                if isinstance(v, int) and 0 <= v < len(text)
                and i < len(folded)))
    if not offsets_ok:
        add("arabic-fold-offsets-bad", "error",
            "offset map not strictly increasing/in range, "
            "does not tile with dropped, or does not "
            "round-trip to the folded text",
            "ship the offset_map/dropped from arabic_fold",
            "offsets")
        complete = False
    matches = measured.get("matches")
    matches = matches if isinstance(matches, list) else []
    spans_ok = bool(matches) and all(
        isinstance(m, dict)
        and isinstance(m.get("start"), int)
        and isinstance(m.get("end"), int)
        and 0 <= m["start"] < m["end"] <= len(text)
        and m.get("original") == text[m["start"]:m["end"]]
        and arabic_fold(m.get("original", ""),
                        rules)["folded"] == folded_query
        for m in matches)
    if not matches or not spans_ok \
            or matches != expected_matches:
        add("arabic-fold-search-bad", "error",
            "no matches, a span does not fold to the query, "
            "or matches differ from arabic_fold_search",
            "ship arabic_fold_search(text, query) verbatim",
            "search")
        complete = False
    matched_chars = sum(
        len(m.get("folded_match", ""))
        for m in matches if isinstance(m, dict))
    ratio = (matched_chars / len(folded)) if folded else 0.0
    if matches and spans_ok and ratio < MATCH_RATIO_WARN:
        add("arabic-fold-match-thin", "warning",
            "matches cover %.1f%% of the folded text"
            % (100.0 * ratio),
            "check the query is not a stray fragment",
            "search")
    if source.get("display") != text \
            or measured.get("display", text) != text:
        add("arabic-fold-display-folded", "error",
            "display text is not the verbatim original",
            "display the original; folded is matching-only",
            "verbatim")
        complete = False
    if measured.get("sha256") != expected["sha256"]:
        add("arabic-fold-sha-mismatch", "error",
            "sha256 does not pin the fold",
            "pin the exact fold shipped", "output")
        complete = False
    status = measured.get("status")
    if status not in ARABIC_FOLD_STATUSES:
        add("arabic-fold-status-unknown", "error",
            "job status %r is not completed/failed" % (status,),
            "report the job status honestly", "output")
        complete = False
    elif status == "failed":
        add("arabic-fold-output-failed", "error",
            "the fold/search job failed",
            "fix the job before shipping", "output")
    facts = {"original_len": len(text),
             "folded_len": len(folded),
             "dropped_count": len(dropped),
             "match_count": len(matches),
             "match_ratio": round(ratio, 4),
             "presentation_count": len(presentation),
             "counts": measured.get("counts"),
             "sha256": measured.get("sha256")}
    errors = sum(1 for f in findings if f["severity"] == "error")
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
                "code": "arabic-fold-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with no "
                           "reason" % (code,),
                "hint": "accept only with exact code + reason",
                "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "arabic-fold-accept-unknown-code",
                "severity": "error",
                "message": "accepted code %r matches no finding"
                           % (code,),
                "hint": "accept only a finding actually raised",
                "guarantee": "accepted"})
        elif code not in waived:
            waived.append(code)
    final = [f for f in raw if f["code"] not in waived]
    return final + extra, waived


def _evaluate(bundle):
    raw, complete, verified, facts = _findings(bundle)
    accepted = bundle.get("accepted") \
        if isinstance(bundle, dict) else []
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(bundle):
    if not isinstance(bundle, dict):
        raise ValueError("arabic_fold bundle must be a dict")
    film = bundle.get("film") \
        if isinstance(bundle.get("film"), dict) else {}
    source = bundle.get("source") \
        if isinstance(bundle.get("source"), dict) else {}
    accepted = []
    for entry in bundle.get("accepted", []) or []:
        entry = entry if isinstance(entry, dict) else {}
        accepted.append({"code": entry.get("code"),
                         "reason": entry.get("reason")})
    measured = dict(bundle.get("measured") or {})
    return {"film": {"name": film.get("name")},
            "source": {"text": source.get("text"),
                       "query": source.get("query"),
                       "rules": source.get("rules"),
                       "display": source.get("display")},
            "measured": measured, "accepted": accepted}


def arabic_fold_plan(bundle):
    """خطط لبوابة طيّ العربية.

    ``bundle`` هو {film{name}, source{text, query, rules?,
    display}, measured: ناتج arabic_fold + matches من
    arabic_fold_search, accepted[]}. ``arabic_fold_ready``
    يحتاج صفر أخطاء واكتمالًا وتحققًا (إعلان وطيّ وإزاحات
    وبحث وعرض حرفي وهاش مثبّت).
    """
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "arabic_fold", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "arabic_fold_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "arabic_fold_verified": verified,
        "facts": facts})
    return normalised


def arabic_fold_check(plan):
    """تحقق من قاموس arabic_fold_plan؛ النتائج تُشتق من جديد."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "arabic_fold":
        raise ValueError("not an arabic_fold_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "arabic_fold_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "arabic_fold_verified": verified,
            "facts": facts,
            "coverage": arabic_fold_coverage()}


def arabic_fold_report(plan):
    """نتيجة البوابة + عدّ لكل كود لشغل طيّ/بحث واحد."""
    result = arabic_fold_check(plan)
    by_code = {}
    for finding in result["findings"]:
        by_code[finding["code"]] = \
            by_code.get(finding["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = arabic_fold_text(plan)
    return result


def arabic_fold_text(plan):
    """سطر ملخص + سطر لكل نتيجة."""
    result = arabic_fold_check(plan)
    lines = ["arabic_fold: %d error(s), %d warning(s), "
             "arabic_fold_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["arabic_fold_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for finding in result["findings"]:
        lines.append("[%s] %s"
                     % (finding["code"], finding["message"]))
    return "\n".join(lines)


def arabic_fold_coverage():
    """الضمانات الست، كلها منفذة، وتغطية خط إنتاج صريحة."""
    pipeline = [
        ("declared", "covered", "الفيلم والنص والاستعلام مُعلنة"),
        ("fold", "covered", "قواعد قابلة للإيقاف وأشكال عرض محظورة"),
        ("offsets", "covered", "خريطة الإزاحات تبلّط وتدور"),
        ("search", "covered", "النطاقات تطوي عائدة إلى الاستعلام"),
        ("verbatim", "covered", "العرض هو الأصل فقط"),
        ("output", "covered", "هاش الطيّ مثبّت"),
        ("highlight", "new", "إبراز النطاق في جودة الترجمة لاحقًا"),
    ]
    return {"total": len(ARABIC_FOLD_GUARANTEES),
            "enforced": len(ARABIC_FOLD_GUARANTEES),
            "guarantees": [g[0] for g in ARABIC_FOLD_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {text, query, rules?, film, source?}
    فيُطوى ويُبحث هنا فعلًا (mode: "fold")؛ بلا قياس وبلا
    نص/استعلام تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("arabic_fold needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("measured"), dict):
        source = bundle.get("source") \
            if isinstance(bundle.get("source"), dict) else {}
        text = bundle.get("text", source.get("text"))
        query = bundle.get("query", source.get("query"))
        if not isinstance(text, str) or not text \
                or not isinstance(query, str) or not query:
            raise ValueError(
                "arabic_fold needs measured, or text + query")
        rules = bundle.get("rules", source.get("rules"))
        measured = arabic_fold(text, rules)
        measured["matches"] = arabic_fold_search(
            text, query, rules)
        bundle["measured"] = measured
        bundle["source"] = dict(
            source, text=text, query=query, rules=rules,
            display=source.get("display", text))
        mode = "fold"
    report = arabic_fold_report(arabic_fold_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "fold":
        report["folded"] = bundle["measured"]["folded"]
        report["matches"] = bundle["measured"]["matches"]
        report["display"] = bundle["measured"]["display"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة طيّ العربية للمطابقة: اطوِ نص الدعاء/الترجمة "
        "المشكَّل للمطابقة فقط (حركات وتطويل وخفيّات تُحذف، "
        "ألف/ة/ى/فارسي/أرقام تُبدَّل، كل قاعدة قابلة للإيقاف) "
        "مع خريطة إزاحات تعيد المطابقة إلى نطاقها الأصلي "
        "بالتشكيل للإبراز، وأشكال عرض تُكشف ولا تُطوى، "
        "والعرض هو الأصل دائمًا بهاش مثبّت — بخلاف طيّ "
        "promo_mj بلا إزاحات وarabic_spell المصحّح للإملاء، "
        "هذه بحث متسامح مع التشكيل يسترجع الأصل حرفيًا",
        "film{name}, source{text, query, rules?, display}, "
        "measured? | text + query + rules?, accepted?"),
}
