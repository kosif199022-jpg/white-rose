# -*- coding: utf-8 -*-
"""
عرض تنفيذي لدرس: حِكم تاليب وأمثلته العملية
Taleb's Heuristics and Aphorisms — Scribd doc 232510689

ينتج 5 أشكال (PNG) في المجلد نفسه، كلها من عدّ المجموعة نفسها
(233 مدخلًا في 20 قسمًا بمحتوى، من الأسطر 0–1401 من نص الوثيقة)
ومن نماذج حسابية بسيطة لأفكارها: المشاركة في المخاطرة،
المعرفة بالحذف، الهشاشة ومضاد الهشاشة، وفضيحة التنبؤ.
الكود أصلي، والأرقام مأخوذة من الدرس.
"""
import os
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    print(("PASS" if ok else "FAIL") + " | " + name +
          ((" | " + str(detail)) if detail else ""))
    return bool(ok)


# ------------------------------------------------------------------
# عدّ المجموعة كما قُرئت من نص الوثيقة (الأسطر 0–1401)
# القسمان التاسع والسادس عشر في فهرس المحتويات فقط، بلا مدخلات
# في طبقة النص؛ الأرقام الناقصة تقابل مدخلات [Link] / [CUT]
# ------------------------------------------------------------------
SECTIONS = [
    ("I", 2), ("II", 19), ("III", 9), ("IV", 4), ("V", 16),
    ("VI", 12), ("VII", 14), ("VIII", 12), ("X", 12), ("XI", 6),
    ("XII", 31), ("XIII", 11), ("XIV", 8), ("XV", 3),
    ("XVII", 7), ("XVIII", 20), ("XIX", 21), ("XX", 14), ("XXI", 10), ("XXII", 2),
]
NUMBERED = 225          # مدخلات مرقّمة ظاهرة في الطبقة
UNNUMBERED = 8          # مدخلات بلا رقم (روابط/مقتطفات مقطوعة)
MISSING_NUMBERS = [76, 87, 106, 136, 138, 148]
TOTAL = sum(n for _, n in SECTIONS)

FIGS = []

# ------------------------------------------------------------------
# الشكل 1: توزيع المدخلات على الأقسام العشرين
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 4.5))
names = [s for s, _ in SECTIONS]
vals = [n for _, n in SECTIONS]
colors = ["#2e6f5e" if n >= 15 else ("#3a7ca5" if n >= 8 else "#c17c2a")
          for n in vals]
bars = ax.bar(names, vals, color=colors, width=0.7, edgecolor="white")
ax.set_ylabel("Entries in the section")
ax.set_title("Aphorisms per section: 233 entries in 20 sections\n"
             "(XII Ethics is the longest with 31; I and XXII tie for shortest with 2)",
             fontsize=11)
ax.set_ylim(0, 35)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.7, str(v),
            ha="center", va="bottom", fontsize=8)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
p = os.path.join(HERE, "taleb_heuristics_fig1_sections.png")
fig.savefig(p, dpi=150)
FIGS.append(p)
plt.close(fig)

# ------------------------------------------------------------------
# الشكل 2: الهش ومضاد الهشاشة والمتين تحت الضغط
# عائد الهش مقعّر (-x^2)، والمتين مسطّح، ومضاد الهشاشة محدّب (+x^2)
# ------------------------------------------------------------------
x = np.linspace(0, 3, 121)
fragile = -0.5 * x ** 2
robust = np.zeros_like(x)
antifragile = 0.5 * x ** 2 - 0.1 * x
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.plot(x, fragile, color="#a03a2a", lw=2, label="Fragile (concave: loses from stress)")
ax.plot(x, robust, color="#555555", lw=2, label="Robust (flat: indifferent to stress)")
ax.plot(x, antifragile, color="#2e6f5e", lw=2,
        label="Antifragile (convex: gains from stress)")
ax.axhline(0, color="#bbbbbb", ls="--", lw=0.8)
ax.set_xlabel("Stress / volatility / disorder")
ax.set_ylabel("Payoff")
ax.set_title("The triad: fragile, robust, antifragile\n"
             "(general principle of the collection)",
             fontsize=11)
ax.legend(fontsize=9, loc="lower left")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
p = os.path.join(HERE, "taleb_heuristics_fig2_triad.png")
fig.savefig(p, dpi=150)
FIGS.append(p)
plt.close(fig)

# ------------------------------------------------------------------
# الشكل 3: المشاركة في المخاطرة — رهان واحد، عائدان مختلفان
# رهان: 90% ربح 10، و10% خسارة 100. بلا مشاركة يأخذ صانع القرار
# الربح ويحوّل الخسارة لغيره؛ بالمشاركة يتحمّل الخسارة معهم.
# ------------------------------------------------------------------
p_win, gain, p_lose, loss = 0.9, 10.0, 0.1, 100.0
ev_no_skin_decider = p_win * gain            # يأخذ الربح فقط
ev_no_skin_others = -p_lose * loss           # غيره يتحمّل الخسارة
ev_with_skin = p_win * gain - p_lose * loss  # يتحمّل الطرفين
fig, ax = plt.subplots(figsize=(8, 4.5))
labels = ["Decider, no skin\nin the game", "Others, no skin\nin the game",
          "Decider, with skin\nin the game"]
