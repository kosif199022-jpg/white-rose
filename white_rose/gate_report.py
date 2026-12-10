"""جسم تقرير البوابة المشترك للوردة البيضاء.

تدقيق 2026-12-10 (مقابل شريحة القلم الحي
``gate-report audit collapse 79 reports into
_gate_report`` حتى ``57d5f77``): أجسام
``*_report`` المكررة عبر وحدات البوابات — نتيجة
الفحص + عدّ النتائج بالكود + النص — طُويت في
المساعد أدناه. كل تقرير عام يحتفظ باسمه وتوثيقه
ويفوّض هنا، فتوجد أسلاك العدّ/النص مرة واحدة
بالضبط. التقارير ذات الحقول أو الدلالات الخاصة
(حقول إضافية، عدّ بقاعدة، مرجع) تبقى منفصلة في
وحداتها كما في القلم. لا قدرة مسجّلة هنا — بنية
داخلية فقط.

تدقيق run 78 (2026-12-10، مقابل شريحة القلم
``audit run 78 gate-text collapse`` حتى
``edd747d``): أجسام ``*_text`` المُقَولبة (سطر
أخطاء/تحذيرات و``<kind>_ready`` ثم سطر لكل نتيجة)
طُويت في :func:`gate_text` أدناه؛ كل نص عام يحتفظ
باسمه وتوثيقه ويفوّض هنا، فصيغة الملخص توجد مرة
واحدة بالضبط، والنصوص ذات الشكل المختلف تبقى
منفصلة في وحداتها كما في القلم. لا قدرة جديدة —
إعادة تنظيم داخلية بمخرجات مطابقة حرفيًا.

تدقيق gate-check (2026-12-10، مقابل شريحة القلم
``gate check audit collapse`` حتى ``88aa4a1``):
أجسام ``*_check`` المُقَولبة (رفض غير خطة النوع
ثم إعادة اشتقاق النتائج وعدّ أخطاء/تحذيرات وختم
``<kind>_ready``/complete/``<kind>_verified``/
facts/coverage) طُويت في :func:`gate_check`
أدناه؛ كل فحص عام يحتفظ باسمه وتوثيقه ويفوّض
هنا، فأسلاك التحقق توجد مرة واحدة بالضبط،
والفحوص ذات الشكل المختلف تبقى منفصلة في
وحداتها كما في القلم.

تدقيق gate-plan (2026-12-10، مقابل شريحة القلم
``gate-plan audit collapse`` حتى ``845b76e``):
أجسام ``*_plan`` المُقَولبة (تطبيع ثم تقييم ثم
عدّ أخطاء/تحذيرات وختم kind/findings/ok/waived
و``<kind>_ready``/complete/``<kind>_verified``/
facts) طُويت في :func:`gate_plan` أدناه؛ كل خطة
عامة تحتفظ باسمها وتوثيقها وتفوّض هنا، فأسلاك
الخطة توجد مرة واحدة بالضبط، والخطط ذات الشكل
المختلف تبقى منفصلة في وحداتها كما في القلم.
لا قدرة جديدة — إعادة تنظيم داخلية بمخرجات
مطابقة حرفيًا.
"""


def gate_report(check, text, plan):
    """Shared body of every gate ``*_report``: the
    check result plus per-code finding counts and
    the one-line text."""
    result = check(plan)
    by_code = {}
    for finding in result["findings"]:
        by_code[finding["code"]] = \
            by_code.get(finding["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = text(plan)
    return result


def gate_text(kind, check, plan):
    """Shared body of the templated gate ``*_text``
    summaries: one header line naming errors/warnings
    and ``<kind>_ready``, then one line per finding."""
    result = check(plan)
    lines = ["%s: %d error(s), %d warning(s), "
             "%s_ready=%s — %s"
             % (kind, result["errors"],
                result["warnings"], kind,
                result[kind + "_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for finding in result["findings"]:
        lines.append("[%s] %s" % (finding["code"],
                                  finding["message"]))
    return "\n".join(lines)


def gate_plan(kind, normalise, evaluate, d,
              ready_prefix=None):
    """Shared body of the templated gate ``*_plan``
    builders: normalise the declaration, evaluate it,
    count error/warning findings, and stamp
    kind/findings/ok/waived/``<kind>_ready``/complete/
    ``<kind>_verified``/facts onto the normalised
    dict. ``ready_prefix`` defaults to ``kind`` (the
    vad gate's kind is ``vad_gate`` but its ready key
    is ``vad_ready``)."""
    prefix = ready_prefix or kind
    normalised = normalise(d)
    findings, waived, complete, verified, facts = \
        evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": kind, "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        prefix + "_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        prefix + "_verified": verified,
        "facts": facts})
    return normalised


def gate_check(kind, article, evaluate, coverage, plan,
               ready_prefix=None, plan_name=None):
    """Shared body of the templated gate ``*_check``
    validators: refuse a dict that is not a
    ``<kind>_plan`` (the article is passed in so each
    gate's exact ``not a/an <kind>_plan dict`` message
    survives), re-derive findings via the gate's
    evaluate, count error/warning findings, and stamp
    ok/waived/``<kind>_ready``/complete/
    ``<kind>_verified``/facts/coverage.
    ``ready_prefix``/``plan_name`` default to ``kind``
    (the vad gate's kind is ``vad_gate`` but its ready
    key is ``vad_ready`` and its plan is ``vad_plan``)."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != kind:
        raise ValueError("not %s %s_plan dict"
                         % (article, plan_name or kind))
    findings, waived, complete, verified, facts = \
        evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    prefix = ready_prefix or kind
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            prefix + "_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            prefix + "_verified": verified,
            "facts": facts,
            "coverage": coverage()}
