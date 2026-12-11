#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Difficult Conversations (Stone, Patton & Heen) — executable demo.
Builds 5 conversation-model diagrams as PNG figures in teach/thinking/figures/.
Run: python3 difficult_conversations_stone.py  (exit 0 on success)
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)

try:
    import arabic_reshaper
    from bidi.algorithm import get_display

    def ar(s):
        return get_display(arabic_reshaper.reshape(s))
except Exception:  # pragma: no cover - fallback if libs missing
    def ar(s):
        return s

plt.rcParams["font.family"] = "Noto Sans Arabic"
plt.rcParams["font.size"] = 13

BG = "#fdf8f0"
INK = "#3b2f2f"
RED = "#8e2f32"
TEAL = "#2f6f6a"
GOLD = "#b98a2f"
BLUE = "#33566e"


def new_fig(title, w=10, h=7):
    fig, ax = plt.subplots(figsize=(w, h))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_title(ar(title), fontsize=18, color=INK, pad=18, fontweight="bold")
    return fig, ax


def box(ax, x, y, w, h, text, fc, tc="white", fs=13):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.12,rounding_size=0.25",
                                 facecolor=fc, edgecolor="none"))
    ax.text(x + w / 2, y + h / 2, ar(text), ha="center", va="center",
            color=tc, fontsize=fs, fontweight="bold")


def arrow(ax, x1, y1, x2, y2, color=INK, style="-|>", lw=2.0):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style,
                                 mutation_scale=18, color=color, lw=lw))


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150, facecolor=BG)
    plt.close(fig)
    print("wrote", path, os.path.getsize(path), "bytes")
    return path


# ---- Figure 1: the three conversations -------------------------------------
fig, ax = new_fig("المحادثات الثلاث: كل محادثة صعبة تجري فيها ثلاث محادثات")
for cx, cy, col, t1, t2 in [
        (2.2, 3.6, RED, "ما الذي حدث؟", "الحقيقة، النية، اللوم"),
        (5.0, 3.6, TEAL, "المشاعر", "ماذا أشعر؟ وماذا يشعر؟"),
        (7.8, 3.6, GOLD, "الهوية", "ماذا يعني هذا عني؟")]:
    ax.add_patch(Circle((cx, cy), 1.35, facecolor=col, edgecolor="white", lw=3))
    ax.text(cx, cy + 0.35, ar(t1), ha="center", va="center", color="white",
            fontsize=15, fontweight="bold")
    ax.text(cx, cy - 0.45, ar(t2), ha="center", va="center", color="white", fontsize=11)
ax.text(5.0, 1.6, ar("الكلام المنطوق سطحٌ فقط: الفعل الحقيقي في ما لا يُقال"),
        ha="center", fontsize=13, color=INK)
ax.text(5.0, 1.0, ar("أدر المحادثات الثلاث معًا، لا واحدة تلو الأخرى"),
        ha="center", fontsize=13, color=INK)
save(fig, "difficult_conversations_fig1_three_conversations.png")

# ---- Figure 2: story pipeline ----------------------------------------------
fig, ax = new_fig("كيف تُبنى القصة: معلومات ثم تفسير ثم استنتاجات")
steps = [("معلومات", "ما نلاحظه: وكل شخص يلاحظ شيئًا مختلفًا", BLUE),
         ("تفسير", "خبرة سابقة، قواعد ضمنية", TEAL),
         ("استنتاجات", "ما نخلص إليه: وغالبًا ما يعكس مصلحتنا", RED)]
x = 0.7
for title, sub, col in steps:
    box(ax, x, 3.4, 2.7, 1.6, title, col, fs=16)
    ax.text(x + 1.35, 2.9, ar(sub), ha="center", va="top", fontsize=11, color=INK)
    if x < 7:
        arrow(ax, x + 2.7, 4.2, x + 3.15, 4.2)
    x += 3.15
ax.text(5.0, 1.9, ar("الخلاف نادرًا ما يكون حول الحقائق: بل حول التفسيرات والقيم"),
        ha="center", fontsize=13, color=INK)
ax.text(5.0, 1.3, ar("العلاج: فضول بدل يقين: اسأل: ما المعلومة التي لديه وليست لدي؟"),
        ha="center", fontsize=13, color=INK)
