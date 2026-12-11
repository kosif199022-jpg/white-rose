#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo for: Jim Camp, Start with No (book notes, Scribd doc 500916194,
lines 0-1161 as read). Own-words lesson; no verbatim book text.

Figures (all in this folder):
  fig1: the real budget from the notes - time x, energy 2x, money 3x,
        emotion 4x (source formula, notes lines 832-836).
  fig2: decision strength of "no" vs an early "yes" vs "maybe"
        (ILLUSTRATIVE scores 9/3/1 - the notes give the ranking
        qualitatively only; the numbers are ours, labelled as such).
  fig3: payside vs nonpayside hours in a week, before/after discipline
        (ILLUSTRATIVE hours - the notes give the distinction only).
  fig4: the emotional pendulum - undamped swings vs strip-lined calm
        (ILLUSTRATIVE simulation - the notes describe the pendulum
        qualitatively; the curves are ours, labelled as such).
  fig5: agreement clarity vs number of confirmations (3+)
        (ILLUSTRATIVE percentages - the notes require 3+ confirmations;
        the curve values are ours, labelled as such).
"""
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))

for _p in ("/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
           "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"):
    if os.path.exists(_p):
        font_manager.fontManager.addfont(_p)
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    """Shape Arabic text for matplotlib."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    size = os.path.getsize(path)
    print(f"{name}: {size} bytes")
    assert size > 0
    return path


# ---------------------------------------------------------------- fig 1
# Source formula from the notes: time = x, energy = 2x, money = 3x,
# emotion = 4x. Total budget weight = 10x.
labels1 = ["الوقت", "الطاقة", "المال", "المشاعر"]
vals1 = [1, 2, 3, 4]
fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar([ar(t) for t in labels1], vals1, color=["#5b8c5a", "#e0a458", "#c96f4a", "#7a5c9e"])
for b, v in zip(bars, vals1):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.12, f"{v}x",
            ha="center", fontsize=12, fontweight="bold")
ax.set_ylim(0, 4.8)
ax.set_ylabel(ar("وحدات التكلفة"))
ax.set_title(ar("الميزانية الحقيقية للتفاوض: المشاعر أغلاها"))
ax.text(0.5, -0.22, ar("الصيغة من الملاحظات: الوقت س، الطاقة 2س، المال 3س، المشاعر 4س"),
        transform=ax.transAxes, ha="center", fontsize=9)
save(fig, "start_with_no_camp_fig1_budget.png")

# ---------------------------------------------------------------- fig 2
# Illustrative scores only: the notes rank no > early yes > maybe.
labels2 = ["لا", "نعم مبكرة", "ربما"]
vals2 = [9, 3, 1]
fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar([ar(t) for t in labels2], vals2, color=["#2e7d32", "#e0a458", "#b0bec5"])
for b, v in zip(bars, vals2):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.3, str(v),
            ha="center", fontsize=12, fontweight="bold")
ax.set_ylim(0, 10.5)
ax.set_ylabel(ar("قوة القرار (توضيحي من 10)"))
ax.set_title(ar("لا قرار حقيقي، ونعم المبكرة زائفة، وربما بلا معنى"))
ax.text(0.5, -0.22, ar("الأرقام توضيحية من عندنا؛ الترتيب وحده من الملاحظات"),
        transform=ax.transAxes, ha="center", fontsize=9)
save(fig, "start_with_no_camp_fig2_no_yes_maybe.png")

# ---------------------------------------------------------------- fig 3
# Illustrative weekly hours: before discipline vs after.
cats3 = ["قبل الانضباط", "بعد الانضباط"]
pay = [12, 22]
nonpay = [18, 8]
x3 = [0, 1]
fig, ax = plt.subplots(figsize=(8, 5))
w = 0.35
ax.bar([i - w / 2 for i in x3], pay, w, label=ar("نشاط مدفوع"), color="#2e7d32")
ax.bar([i + w / 2 for i in x3], nonpay, w, label=ar("نشاط غير مدفوع"), color="#b0bec5")
for i, (a, b) in enumerate(zip(pay, nonpay)):
    ax.text(i - w / 2, a + 0.6, str(a), ha="center", fontsize=11)
    ax.text(i + w / 2, b + 0.6, str(b), ha="center", fontsize=11)
