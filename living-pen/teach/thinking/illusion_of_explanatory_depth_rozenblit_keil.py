"""وهم عمق التفسير — روزنبلت وكايل (2002): عرض تنفيذي.

كل الأرقام في هذا الملف مأخوذة من جداول الورقة نفسها (الجداول 1 و2 و6 و7
والجدول 3 للانحدار)، لا من أي مصدر آخر، ولا توجد هنا قيم مخترعة:
- متوسطات التقييم الذاتي في الدراسة 2 (الجدول 1): T1=3.89، T2=3.10،
  T3=2.49، T4=2.62، والتقييمان المستقلان 2.72 و2.44.
- فرط الثقة (T1-T2) عبر المجالات (الجدول 7): الأجهزة 0.918، الظواهر
  الطبيعية 0.860، السرديات 0.351، الحقائق 0.291، الإجراءات -0.173.
- متوسطات الإحراج (الجدول 2): الأجهزة 2.73، الحقائق 3.37، الإجراءات
  3.52، الظواهر الطبيعية 3.69، السرديات 4.44؛ والارتباط مع فرط الثقة
  r=-0.185 غير دال.
- الدراسة 12أ: النموذج يفسّر 77.7% من تباين الثقة الأولية
  (adjusted R2=0.777) بثلاثة متنبئات: نسبة المرئي/المخفي (بيتا 0.698)،
  عدد الأسماء المعروفة للأجزاء (بيتا 0.321)، نسبة المعروف/الكلي
  (بيتا 0.215). الألفة والتعقيد غير دالين بعد ضبط غيرهما.
- الدراسة 12ب: نسبة المرئي/المخفي وحدها تتنبأ بفرط الثقة
  (بيتا 0.687)؛ والارتباطات من الرتبة الأولى مع فرط الثقة (الجدول 6):
  مرئي/مخفي 0.687، ميكانيكي/كهربائي 0.565، معروف/كلي 0.493،
  الألفة 0.426، عدد الأجزاء -0.378، الأسماء المعروفة -0.089.

ينتج السكربت 5 أشكال PNG في المجلد نفسه ويخرج برمز 0.
"""

import os

import arabic_reshaper
import matplotlib
from bidi.algorithm import get_display

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

# --- تشكيل النص العربي (QA98 D1) ---
# يعرض matplotlib الحروف العربية منفصلة وبترتيب بصري معكوس ما لم تُشكَّل
# أولًا؛ لذا تُمرَّر كل سلسلة عربية عبر arabic_reshaper + python-bidi
# سطرًا سطرًا (السطور بلا عربية تُترك كما هي، كـ "T1" و"β = 0.698").
# ملاحظة اتجاهية: نطاق الأرقام "1-7" ينقلب عرضه إلى "7-1" داخل جملة
# عربية، لذلك تُصاغ النطاقات كلامًا ("من 1 إلى 7") لا بشرطة بين رقمين.
# الخط: Noto Sans Arabic للعربية، وDejaVu Sans بديلًا للحروف اللاتينية
# والرموز (= وβ و—) التي لا يغطيها الخط العربي.
def ar(text):
    out = []
    for line in str(text).split("\n"):
        if any("\u0600" <= ch <= "\u06FF" for ch in line):
            out.append(get_display(arabic_reshaper.reshape(line)))
        else:
            out.append(line)
    return "\n".join(out)


# ألوان ثابتة محايدة لكل الأشكال
C_MAIN = "#7a1f2b"      # قرميدي داكن — منحنى التفسير
C_OTHER = "#2e5f7a"     # أزرق مائل — مقارنات
C_GREY = "#8a8a8a"
C_LIGHT = "#d9a441"     # كهرماني — تمييز

plt.rcParams.update({"font.size": 11, "axes.spines.top": False,
                     "axes.spines.right": False,
                     "font.family": ["Noto Sans Arabic", "DejaVu Sans"]})


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print("wrote", path, os.path.getsize(path), "bytes")
    return path