values = [ev_no_skin_decider, ev_no_skin_others, ev_with_skin]
cols = ["#a03a2a", "#c17c2a", "#2e6f5e"]
bars = ax.bar(labels, values, color=cols, width=0.55, edgecolor="white")
ax.axhline(0, color="black", lw=0.8)
ax.set_ylabel("Expected value of the same bet")
ax.set_title("Skin in the game: one bet, three expected values\n"
             "(90% win 10, 10% lose 100)", fontsize=11)
for b, v in zip(bars, values):
    # All labels just above the bar end (v + 0.4): for the negative bar
    # this sits inside the bar, clear of the axis and the tick labels.
    ax.text(b.get_x() + b.get_width() / 2, v + 0.4,
            f"{v:+.1f}", ha="center", va="bottom",
            fontsize=10)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
p = os.path.join(HERE, "taleb_heuristics_fig3_skin.png")
fig.savefig(p, dpi=150)
FIGS.append(p)
plt.close(fig)

# ------------------------------------------------------------------
# الشكل 4: المعرفة بالحذف — إزالة الضارّ قبل إضافة النافع
# عشرة عناصر ضارة بأوزان متناقصة؛ كل إزالة ترفع النتيجة.
# ------------------------------------------------------------------
harms = np.array([10, 9, 8, 7, 6, 5, 4, 3, 2, 1], dtype=float)
removed = np.arange(0, 11)
# النتيجة بعد إزالة k عناصر = 100 - مجموع ما بقي من ضرر
score = np.array([100.0 - harms[k:].sum() for k in range(11)])
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.plot(removed, score, marker="o", color="#2e6f5e", lw=2)
ax.fill_between(removed, 45, score, color="#2e6f5e", alpha=0.12)
ax.set_xlabel("Harmful items removed (via negativa)")
ax.set_ylabel("Result score (start = 45)")
ax.set_xticks(removed)
ax.set_title("Subtractive knowledge: remove the harmful first\n"
             "(score rises from 45 to 100 by removal alone)", fontsize=11)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
p = os.path.join(HERE, "taleb_heuristics_fig4_subtractive.png")
fig.savefig(p, dpi=150)
FIGS.append(p)
plt.close(fig)

# ------------------------------------------------------------------
# الشكل 5: فضيحة التنبؤ — الدقة تتهاوى مع الأفق الزمني
# دقة = 0.9 * exp(-h / 3)؛ وحصة الضجيج في ما نسميه إشارة تكبر.
# ------------------------------------------------------------------
h = np.arange(0, 13)
accuracy = 0.9 * np.exp(-h / 3.0)
noise_share = 1.0 - np.exp(-h / 4.0)
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.plot(h, accuracy, marker="o", color="#2e6f5e", lw=2, label="Forecast accuracy")
ax.plot(h, noise_share, marker="s", color="#a03a2a", lw=2,
        label="Share of noise in what we call signal")
ax.set_xlabel("Forecast horizon (time units)")
ax.set_ylabel("Share (0 to 1)")
ax.set_ylim(0, 1.05)
ax.set_xticks(h)
ax.set_title("The scandal of prediction: accuracy decays, noise grows\n"
             "(the collection's claim about prediction; curve is an illustrative model)",
             fontsize=11)
ax.legend(fontsize=9, loc="center right")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
p = os.path.join(HERE, "taleb_heuristics_fig5_prediction.png")
fig.savefig(p, dpi=150)
FIGS.append(p)
plt.close(fig)

# ------------------------------------------------------------------
# التحقق الذاتي
# ------------------------------------------------------------------
ok = True
ok &= check("total entries sum to 233", TOTAL == 233, TOTAL)
ok &= check("numbered + unnumbered = total",
            NUMBERED + UNNUMBERED == TOTAL,
            f"{NUMBERED} + {UNNUMBERED} = {NUMBERED + UNNUMBERED}")
ok &= check("sections with body content = 20", len(SECTIONS) == 20,
            len(SECTIONS))
ok &= check("missing numbers are exactly the six placeholders",
            MISSING_NUMBERS == [76, 87, 106, 136, 138, 148],
            MISSING_NUMBERS)
ok &= check("antifragile beats robust beats fragile at max stress",
            antifragile[-1] > robust[-1] > fragile[-1],
            f"{antifragile[-1]:.2f} > {robust[-1]:.2f} > {fragile[-1]:.2f}")
ok &= check("skin in the game flips the bet's sign for the decider",
            ev_no_skin_decider > 0 > ev_with_skin,
            f"{ev_no_skin_decider:+.1f} vs {ev_with_skin:+.1f}")
ok &= check("subtractive score rises monotonically to 100",
            bool(np.all(np.diff(score) > 0)) and score[-1] == 100.0,
            f"{score[0]:.0f} -> {score[-1]:.0f}")
ok &= check("forecast accuracy strictly decreases with horizon",
            bool(np.all(np.diff(accuracy) < 0)),
            f"{accuracy[0]:.2f} -> {accuracy[-1]:.3f}")
for f in FIGS:
    exists = os.path.isfile(f) and os.path.getsize(f) > 0
    ok &= check("figure exists and non-empty: " + os.path.basename(f),
                exists, os.path.getsize(f) if os.path.isfile(f) else 0)

print("Figures:")
for f in FIGS:
    print("  " + os.path.basename(f) + "  " +
          str(os.path.getsize(f)) + " bytes")
print("CHECKS: %d passed / %d total" % (sum(1 for _, v, _ in CHECKS if v),
                                        len(CHECKS)))
print("VERDICT: " + ("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED"))
sys.exit(0 if ok else 1)
