#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cawse 1840 - executable demo for the Living Pen lesson.

Rebuilds the book's procedures in code; all figures are original
programmatic reconstructions, not book scans.

Rules encoded (see lesson cawse-art-painting-oil-colours.md):
  R1-R5   tools: easel, mahlstick, brushes, palette, grindstone
  R6-R12  colours: white lead, blacks, ultramarine test, Indian red,
          lakes, ochres, king's yellow
  R13-R17 oils, varnishes, megilps, starch dead colouring
  R18-R20 grounds: absorbent vs oil, old masters' white ground
  R21-R27 portrait: two methods, twelve flesh tints, three sittings
  R28     back-grounds
  R29-R33 draperies and satins: white, blue, scarlet, yellow, green, black
  R34-R36 landscape order, glazing, in-shore palette
  R37-R38 animals: skeleton first, horse three head-lengths
  R39     enlarging a miniature by the eye-to-mouth square
  R40     cleaning and restoring: lining, wash, spirit, mastic only

Run:  python3 cawse-art-painting-oil-colours.py
Outputs (in this directory):
  cawse-fig1-portrait-palette.png
  cawse-fig2-three-sittings.png
  cawse-fig3-white-satin.png
  cawse-fig4-landscape-order.png
  cawse-fig5-horse-proportion.png
  cawse-fig6-cleaning.png
