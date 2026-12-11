# -*- coding: utf-8 -*-
"""
Directing Actors : Weston: executable demo for the Living Pen lesson.

Builds 5 figures (Arabic labels, Noto Sans Arabic) illustrating the book's
core procedures: result vs playable direction, the action-verb table,
spine -> objective -> verbs, scene beats, and the rehearsal pipeline.

Run:  python3 directing_actors_weston.py   (exit 0, writes 5 PNGs next to itself)
"""
import os
import warnings
import matplotlib
# Cosmetic only: matplotlib probes Latin glyphs when measuring reshaped
# Arabic text; the figures render correctly (verified visually).
warnings.filterwarnings("ignore", message="Glyph .* missing from current font")
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = "Noto Sans Arabic"
plt.rcParams["font.size"] = 13

INK = "#2b2118"
RED = "#8e2f32"      # burgundy (result direction / danger)
GREEN = "#2e6b4f"    # playable direction / go
GOLD = "#b98a2f"
CREAM = "#f7f1e5"
PALE_RED = "#f3ddd8"
PALE_GREEN = "#dcead f".replace(" ", "")
PALE_GOLD = "#f2e7c9"
GREY = "#6b6259"


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"wrote {name}  {os.path.getsize(path)} bytes")
    return path


def box(ax, x, y, w, h, text, fc, ec, fs=13, weight="normal", tc=INK):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.03",
                                facecolor=fc, edgecolor=ec, linewidth=1.6))
    ax.text(x + w / 2, y + h / 2, ar(text), ha="center", va="center",
            fontsize=fs, color=tc, weight=weight)


def arrow(ax, x1, y1, x2, y2, color=INK):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                 mutation_scale=18, linewidth=1.8, color=color))


# ---------------------------------------------------------------- fig 1
# Result direction vs playable direction: two columns, same scene.
def fig1():
    fig, ax = plt.subplots(figsize=(11, 6.2))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
    ax.text(5, 5.7, ar("التوجيه بالنتيجة مقابل التوجيه القابل للعب"), ha="center",
            fontsize=19, weight="bold", color=INK)
    ax.text(5, 5.25, ar("نفس المشهد، طريقتان مختلفتان تمامًا في الكلام مع الممثل"),
            ha="center", fontsize=12.5, color=GREY)
    # left: result direction (red)
    box(ax, 0.3, 0.7, 4.5, 4.1, "", PALE_RED, RED)
    ax.text(2.55, 4.45, ar("توجيه النتيجة : ماذا ترى؟"), ha="center", fontsize=14.5,
            weight="bold", color=RED)
    for i, t in enumerate(["«كن أكثر غرابة»", "«خفّف قليلًا»", "«قلها بغضب»",
                           "«أريد لمسة عدائية»", "«إنه شخص شرير»"]):
        ax.text(2.55, 3.85 - i * 0.55, ar(t), ha="center", fontsize=13, color=INK)
    ax.text(2.55, 0.95, ar("النتيجة: الممثل يراقب نفسه ويخمّن"),
            ha="center", fontsize=12, color=RED, weight="bold")
    # right: playable direction (green)
    box(ax, 5.2, 0.7, 4.5, 4.1, "", PALE_GREEN, GREEN)
    ax.text(7.45, 4.45, ar("التوجيه القابل للعب : ماذا يفعل؟"), ha="center", fontsize=14.5,
            weight="bold", color=GREEN)
    for i, t in enumerate(["فعل: «استفزّه»", "حقيقة: «لم تنم منذ ثلاثة أيام»",
                           "صورة: «رائحة الخبز في بيت جدتك»",
                           "حدث: «اجعليه يعتذر»",
                           "مهمة جسدية: «ابحث عن الوجبة في الثلاجة»"]):
        ax.text(7.45, 3.85 - i * 0.55, ar(t), ha="center", fontsize=12.5, color=INK)
    ax.text(7.45, 0.95, ar("النتيجة: الممثل يعيش اللحظة وينصت"),
            ha="center", fontsize=12, color=GREEN, weight="bold")
    return save(fig, "directing_actors_weston_fig1.png")


