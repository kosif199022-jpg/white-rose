"""Demo for the lesson on
*دليل هندسة الأوامر من OpenAI* — ترجمة وإعداد د. فادي عمروش (Scribd doc
758055626، 52 صفحة) — ترجمة مجتزأة غير رسمية لدليل OpenAI الرسمي
لهندسة الأوامر، بأربع استراتيجيات و17 تكتيكًا.

This demo encodes the book's tactics in executable form (all rules
are the lesson's own wording; the examples below are new Arabic
prompts built from the book's *patterns*, not copies of its text):
  * build_prompt() - assembles a system/user pair: persona + format
    in SYSTEM, the task in USER, with delimiters, numbered steps,
    few-shot examples, an approximate length and a reference passage
    with an explicit abstention line - Rules 4-6, 8-14, 17-18.
  * check_prompt() - grades any prompt 0-100 against a checklist
    drawn from the lesson - Rules 1-3, 5-6, 9-14, 31-33.
  * compare_prompts() - the book's own weak/strong Excel pair
    (L342-348): "كيف أجمع الأرقام في Excel؟" vs. the detailed
    rewrite, scored side by side - Rules 1, 3.
  * classify_query() - the book's customer-service classification
    tactic: primary + secondary category, JSON output - Rules 19-21.
  * summarize_in_chunks() - the book's long-document tactic: split
    a long text, summarise each chunk, merge the summaries, carrying
    a running summary forward - Rules 23-24.
  * solve_first() - the book's solar-cost example: judging a
    student's solution directly repeats its error (450x + 100,000),
    solving first finds the true total (360x + 100,000) - Rules 27-28.
  * evaluate_answer() - the book's gold-answer tactic: check each
    required fact (Neil Armstrong, 21 July 1969) and count the yes
    answers - Rule 35.

Also generates the two lesson figures (Pillow + libraqm, because
matplotlib breaks Arabic shaping):
  * score_before_after.png - checklist score per check: bare
    question vs. detailed rewrite
  * strategies.png - the book's 4 strategies and their 17 tactics

Run:  ~/workspace/living-pen-build/teach/.venv-demos/bin/python demo.py
Exit 0 on success (all internal assertions pass).
"""

from __future__ import annotations

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

FONT_REG = "/home/hatch/.local/share/fonts/NotoNaskhArabic-Regular.ttf"
FONT_BOLD = "/home/hatch/.local/share/fonts/NotoNaskhArabic-Bold.ttf"

from PIL import Image, ImageDraw, ImageFont  # noqa: E402


def font(size: int, bold: bool = False):
    path = FONT_BOLD if bold else FONT_REG
    return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)


# ---------------------------------------------------------------- builder
def build_prompt(system_role, task, *, details="", steps=None,
                 examples=None, length="", reference="",
                 abstain="لم أستطع إيجاد إجابة"):
    """Assemble a system/user prompt pair the way the book teaches.

    SYSTEM carries the persona and the answer format; USER carries
    the task, its details, its delimiters and its reference text.
    Rules 4-6, 8-14, 17-18.  A slot left empty is a named gap, not a
    silent guess: the builder refuses a task with no details at all.
    """
    if not task.strip():
        raise ValueError("المهمة فارغة: لا يمكن بناء برومبت بلا مهمة")
    if not details.strip():
        raise ValueError("لا تفاصيل: أضف السياق أو صرّح بأنه غير متوفر")
    system_lines = [f"تصرف بصفتك {system_role}."]
    if steps:
        system_lines.append("اتبع الخطوات التالية بالترتيب:")
        for i, step in enumerate(steps, 1):
            system_lines.append(f"الخطوة {i}: {step}")
    if length:
        system_lines.append(f"طول الإجابة المطلوب: {length}.")
    if reference:
        system_lines.append(
            "استخدم النص المرجعي التالي فقط للإجابة. "
            f"إذا لم تجد الإجابة فيه فاكتب: \"{abstain}\"."
        )
    user_lines = [task, "", f"التفاصيل: {details}"]
    if examples:
        user_lines.append("")
        user_lines.append("أمثلة على الأسلوب المطلوب:")
        for ex in examples:
            user_lines.append(f"- {ex}")
    if reference:
        user_lines.append("")
        user_lines.append('"""' + reference + '"""')
    return {"system": "\n".join(system_lines),
            "user": "\n".join(user_lines)}


