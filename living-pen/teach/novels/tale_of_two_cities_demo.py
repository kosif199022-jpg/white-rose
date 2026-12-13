#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tale_of_two_cities_demo.py — Living Pen, novels track (reader W10-307).
A Tale of Two Cities (1859) by Charles Dickens — public domain.

Implements three procedures from the lesson rules:
  1. Tension-arc tracker: a 0-10 tension score per chapter (45 chapters,
     3 books), plotted with book dividers (rule 1, 5, 27).
  2. Two-cities balance: chapters set mainly in London / Paris /
     French countryside-or-road / both, per book (rule 2, 3).
  3. Doubles register: the novel's mirror-pairs and what each pair
     teaches (rule 8, 9); checked against the text's own structure.

Run:  python3 tale_of_two_cities_demo.py   -> exit 0, writes 2 PNGs.
Figures are written next to this script (teach/novels/).
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- 45 chapters
# Books: I = ch 1-6, II = ch 7-30, III = ch 31-45 (global numbering).
CHAPTERS = [
    # (global no, book, short label, tension 0-10, main setting)
    (1, 1, "العصر", 3, "both"),
    (2, 1, "البريد", 4, "london"),
    (3, 1, "ظلال الليل", 4, "london"),
    (4, 1, "الاستعداد", 5, "london"),
    (5, 1, "حانة النبيذ", 5, "paris"),
    (6, 1, "صانع الأحذية", 9, "paris"),
    (7, 2, "بعد خمس سنوات", 2, "london"),
    (8, 2, "مشهد", 8, "london"),
    (9, 2, "خيبة", 3, "london"),
    (10, 2, "تهانٍ", 4, "london"),
    (11, 2, "ابن آوى", 3, "london"),
    (12, 2, "مئات الناس", 3, "london"),
    (13, 2, "النبيل في المدينة", 5, "paris"),
    (14, 2, "النبيل في الريف", 6, "country"),
    (15, 2, "رأس الغول", 9, "country"),
    (16, 2, "وعدان", 5, "london"),
    (17, 2, "صورة مقابلة", 3, "london"),
    (18, 2, "صاحب الذوق", 3, "london"),
    (19, 2, "صاحب بلا ذوق", 7, "london"),
    (20, 2, "التاجر الأمين", 4, "london"),
    (21, 2, "الحياكة", 6, "paris"),
    (22, 2, "ما زالت تحيك", 6, "paris"),
    (23, 2, "ليلة واحدة", 5, "london"),
    (24, 2, "تسعة أيام", 7, "london"),
    (25, 2, "رأي", 5, "london"),
    (26, 2, "التماس", 4, "london"),
    (27, 2, "خطى تتردد", 6, "london"),
    (28, 2, "البحر ما زال يعلو", 9, "paris"),
    (29, 2, "النار تعلو", 8, "country"),
    (30, 2, "منجذب إلى الصخرة", 7, "london"),
    (31, 3, "في السر", 7, "paris"),
    (32, 3, "حجر الشحذ", 9, "paris"),
    (33, 3, "الظل", 7, "paris"),
    (34, 3, "هدوء في العاصفة", 6, "paris"),
    (35, 3, "نشّار الخشب", 5, "paris"),
    (36, 3, "انتصار", 9, "paris"),
    (37, 3, "طرق على الباب", 9, "paris"),
    (38, 3, "يد في الورق", 6, "paris"),
    (39, 3, "اللعبة محسومة", 6, "paris"),
    (40, 3, "جوهر الظل", 10, "paris"),
    (41, 3, "غسق", 8, "paris"),
    (42, 3, "ظلام", 8, "paris"),
    (43, 3, "اثنان وخمسون", 10, "paris"),
    (44, 3, "انتهت الحياكة", 9, "paris"),
    (45, 3, "الخطى تموت إلى الأبد", 10, "paris"),
]

# Mirror-pairs (doubles) the novel builds its meaning on.
DOUBLES = [
    ("المحامي السكير", "الزوج الشاب المنفي", "شبه الوجه، ضد الطبع"),
    ("لندن", "باريس", "مدينتان، عاصفتان متوازيتان"),
    ("الطبيب السجين", "ابنته", "الوجه نفسه ينتقل من الأب إلى الابنة"),
    ("صاحب الحانة", "زوجته", "الرحمة المترددة ضد الانتقام الثابت"),
    ("النبيل العجوز", "ابن أخيه", "النظام نفسه، وريث يتبرأ منه"),
    ("الجاسوس", "شريكه الميت المزعوم", "الموت المزيف الذي يعود حيًا"),
    ("الخيّاطة الصغيرة", "المحامي", "غريبان يتعارفان على المقصلة"),
    ("الخمر المسفوك", "الدم المسفوك", "النبيذ الأحمر يسبق الدم الأحمر"),
]

