"""Demo for the Leaders Eat Last lesson (Sinek; Scribd summary/guide doc 455084486).

Five illustrative figures, all computed from the lesson's own toy models
(not empirical data from the book): the point is to make the Circle of
Safety, the EDSO chemicals, cortisol, destructive abundance, and
empowering vs directive leadership visible, not to claim real measurements.
Run:  python3 leaders_eat_last_sinek.py  (exit 0)
Figures land next to this file as leaders_eat_last_sinek_figN.png.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
AR_FONT = "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"
AR_FONT_BOLD = "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"
FONT = font_manager.FontProperties(fname=AR_FONT)
FONT_BOLD = font_manager.FontProperties(fname=AR_FONT_BOLD)
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    """Reshape Arabic text for matplotlib rendering."""
    return get_display(arabic_reshaper.reshape(text))


CHECKS = []


def check(name, ok):
    CHECKS.append((name, bool(ok)))
    print(f"check: {name} -> {'PASS' if ok else 'FAIL'}")
    assert ok, name


def save(fig, n):
    path = os.path.join(HERE, f"leaders_eat_last_sinek_fig{n}.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"fig{n}: {path} ({os.path.getsize(path)} bytes)")
    return path


# ---- Fig 1: Circle of Safety — where does team energy go? ----
# Toy model: share of team energy spent on self-preservation vs the outside.
labels1 = [ar("ثقافة آمنة"), ar("ثقافة مهددة من الداخل")]
self_pres = np.array([15.0, 70.0])
external = np.array([85.0, 30.0])
fig, ax = plt.subplots(figsize=(7, 4.5))
x = np.arange(2)
ax.bar(x, self_pres, label=ar("طاقة في حماية النفس"), color="#c0392b")
ax.bar(x, external, bottom=self_pres, label=ar("طاقة في مواجهة الخارج"), color="#2e86c1")
ax.set_xticks(x)
ax.set_xticklabels(labels1, fontproperties=FONT)
ax.set_ylabel(ar("نسبة طاقة الفريق في النموذج التوضيحي"), fontproperties=FONT)
ax.set_title(ar("الشكل 1 دائرة الأمان توجه طاقة الفريق"), fontproperties=FONT_BOLD)
ax.legend(prop=FONT)
ax.set_ylim(0, 100)
save(fig, 1)
print("fig1: external-focus safe =", external[0], "threatened =", external[1])
check("safe culture spends more energy outward", external[0] > external[1] + 30)

# ---- Fig 2: EDSO — the four chemicals, selfish vs social ----
# Toy model: relative drive each chemical feeds (illustrative 0-100 scale).
names2 = [ar("إندورفين"), ar("دوبامين"), ar("سيروتونين"), ar("أوكسيتوسين")]
values2 = [70.0, 85.0, 60.0, 75.0]
colors2 = ["#e67e22", "#e67e22", "#27ae60", "#27ae60"]
fig, ax = plt.subplots(figsize=(7, 4.5))
bars = ax.bar(np.arange(4), values2, color=colors2)
ax.set_xticks(np.arange(4))
ax.set_xticklabels(names2, fontproperties=FONT)
ax.set_ylabel(ar("قوة الدافع في النموذج التوضيحي"), fontproperties=FONT)
ax.set_title(ar("الشكل 2 الكيماويات الأربع أنانية واجتماعية"), fontproperties=FONT_BOLD)
for b, v in zip(bars, values2):
    ax.text(b.get_x() + b.get_width() / 2, v + 2, f"{v:.0f}", ha="center", fontsize=10)
ax.set_ylim(0, 100)
save(fig, 2)
print("fig2: selfish mean =", (values2[0] + values2[1]) / 2,
      "social mean =", (values2[2] + values2[3]) / 2)
check("dopamine is the strongest single drive in the toy model",
      values2[1] == max(values2))

# ---- Fig 3: Cortisol blocks oxytocin — trust falls as threat rises ----
# Toy model: empathy/trust index vs perceived internal threat (0-100).
threat = np.arange(0, 101, 5)
cortisol = 100.0 / (1.0 + np.exp(-(threat - 50) / 12.0))
trust = 100.0 - cortisol
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(threat, cortisol, label=ar("كورتيزول التوتر"), color="#c0392b")
ax.plot(threat, trust, label=ar("ثقة وتعاطف"), color="#27ae60")
ax.set_xlabel(ar("تهديد داخلي محسوس"), fontproperties=FONT)
ax.set_ylabel(ar("مؤشر توضيحي من صفر إلى مئة"), fontproperties=FONT)
ax.set_title(ar("الشكل 3 التوتر يحجب الثقة"), fontproperties=FONT_BOLD)
ax.legend(prop=FONT)
ax.set_ylim(0, 105)
save(fig, 3)
print("fig3: trust at threat 0 =", round(float(trust[0]), 1),
      "at threat 100 =", round(float(trust[-1]), 1))
check("trust collapses as threat rises", trust[0] > 90 and trust[-1] < 10)

# ---- Fig 4: Destructive Abundance — dopamine without oxytocin ----
# Toy model: two organisations, same results drive, different social drive.
labels4 = [ar("وفرة مدمرة"), ar("توازن صحي")]
dopamine4 = np.array([90.0, 70.0])
oxytocin4 = np.array([15.0, 75.0])
fig, ax = plt.subplots(figsize=(7, 4.5))
x = np.arange(2)
w = 0.35
ax.bar(x - w / 2, dopamine4, w, label=ar("دوبامين إنجاز الأهداف"), color="#e67e22")
ax.bar(x + w / 2, oxytocin4, w, label=ar("أوكسيتوسين الروابط"), color="#27ae60")
ax.set_xticks(x)
ax.set_xticklabels(labels4, fontproperties=FONT)
ax.set_ylabel(ar("مؤشر توضيحي من صفر إلى مئة"), fontproperties=FONT)
ax.set_title(ar("الشكل 4 النتائج بلا رعاية وفرة مدمرة"), fontproperties=FONT_BOLD)
ax.legend(prop=FONT)
ax.set_ylim(0, 105)
save(fig, 4)
print("fig4: oxytocin gap =", oxytocin4[1] - oxytocin4[0])
check("healthy balance has far more oxytocin", oxytocin4[1] - oxytocin4[0] > 40)

# ---- Fig 5: Directive vs empowering leaders over time ----
# Toy model: team performance over 24 months; directive starts fast, fades;
# empowering starts slower, compounds.
months = np.arange(0, 25)
directive = 60 + 25 * (1 - np.exp(-months / 3.0)) - 1.2 * months
empowering = 40 + 55 * (1 - np.exp(-months / 10.0))
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(months, directive, label=ar("قائد موجّه بالأوامر"), color="#c0392b")
ax.plot(months, empowering, label=ar("قائد مُمكِّن"), color="#27ae60")
ax.set_xlabel(ar("أشهر"), fontproperties=FONT)
ax.set_ylabel(ar("أداء الفريق في النموذج التوضيحي"), fontproperties=FONT)
ax.set_title(ar("الشكل 5 التمكين يفوز على المدى الطويل"), fontproperties=FONT_BOLD)
ax.legend(prop=FONT)
save(fig, 5)
print("fig5: month 3 directive =", round(float(directive[3]), 1),
      "empowering =", round(float(empowering[3]), 1),
      "| month 24 directive =", round(float(directive[24]), 1),
      "empowering =", round(float(empowering[24]), 1))
check("directive leads early", directive[3] > empowering[3])
check("empowering leads late", empowering[24] > directive[24] + 10)

print(f"ALL CHECKS PASSED ({len(CHECKS)}/{len(CHECKS)})")
print("ALL FIGURES GENERATED")
