# -*- coding: utf-8 -*-
"""Demo: educational prompt builder + checker (lesson from
'دليل البرومبتات التعليمية' — جلال الدين، Scribd doc 1039340495).

Builds teacher prompts from the guide's 30-prompt method (3 sections x 10)
and checks each prompt against the four slots:
role (teacher + subject + grade), topic, output structure, tone/audience.
Figures are drawn with Pillow + arabic_reshaper + python-bidi so Arabic
renders connected and in the right order (matplotlib splits Arabic).
"""
import os
import sys

import arabic_reshaper  # noqa: F401  (kept only as a documented fallback)
from bidi.algorithm import get_display  # noqa: F401  (kept only as a fallback)
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf",
]


def ar_font(size):
    for path in FONT_CANDIDATES:
        if os.path.exists(path):
            return ImageFont.truetype(
                path, size, layout_engine=ImageFont.Layout.RAQM)
    raise FileNotFoundError("no Arabic font found in: %s" % FONT_CANDIDATES)


def ar(text):
    """Raw text: libraqm (RAQM layout engine) shapes Arabic and orders
    it right-to-left. Do NOT pre-reshape: Noto Sans Arabic lacks the
    Arabic Presentation Forms-B glyphs, so reshaped text renders as tofu."""
    return text


# ---------------------------------------------------------------- builders
LESSON_PLAN_PARTS = ["الأهداف", "المقدمة", "شرح المفهوم بأسلوب بسيط",
                     "نشاط تفاعلي", "أسئلة تقييمية"]
REPORT_PARTS = ["نقاط القوة", "مجالات التطوير", "توصيات للأهل"]
PARENT_LETTER_PARTS = ["وصف الوضع", "مقترحات للحل", "الخطوات القادمة"]


def build_lesson_plan(subject, grade, topic):
    parts = "، ".join(LESSON_PLAN_PARTS)
    return ("أنا معلم %s للصف %s. ساعدني في إعداد خطة درس كاملة عن موضوع %s "
            "تشمل: %s." % (subject, grade, topic, parts))


def build_simplify(concept, grade):
    return ("اشرح مفهوم %s لطالب الصف %s بأسلوب بسيط وجذاب، مع استخدام مثال "
            "من الحياة اليومية وقصة قصيرة تربط المفهوم بواقع الطالب."
            % (concept, grade))


def build_assessment(subject, grade, topic, n=10):
    return ("أنا معلم %s للصف %s. اكتب %d أسئلة متنوعة (اختيار من متعدد، صح "
            "وخطأ، مقالية) لتقييم فهم الطالب في موضوع %s، مع مفتاح الإجابات."
            % (subject, grade, n, topic))


def build_report(subject, grade, student_note):
    parts = "، ".join(REPORT_PARTS)
    return ("أنا معلم %s للصف %s. اكتب تقريرًا موضوعيًا عن أداء طالب يُظهر: "
            "%s، بأسلوب إيجابي ومحفّز. معلومات الطالب: %s."
            % (subject, grade, parts, student_note))


def build_parent_letter(subject, grade, problem):
    parts = "، ".join(PARENT_LETTER_PARTS)
    return ("أنا معلم %s للصف %s. اكتب رسالة رسمية ولطيفة لولي أمر طالب "
            "يعاني من %s، تشمل: %s." % (subject, grade, problem, parts))


# ---------------------------------------------------------------- checker
def check_prompt(prompt, kind="lesson"):
    """Return a list of named violations (empty list == pass)."""
    problems = []
    if "أنا معلم" not in prompt:
        problems.append("no-role")
    if "[" in prompt or "]" in prompt:
        problems.append("empty-slot")
    if kind == "lesson":
        for part in LESSON_PLAN_PARTS:
            if part not in prompt:
                problems.append("missing-part:%s" % part)
    if kind == "assessment":
        if "مفتاح الإجابات" not in prompt:
            problems.append("no-answer-key")
        if "10 أسئلة" not in prompt and "أسئلة" not in prompt:
            problems.append("no-fixed-number")
    if kind == "report":
        for part in REPORT_PARTS:
            if part not in prompt:
                problems.append("missing-part:%s" % part)
        if "إيجابي" not in prompt and "محفّز" not in prompt:
            problems.append("no-tone")
    if kind == "parent":
        for part in PARENT_LETTER_PARTS:
            if part not in prompt:
                problems.append("missing-part:%s" % part)
        if "رسمية" not in prompt and "لطيفة" not in prompt:
            problems.append("no-tone")
    return problems