# ---------------------------------------------------------------- fig 2
# Action-verb table: four families with anchoring subtexts (Arabic).
def fig2():
    rows = [
        ("هجوم", ["اتّهم", "عاقب", "هدّد", "وبّخ"], "«أنت كذبت عليّ»"),
        ("إغراء", ["أغرى", "غازل", "دلّل", "أقنع"], "«تعال اجلس بجانبي»"),
        ("تهدئة", ["هدّأ", "واسى", "شجّع", "احتضن"], "«لا شيء يدعو للقلق»"),
        ("استكشاف", ["استجوب", "فتّش", "تحدّى", "استدرج"], "«أرى ما وراء لعبتك»"),
    ]
    fig, ax = plt.subplots(figsize=(11, 6.4))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6.4); ax.axis("off")
    ax.text(5, 6.05, ar("جدول الأفعال : أربع عائلات وكل فعل له نص فرعي مرساة"),
            ha="center", fontsize=18, weight="bold", color=INK)
    ax.text(5, 5.55, ar("الفعل متعدٍّ: يفعله الممثل بشخص آخر، وله مكوّن عاطفي وجسدي معًا"),
            ha="center", fontsize=12.5, color=GREY)
    colors = [RED, GOLD, GREEN, "#3a6b8e"]
    y = 4.9
    for (fam, verbs, sub), c in zip(rows, colors):
        box(ax, 0.3, y - 0.75, 1.9, 0.85, fam, c, c, fs=14, weight="bold", tc="white")
        for j, v in enumerate(verbs):
            box(ax, 2.5 + j * 1.35, y - 0.75, 1.25, 0.85, v, "white", c, fs=12.5)
        ax.text(8.85, y - 0.32, ar(sub), ha="center", va="center", fontsize=11, color=GREY)
        y -= 1.1
    ax.text(5, 0.25, ar("قاعدة ويستون: تجنّب «يقنع» : فاتر؛ وابدأ دائمًا من القائمة القصيرة"),
            ha="center", fontsize=12.5, color=RED, weight="bold")
    return save(fig, "directing_actors_weston_fig2.png")


# ---------------------------------------------------------------- fig 3
# Spine -> scene objective -> action verbs (hierarchy).
def fig3():
    fig, ax = plt.subplots(figsize=(10, 6.4))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6.4); ax.axis("off")
    ax.text(5, 6.05, ar("من العمود إلى الفعل: هرم الاختيار الواحد"), ha="center",
            fontsize=18, weight="bold", color=INK)
    box(ax, 1.6, 4.9, 6.8, 0.85, "العمود: ما يريده طوال الفيلم : «أن يُرضي أباه»",
        PALE_GOLD, GOLD, fs=13.5, weight="bold")
    arrow(ax, 5, 4.9, 5, 4.45)
    box(ax, 1.6, 3.55, 6.8, 0.85, "هدف المشهد: واحد لكل شخصية : «أريدها أن تضحك»",
        CREAM, INK, fs=13.5, weight="bold")
    arrow(ax, 4.0, 3.55, 3.2, 3.05)
    arrow(ax, 5.0, 3.55, 5.0, 3.05)
    arrow(ax, 6.0, 3.55, 6.8, 3.05)
    for x, v in [(1.2, "يغازل"), (3.6, "يتوسل"), (6.0, "يتهم")]:
        box(ax, x, 2.2, 1.9, 0.8, f"فعل: {v}", PALE_GREEN, GREEN, fs=13.5)
    ax.text(5, 1.75, ar("الفعل يتغير مع النبضة؛ الهدف ثابت في المشهد؛ العمود ثابت في الفيلم"),
            ha="center", fontsize=12.5, color=GREY)
    box(ax, 0.5, 0.35, 9.0, 0.95, "", "white", RED)
    ax.text(5, 0.82, ar("اختبار: هل يستطيع الممثل أن يلعب الهدف بجسده؟ إن لم يستطع، فالهدف «ناعم» : بدّله"),
            ha="center", fontsize=12.5, color=RED)
    return save(fig, "directing_actors_weston_fig3.png")


