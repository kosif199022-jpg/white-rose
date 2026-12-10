"""بوابة الإملاء العربي بهامش المرشحين (film.arabic_spell).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة فكرة
``arabic_spell_*`` في القلم الحي (هبطت على main حتى
``7ba084c``): نص الدعاء/الأغنية المكتوب يدويًا يحمل زلات
همزة وتاء مربوطة وياء، لكن مصححًا أعمى أسوأ من الزلة لأنه
قد يعيد كتابة كلمة عامية أو اسم. الفكرة والعتبات مدروسة؛
الكود هنا من الصفر بمكتبة قياسية فقط، بلا استيراد من القلم
وبلا نسخ حرفي وبلا أوزان/بيانات خارجية.

- :func:`arabic_spell_fix` يصحح النص فعلًا مقابل قاموس
  مُعلن بمسافة تحرير موزونة واعية بالعربية (الحروف المتشابهة
  رسمًا أرخص)، ولا يبدّل كلمة إلا إذا كان أفضل مرشح داخل
  ميزانية التكلفة ومتقدمًا على الوصيف بهامش معاير؛ الكلمات
  المحمية (عامية/أسماء) لا تُمس، والمشكوك فيها تبقى حرفيًا
  وتُبلَّغ.
- البوابة ``arabic_spell_plan/check/report/text/coverage``
  تحكم على الحزمة {film, source, protected, measured,
  accepted} بست ضمانات: إعلان الفيلم والنص والقاموس، هامش
  كل تبديل، حماية العامية/الأسماء، ميزانية نسبة التغيير،
  أمانة المخرجات (لا تغيير غير مدرج)، واكتمال المهمة مع
  تبليغ المشكوك فيه. الإعفاءات ``accepted`` بكود دقيق +
  سبب مكتوب؛ التحذير وحده يسحب ``arabic_spell_verified``
  وبالتالي الجاهزية، حتى لو أُعفي منه.

حد صريح: لا قاموس فصحى كامل مضمّن — القاموس بيانات يعلنها
المالك/المستدعي، والوحدة تنفذ قواعد التصحيح والحكم فقط.
"""

import re

CAPABILITY = "film.arabic_spell"

ARABIC_SPELL_GUARANTEES = (
    ("declared", "الفيلم والنص المصدر وحجم القاموس مُعلنة"),
    ("margin", "كل تبديل تقدّم على الوصيف بالهامش المعاير"),
    ("protected", "الكلمات المحمية (عامية/أسماء) لم تُمس"),
    ("budget", "نسبة الكلمات المبدّلة داخل ميزانية الخطأ"),
    ("faithful", "النص المصحح لا يختلف إلا بالتبديلات المدرجة"),
    ("output", "المهمة اكتملت والمشكوك فيه مُبلَّغ"),
)
ARABIC_SPELL_STATUSES = ("completed", "failed")
# عتبات مدروسة من بوابة القلم (arabic-spell/margin gate):
MARGIN = 0.25            # تقدم أفضل مرشح على الوصيف
MAX_COST = 1.2           # أقصى تكلفة تحرير لتبديل واحد
MAX_CANDIDATES = 8
CHANGED_WARN = 0.10      # فوقها تحذير مراجعة بالعين
CHANGED_MAX = 0.25       # فوقها إعادة كتابة لا تصحيح
CONFUSABLE_COST = 0.3    # استبدال حرفين متشابهين رسمًا
TRANSPOSE_COST = 0.6     # قلب حرفين متجاورين
# مجموعات الحروف التي تختلط رسمًا في الكتابة اليدوية:
_CONFUSE = tuple(frozenset(g) for g in (
    "ةه", "يىئ", "اأإآ", "وؤ", "تة", "ضظ",
    "دذ", "سص", "حخ", "عغ", "قك"))
_WORD_RE = re.compile(r"[ء-يٮ-ۓ]+")
_SPLIT_RE = re.compile(r"([^ء-يٮ-ۓ]+)")


def _sub_cost(a, b):
    if a == b:
        return 0.0
    for group in _CONFUSE:
        if a in group and b in group:
            return CONFUSABLE_COST
    return 1.0