# ---------------------------------------------------------------- checker
# Checklist drawn from the lesson.  Each check is an Arabic name and a
# pattern; a check passes when its pattern is found in the prompt.
CHECKS = [
    ("تفاصيل وسياق", re.compile(r"(التفاصيل|السياق|صفوف|عمود|الإجمالي|آلية)")),
    ("تقمّص شخصية", re.compile(r"(بصفتك|تصرف بصفتك|خبير)")),
    ("محدّدات واضحة", re.compile(r'(""")|<article>|###')),
    ("خطوات مرقّمة", re.compile(r"(الخطوة \d|خطوة بخطوة)")),
    ("أمثلة توضيحية", re.compile(r"(أمثلة|مثال|كما في)")),
    ("طول تقريبي", re.compile(r"(نحو \d+ كلمة|فقرتين|ثلاث نقاط|في حدود)")),
    ("مرجع وامتناع", re.compile(r"(النص المرجعي|لم أستطع إيجاد|معلومات غير كافية)")),
    ("وقت للتفكير", re.compile(r"(حلّ.*بنفسك|قبل أن تقرر|فكّر أولاً)")),
    ("أداة خارجية", re.compile(r"(Python|الكود|نفّذ|اكتب كود)") ),
    ("تنسيق مخرجات", re.compile(r"(JSON|جدول|قائمة|Markdown)")),
]


def check_prompt(prompt: dict) -> dict:
    """Grade a system/user prompt pair 0-100 against the checklist."""
    text = prompt.get("system", "") + "\n" + prompt.get("user", "")
    results = {name: bool(pat.search(text)) for name, pat in CHECKS}
    score = round(100 * sum(results.values()) / len(results))
    return {"score": score, "checks": results}


def compare_prompts() -> dict:
    """The book's weak/strong Excel pair (L342-348), scored side by side."""
    bare = {"system": "", "user": "كيف أجمع الأرقام في Excel؟"}
    rewritten = build_prompt(
        "خبير في برنامج Excel",
        "كيف أجمع مبالغ بالدولار في صفوف متعددة بطريقة آلية؟",
        details="النتائج تظهر في عمود على اليمين يعرف بـ «الإجمالي» لكل صف",
        steps=["اشرح الدالة خطوة بخطوة", "أعطِ مثالًا على صف واحد"],
        examples=["مثال: صف فيه 10 و20 و30 يعطي إجماليًا 60"],
        length="في حدود فقرتين",
        reference="الدالة SUM تجمع نطاقًا من الخلايا.",
    )
    return {"bare": check_prompt(bare), "rewritten": check_prompt(rewritten)}


# ------------------------------------------------------------- classify
# The book's customer-service categories (L956-972, L990-1030).
CATEGORIES = {
    "الفواتير": ["إلغاء الاشتراك", "إضافة طريقة الدفع", "شرح التهمة", "النزاع على تهمة"],
    "الدعم الفني": ["استكشاف الأخطاء وإصلاحها", "توافق الجهاز", "تحديثات البرنامج"],
    "إدارة الحساب": ["إعادة تعيين كلمة المرور", "تحديث المعلومات الشخصية",
                     "حساب مغلق", "أمن الحساب"],
    "الاستفسار العام": ["معلومات المنتج", "التسعير", "التعليق", "التحدث إلى إنسان"],
}
_KEYWORDS = {
    "الفواتير": ["فاتورة", "دفع", "اشتراك", "تهمة", "خصم"],
    "الدعم الفني": ["إنترنت", "لا يعمل", "راوتر", "خطأ", "جهاز", "تحديث"],
    "إدارة الحساب": ["كلمة المرور", "حساب", "تسجيل الدخول", "أمن"],
    "الاستفسار العام": ["سعر", "منتج", "معلومات", "إنسان"],
}


