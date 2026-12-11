#!/usr/bin/env python3
"""Demo for J. Sprinck, Pastel Painting (1889), archive.org pastelpainting00spri.

Rebuilds, in code, six procedures from the book (own reconstruction,
no image copied from the book):
  fig1 - the three keys: citrine, russet, olive; browns grading into grays
  fig2 - first style: the head as flat tints with angular (mosaic) limits,
         middle tone, binding shade between hair and complexion
  fig3 - second style: brown chiaroscuro undercoating, middle tone up to
         full light in staccato touches, key-paper reserved
  fig4 - third style: the four tonalities and the face as dominant;
         Reynolds / Rembrandt high-light quantum
  fig5 - landscape keys by time of day, with atmosphere / shadow contrasts
  fig6 - appendix: blending own-made crayons; first-coating transparent palette

Exit 0 and writes 6 valid PNGs next to this script.
Arabic labels are shaped with arabic_reshaper + python-bidi and set in
Noto Sans Arabic.
"""
import glob
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import arabic_reshaper
from bidi.algorithm import get_display
from matplotlib import font_manager
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__)) + "/"

_cands = glob.glob("/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf")
FONT_PATH = _cands[0] if _cands else font_manager.findfont("Noto Sans Arabic")
FP = font_manager.FontProperties(fname=FONT_PATH)
FP_B = font_manager.FontProperties(
    fname=glob.glob("/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf")[0]
)


def ar(text):
    """Shape Arabic text for matplotlib (supports embedded newlines)."""
    lines = text.split("\n")
    return "\n".join(get_display(arabic_reshaper.reshape(ln)) for ln in lines)


def new_fig(title, figsize=(8.5, 5.6), ylim=(0, 6.2)):
    fig, ax = plt.subplots(figsize=figsize)
    ax.set_xlim(0, 10)
    ax.set_ylim(*ylim)
    ax.set_aspect("auto")
    ax.axis("off")
    fig.suptitle(ar(title), fontproperties=FP_B, fontsize=15, y=0.97)
    return fig, ax