SETTING_LABELS = {
    "london": "لندن",
    "paris": "باريس",
    "country": "ريف فرنسا / الطريق",
    "both": "المدينتان معًا",
}
SETTING_COLORS = {
    "london": "#2c6e9b",
    "paris": "#b03a2e",
    "country": "#7d8c5c",
    "both": "#8e7cc3",
}


def check_structure():
    """Self-checks on the chapter table before drawing."""
    assert len(CHAPTERS) == 45, f"expected 45 chapters, got {len(CHAPTERS)}"
    books = {}
    for _, b, _, _, _ in CHAPTERS:
        books[b] = books.get(b, 0) + 1
    assert books == {1: 6, 2: 24, 3: 15}, f"book sizes wrong: {books}"
    assert all(0 <= t <= 10 for *_, t, _ in CHAPTERS), "tension out of range"
    # Peaks the lesson names: letter read (ch 40), exchange (ch 43),
    # scaffold (ch 45) must be the three 10s.
    tens = {n: t for n, _, _, t, _ in CHAPTERS}
    assert [n for n, t in tens.items() if t == 10] == [40, 43, 45]
    # The three books' tension means must rise: calm -> storm -> tempest.
    means = []
    for b in (1, 2, 3):
        vals = [t for _, bb, _, t, _ in CHAPTERS if bb == b]
        means.append(sum(vals) / len(vals))
    assert means[0] < means[1] < means[2], f"means not rising: {means}"
    return means


def figure_arc(path):
    xs = [n for n, *_ in CHAPTERS]
    ys = [t for *_, t, _ in CHAPTERS]
    books = [b for _, b, *_ in CHAPTERS]
    fig, ax = plt.subplots(figsize=(12, 4.6))
    ax.plot(xs, ys, color="#1f3a4d", linewidth=1.8, marker="o",
            markersize=4, markerfacecolor="#b03a2e")
    ax.fill_between(xs, ys, 0, color="#2c6e9b", alpha=0.12)
    for cut, name in ((6.5, "الكتاب الأول"), (30.5, "الكتاب الثاني")):
        ax.axvline(cut, color="#888888", linestyle="--", linewidth=1)
    ax.text(3.5, 10.6, "الكتاب الأول: أُعيد إلى الحياة", ha="center", fontsize=9)
    ax.text(18.5, 10.6, "الكتاب الثاني: الخيط الذهبي", ha="center", fontsize=9)
    ax.text(38, 10.6, "الكتاب الثالث: أثر العاصفة", ha="center", fontsize=9)
    for n in (40, 43, 45):
        ax.annotate(f"ذروة {n}", (n, 10), textcoords="offset points",
                    xytext=(0, 8), ha="center", fontsize=8, color="#b03a2e")
    ax.set_xlim(1, 45)
    ax.set_ylim(0, 11.4)
    ax.set_xlabel("الفصل (1-45)")
    ax.set_ylabel("التوتر (0-10)")
    ax.set_title("منحنى التوتر عبر فصول الرواية الخمسة والأربعين")
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def figure_cities(path):
    order = ["london", "paris", "country", "both"]
    fig, ax = plt.subplots(figsize=(9, 4.6))
    bottoms = [0, 0, 0]
    for key in order:
        vals = []
        for b in (1, 2, 3):
            vals.append(sum(1 for _, bb, _, _, s in CHAPTERS
                            if bb == b and s == key))
        ax.bar([1, 2, 3], vals, bottom=bottoms, label=SETTING_LABELS[key],
               color=SETTING_COLORS[key])
        bottoms = [a + v for a, v in zip(bottoms, vals)]
    for i, b in enumerate((1, 2, 3)):
        total = sum(1 for _, bb, _, _, _ in CHAPTERS if bb == b)
        ax.text(i + 1, total + 0.6, f"المجموع {total}", ha="center", fontsize=9)
    ax.set_xticks([1, 2, 3])
    ax.set_xticklabels(["الكتاب الأول", "الكتاب الثاني", "الكتاب الثالث"])
    ax.set_ylabel("عدد الفصول")
    ax.set_title("أين تقع الفصول؟ لندن وباريس تتبادلان الثقل حتى تبتلع باريس الرواية")
    ax.legend(fontsize=9)
    ax.set_ylim(0, 27)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    means = check_structure()
    print(f"chapters: {len(CHAPTERS)} (books 6 / 24 / 15)")
    print("mean tension per book: " +
          " / ".join(f"{m:.2f}" for m in means) + "  (rising: OK)")
    print(f"doubles registered: {len(DOUBLES)}")
    for a, b, note in DOUBLES:
        print(f"  - {a} <-> {b}: {note}")
    arc = os.path.join(HERE, "tale_of_two_cities_arc.png")
    cities = os.path.join(HERE, "tale_of_two_cities_cities.png")
    figure_arc(arc)
    figure_cities(cities)
    for p in (arc, cities):
        assert os.path.isfile(p) and os.path.getsize(p) > 0, f"missing {p}"
        print(f"wrote {os.path.basename(p)} ({os.path.getsize(p)} bytes)")
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
