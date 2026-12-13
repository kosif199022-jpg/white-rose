# -*- coding: utf-8 -*-
"""
عرض تنفيذي لدرس: كيف تفكّر الدول — ميرشايمر وروساتو
How States Think: The Rationality of Foreign Policy (Yale UP, 2023)

ينتج 5 أشكال (PNG) في المجلد نفسه، كلها من أرقام الكتاب نفسه
(إعادة حساب المنفعة المتوقعة، وعدّ الحالات، وترتيب الأهداف).
الكود أصلي، والأرقام مأخوذة من الدرس.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

FIGS = []

# ------------------------------------------------------------------
# الشكل 1: اختبار النظرية الجديرة بالثقة — المعايير الثلاثة
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 4.5))
labels = ["Realistic\nassumptions", "Logical causal\nlogic", "Substantial\nevidence"]
scores = [1, 1, 1]
colors = ["#2e6f5e", "#3a7ca5", "#c17c2a"]
bars = ax.bar(labels, scores, color=colors, width=0.55, edgecolor="white")
ax.set_ylim(0, 1.35)
ax.set_ylabel("Criterion met (1 = yes)")
ax.set_title("Credible-theory test: all three criteria must hold\n"
             "(Mearsheimer & Rosato, Ch. 3)", fontsize=12)
for b, note in zip(bars, ["assumptions fit\nthe world",
                          "assumptions -> mechanisms\n-> empirical claim",
                          "claims + assumptions\n+ mechanisms supported"]):
    ax.text(b.get_x() + b.get_width() / 2, 1.08, note,
            ha="center", va="bottom", fontsize=9)
ax.set_yticks([0, 1])
ax.set_yticklabels(["0 = fails", "1 = passes"])
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
p = os.path.join(HERE, "how_states_think_fig1_credible.png")
fig.savefig(p, dpi=150)
FIGS.append(p)
plt.close(fig)

# ------------------------------------------------------------------
# الشكل 2: المنفعة المتوقعة — مثال بداية الحرب الباردة
# EU(remain) = 0.6*0.25 + 0.4*0.75 = 0.45
# EU(withdraw) = 0.6*0 + 0.4*1 = 0.40
# ------------------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.5))

opts = ["Remain\n(cheap balance)", "Withdraw"]
eus = [0.45, 0.40]
bars = ax1.bar(opts, eus, color=["#2e6f5e", "#a03a2a"], width=0.55)
ax1.set_ylim(0, 0.55)
ax1.set_ylabel("Expected utility")
ax1.set_title("Worked example: P(expansionist) = 0.6", fontsize=11)
for b, v in zip(bars, eus):
    ax1.text(b.get_x() + b.get_width() / 2, v + 0.02, f"{v:.2f}",
             ha="center", fontsize=11, fontweight="bold")
ax1.spines[["top", "right"]].set_visible(False)

# Sensitivity: flip the probability to 0.4 / 0.6 and the answer reverses.
p_exp = np.linspace(0, 1, 101)
eu_remain = p_exp * 0.25 + (1 - p_exp) * 0.75
eu_withdraw = p_exp * 0.0 + (1 - p_exp) * 1.0
ax2.plot(p_exp, eu_remain, label="Remain", color="#2e6f5e", lw=2)
ax2.plot(p_exp, eu_withdraw, label="Withdraw", color="#a03a2a", lw=2)
ax2.axvline(0.5, color="gray", ls="--", lw=1)
ax2.plot([0.6], [0.45], "o", color="#2e6f5e")
ax2.plot([0.6], [0.40], "o", color="#a03a2a")
ax2.annotate("book example\nP = 0.6", xy=(0.6, 0.45), xytext=(0.68, 0.55),
             fontsize=9, arrowprops=dict(arrowstyle="->", color="gray"))
ax2.set_xlabel("P(USSR is expansionist)")
ax2.set_ylabel("Expected utility")
ax2.set_title("Sensitivity: the answer flips at P = 0.5", fontsize=11)
ax2.legend(fontsize=9)
ax2.spines[["top", "right"]].set_visible(False)
fig.suptitle("Expected-utility maximisation in an uncertain world (Ch. 4)",
             fontsize=12)
fig.tight_layout(rect=[0, 0, 1, 0.93])
p = os.path.join(HERE, "how_states_think_fig2_expected_utility.png")
fig.savefig(p, dpi=150)
FIGS.append(p)
plt.close(fig)

# ------------------------------------------------------------------
# الشكل 3: العقلانية عملية لا نتيجة — جدول 2×2
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")
ax.set_title("Rationality is about process, not outcome (Chs. 1, 5-7)",
             fontsize=12)
cells = [
    (0.3, 3.1, 4.6, 2.6, "#2e6f5e", "RATIONAL process\n+ SUCCESS",
     "Cuban Missile Crisis\n(1962): the one case\nthat both worked"),
    (5.1, 3.1, 4.6, 2.6, "#3a7ca5", "RATIONAL process\n+ FAILURE",
     "9 of 10 rational cases\nfailed anyway\n(e.g. Germany 1914,\nJapan 1941, Barbarossa)"),
    (0.3, 0.3, 4.6, 2.6, "#c17c2a", "NONRATIONAL process\n+ SUCCESS",
     "possible by luck or\nsuperiority — but\nless likely"),
    (5.1, 0.3, 4.6, 2.6, "#a03a2a", "NONRATIONAL process\n+ FAILURE",
     "risk fleet, no-liability,\nBay of Pigs, Iraq 2003"),
]
for x, y, w, h, c, title, body in cells:
    ax.add_patch(plt.Rectangle((x, y), w, h, facecolor=c, alpha=0.15,
                               edgecolor=c, lw=2))
    ax.text(x + w / 2, y + h - 0.45, title, ha="center", va="top",
            fontsize=10, fontweight="bold", color=c)
    ax.text(x + w / 2, y + h - 1.35, body, ha="center", va="top",
            fontsize=9)
fig.tight_layout()
p = os.path.join(HERE, "how_states_think_fig3_process_outcomes.png")
fig.savefig(p, dpi=150)
FIGS.append(p)
plt.close(fig)

# ------------------------------------------------------------------
# الشكل 4: عدّ الحالات — 10 عقلانية مقابل 4 غير عقلانية
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(9, 4.8))
cats = ["Grand strategy\n(Ch. 5)", "Crisis management\n(Ch. 6)",
        "Nonrational\n(Ch. 7)"]
rational = [5, 5, 0]
nonrational = [0, 0, 4]
x = np.arange(len(cats))
b1 = ax.bar(x, rational, 0.55, label="Rational cases", color="#2e6f5e")
b2 = ax.bar(x, nonrational, 0.55, label="Nonrational cases",
            color="#a03a2a")
ax.set_xticks(x)
ax.set_xticklabels(cats, fontsize=10)
ax.set_ylabel("Number of cases in the book")
ax.set_title("The book's case count: 10 rational vs 4 nonrational\n"
             "(plus 2 rational escalations: Korea 1950, Vietnam 1964+)",
             fontsize=11)
ax.set_ylim(0, 6.2)
for bars in (b1, b2):
    for b in bars:
        if b.get_height() > 0:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.15,
                    f"{int(b.get_height())}", ha="center", fontsize=12,
                    fontweight="bold")
ax.legend(fontsize=10)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
p = os.path.join(HERE, "how_states_think_fig4_cases.png")
fig.savefig(p, dpi=150)
FIGS.append(p)
plt.close(fig)

# ------------------------------------------------------------------
# الشكل 5: مسارات المداولة الثلاثة + ترتيب الأهداف
# ------------------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.5))

paths = ["1. Consensus\n(shared theory)",
         "2. Debate shifts\nviews -> agreement",
         "3. Deadlock ->\nultimate decider"]
ax1.barh(paths, [1, 1, 1], color=["#2e6f5e", "#3a7ca5", "#c17c2a"],
         height=0.55)
ax1.set_xlim(0, 1.6)
ax1.set_xticks([])
ax1.set_title("Three paths to a rational strategy (Ch. 3)", fontsize=11)
ax1.text(0.5, 2, "all end in a decision\nratified by the decider",
         ha="center", fontsize=9, style="italic")
for i, note in enumerate(["no debate needed",
                          "minds change",
                          "hierarchy exists\nto decide"]):
    ax1.text(1.05, i, note, va="center", fontsize=9)
ax1.spines[["top", "right", "bottom"]].set_visible(False)

goals = ["Survival", "Prosperity", "Ideology",
         "Peace", "Institutions / law"]
ranks = [5, 4, 3, 2, 1]
bars = ax2.barh(goals[::-1], ranks[::-1],
                color=["#d9d9d9", "#d9d9d9", "#d9d9d9", "#d9d9d9", "#a03a2a"],
                height=0.55)
ax2.set_xlim(0, 6)
ax2.set_xlabel("Priority (survival is inviolable)")
ax2.set_title("Goal rationality: survival first (Ch. 8)", fontsize=11)
for b, v in zip(bars, ranks[::-1]):
    ax2.text(v + 0.15, b.get_y() + b.get_height() / 2, str(v),
             va="center", fontsize=10, fontweight="bold")
ax2.spines[["top", "right"]].set_visible(False)
fig.suptitle("Deliberation and goals: the two tests of state rationality",
             fontsize=12)
fig.tight_layout(rect=[0, 0, 1, 0.93])
p = os.path.join(HERE, "how_states_think_fig5_deliberation.png")
fig.savefig(p, dpi=150)
FIGS.append(p)
plt.close(fig)

# ------------------------------------------------------------------
print("figures written:")
for f in FIGS:
    print(f"  {os.path.basename(f)}  {os.path.getsize(f)} bytes")
print("exit 0")
