# -*- coding: utf-8 -*-
"""
درس: قواعد لغة الفيلم — دانيال أريخون.
يرسم خمسة مخططات توضيحية لقواعد الكتاب:
1) مبدأ المثلث وخط الاهتمام
2) تقسيم الشاشة إلى أثلاث وتبديل القطاعات
3) الانتقال من منطقة إلى منطقة (مخطط أرضي)
4) البان مقابل الترافلينغ
5) أدوات الترقيم السينمائي على خط زمني
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = "DejaVu Sans"


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    print("wrote", path)


def player(ax, x, y, label, color):
    ax.add_patch(Circle((x, y), 0.35, color=color, zorder=3))
    ax.text(x, y, label, ha="center", va="center", fontsize=10,
            color="white", fontweight="bold", zorder=4)


def camera(ax, x, y, label):
    ax.plot([x], [y], marker="^", markersize=14, color="#1f4e79", zorder=3)
    ax.text(x, y + 0.45, label, ha="center", va="bottom", fontsize=9)


def fig1_triangle():
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.set_title("1) Triangle principle: line of interest + camera sites", fontsize=12)
    ax.set_xlim(-5, 5); ax.set_ylim(-4, 5); ax.set_aspect("equal"); ax.axis("off")
    player(ax, -1.5, 2.0, "A", "#8b1a1a")
    player(ax, 1.5, 2.0, "B", "#1a5c1a")
    ax.plot([-1.5, 1.5], [2.0, 2.0], "k--", lw=1.5)
    ax.text(0, 2.45, "line of interest (A - B)", ha="center", fontsize=9)
    camera(ax, 0, -2.5, "Cam 1: apex")
    camera(ax, -4.2, 1.0, "Cam 2")
    camera(ax, 4.2, 1.0, "Cam 3")
    ax.plot([0, -1.5], [-2.5, 2.0], color="#1f4e79", lw=1, ls=":")
    ax.plot([0, 1.5], [-2.5, 2.0], color="#1f4e79", lw=1, ls=":")
    ax.plot([-4.2, -1.5], [1.0, 2.0], color="#1f4e79", lw=1, ls=":")
    ax.plot([4.2, 1.5], [1.0, 2.0], color="#1f4e79", lw=1, ls=":")
    ax.text(0, -3.8, "All cameras stay on ONE side of the line.\n"
            "Crossing it flips left/right on screen.", ha="center", fontsize=9)
    save(fig, "grammar_of_film_language_fig1_triangle.png")


def fig2_sectors():
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.set_title("2) Screen thirds: 1/3 + 2/3 and sector switch", fontsize=12)
    ax.set_xlim(0, 9); ax.set_ylim(0, 6); ax.axis("off")
    ax.add_patch(Rectangle((0.5, 0.5), 8, 5, fill=False, ec="black", lw=2))
    for x in (0.5 + 8 / 3, 0.5 + 16 / 3):
        ax.plot([x, x], [0.5, 5.5], "k--", lw=1)
    ax.add_patch(Circle((2.2, 3), 0.9, color="#8b1a1a"))
    ax.text(2.2, 3, "A", ha="center", va="center", color="white", fontweight="bold")
    ax.add_patch(Circle((6.5, 3), 0.9, color="#1a5c1a"))
    ax.text(6.5, 3, "B", ha="center", va="center", color="white", fontweight="bold")
    ax.annotate("", xy=(6.5, 4.6), xytext=(2.2, 4.6),
                arrowprops=dict(arrowstyle="<->", color="#1f4e79", lw=2))
    ax.text(4.35, 4.9, "cross over: A <-> B switch sectors", ha="center", fontsize=9)
    ax.text(4.35, 0.9, "Dominant player: 2/3 of frame, open body to camera.\n"
            "Crossing player passes IN FRONT of the static one.",
            ha="center", fontsize=9)
    save(fig, "grammar_of_film_language_fig2_sectors.png")


def fig3_zones():
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.set_title("3) Moving from zone to zone (floor plan)", fontsize=12)
    ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal"); ax.axis("off")
    for (x, y, name) in [(2, 5, "Zone 1"), (7.5, 5, "Zone 2"), (5, 1.5, "Zone 3")]:
        ax.add_patch(Rectangle((x - 1.6, y - 1.1), 3.2, 2.2, fill=False,
                               ec="#1f4e79", lw=1.5))
        ax.text(x, y + 0.8, name, ha="center", fontsize=10, fontweight="bold")
    player(ax, 1.5, 5, "A", "#8b1a1a")
    player(ax, 2.6, 5, "B", "#1a5c1a")
    ax.add_patch(FancyArrowPatch((3.2, 5), (6.0, 5), arrowstyle="->",
                                 mutation_scale=18, color="#8b1a1a", lw=2))
    ax.text(4.6, 5.5, "group moves", ha="center", fontsize=9)
    ax.add_patch(FancyArrowPatch((7.5, 4.0), (6.0, 2.6), arrowstyle="->",
                                 mutation_scale=18, color="#1a5c1a", lw=2))
    ax.text(7.6, 3.2, "one player\nexpands", ha="center", fontsize=9)
    ax.add_patch(FancyArrowPatch((3.8, 1.5), (1.6, 3.6), arrowstyle="->",
                                 mutation_scale=18, color="#555555", lw=2))
    ax.text(1.4, 1.5, "contract:\nreunite", ha="center", fontsize=9)
    ax.text(5, 6.6, "Zone change happens on a re-establishing shot.",
            ha="center", fontsize=9)
    save(fig, "grammar_of_film_language_fig3_zones.png")


def fig4_pan_track():
    fig, axes = plt.subplots(1, 2, figsize=(9, 4))
    ax = axes[0]
    ax.set_title("Pan: camera turns\nin place (arc)", fontsize=11)
    ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal"); ax.axis("off")
    ax.plot([5], [1.5], marker="^", markersize=16, color="#1f4e79")
    ax.text(5, 0.6, "fixed camera", ha="center", fontsize=9)
    for ang, lab in [(150, "start"), (90, "mid"), (30, "end")]:
        import math
        r = 4.2
        x = 5 + r * math.cos(math.radians(ang))
        y = 1.5 + r * math.sin(math.radians(ang))
        ax.plot([x], [y], "o", color="#8b1a1a", ms=8)
        if lab == "mid":
            ax.text(x, y - 0.5, lab, ha="center", va="top", fontsize=8)
        else:
            ax.text(x, y + 0.5, lab, ha="center", fontsize=8)
    ax.annotate("", xy=(8.6, 5.2), xytext=(1.4, 5.2),
                arrowprops=dict(arrowstyle="->", color="#8b1a1a", lw=2,
                                connectionstyle="arc3,rad=-0.22"))
    ax.text(5, 6.6, "subject crosses the frame", ha="center", fontsize=9)
    ax = axes[1]
    ax.set_title("Tracking: camera travels\nwith the subject", fontsize=11)
    ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.set_aspect("equal"); ax.axis("off")
    ax.plot([1, 9], [1.5, 1.5], color="#1f4e79", lw=2)
    ax.annotate("", xy=(9, 1.5), xytext=(1, 1.5),
                arrowprops=dict(arrowstyle="->", color="#1f4e79", lw=2))
    for x in (2, 5, 8):
        ax.plot([x], [1.5], marker="^", markersize=12, color="#1f4e79")
        ax.plot([x], [4.5], "o", color="#1a5c1a", ms=10)
    ax.text(5, 5.3, "subject stays framed", ha="center", fontsize=9)
    ax.text(5, 0.6, "camera + subject move together", ha="center", fontsize=9)
    fig.suptitle("4) Pan vs tracking", fontsize=12)
    save(fig, "grammar_of_film_language_fig4_pan_tracking.png")


def fig5_punctuation():
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.set_title("5) Film punctuation on a timeline", fontsize=12)
    ax.set_xlim(0, 10); ax.set_ylim(0, 4); ax.axis("off")
    ax.plot([0.3, 9.7], [2, 2], "k-", lw=2)
    marks = [
        (1.0, "fade\nout/in", "#1f4e79"),
        (2.8, "dissolve\n(slow = mood)", "#1a5c1a"),
        (4.6, "wipe\n(travelling line)", "#8b1a1a"),
        (6.4, "jump cut\n(same axis)", "#7a5a00"),
        (8.2, "dark screen\n+ sound", "#444444"),
        (9.4, "frozen\nframe", "#5a1a5a"),
    ]
    for x, lab, c in marks:
        ax.plot([x], [2], "o", ms=14, color=c)
        ax.text(x, 3.1, lab, ha="center", va="center", fontsize=8.5)
        ax.text(x, 1.1, "A  |  B", ha="center", fontsize=7)
    ax.text(5, 0.3, "Fast dissolve = sharp break.  Long dissolve = nostalgia / poetry.\n"
            "A pause (black, stillness, unrelated shot) lets the mood change.",
            ha="center", fontsize=9)
    save(fig, "grammar_of_film_language_fig5_punctuation.png")


if __name__ == "__main__":
    fig1_triangle()
    fig2_sectors()
    fig3_zones()
    fig4_pan_track()
    fig5_punctuation()
    print("DONE: 5 figures")
