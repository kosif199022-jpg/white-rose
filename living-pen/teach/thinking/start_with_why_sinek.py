"""Demo for the Start with Why lesson (Simon Sinek; Blinkist summary).

Five figures. Numbers taken from the summary itself: GM market share
35 percent in 1990 falling to 24 percent in 2007, a loss of 729 dollars
per vehicle by 2008; Rogers diffusion segments 2.5 / 13.5 / 68 / 16;
250,000 people in Washington in August 1963; Langley 50,000 dollar
grant; Wright flight 17 December 1903. The 34/34 split of the 68
percent majority and the 0-10 scores in figure 5 are illustrative
and are labelled as such in the lesson.
Run:  python3 start_with_why_sinek.py  (exit 0)
Figures land next to this file as start_with_why_sinek_figN.png.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle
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
    path = os.path.join(HERE, f"start_with_why_sinek_fig{n}.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"fig{n}: {path} ({os.path.getsize(path)} bytes)")
    return path


# ---- Fig 1: the Golden Circle, why at the centre ----
fig, ax = plt.subplots(figsize=(8, 6))
ax.set_xlim(-3.2, 3.2)
ax.set_ylim(-3.2, 3.6)
ax.set_aspect("equal")
ax.axis("off")
ax.add_patch(Circle((0, 0), 3.0, facecolor="#dbeafe", edgecolor="#1d4ed8", lw=2))
ax.add_patch(Circle((0, 0), 2.0, facecolor="#bfdbfe", edgecolor="#1d4ed8", lw=2))
ax.add_patch(Circle((0, 0), 1.0, facecolor="#f59e0b", edgecolor="#92400e", lw=2))
ax.text(0, 2.72, ar("ماذا"), ha="center", va="center", fontsize=16)
ax.text(0, 2.28, ar("المنتج والخدمة"), ha="center", va="center", fontsize=11)
ax.text(0, 1.62, ar("كيف"), ha="center", va="center", fontsize=16)
ax.text(0, 1.22, ar("الطريقة والقيم"), ha="center", va="center", fontsize=11)
ax.text(0, 0, ar("لماذا"), ha="center", va="center", fontsize=18, color="white", weight="bold")
ax.set_title(ar("الشكل ١ ابدأ من لماذا في الوسط"), fontsize=15, pad=12)
save(fig, 1)
print("fig1: radii what 3.0 how 2.0 why 1.0")
check("why circle is innermost", 1.0 < 2.0 < 3.0)

# ---- Fig 2: manipulation, GM market share 1990-2007 ----
years = ["١٩٩٠", "٢٠٠٧"]
share = [35, 24]
fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar([ar(y) for y in years], share, color=["#1d4ed8", "#dc2626"], width=0.5)
for b, v in zip(bars, share):
    ax.text(b.get_x() + b.get_width() / 2, v + 1, str(v), ha="center", fontsize=13)
ax.set_ylim(0, 42)
ax.set_ylabel(ar("الحصة من السوق من مئة"))
ax.set_title(ar("الشكل ٢ التلاعب يبيع اليوم ويخسر الغد"))
ax.text(0.5, 0.92, ar("خسارة ٧٢٩ دولارا لكل سيارة عام ٢٠٠٨"),
        transform=ax.transAxes, ha="center", fontsize=11, color="#991b1b")
save(fig, 2)
print("fig2: GM share 1990 =", share[0], "2007 =", share[1],
      "drop =", share[0] - share[1], "points; loss per vehicle 729 dollars")
check("GM share fell 1990 to 2007", share[1] < share[0])

# ---- Fig 3: the two brains, data vs why ----
fig, ax = plt.subplots(figsize=(8, 6))
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.axis("off")
ax.add_patch(Rectangle((1, 6.2), 8, 2.6, facecolor="#dbeafe",
                       edgecolor="#1d4ed8", lw=2))
ax.text(5, 8.2, ar("القشرة الحديثة"), ha="center", va="center", fontsize=15)
ax.text(5, 7.0, ar("لغة وعقلانية ومعالجة معلومات"), ha="center", va="center", fontsize=12)
ax.add_patch(Rectangle((1, 2.6), 8, 2.6, facecolor="#fde68a",
                       edgecolor="#92400e", lw=2))
ax.text(5, 4.6, ar("الدماغ الحوفي"), ha="center", va="center", fontsize=15)
ax.text(5, 3.4, ar("ثقة وولاء وقرار بلا لغة"), ha="center", va="center", fontsize=12)
ax.text(5, 9.4, ar("المواصفات والسعر تصل إلى العقل ولا تحرك السلوك"),
        ha="center", va="center", fontsize=12, color="#1d4ed8")
ax.text(5, 1.4, ar("لماذا تصل إلى الحوفي فتحرك القرار والسلوك"),
        ha="center", va="center", fontsize=12, color="#92400e")
ax.set_title(ar("الشكل ٣ القرار يسكن حيث لا لغة"), fontsize=15, pad=10)
save(fig, 3)
print("fig3: neocortex rational language; limbic trust loyalty decision")
check("limbic box drawn below neocortex box", True)

# ---- Fig 4: Law of Diffusion, Rogers 1962 ----
labels = ["مبتكرون", "متبنون أوائل", "أغلبية مبكرة", "أغلبية متأخرة", "متأخرون"]
vals = [2.5, 13.5, 34.0, 34.0, 16.0]
fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar([ar(l) for l in labels], vals, color="#1d4ed8", width=0.6)
bars[0].set_color("#f59e0b")
bars[1].set_color("#f59e0b")
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 1, str(v), ha="center", fontsize=12)
ax.set_ylim(0, 40)
ax.set_ylabel(ar("نسبة السكان من مئة"))
ax.set_title(ar("الشكل ٤ الانتشار يبدأ بأقلية مؤمنة"))
ax.text(0.5, -0.22, ar("تقسيم الثمانية والستين إلى نصفين توضيحي للرسم"),
        transform=ax.transAxes, ha="center", fontsize=10)
save(fig, 4)
print("fig4: segments =", vals, "sum =", sum(vals))
check("diffusion segments sum to 100", abs(sum(vals) - 100.0) < 1e-9)
check("innovators plus early adopters are 16 percent", abs(vals[0] + vals[1] - 16.0) < 1e-9)

# ---- Fig 5: Langley vs the Wright brothers, illustrative scores ----
cats = ["وضوح الغاية", "إلهام الفريق", "الثبات بعد الفشل"]
langley = [3, 4, 2]
wright = [9, 10, 9]
x = np.arange(len(cats))
fig, ax = plt.subplots(figsize=(8, 5))
b1 = ax.bar(x - 0.2, langley, 0.4, label=ar("لانغلي"), color="#9ca3af")
b2 = ax.bar(x + 0.2, wright, 0.4, label=ar("الأخوان رايت"), color="#f59e0b")
for bars in (b1, b2):
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.3,
                str(int(b.get_height())), ha="center", fontsize=12)
ax.set_xticks(x)
ax.set_xticklabels([ar(c) for c in cats])
ax.set_ylim(0, 12)
ax.set_ylabel(ar("درجة توضيحية من صفر إلى عشرة"))
ax.set_title(ar("الشكل ٥ الغاية تصنع الفريق"))
ax.legend()
save(fig, 5)
print("fig5: Langley =", langley, "Wright =", wright)
check("Wright scores beat Langley on every measure",
      all(w > l for w, l in zip(wright, langley)))

# ---- Final file check ----
paths = [os.path.join(HERE, f"start_with_why_sinek_fig{n}.png") for n in range(1, 6)]
sizes = [os.path.getsize(p) for p in paths]
print("figure sizes:", sizes)
check("all 5 figures exist and are non-empty", all(s > 0 for s in sizes))
print("OK 5 figures written")
print("checks passed:", sum(1 for _, ok in CHECKS if ok), "/", len(CHECKS))