def arabic_spell_distance(a, b):
    """مسافة تحرير موزونة واعية بالعربية بين كلمتين.

    استبدال الحروف المتشابهة رسمًا (ة/ه، ي/ى، أ/إ/آ…)
    يكلف 0.3، وقلب حرفين متجاورين 0.6، وأي تحرير آخر 1."""
    a, b = str(a), str(b)
    rows = [[float(j) for j in range(len(b) + 1)]]
    for i, ca in enumerate(a, 1):
        row = [float(i)] + [0.0] * len(b)
        for j, cb in enumerate(b, 1):
            best = min(rows[-1][j] + 1.0,          # حذف
                       row[j - 1] + 1.0,           # إدخال
                       rows[-1][j - 1]
                       + _sub_cost(ca, cb))        # استبدال
            if (i > 1 and j > 1 and ca == b[j - 2]
                    and a[i - 2] == cb):
                best = min(best,
                           rows[-2][j - 2] + TRANSPOSE_COST)
            row[j] = best
        rows.append(row)
    return round(rows[-1][len(b)], 3)


def arabic_spell_candidates(word, lexicon, max_candidates=None):
    """حتى 8 مرشحين من القاموس لكلمة، الأرخص أولًا.

    كل مرشح {word, cost, score}؛ الكلمة نفسها مستبعدة،
    والمرشحون أبعد من ميزانية التكلفة + 1 لا يظهرون."""
    limit = max_candidates or MAX_CANDIDATES
    found = []
    for entry in lexicon or []:
        entry = str(entry).strip()
        if not entry or entry == word:
            continue
        if abs(len(entry) - len(word)) > 2:
            continue
        cost = arabic_spell_distance(word, entry)
        if cost <= MAX_COST + 1.0:
            found.append({"word": entry, "cost": cost,
                          "score": round(1.0 / (1.0 + cost), 4)})
    found.sort(key=lambda r: (r["cost"], r["word"]))
    return found[:limit]


def arabic_spell_fix(text, lexicon, protected=(),
                     margin=None, max_cost=None):
    """صحّح نصًا عربيًا فعلًا مقابل قاموس مُعلن.

    لا تُبدَّل كلمة إلا إذا كلف أفضل مرشحيها max_cost على
    الأكثر وتقدّم على الوصيف بـ margin على الأقل (المرشح
    الوحيد لا يحتاج هامشًا). الكلمات المحمية والموجودة في
    القاموس والقصيرة (<3 حروف) لا تُمس؛ المشكوك فيها تبقى
    حرفيًا وتُدرج مع مرشحيها وسببها. الترقيم والمسافات
    محفوظة كما هي."""
    margin = MARGIN if margin is None else margin
    max_cost = MAX_COST if max_cost is None else max_cost
    lex = {str(w).strip() for w in (lexicon or [])
           if str(w).strip()}
    keep = {str(w).strip() for w in (protected or [])
            if str(w).strip()}
    parts = _SPLIT_RE.split(str(text or ""))
    changes, uncertain = [], []
    words = protected_kept = 0
    index = -1
    for pos, part in enumerate(parts):
        if not part or not _WORD_RE.fullmatch(part):
            continue
        index += 1
        words += 1
        if part in keep:
            protected_kept += 1
            continue
        if part in lex or len(part) < 3:
            continue
        cands = arabic_spell_candidates(part, lex)
        if not cands or cands[0]["cost"] > max_cost:
            uncertain.append({
                "index": index, "word": part,
                "candidates": cands[:3],
                "reason": "no candidate in budget"})
            continue
        gap = (round(cands[1]["cost"] - cands[0]["cost"], 3)
               if len(cands) > 1 else None)
        if gap is not None and gap < margin:
            uncertain.append({
                "index": index, "word": part,
                "candidates": cands[:3],
                "reason": "margin %.2f < %.2f" % (gap, margin)})
            continue
        changes.append({"index": index, "from": part,
                        "to": cands[0]["word"],
                        "cost": cands[0]["cost"],
                        "margin": gap,
                        "candidates": cands[:3]})
        parts[pos] = cands[0]["word"]
    return {"status": "completed",
            "original": str(text or ""),
            "corrected": "".join(parts),
            "changes": changes, "uncertain": uncertain,
            "words": words,
            "protected_kept": protected_kept,
            "lexicon_size": len(lex),
            "margin": margin, "max_cost": max_cost}


