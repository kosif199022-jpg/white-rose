#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Demo for the Grit lesson (W10-171).

Data plotted here come from the two sources actually read:
  * the chapter summary (Scribd doc 391953259) - Grit Scale percentiles,
    the effort-counts-twice model sketch;
  * the full 2007 paper (Scribd doc 848733228) - Table 3 variance explained,
    odds ratios, and the Study 6 mediation path.
The effort curves in figure 2 are ILLUSTRATIVE (the book sketches the
shape, it gives no numbers); every other number is a source number.
Figures use shaped Arabic labels (arabic_reshaper + python-bidi) with
Noto Sans Arabic.
"""
import os

import arabic_reshaper
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from bidi.algorithm import get_display
from matplotlib import font_manager

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_REG = "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"
for _p in (FONT_REG, FONT_BOLD):
    font_manager.fontManager.addfont(_p)
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def style(ax, title, xlabel="", ylabel=""):
    ax.set_title(ar(title), fontsize=13, weight="bold", pad=12)
    if xlabel:
        ax.set_xlabel(ar(xlabel), fontsize=11)
    if ylabel:
        ax.set_ylabel(ar(ylabel), fontsize=11)
    ax.grid(True, axis="y", alpha=0.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def fig1_grit_scale():
    """Grit Scale percentiles from the book (10-item version)."""
    pct = [10, 20, 30, 40, 50, 60, 70, 80, 90, 95, 99]
    score = [2.5, 3.0, 3.3, 3.5, 3.8, 3.9, 4.1, 4.3, 4.5, 4.7, 4.9]
    assert len(pct) == len(score) == 11
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(pct, score, marker="o", color="#7b1e26", linewidth=2)
    ax.axhline(3.8, color="#888888", linestyle="--", linewidth=1)
    ax.text(55, 4.05, ar("الوسيط: 3.8"), fontsize=11,
            bbox=dict(facecolor="white", alpha=0.85, edgecolor="none",
                      pad=1.5))
    ax.set_xlim(5, 100)
    ax.set_ylim(2.0, 5.2)
    style(ax, "توزيع درجات مقياس العزيمة (نسخة الكتاب من 10 بنود)",
          "المئين", "درجة العزيمة (من 5)")
    path = os.path.join(HERE, "grit_duckworth_fig1_grit_scale.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig2_effort_twice():
    """ILLUSTRATIVE curves for achievement = talent x effort^2.

    The book sketches this shape (a high-talent low-effort person starts
    ahead; a lower-talent high-effort person catches up and overtakes);
    the numbers below are illustrative only, not source data.
    """
    import numpy as np

    effort = np.linspace(0, 10, 200)
    natural = 1.4 * effort ** 2 / 10.0       # high talent, stops early
    striver = 0.8 * effort ** 2 / 10.0       # lower talent, keeps going
    natural = np.where(effort <= 5, natural, np.nan)
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(effort, striver, color="#7b1e26", linewidth=2,
            label=ar("موهبة أقل + جهد مستمر"))
    ax.plot(effort, natural, color="#2e5f8a", linewidth=2,
            label=ar("موهبة أعلى + جهد يتوقف مبكرًا"))
    ax.annotate(ar("المثابر يتجاوز الموهوب"), xy=(7.5, 4.5),
                xytext=(4.2, 6.5), fontsize=11,
                arrowprops=dict(arrowstyle="->", color="#333333"))
    ax.legend(loc="upper left", fontsize=10)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8.5)
    style(ax, "الجهد يُحسب مرتين: الإنجاز = الموهبة × الجهد² (توضيحي)",
          "الجهد المتراكم", "الإنجاز")
    path = os.path.join(HERE, "grit_duckworth_fig2_effort_twice.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig3_variance():
    """Variance in success explained by grit, Table 3 of the 2007 paper."""
    studies = ["1: بالغون", "2: بالغون", "3: جامعيون",
               "4: وست بوينت 2008", "5: وست بوينت 2010", "6: مسابقة إملاء"]
    var = [4.8, 4.8, 6.3, 3.9, 1.4, 3.8]
    n = [1545, 690, 138, 1218, 1308, 175]
    assert len(studies) == len(var) == len(n) == 6
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(range(6), var, color="#7b1e26")
    for bar, v, nn in zip(bars, var, n):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 0.25,
                f"{v}%  (n={nn})", ha="center", fontsize=10)
    ax.set_xticks(range(6))
    ax.set_xticklabels([ar(s) for s in studies])
    ax.set_ylim(0, 7.5)
    style(ax, "نسبة تباين النجاح التي تفسرها العزيمة (جدول 3 من الورقة)",
          "الدراسة", "نسبة التباين %")
    path = os.path.join(HERE, "grit_duckworth_fig3_variance.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig4_odds_ratios():
    """Odds ratios: grit vs the strongest rival predictors."""
    labels = ["وست بوينت: العزيمة", "وست بوينت: ضبط النفس",
              "وست بوينت: درجة القبول", "الإملاء: العزيمة",
              "الإملاء: الذكاء اللفظي"]
    ors = [1.62, 1.50, 1.09, 1.41, 2.22]
    colors = ["#7b1e26", "#7b1e26", "#9aa5b1", "#7b1e26", "#2e5f8a"]
    assert len(labels) == len(ors) == 5
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.barh(range(5), ors, color=colors)
    for bar, v in zip(bars, ors):
        ax.text(v + 0.05, bar.get_y() + bar.get_height() / 2, f"{v:.2f}",
                va="center", fontsize=11)
    ax.axvline(1.0, color="#333333", linestyle="--", linewidth=1)
    ax.set_yticks(range(5))
    ax.set_yticklabels([ar(s) for s in labels])
    ax.invert_yaxis()
    ax.set_xlim(0, 2.6)
    style(ax, "نسب الأرجحية: العزيمة تنبئ بالنجاح لكنها ليست الأقوى دائمًا",
          "نسبة الأرجحية (1.0 = لا أثر)", "")
    path = os.path.join(HERE, "grit_duckworth_fig4_odds_ratios.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig5_mediation():
    """Study 6 mediation: grit works through study time (paper, Fig. 6)."""
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    boxes = [
        (0.3, 2.2, 2.5, 1.2, "العزيمة"),
        (3.9, 4.1, 2.5, 1.2, "ساعات الدراسة"),
        (7.2, 2.2, 2.5, 1.2, "التقدم في الإملاء"),
    ]
    for x, y, w, h, text in boxes:
        ax.add_patch(plt.Rectangle((x, y), w, h, facecolor="#f3e8e8",
                                   edgecolor="#7b1e26", linewidth=1.5))
        ax.text(x + w / 2, y + h / 2, ar(text), ha="center", va="center",
                weight="bold", fontsize=12)
    ax.annotate("", xy=(3.9, 4.5), xytext=(2.8, 3.0),
                arrowprops=dict(arrowstyle="->", color="#333333", lw=1.5))
    ax.text(2.5, 4.35, "β = 0.28", ha="center", fontsize=11)
    ax.annotate("", xy=(7.9, 3.4), xytext=(6.4, 4.1),
                arrowprops=dict(arrowstyle="->", color="#333333", lw=1.5))
    ax.text(7.05, 4.35, "OR = 1.35", ha="center", fontsize=11)
    ax.annotate("", xy=(7.2, 2.8), xytext=(2.8, 2.8),
                arrowprops=dict(arrowstyle="->", color="#9aa5b1", lw=1.5,
                                linestyle="--"))
    ax.text(5.0, 2.3, ar("الأثر المباشر يهبط: OR من 1.41 إلى 1.17 (غير دال)"),
            ha="center", fontsize=11)
    ax.set_title(ar("وساطة وقت الدراسة: العزيمة تعمل عبر ساعات المذاكرة"),
                 weight="bold", fontsize=13, pad=12)
    path = os.path.join(HERE, "grit_duckworth_fig5_mediation.png")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def main():
    paths = [
        fig1_grit_scale(),
        fig2_effort_twice(),
        fig3_variance(),
        fig4_odds_ratios(),
        fig5_mediation(),
    ]
    # Self-checks: exactly 5 figures, all on disk and non-empty.
    assert len(paths) == 5, f"expected 5 figures, got {len(paths)}"
    for path in paths:
        assert os.path.isfile(path), f"missing: {path}"
        size = os.path.getsize(path)
        assert size > 0, f"empty: {path}"
        print(f"OK {os.path.basename(path)} {size} bytes")
    print("SELF-CHECK PASSED: 5/5 figures written and non-empty")


if __name__ == "__main__":
    main()
