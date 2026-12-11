"""Demo for Ken Hultgren, The Art of Animal Drawing (Wave 10, W10-39).

Draws the book's key techniques with matplotlib:
  fig1 - construction from simplified skeleton (spine as rubber hose,
         rib cage, skull, scapula, leg pivot points)
  fig2 - line of action, arcs and overlapping action (gallop cycle)
  fig3 - squash & stretch / impact (rabbit take-off + ball analogy)
  fig4 - mood and feeling (same dog: tense / cowering / lazy)
  fig5 - caricature by exaggeration + composition lines (grouping)
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Ellipse, Circle, FancyArrowPatch, Polygon

import arabic_reshaper
from bidi.algorithm import get_display
from matplotlib import font_manager as _fm
for _p in ("/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
           "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"):
    if os.path.exists(_p):
        _fm.fontManager.addfont(_p)
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]  # DejaVu covers ASCII punctuation/symbols Noto Sans Arabic lacks


def ar(text):
    """Shape Arabic text (reshaper + bidi) so matplotlib renders it readably."""
    return get_display(arabic_reshaper.reshape(text))

OUT = os.path.dirname(os.path.abspath(__file__))


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def horse_body(ax, x0, y0, scale=1.0, stretch=1.0, squash=1.0,
               neck_angle=-35, head_down=0.0, color="#8a5a2b"):
    """Stylised horse built from Hultgren's units: rib cage, spine hose,
    neck, skull, four legs with pivot dots. stretch>1 elongates the body
    (gallop), squash<1 bunches it (take-off / landing)."""
    # spine: rubber-hose curve from tail to withers
    t = np.linspace(0, 1, 60)
    spine_x = x0 + t * 3.0 * scale * stretch
    spine_y = y0 + 0.35 * scale * squash * np.sin(t * np.pi) + 0.15 * scale
    ax.plot(spine_x, spine_y, color=color, lw=3, solid_capstyle="round")
    # rib cage ellipse
    ax.add_patch(Ellipse((x0 + 1.5 * scale * stretch, y0 + 0.1 * scale),
                         2.2 * scale * stretch, 1.3 * scale * squash,
                         angle=0, facecolor=color, alpha=0.55, ec="none"))
    # hindquarter + shoulder masses
    ax.add_patch(Circle((x0 + 0.35 * scale, y0 + 0.15 * scale),
                        0.62 * scale, facecolor=color, alpha=0.75, ec="none"))
    ax.add_patch(Circle((x0 + 2.65 * scale * stretch, y0 + 0.2 * scale),
                        0.58 * scale, facecolor=color, alpha=0.75, ec="none"))
    # neck + skull
    a = np.deg2rad(neck_angle)
    nx = x0 + 2.9 * scale * stretch + 1.1 * scale * np.cos(a)
    ny = y0 + 0.3 * scale + 1.1 * scale * np.sin(a) + head_down
    ax.plot([x0 + 2.9 * scale * stretch, nx], [y0 + 0.3 * scale, ny],
            color=color, lw=7, solid_capstyle="round")
    ax.add_patch(Ellipse((nx + 0.25 * scale, ny + 0.1 * scale),
                         0.85 * scale, 0.42 * scale, angle=neck_angle,
                         facecolor=color, ec="none"))
    # ear
    ax.plot([nx + 0.1 * scale, nx + 0.05 * scale],
            [ny + 0.3 * scale, ny + 0.62 * scale], color=color, lw=3)
    # legs: two-segment with pivot dots (shoulder/hip, knee, fetlock)
    def leg(hx, hy, reach, lift):
        knee = (hx + reach * 0.45, hy - 0.75 * scale + lift)
        foot = (hx + reach, hy - 1.5 * scale + lift * 0.4)
        ax.plot([hx, knee[0], foot[0]], [hy, knee[1], foot[1]],
                color=color, lw=3, solid_capstyle="round")
        for p in [(hx, hy), knee, foot]:
            ax.plot(*p, "o", ms=4, color="#3b2314")
    leg(x0 + 2.7 * scale * stretch, y0 - 0.2 * scale, 0.55 * scale, 0.25 * scale)
    leg(x0 + 2.35 * scale * stretch, y0 - 0.2 * scale, -0.5 * scale, 0.1 * scale)
    leg(x0 + 0.45 * scale, y0 - 0.2 * scale, -0.55 * scale, 0.35 * scale)
    leg(x0 + 0.15 * scale, y0 - 0.2 * scale, 0.6 * scale, 0.05 * scale)
    # tail
    ax.plot([x0, x0 - 0.55 * scale], [y0 + 0.25 * scale, y0 - 0.45 * scale],
            color=color, lw=3, solid_capstyle="round")


def fig1_construction():
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.set_title(ar("1 - البناء من الهيكل المبسّط: العمود خرطوم مطاطي، القفص صندوق، نقاط ارتكاز"),
                 fontsize=12)
    # step 1: spine hose
    ax.plot([1, 4], [4, 4.3], color="#888", lw=2, ls="--")
    ax.annotate(ar("العمود الفقري خرطوم مطاطي\nيتدرج نحو الذيل"), (2.5, 4.3),
                xytext=(1.2, 5.0), fontsize=9,
                arrowprops=dict(arrowstyle="->", color="#888"))
    # step 2: rib cage + skull + scapula on the same animal
    horse_body(ax, 6.0, 2.2, scale=0.9, stretch=1.0)
    ax.add_patch(Ellipse((7.35, 2.3), 2.0, 1.15, facecolor="none",
                         ec="#c0392b", lw=2, ls="--"))
    ax.annotate(ar("القفص الصدري: ابنِ عليه"), (7.35, 2.3), xytext=(7.0, 0.6),
                fontsize=9, color="#c0392b",
                arrowprops=dict(arrowstyle="->", color="#c0392b"))
    ax.annotate(ar("لوح الكتف: تجويف عظم العضد"), (8.6, 2.5), xytext=(8.8, 4.6),
                fontsize=9, arrowprops=dict(arrowstyle="->"))
    ax.annotate(ar("قسّم الرأس بخط وسطي\nوالعين ليست أمامية جدًا"), (9.6, 3.6),
                xytext=(9.8, 5.0), fontsize=9,
                arrowprops=dict(arrowstyle="->"))
    ax.set_xlim(0, 12); ax.set_ylim(0, 5.6)
    ax.set_aspect("equal"); ax.axis("off")
    return save(fig, "hultgren_fig1_construction.png")


def fig2_action():
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.set_title(ar("2 - خط الحركة والأقواس والحركة المتداخلة: دورة العدو (كانتر)"),
                 fontsize=12)
    # ground arc path
    xs = np.linspace(0.5, 10.5, 100)
    ax.plot(xs, 0.55 + 0.35 * np.sin(xs / 10.5 * np.pi), color="#999",
            lw=1.5, ls=":")
    ax.annotate(ar("مسار القوس: كل جزء يدور حول نقطة ارتكاز متحركة"),
                (5.5, 1.3), fontsize=9, color="#555")
    # three gallop phases
    horse_body(ax, 0.6, 2.6, scale=0.55, stretch=1.25, neck_angle=-25)
    ax.annotate(ar("دفع: الرجل الخلفية اليمنى\nوالأمامية اليسرى تدفعان"), (0.6, 4.6),
                fontsize=8.5)
    horse_body(ax, 4.0, 2.9, scale=0.55, stretch=1.45, neck_angle=-45)
    ax.annotate(ar("تمدد كامل في الهواء"), (4.6, 4.6), fontsize=8.5)
    horse_body(ax, 7.6, 2.6, scale=0.55, stretch=0.9, squash=0.85,
               neck_angle=-15, head_down=-0.15)
    ax.annotate(ar("هبوط: الرجل الأمامية\nتتحمل الوزن أولًا"), (7.8, 4.6), fontsize=8.5)
    # line of action through all three
    lx = np.linspace(0.8, 10.2, 100)
    ax.plot(lx, 3.6 + 0.5 * np.sin((lx - 0.8) / 9.4 * np.pi * 1.2),
            color="#c0392b", lw=2.5)
    ax.annotate(ar("خط حركة واحد يمر عبر المراحل الثلاث"),
                (5.5, 5.2), fontsize=9, color="#c0392b")
    ax.set_xlim(0, 11); ax.set_ylim(0, 5.75)
    ax.set_aspect("equal"); ax.axis("off")
    return save(fig, "hultgren_fig2_action_analysis.png")


def fig3_squash():
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    fig.suptitle(ar("3 - الانضغاط والتمدد والاصطدام: الأرنب ينطلق والكرة ترتد"),
                 fontsize=12)
    ax = axes[0]
    ax.set_title(ar("أرنب: يتضاعف طوله ممدودًا، ويتكتل منطلقًا"))
    # bunched rabbit (take-off)
    ax.add_patch(Ellipse((2.2, 2.0), 1.6, 1.5, facecolor="#7a5c3e", ec="none"))
    ax.add_patch(Circle((3.0, 2.6), 0.55, facecolor="#7a5c3e", ec="none"))
    ax.plot([2.9, 2.7], [3.1, 3.9], color="#7a5c3e", lw=3)
    ax.plot([3.1, 3.3], [3.1, 3.9], color="#7a5c3e", lw=3)
    ax.annotate(ar("تكتل الانطلاق"), (2.2, 3.6), fontsize=9)
    # stretched rabbit (airborne)
    ax.add_patch(Ellipse((7.0, 2.0), 3.4, 0.9, facecolor="#a98052", ec="none"))
    ax.add_patch(Circle((8.9, 2.25), 0.5, facecolor="#a98052", ec="none"))
    ax.plot([8.8, 8.6], [2.7, 3.4], color="#a98052", lw=3)
    ax.plot([9.0, 9.2], [2.7, 3.4], color="#a98052", lw=3)
    ax.annotate(ar("تمدد في الهواء:\nضعف الطول"), (7.0, 3.3), fontsize=9)
    ax.annotate("", xy=(9.6, 2.0), xytext=(4.0, 2.0),
                arrowprops=dict(arrowstyle="->", lw=2, color="#c0392b"))
    ax.set_xlim(0, 10.5); ax.set_ylim(0.5, 4.4)
    ax.set_aspect("equal"); ax.axis("off")
    ax = axes[1]
    ax.set_title(ar("كرة مطاطية: تتمدد ساقطة، وتنضغط مصطدمة"))
    for i, (cx, w, h, lab) in enumerate([(2, 1.0, 1.5, ar("سقوط:\nتمدد")),
                                        (5, 1.5, 0.7, ar("اصطدام:\nانضغاط")),
                                        (8, 1.1, 1.2, ar("ارتداد:\nتمدد أقل"))]):
        ax.add_patch(Ellipse((cx, 1.6), w, h, facecolor="#c0392b",
                             alpha=0.7, ec="none"))
        ax.text(cx, 0.30, lab, ha="center", fontsize=9, va="top")
    ax.plot([0.5, 9.5], [0.9, 0.9], color="#333", lw=2)
    ax.text(5, 3.4, ar("الجسم الحي يفعل مثل الكرة:\nالرجلان أول من يمتص الصدمة، ثم ينعكس الجسم"),
            ha="center", fontsize=9)
    ax.set_xlim(0, 10); ax.set_ylim(-0.35, 4)
    ax.set_aspect("equal"); ax.axis("off")
    return save(fig, "hultgren_fig3_squash_stretch.png")


def dog(ax, x0, y0, scale, mood, color="#5b4636"):
    """Same dog, three moods. mood: tense / cower / lazy."""
    if mood == "tense":      # low on hindquarters, ears/tail up, neck stretched
        body_y, neck_a, ear, tail_a = y0, -20, 0.55, 0.5
        back = 0.12
    elif mood == "cower":    # head low, attention up, rear dropped, tail between legs
        body_y, neck_a, ear, tail_a = y0 - 0.25, -65, 0.25, -0.45
        back = -0.25
    else:                    # lazy: droop everywhere, head resting
        body_y, neck_a, ear, tail_a = y0 - 0.15, -75, 0.1, -0.1
        back = -0.1
    ax.add_patch(Ellipse((x0 + 1.5 * scale, body_y), 2.4 * scale, 1.0 * scale,
                         facecolor=color, alpha=0.8, ec="none"))
    a = np.deg2rad(neck_a)
    hx = x0 + 2.6 * scale + 0.8 * scale * np.cos(a)
    hy = body_y + 0.8 * scale * np.sin(a)
    ax.plot([x0 + 2.6 * scale, hx], [body_y + 0.2 * scale, hy],
            color=color, lw=6, solid_capstyle="round")
    ax.add_patch(Ellipse((hx + 0.3 * scale, hy), 0.8 * scale, 0.45 * scale,
                         angle=neck_a, facecolor=color, ec="none"))
    ax.plot([hx, hx - 0.05 * scale], [hy + 0.2 * scale, hy + ear],
            color=color, lw=3)
    # tail
    ax.plot([x0 + 0.3 * scale, x0 + 0.3 * scale - 0.5 * scale],
            [body_y + 0.3 * scale, body_y + 0.3 * scale + tail_a],
            color=color, lw=3, solid_capstyle="round")
    # legs: tense = braced, cower = dropped rear, lazy = folded
    leg_h = 0.9 * scale if mood != "lazy" else 0.45 * scale
    for lx in (x0 + 0.7 * scale, x0 + 1.1 * scale, x0 + 2.1 * scale,
               x0 + 2.5 * scale):
        ax.plot([lx, lx + (0.15 * scale if mood == "tense" else 0)],
                [body_y - 0.4 * scale, body_y - 0.4 * scale - leg_h],
                color=color, lw=3, solid_capstyle="round")


def fig4_mood():
    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.set_title(ar("4 - المزاج والشعور: نفس الكلب في ثلاث حالات — الموقف نفسه هو المعنى"),
                 fontsize=12)
    dog(ax, 0.3, 2.4, 1.0, "tense")
    ax.text(1.8, 4.6, ar("متوتر: منخفض على خلفيته\nأذنان وذيل مرفوعان، رقبة ممدودة\nبياض العين ظاهر"), ha="center", fontsize=9)
    dog(ax, 4.3, 2.4, 1.0, "cower")
    ax.text(5.8, 4.6, ar("خاضع: رأس منخفض وانتباه لأعلى\nخلفية ساقطة، ذيل بين الرجلين"), ha="center", fontsize=9)
    dog(ax, 8.3, 2.4, 1.0, "lazy")
    ax.text(9.8, 4.6, ar("كسول مرتاح: كل شيء متدلٍّ\nالرأس مستند، الذيل يتمايل ببطء"), ha="center", fontsize=9)
    ax.text(5.5, 0.6, ar("اختبر وضعيتك: هل ينقل المعنى في الصورة الظلية؟ هل التكوين واضح؟ كيف تجعله أقوى؟"),
            ha="center", fontsize=9, color="#555")
    ax.set_xlim(0, 11.5); ax.set_ylim(0, 5.2)
    ax.set_aspect("equal"); ax.axis("off")
    return save(fig, "hultgren_fig4_mood.png")


def fig5_caricature():
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    fig.suptitle(ar("5 - الكاريكاتير بالمبالغة والتكوين في تجميع الحيوانات"),
                 fontsize=12)
    ax = axes[0]
    ax.set_title(ar("بالغ في السمة المميزة وحدها"))
    # dachshund: exaggerated length
    ax.add_patch(Ellipse((2.5, 2.2), 3.6, 0.8, facecolor="#6b4a2f", ec="none"))
    ax.add_patch(Ellipse((4.5, 2.35), 0.9, 0.4, angle=-15, facecolor="#6b4a2f", ec="none"))
    ax.text(2.5, 3.3, ar("كلب ألماني قصير: طول الجسم\n+ رأس مدبب + أذنان طويلتان"), ha="center", fontsize=9)
    # bulldog: exaggerated chest + jaw
    ax.add_patch(Circle((8.0, 2.0), 1.0, facecolor="#8a5a2b", ec="none"))
    ax.add_patch(Ellipse((9.2, 2.0), 0.9, 0.7, facecolor="#8a5a2b", ec="none"))
    ax.text(8.4, 3.5, ar("بولدوغ: صدر ضخم\nرجلان مقوستان، فك هائل"), ha="center", fontsize=9)
    ax.text(5.5, 0.7, ar("ضع الأنواع المتضادة معًا: كل واحد يبرز الآخر"),
            ha="center", fontsize=9, color="#555")
    ax.set_xlim(0, 11); ax.set_ylim(0, 4.2)
    ax.set_aspect("equal"); ax.axis("off")
    ax = axes[1]
    ax.set_title(ar("تكوين المجموعة: عمودي × أفقي × قطري"))
    # two horses + deer composition skeleton
    horse_body(ax, 0.5, 2.0, scale=0.5, stretch=1.1, neck_angle=-30)
    horse_body(ax, 5.0, 1.6, scale=0.55, stretch=1.0, neck_angle=-50)
    ax.plot([1.0, 1.0], [0.6, 4.4], color="#c0392b", lw=2, ls="--")
    ax.text(1.0, 4.6, ar("عمودي يمسك الصورة"), fontsize=8.5, color="#c0392b", ha="center")
    ax.plot([0.5, 9.5], [3.9, 2.2], color="#2471a3", lw=2, ls="--")
    ax.text(8.6, 3.6, ar("قطري: خط حركة"), fontsize=8.5, color="#2471a3")
    ax.plot([0.5, 9.5], [1.0, 1.0], color="#1e8449", lw=2, ls="--")
    ax.text(5.0, 0.35, ar("أفقي: الأرض تثبّت"), fontsize=8.5, color="#1e8449", ha="center")
    ax.set_xlim(0, 10); ax.set_ylim(0, 5.0)
    ax.set_aspect("equal"); ax.axis("off")
    return save(fig, "hultgren_fig5_caricature_composition.png")


def main():
    paths = [fig1_construction(), fig2_action(), fig3_squash(),
             fig4_mood(), fig5_caricature()]
    print("=== HULTGREN DEMO VERIFICATION ===")
    print("figures:", len(paths))
    ok = True
    for p in paths:
        size = os.path.getsize(p)
        print(f"OK {os.path.basename(p)} {size} bytes {p}")
        ok = ok and size > 5000
    print("checks passed:", ok)
    print("techniques: construction / line-of-action / squash-stretch / mood / caricature+composition")
    assert ok and len(paths) == 5
    print("EXIT 0")


if __name__ == "__main__":
    main()