# --- الشكل 1: هبوط التقييم الذاتي بعد محاولة التفسير (الجدول 1) ---
def fig1():
    times = ["T1\nقبل الشرح", "T2\nبعد الشرح", "T3\nبعد السؤال\nالتشخيصي",
             "T4\nبعد قراءة\nالخبير"]
    self_means = [3.89, 3.10, 2.49, 2.62]
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.plot(range(4), self_means, "o-", color=C_MAIN, lw=2.5, ms=8,
            label=ar("التقييم الذاتي (الدراسة 2)"))
    for x, y in zip(range(4), self_means):
        ax.annotate(f"{y:.2f}", (x, y), textcoords="offset points",
                    xytext=(0, 10), ha="center", fontsize=11)
    ax.axhline(2.72, color=C_OTHER, ls="--", lw=1.5,
               label=ar("تقييم مستقل قبل قراءة الخبير = 2.72"))
    ax.axhline(2.44, color=C_LIGHT, ls=":", lw=2,
               label=ar("تقييم مستقل بعد قراءة الخبير = 2.44"))
    ax.set_xticks(range(4))
    ax.set_xticklabels([ar(t) for t in times])
    ax.set_ylabel(ar("متوسط التقييم على مقياس من 1 إلى 7"))
    ax.set_ylim(1.5, 4.5)
    ax.set_title(ar("الشكل 1 — الهبوط بعد الشرح\nالتقييم الذاتي يقترب من حكم المحكمين"),
                 fontsize=11)
    ax.legend(fontsize=9, loc="lower left")
    ax.grid(axis="y", alpha=0.3)
    return save(fig, "illusion_of_explanatory_depth_fig1_self_ratings.png")


# --- الشكل 2: فرط الثقة عبر المجالات (الجدول 7) ---
def fig2():
    domains = ["الأجهزة", "ظواهر\nطبيعية", "سرديات\n(حبكات أفلام)", "حقائق\n(عواصم)", "إجراءات"]
    over = [0.918, 0.860, 0.351, 0.291, -0.173]
    colors = [C_MAIN if v > 0.8 else C_OTHER if v > 0 else C_GREY for v in over]
    fig, ax = plt.subplots(figsize=(8, 4.6))
    bars = ax.bar([ar(d) for d in domains], over, color=colors, width=0.6)
    ax.axhline(0, color="black", lw=1)
    for b, v in zip(bars, over):
        ax.annotate(f"{v:+.3f}", (b.get_x() + b.get_width() / 2, v),
                    textcoords="offset points",
                    xytext=(0, 6 if v >= 0 else -16), ha="center", fontsize=11)
    ax.set_ylabel(ar("فرط الثقة = متوسط T1 - متوسط T2"))
    ax.set_ylim(-0.45, 1.15)
    ax.set_title(ar("الشكل 2 — الوهم تفسيري لا عام\nالأجهزة والطبيعة تهبطان والإجراءات لا تهبط"),
                 fontsize=11)
    ax.grid(axis="y", alpha=0.3)
    return save(fig, "illusion_of_explanatory_depth_fig2_domains.png")


# --- الشكل 3: الرغبة الاجتماعية لا تفسّر الوهم (الجدول 2 مقابل الجدول 7) ---
def fig3():
    domains = ["الأجهزة", "الحقائق", "الإجراءات", "ظواهر طبيعية", "السرديات"]
    embarrass = [2.73, 3.37, 3.52, 3.69, 4.44]
    over = [0.918, 0.291, -0.173, 0.860, 0.351]
    # تسمية "الأجهزة" (أعلى نقطة يسارًا) أسفل النقطة لا فوقها (QA98 D3)،
    # حتى لا تلامس خط العنوان؛ بقية التسميات فوق نقاطها كالمعتاد.
    offsets = [(-8, -16), (8, 6), (8, 6), (8, 6), (8, 6)]
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.scatter(embarrass, over, s=140, color=C_MAIN, zorder=3)
    for x, y, d, off in zip(embarrass, over, domains, offsets):
        ax.annotate(ar(d), (x, y), textcoords="offset points", xytext=off,
                    fontsize=10)
    ax.axhline(0, color="black", lw=0.8)
    ax.set_xlabel(ar("متوسط الإحراج من الاعتراف بالجهل (الرغبة الاجتماعية) — مقياس من 1 إلى 7"))
    ax.set_ylabel(ar("فرط الثقة (T1-T2)"))
    ax.set_title(ar("الشكل 3 — النمط معكوس\nأعلى إحراج (السرديات) مع أقل وهم"),
                 fontsize=11)
    ax.grid(alpha=0.3)
    return save(fig, "illusion_of_explanatory_depth_fig3_desirability.png")


