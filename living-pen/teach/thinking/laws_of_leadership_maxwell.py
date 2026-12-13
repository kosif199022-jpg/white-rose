#!/usr/bin/env python3
"""Laws of Leadership -- summary of Maxwell's 21 laws (Scribd doc 500271745).

Executable demo. All numbers below are ILLUSTRATIVE teaching
reconstructions from the summary's qualitative statements, NOT numbers
printed in the summary, except the count of 21 laws and the law order.
Figures:
  1. The Lid: team effectiveness is capped by the leader's level.
  2. Sources of influence: position vs relationships vs results vs character.
  3. Momentum (Big Mo): progress with momentum vs without it.
  4. Add vs multiply: leading followers adds, leading leaders multiplies.
  5. The 21 laws in five clusters: a self-assessment radar (illustrative).
Writes 5 PNG figures next to this file and prints the computed results.
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager as fm

HERE = os.path.dirname(os.path.abspath(__file__))

# --- Facts from the summary (not invented) ---------------------------------
N_LAWS = 21
LAW_NAMES_EN = [
    "Lid", "Influence", "Process", "Navigation", "Addition",
    "Solid Ground", "Respect", "Intuition", "Magnetism", "Connection",
    "Inner Circle", "Empowerment", "Picture", "Buy-In", "Victory",
    "Momentum", "Priorities", "Sacrifice", "Timing", "Explosive Growth",
    "Legacy",
]
# Five clusters used by the lesson (counts add up to 21).
CLUSTERS = {
    "الأساس": ["الغطاء", "التأثير", "العملية", "الملاحة"],
    "الناس": ["الإضافة", "الأرض الصلبة", "الاحترام", "المغناطيسية", "الاتصال", "الدائرة الداخلية", "التمكين"],
    "الاتجاه": ["الحدس", "الصورة", "الشراء"],
    "التنفيذ": ["النصر", "الزخم", "الأولويات", "التضحية", "التوقيت"],
    "الإرث": ["النمو المتفجر", "الإرث"],
}

# --- Arabic text shaping ----------------------------------------------------
import arabic_reshaper
from bidi.algorithm import get_display

_AR_FONT = None
for _p in [
    "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansArabic.ttf",
]:
    if os.path.exists(_p):
        _AR_FONT = _p
        break
if _AR_FONT:
    fm.fontManager.addfont(_AR_FONT)
    plt.rcParams["font.family"] = "Noto Sans Arabic"
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def check(path):
    size = os.path.getsize(path)
    assert size > 0, "empty figure: %s" % path
    return size


# --- Fig 1: the Lid ---------------------------------------------------------
lid_levels = np.array([1, 3, 5, 7, 9, 10])
effectiveness = lid_levels * 10  # illustrative: lid level x 10 = ceiling
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(lid_levels, effectiveness, marker="o", linewidth=2)
ax.fill_between(lid_levels, effectiveness, alpha=0.12)
ax.set_xlabel(ar("مستوى القيادة من عشرة"))
ax.set_ylabel(ar("سقف فعالية الفريق"))
ax.set_title(ar("قانون الغطاء: السقف يرتفع مع مستوى القائد"))
ax.set_xlim(0, 11)
ax.set_ylim(0, 110)
ax.grid(True, alpha=0.3)
for x, y in zip(lid_levels, effectiveness):
    ax.annotate(str(int(y)), (x, y), textcoords="offset points",
                xytext=(0, 8), ha="center", fontsize=9)
fig1 = save(fig, "laws_of_leadership_maxwell_fig1.png")

# --- Fig 2: sources of influence -------------------------------------------
sources = ["المنصب", "العلاقات", "النتائج", "الشخصية", "القدوة"]
scores = [3, 6, 8, 9, 10]  # illustrative 0-10
fig, ax = plt.subplots(figsize=(7, 4.5))
bars = ax.bar([ar(s) for s in sources], scores)
ax.set_ylim(0, 11)
ax.set_ylabel(ar("قوة التأثير من عشرة"))
ax.set_title(ar("مصادر التأثير: المنصب أضعفها والقدوة أقواها"))
ax.grid(axis="y", alpha=0.3)
for b, v in zip(bars, scores):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.3, str(v),
            ha="center", fontsize=10)
fig2 = save(fig, "laws_of_leadership_maxwell_fig2.png")

# --- Fig 3: momentum ---------------------------------------------------------
months = np.arange(1, 13)
without_mo = 5 + 2 * months  # illustrative index, slow linear climb
with_mo = 5 + 2 * months + 3 * (months ** 1.6) / 4.0  # illustrative, compounding
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(months, without_mo, marker="o", linewidth=2,
        label=ar("بلا زخم"))
ax.plot(months, with_mo, marker="s", linewidth=2, label=ar("مع الزخم"))
ax.set_xlabel(ar("الشهر"))
ax.set_ylabel(ar("مؤشر التقدم"))
ax.set_title(ar("قانون الزخم: الزخم صديق القائد الأفضل"))
ax.legend()
ax.grid(True, alpha=0.3)
fig3 = save(fig, "laws_of_leadership_maxwell_fig3.png")

# --- Fig 4: add vs multiply --------------------------------------------------
rounds = ["الجولة الأولى", "الجولة الثانية", "الجولة الثالثة"]
add = [10, 20, 30]        # illustrative: leading followers adds 10 each round
multiply = [10, 30, 90]   # illustrative: leading leaders triples each round
x = np.arange(len(rounds))
w = 0.35
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.bar(x - w / 2, add, w, label=ar("قيادة الأتباع: جمع"))
ax.bar(x + w / 2, multiply, w, label=ar("قيادة القادة: مضاعفة"))
ax.set_xticks(x)
ax.set_xticklabels([ar(r) for r in rounds])
ax.set_ylabel(ar("حجم الأثر"))
ax.set_title(ar("قانون النمو المتفجر: الجمع يضيف والمضاعفة تضاعف"))
ax.legend()
ax.grid(axis="y", alpha=0.3)
for i, v in enumerate(add):
    ax.text(i - w / 2, v + 2, str(v), ha="center", fontsize=10)
for i, v in enumerate(multiply):
    ax.text(i + w / 2, v + 2, str(v), ha="center", fontsize=10)
fig4 = save(fig, "laws_of_leadership_maxwell_fig4.png")

# --- Fig 5: five clusters radar ----------------------------------------------
cluster_names = list(CLUSTERS.keys())
cluster_scores = [8, 7, 8, 7, 9]  # illustrative self-assessment 0-10
angles = np.linspace(0, 2 * np.pi, len(cluster_names), endpoint=False).tolist()
vals = cluster_scores + cluster_scores[:1]
angs = angles + angles[:1]
fig, ax = plt.subplots(figsize=(6.5, 6.5), subplot_kw=dict(polar=True))
ax.plot(angs, vals, linewidth=2, marker="o")
ax.fill(angs, vals, alpha=0.15)
ax.set_xticks(angles)
ax.set_xticklabels([ar(n) for n in cluster_names])
ax.set_ylim(0, 10)
ax.set_yticks([2, 4, 6, 8, 10])
ax.set_title(ar("القوانين الأحد والعشرون في خمسة محاور"))
fig5 = save(fig, "laws_of_leadership_maxwell_fig5.png")

# --- Self-checks --------------------------------------------------------------
checks = []
checks.append(("laws == 21", N_LAWS == 21))
checks.append(("law names == 21", len(LAW_NAMES_EN) == 21))
checks.append(("clusters sum to 21",
               sum(len(v) for v in CLUSTERS.values()) == 21))
checks.append(("lid caps effectiveness",
               int(effectiveness[list(lid_levels).index(5)]) == 50))
checks.append(("momentum beats no-momentum at month 12",
               float(with_mo[-1]) > float(without_mo[-1])))
checks.append(("multiply beats add at round 3",
               multiply[-1] > add[-1]))
checks.append(("character outranks position",
               scores[sources.index("الشخصية")] > scores[sources.index("المنصب")]))
sizes = {}
for name, path in [("fig1", fig1), ("fig2", fig2), ("fig3", fig3),
                   ("fig4", fig4), ("fig5", fig5)]:
    sizes[name] = check(path)
    checks.append((name + " non-empty", sizes[name] > 0))

print("Laws of Leadership demo -- Maxwell summary (Scribd doc 500271745)")
print("laws: %d" % N_LAWS)
print("clusters: " + ", ".join(
    "%s=%d" % (k, len(v)) for k, v in CLUSTERS.items()))
print("lid: level 5 -> ceiling %d, level 10 -> ceiling %d"
      % (int(effectiveness[list(lid_levels).index(5)]),
         int(effectiveness[list(lid_levels).index(10)])))
print("influence: position %d, relationships %d, results %d, character %d, example %d"
      % tuple(scores))
print("momentum month 12: with %.1f vs without %.1f"
      % (float(with_mo[-1]), float(without_mo[-1])))
print("add vs multiply round 3: %d vs %d" % (add[-1], multiply[-1]))
for name, path in [("fig1", fig1), ("fig2", fig2), ("fig3", fig3),
                   ("fig4", fig4), ("fig5", fig5)]:
    print("%s: %s (%d bytes)" % (name, os.path.basename(path), sizes[name]))
for label, ok in checks:
    print("check [%s]: %s" % (label, "PASS" if ok else "FAIL"))
    assert ok, label
print("ALL CHECKS PASSED (%d checks)" % len(checks))
