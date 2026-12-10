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