def classify_query(text: str) -> dict:
    """Classify a query into primary + secondary category (Rules 19-21).

    Returns JSON-shaped output with the fixed keys the book demands.
    The classifier only picks from the book's own categories; an
    unrecognised query is labelled as such instead of guessed.
    """
    scores = {cat: sum(1 for kw in kws if kw in text)
              for cat, kws in _KEYWORDS.items()}
    best = max(scores, key=scores.get)
    if scores[best] == 0:
        return {"primary": "غير مصنّف", "secondary": "غير مصنّف"}
    return {"primary": best, "secondary": CATEGORIES[best][0]}


# ------------------------------------------------- chunked summarisation
def summarize_in_chunks(text: str, chunk_words: int = 40) -> dict:
    """Summarise a long text chunk by chunk, then merge (Rules 23-24).

    Each chunk is reduced to its first 12 words (a stand-in for a
    model summary); the merged summary carries a running summary of
    the preceding chunks forward, the way the book prescribes.
    """
    words = text.split()
    if not words:
        raise ValueError("النص فارغ: لا شيء لتلخيصه")
    chunks = [words[i:i + chunk_words]
              for i in range(0, len(words), chunk_words)]
    summaries = [" ".join(chunk[:12]) for chunk in chunks]
    running = ""
    merged_parts = []
    for summary in summaries:
        running = (running + " " + summary).strip() if running else summary
        merged_parts.append(running)
    return {"chunks": len(chunks), "summaries": summaries,
            "merged": " / ".join(merged_parts)}


# ------------------------------------------------------- solve first
def solve_first(student_total: str, land: int = 100, panels: int = 250,
                maintenance_flat: int = 100000, maintenance_per: int = 10) -> dict:
    """Solve the book's solar-cost problem first, then judge (Rules 27-28).

    The student's solution says the total is 450x + 100,000 because it
    charges maintenance at 100x; solving from first principles gives
    100x + 250x + 100,000 + 10x = 360x + 100,000.  Judging the
    student directly (without solving) repeats the student's error.
    """
    correct = f"{land + panels + maintenance_per}x + {maintenance_flat:,}"
    judged_directly = student_total == correct
    return {"correct_total": correct, "student_total": student_total,
            "student_correct": judged_directly,
            "verdict": "حل الطالب صحيح" if judged_directly else
                       "حل الطالب غير صحيح: أخطأ في تكلفة الصيانة (100x بدل 10x)"}


# ------------------------------------------------------- gold evaluation
def evaluate_answer(answer: str, facts: list) -> dict:
    """Count how many required facts the answer contains (Rule 35).

    The book's example facts: Neil Armstrong was the first person to
    walk on the moon; the date was 21 July 1969.  Each fact is checked
    separately and the count is returned as JSON, the book's format.
    """
    found = {fact: fact in answer for fact in facts}
    count = sum(found.values())
    return {"facts": found, "count": count,
            "json": json.dumps({"count": count}, ensure_ascii=False)}


# ---------------------------------------------------------------- figures
TEAL = (46, 125, 107)
RED = (192, 57, 43)
INK = (30, 30, 30)
GREY = (120, 120, 120)
LIGHT = (235, 240, 238)


def _draw_text(draw, xy, text, fnt, fill=INK, anchor="mm"):
    draw.text(xy, text, font=fnt, fill=fill, anchor=anchor)


