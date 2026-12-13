#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Demo for the Moonwalking with Einstein (Foer) lesson — W10-167.

Illustrates, with executable matplotlib figures, the memory ideas taught
from the Bookey chapter-by-chapter summary (Scribd doc 1011537432):
the forgetting curve, chunking, the memory palace, the OK plateau vs
deliberate practice, and Foer's 2005 -> 2006 journey.

Numbers that come from the summary itself (40 days lost per year,
magical number seven, 1 minute 40 seconds for speed cards, 22,514 digits
of pi recited by Tammet) are used as-is. Every other number in the
figures is an ILLUSTRATIVE model value, labelled as such in the figures
and in the lesson's Honesty Note — not a measurement from the source.
"""
import os
import sys
import warnings

# Matplotlib measures every text with a Latin probe string ("lp") to get
# line metrics; Noto Sans Arabic has no Latin glyphs, so that probe warns
# once per text. The warning is harmless (Arabic and digits render fine)
# and is silenced here so the demo output stays clean.
warnings.filterwarnings("ignore", message="Glyph .* missing from current font")

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, Rectangle

import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))

REG = "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"
BOLD = "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"
for _f in (REG, BOLD):
    font_manager.fontManager.addfont(_f)
plt.rcParams["font.family"] = "Noto Sans Arabic"
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


FIGS = [
    "moonwalking_with_einstein_foer_fig1.png",
    "moonwalking_with_einstein_foer_fig2.png",
    "moonwalking_with_einstein_foer_fig3.png",
    "moonwalking_with_einstein_foer_fig4.png",
    "moonwalking_with_einstein_foer_fig5.png",
]

CHECKS = []


def check(name, ok):
    CHECKS.append((name, bool(ok)))
    print("check: %s -> %s" % (name, "PASS" if ok else "FAIL"))


def fig1_forgetting_curve():
    """Ebbinghaus-style forgetting curve, with and without spaced review."""
    days = np.arange(0, 31)
    # Illustrative exponential decay: retention halves roughly every 2 days.
    alone = 100.0 * np.exp(-days / 3.0)
    # Spaced review on days 1, 3, 7, 15 lifts retention back up (illustrative).
    reviewed = alone.copy()
    for review_day, lift in ((1, 0.55), (3, 0.65), (7, 0.72), (15, 0.78)):
        reviewed[days >= review_day] = np.maximum(
            reviewed[days >= review_day],
            100.0 * lift * np.exp(-(days[days >= review_day] - review_day) / 6.0),
        )
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(days, alone, color="#b03a2e", linewidth=2.5,
            label=ar("بلا مراجعة: ينهار الاحتفاظ"))
    ax.plot(days, reviewed, color="#1e8449", linewidth=2.5,
            label=ar("مع مراجعة متباعدة: يرتفع الاحتفاظ"))
    for d in (1, 3, 7, 15):
        ax.axvline(d, color="#7f8c8d", linestyle=":", linewidth=1)
        ax.text(d + 0.3, 96, ar("مراجعة"), fontsize=9, color="#555555")
    ax.set_xlim(0, 30)
    ax.set_ylim(0, 105)
    ax.set_xlabel(ar("الأيام بعد التعلّم"))
    ax.set_ylabel(ar("نسبة الاحتفاظ ٪"))
    ax.set_title(ar("منحنى النسيان: المراجعة المتباعدة تنقذ الذاكرة"))
    ax.text(0.5, -0.20, ar("نموذج توضيحي لا قياس من المصدر، الفكرة من منحنى إبنهاوس في الملخّص"),
            transform=ax.transAxes, fontsize=10, color="#555555")
    ax.grid(alpha=0.3)
    ax.legend(loc="upper right", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, FIGS[0]), dpi=120)
    plt.close(fig)
    print("fig1: retention day0 = %.1f day30 alone = %.1f reviewed = %.1f"
          % (alone[0], alone[30], reviewed[30]))
    check("fig1 reviewed beats alone on day 30", reviewed[30] > alone[30])
    check("fig1 alone decays monotonically", bool(np.all(np.diff(alone) < 0)))


def fig2_chunking():
    """Chunking: grouping digits into meaningful units raises recall."""
    labels = [ar("أرقام مفردة"), ar("أزواج"), ar("ثلاثيات"),
              ar("مجموعات معنوية")]
    # Illustrative recall counts (the source gives only the idea + the
    # "magical number seven" limit for raw working memory).
    recalled = [7, 14, 21, 32]
    colors = ["#b03a2e", "#ca6f1e", "#2874a6", "#1e8449"]
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.bar(labels, recalled, color=colors, width=0.55)
    for b, v in zip(bars, recalled):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.8, str(v),
                ha="center", fontsize=13)
    ax.axhline(7, color="#b03a2e", linestyle="--", linewidth=1.5,
               label=ar("حد الذاكرة العاملة: سبعة عناصر"))
    ax.set_ylim(0, 38)
    ax.set_ylabel(ar("عدد الأرقام المسترجعة"))
    ax.set_title(ar("التكتل: المعنى يوسّع الذاكرة العاملة"))
    ax.text(0.5, -0.18, ar("أرقام توضيحية لا قياسات من المصدر، الرقم سبعة من الملخّص"),
            transform=ax.transAxes, fontsize=10, color="#555555")
    ax.grid(axis="y", alpha=0.3)
    ax.legend(loc="upper left", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, FIGS[1]), dpi=120)
    plt.close(fig)
    print("fig2: recalled raw = %d chunked-meaningful = %d" % (recalled[0], recalled[-1]))
    check("fig2 meaningful chunks beat raw digits", recalled[-1] > recalled[0])
    check("fig2 raw recall equals the magical number seven", recalled[0] == 7)


def fig3_memory_palace():
    """Schematic memory palace: a familiar house route with five loci."""
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    rooms = [
        (0.4, 3.3, 3.0, 2.2, ar("المدخل"), ar("١: مفتاح ضخم يضحك")),
        (3.7, 3.3, 3.0, 2.2, ar("المطبخ"), ar("٢: قنينة تغنّي")),
        (7.0, 3.3, 2.6, 2.2, ar("غرفة المعيشة"), ar("٣: أريكة تسبح")),
        (1.9, 0.6, 3.0, 2.2, ar("غرفة النوم"), ar("٤: وسادة تتكلم")),
        (5.4, 0.6, 3.0, 2.2, ar("الشرفة"), ar("٥: طائر يحمل رسالة")),
    ]
    centers = []
    for i, (x, y, w, h, room, item) in enumerate(rooms):
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08",
                             facecolor="#fdebd0" if i % 2 == 0 else "#d6eaf8",
                             edgecolor="#2c3e50", linewidth=1.5)
        ax.add_patch(box)
        ax.text(x + w / 2, y + h - 0.45, room, ha="center", va="center",
                fontsize=13, fontweight="bold")
        ax.text(x + w / 2, y + h / 2 - 0.35, item, ha="center", va="center",
                fontsize=11)
        centers.append((x + w / 2, y + h / 2))
    xs, ys = zip(*centers)
    ax.plot(xs, ys, color="#b03a2e", linewidth=2, linestyle="--",
            marker="o", markersize=7)
    ax.set_title(ar("قصر الذاكرة: خمس محطات في بيت مألوف"), fontsize=15, pad=12)
    ax.text(5, 0.12, ar("مخطط توضيحي، الصور الغريبة المضحكة تثبّت كل عنصر في محطته"),
            ha="center", fontsize=10, color="#555555")
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, FIGS[2]), dpi=120)
    plt.close(fig)
    print("fig3: loci = %d rooms drawn" % len(rooms))
    check("fig3 palace has five loci", len(rooms) == 5)


def fig4_ok_plateau():
    """OK plateau vs deliberate practice (illustrative learning curves)."""
    sessions = np.arange(0, 61)
    # Illustrative: autopilot practice flattens; deliberate practice keeps
    # climbing in steps after each feedback-driven adjustment.
    plateau = 100.0 * (1 - np.exp(-sessions / 12.0))
    plateau[sessions > 20] = plateau[20]
    deliberate = 100.0 * (1 - np.exp(-sessions / 18.0))
    deliberate = deliberate + 0.35 * sessions
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(sessions, plateau, color="#b03a2e", linewidth=2.5,
            label=ar("ممارسة آلية: هضبة «المقبول»"))
    ax.plot(sessions, deliberate, color="#1e8449", linewidth=2.5,
            label=ar("ممارسة متعمدة: تقدّم مستمر"))
    ax.axvline(20, color="#7f8c8d", linestyle=":", linewidth=1)
    ax.text(21, 108, ar("هنا تتوقف الممارسة الآلية"), fontsize=10, color="#555555")
    ax.set_xlim(0, 60)
    ax.set_ylim(0, 120)
    ax.set_xlabel(ar("جلسات التدريب"))
    ax.set_ylabel(ar("مستوى الأداء"))
    ax.set_title(ar("هضبة «المقبول» والممارسة المتعمدة"))
    ax.text(0.5, -0.18, ar("منحنيان توضيحيان لا قياسان من المصدر، الفكرة من إريكسون في الملخّص"),
            transform=ax.transAxes, fontsize=10, color="#555555")
    ax.grid(alpha=0.3)
    ax.legend(loc="upper left", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, FIGS[3]), dpi=120)
    plt.close(fig)
    print("fig4: plateau at session 60 = %.1f deliberate = %.1f"
          % (plateau[-1], deliberate[-1]))
    check("fig4 deliberate practice beats the plateau at session 60",
          deliberate[-1] > plateau[-1])
    check("fig4 plateau is flat after session 20",
          bool(np.all(np.diff(plateau[21:]) == 0)))


def fig5_foer_journey():
    """Foer's journey 2005 -> 2006, using only numbers from the summary."""
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.plot([0.7, 9.3], [3.0, 3.0], color="#2c3e50", linewidth=3,
            solid_capstyle="round")
    events = [
        (1.2, ar("٢٠٠٥"), ar("صحفي يزور البطولة"), ar("ليكتب مقالًا")),
        (3.9, ar("٢٠٠٥ و٢٠٠٦"), ar("تدريب مع إد كوك"), ar("قصر ذاكرة وتكتل")),
        (6.6, ar("٢٠٠٦"), ar("سرعة الورق"), ar("رزمة في دقيقة و٤٠ ثانية")),
        (8.8, ar("٢٠٠٦"), ar("بطل الذاكرة الأمريكي"), ar("من صحفي إلى بطل")),
    ]
    for x, year, head, sub in events:
        ax.plot([x], [3.0], marker="o", markersize=16, color="#b03a2e",
                markeredgecolor="white", markeredgewidth=2)
        ax.text(x, 4.6, year, ha="center", fontsize=14, fontweight="bold")
        ax.text(x, 3.9, head, ha="center", fontsize=12, fontweight="bold")
        ax.text(x, 1.9, sub, ha="center", fontsize=11, color="#555555")
        ax.plot([x, x], [3.2, 3.6], color="#b03a2e", linewidth=1.5)
    ax.set_title(ar("رحلة فور: من صحفي كثير النسيان إلى بطل الذاكرة"), fontsize=15, pad=12)
    ax.text(5, 0.4, ar("التواريخ والأرقام من الملخّص نفسه، لا أرقام توضيحية في هذا الشكل"),
            ha="center", fontsize=10, color="#555555")
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, FIGS[4]), dpi=120)
    plt.close(fig)
    print("fig5: events = %d speed-cards = 1 minute 40 seconds (from the summary)"
          % len(events))
    check("fig5 journey has four dated events", len(events) == 4)


def main():
    fig1_forgetting_curve()
    fig2_chunking()
    fig3_memory_palace()
    fig4_ok_plateau()
    fig5_foer_journey()
    for name in FIGS:
        path = os.path.join(HERE, name)
        size = os.path.getsize(path) if os.path.exists(path) else 0
        print("figure: %s %d bytes" % (name, size))
        check("figure %s exists and is non-empty" % name, size > 0)
    passed = sum(1 for _, ok in CHECKS if ok)
    print("ALL CHECKS PASSED (%d/%d)" % (passed, len(CHECKS)) if passed == len(CHECKS)
          else "SOME CHECKS FAILED (%d/%d)" % (passed, len(CHECKS)))
    print("ALL FIGURES GENERATED")
    return 0 if passed == len(CHECKS) else 1


if __name__ == "__main__":
    sys.exit(main())