# ---------------------------------------------------------------- fig 4
# Scene beats: three major beats on a timeline with the central event.
def fig4():
    fig, ax = plt.subplots(figsize=(11, 5.6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 5.6); ax.axis("off")
    ax.text(5, 5.25, ar("نبضات المشهد : ثلاث نبضات كبرى وحدث مركزي واحد"),
            ha="center", fontsize=18, weight="bold", color=INK)
    ax.plot([0.6, 9.4], [3.1, 3.1], color=INK, linewidth=2.5, solid_capstyle="round")
    beats = [
        (1.6, "النبضة الأولى", "مبارزة ذكاء", "تعرّف وتبادل اتهامات", GOLD),
        (5.0, "النبضة الثانية", "الحدث المركزي", "اكتشاف: تهديد بالهجر", RED),
        (8.4, "النبضة الثالثة", "رد الفعل", "مبارزة من جديد : برهان أعلى", GREEN),
    ]
    for x, title, sub, desc, c in beats:
        ax.plot([x], [3.1], marker="o", markersize=16, color=c, markeredgecolor="white",
                markeredgewidth=2, zorder=5)
        ax.text(x, 4.35, ar(title), ha="center", fontsize=14, weight="bold", color=c)
        ax.text(x, 3.85, ar(sub), ha="center", fontsize=13, color=INK, weight="bold")
        ax.text(x, 2.45, ar(desc), ha="center", fontsize=12, color=GREY)
    ax.text(5, 1.55, ar("النبضة تُحدَّد بتغيّر الموضوع : لا بتغيّر المزاج"),
            ha="center", fontsize=12.5, color=INK)
    ax.text(5, 1.0, ar("الحدث المنزلي: تبديل ورديات في مطعم، الحدث العاطفي: تهديد بالهجر"),
            ha="center", fontsize=12.5, color=GREY)
    ax.text(5, 0.45, ar("كل نبضة تُختم بحركة أو بتغيير فعل : هكذا يتبع الجمهور القصة"),
            ha="center", fontsize=12.5, color=INK)
    return save(fig, "directing_actors_weston_fig4.png")


# ---------------------------------------------------------------- fig 5
# Pipeline: script analysis -> casting -> rehearsal -> shooting.
def fig5():
    fig, ax = plt.subplots(figsize=(11, 5.8))
    ax.set_xlim(0, 10); ax.set_ylim(0, 5.8); ax.axis("off")
    ax.text(5, 5.45, ar("خط سير العمل : من تحليل النص إلى التصوير"), ha="center",
            fontsize=18, weight="bold", color=INK)
    steps = [
        ("تحليل النص", "حقائق وصور\nأسئلة وثلاثة ممكنة", GOLD),
        ("اختيار الممثلين", "التجربة ليست أداءً\nابحث عن المنصت", "#3a6b8e"),
        ("البروفة", "ليست أداءً\nنبضة نبضة وطبقات", GREEN),
        ("التصوير", "لغة الإذن\nقف بجانب الكاميرا", RED),
    ]
    x = 0.35
    for i, (t, d, c) in enumerate(steps):
        box(ax, x, 3.1, 2.15, 1.55, "", "white", c, fs=13)
        ax.text(x + 1.075, 4.35, ar(t), ha="center", fontsize=14, weight="bold", color=c)
        for j, line in enumerate(d.split("\n")):
            ax.text(x + 1.075, 3.85 - j * 0.4, ar(line), ha="center", fontsize=11.5, color=INK)
        if i < 3:
            arrow(ax, x + 2.2, 3.85, x + 2.45, 3.85, color=INK)
        x += 2.45
    ax.text(5, 2.45, ar("القاعدة الذهبية في كل مرحلة: «لنجرّبها» : لا «هذا صحيح» ولا «هذا خطأ»"),
            ha="center", fontsize=13, color=INK, weight="bold")
    ax.text(5, 1.85, ar("البروفة تسوء قبل أن تتحسن؛ والتصوير امتداد للبروفة لا نهايتها"),
            ha="center", fontsize=12.5, color=GREY)
    box(ax, 1.2, 0.4, 7.6, 0.9, "", PALE_GOLD, GOLD)
    ax.text(5, 0.85, ar("حضّر بإفراط : ثم اترك كل شيء والعب اللحظة"), ha="center",
            fontsize=13.5, color=INK, weight="bold")
    return save(fig, "directing_actors_weston_fig5.png")


if __name__ == "__main__":
    for fn in (fig1, fig2, fig3, fig4, fig5):
        fn()
    print("OK: 5 figures written next to", os.path.basename(__file__))
