"""نظرية القيود — عرض تنفيذي مرافق للدرس.

كود أصلي كُتب من الصفر لهذا الدرس عن كتاب غولدرات
"What Is This Thing Called Theory of Constraints".
لا يوجد كود في الكتاب؛ كل ما هنا تنفيذٌ من الصفر لإجراءات
الكتاب: خطوات التركيز الخمس، محاكاة نزهة هيربي، لعبة
النرد وعيدان الثقاب، مخطط الطبلة والمخزن والحبل، ومنحنيات
حجم الدفعة الاقتصادية.

التشغيل:  python3 theory_of_constraints_goldratt.py
المخرجات: خمسة أشكال PNG في نفس المجلد + تقرير نصي.
"""

import os
import random

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import arabic_reshaper
from bidi.algorithm import get_display

# تشكيل النص العربي للعرض في الرسوم: إعادة تشكيل الحروف ثم ترتيبها
# ثنائي الاتجاه، مع خط عربي، وإلا ظهرت الحروف مفككة ومعكوسة.
# الخط العربي وحده بلا حروف لاتينية ولا أقواس ولا علامة المساواة،
# فيكمله خط ثانٍ لتلك الرموز.
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]


def ar(text):
    """أعد نصًا عربيًا جاهزًا للعرض في matplotlib."""
    return get_display(arabic_reshaper.reshape(str(text)))

HERE = os.path.dirname(os.path.abspath(__file__))
random.seed(1990)

# ------------------------------------------------------------------
# الشكل 1: السلسلة لا تقوى إلا بقوة أضعف حلقاتها
# ------------------------------------------------------------------
stations = [ar(s) for s in
            ["التصميم", "التجهيز", "التشغيل", "الدهان", "التجميع", "الشحن"]]
capacity = [12, 9, 15, 5, 11, 13]  # وحدة في الساعة
weakest = min(range(len(capacity)), key=lambda i: capacity[i])

fig, ax = plt.subplots(figsize=(9, 4.5))
colors = ["#c0392b" if i == weakest else "#2e86c1" for i in range(len(stations))]
bars = ax.bar(stations, capacity, color=colors)
ax.axhline(min(capacity), color="#c0392b", linestyle="--", linewidth=1.2)
# الشرح في الأعلى يسارًا بعيدًا عن الخط المتقطع حتى لا يقطعه.
ax.text(0.02, 0.94, ar("الطاقة الكلية = 5 وحدة/ساعة"),
        transform=ax.transAxes, color="#c0392b", fontsize=11,
        ha="left", va="top")
for b, c in zip(bars, capacity):
    ax.text(b.get_x() + b.get_width() / 2, c + 0.3, str(c),
            ha="center", fontsize=11)
ax.set_ylabel(ar("الطاقة (وحدة/ساعة)"))
ax.set_title(ar("أضعف حلقة تحدد قوة السلسلة كلها"))
ax.set_ylim(0, 17)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "toc_fig1_weakest_link.png"), dpi=150)
plt.close(fig)

# ------------------------------------------------------------------
# الشكل 2: نزهة هيربي — ترتيب الصف يقرر انتشار الصف
# ------------------------------------------------------------------
def hike(order, steps=120):
    """محاكاة صف: كل كشاف سرعته تتذبذب حول متوسطه؛ لا أحد
    يستطيع تجاوز من أمامه (أحداث تابعة + تذبذب إحصائي)."""
    speeds = [2.0] * len(order)  # متوسط ميلان/ساعة للجميع
    speeds[order.index("herbie")] = 1.2  # هيربي أبطأ
    pos = [0.0] * len(order)
    spread = []
    for _ in range(steps):
        for i, s in enumerate(speeds):
            v = max(0.2, random.gauss(s, 0.35))
            ahead = pos[i - 1] if i > 0 else pos[i] + 99
            pos[i] = min(pos[i] + v * 0.05, ahead - 0.02) \
                if i > 0 else pos[i] + v * 0.05
        spread.append(max(pos) - min(pos))
    return spread


names = ["ron", "dave", "andy", "ben", "chuck", "herbie"]
fast_first = hike(names)                       # الأسرع في المقدمة
herbie_first = hike(["herbie"] + names[:-1])   # هيربي في المقدمة

