"""ضبط سطور عربية (justify_arabic_line) بإدراج الكشيدة.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة فكرة
``justify_arabic_line`` في القلم الحي (الالتزام c6f7f6d:
‏engine/film_typography.py) — فكرة وأرقام فقط، لا نسخ حرفي
ولا استيراد من أي مستودع قديم. البناء فوق تشكيل الوردة
العربي الحالي: جدول الربط وأنواعه من ‏white_rose.arabic_copy‏
(‏_FORMS‏ و‏_joining_kind‏)، لا إعادة اختراع للتشكيل.

ما تفعله القدرة ``text.arabic_justify``:

* تأخذ سطرًا عربيًا وعرضًا مستهدفًا (وحدات أو بكسل، حسب
  دالة القياس)، وتدرج الكشيدة (ـ U+0640) في الوصلات
  الصالحة حتى يبلغ السطر الهدف.
* موضع الكشيدة صالح فقط بعد حرف يربط ما بعده (نوع D في
  جدول الربط: يربط الطرفين) وقبل حرف يربط ما قبله (نوع
  D أو R)، وبعد تشكيل الحرف لا قبله؛ فلا كشيدة في بداية
  كلمة أو نهايتها أبدًا، ولا بعد حرف لا يتصل بما بعده
  (ا د ذ ر ز و ة ء ...)، ولا بين لام وألف (رباط لام-ألف)،
  ولا عبر فاصل ZWNJ.
* التوزيع بالتناوب على كل الوصلات الصالحة بترتيب القراءة،
  فيتساوى المدّ قدر الإمكان (الفرق بين وصلتين <= 1 ما لم
  يبلغ الحد)، وبحد أقصى 6 كشيدات في الوصلة الواحدة —
  الرقم المدروس نفسه في ‏lyric_layout‏.
* التطويل الموجود في المدخل يُحذف أولًا (الضبط آخر خطوة
  بعد اللفّ، كما في ‏arabic_copy‏: التطويل للعرض فقط)،
  فيعيد ضبط سطر مضبوط أصلًا إلى التوزيع نفسه — حتمي.

القياس: ``measure`` قابلة للحقن (‏callable(text) -> float‏)؛
الافتراضي عدّ الأحرف بلا تشكيل (الحرف والمسافة والتطويل
وحدة واحدة، والتشكيل صفر) — وحدات لا بكسل. مرّر قياس
خط حقيقي (مثل ‏PIL ImageFont.getlength‏) للبكسل؛ كل
كشيدة مضافة تزيد العرض بمقدار ‏measure("ـ")‏، فإن كان
صفرًا (قياس يتجاهل التطويل) يعود السطر كما هو مع سبب
صريح بدل حلقة لا نهائية.

حدود صريحة: السطر الأطول من الهدف يعاد كما هو مع
‏reason="cannot_justify"‏ (لا ضغط ولا حذف)؛ السطر الفارغ
والنص اللاتيني الخالص يعادان كما هما بأمان؛ لا HarfBuzz
هنا — المدّ يحتاج عارضًا مشكَّلًا لعرض الكشيدة على الصورة
المدمجة للحرف، والخطة حتمية وقابلة للفحص بلا عارض.

المكتبة القياسية فقط.
"""

import math
import unicodedata

from .arabic_copy import TATWEEL, _is_arabic_letter, _is_diacritic
from .arabic_copy import _joining_kind

ARABIC_JUSTIFY_KIND = "arabic_justify"

# حد التطويلات في الوصلة الواحدة — الرقم المدروس في lyric_layout.
MAX_PER_SLOT = 6

# حروف الألف التي تندمج مع اللام في رباط لام-ألف (مفاتيح
# ‏arabic_copy._LAM_ALEF‏): لا كشيدة بين اللام وأي منها.
_LAM_ALEF_LETTERS = frozenset({0x0622, 0x0623, 0x0625, 0x0627})
_LAM = 0x0644

_REASONS = ("empty", "cannot_justify", "no_slots", "cap_reached",
            "measure_ignores_tatweel")


def _is_mark(ch):
    """علامة مركبة تتبع حرفها (تشكيل أو غيره)."""
    return _is_diacritic(ch) or unicodedata.category(ch) in ("Mn", "Me")


def default_measure(text):
    """عرض افتراضي بوحدات: حرف/مسافة/تطويل = 1، تشكيل = 0."""
    return float(sum(1 for ch in str(text) if not _is_mark(ch)))


