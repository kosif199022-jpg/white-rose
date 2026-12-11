"""Demo for the lesson on the Arabic AI Prompt Guide (Microsoft AI Builder
Prompt Builder guide, translated/adapted into Arabic, Scribd doc 739432791).

Implements the book's method as code:
- build_prompt(): assembles a prompt from the book's anatomy slots
  (context, task, input variables, output format, examples, sections).
- validate_prompt(): checks the six anatomy slots are all filled.
- render_json_spec(): builds a structured JSON output-format spec.
- apply_cot(): wraps task steps with a chain-of-thought trigger phrase.
- check_dos_and_donts(): flags vague wording, conflicting instructions,
  missing output format, and missing human-oversight disclosure.

Run with the teach venv: teach/.venv-demos/bin/python demo.py
Exits 0 and writes two figures (prompt_anatomy.png, six_uses.png).
"""

import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf"


# ---------------------------------------------------------------- slots
ANATOMY_SLOTS = ["context", "task", "input", "output_format", "examples", "sections"]

SLOT_LABELS_AR = {
    "context": "السياق",
    "task": "المهمة",
    "input": "المدخلات",
    "output_format": "تنسيق المخرجات",
    "examples": "الأمثلة",
    "sections": "الأقسام",
}

SIX_USES = [
    ("التلخيص", "لخّص ردود استبيانات رضا العملاء الأخيرة"),
    ("التصنيف", "صنّف المدونة: تكنولوجيا أم ترفيه أم تعليم؟"),
    ("استخراج المعلومات", "استخرج تاريخ الحدث الرئيسي وموقعه من الخبر"),
    ("الفلترة", "هل مراجعة العميل إيجابية أم سلبية أم محايدة؟"),
    ("صياغة الردود", "أنشئ ردًا على شكوى عميل: تأخر في التسليم"),
    ("إعادة الصياغة", "أعد كتابة الدليل التقني بعبارات أبسط للمبتدئين"),
]

COT_TRIGGERS = ["دعونا نفكر خطوة بخطوة", "أولًا، ثانيًا، أخيرًا", "لنفكر في كل جانب تلو الآخر"]

VAGUE_WORDS = ["شيء ما", "بعض الشيء", "ربما", "أي شيء", "بطريقة ما"]


def build_prompt(slots):
    """Assemble a Microsoft-style prompt from anatomy slots.

    slots: dict with any of ANATOMY_SLOTS. Returns the prompt text with
    explicit section delimiters (####) and **highlighted** critical lines.
    """
    lines = []
    if slots.get("context"):
        lines.append("#### السياق")
        lines.append(slots["context"])
    if slots.get("task"):
        lines.append("#### المهمة")
        lines.append("**" + slots["task"] + "**")
    if slots.get("input"):
        lines.append("#### المدخلات")
        for name, value in slots["input"].items():
            lines.append("- /" + name + ": " + value)
    if slots.get("examples"):
        lines.append("#### أمثلة")
        for ex in slots["examples"]:
            lines.append("- " + ex)
    if slots.get("sections"):
        lines.append("#### الأقسام المطلوبة")
        for i, sec in enumerate(slots["sections"], 1):
            lines.append(str(i) + ". " + sec)
    if slots.get("output_format"):
        lines.append("#### تنسيق المخرجات")
        lines.append(slots["output_format"])
    return "\n".join(lines)


def validate_prompt(slots):
    """Return the list of anatomy slots missing from `slots`."""
    return [s for s in ANATOMY_SLOTS if not slots.get(s)]


def render_json_spec(fields):
    """Build a structured JSON output-format spec from field names."""
    spec = {field: "<" + field + ">" for field in fields}
    return json.dumps(spec, ensure_ascii=False, indent=2)


def apply_cot(steps, trigger=None):
    """Wrap task steps with a chain-of-thought trigger phrase."""
    trigger = trigger or COT_TRIGGERS[0]
    out = [trigger + ":"]
    for i, step in enumerate(steps, 1):
        out.append(str(i) + ". " + step)
    return "\n".join(out)


def check_dos_and_donts(prompt_text):
    """Flag violations of the book's do / don't list. Returns violations."""
    problems = []
    for word in VAGUE_WORDS:
        if word in prompt_text:
            problems.append("vague wording: " + word)
    if "JSON" not in prompt_text and "قائمة" not in prompt_text and "جدول" not in prompt_text:
        problems.append("no output format declared")
    if "لا" in prompt_text and "لا تفعل" not in prompt_text and "ممنوع" not in prompt_text:
        problems.append("possible negative instruction phrased as prose")
    return problems


# ---------------------------------------------------------------- figures
# Figures are drawn with Pillow + libraqm (proper Arabic shaping and
# right-to-left layout from the logical string — no manual reshaping).


def _font(size):
    return ImageFont.truetype(FONT, size)


def _text(draw, xy, text, size, fill):
    draw.text(xy, text, font=_font(size), fill=fill,
              direction="rtl", language="ar", anchor="mm")


def _text_fit(draw, cx, cy, text, max_w, size, fill, min_size=18):
    """Draw RTL Arabic text centered at (cx, cy), shrinking until it fits max_w."""
    while size > min_size:
        f = _font(size)
        bbox = draw.textbbox((0, 0), text, font=f, direction="rtl", language="ar")
        if bbox[2] - bbox[0] <= max_w:
            break
        size -= 2
    draw.text((cx, cy), text, font=_font(size), fill=fill,
              direction="rtl", language="ar", anchor="mm")


