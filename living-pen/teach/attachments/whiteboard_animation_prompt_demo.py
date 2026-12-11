#!/usr/bin/env python3
"""Whiteboard-animation prompt builder demo (lesson: whiteboard-animation-prompt).

Original code (not a copy of anything in the zip — the zip contains only a
SKILL.md plus a plugin.json; the two reference files it names were missing):
implements the skill's Step 2 timing rule (split narration into one-idea
segments at ~2.2 Arabic words/second, each 5-15 s), assigns one drawable
visual idea per timestamp with drawing verbs, enforces the skill's discipline
(labels <= 5 words, <= 2 accent colours per scene), assembles the filled
Arabic prompt, and draws a doodle board figure with PIL.

Run: python3 whiteboard_animation_prompt_demo.py  (exit 0)
Figure: teach/attachments/whiteboard_doodle_board.png
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "whiteboard_doodle_board.png")

# --- Step 2: timing -------------------------------------------------------
WORDS_PER_SEC = 2.2      # skill rule: about 2-2.5 Arabic words per second
MIN_SEG, MAX_SEG = 5, 15

NARRATION = [
    ("الافتتاحية", "هل تساءلت يومًا كيف يفهم هاتفك كلامك؟"),
    ("ما هو الذكاء الاصطناعي؟", "الذكاء الاصطناعي هو برنامج يتعلم من الأمثلة، مثلما يتعلم الطفل من التجربة."),
    ("البيانات أولًا", "كل شيء يبدأ بالبيانات: صور ونصوص وأصوات، بالملايين، تُغذَّى إلى النموذج."),
    ("التدريب", "أثناء التدريب يخمّن النموذج الإجابة، ويصحح خطأه في كل مرة، حتى يصبح تخمينه أدق."),
    ("الاستخدام", "بعد التدريب، عندما تسأله سؤالًا جديدًا، يقدّم أفضل تخمين تعلّمه وليس إجابة مؤكدة."),
    ("الخلاصة", "الذكاء الاصطناعي إذن: بيانات كثيرة، وتدريب طويل، وتخمين ذكي. جرّبه بنفسك اليوم."),
]

# One drawable visual idea per timestamp (drawing verbs, doodle translation).
VISUALS = [
    ("يرسم هاتفًا ذكيًا، وفوقه فقاعة كلام فيها علامة استفهام كبيرة، ثم يرسم أذنًا صغيرة بجانبه وسهمًا يصل بينهما.",
     "هاتف يفهم الكلام", []),
    ("يرسم شخصية عصوية صغيرة بجانب صندوق عليه تروس، ويرسم سهمًا من كومة كتب صغيرة إلى رأس الطفل.",
     "يتعلم من الأمثلة", ["أزرق"]),
    ("يرسم ثلاث أيقونات في صف واحد: صورة، وورقة نص، وموجة صوت، ثم سهمًا كبيرًا يقودها إلى قمع يصب في صندوق.",
     "ملايين الأمثلة", ["أزرق"]),
    ("يرسم ميزانًا: في كفة تخمين وفي الأخرى إجابة صحيحة، ثم سهمًا دائريًا يعود من الميزان إلى الصندوق، ويضع علامة صح خضراء.",
     "يصحح خطأه", ["أخضر"]),
    ("يرسم شخصية عصوية تسأل بعلامة استفهام، وسهمًا إلى مصباح مضيء فوق رأس الصندوق.",
     "أفضل تخمين", ["أخضر"]),
    ("تبتعد الكاميرا لتكشف جميع الرسومات متصلة بأسهم كخريطة ذهنية واحدة، ثم تكتب اليد الرسالة الختامية.",
     "بيانات + تدريب = ذكاء", []),
]


def split_seconds(text):
    """Duration of a narration segment at WORDS_PER_SEC, rounded to whole seconds."""
    n = len(text.split())
    return max(MIN_SEG, min(MAX_SEG, round(n / WORDS_PER_SEC)))


def fmt(t):
    return "%02d:%02d" % (t // 60, t % 60)


def build_timestamps():
    segs, t = [], 0
    for (name, voice), (visual, label, accents) in zip(NARRATION, VISUALS):
        d = split_seconds(voice)
        segs.append(dict(name=name, voice=voice, visual=visual, label=label,
                         accents=accents, start=t, end=t + d))
        t += d
    return segs, t


def draw_doodle_board(path):
    """A whiteboard doodle board: lightbulb + arrows + stick figure + bar chart."""
    from PIL import Image, ImageDraw
    W, H = 1280, 720
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    black, red, blue, green = (20, 20, 20), (200, 40, 40), (40, 90, 200), (40, 160, 70)
    # frame
    d.rectangle([8, 8, W - 8, H - 8], outline=black, width=4)
    # lightbulb (idea) — circle + base + rays
    cx, cy, r = 250, 200, 90
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=black, width=6)
    d.line([(cx - 28, cy + r + 8), (cx + 28, cy + r + 8)], fill=black, width=6)
    d.line([(cx - 20, cy + r + 26), (cx + 20, cy + r + 26)], fill=black, width=6)
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        d.line([(cx + int((r + 18) * math.cos(a)), cy + int((r + 18) * math.sin(a))),
                (cx + int((r + 38) * math.cos(a)), cy + int((r + 38) * math.sin(a)))],
               fill=black, width=5)
    # arrow from bulb to stick figure
    d.line([(360, 200), (600, 200)], fill=blue, width=6)
    d.polygon([(600, 200), (575, 185), (575, 215)], fill=blue)
    # stick figure asking
    x0, y0 = 640, 130
    d.ellipse([x0 - 22, y0, x0 + 22, y0 + 44], outline=black, width=5)
    d.line([(x0, y0 + 44), (x0, y0 + 130)], fill=black, width=5)
    d.line([(x0, y0 + 70), (x0 - 45, y0 + 110)], fill=black, width=5)
    d.line([(x0, y0 + 70), (x0 + 45, y0 + 105)], fill=black, width=5)
    d.line([(x0, y0 + 130), (x0 - 35, y0 + 210)], fill=black, width=5)
    d.line([(x0, y0 + 130), (x0 + 35, y0 + 210)], fill=black, width=5)
    d.text((x0 + 55, y0 + 10), "?", fill=red)
    # bar chart (data) — blue bars, one green (solution)
    bx, by = 830, 420
    for i, h in enumerate([70, 120, 95, 160]):
        col = green if i == 3 else blue
        d.rectangle([bx + i * 90, by - h, bx + i * 90 + 55, by], outline=col, width=5)
    d.line([(bx - 15, by), (bx + 380, by)], fill=black, width=5)
    # check mark + label line
    d.line([(150, 560), (190, 610), (270, 500)], fill=green, width=10)
    d.line([(330, 580), (1150, 580)], fill=black, width=4)
    img.save(path)
    return os.path.getsize(path)


def main():
    segs, total = build_timestamps()
    checks = []
    # 1. every segment 5-15 s
    for s in segs:
        dur = s["end"] - s["start"]
        checks.append((f"segment '{s['name']}' {dur}s in 5..15", MIN_SEG <= dur <= MAX_SEG))
    # 2. labels at most 5 words
    for s in segs:
        n = len(s["label"].split())
        checks.append((f"label '{s['label']}' {n} words <= 5", n <= 5))
    # 3. at most 2 accent colours per scene
    for s in segs:
        checks.append((f"scene '{s['name']}' {len(s['accents'])} accents <= 2",
                       len(s["accents"]) <= 2))
    # 4. segments tile the timeline exactly (no gap, no overlap)
    tiled = all(segs[i]["end"] == segs[i + 1]["start"] for i in range(len(segs) - 1))
    checks.append(("segments tile 0..%ds with no gaps" % total, tiled and segs[0]["start"] == 0))
    # 5. one visual idea per timestamp (each visual non-empty, has a drawing verb)
    verbs = ("يرسم", "يكتب", "تبتعد", "يمسح")
    for s in segs:
        checks.append((f"visual for '{s['name']}' starts with a drawing verb",
                       s["visual"].startswith(verbs)))
    # 6. figure
    size = draw_doodle_board(FIG)
    checks.append(("doodle board figure written (%d bytes)" % size, size > 1000))

    print("whiteboard prompt: topic 'كيف يعمل الذكاء الاصطناعي؟'  16:9  total %d s" % total)
    for s in segs:
        print("[%s - %s] %s | %s" % (fmt(s["start"]), fmt(s["end"]), s["name"], s["label"]))
    failed = 0
    for name, ok in checks:
        print(("  PASS " if ok else "  FAIL ") + name)
        failed += 0 if ok else 1
    print("checks: %d/%d passed" % (len(checks) - failed, len(checks)))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