def kashida_slots(word):
    """مواضع إدخال التطويل في كلمة: فهارس إدخال داخل الكلمة.

    موضع صالح بعد حرف عربي يربط ما بعده (نوع D) وقبل حرف
    عربي يربط ما قبله (نوع D أو R)، بعد تشكيل الحرف؛
    يُستثنى اللام قبل ألف (رباط لام-ألف). لا موضع في بداية
    الكلمة أو نهايتها أبدًا، ولا بعد حرف لا يتصل بما بعده.
    """
    word = str(word)
    slots = []
    i, n = 0, len(word)
    while i < n:
        ch = word[i]
        j = i + 1
        while j < n and _is_mark(word[j]):
            j += 1  # التشكيل يبقى مع حرفه؛ الكشيدة بعده
        if j < n:
            nxt = word[j]
            if (_is_arabic_letter(ch) and _is_arabic_letter(nxt)
                    and _joining_kind(ch) == "D"
                    and _joining_kind(nxt) in ("D", "R")
                    and not (ord(ch) == _LAM
                             and ord(nxt) in _LAM_ALEF_LETTERS)):
                slots.append(j)
        i = j if j > i else i + 1
    return slots


def _words_slots(base):
    """قائمة (كلمة، وصلاتها) للسطر بعد حذف التطويل."""
    words = base.split(" ")
    return [(w, kashida_slots(w)) for w in words]


def _result(plan, **over):
    plan.update(over)
    return plan


def justify_arabic_line(text, target_width, measure=None):
    """اضبط سطرًا عربيًا بعرض هدف بالكشيدة.

    ``text`` السطر المنطقي (بلا أشكال عرض جاهزة)؛
    ``target_width`` عدد موجب بوحدات ``measure``؛
    ``measure`` دالة ‏callable(text) -> float‏ (الافتراضي
    ‏default_measure‏: عدّ الأحرف). تعيد قاموسًا فيه النص
    المضبوط ‏"text"‏ وعدد الكشيدات ‏"kashida_count"‏ وتقرير
    التوزيع ‏"distribution"‏ و‏"per_word"‏ و‏"slot_counts"‏،
    و‏"justified"‏ و‏"reason"‏ (‏None‏ عند النجاح).
    """
    if not isinstance(text, str):
        raise ValueError("justify_arabic_line: text must be a string")
    try:
        target = float(target_width)
    except (TypeError, ValueError):
        raise ValueError(
            "justify_arabic_line: target_width must be a number")
    if target <= 0:
        raise ValueError(
            "justify_arabic_line: target_width must be positive")
    if measure is None:
        measure = default_measure
        measure_name = "default"
    else:
        if not callable(measure):
            raise ValueError(
                "justify_arabic_line: measure must be callable")
        measure_name = "custom"

    base_plan = {"kind": ARABIC_JUSTIFY_KIND, "original": text,
                 "text": text, "target_width": target,
                 "measure": measure_name, "natural_width": 0.0,
                 "width": 0.0, "kashida_count": 0,
                 "stripped_tatweel": 0, "justified": False,
                 "reason": None, "per_word": [], "slot_counts": [],
                 "distribution": {"total_slots": 0, "per_slot": [],
                                  "min": 0, "max": 0, "even": True}}
    if not text.strip():
        return _result(base_plan, reason="empty",
                       natural_width=measure(text),
                       width=measure(text))
    stripped = text.count(TATWEEL)
    base = text.replace(TATWEEL, "")
    natural = measure(base)
    pairs = _words_slots(base)
    total_slots = sum(len(s) for _, s in pairs)
    plan = _result(base_plan, stripped_tatweel=stripped,
                   natural_width=round(float(natural), 3),
                   width=round(float(measure(text)), 3),
                   per_word=[{"index": i, "word": w, "kashidas": 0,
                              "slots": len(s)}
                             for i, (w, s) in enumerate(pairs)],
                   slot_counts=[[0] * len(s) for _, s in pairs])
    plan["distribution"]["total_slots"] = total_slots
    if natural > target:
        # أطول من الهدف: يعاد كما هو، بلا ضغط ولا حذف.
        return _result(plan, reason="cannot_justify")
    if natural == target:
        plan["justified"] = True
        plan["text"] = base  # بلا تطويل قديم؛ الطول كما هو
        plan["width"] = plan["natural_width"]
        return plan
    if total_slots == 0:
        return _result(plan, reason="no_slots")
    unit = measure(TATWEEL)
    if not unit or unit <= 0:
        return _result(plan, reason="measure_ignores_tatweel")
    deficit = target - natural
    needed = int(math.ceil(deficit / unit - 1e-9))
    place = min(needed, total_slots * MAX_PER_SLOT)
    counts = [[0] * len(s) for _, s in pairs]
    placed = 0
    # تناوب على الوصلات بترتيب القراءة: توزيع متساوٍ قدر الإمكان.
    while placed < place:
        progressed = False
        for wi, (_, slots) in enumerate(pairs):
            for si in range(len(slots)):
                if placed >= place:
                    break
                if counts[wi][si] < MAX_PER_SLOT:
                    counts[wi][si] += 1
                    placed += 1
                    progressed = True
            if placed >= place:
                break
        if not progressed:
            break
    out_words = []
    for (word, slots), word_counts in zip(pairs, counts):
        w = word
        for si in range(len(slots) - 1, -1, -1):
            c = word_counts[si]
            if c:
                j = slots[si]
                w = w[:j] + TATWEEL * c + w[j:]
        out_words.append(w)
    result = " ".join(out_words)
    width = measure(result)
    flat = [c for row in counts for c in row]
    plan["text"] = result
    plan["width"] = round(float(width), 3)
    plan["kashida_count"] = placed
    plan["slot_counts"] = counts
    plan["per_word"] = [{"index": i, "word": w,
                         "kashidas": sum(counts[i]),
                         "slots": len(s)}
                        for i, (w, s) in enumerate(pairs)]
    plan["distribution"] = {
        "total_slots": total_slots, "per_slot": flat,
        "min": min(flat), "max": max(flat),
        "even": (max(flat) - min(flat) <= 1) if flat else True}
    plan["justified"] = width >= target - 1e-9
    if not plan["justified"]:
        plan["reason"] = "cap_reached"
    return plan