def _num(value, default=None):
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        return default
    return float(value)


def _raw_findings(bundle):
    """(findings, complete, verified, facts) قبل الإعفاءات."""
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
    protected = bundle.get("protected") \
        if isinstance(bundle, dict) else []
    protected = [str(p) for p in protected] \
        if isinstance(protected, list) else []
    changes = measured.get("changes")
    changes = [c for c in changes if isinstance(c, dict)] \
        if isinstance(changes, list) else []
    uncertain = measured.get("uncertain")
    uncertain = uncertain if isinstance(uncertain, list) else []
    words = measured.get("words")
    words = int(words) if isinstance(words, int) \
        and not isinstance(words, bool) else 0
    margin = _num(measured.get("margin"), MARGIN)
    max_cost = _num(measured.get("max_cost"), MAX_COST)
    share = round(len(changes) / words, 4) if words else 0.0
    costs = [_num(c.get("cost")) for c in changes]
    costs = [c for c in costs if c is not None]
    gaps = [_num(c.get("margin")) for c in changes]
    gaps = [g for g in gaps if g is not None]
    facts = {"words": words, "changed": len(changes),
             "uncertain": len(uncertain),
             "protected_kept": measured.get("protected_kept"),
             "lexicon_size": measured.get("lexicon_size"),
             "changed_share": share,
             "max_cost_used": max(costs) if costs else 0.0,
             "min_margin": min(gaps) if gaps else None}

    complete = True
    if not str(film.get("name", "") or "").strip():
        add("arabic-spell-film-undeclared", "error",
            "film name not declared",
            "declare film.name", "declared")
        complete = False
    lex_size = source.get("lexicon_size")
    if (not str(source.get("text", "") or "").strip()
            or not isinstance(lex_size, int)
            or isinstance(lex_size, bool) or lex_size <= 0):
        add("arabic-spell-source-undeclared", "error",
            "source text/lexicon size not declared",
            "declare source.text and source.lexicon_size",
            "declared")
        complete = False
    elif measured.get("original") not in (None, source["text"]):
        add("arabic-spell-source-mismatch", "error",
            "measured original differs from declared source",
            "fix the text you declared", "declared")

    for change in changes:
        label = "%s -> %s" % (change.get("from"),
                               change.get("to"))
        cost = _num(change.get("cost"))
        if cost is not None and cost > max_cost:
            add("arabic-spell-cost-over-budget", "error",
                "%s costs %.2f (max %.2f)"
                % (label, cost, max_cost),
                "only swap inside the cost budget", "margin")
        gap = _num(change.get("margin"))
        if gap is not None and gap < margin:
            add("arabic-spell-margin-too-thin", "error",
                "%s margin %.2f < %.2f" % (label, gap, margin),
                "uncertain words stay verbatim", "margin")
        if str(change.get("from")) in protected:
            add("arabic-spell-protected-changed", "error",
                "protected word %r was changed"
                % change.get("from"),
                "dialect/name words are never touched",
                "protected")

    if words and share > CHANGED_MAX:
        add("arabic-spell-budget-blown", "error",
            "%.0f%% of words changed (max %.0f%%)"
            % (share * 100, CHANGED_MAX * 100),
            "a rewrite is not a spelling fix", "budget")
    elif words and share > CHANGED_WARN:
        add("arabic-spell-budget-high", "warning",
            "%.0f%% of words changed" % (share * 100),
            "review every swap by eye", "budget")

    # الأمانة: تطبيق التبديلات المدرجة على كلمات الأصل
    # يجب أن يعيد إنتاج النص المصحح حرفيًا.
    original = str(measured.get("original", "") or "")
    corrected = str(measured.get("corrected", "") or "")
    if original and corrected:
        by_index = {c.get("index"): c.get("to")
                    for c in changes}
        rebuilt, index = [], -1
        for part in _SPLIT_RE.split(original):
            if part and _WORD_RE.fullmatch(part):
                index += 1
                rebuilt.append(str(by_index.get(index, part)))
            else:
                rebuilt.append(part)
        if "".join(rebuilt) != corrected:
            add("arabic-spell-unlisted-change", "error",
                "corrected text differs beyond listed swaps",
                "every change must be listed", "faithful")
    elif not corrected:
        add("arabic-spell-no-output", "error",
            "no corrected text produced",
            "run arabic_spell_fix on the source", "faithful")
        complete = False

    if uncertain:
        add("arabic-spell-uncertain-words", "warning",
            "%d uncertain word(s) kept verbatim: %s"
            % (len(uncertain), ", ".join(
                str(u.get("word")) for u in uncertain[:4]
                if isinstance(u, dict))),
            "owner decides uncertain words", "output")
    status = measured.get("status")
    if status not in ARABIC_SPELL_STATUSES:
        add("arabic-spell-status-unknown", "error",
            "job status %r is not completed/failed" % (status,),
            "report the job status honestly", "output")
        complete = False
    elif status == "failed":
        add("arabic-spell-output-failed", "error",
            "the spelling fix job failed",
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
                "code": "arabic-spell-accept-no-reason",
                "severity": "error",
                "message": "finding %r is accepted with no reason"
                           % (code,),
                "hint": "accept only with exact code + reason",
                "guarantee": "accepted"})
        elif code not in raw_codes:
            extra.append({
                "code": "arabic-spell-accept-unknown-code",
                "severity": "error",
                "message": "accepted code %r matches no finding"
                           % (code,),
                "hint": "accept only a finding actually raised",
                "guarantee": "accepted"})
        elif code not in waived:
            waived.append(code)
    return [f for f in raw if f["code"] not in waived] + extra, \
        waived