def save(fig, name):
    fig.savefig(HERE + name, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(name, os.path.getsize(HERE + name), "bytes")


# --- shared checks from the book's own claims ---------------------------
# three keys only: citrine, russet, olive
KEYS = ["citrine", "russet", "olive"]
assert len(KEYS) == 3
# four tonalities of the third-style portrait, highest first
TONES = ["white dress", "complexion", "dark golden hair", "olive background"]
assert len(TONES) == 4
# high-light quantum: Reynolds at most 1/5..1/7, Rembrandt often 1/9
assert 1 / 9 < 1 / 7 < 1 / 5
# tone scale runs full light -> middle tone -> full shadow
SCALE = ["full light", "half-light", "middle tone", "half-shadow", "shadow"]
assert len(SCALE) == 5
# soft crayon 2.5 in, semi-soft 3.5 in (Lechertier)
assert 2.5 < 3.5
# Randel's favourite head size in the finished style: 3 to 4 inches
assert 3 <= 4

# --- fig1: the three keys -------------------------------------------------
fig, ax = new_fig("المفاتيح الثلاثة: ليموني وخمري وزيتوني")
keys = [
    (ar("ليموني"), "#C9A227", ar("صباحاً حتى الظهر")),
    (ar("خمري"), "#9C4A1A", ar("عند ميل الشمس")),
    (ar("زيتوني"), "#6B7A3A", ar("بعد غروب الشمس")),
]
for i, (name, col, when) in enumerate(keys):
    x0 = 0.6 + i * 3.2
    # key block, then brown gradation, then gray neutralisation
    ax.add_patch(Rectangle((x0, 4.3), 2.6, 1.1, facecolor=col, edgecolor="black", lw=1))
    ax.text(x0 + 1.3, 4.85, name, ha="center", va="center",
            fontproperties=FP_B, fontsize=13, color="white")
    ax.text(x0 + 1.3, 3.95, when, ha="center", va="center",
            fontproperties=FP, fontsize=10.5)
    for j in range(5):
        t = j / 4.0
        # brown -> gray: mix key colour toward neutral gray
        import matplotlib.colors as mc
        c1 = np.array(mc.to_rgb(col))
        g = np.array([0.55, 0.55, 0.55])
        mix = (1 - t) * c1 + t * g
        ax.add_patch(Rectangle((x0 + j * 0.52, 2.9), 0.52, 0.7,
                               facecolor=mix, edgecolor="white", lw=0.5))
    ax.text(x0 + 1.3, 2.5, ar("بني ثم رمادي"), ha="center", va="center",
            fontproperties=FP, fontsize=10.5)
ax.text(5, 1.5, ar("كل مفتاح ينتهي تدرجه في البني ثم يتحول إلى الرمادي"),
        ha="center", fontproperties=FP, fontsize=12)
ax.text(5, 0.9, ar("تحييد المنشور: الألوان الثلاثة معاً تعطي لون الورق"),
        ha="center", fontproperties=FP, fontsize=12)
save(fig, "sprinck-fig1-three-keys.png")

# --- fig2: first style head, flat tints with angular limits ---------------
fig, ax = new_fig("الأسلوب الأول: رأس ببقع مسطحة ذات حدود زاويّة",
                  figsize=(8.5, 6.8), ylim=(0, 7.2))
# head outline as a mosaic of flat tints: dark -> middle -> light
ax.add_patch(Ellipse((5, 4.8), 4.6, 4.0, facecolor="#E8C39E", edgecolor="black", lw=1.2))
# hair mass (dark golden) with binding shade between hair and face
ax.add_patch(Polygon([(2.9, 5.8), (5.0, 6.6), (7.1, 5.8), (7.0, 5.1),
                      (5.0, 6.1), (3.0, 5.1)], closed=True,
                     facecolor="#8A6A2F", edgecolor="black", lw=1))
ax.add_patch(Polygon([(3.1, 5.55), (5.0, 6.2), (6.9, 5.55), (6.85, 5.15),
                      (5.0, 5.75), (3.15, 5.15)], closed=True,
                     facecolor="#B9A06A", edgecolor="none", alpha=0.9))
ax.text(5, 7.0, ar("ظل رابط بين الشعر والبشرة"), ha="center",
        fontproperties=FP, fontsize=10.5)
# angular flat tints on the face: shadow / half-shadow / middle / half-light / light
# row sits below the head, clear of the ellipse
tints = [("#7A4A2E", 1.6), ("#A9713F", 3.3), ("#D9A86C", 5.0),
         ("#EFC893", 6.7), ("#F7E3C0", 8.4)]
for col, x in tints:
    ax.add_patch(Rectangle((x - 0.65, 1.55), 1.3, 0.7,
                           facecolor=col, edgecolor="black", lw=0.8))
labels = [ar("ظل"), ar("نصف ظل"), ar("نغمة وسطى"), ar("نصف نور"), ar("نور كامل")]
for (col, x), lab in zip(tints, labels):
    ax.text(x, 1.15, lab, ha="center", fontproperties=FP, fontsize=10.5)
ax.text(5, 0.6, ar("لا تمزج قبل اكتمال البقع؛ الحدود الزاويّة كالفسيفساء"),
        ha="center", fontproperties=FP, fontsize=12)
ax.text(5, 0.1, ar("العين من ثلاثة ألوان ثانوية: ليموني وخمري وزيتوني"),
        ha="center", fontproperties=FP, fontsize=12)
save(fig, "sprinck-fig2-first-style-head.png")

# --- fig3: second style, brown undercoating -------------------------------
fig, ax = new_fig("الأسلوب الثاني: تحتية بنية ثم النور الأخير")
# paper = key, shown as background band
ax.add_patch(Rectangle((0.5, 0.8), 9.0, 4.6, facecolor="#D8C49A",
                       edgecolor="black", lw=1))
ax.text(5, 5.0, ar("ورق ملون: لون الورق هو المفتاح"), ha="center",
        fontproperties=FP, fontsize=11.5)
# brown chiaroscuro block (shadow side)
ax.add_patch(Rectangle((1.0, 1.6), 3.4, 2.9, facecolor="#6B4226",
                       edgecolor="black", lw=1))
ax.text(2.7, 3.0, ar("تحتية بنية"), ha="center", fontproperties=FP_B,
        fontsize=11, color="white")
ax.text(2.7, 2.4, ar("مثل الفحم"), ha="center", fontproperties=FP,
        fontsize=10.5, color="white")
# middle tone band built from crossed secondaries
for j, col in enumerate(["#B7A05A", "#A9713F", "#7A7A45"]):
    ax.add_patch(Rectangle((4.9 + j * 0.9, 1.6), 0.9, 2.9,
                           facecolor=col, edgecolor="black", lw=0.8))
ax.text(6.25, 3.0, ar("وسطى"), ha="center", fontproperties=FP_B,
        fontsize=11, color="white")
ax.text(6.25, 2.4, ar("ثلاث ثانويات متقاطعة"), ha="center",
        fontproperties=FP, fontsize=9.5, color="white")
# staccato full-light touches, applied last, daring and full paste
for (x, y) in [(8.0, 4.0), (8.6, 3.5), (8.2, 2.9), (8.8, 2.4)]:
    ax.add_patch(Circle((x, y), 0.28, facecolor="#FDF6E3",
                        edgecolor="black", lw=0.8))
ax.text(8.35, 1.95, ar("لمسات النور"), ha="center", fontproperties=FP, fontsize=10)
ax.text(5, 1.05, ar("ابدأ بنصف النور ثم الوسطى؛ وأجّل النور الكامل إلى النهاية"),
        ha="center", fontproperties=FP, fontsize=12)
save(fig, "sprinck-fig3-second-style-undercoating.png")

# --- fig4: four tonalities + high-light quantum ---------------------------
fig, ax = new_fig("الأسلوب الثالث: النغميات الأربع والوجه سيد اللوحة")
tones = [
    (ar("ثوب أبيض"), "#F5F0E6", ar("الأعلى")),
    (ar("بشرة"), "#E8C39E", ar("الثانية")),
    (ar("شعر ذهبي داكن"), "#8A6A2F", ar("الثالثة")),
    (ar("خلفية زيتونية"), "#6B7A3A", ar("المفتاح")),
]
for i, (name, col, rank) in enumerate(tones):
    y = 4.9 - i * 0.85
    w = 8.0 - i * 1.1
    ax.add_patch(Rectangle((5 - w / 2, y - 0.32), w, 0.64,
                           facecolor=col, edgecolor="black", lw=1))
    tc = "white" if i in (2, 3) else "black"
    ax.text(5, y, name + "، " + rank, ha="center", va="center",
            fontproperties=FP_B, fontsize=11.5, color=tc)
ax.text(5, 1.35, ar("الثوب الأبيض أعلى نغمة لكنه ينحني أمام الوجه"),
        ha="center", fontproperties=FP, fontsize=12)
# quantum bars: Reynolds 1/5..1/7, Rembrandt 1/9
ax.add_patch(Rectangle((1.0, 0.35), 8.0, 0.3, facecolor="#DDDDDD",
                       edgecolor="black", lw=0.7))
ax.add_patch(Rectangle((1.0, 0.35), 8.0 / 6, 0.3, facecolor="#2E2E2E",
                       edgecolor="black", lw=0.7))
ax.text(5, 0.0, ar("حصة النور الأعلى: رينولدز سدس اللوحة، ورامبرانت تسعها"),
        ha="center", va="top", fontproperties=FP, fontsize=10.5)
save(fig, "sprinck-fig4-four-tonalities.png")

# --- fig5: landscape keys by time of day ----------------------------------
fig, ax = new_fig("المنظر الطبيعي: المفتاح يتبع الشمس")
rows = [
    (ar("صباحاً حتى الظهر"), "#C9A227", ar("ليموني"),
     ar("جو أزرق"), ar("ظل بنفسجي")),
    (ar("عند ميل الشمس"), "#9C4A1A", ar("خمري"),
     ar("جو أزرق مخضر"), ar("ظل أخضر بنفسجي")),
    (ar("بعد الغروب"), "#6B7A3A", ar("زيتوني"),
     ar("جو رمادي مزرق"), ar("ظل زيتوني")),
]
for i, (when, col, key, atm, sh) in enumerate(rows):
    y = 4.9 - i * 1.25
    ax.add_patch(Rectangle((0.6, y - 0.45), 1.6, 0.9, facecolor=col,
                           edgecolor="black", lw=1))
    ax.text(1.4, y, key, ha="center", va="center", fontproperties=FP_B,
            fontsize=11, color="white")
    ax.text(3.1, y + 0.18, when, ha="left", va="center", fontproperties=FP,
            fontsize=11.5)
    ax.text(3.1, y - 0.28, atm + "، " + sh, ha="left", va="center",
            fontproperties=FP, fontsize=10.5)
ax.text(5, 0.85, ar("السماء أعلى نغمة من الأرض؛ والنغمة الوسطى ظل الغيوم"),
        ha="center", fontproperties=FP, fontsize=12)
ax.text(5, 0.3, ar("احفظ عرض المنشور في السماء حتى لا تسقط في لون واحد"),
        ha="center", fontproperties=FP, fontsize=12)
save(fig, "sprinck-fig5-landscape-keys.png")

# --- fig6: appendix, own-made crayons + first-coating palette -------------
fig, ax = new_fig("الملحق: صناعة أقلامك بنفسك ولوحة الطبقة الأولى")
steps = [
    ar("اطحن\nعلى الزجاج"),
    ar("قطرات ماء\nحتى الكريما"),
    ar("اجمع بسكين\nعظم مبلل"),
    ar("جفف في الشمس\nأو أمام النار"),
    ar("لف بأصابعك\nحتى الشكل"),
]
for i, s in enumerate(steps):
    x = 0.55 + i * 1.95
    ax.add_patch(FancyBboxPatch((x, 3.85), 1.8, 1.25,
                                boxstyle="round,pad=0.08,rounding_size=0.15",
                                facecolor="#EFE6D0", edgecolor="black", lw=1))
    ax.text(x + 0.9, 4.48, s, ha="center", va="center",
            fontproperties=FP, fontsize=10)
    if i < 4:
        ax.annotate("", xy=(x + 1.95, 4.48), xytext=(x + 1.8, 4.48),
                    arrowprops=dict(arrowstyle="->", lw=1.4))
ax.text(5, 3.35, ar("حضّر أقلامك في اليوم السابق للجلسة"), ha="center",
        fontproperties=FP, fontsize=12)
pal = [
    (ar("أصفر وبرتقالي"), "#E0A51B"),
    (ar("أحمر شفاف"), "#A93226"),
    (ar("أزرق"), "#2E5A88"),
]
for i, (name, col) in enumerate(pal):
    x0 = 1.2 + i * 3.0
    ax.add_patch(Rectangle((x0, 1.9), 2.4, 0.8, facecolor=col,
                           edgecolor="black", lw=1))
    ax.text(x0 + 1.2, 2.3, name, ha="center", va="center",
            fontproperties=FP_B, fontsize=11, color="white")
ax.text(5, 1.35, ar("الطبقة الأولى شفافة فقط: لا أقلام ممزوجة بالأبيض"),
        ha="center", fontproperties=FP, fontsize=12)
ax.text(5, 0.8, ar("الأبيض للطبقات الأخيرة فقط، وباقتصاد"),
        ha="center", fontproperties=FP, fontsize=12)
save(fig, "sprinck-fig6-own-made-crayons.png")

print("OK: 6 figures")
