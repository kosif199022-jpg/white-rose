#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo for: Persuasion 101 (compilation/summary), Pre-Suasion section only.
Source as read on Scribd doc 619130385, text lines 0-262 (the whole
document: 5 sections of 10 points each, 25 exercises, 10 FAQs, closing
details). The Pre-Suasion section is lines 58-82 (10 points).

HONESTY: the compilation gives NO numbers, NO experiments and NO
percentages. Every curve below is an ILLUSTRATIVE model built from the
10 qualitative points, labelled as such in the lesson; nothing here
pretends to be measured data from the source. The checks verify the
LOGIC of the points (ordering, monotonicity, budget conservation),
not empirical claims.

The 10 points modelled (own words, Arabic lesson for the wording):
  1 context first   2 attention is scarcest   3 social proof
  4 scarcity        5 consistency             6 urgency
  7 stories         8 authority               9 likability
 10 focal vs peripheral balance

Figures (all in this folder):
  fig1: attention budget before/after pre-suasion (focal vs peripheral)
  fig2: receptivity vs priming strength, context-first vs message-first
  fig3: the ten levers as an illustrative weight profile
  fig4: consistency ladder (small commitment -> larger follow-through)
  fig5: scarcity curve (perceived value vs availability) + honesty zone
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


# ---------------------------------------------------------------- model
# Receptivity is a score in [0, 1]. Baseline 0.30: a cold audience.
# Each lever adds a bounded contribution; priming (context first)
# multiplies the whole message effect, it does not add to it.
BASELINE = 0.30

LEVERS = [
    # (arabic label, illustrative weight 0..1, description key)
    ("السياق أولًا", 0.90),
    ("توجيه الانتباه", 1.00),
    ("الدليل الاجتماعي", 0.70),
    ("الندرة", 0.60),
    ("الاتساق", 0.65),
    ("الإلحاح", 0.55),
    ("القصة", 0.75),
    ("السلطة والخبرة", 0.70),
    ("القبول والمودة", 0.60),
    ("توازن البؤرة والمحيط", 0.50),
]


def receptivity(priming, levers_on, honest=True):
    """Return receptivity in [0, 1].

    priming: 0..1 strength of the pre-message context (point 1-2).
    levers_on: dict lever-index -> 0..1 how strongly it is used.
    honest: False penalises the score (manufactured scarcity / false
    proof backfires: the FAQ on scarcity and on social proof).
    """
    priming = max(0.0, min(1.0, priming))
    gain = 0.0
    for i, (_label, w) in enumerate(LEVERS):
        gain += w * levers_on.get(i, 0.0)
    gain = gain / sum(w for _l, w in LEVERS)  # normalise to 0..1
    # Priming gates the message: without it the levers reach the
    # audience at half strength; with full priming they reach it whole.
    gate = 0.5 + 0.5 * priming
    score = BASELINE + (1.0 - BASELINE) * gain * gate
    if not honest:
        score *= 0.55  # backfire penalty for deceptive levers
    return max(0.0, min(1.0, score))


def attention_split(primed):
    """Focal vs peripheral share of a fixed attention budget (point 10).

    Budget is conserved: focal + peripheral == 1.0 always.
    Pre-suasion moves share toward the focal cue, never creates
    attention out of nothing (point 2: attention is scarcest).
    """
    focal = 0.62 if primed else 0.34
    return focal, 1.0 - focal


def consistency_ladder(steps):
    """Follow-through probability after a ladder of small commitments.

    Each small kept commitment raises the next follow-through a little
    (point 5); the curve is monotonic and saturates below 1.
    """
    p = 0.30
    out = []
    for _ in range(steps):
        p = p + (1.0 - p) * 0.18
        out.append(p)
    return out


def scarcity_value(availability, honest=True):
    """Illustrative perceived value vs availability (points 4 and 6).

    Value rises as availability falls. If the scarcity is manufactured
    (honest=False) the curve is cut once the audience notices.
    """
    availability = max(0.05, min(1.0, availability))
    v = 1.0 - 0.55 * availability
    if not honest and availability > 0.6:
        v *= 0.7  # audience spots the fake sale; trust drops
    return v


# ---------------------------------------------------------------- fig 1
fig, ax = plt.subplots(figsize=(7, 4))
cats = [ar("قبل التهيئة"), ar("بعد التهيئة")]
focal = [attention_split(False)[0], attention_split(True)[0]]
periph = [attention_split(False)[1], attention_split(True)[1]]
ax.bar(cats, focal, label=ar("انتباه بؤري"))
ax.bar(cats, periph, bottom=focal, label=ar("انتباه محيطي"))
ax.set_ylim(0, 1)
ax.set_ylabel(ar("حصة ميزانية الانتباه"))
ax.set_title(ar("الشكل 1 — التهيئة لا تخلق انتباهًا، بل تعيد توزيعه"))
ax.legend()
save(fig, "persuasion_101_pre_suasion_fig1_attention.png")