def _evaluate(bundle):
    raw, complete, verified, facts = _raw_findings(bundle)
    accepted = bundle.get("accepted") \
        if isinstance(bundle, dict) else []
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(bundle):
    if not isinstance(bundle, dict):
        raise ValueError("arabic spell bundle must be a dict")
    film = bundle.get("film") \
        if isinstance(bundle.get("film"), dict) else {}
    source = bundle.get("source") \
        if isinstance(bundle.get("source"), dict) else {}
    accepted = []
    for entry in bundle.get("accepted", []) or []:
        entry = entry if isinstance(entry, dict) else {}
        accepted.append({"code": entry.get("code"),
                         "reason": entry.get("reason")})
    return {"film": {"name": film.get("name")},
            "source": {"text": source.get("text"),
                       "lexicon_size":
                           source.get("lexicon_size")},
            "protected": list(bundle.get("protected") or []),
            "measured": bundle.get("measured") or {},
            "accepted": accepted}


def arabic_spell_plan(bundle):
    """خطط بوابة الإملاء لنص واحد.

    ``bundle`` هو {film{name}, source{text, lexicon_size},
    protected: كلمات عامية/أسماء, measured: ناتج
    arabic_spell_fix, accepted:[...]}. الجاهزية
    ``arabic_spell_ready`` تحتاج صفر أخطاء واكتمالًا
    وتحققًا (هامش محترم، حماية سليمة، ميزانية محفوظة، لا
    تغيير غير مدرج، لا مشكوك فيه) معًا."""
    plan = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    plan.update({
        "kind": "arabic_spell", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "arabic_spell_ready":
            errors == 0 and complete and verified,
        "complete": complete,
        "arabic_spell_verified": verified,
        "facts": facts})
    return plan


