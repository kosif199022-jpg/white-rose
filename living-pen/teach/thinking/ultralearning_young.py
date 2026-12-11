"""Demo for the Ultralearning lesson (Scott H. Young; 2016 primer + book summary).

Five illustrative figures, all computed from the lesson's own toy models
(not empirical data from the book): the point is to make the learning
techniques visible, not to claim real measurements. Numbers taken from
the sources themselves: 4-year degree in 12 months; lectures at 1.5x-2x;
5 hours massed vs five 1-hour chunks over 2 weeks; deep processing
remembered almost twice as much; focus 15 -> 20 minutes; struggle timer
10 minutes; 4 languages in 12 months (3 months each); 30-day portrait
challenge.
Run:  python3 ultralearning_young.py  (exit 0)
Figures land next to this file as ultralearning_young_figN.png.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = "Noto Sans Arabic"
plt.rcParams["axes.unicode_minus"] = False

CHECKS = []


def ar(s):
    return get_display(arabic_reshaper.reshape(s))


def check(name, ok):
    CHECKS.append((name, bool(ok)))
    print(f"check: {name} -> {'PASS' if ok else 'FAIL'}")
    assert ok, name


def save(fig, n):
    path = os.path.join(HERE, f"ultralearning_young_fig{n}.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"fig{n}: {path} ({os.path.getsize(path)} bytes)")
    return path


# ---- Fig 1: spacing beats massing (toy decay model) ----
# 5 hours in one day vs five 1-hour chunks over two weeks (source example).
days = np.arange(0, 31)
massed = 0.90 * np.exp(-days / 4.0)
spaced = 0.90 * np.exp(-days / 18.0)
fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(days, massed, label=ar("حشو: ٥ ساعات في يوم واحد"))
ax.plot(days, spaced, label=ar("تباعد: خمس حصص ساعة على أسبوعين"))
ax.set_xlabel(ar("الأيام بعد التعلم"))
ax.set_ylabel(ar("الاحتفاظ، نموذج توضيحي"))
ax.set_title(ar("الشكل ١ التباعد يحفظ أكثر من الحشو"))
ax.legend()
ax.set_ylim(0, 1)
save(fig, 1)
print("fig1: retention day 30 massed =", round(float(massed[-1]), 3),
      "spaced =", round(float(spaced[-1]), 3))
check("spaced retention beats massed at day 30", spaced[-1] > massed[-1] + 0.15)

# ---- Fig 2: feedback cycles quick+shallow, long+deep, combined ----
weeks = np.arange(0, 13)
quick = 0.85 * (1 - np.exp(-weeks / 2.0))
deep = 0.85 * (1 - np.exp(-weeks / 6.0))
combined = np.minimum(quick * 0.55 + deep * 0.75, 0.97)
fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(weeks, quick, label=ar("دورات سريعة سطحية فقط"))
ax.plot(weeks, deep, label=ar("دورات طويلة عميقة فقط"))
ax.plot(weeks, combined, label=ar("النوعان معا"))
ax.set_xlabel(ar("الأسابيع"))
ax.set_ylabel(ar("المهارة، نموذج توضيحي"))
ax.set_title(ar("الشكل ٢ اجمع الدورات السريعة والعميقة"))
ax.legend()
ax.set_ylim(0, 1)
save(fig, 2)
print("fig2: skill week 12 quick =", round(float(quick[-1]), 3),
      "deep =", round(float(deep[-1]), 3),
      "combined =", round(float(combined[-1]), 3))
check("combined beats each cycle type alone at week 12",
      combined[-1] > quick[-1] and combined[-1] > deep[-1])

# ---- Fig 3: overlearning practice beyond mastery keeps the skill ----
# x = extra practice sessions after reaching mastery; retention after 60 days.
extra = np.arange(0, 11)
retention = 0.35 + 0.60 * (1 - np.exp(-extra / 3.0))
fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(extra, retention, marker="o")
ax.axvline(0, color="gray", ls="--", lw=1)
ax.set_xlabel(ar("حصص إضافية بعد الإتقان"))
ax.set_ylabel(ar("الاحتفاظ بعد ٦٠ يوما، نموذج توضيحي"))
ax.set_title(ar("الشكل ٣ التدريب الزائد يثبت المهارة"))
ax.set_ylim(0, 1)
save(fig, 3)
print("fig3: retention 0 extra =", round(float(retention[0]), 3),
      "10 extra =", round(float(retention[-1]), 3))
check("overlearning raises 60-day retention",
      retention[-1] > retention[0] + 0.4)

# ---- Fig 4: depth of processing deep beats shallow (source: almost twice) ----
labels = [ar("معالجة سطحية"), ar("معالجة عميقة")]
recall = [0.42, 0.80]  # toy values honouring "almost twice as much"
fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(labels, recall, width=0.5)
for b, v in zip(bars, recall):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.03, f"{v:.2f}",
            ha="center", fontsize=11)
ax.set_ylabel(ar("نسبة التذكر، نموذج توضيحي"))
ax.set_title(ar("الشكل ٤ المعالجة العميقة تتذكر ضعف السطحية تقريبا"))
ax.set_ylim(0, 1)
save(fig, 4)
ratio = recall[1] / recall[0]
print("fig4: shallow recall =", recall[0], "deep recall =", recall[1],
      "ratio =", round(ratio, 2))
check("deep recall is almost twice shallow (ratio 1.7-2.1)",
      1.7 < ratio < 2.1)

# ---- Fig 5: the MIT Challenge compression (source numbers) ----
labels5 = [ar("المسار التقليدي"), ar("تحدي معهد ماساتشوستس")]
months = [48, 12]  # 4-year degree in 12 months
fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(labels5, months, width=0.5)
for b, v in zip(bars, months):
    ax.text(b.get_x() + b.get_width() / 2, v + 1, str(v),
            ha="center", fontsize=12)
ax.set_ylabel(ar("الأشهر لإنهاء الشهادة"))
ax.set_title(ar("الشكل ٥ أربع سنوات في اثني عشر شهرا"))
ax.set_ylim(0, 55)
save(fig, 5)
compression = months[0] / months[1]
print("fig5: traditional =", months[0], "months; challenge =", months[1],
      "months; compression =", compression)
check("challenge compresses 48 months into 12 (factor 4)",
      compression == 4.0)

print("OK 5 figures written")
print("checks passed:", sum(1 for _, ok in CHECKS if ok), "/", len(CHECKS))