def _require_plan(plan):
    if (not isinstance(plan, dict)
            or plan.get("kind") != ARABIC_JUSTIFY_KIND
            or "text" not in plan or "original" not in plan):
        raise ValueError("not an arabic_justify plan dict")


def _valid_insertion(word):
    """فهارس الإدخال الصالحة في كلمة مضبوطة (بلا تطويل)."""
    return set(kashida_slots(word.replace(TATWEEL, "")))


def arabic_justify_check(plan):
    """افحص خطة ضبط سطر؛ الأخطاء تمنع التسليم.

    أخطاء: تطويل في موضع محرم، تغيير الكلمات نفسها، تجاوز
    حد الوصلة، عرض أقصر من الهدف مع ادعاء الضبط، أو نص
    مختلف عن الأصل مع سبب يفرض إعادته كما هو. النتائج
    الصادقة غير المضبوطة (أطول من الهدف، بلا وصلات، بلغ
    الحد، سطر فارغ) تحذيرات لا أخطاء.
    """
    _require_plan(plan)
    findings = []

    def add(code, severity, message, hint):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint})

    text = str(plan["text"])
    original = str(plan["original"])
    target = float(plan.get("target_width", 0) or 0)
    if text.replace(TATWEEL, "") != original.replace(TATWEEL, ""):
        add("words-changed", "error",
            "النص المضبوط يغيّر الكلمات نفسها",
            "الضبط يدرج التطويل فقط؛ لا حذف ولا تبديل")
    # كل تطويل يجب أن يقع في وصلة صالحة من كلمته.
    for wi, word in enumerate(text.split(" ")):
        bare = word.replace(TATWEEL, "")
        valid = _valid_insertion(word)
        offset = 0
        for j, ch in enumerate(word):
            if ch == TATWEEL:
                if (j - offset) not in valid:
                    add("bad-slot", "error",
                        "تطويل في موضع محرم في الكلمة %d %r"
                        % (wi, bare),
                        "الكشيدة بعد حرف يربط ما بعده فقط، "
                        "لا في أول الكلمة أو آخرها ولا بعد "
                        "حرف لا يتصل")
                offset += 1
    flat = [c for row in plan.get("slot_counts", []) for c in row]
    if flat and max(flat) > MAX_PER_SLOT:
        add("cap-exceeded", "error",
            "وصلة فيها %d تطويلات (الحد %d)"
            % (max(flat), MAX_PER_SLOT),
            "وزّع المدّ على وصلات أخرى أو قصّر الهدف")
    if plan.get("kashida_count", 0) != text.count(TATWEEL):
        add("count-mismatch", "error",
            "عدد التطويلات %d في النص لا يطابق %d في الخطة"
            % (text.count(TATWEEL), plan.get("kashida_count", 0)),
            "أعد بناء الخطة من justify_arabic_line")
    if plan.get("justified"):
        width = plan.get("width")
        if plan.get("measure") == "default":
            width = default_measure(text)
        if width is not None and float(width) < target - 1e-9:
            add("width-short", "error",
                "الخطة تدعي الضبط وعرضها %.3f دون الهدف %.3f"
                % (float(width), target),
                "أضف تطويلًا أو صحّح الادعاء")
    reason = plan.get("reason")
    if reason in ("cannot_justify", "empty", "no_slots",
                  "measure_ignores_tatweel") and text != original:
        add("cannot-justify-mismatch", "error",
            "السبب %r يفرض إعادة النص كما هو" % reason,
            "لا تعدّل النص عند %s" % reason)
    if reason == "cannot_justify":
        add("cannot-justify", "warning",
            "السطر أطول من الهدف فأعيد كما هو",
            "قصّر السطر أو ارفع العرض المستهدف")
    elif reason == "no_slots":
        add("no-slots", "warning",
            "لا وصلات صالحة للكشيدة في السطر",
            "السطر لاتيني أو بلا حروف موصولة؛ الضبط مستحيل")
    elif reason == "cap_reached":
        add("cap-reached", "warning",
            "بلغ حد %d تطويلات للوصلة قبل بلوغ الهدف"
            % MAX_PER_SLOT,
            "ارفع العرض تدريجيًا أو اقبل السطر الأقصر")
    elif reason == "empty":
        add("empty-line", "warning", "سطر فارغ",
            "احذف السطر الفارغ أو املأه")
    elif reason == "measure_ignores_tatweel":
        add("measure-ignores-tatweel", "warning",
            "دالة القياس لا تزيد مع التطويل",
            "مرّر قياسًا يحسب عرض التطويل")
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    return {"ok": errors == 0, "errors": errors, "warnings": warnings,
            "findings": findings}


