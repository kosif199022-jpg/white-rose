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
