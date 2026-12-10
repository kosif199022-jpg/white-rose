"""مساعدات رقمية مشتركة لبوابات الوردة البيضاء.

تدقيق 2026-12-10 (مقابل شريحة القلم الحي
``audit duplicate numeric helpers collapse`` حتى
``27a81df``): نسخ ``_*_num`` المكررة عبر وحدات
البوابات طُويت في المساعدات أدناه. النكهات ليست
قابلة للتبادل وكل موقع استدعاء يحتفظ بنكهته:
الرخية تقبل السلاسل الرقمية والبوليان (دلالة
``float()``)، والصارمة تقبل أرقام JSON الحقيقية
فقط (البوليان ليس قياسًا)، والمطلوبة/المحدودة
ترفع بدل إرجاع ``None``، و``is_num`` محمول.
المساعدات ذات الرسائل أو الدلالات الخاصة
(قبول سلاسل مع رفض بوليان/NaN برسائلها، قيم
افتراضية، حدود) تبقى منفصلة في وحداتها كما في
القلم. لا قدرة مسجّلة هنا — بنية داخلية فقط.
"""

import math


def gate_num(value, default=None):
    """A float, or *default* when the value is missing
    or not a number (loose: float() semantics, numeric
    strings accepted)."""
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def gate_num_strict(value):
    """A JSON number as a float, or None for anything
    else (a bool is not a measurement, and a string is
    not a number)."""
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        return None
    return float(value)


def gate_num_required(value, what):
    """A JSON number as a float, raising ValueError
    naming *what* for anything else (inf/NaN pass
    through, as before)."""
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError("%s must be a number" % what)
    return float(value)


def gate_num_finite(value, what):
    """Like gate_num_required, but inf/NaN also raise."""
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError("%s must be a number" % what)
    out = float(value)
    if not math.isfinite(out):
        raise ValueError("%s must be finite" % what)
    return out


def gate_is_num(value):
    """True only for a real JSON number (bool excluded)."""
    return isinstance(value, (int, float)) \
        and not isinstance(value, bool)


def gate_is_finite_num(value):
    """True only for a finite real JSON number."""
    return isinstance(value, (int, float)) \
        and not isinstance(value, bool) \
        and math.isfinite(float(value))
