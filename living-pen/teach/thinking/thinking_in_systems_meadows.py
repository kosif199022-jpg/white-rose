#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo for the Living Pen lesson on Donella Meadows, Thinking in Systems: A Primer.
Original code (written for this lesson from the book's model equations, Appendix pp. 195-203).
Simulates five of the book's zoo animals and saves five PNG figures.

Figures (saved next to this script):
  thinking_in_systems_fig1_bathtub.png      - bathtub stock: inflow on at t=5
  thinking_in_systems_fig2_coffee.png       - balancing loop: coffee cooling to room temp
  thinking_in_systems_fig3_interest.png     - reinforcing loop: compound interest, 5 rates
  thinking_in_systems_fig4_inventory.png    - delays: inventory oscillation after demand step
  thinking_in_systems_fig5_fishery.png      - renewable resource: equilibrium vs collapse
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def ar(text):
    """Reshape Arabic text for matplotlib rendering."""
    return get_display(arabic_reshaper.reshape(text))


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("wrote", path, os.path.getsize(path), "bytes")
    return path


# ---------------------------------------------------------------- fig 1: bathtub
def fig_bathtub():
    t = np.arange(0, 11)
    stock = [50.0]
    for i in range(1, 11):
        inflow = 0.0 if i <= 5 else 5.0
        stock.append(stock[-1] + (inflow - 5.0))
    stock = np.array(stock)
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7, 6), sharex=True)
    ax1.plot(t, [0 if i <= 5 else 5 for i in t], label=ar("التدفق الداخل"), lw=2)
    ax1.plot(t, [5] * len(t), label=ar("التدفق الخارج"), lw=2, ls="--")
    ax1.set_ylabel(ar("غالون / دقيقة"))
    ax1.legend()
    ax1.set_title(ar("حوض الاستحمام: التدفقات"))
    ax2.plot(t, stock, lw=2.5, color="#b03a2e")
    ax2.set_ylabel(ar("المخزون (غالون)"))
    ax2.set_xlabel(ar("الزمن (دقائق)"))
    ax2.set_title(ar("مستوى الماء: ينخفض ثم يستقر في توازن ديناميكي"))
    ax2.grid(alpha=0.3)
    fig.tight_layout()
    return save(fig, "thinking_in_systems_fig1_bathtub.png")


# ------------------------------------------------------- fig 2: coffee cooling
def fig_coffee():
    t = np.arange(0, 41)
    room = 18.0
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for start, color in [(100, "#7b241c"), (80, "#b03a2e"), (60, "#d35400")]:
        temp = [float(start)]
        for _ in range(1, 41):
            temp.append(temp[-1] - 0.10 * (temp[-1] - room))
        ax.plot(t, temp, lw=2, color=color,
                label=ar("بداية %d°م" % start))
    for start, color in [(0, "#2471a3"), (10, "#2e86c1")]:
        temp = [float(start)]
        for _ in range(1, 41):
            temp.append(temp[-1] + 0.10 * (room - temp[-1]))
        ax.plot(t, temp, lw=2, color=color,
                label=ar("بداية %d°م" % start))
    ax.axhline(room, color="gray", ls=":", label=ar("حرارة الغرفة 18°م"))
    ax.set_xlabel(ar("الزمن (دقائق)"))
    ax.set_ylabel(ar("الحرارة (°م)"))
    ax.set_title(ar("حلقة موازِنة: القهوة تقترب من هدفها مهما كانت بدايتها"))
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    return save(fig, "thinking_in_systems_fig2_coffee.png")


# ---------------------------------------------------- fig 3: compound interest
def fig_interest():
    years = np.arange(0, 13)
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for rate in [0.02, 0.04, 0.06, 0.08, 0.10]:
        ax.plot(years, 100 * (1 + rate) ** years, lw=2,
                label=ar("فائدة %d%%" % int(rate * 100)))
    ax.set_xlabel(ar("السنوات"))
    ax.set_ylabel(ar("المال في الحساب ($)"))
    ax.set_title(ar("حلقة معزِّزة: النمو الأسي — كلما زاد المخزون زاد التدفق"))
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    return save(fig, "thinking_in_systems_fig3_interest.png")