ax.set_xticks(x3)
ax.set_xticklabels([ar(t) for t in cats3])
ax.set_ylabel(ar("ساعات في الأسبوع"))
ax.set_title(ar("النشاط المدفوع مقابل غير المدفوع"))
ax.legend(loc="upper right")
ax.set_ylim(0, 26)
ax.text(0.5, -0.22, ar("الساعات توضيحية من عندنا؛ التمييز وحده من الملاحظات"),
        transform=ax.transAxes, ha="center", fontsize=9)
save(fig, "start_with_no_camp_fig3_payside.png")

# ---------------------------------------------------------------- fig 4
# Illustrative pendulum simulation: undamped vs strip-lined (damped).
ts = [i * 0.1 for i in range(101)]
undamped = [math.sin(2 * t) for t in ts]
damped = [math.exp(-0.45 * t) * math.sin(2 * t) for t in ts]
fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(ts, undamped, label=ar("تأرجح بلا تهدئة"), color="#c62828", linewidth=1.6)
ax.plot(ts, damped, label=ar("مع خط التهدئة"), color="#2e7d32", linewidth=1.6)
ax.axhline(0, color="gray", linewidth=0.8)
ax.set_xlabel(ar("الوقت"))
ax.set_ylabel(ar("المشاعر"))
ax.set_title(ar("بندول المشاعر: التهدئة تعيدك إلى الهدوء"))
ax.legend(loc="upper right")
ax.text(0.5, -0.22, ar("محاكاة توضيحية من عندنا؛ فكرة البندول من الملاحظات"),
        transform=ax.transAxes, ha="center", fontsize=9)
save(fig, "start_with_no_camp_fig4_pendulum.png")

# ---------------------------------------------------------------- fig 5
# Illustrative clarity curve for 3+ confirmations.
conf = [1, 2, 3, 4]
clarity = [40, 65, 85, 90]
fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(conf, clarity, marker="o", color="#1565c0", linewidth=2)
for cx, cy in zip(conf, clarity):
    ax.annotate(f"{cy}%", (cx, cy), textcoords="offset points",
                xytext=(0, 10), ha="center", fontsize=11)
ax.axvline(3, color="#c62828", linestyle="--", linewidth=1.2)
ax.text(3.05, 50, ar("3+"), color="#c62828", fontsize=12, fontweight="bold")
ax.set_xticks(conf)
ax.set_xlabel(ar("عدد مرات التأكيد"))
ax.set_ylabel(ar("وضوح الاتفاق (توضيحي %)"))
ax.set_title(ar("تأكيد الاتفاق ثلاث مرات فأكثر يثبّته"))
ax.set_ylim(20, 100)
ax.text(0.5, -0.22, ar("النسب توضيحية من عندنا؛ قاعدة التأكيد ثلاث مرات من الملاحظات"),
        transform=ax.transAxes, ha="center", fontsize=9)
save(fig, "start_with_no_camp_fig5_confirm.png")

# ---------------------------------------------------------------- checks
total = sum(vals1)
print(f"budget total weight: {total}x (time 1 + energy 2 + money 3 + emotion 4)")
assert total == 10
assert vals2[0] > vals2[1] > vals2[2], "no must outrank early yes, which outranks maybe"
assert clarity[2] > clarity[1] > clarity[0], "clarity must rise with confirmations"
assert pay[1] > pay[0] and nonpay[1] < nonpay[0], "discipline must raise payside hours"
for name in ("start_with_no_camp_fig1_budget.png",
             "start_with_no_camp_fig2_no_yes_maybe.png",
             "start_with_no_camp_fig3_payside.png",
             "start_with_no_camp_fig4_pendulum.png",
             "start_with_no_camp_fig5_confirm.png"):
    assert os.path.getsize(os.path.join(HERE, name)) > 0, name
print("checks passed: 5 figures, budget 10x, rankings hold")