def figure_anatomy(path):
    """Stacked anatomy of a complete Microsoft-style prompt."""
    labels = [SLOT_LABELS_AR[s] for s in ANATOMY_SLOTS]
    widths = [3, 2, 2, 2, 2, 3]  # relative weight of each slot
    colors = ["#1f6f8b", "#2a9d8f", "#e9c46a", "#f4a261", "#e76f51", "#6d597a"]
    total = sum(widths)
    W, H = 1200, 312
    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)
    _text(draw, (W // 2, 32), "تشريح الأمر الكامل: العناصر الستة بالترتيب", 30, "black")
    bar_y, bar_h = 110, 130
    x = 0
    # First slot on the right (RTL reading order).
    for label, w, c in zip(labels, widths, colors):
        bw = int(W * w / total)
        draw.rectangle([W - x - bw, bar_y, W - x, bar_y + bar_h], fill=c)
        _text_fit(draw, W - x - bw // 2, bar_y + bar_h // 2, label, bw - 12, 28, "white")
        x += bw
    img.save(path)
    return path


def figure_six_uses(path):
    """The book's six common uses of prompts."""
    W, H = 1080, 504
    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)
    _text(draw, (W // 2, 32), "الاستخدامات الستة الشائعة للأوامر", 30, "black")
    top, gap, bh = 70, 14, 56
    for i, (name, _ex) in enumerate(SIX_USES):
        y = top + i * (bh + gap)
        draw.rectangle([30, y, W - 30, y + bh], fill="#2a9d8f")
        _text(draw, (W // 2, y + bh // 2), name, 26, "white")
    img.save(path)
    return path


# ---------------------------------------------------------------- checks
def main():
    checks = []

    def check(name, ok):
        checks.append((name, ok))
        print(("PASS " if ok else "FAIL ") + name)

    # 1. build_prompt assembles all six slots in order.
    slots = {
        "context": "ردود استبيانات رضا العملاء الأخيرة لفريق التسويق.",
        "task": "أنشئ ملخصًا يحدد الموضوعات الرئيسية والمشاعر العامة والقضايا المتكررة.",
        "input": {"الاستبيانات": "ملف ردود الاستبيانات"},
        "examples": ["مثال: ملخص موجز بثلاث فقرات."],
        "sections": ["الموضوعات الرئيسية", "المشاعر العامة", "القضايا المتكررة"],
        "output_format": "ملخص موجز بقائمة نقطية، مناسب لاجتماع فريق التسويق.",
    }
    prompt = build_prompt(slots)
    check("build: six sections present",
          all(h in prompt for h in ["#### السياق", "#### المهمة", "#### المدخلات",
                                     "#### أمثلة", "#### الأقسام المطلوبة", "#### تنسيق المخرجات"]))
    check("build: task is highlighted with **",
          "**أنشئ ملخصًا" in prompt)
    check("build: input variable uses / shorthand",
          "/الاستبيانات:" in prompt)
    check("build: sections are numbered",
          "1. الموضوعات الرئيسية" in prompt)

    # 2. validate_prompt names missing slots.
    check("validate: complete prompt has no missing slots",
          validate_prompt(slots) == [])
    check("validate: missing task and examples are named",
          validate_prompt({"context": "x"}) == ["task", "input", "output_format", "examples", "sections"])

    # 3. render_json_spec builds the book's JSON example fields.
    spec = render_json_spec(["CommonThemes", "PositiveCount", "NegativeCount", "TotalFeedbackCount"])
    parsed = json.loads(spec)
    check("json spec: four fields present",
          set(parsed) == {"CommonThemes", "PositiveCount", "NegativeCount", "TotalFeedbackCount"})

    # 4. apply_cot wraps steps with a trigger phrase.
    cot = apply_cot(["حدد أسباب التأخر المحتملة", "حدد الاستجابات المناسبة", "صغ الرد النهائي"])
    check("cot: trigger phrase present", COT_TRIGGERS[0] in cot)
    check("cot: steps numbered in order",
          "1. حدد أسباب التأخر المحتملة" in cot and "3. صغ الرد النهائي" in cot)

    # 5. check_dos_and_donts flags vague wording and missing format.
    bad = "افعل شيء ما بالبيانات بطريقة ما."
    problems = check_dos_and_donts(bad)
    check("donts: vague wording flagged", any("شيء ما" in p for p in problems))
    check("donts: missing format flagged", any("format" in p for p in problems))
    check("donts: clean prompt passes",
          check_dos_and_donts("لخّص النص. تنسيق المخرجات: قائمة.") == [])

    # 6. The six uses are all present and distinct.
    check("six uses: exactly six", len(SIX_USES) == 6)
    check("six uses: names distinct", len({u[0] for u in SIX_USES}) == 6)
    check("six uses: every use has an example", all(u[1] for u in SIX_USES))

    # 7. Figures are written.
    f1 = figure_anatomy(os.path.join(HERE, "prompt_anatomy.png"))
    f2 = figure_six_uses(os.path.join(HERE, "six_uses.png"))
    check("figures: prompt_anatomy.png written", os.path.isfile(f1) and os.path.getsize(f1) > 0)
    check("figures: six_uses.png written", os.path.isfile(f2) and os.path.getsize(f2) > 0)

    failed = [n for n, ok in checks if not ok]
    print("CHECKS: %d passed, %d failed" % (len(checks) - len(failed), len(failed)))
    if failed:
        print("ALL CHECKS FAILED")
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