def arabic_justify_report(plan):
    """تقرير كامل: فحص + ملخص الخطة + نص، جاهز لـ JSON."""
    _require_plan(plan)
    check = arabic_justify_check(plan)
    result = {"capability": "text.arabic_justify",
              "kind": ARABIC_JUSTIFY_KIND,
              "original": plan["original"], "text": plan["text"],
              "target_width": plan["target_width"],
              "natural_width": plan["natural_width"],
              "width": plan["width"],
              "kashida_count": plan["kashida_count"],
              "stripped_tatweel": plan.get("stripped_tatweel", 0),
              "justified": plan["justified"],
              "reason": plan["reason"],
              "per_word": plan["per_word"],
              "slot_counts": plan["slot_counts"],
              "distribution": plan["distribution"],
              "errors": check["errors"], "warnings": check["warnings"],
              "ok": check["ok"], "findings": check["findings"]}
    result["text"] = arabic_justify_text(plan)
    return result


def arabic_justify_text(plan):
    """سطر ملخص + سطر لكل ملاحظة."""
    _require_plan(plan)
    check = arabic_justify_check(plan)
    status = ("مضبوط" if plan["justified"]
              else "بلا ضبط (%s)" % (plan["reason"] or "؟"))
    lines = ["ضبط عربي: %s → عرض %.1f / هدف %.1f، %d كشيدة — %s"
             % (plan["original"], plan["width"],
                plan["target_width"], plan["kashida_count"], status)]
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _arabic_justify_handler(payload):
    if not isinstance(payload, dict) or "text" not in payload:
        raise ValueError("arabic_justify needs {'text': ..., "
                         "'target_width': ...}")
    if "target_width" not in payload:
        raise ValueError("arabic_justify needs a target_width")
    return arabic_justify_report(justify_arabic_line(
        payload["text"], payload["target_width"]))


HANDLERS = {"text.arabic_justify": _arabic_justify_handler}
INFO = {
    "text.arabic_justify": ("ضبط سطر عربي بعرض هدف بالكشيدة — "
                            "توزيع متساوٍ على الوصلات الصالحة "
                            "بلا كشيدة في موضع محرم",
                            "text, target_width"),
}