fig, ax = plt.subplots(figsize=(9, 4.5))
ax.plot(fast_first, label=ar("الأسرع في المقدمة: الصف يتمدد"), color="#c0392b")
ax.plot(herbie_first, label=ar("هيربي في المقدمة: الصف متماسك"), color="#27ae60")
ax.set_xlabel(ar("الزمن (خطوات)"))
ax.set_ylabel(ar("طول الصف (أميال)"))
ax.set_title(ar("نزهة هيربي: القيد في المقدمة يمنع تراكم المخزون"))
ax.legend()
fig.tight_layout()
fig.savefig(os.path.join(HERE, "toc_fig2_herbie_hike.png"), dpi=150)
plt.close(fig)

# ------------------------------------------------------------------
# الشكل 3: لعبة النرد وعيدان الثقاب — نظام متوازن تماما ينهار
# ------------------------------------------------------------------
def dice_game(rounds=20, stations_n=5):
    """كل محطة ترمي نردا (1-6)؛ لا تنقل أكثر مما في وعائها.
    المتوقع 3.5 عودا في الدورة؛ الواقع أقل بكثير."""
    bowls = [0] * stations_n
    throughput, inventory = [], []
    for _ in range(rounds):
        for i in range(stations_n):
            roll = random.randint(1, 6)
            if i == 0:
                move = roll
            else:
                move = min(roll, bowls[i - 1])
                bowls[i - 1] -= move
            if i == stations_n - 1:
                throughput.append(move)
            else:
                bowls[i] += move
        inventory.append(sum(bowls))
    return throughput, inventory


tp, inv = dice_game()
cum_tp = [sum(tp[:i + 1]) for i in range(len(tp))]
expected = [3.5 * (i + 1) for i in range(len(tp))]

fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.5))
a1.plot(expected, label=ar("المتوقع: 3.5 في الدورة"), color="#2e86c1")
a1.plot(cum_tp, label=ar("الفعلي التراكمي"), color="#c0392b")
a1.set_xlabel(ar("الدورة"))
a1.set_ylabel(ar("الإنتاج التراكمي (عودا)"))
a1.set_title(ar("الإنتاج الفعلي دون المتوقع"))
a1.legend(fontsize=8)
a2.plot(inv, color="#e67e22")
a2.set_xlabel(ar("الدورة"))
a2.set_ylabel(ar("المخزون (عيدان في الأوعية)"))
a2.set_title(ar("المخزون يتراكم في موجات"))
fig.tight_layout()
fig.savefig(os.path.join(HERE, "toc_fig3_dice_game.png"), dpi=150)
plt.close(fig)

# ------------------------------------------------------------------
# الشكل 4: الطبلة والمخزن والحبل — مخطط تخطيطي
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(9, 4.5))
ax.set_xlim(0, 10)
ax.set_ylim(0, 5)
ax.axis("off")
ax.set_title(ar("الطبلة والمخزن والحبل: الإطلاق يتبع إيقاع القيد"))

def box(x, y, w, h, text, color):
    ax.add_patch(plt.Rectangle((x, y), w, h, facecolor=color,
                               edgecolor="black", linewidth=1.2))
    ax.text(x + w / 2, y + h / 2, ar(text), ha="center", va="center",
            fontsize=11, color="white")

box(0.3, 2.0, 1.6, 1.0, "إطلاق المواد", "#2e86c1")
box(3.0, 2.0, 1.6, 1.0, "غير القيد", "#7f8c8d")
box(5.6, 2.0, 1.6, 1.0, "القيد (الطبلة)", "#c0392b")
box(8.2, 2.0, 1.6, 1.0, "الشحن", "#27ae60")
ax.annotate("", xy=(3.0, 2.5), xytext=(1.9, 2.5),
            arrowprops=dict(arrowstyle="->", lw=1.5))
ax.annotate("", xy=(5.6, 2.5), xytext=(4.6, 2.5),
            arrowprops=dict(arrowstyle="->", lw=1.5))
ax.annotate("", xy=(8.2, 2.5), xytext=(7.2, 2.5),
            arrowprops=dict(arrowstyle="->", lw=1.5))
# الحبل: من القيد عائدا إلى الإطلاق
ax.annotate(ar("الحبل: لا تُطلق إلا بقدر ما يستهلكه القيد"),
            xy=(1.1, 2.0), xytext=(6.4, 0.7),
            arrowprops=dict(arrowstyle="->", lw=1.5,
                            connectionstyle="arc3,rad=0.25"),
            fontsize=10, ha="center")