def arabic_spell_check(plan):
    """تحقق من dict خطة؛ الملاحظات تُشتق من جديد ولا تُوثق."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "arabic_spell":
        raise ValueError("not an arabic_spell_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "arabic_spell_ready":
                errors == 0 and complete and verified,
            "complete": complete,
            "arabic_spell_verified": verified,
            "facts": facts,
            "coverage": arabic_spell_coverage()}


def arabic_spell_report(plan):
    """نتيجة البوابة + عدّ لكل كود لشغل إملاء واحد."""
    result = arabic_spell_check(plan)
    by_code = {}
    for finding in result["findings"]:
        by_code[finding["code"]] = \
            by_code.get(finding["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = arabic_spell_text(plan)
    return result


def arabic_spell_text(plan):
    """سطر ملخص + سطر لكل ملاحظة."""
    result = arabic_spell_check(plan)
    lines = ["arabic_spell: %d error(s), %d warning(s), "
             "arabic_spell_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["arabic_spell_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    lines += ["[%s] %s" % (f["code"], f["message"])
              for f in result["findings"]]
    return "\n".join(lines)


def arabic_spell_coverage():
    """الضمانات الست كلها مُنفَّذة، مع تغطية خط إنتاج صادقة:
    التصحيح يحدث فعلًا مقابل القاموس والبوابة تحكم على كل
    تبديل، والقاموس الكامل بيانات يعلنها المالك."""
    pipeline = [
        ("declared", "covered", "الفيلم والنص والقاموس مُعلنة"),
        ("margin", "covered", "لا تبديل إلا بعد هامش معاير"),
        ("protected", "covered", "العامية/الأسماء لا تُمس"),
        ("budget", "covered", "نسبة التغيير محدودة"),
        ("faithful", "covered", "لا تغيير غير مدرج في المخرجات"),
        ("output", "covered", "المشكوك فيه يُبلَّغ حرفيًا"),
        ("correct", "covered",
         "arabic_spell_fix بتحرير موزون واعٍ بالعربية"),
        ("lexicon", "new",
         "قاموس فصحى كامل بيانات يعلنها المالك"),
    ]
    return {"total": len(ARABIC_SPELL_GUARANTEES),
            "enforced": len(ARABIC_SPELL_GUARANTEES),
            "guarantees": [g[0]
                           for g in ARABIC_SPELL_GUARANTEES],
            "pipeline": [{"stage": stage, "status": status,
                          "note": note}
                         for stage, status, note in pipeline]}


def _handler(payload):
    """حزمة كاملة، أو {text, lexicon[], protected?, film}
    فيُصحَّح النص الحقيقي هنا (mode: "fix")؛ بلا قياس وبلا
    نص/قاموس تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("arabic_spell needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("measured"), dict):
        text = bundle.get("text")
        source = bundle.get("source") \
            if isinstance(bundle.get("source"), dict) else {}
        if text is None:
            text = source.get("text")
        lexicon = bundle.get("lexicon")
        if text is None or not isinstance(lexicon, list):
            raise ValueError(
                "arabic_spell needs measured, or text + lexicon")
        protected = bundle.get("protected") or []
        bundle["measured"] = arabic_spell_fix(
            text, lexicon, protected=protected,
            margin=bundle.get("margin"),
            max_cost=bundle.get("max_cost"))
        if not str(source.get("text") or "").strip():
            source = dict(source, text=text)
        if not isinstance(source.get("lexicon_size"), int):
            source = dict(
                source,
                lexicon_size=bundle["measured"]["lexicon_size"])
        bundle["source"] = source
        mode = "fix"
    report = arabic_spell_report(arabic_spell_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    # النص المصحح والتبديلات جزء من المخرجات المفيدة:
    measured = bundle.get("measured") or {}
    report["corrected"] = measured.get("corrected")
    report["changes"] = measured.get("changes") or []
    report["uncertain"] = measured.get("uncertain") or []
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة الإملاء العربي بهامش المرشحين: صحّح النص مقابل "
        "قاموس مُعلن بتحرير موزون واعٍ بالعربية، ولا تبدّل إلا "
        "بهامش معاير، واحمِ العامية والأسماء، واحكم على الإعلان "
        "والهامش والحماية والميزانية والأمانة والاكتمال",
        "film{name}, source{text,lexicon_size}?, protected?, "
        "measured? | text + lexicon[]?, accepted?"),
}