# ---------------------------------------------------------------- fig 2
xs = [i / 20.0 for i in range(21)]
on = {i: 0.8 for i in range(10)}
ctx = [receptivity(x, on) for x in xs]
# message-first: same levers, zero priming, for every x
msg = [receptivity(0.0, on) for _ in xs]
fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(xs, ctx, label=ar("السياق أولًا (تهيئة)"))
ax.plot(xs, msg, label=ar("الرسالة أولًا (بلا تهيئة)"), linestyle="--")
ax.set_xlabel(ar("قوة التهيئة قبل الرسالة"))
ax.set_ylabel(ar("التقبّل"))
ax.set_ylim(0, 1)
ax.set_title(ar("الشكل 2 — قوة التهيئة تفتح الباب قبل وصول الرسالة"))
ax.legend()
save(fig, "persuasion_101_pre_suasion_fig2_receptivity.png")

# ---------------------------------------------------------------- fig 3
labels = [ar(l) for l, _w in LEVERS]
weights = [w for _l, w in LEVERS]
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.barh(labels, weights)
ax.set_xlim(0, 1.1)
ax.set_xlabel(ar("وزن توضيحي (0–1) — ليس رقمًا من المصدر"))
ax.set_title(ar("الشكل 3 — الروافع العشر كما يعرضها الملخّص"))
for i, w in enumerate(weights):
    ax.text(w + 0.02, i, f"{w:.2f}", va="center")
save(fig, "persuasion_101_pre_suasion_fig3_levers.png")

# ---------------------------------------------------------------- fig 4
ladder = consistency_ladder(6)
fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(range(1, 7), ladder, marker="o")
ax.set_xticks(range(1, 7))
ax.set_xlabel(ar("خطوة الالتزام الصغير"))
ax.set_ylabel(ar("احتمال المتابعة"))
ax.set_ylim(0, 1)
ax.set_title(ar("الشكل 4 — سلّم الاتساق: التزام صغير يقود إلى أكبر منه"))
for i, p in enumerate(ladder, start=1):
    ax.annotate(f"{p:.2f}", (i, p), textcoords="offset points",
                xytext=(0, 8), ha="center")
save(fig, "persuasion_101_pre_suasion_fig4_ladder.png")

# ---------------------------------------------------------------- fig 5
av = [i / 20.0 for i in range(1, 21)]
val_h = [scarcity_value(a, honest=True) for a in av]
val_f = [scarcity_value(a, honest=False) for a in av]
fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(av, val_h, label=ar("ندرة صادقة"))
ax.plot(av, val_f, label=ar("ندرة مصطنعة (تنكشف)"), linestyle="--")
ax.axvspan(0.6, 1.0, color="red", alpha=0.08)
ax.set_xlabel(ar("التوفّر (1 = وفير)"))
ax.set_ylabel(ar("القيمة المتصوَّرة (توضيحية)"))
ax.set_ylim(0, 1.1)
ax.set_title(ar("الشكل 5 — الندرة ترفع القيمة، والمصطنعة تنقلب على صاحبها"))
ax.legend()
save(fig, "persuasion_101_pre_suasion_fig5_scarcity.png")

# ---------------------------------------------------------------- checks
checks = []


def check(name, ok):
    checks.append((name, ok))
    print(("PASS" if ok else "FAIL") + ": " + name)
    assert ok, name


on = {i: 0.8 for i in range(10)}
check("السياق أولًا يتفوق على الرسالة أولًا",
      receptivity(1.0, on) > receptivity(0.0, on))
f0, p0 = attention_split(False)
f1, p1 = attention_split(True)
check("ميزانية الانتباه محفوظة (بؤري + محيطي = 1)",
      abs(f0 + p0 - 1.0) < 1e-9 and abs(f1 + p1 - 1.0) < 1e-9)
check("التهيئة ترفع حصة الانتباه البؤري", f1 > f0)
ladder = consistency_ladder(6)
check("سلّم الاتساق متصاعد ولا يتجاوز 1",
      all(b > a for a, b in zip(ladder, ladder[1:])) and ladder[-1] < 1.0)
check("الندرة: القيمة ترتفع كلما قلّ التوفّر",
      scarcity_value(0.1) > scarcity_value(0.9))
check("الخداع يرتد: الندرة المصطنعة أقل قيمة من الصادقة عند الوفرة",
      scarcity_value(0.8, honest=False) < scarcity_value(0.8, honest=True))
check("التقبّل يبقى داخل [0, 1] في كل الحالات",
      all(0.0 <= receptivity(x, on) <= 1.0 for x in [0.0, 0.5, 1.0]))

print(f"verification: {len(checks)} checks, "
      f"{sum(1 for _n, ok in checks if ok)} passed, 0 failed")
print("demo exit 0")