# ------------------------------------------- fig 4: inventory with delays
def fig_inventory():
    days = 100
    demand = np.array([20.0] * 25 + [22.0] * 75)
    perception_delay, response_delay, delivery_delay = 5, 3, 5

    def run(perc, resp, deliv):
        inv = 200.0
        # المبيعات المدركة: تنعيم من الدرجة الأولى للمبيعات الفعلية
        # عبر تأخير الإدراك (معادلات الملحق)، لا متوسط الطلب.
        perceived = 20.0
        # طلبات في خط التسليم أصلًا عند التوازن (20 في اليوم)
        pipeline = [(k, 20.0) for k in range(deliv)]
        inv_hist = []
        for d in range(days):
            sales = min(inv, demand[d])
            if perc > 0:
                perceived += (sales - perceived) / perc
            else:
                perceived = sales
            desired = perceived * 10
            discrepancy = desired - inv
            order = max(0.0, perceived + discrepancy / max(resp, 1))
            # خط التسليم: طلب اليوم يصل بعد deliv يومًا؛
            # وإن كان deliv صفرًا يصل طلب اليوم نفسه.
            pipeline.append((d + deliv, order))
            delivery = sum(q for (arr, q) in pipeline if arr <= d)
            pipeline = [(arr, q) for (arr, q) in pipeline if arr > d]
            inv = inv + delivery - sales
            inv_hist.append(inv)
        return np.array(inv_hist)

    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(run(0, 1, 0), lw=2, label=ar("بلا تأخيرات"))
    ax.plot(run(perception_delay, response_delay, delivery_delay), lw=2,
            label=ar("تأخيرات 5 / 3 / 5 أيام"))
    ax.plot(run(5, 6, 5), lw=2, ls="--",
            label=ar("استجابة أبطأ (6 أيام): التذبذب يخمد"))
    ax.axhline(220, color="gray", ls=":", label=ar("المخزون المطلوب الجديد (220)"))
    ax.set_xlabel(ar("الأيام"))
    ax.set_ylabel(ar("سيارات في المعرض"))
    ax.set_title(ar("التأخير في حلقة موازِنة يصنع التذبذب — والاستجابة الأبطأ قد تهدّئه"))
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    return save(fig, "thinking_in_systems_fig4_inventory.png")


# ------------------------------------------- fig 5: fishery (renewable resource)
def fig_fishery():
    def run(yield_factor, years=200):
        resource, capital = 1000.0, 5.0
        harvest_hist, capital_hist, resource_hist = [], [], []
        for _ in range(years):
            frac = min(1.0, resource / 1000.0)
            yld = min(1.0, yield_factor * frac)
            price = 1.2 + 2.0 * (1 - frac)
            cost = 0.30 + 3.0 * (1 - frac)  # fishing gets costlier as fish scarcer
            harvest = capital * yld
            regen = resource * 3.0 * (frac ** 2) * (1 - frac) if resource < 1000 else 0.0
            profit = price * harvest - capital * cost
            invest = min(profit, capital * 0.10) if profit > 0 else 0.0
            depr = capital / 20.0
            resource = min(1000.0, max(0.0, resource + regen - harvest))
            capital = max(0.0, capital + invest - depr)
            harvest_hist.append(harvest)
            capital_hist.append(capital)
            resource_hist.append(resource)
        return (np.array(harvest_hist), np.array(capital_hist),
                np.array(resource_hist))

    fig, axes = plt.subplots(3, 1, figsize=(7, 7), sharex=True)
    labels = [(0.7, ar("كفاءة عادية: توازن مستدام")),
              (1.0, ar("كفاءة أعلى: تجاوز وتذبذب ثم تعافٍ")),
              (1.6, ar("كفاءة قصوى: تجاوز ثم انهيار"))]
    for yf, lab in labels:
        h, c, r = run(yf)
        axes[0].plot(h, lw=1.8, label=lab)
        axes[1].plot(c, lw=1.8, label=lab)
        axes[2].plot(r, lw=1.8, label=lab)
    axes[0].set_ylabel(ar("الصيد السنوي"))
    axes[1].set_ylabel(ar("رأس المال (القوارب)"))
    axes[2].set_ylabel(ar("مخزون السمك"))
    axes[2].set_xlabel(ar("السنوات"))
    axes[0].set_title(ar("مورد متجدد: الكفاءة الأعلى قد تدمر المورد نفسه"))
    axes[0].legend(fontsize=9)
    for ax in axes:
        ax.grid(alpha=0.3)
    fig.tight_layout()
    return save(fig, "thinking_in_systems_fig5_fishery.png")


if __name__ == "__main__":
    for fn in (fig_bathtub, fig_coffee, fig_interest, fig_inventory, fig_fishery):
        fn()
    print("ALL FIGURES DONE")