save(fig, "difficult_conversations_fig2_story_pipeline.png")

# ---- Figure 3: intent vs impact --------------------------------------------
fig, ax = new_fig("افصل الأثر عن النية: خطأان متقابلان")
box(ax, 0.6, 4.6, 4.0, 1.2, "الأثر عليّ: أعرفه أنا", RED, fs=15)
box(ax, 5.4, 4.6, 4.0, 1.2, "نية الآخر: لا أعرفها", BLUE, fs=15)
ax.text(5.0, 4.25, ar("الخطأ الأول: أستنتج النية من الأثر"),
        ha="center", fontsize=12.5, color=INK)
ax.text(5.0, 3.8, ar("تأذيتُ إذن قصد إيذائي"),
        ha="center", fontsize=12.5, color=INK)
ax.text(5.0, 3.3, ar("الخطأ الثاني: نيتي حسنة إذن لا يحق لك أن تتأذى"),
        ha="center", fontsize=12.5, color=INK)
box(ax, 1.2, 1.4, 7.6, 1.2, "الصواب: شارك الأثر، واسأل عن النية كفرضية", TEAL, fs=15)
arrow(ax, 1.2, 4.6, 1.2, 2.7, color=RED)
arrow(ax, 8.8, 4.6, 8.8, 2.7, color=BLUE)
save(fig, "difficult_conversations_fig3_intent_impact.png")

# ---- Figure 4: contribution system ------------------------------------------
fig, ax = new_fig("نظام المساهمة: اللوم يحكم وينظر للخلف، والمساهمة تفهم وتنظر للأمام")
box(ax, 0.6, 4.8, 4.0, 1.3, "مساهمتي أنا", TEAL, fs=15)
box(ax, 5.4, 4.8, 4.0, 1.3, "مساهمة الآخر", BLUE, fs=15)
box(ax, 2.6, 2.2, 4.8, 1.3, "النتيجة المشتركة", GOLD, fs=15)
arrow(ax, 2.6, 4.8, 4.2, 3.6, color=TEAL)
arrow(ax, 7.4, 4.8, 5.8, 3.6, color=BLUE)
arrow(ax, 5.0, 2.2, 5.0, 1.9, color=INK)
ax.text(5.0, 1.4, ar("أربعة مساهمات خفية: التجنّب، البُعد، التقاطعات، الأدوار"),
        ha="center", fontsize=13, color=INK)
ax.text(5.0, 0.8, ar("ابدأ بمساهمتك أولًا: تمنع الآخر من استخدامها درعًا"),
        ha="center", fontsize=13, color=INK)
save(fig, "difficult_conversations_fig4_contribution_system.png")

# ---- Figure 5: learning conversation flow -----------------------------------
fig, ax = new_fig("المحادثة التعلّمية: من القصة الثالثة إلى حل المشكلة معًا")
flow = [("القصة الثالثة", "صِف الفرق بين القصتين بلا حكم", RED),
        ("استمع", "اسأل، وصفِّ، وأقرّ", TEAL),
        ("عبّر", "قل جوهر الأمر عن نفسك", BLUE),
        ("حلّ المشكلة معًا", "خيارات ومعايير عادلة", GOLD)]
x = 0.5
for title, sub, col in flow:
    box(ax, x, 3.6, 2.1, 1.5, title, col, fs=14)
    ax.text(x + 1.05, 3.1, ar(sub), ha="center", va="top", fontsize=10.5, color=INK)
    if x < 7:
        arrow(ax, x + 2.1, 4.35, x + 2.4, 4.35)
    x += 2.4
ax.text(5.0, 2.2, ar("الأغراض الثلاثة الصالحة: تعلّم قصته، عبّر عن قصتك، حلّا المشكلة معًا"),
        ha="center", fontsize=13, color=INK)
ax.text(5.0, 1.6, ar("إذا تعثّرت: أعد الصياغة، أو استمع، أو سمِّ الديناميكية"),
        ha="center", fontsize=13, color=INK)
save(fig, "difficult_conversations_fig5_learning_conversation.png")

print("OK: 5 figures written to", OUT)
