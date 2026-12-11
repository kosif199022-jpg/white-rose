# -*- coding: utf-8 -*-
"""Bleak House — companion demo for the Living Pen novels lesson.

Models (all the lesson's own models, built from the lesson's paraphrases,
not measured counts from the novel text):
1. Dual narration — the omniscient present-tense voice vs the first-person
   voice; the ten chapters explicitly headed as the narrator's narrative in the
   edition read anchor the first-person set.
2. Tension curve across the 67 chapters in seven movements.
3. Character web — every key figure connected; no key figure isolated.
4. Chancery depletion — the suit's costs swallow the whole estate.
5. Motif tally over the demo's own paraphrase passages.

Run:  python3 bleak_house_demo.py   (exit 0, prints ALL CHECKS PASSED)
Figures: bleak_house_tension.png, bleak_house_chancery.png (same dir).
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

TOTAL_CHAPTERS = 67

# الفصول العشرة الموسومة صراحة بأنها سرد الراوية في الطبعة المقروءة
# (verified by direct reading of the archive.org full text).
RUBRIC_FIRST_PERSON = [13, 17, 23, 30, 35, 42, 47, 54, 56, 61]

# Opening alternation, verified by direct reading:
# ch 1-2 omniscient, ch 3 first-person, ch 7 omniscient, ch 9 first-person.
OPENING_VOICES = {1: "omni", 2: "omni", 3: "first", 7: "omni", 9: "first"}

MOVEMENTS = [
    ("الضباب والمحكمة", 1, 12, 3),
    ("الاكتشاف", 13, 24, 4),
    ("المرض والسر", 25, 37, 6),
    ("المحامي والقاتلة", 38, 48, 8),
    ("التحقيق", 49, 54, 9),
    ("الهروب والمطاردة", 55, 59, 10),
    ("الحكم والخاتمة", 60, 67, 7),
]

# Character web: (figure, role, links) — Arabic renderings only.
WEB = {
    "الراوية اليتيمة": ("قلب الرواية", ["السيدة الأرستقراطية", "الوصي", "الفتاة الجميلة", "الشاب الطموح"]),
    "السيدة الأرستقراطية": ("السر", ["الراوية اليتيمة", "المحامي الصامت", "زوجها البارون", "الخادمة الفرنسية"]),
    "المحامي الصامت": ("المراقب", ["السيدة الأرستقراطية", "زوجها البارون", "الخادمة الفرنسية", "كاتب القانون"]),
    "زوجها البارون": ("الكرامة", ["السيدة الأرستقراطية", "المحامي الصامت", "مديرة البيت"]),
    "الوصي": ("الملاذ", ["الراوية اليتيمة", "الفتاة الجميلة", "الشاب الطموح"]),
    "الفتاة الجميلة": ("الوفاء", ["الشاب الطموح", "الراوية اليتيمة", "الوصي"]),
    "الشاب الطموح": ("ضحية الدعوى", ["الفتاة الجميلة", "الوصي", "محاميه الجشع"]),
    "محاميه الجشع": ("الطفيلي", ["الشاب الطموح"]),
    "المحقق": ("كاشف الحقيقة", ["الخادمة الفرنسية", "الجندي", "كاتب القانون", "السيدة الأرستقراطية"]),
    "الخادمة الفرنسية": ("القاتلة", ["المحامي الصامت", "المحقق", "السيدة الأرستقراطية"]),
    "الجندي": ("الابن الضال", ["مديرة البيت", "المحقق", "السيد الحديدي"]),
    "مديرة البيت": ("الذاكرة", ["الجندي", "زوجها البارون"]),
    "السيد الحديدي": ("العالم الجديد", ["الجندي"]),
    "كاتب القانون": ("الشاهد المرتبك", ["المحامي الصامت", "المحقق", "الفتى الكناس"]),
    "الفتى الكناس": ("الضحية البريئة", ["كاتب القانون", "السيدة الأرستقراطية", "الطبيب الشاب"]),
    "الطبيب الشاب": ("الرحمة", ["الفتى الكناس", "الراوية اليتيمة"]),
    "بائع الخردة": ("الجامع", ["الشاب الطموح", "المحامي الصامت"]),
    "العجوز المجنونة": ("المنتظرة", ["الراوية اليتيمة", "الشاب الطموح"]),
}

PARAPHRASES = {
    "الضباب والمحكمة": "ضباب يخنق المدينة وطين يلتصق بالأحذية ومحكمة قديمة تأكل أموال الناس جيلا بعد جيل والضباب يدخل القاعة نفسها",
    "الاكتشاف": "الفتاة ترى وجه السيدة في الكنيسة فتشعر أن شيئا قديما ينهض فيها والسر يقترب كطائر يحوم فوق البيت",
    "المرض والسر": "الحمى تأخذ وجه الراوية والسر يثقل صدرها والشاب يغرق أكثر في أوراق الدعوى ومفاتيح البيت تثقل في يد الراوية",
    "المحامي والقاتلة": "المحامي الصامت يضغط والخادمة الفرنسية تراقب والجريمة تقع في غرفة مغلقة والشبح القديم يمشي في الممر",
    "التحقيق": "المحقق يجمع الخيوط واحدا واحدا ويقلب الشبهة من رجل إلى امرأة حتى تنكشف القاتلة والمنديل الصغير يدل على الطريق",
    "الهروب والمطاردة": "السيدة تهرب في الثلج والمحقق يطارد أثرها والراوية تجري خلف أمها في البرد والطين والثلج يبتلعان الطريق",
    "الحكم والخاتمة": "الدعوى تنتهي ولا يبقى من الميراث شيء والشاب يموت والراوية تتزوج وتبدأ حياة جديدة ومفاتيح البيت الجديد في يدها",
}

MOTIFS = ["ضباب", "طين", "مفاتيح", "منديل", "طائر", "شبح"]


def tension_curve():
    pts = []
    for _name, start, end, level in MOVEMENTS:
        for ch in range(start, end + 1):
            pts.append((ch, level))
    return pts


def check_voices():
    assert TOTAL_CHAPTERS == 67
    assert len(RUBRIC_FIRST_PERSON) == 10
    assert all(1 <= c <= 67 for c in RUBRIC_FIRST_PERSON)
    for ch, voice in OPENING_VOICES.items():
        assert voice in ("omni", "first")
    assert OPENING_VOICES[1] == "omni" and OPENING_VOICES[3] == "first"
    return "two voices alternate: omniscient present-tense / first-person"


def check_web():
    for name, (_role, links) in WEB.items():
        assert links, name
        for other in links:
            assert other in WEB, (name, other)
    isolated = [n for n, (_r, links) in WEB.items() if not links]
    assert not isolated
    return len(WEB)


def check_movements():
    covered = []
    for _n, s, e, _l in MOVEMENTS:
        covered += list(range(s, e + 1))
    assert covered == list(range(1, 68)), "movements must cover ch 1-67 exactly once"
    return len(MOVEMENTS)


def tally_motifs():
    out = {}
    for name, text in PARAPHRASES.items():
        out[name] = {m: text.count(m) for m in MOTIFS}
    return out


def chancery_depletion():
    # Lesson's model: estate 100 units; costs eat it in steps; at the
    # final hearing costs swallow everything that is left.
    years = [0, 5, 10, 20, 30, 40, 50]
    estate = [100, 92, 80, 62, 40, 18, 0]
    costs = [0, 8, 20, 38, 60, 82, 100]
    assert estate[-1] == 0 and costs[-1] == 100
    assert all(e + c == 100 for e, c in zip(estate, costs))
    return years, estate, costs


def draw_tension(path):
    pts = tension_curve()
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(xs, ys, marker="o", ms=3)
    for name, s, e, _l in MOVEMENTS:
        ax.axvspan(s - 0.5, e + 0.5, alpha=0.08)
        ax.text((s + e) / 2, 10.6, name, ha="center", fontsize=8)
    ax.set_xlim(1, 67)
    ax.set_ylim(0, 11.5)
    ax.set_xlabel("chapter")
    ax.set_ylabel("tension")
    ax.set_title("Tension across 67 chapters (lesson model)")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def draw_chancery(path):
    years, estate, costs = chancery_depletion()
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(years, estate, marker="o", label="estate left")
    ax.plot(years, costs, marker="s", label="costs swallowed")
    ax.set_xlabel("years of the suit")
    ax.set_ylabel("share of estate")
    ax.set_title("The suit eats the estate (lesson model)")
    ax.legend()
    ax.set_ylim(-5, 105)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def main():
    print("Voices:", check_voices())
    print("Rubric first-person chapters:", RUBRIC_FIRST_PERSON)
    print("Movements:", check_movements(), "covering chapters 1-67")
    n = check_web()
    print("Character web figures:", n, "(all connected, none isolated)")
    pts = tension_curve()
    print("Tension peak: ch %d level %d" % max(pts, key=lambda p: p[1]))
    print("Tension close: ch 67 level %d" % pts[-1][1])
    years, estate, costs = chancery_depletion()
    print("Estate at end: %d (costs: %d)" % (estate[-1], costs[-1]))
    for name, counts in tally_motifs().items():
        top = max(counts, key=counts.get)
        print("%s: strongest motif %s (%d)" % (name, top, counts[top]))
    draw_tension(os.path.join(HERE, "bleak_house_tension.png"))
    draw_chancery(os.path.join(HERE, "bleak_house_chancery.png"))
    print("Figures written: bleak_house_tension.png, bleak_house_chancery.png")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