"""
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Polygon, Rectangle
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=100, facecolor="white")
    plt.close(fig)
    print(name, os.path.getsize(path), "bytes")
    return path


# ---------------------------------------------------------------- figure 1
# The portrait palette: thirteen numbered dabs on a wooden palette.
def fig1():
    dabs = [
        ("أبيض نقي", "#F5F2EA"), ("مغرة فاتحة", "#D9A441"),
        ("أحمر فاتح", "#B4552D"), ("قرمزي", "#D43D2A"),
        ("بحيرة", "#A02040"), ("وردي", "#C04A7A"),
        ("أزرق", "#2F5FD0"), ("رصاصي", "#6E6E6E"),
        ("أخضر", "#2F6B5A"), ("ظل نصفي", "#9C6B4A"),
        ("ظل", "#4A2E2E"), ("ظل وردي", "#7A3A4A"),
        ("ظل دافئ", "#8A5A3A"),
    ]
    fig, ax = plt.subplots(figsize=(10, 7))
    fig.suptitle(ar("لوحة البورتريه: ثلاث عشرة نغمة مرقمة"), fontsize=16)
    ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.axis("off")
    ax.add_patch(Ellipse((5, 3.4), 8.6, 6.2, facecolor="#E3C98F",
                         edgecolor="#7A5A20", lw=2))
    ax.add_patch(Ellipse((8.0, 4.9), 1.2, 1.5, angle=-25,
                         facecolor="white", edgecolor="#7A5A20", lw=1.5))
    for i, (name, col) in enumerate(dabs):
        x = 2.7 + (i % 4) * 1.45
        y = 5.6 - (i // 4) * 1.4
        if i == 12:
            x = 5.6
        ax.add_patch(Circle((x, y), 0.45, facecolor=col,
                            edgecolor="#333333", lw=1))
        r, g, b = int(col[1:3], 16), int(col[3:5], 16), int(col[5:7], 16)
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        ax.text(x, y, str(i + 1), ha="center", va="center", fontsize=10,
                color="#222222" if lum > 150 else "white")
        ax.text(x, y - 0.72, ar(name), ha="center", va="center", fontsize=8.5)
    ax.text(5, 0.25, ar("النغمات الفاتحة أولًا على الحافة، والظلال الدافئة في الأسفل"),
            ha="center", fontsize=11)
    return save(fig, "cawse-fig1-portrait-palette.png")


# ---------------------------------------------------------------- figure 2
# The three sittings: shadow first, then matching, then glazing.
def fig2():
    steps = [
        ("الجلسة الأولى", "ظل رقيق يحدد الأشكال، ثم نور\nأحمر فاتح، ثم الظل الدافئ أخيرًا",
         "#E8D9C0"),
        ("الجلسة الثانية", "مطابقة الأحمر والأصفر والأزرق\nللبشرة، والظلال أفتح من النهاية",
         "#EFC9A0"),
        ("الجلسة الثالثة", "مسحة زيت تمسح بحرير، ثم غليز\nللظلال وسكمبل للنور بلا تزييت",
         "#F2B98A"),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(12, 5.5))
    fig.suptitle(ar("البورتريه في ثلاث جلسات"), fontsize=16)
    for ax, (title, body, col) in zip(axes, steps):
        ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
        ax.add_patch(Circle((5, 6.5), 2.6, facecolor=col,
                            edgecolor="#333333", lw=1.5))
        ax.add_patch(Ellipse((5, 3.2), 4.2, 1.6, facecolor=col,
                             edgecolor="#333333", lw=1.5))
        ax.text(5, 9.2, ar(title), ha="center", fontsize=13)
        ax.text(5, 0.9, ar(body), ha="center", va="bottom", fontsize=10)
    return save(fig, "cawse-fig2-three-sittings.png")


# ---------------------------------------------------------------- figure 3
# White satin in four degrees: pure white, first tint, middle, shade.
def fig3():
    degrees = [
        ("أبيض نقي", "أعلى النور", "#FFFFFF"),
        ("النغمة الأولى", "أبيض وقليل من الأسود العاجي", "#E8E6E0"),
        ("النغمة الوسطى", "بين النور والظل، وتشكل النور", "#C9C2B4"),
        ("نغمة الظل", "ترسم الظلال كلها رقيقة", "#8A7F6E"),
    ]
    fig, ax = plt.subplots(figsize=(11, 5.5))
    fig.suptitle(ar("الساتان الأبيض في أربع درجات"), fontsize=16)
    ax.set_xlim(0, 10); ax.set_ylim(0, 5.5); ax.axis("off")
    for i, (name, desc, col) in enumerate(degrees):
        x = 1.2 + i * 2.45
        ax.add_patch(Rectangle((x - 0.9, 2.2), 1.8, 2.2, facecolor=col,
                               edgecolor="#333333", lw=1.5))
        ax.text(x, 1.8, ar(name), ha="center", fontsize=12)
        ax.text(x, 1.25, ar(desc), ha="center", fontsize=9)
    ax.add_patch(Polygon([(0.6, 0.9), (9.4, 0.9), (9.4, 0.55), (0.6, 0.55)],
                         closed=True, facecolor="#B08D4A", edgecolor="none"))
    ax.text(5, 0.18, ar("الانعكاسات بمغرة بنية بلون القماش نفسه، فاتح وأغمق من الوسطى"),
            ha="center", fontsize=10)
    return save(fig, "cawse-fig3-white-satin.png")


# ---------------------------------------------------------------- figure 4
# Landscape order: sky first, then distances downward to the foreground.
def fig4():
    bands = [
        ("السماء أولًا", "#7FB0E0", 7.5),
        ("البعاد بألوان السماء", "#A8C4DE", 5.8),
        ("المسافة الوسطى", "#8FA878", 4.1),
        ("المقدمة: القوة والتفصيل", "#5A6E3A", 2.4),
    ]
    fig, ax = plt.subplots(figsize=(10, 6))
    fig.suptitle(ar("المنظر الطبيعي: من السماء نزولًا إلى المقدمة"), fontsize=16)
    ax.set_xlim(0, 10); ax.set_ylim(0, 9); ax.axis("off")
    for label, col, y in bands:
        ax.add_patch(Rectangle((0.6, y - 0.8), 8.8, 1.6, facecolor=col,
                               edgecolor="#333333", lw=1))
        ax.text(5, y, ar(label), ha="center", va="center", fontsize=12)
    ax.annotate("", xy=(9.8, 1.6), xytext=(9.8, 8.3),
                arrowprops=dict(arrowstyle="->", lw=2, color="#333333"))
    ax.text(9.55, 5, ar("الترتيب"), rotation=90, va="center", fontsize=11)
    ax.text(5, 0.5, ar("الغيوم وآخر الأنوار بعد البعاد، والأشخاص آخر شيء"),
            ha="center", fontsize=10)
    return save(fig, "cawse-fig4-landscape-order.png")


# ---------------------------------------------------------------- figure 5
# The horse: three head-lengths high, skeleton lines first.
def fig5():
    fig, ax = plt.subplots(figsize=(11, 5.5))
    fig.suptitle(ar("الحصان: ثلاثة أطوال رأس من الكتف إلى الأرض"), fontsize=16)
    ax.set_xlim(0, 11); ax.set_ylim(0, 5.5); ax.axis("off")
    # head-length units along the ground
    for i in range(3):
        ax.add_patch(Rectangle((1 + i * 2.4, 0.55), 2.4, 0.35,
                               facecolor="#D9A441" if i == 0 else "#E8D9C0",
                               edgecolor="#333333", lw=1))
        ax.text(1 + i * 2.4 + 1.2, 0.72, ar("طول رأس"), ha="center",
                va="center", fontsize=9)
    # body: withers to rump, three head-lengths long
    ax.add_patch(Ellipse((4.6, 3.6), 6.4, 2.0, facecolor="#B07A3A",
                         edgecolor="#333333", lw=1.5))
    ax.add_patch(Circle((8.3, 4.0), 0.75, facecolor="#B07A3A",
                        edgecolor="#333333", lw=1.5))
    ax.add_patch(Polygon([(8.9, 4.3), (10.2, 3.9), (8.9, 3.5)], closed=True,
                         facecolor="#B07A3A", edgecolor="#333333", lw=1.5))
    # skeleton guide lines: vertebra, shoulder, hind leg
    ax.plot([2.2, 7.0], [4.3, 4.3], "k--", lw=1.5)
    ax.text(4.6, 4.85, ar("خط الفقرات"), ha="center", fontsize=10)
    ax.plot([2.6, 1.8], [3.9, 1.0], "k", lw=2)
    ax.plot([6.6, 7.4], [3.9, 1.0], "k", lw=2)
    ax.text(1.4, 2.4, ar("الكتف"), fontsize=10)
    ax.text(7.6, 2.4, ar("الرجل الخلفية"), fontsize=10)
    # legs
    for x in (2.0, 3.0, 6.4, 7.4):
        ax.plot([x, x], [2.7, 1.0], color="#5A3A1A", lw=3)
    ax.plot([0.5, 10.5], [0.95, 0.95], "k", lw=1.5)
    ax.text(5.5, 5.15, ar("ارسم الهيكل أولًا: موضع العظام يحدد الطول والميل قبل أي لون"),
            ha="center", fontsize=11)
    return save(fig, "cawse-fig5-horse-proportion.png")


# ---------------------------------------------------------------- figure 6
# Cleaning and restoring: the safe ladder, weakest first.
def fig6():
    steps = [
        ("1", "تسوية السطح: تدعيم اللوح\nأو تبطين القماش", "#E8E2D0"),
        ("2", "غسل خفيف بماء وصابون\nضعيف لبضع دقائق", "#DCE8F0"),
        ("3", "مزيج الكحول وزيت اللافندر\nعلى قطن، من أظلم موضع", "#E8DCC8"),
        ("4", "إسفنجة وماء جاهزان\nلإيقاف المذيب فورًا", "#D0E0D0"),
        ("5", "سد الثقوب بغراء وطباشير\nوأبيض رصاصي كالمعجون", "#EFE0C0"),
        ("6", "الترميم بورنيش المستكة\nفقط، ولا زيت إطلاقًا", "#E0D0C0"),
    ]
    fig, axes = plt.subplots(2, 3, figsize=(12, 6.5))
    fig.suptitle(ar("تنظيف اللوحات وترميمها: الأضعف أولًا، والصبر قبل كل شيء"),
                 fontsize=15)
    for ax, (num, body, col) in zip(axes.flat, steps):
        ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
        ax.add_patch(Rectangle((0.6, 1.2), 8.8, 7.6, facecolor=col,
                               edgecolor="#333333", lw=1.5))
        ax.add_patch(Circle((5, 7.2), 1.3, facecolor="white",
                            edgecolor="#333333", lw=1.5))
        ax.text(5, 7.2, ar(num), ha="center", va="center", fontsize=18)
        ax.text(5, 4.2, ar(body), ha="center", va="center", fontsize=10)
    return save(fig, "cawse-fig6-cleaning.png")


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
    fig4()
    fig5()
    fig6()
    print("done: 6 figures")