# المخزن الزمني أمام القيد: فوق صندوق القيد مباشرة، وموصول به
# بخط رأسي حتى يُقرأ على أنه مخزن الحماية الزمني للقيد.
ax.add_patch(plt.Rectangle((5.6, 3.6), 1.6, 0.6, facecolor="#f39c12",
                           edgecolor="black"))
ax.text(6.4, 3.9, ar("المخزن"), ha="center", va="center", fontsize=10)
ax.annotate("", xy=(6.4, 3.0), xytext=(6.4, 3.6),
            arrowprops=dict(arrowstyle="->", lw=1.5, color="#f39c12"))
fig.tight_layout()
fig.savefig(os.path.join(HERE, "toc_fig4_drum_buffer_rope.png"), dpi=150)
plt.close(fig)

# ------------------------------------------------------------------
# الشكل 5: حجم الدفعة — تكلفة التجهيز ضد تكلفة الحمل
# ------------------------------------------------------------------
import math

batch = [i for i in range(1, 201)]
setup = [1200.0 / b for b in batch]      # تكلفة التجهيز للوحدة تنخفض
carrying = [0.06 * b for b in batch]     # تكلفة الحمل للوحدة ترتفع
total = [s + c for s, c in zip(setup, carrying)]
opt = min(range(len(total)), key=lambda i: total[i])

fig, ax = plt.subplots(figsize=(9, 4.5))
ax.plot(batch, setup, label=ar("تكلفة التجهيز للوحدة"), color="#2e86c1")
ax.plot(batch, carrying, label=ar("تكلفة الحمل للوحدة"), color="#e67e22")
ax.plot(batch, total, label=ar("المجموع"), color="#c0392b", linewidth=2)
ax.axvline(batch[opt], color="gray", linestyle="--")
ax.plot(batch[opt], total[opt], "o", color="#c0392b")
# الشرح في منطقة فارغة أعلى المنحنيات مع سهم يشير إلى نقطة الحجم الأمثل.
ax.annotate(ar(f"الحجم الأمثل التقليدي: {batch[opt]}"),
            xy=(batch[opt], total[opt]), xytext=(45, 150),
            fontsize=10,
            arrowprops=dict(arrowstyle="->", lw=1.2, color="#c0392b"))
ax.set_xlabel(ar("حجم الدفعة"))
ax.set_ylabel(ar("التكلفة للوحدة"))
ax.set_title(ar("التسوية التقليدية: ابحث عن أدنى نقطة — والكتاب يبطل المشكلة نفسها"))
ax.legend()
fig.tight_layout()
fig.savefig(os.path.join(HERE, "toc_fig5_ebq_curves.png"), dpi=150)
plt.close(fig)

# ------------------------------------------------------------------
# تقرير نصي: خطوات التركيز الخمس على مثال رقمي
# ------------------------------------------------------------------
print("=== نظرية القيود: خطوات التركيز الخمس ===")
caps = dict(تصميم=12, تجهيز=9, تشغيل=15, دهان=5, تجميع=11, شحن=13)
weak = min(caps, key=caps.get)
print(f"1- حدد: القيد هو {weak} بطاقة {caps[weak]} وحدة/ساعة.")
print("2- استغل: لا تدع الدهان يتوقف أبدا؛ جهز له العمل مسبقا.")
print("3- أخضع: كل المحطات الأخرى تعمل بإيقاع الدهان فقط.")
print("4- ارفع: أضف وردية أو آلة للدهان حين لا يكفي الاستغلال.")
print("5- كرر: حين ينكسر القيد يظهر قيد جديد؛ ابدأ من جديد.")
print(f"لعبة النرد: المتوقع بعد 20 دورة = {expected[-1]:.0f} عودا، "
      f"الفعلي = {cum_tp[-1]} عودا، المخزون النهائي = {inv[-1]} عودا.")
print(f"نزهة هيربي: انتشار الصف النهائي (الأسرع أولا) = "
      f"{fast_first[-1]:.2f} ميل، (هيربي أولا) = {herbie_first[-1]:.2f} ميل.")
print("الأشكال الخمسة حُفظت في نفس المجلد.")