# --- الشكل 4: ما يتنبأ بالثقة الأولية (الدراسة 12أ، الجدول 3) ---
def fig4():
    names = ["نسبة الأجزاء\nالمرئية/المخفية", "عدد أسماء\nالأجزاء المعروفة",
             "نسبة المعروف\nإلى الكلي"]
    betas = [0.698, 0.321, 0.215]
    fig, ax = plt.subplots(figsize=(8, 4.6))
    bars = ax.barh([ar(n) for n in names[::-1]], betas[::-1],
                   color=[C_LIGHT, C_OTHER, C_MAIN], height=0.55)
    for b, v in zip(bars, betas[::-1]):
        ax.annotate(f"β = {v:.3f}", (v, b.get_y() + b.get_height() / 2),
                    textcoords="offset points", xytext=(6, 0),
                    va="center", fontsize=11)
    ax.set_xlim(0, 0.85)
    ax.set_xlabel(ar("معامل بيتا المعياري في التنبؤ بالثقة الأولية T1"))
    ax.set_title(ar("الشكل 4 — الثقة الأولية\nالوضوح المرئي أولًا (R² المعدلة = 0.777)"),
                 fontsize=11)
    ax.grid(axis="x", alpha=0.3)
    return save(fig, "illusion_of_explanatory_depth_fig4_regression_12a.png")


# --- الشكل 5: ارتباطات فرط الثقة من الرتبة الأولى (الجدول 6) ---
def fig5():
    names = ["مرئي/مخفي", "ميكانيكي/\nكهربائي", "معروف/كلي",
             "الألفة", "عدد الأجزاء", "الأسماء المعروفة"]
    corr = [0.687, 0.565, 0.493, 0.426, -0.378, -0.089]
    colors = [C_MAIN if v > 0.6 else C_OTHER if v > 0 else C_GREY for v in corr]
    fig, ax = plt.subplots(figsize=(8, 4.6))
    bars = ax.bar([ar(n) for n in names], corr, color=colors, width=0.6)
    ax.axhline(0, color="black", lw=1)
    for b, v in zip(bars, corr):
        ax.annotate(f"{v:+.3f}", (b.get_x() + b.get_width() / 2, v),
                    textcoords="offset points",
                    xytext=(0, 6 if v >= 0 else -16), ha="center", fontsize=10)
    # فرط الثقة هنا هو T1-T2 كما يعرّفه الدرس والكود (QA98 D5)؛
    # الصيغة السابقة (T1-T3) كانت الهبوط الكلي لا فرط الثقة.
    ax.set_ylabel(ar("الارتباط مع فرط الثقة (T1-T2)"))
    ax.set_ylim(-0.55, 0.85)
    ax.set_title(ar("الشكل 5 — أقوى ارتباط بفرط الثقة\nكم من الآلية تراه بعينك"),
                 fontsize=11)
    ax.grid(axis="y", alpha=0.3)
    return save(fig, "illusion_of_explanatory_depth_fig5_correlations_12b.png")


# --- أداة الفحص: بروتوكول الورقة كدالة قابلة للتنفيذ ---
def ioed_probe(ratings):
    """يطبق بروتوكول الدراسات 1-4 على قائمة تقييمات [T1, T2, T3, T4].

    يعيد قاموسًا فيه فرط الثقة (T1-T2)، والهبوط الكلي (T1-T3)،
    وحكمًا لفظيًا بالمعايرة. لا يقدّر شيئًا: إن نقصت قيمة أثار خطأً.
    """
    if len(ratings) != 4:
        raise ValueError("يلزم بالضبط 4 تقييمات: T1 وT2 وT3 وT4")
    t1, t2, t3, t4 = (float(r) for r in ratings)
    for r in (t1, t2, t3, t4):
        if not 1.0 <= r <= 7.0:
            raise ValueError("كل تقييم يجب أن يكون بين 1 و7")
    overconfidence = round(t1 - t2, 3)
    total_drop = round(t1 - t3, 3)
    recalibrated = abs(t4 - t3) < 0.5
    if overconfidence >= 0.9:
        verdict = "وهم قوي بمستوى الأجهزة في الورقة (>=0.9)"
    elif overconfidence >= 0.3:
        verdict = "وهم متوسط بمستوى الحقائق/السرديات"
    elif overconfidence > 0:
        verdict = "وهم ضعيف"
    else:
        verdict = "لا وهم: معايرة سليمة بمستوى الإجراءات"
    return {"overconfidence_T1_T2": overconfidence,
            "total_drop_T1_T3": total_drop,
            "recalibrated_T4_near_T3": recalibrated,
            "verdict": verdict}


def main():
    paths = [fig1(), fig2(), fig3(), fig4(), fig5()]
    # تحقق سريع من أداة الفحص على متوسطات الجدول 1 (الدراسة 2)
    demo = ioed_probe([3.89, 3.10, 2.49, 2.62])
    print("probe on Table 1 means:", demo)
    assert demo["overconfidence_T1_T2"] == 0.79, demo
    assert demo["total_drop_T1_T3"] == 1.40, demo
    assert all(os.path.getsize(p) > 0 for p in paths)
    print("OK: 5 figures, probe verified")


if __name__ == "__main__":
    main()
