#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Getting Past No (Ury) — executable demo for the Living Pen lesson.
Builds 5 figures from the summary's models:
  1. The five barriers between No and Yes.
  2. The five steps of the Breakthrough Strategy.
  3. BATNA as the measuring stick (illustrative numbers only).
  4. Go to the balcony: pause before reacting.
  5. Build a golden bridge to Yes.
Run: python3 getting_past_no_ury.py  (exit 0 on success)
Output: 5 PNG files in the same directory.
All figure labels are Arabic (reshaped + bidi, Noto Sans Arabic).
"""
import os
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Arc

HERE = os.path.dirname(os.path.abspath(__file__))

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
GREY = "#6b6b6b"
LIGHT = "#eef3f6"

BARRIERS = ["رد فعلك", "مشاعرهم", "موقفهم", "عدم رضاهم", "قوتهم"]
STEPS = ["لا تتفاعل", "قف إلى جانبهم", "غير اللعبة", "اجعل نعم سهلة", "اجعل لا صعبة"]
STEP_NOTES = ["توقف واصعد إلى الشرفة", "استمع وتعاطف", "أعد الصياغة", "ابن الجسر الذهبي", "علم بالقوة لا بالضغط"]


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    size = os.path.getsize(path)
    print("wrote %s (%d bytes)" % (name, size))
    return path, size


def new_fig(title, w=10, h=7):
    fig, ax = plt.subplots(figsize=(w, h))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_title(ar(title), fontsize=18, color=INK, pad=16, fontweight="bold")
    return fig, ax


def box(ax, x, y, w, h, text, fc, tc="white", fs=13):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle="round,pad=0.08,rounding_size=0.2",
                                facecolor=fc, edgecolor="none"))
    ax.text(x + w / 2, y + h / 2, ar(text), ha="center", va="center",
            color=tc, fontsize=fs, fontweight="bold")


def arrow(ax, x1, y1, x2, y2, color=INK, lw=2.0):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                 mutation_scale=18, color=color, lw=lw))


# ---------------------------------------------------------------- fig 1: barriers
fig, ax = new_fig("الحواجز الخمسة بين الرفض والقبول")
box(ax, 0.3, 2.6, 1.5, 1.4, "الرفض\nلا", RED, fs=15)
box(ax, 8.2, 2.6, 1.5, 1.4, "القبول\nنعم", TEAL, fs=15)
arrow(ax, 1.8, 3.3, 2.2, 3.3, color=RED)
arrow(ax, 7.8, 3.3, 8.2, 3.3, color=TEAL)
colors = [RED, "#a8542e", GOLD, BLUE, "#5b4a8a"]
for i, b in enumerate(BARRIERS):
    x = 2.35 + i * 1.06
    box(ax, x, 2.6, 0.92, 1.4, b, colors[i], fs=11)
    ax.text(x + 0.46, 2.25, ar(str(i + 1)), ha="center", va="center",
            fontsize=13, fontweight="bold", color=INK)
ax.text(5.0, 5.6, ar("كل حاجز يغلق الطريق؛ اختراقها واحدا واحدا يفتح الطريق"),
        ha="center", va="center", fontsize=13, color=INK)
ax.text(5.0, 1.2, ar("الحاجز الأول في داخلك أنت؛ والباقي عند الطرف الآخر"),
        ha="center", va="center", fontsize=13, color=GREY)
results = []
results.append(save(fig, "getting_past_no_ury_fig1.png"))

# ---------------------------------------------------------------- fig 2: steps
fig, ax = new_fig("خطوات استراتيجية الاختراق الخمس")
ys = [5.3, 4.25, 3.2, 2.15, 1.1]
for i, (s, note) in enumerate(zip(STEPS, STEP_NOTES)):
    box(ax, 2.0, ys[i], 4.2, 0.85, s, TEAL if i % 2 == 0 else BLUE, fs=14)
    ax.text(6.6, ys[i] + 0.42, ar(note), ha="left", va="center",
            fontsize=12, color=INK)
    ax.text(1.5, ys[i] + 0.42, ar(str(i + 1)), ha="center", va="center",
            fontsize=15, fontweight="bold", color=RED)
    if i < 4:
        arrow(ax, 4.1, ys[i], 4.1, ys[i + 1] + 0.85, color=INK)
ax.text(5.0, 6.55, ar("بالترتيب: من ضبط النفس إلى التعليم بالقوة"),
        ha="center", va="center", fontsize=12, color=GREY)
results.append(save(fig, "getting_past_no_ury_fig2.png"))

# ---------------------------------------------------------------- fig 3: BATNA bars
fig, ax = plt.subplots(figsize=(10, 7))
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)
ax.set_title(ar("البديل الأفضل: ميزان يقيس أي اتفاق"), fontsize=18,
             color=INK, pad=16, fontweight="bold")
labels = ["اتفاق جيد", "البديل الأفضل", "لا اتفاق"]
values = [80, 60, 20]
cols = [TEAL, GOLD, RED]
bars = ax.bar([ar(l) for l in labels], values, color=cols, width=0.55)
ax.set_ylim(0, 100)
ax.set_ylabel(ar("قيمة توضيحية من 100"), fontsize=13, color=INK)
ax.tick_params(labelsize=13)
for bar, v in zip(bars, values):
    ax.text(bar.get_x() + bar.get_width() / 2, v + 3, str(v),
            ha="center", va="bottom", fontsize=14, fontweight="bold", color=INK)
ax.axhline(60, color=GOLD, linestyle="--", linewidth=1.5)
ax.text(0.5, 64, ar("خط البديل"), ha="center",
        va="bottom", fontsize=12, color=GOLD, fontweight="bold")
ax.text(0.02, -0.18, ar("أرقام توضيحية من عندنا لا من المصدر، لشرح الفكرة فقط"),
        transform=ax.transAxes, fontsize=12, color=GREY)
fig.tight_layout()
path = os.path.join(HERE, "getting_past_no_ury_fig3.png")
fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
plt.close(fig)
size = os.path.getsize(path)
print("wrote %s (%d bytes)" % ("getting_past_no_ury_fig3.png", size))
results.append((path, size))

# ---------------------------------------------------------------- fig 4: balcony
fig, ax = new_fig("اذهب إلى الشرفة قبل أن ترد")
box(ax, 0.4, 5.4, 3.4, 0.9, "كلمة قاسية أو رفض", RED, fs=13)
box(ax, 0.4, 3.6, 3.4, 0.9, "رد فوري غاضب", "#a8542e", fs=13)
box(ax, 0.4, 1.8, 3.4, 0.9, "تصعيد وجمود", GREY, fs=13)
arrow(ax, 2.1, 5.4, 2.1, 4.5, color=RED)
arrow(ax, 2.1, 3.6, 2.1, 2.7, color=RED)
box(ax, 6.2, 3.6, 3.4, 0.9, "توقف واصعد للشرفة", TEAL, fs=13)
box(ax, 6.2, 1.8, 3.4, 0.9, "رؤية أوسع ثم رد هادئ", BLUE, fs=13)
arrow(ax, 3.8, 5.85, 6.2, 4.05, color=TEAL)
arrow(ax, 7.9, 3.6, 7.9, 2.7, color=TEAL)
ax.text(5.0, 0.7, ar("التوقف ليس هروبا؛ إنه صعود لترى الصورة كاملة"),
        ha="center", va="center", fontsize=13, color=INK)
results.append(save(fig, "getting_past_no_ury_fig4.png"))

# ---------------------------------------------------------------- fig 5: golden bridge
fig, ax = new_fig("ابن جسرا ذهبيا نحو نعم")
box(ax, 0.3, 1.2, 2.2, 1.0, "موقفهم الآن", RED, fs=13)
box(ax, 7.5, 1.2, 2.2, 1.0, "اتفاق مشترك", TEAL, fs=13)
ax.add_patch(Arc((5.0, 1.7), 7.2, 4.4, theta1=25, theta2=155,
                 color=GOLD, linewidth=4))
ax.text(5.0, 4.6, ar("الجسر الذهبي"), ha="center", va="center",
        fontsize=16, fontweight="bold", color=GOLD)
pillars = ["أشركهم في الحل", "اختر التوقيت الصحيح", "اعرض حلولا جديدة"]
for i, p in enumerate(pillars):
    box(ax, 2.2 + i * 2.0, 2.6, 1.8, 0.8, p, BLUE, fs=11)
ax.text(5.0, 0.4, ar("اسأل: ماذا لو؟ ثم دعهم يعبرون الجسر بأنفسهم"),
        ha="center", va="center", fontsize=13, color=INK)
results.append(save(fig, "getting_past_no_ury_fig5.png"))

# ---------------------------------------------------------------- self-checks
assert len(BARRIERS) == 5, "barriers must be 5"
assert len(STEPS) == 5, "steps must be 5"
assert len(results) == 5, "figures must be 5"
total = 0
for path, size in results:
    assert os.path.isfile(path), "missing %s" % path
    assert size > 1000, "too small %s" % path
    total += size
print("SELF-CHECK OK: 5 figures, %d barriers, %d steps, total %d bytes"
      % (len(BARRIERS), len(STEPS), total))
print("EXIT 0")
sys.exit(0)