def figure_before_after(path: str) -> None:
    """Grouped bars per check: bare question vs. detailed rewrite."""
    comp = compare_prompts()
    names = [name for name, _ in CHECKS]
    bare = [1 if comp["bare"]["checks"][n] else 0 for n in names]
    fixed = [1 if comp["rewritten"]["checks"][n] else 0 for n in names]
    W, H = 1100, 620
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    _draw_text(d, (W // 2, 40),
               "قائمة الفحص: سؤال مجرّد مقابل إعادة كتابة مفصّلة",
               font(30, bold=True))
    _draw_text(d, (W // 2, 78),
               f"النتيجة: المجرّد {comp['bare']['score']} من 100، المعاد كتابته {comp['rewritten']['score']} من 100",
               font(22))
    # legend
    d.rectangle([W - 420, 108, W - 396, 128], fill=RED)
    _draw_text(d, (W - 380, 118), "السؤال المجرّد", font(20), anchor="lm")
    d.rectangle([W - 200, 108, W - 176, 128], fill=TEAL)
    _draw_text(d, (W - 160, 118), "إعادة الكتابة", font(20), anchor="lm")
    top, bottom = 150, 560
    row_h = (bottom - top) / len(names)
    bar_max = 380
    label_x = W - 60
    for i, name in enumerate(names):
        y = top + i * row_h + row_h / 2
        _draw_text(d, (label_x, y), name, font(21), anchor="rm")
        x0 = 60
        d.rectangle([x0, y - 13, x0 + bar_max * bare[i], y + 2], fill=RED)
        d.rectangle([x0, y + 4, x0 + bar_max * fixed[i], y + 19], fill=TEAL)
        # Latin digits and the hyphen are drawn in DejaVu: Noto Naskh
        # Arabic has no hyphen glyph, so it renders as a tofu box.
        latin = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 19)
        _draw_text(d, (x0 + bar_max + 12, y), f"{bare[i]} - {fixed[i]}",
                   latin, fill=GREY, anchor="lm")
    img.save(path)


def figure_strategies(path: str) -> None:
    """Bars: the book's 4 strategies and how many tactics each holds."""
    strategies = [
        ("تعليمات واضحة", 8),
        ("تقسيم المهام المعقدة", 3),
        ("وقت للتفكير العميق", 3),
        ("استخدام أدوات خارجية", 3),
    ]
    W, H = 1100, 560
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    _draw_text(d, (W // 2, 40),
               "استراتيجيات الكتاب الأربع وتكتيكاتها (17 تكتيكًا)",
               font(30, bold=True))
    base = 470
    top = 120
    n = len(strategies)
    slot = W // n
    for i, (name, count) in enumerate(strategies):
        cx = slot * i + slot // 2
        h = int((base - top) * count / 8)
        d.rectangle([cx - 90, base - h, cx + 90, base], fill=TEAL)
        _draw_text(d, (cx, base - h - 24), str(count), font(30, bold=True))
        _draw_text(d, (cx, base + 30), name, font(22))
    d.line([(60, base), (W - 60, base)], fill=INK, width=2)
    _draw_text(d, (W // 2, 530), "المجموع: 17 تكتيكًا", font(22), fill=GREY)
    img.save(path)


# ---------------------------------------------------------------- main
def main() -> int:
    checks_passed = 0

    def ok(cond: bool, label: str) -> None:
        nonlocal checks_passed
        assert cond, f"FAILED: {label}"
        checks_passed += 1
        print(f"PASS {label}")

    # 1. The builder refuses an empty task and a detail-free prompt.
    for kwargs, needle in (
        ({"task": "  ", "details": "x"}, "المهمة فارغة"),
        ({"task": "لخّص هذا", "details": "  "}, "لا تفاصيل"),
    ):
        try:
            build_prompt("خبير", **kwargs)
            ok(False, f"builder refuses: {needle}")
        except ValueError as exc:
            ok(needle in str(exc), f"builder refuses: {needle}")

    # 2. A full prompt carries persona, steps, length and the reference.
    full = build_prompt(
        "خبير في برنامج Excel",
        "كيف أجمع مبالغ بالدولار في صفوف متعددة بطريقة آلية؟",
        details="النتائج في عمود «الإجمالي» لكل صف",
        steps=["اشرح الدالة", "أعطِ مثالًا"],
        examples=["صف فيه 10 و20 يعطي 30"],
        length="في حدود فقرتين",
        reference="الدالة SUM تجمع نطاقًا من الخلايا.",
    )
    ok("بصفتك خبير في برنامج Excel" in full["system"], "persona in SYSTEM")
    ok("الخطوة 2" in full["system"], "numbered steps in SYSTEM")
    ok('"""الدالة SUM' in full["user"], "reference delimited in USER")
    ok("لم أستطع إيجاد إجابة" in full["system"], "abstention line present")

    # 3. The bare question scores low; the rewrite scores high (Rule 3).
    comp = compare_prompts()
    ok(comp["bare"]["score"] < 40,
       f"bare question scores low ({comp['bare']['score']})")
    ok(comp["rewritten"]["score"] >= 70,
       f"rewritten prompt scores high ({comp['rewritten']['score']})")

    # 4. The rewrite passes the detail and persona checks; bare fails them.
    for name in ("تفاصيل وسياق", "تقمّص شخصية"):
        ok(comp["rewritten"]["checks"][name], f"rewrite passes {name}")
        ok(not comp["bare"]["checks"][name], f"bare question fails {name}")

    # 5. Classification: the book's own router example (L974, L1034).
    got = classify_query("أحتاج إلى تشغيل الإنترنت مرة أخرى")
    ok(got["primary"] == "الدعم الفني",
       f"router example classifies as technical support ({got})")
    ok(set(got) == {"primary", "secondary"}, "classifier returns fixed JSON keys")
    unknown = classify_query("مرحبًا، كيف حالك؟")
    ok(unknown["primary"] == "غير مصنّف", "unrecognised query is not guessed")

    # 6. Chunked summarisation: 100 words in 40-word chunks = 3 chunks.
    long_text = " ".join(f"كلمة{i}" for i in range(100))
    res = summarize_in_chunks(long_text, chunk_words=40)
    ok(res["chunks"] == 3, f"100 words split into 3 chunks ({res['chunks']})")
    ok(len(res["summaries"]) == 3, "one summary per chunk")
    ok(res["summaries"][0] in res["merged"], "merged summary carries chunk 1")

    # 7. Empty text is refused, not silently summarised.
    try:
        summarize_in_chunks("   ")
        ok(False, "empty text refused")
    except ValueError:
        ok(True, "empty text refused")

    # 8. Solve first: the student's 450x + 100,000 is wrong; 360x is right.
    verdict = solve_first("450x + 100,000")
    ok(verdict["correct_total"] == "360x + 100,000",
       f"solved total is 360x + 100,000 ({verdict['correct_total']})")
    ok(not verdict["student_correct"], "student solution judged incorrect")
    ok("100x بدل 10x" in verdict["verdict"], "verdict names the exact error")
    ok(solve_first("360x + 100,000")["student_correct"],
       "a correct student solution passes")

    # 9. Gold-answer evaluation: both Armstrong facts present = 2.
    facts = ["نيل أرمسترونج كان أول شخص يسير على سطح القمر",
             "21 يوليو 1969"]
    answer = ("نيل أرمسترونج كان أول شخص يسير على سطح القمر، "
              "وكانت أول خطوة له في 21 يوليو 1969.")
    ev = evaluate_answer(answer, facts)
    ok(ev["count"] == 2, f"both gold facts found (count={ev['count']})")
    ok(ev["json"] == '{"count": 2}', "count returned as JSON")
    partial = evaluate_answer("نيل أرمسترونج كان أول شخص يسير على سطح القمر.", facts)
    ok(partial["count"] == 1, "partial answer counts 1 of 2 facts")

    # 10. Figures are written and non-trivial.
    fig1 = os.path.join(HERE, "score_before_after.png")
    fig2 = os.path.join(HERE, "strategies.png")
    figure_before_after(fig1)
    figure_strategies(fig2)
    for fig in (fig1, fig2):
        ok(os.path.isfile(fig) and os.path.getsize(fig) > 5000,
           f"figure written: {os.path.basename(fig)}")

    print(f"\nCHECKS: {checks_passed} passed, 0 failed")
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
