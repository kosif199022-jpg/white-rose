# -*- coding: utf-8 -*-
"""عرض توضيحي لدرس بولز: فن الرسم بالألوان المائية (1826).
يعيد بناء ستة أشكال من إجراءات الكتاب، بكلماتنا ورسومنا نحن.
التشغيل: python3 bowles-art-painting-water-colours.py
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("saved", name, os.path.getsize(path), "bytes")


# ---------- الشكل 1: الألوان السبعة البسيطة ----------
def fig1():
    colours = [
        ("أبيض قشري", "#f5f2e8", "#333333"),
        ("أسود عاجي", "#1a1a1a", "#ffffff"),
        ("بني سيينا", "#8b5a2b", "#ffffff"),
        ("أحمر قرمزي", "#c41e3a", "#ffffff"),
        ("أصفر غامبوج", "#e8b400", "#333333"),
        ("أزرق ألترامارين", "#1f3fae", "#ffffff"),
        ("أخضر عصاري", "#3f7a2e", "#ffffff"),
    ]
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.set_xlim(0, 7)
    ax.set_ylim(0, 2.2)
    ax.axis("off")
    ax.set_title(ar("الألوان السبعة البسيطة — أساس كل مزج"), fontsize=15, pad=14)
    for i, (name, hexcol, txt) in enumerate(colours):
        rect = mpatches.Rectangle((i + 0.12, 0.7), 0.76, 1.0,
                                  facecolor=hexcol, edgecolor="#444444",
                                  linewidth=1)
        ax.add_patch(rect)
        ax.text(i + 0.5, 0.45, ar(name), ha="center", va="top", fontsize=11)
    ax.text(3.5, 0.05, ar("سبعة ألوان بسيطة تكفي لبناء كل لوحة مائية"),
            ha="center", va="bottom", fontsize=11, color="#555555")
    save(fig, "bowles-fig1-seven-colours.png")


# ---------- الشكل 2: طبقات السماء الأربع ----------
def fig2():
    bands = [
        ("أدنى السماء وأخفها", "#f7e9c8"),
        ("ثم أحمر خفيف وأبيض", "#f2c9b8"),
        ("ثم أزرق فاتح وأبيض", "#a9c4e0"),
        ("ثم الأزرق وحده في الأعلى", "#3f6fb5"),
    ]
    fig, ax = plt.subplots(figsize=(9, 5.0))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(ar("لون السماء في أربع طبقات تذوب حوافها في بعضها"),
                 fontsize=15, pad=14)
    for i, (name, hexcol) in enumerate(bands):
        y0 = 2.0 + i * 1.9
        ax.add_patch(mpatches.Rectangle((0.5, y0), 9.0, 1.9,
                                        facecolor=hexcol, edgecolor="none"))
        ax.text(9.2, y0 + 0.95, ar(name), ha="right", va="center",
                fontsize=11, color="#222222",
                bbox=dict(facecolor="white", alpha=0.75, edgecolor="none",
                          pad=2))
    ax.text(5.0, 1.2, ar("الألوان أعمق كلما ارتفعت عن الأفق إلا في سماء العاصفة"),
            ha="center", fontsize=11, color="#555555")
    save(fig, "bowles-fig2-sky-bands.png")


# ---------- الشكل 3: المنظور الجوي ----------
def fig3():
    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(-1.0, 10)
    ax.axis("off")
    ax.set_title(ar("من البعيد الباهت إلى المقدمة الداكنة"), fontsize=15, pad=14)
    layers = [
        (7.6, 10.0, "#cfe0ee", "سماء وجبال بعيدة تضيع في الهواء"),
        (5.6, 7.6, "#9db8a4", "أرض أولى قرب الأفق بلون أخضر مزرق"),
        (3.6, 5.6, "#5e8a54", "أخضر أغمق كلما تقدمنا"),
        (1.6, 3.6, "#33582e", "مقدمة داكنة كالشجيرات"),
        (0.0, 1.6, "#1e3a1c", "أغمق جزء في اللوحة كلها"),
    ]
    for y0, y1, hexcol, name in layers:
        ax.add_patch(mpatches.Rectangle((0.5, y0), 9.0, y1 - y0,
                                        facecolor=hexcol, edgecolor="none"))
        ax.text(5.0, (y0 + y1) / 2, ar(name), ha="center", va="center",
                fontsize=11, color="white")
    ax.text(5.0, -0.45, ar("الأشياء البعيدة ناقصة كما تراها العين"),
            ha="center", fontsize=11, color="#555555")
    save(fig, "bowles-fig3-aerial-distance.png")


# ---------- الشكل 4: وصفات مخلوطة ----------
def fig4():
    recipes = [
        ("لون اللحم", "#e8b49a", "أبيض قشري وأحمر رصاصي وبحيرة"),
        ("لون السماء للثياب", "#7fa3d4", "أزرق فاتح وأبيض مظلل بالنيلي"),
        ("أخضر بحري", "#2e7d6b", "نيلي وأخضر عصاري"),
        ("لون اللهب", "#e8541e", "فيرميليون وأوربيمنت مفتح بالأبيض"),
        ("لون الرماد", "#9a9a92", "سيريز وأسود كيتينغ وأبيض"),
        ("لون القش", "#e3cd7a", "مصطكي وقليل بحيرة"),
        ("بنفسجي", "#6b4a8a", "نيلي وبني إسباني وأبيض"),
        ("لون الماء", "#5b9bb5", "أزرق وأبيض مظلل بالأزرق"),
    ]
    fig, ax = plt.subplots(figsize=(9, 5.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title(ar("ثماني وصفات مخلوطة من وصفات الكتاب"), fontsize=15, pad=14)
    for i, (name, hexcol, comp) in enumerate(recipes):
        row, col = divmod(i, 2)
        x0 = 0.4 + col * 5.0
        y0 = 8.2 - row * 2.05
        ax.add_patch(mpatches.Rectangle((x0, y0), 1.5, 1.5,
                                        facecolor=hexcol, edgecolor="#444444"))
        ax.text(x0 + 1.7, y0 + 1.0, ar(name), ha="left", va="center",
                fontsize=12, weight="bold")
        ax.text(x0 + 1.7, y0 + 0.45, ar(comp), ha="left", va="center",
                fontsize=10, color="#444444")
    save(fig, "bowles-fig4-mixed-recipes.png")


# ---------- الشكل 5: بناء الوردة ----------
def fig5():
    fig, axes = plt.subplots(1, 4, figsize=(10, 3.6))
    fig.suptitle(ar("الوردة تبنى طبقة فوق طبقة"), fontsize=15, y=1.02)
    steps = [
        ("غسلة قرمزي خفيفة", "#f2c4cc"),
        ("ثم غسلة أزرق بروسي خفيفة", "#d9a8c4"),
        ("ثم قرمزي أعمق", "#b03a5e"),
        ("ثم نيلي في أعمق الظلال", "#7a2048"),
    ]
    for ax, (name, hexcol) in zip(axes, steps):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")
        for r in (4.2, 3.0, 1.8):
            circ = plt.Circle((5, 5), r, facecolor=hexcol,
                              edgecolor="#5a1a30", linewidth=1.2)
            ax.add_patch(circ)
        ax.set_title(ar(name), fontsize=10, pad=6)
    fig.tight_layout()
    save(fig, "bowles-fig5-rose-layers.png")


# ---------- الشكل 6: درجات الباستيل وصندوق الألوان ----------
def fig6():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.6),
                                   gridspec_kw={"width_ratios": [1, 1]})
    fig.suptitle(ar("أقلام التلوين: درجات جاهزة وصندوق مقسم"),
                 fontsize=15, y=1.0)
    # درجات صفراء سبع
    yellows = ["#f7e9a8", "#f0d878", "#e8c85a", "#dfb53a",
               "#d19f28", "#bd8a1e", "#a87615"]
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 10)
    ax1.axis("off")
    ax1.set_title(ar("سبع درجات صفراء جاهزة"), fontsize=12, pad=8)
    for i, hexcol in enumerate(yellows):
        y0 = 8.4 - i * 1.15
        ax1.add_patch(mpatches.Rectangle((1.0, y0), 8.0, 0.95,
                                         facecolor=hexcol,
                                         edgecolor="#666666"))
        ax1.text(5.0, y0 + 0.48, ar("درجة"), ha="center", va="center",
                 fontsize=9, color="#333333")
    # صندوق مقسم
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    ax2.set_title(ar("صندوق بفواصل لكل لون"), fontsize=12, pad=8)
    parts = [
        (0.5, 5.2, 4.5, 4.2, "#e8e0c8", "زيت تربنتين"),
        (5.2, 5.2, 4.3, 4.2, "#c8d4e8", "ألوان جافة"),
        (0.5, 0.6, 4.5, 4.2, "#d8c8b8", "ألوان في مثانات"),
        (5.2, 0.6, 4.3, 4.2, "#b8d0b8", "أقلام وفرش"),
    ]
    for x0, y0, w, h, hexcol, name in parts:
        ax2.add_patch(mpatches.Rectangle((x0, y0), w, h, facecolor=hexcol,
                                         edgecolor="#333333", linewidth=1.5))
        ax2.text(x0 + w / 2, y0 + h / 2, ar(name), ha="center", va="center",
                 fontsize=11)
    fig.tight_layout()
    save(fig, "bowles-fig6-crayon-box.png")


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
    fig4()
    fig5()
    fig6()
    print("done: 6 figures")