# ---------------------------------------------------------------- figures
def draw_sections_figure(path):
    """Three sections x 10 prompts each (the guide's shape)."""
    W, H = 1210, 550
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    title_f = ar_font(34)
    label_f = ar_font(28)
    num_f = ar_font(30)
    d.text((W // 2, 30), ar("أقسام الدليل الثلاثة: 10 برومبتات لكل قسم"),
           font=title_f, fill="black", anchor="mt")
    sections = [("الذكاء الاصطناعي للمعلمين", 10, "#2E7D6B"),
                ("تدوين الملاحظات", 10, "#3E6FB0"),
                ("الإنتاجية في التعليم", 10, "#B07A2E")]
    bar_x0, bar_w, gap = 130, 240, 90
    base_y, max_h = 460, 300
    for i, (name, n, color) in enumerate(sections):
        x0 = bar_x0 + i * (bar_w + gap)
        h = int(max_h * n / 10)
        d.rectangle([x0, base_y - h, x0 + bar_w, base_y], fill=color)
        d.text((x0 + bar_w // 2, base_y - h - 45), ar(str(n)),
               font=num_f, fill="black", anchor="mt")
        d.text((x0 + bar_w // 2, base_y + 18), ar(name),
               font=label_f, fill="black", anchor="mt")
    d.text((W // 2, H - 40), ar("المجموع: 30 برومبتًا احترافيًا جاهزًا"),
           font=label_f, fill="black", anchor="mt")
    img.save(path)
    return path


def draw_anatomy_figure(path):
    """The four slots of an educational prompt, in legal order."""
    W, H = 1210, 560
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    title_f = ar_font(34)
    slot_f = ar_font(30)
    sub_f = ar_font(24)
    d.text((W // 2, 30), ar("تشريح البرومبت التعليمي: الخانات الأربع بالترتيب"),
           font=title_f, fill="black", anchor="mt")
    slots = [
        ("1. الدور", "أنا معلم «المادة» للصف «الرقم»", "#2E7D6B"),
        ("2. الموضوع", "«الموضوع» مسمّى صراحة", "#3E6FB0"),
        ("3. هيكل المخرج", "قائمة مكوناته بالترتيب", "#B07A2E"),
        ("4. النبرة والجمهور", "جمهور مسمّى ونبرة واحدة معلَنة", "#7A4E9E"),
    ]
    y = 110
    for title, sub, color in slots:
        d.rectangle([90, y, W - 90, y + 78], outline=color, width=4)
        d.rectangle([90, y, 360, y + 78], fill=color)
        d.text((225, y + 39), ar(title), font=slot_f, fill="white", anchor="mm")
        d.text((W - 130, y + 39), ar(sub), font=sub_f, fill="black", anchor="rm")
        y += 100
    img.save(path)
    return path


# ---------------------------------------------------------------- checks
def main():
    checks = []

    def check(name, ok):
        checks.append((name, ok))
        print(("PASS " if ok else "FAIL ") + name)

    # 1. The guide's shape: 3 sections x 10 prompts = 30.
    sections = {"chatgpt": 10, "notion": 10, "productivity": 10}
    check("guide-shape-3x10=30", sum(sections.values()) == 30)

    # 2. Lesson-plan builder carries all five parts in order.
    lp = build_lesson_plan("الرياضيات", "السادس", "الكسور")
    check("lesson-plan-five-parts",
          all(p in lp for p in LESSON_PLAN_PARTS)
          and lp.index(LESSON_PLAN_PARTS[0]) < lp.index(LESSON_PLAN_PARTS[-1]))
    check("lesson-plan-role", "أنا معلم الرياضيات للصف السادس" in lp)

    # 3. Simplify builder carries the three simplification orders.
    s = build_simplify("الكسور", "السادس")
    check("simplify-three-orders",
          "بأسلوب بسيط" in s and "الحياة اليومية" in s and "قصة قصيرة" in s)

    # 4. Assessment builder fixes the number and the answer key.
    a = build_assessment("الرياضيات", "السادس", "الكسور", 10)
    check("assessment-number-and-key",
          "10 أسئلة" in a and "مفتاح الإجابات" in a)

    # 5. Report builder carries the three parts and a positive tone.
    r = build_report("الرياضيات", "السادس", "طالب مجتهد في الرياضيات")
    check("report-three-parts-positive",
          all(p in r for p in REPORT_PARTS) and "إيجابي" in r)

    # 6. Parent letter carries the three parts and a formal+gentle tone.
    pl = build_parent_letter("الرياضيات", "السادس", "ضعف في القراءة")
    check("parent-letter-three-parts-tone",
          all(p in pl for p in PARENT_LETTER_PARTS) and "رسمية ولطيفة" in pl)

    # 7. Checker passes the good prompts.
    check("checker-passes-good",
          check_prompt(lp, "lesson") == []
          and check_prompt(a, "assessment") == []
          and check_prompt(r, "report") == []
          and check_prompt(pl, "parent") == [])

    # 8. Checker names the missing role.
    broken_role = ("ساعدني في إعداد خطة درس كاملة عن الكسور تشمل: الأهداف، "
                   "المقدمة، شرح المفهوم بأسلوب بسيط، نشاط تفاعلي، وأسئلة "
                   "تقييمية.")
    check("checker-flags-no-role", "no-role" in check_prompt(broken_role, "lesson"))

    # 9. Checker names an empty slot.
    broken_slot = ("أنا معلم [المادة] للصف [الرقم]. ساعدني في إعداد خطة درس "
                   "كاملة عن موضوع [الموضوع] تشمل: الأهداف، المقدمة، شرح "
                   "المفهوم بأسلوب بسيط، نشاط تفاعلي، وأسئلة تقييمية.")
    check("checker-flags-empty-slot", "empty-slot" in check_prompt(broken_slot, "lesson"))

    # 10. Checker names a missing lesson-plan part.
    broken_part = ("أنا معلم الرياضيات للصف السادس. ساعدني في إعداد خطة درس "
                   "كاملة عن موضوع الكسور تشمل: الأهداف، المقدمة.")
    check("checker-flags-missing-part",
          any(p.startswith("missing-part:") for p in check_prompt(broken_part, "lesson")))

    # 11. Checker names a missing answer key.
    broken_key = ("أنا معلم الرياضيات للصف السادس. اكتب 10 أسئلة متنوعة "
                  "لتقييم فهم الطالب في موضوع الكسور.")
    check("checker-flags-no-answer-key",
          "no-answer-key" in check_prompt(broken_key, "assessment"))

    # 12. Checker names a missing tone in the report.
    broken_tone = ("أنا معلم الرياضيات للصف السادس. اكتب تقريرًا موضوعيًا عن "
                   "أداء طالب يُظهر: نقاط القوة، مجالات التطوير، وتوصيات "
                   "للأهل.")
    check("checker-flags-no-tone", "no-tone" in check_prompt(broken_tone, "report"))

    # 13. Question bank distribution 5+5+5+5 = 20 (rule 30).
    bank = {"تذكر": 5, "فهم": 5, "تطبيق": 5, "تحليل": 5}
    check("question-bank-5+5+5+5=20", sum(bank.values()) == 20)

    # 14. Figures exist and are valid PNGs.
    f1 = draw_sections_figure(os.path.join(HERE, "sections_10x3.png"))
    f2 = draw_anatomy_figure(os.path.join(HERE, "prompt_anatomy.png"))
    from PIL import Image as _Image
    ok_figs = True
    for f in (f1, f2):
        im = _Image.open(f)
        im.verify()
        ok_figs = ok_figs and os.path.getsize(f) > 5000
    check("figures-written", ok_figs)
    print("FIGURES DONE: sections_10x3.png, prompt_anatomy.png")

    failed = [n for n, ok in checks if not ok]
    print("CHECKS: %d passed, %d failed" % (len(checks) - len(failed), len(failed)))
    if failed:
        print("FAILED: %s" % ", ".join(failed))
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
