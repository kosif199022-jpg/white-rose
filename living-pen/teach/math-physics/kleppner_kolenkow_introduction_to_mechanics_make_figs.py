# -*- coding: utf-8 -*-
"""توليد شكلي درس كليبنر وكولينكو: مدارات كبلر + المتذبذب المخمد والرنين."""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------- الشكل 1: مدارات كبلر — إهليلجات باختلاف مركزي والمساحات المتساوية ----------
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

# يسار: ثلاثة إهليلجات حول الشمس في البؤرة
ax = axes[0]
theta = np.linspace(0, 2 * np.pi, 600)
for e, label in [(0.0, "e = 0"), (0.5, "e = 0.5"), (0.8, "e = 0.8")]:
    a = 1.0
    r = a * (1 - e ** 2) / (1 + e * np.cos(theta))
    ax.plot(r * np.cos(theta), r * np.sin(theta), label=label, lw=1.8)
ax.plot(0, 0, "o", ms=10, color="#e69a00")
ax.text(0.06, 0.08, "Sun", fontsize=11, color="#b26a00")
ax.set_aspect("equal")
ax.set_title("Kepler orbits: ellipse, Sun at focus")
ax.set_xlabel("x / a")
ax.set_ylabel("y / a")
ax.legend()
ax.grid(True, alpha=0.3)

# يمين: قانون المساحات — قطاعات متساوية المساحة في أزمنة متساوية (e=0.5)
ax = axes[1]
e = 0.5
a = 1.0
th = np.linspace(0, 2 * np.pi, 600)
r = a * (1 - e ** 2) / (1 + e * np.cos(th))
ax.plot(r * np.cos(th), r * np.sin(th), color="#1f77b4", lw=1.8)
ax.plot(0, 0, "o", ms=10, color="#e69a00")
# قطاعان متساويان المساحة: واحد قرب الحضيض (سريع) وآخر قرب الأوج (بطيء)
for t0, t1, color in [(-0.35, 0.35, "#d62728"), (np.pi - 0.0394, np.pi + 0.0394, "#2ca02c")]:
    tt = np.linspace(t0, t1, 200)
    rr = a * (1 - e ** 2) / (1 + e * np.cos(tt))
    ax.fill(np.concatenate([[0], rr * np.cos(tt)]),
            np.concatenate([[0], rr * np.sin(tt)]),
            color=color, alpha=0.35)
    ax.plot(rr * np.cos(tt), rr * np.sin(tt), color=color, lw=2.5)
ax.text(0.55, 0.05, "fast near perihelion", color="#d62728", fontsize=9)
ax.text(-1.35, 0.55, "slow near aphelion", color="#2ca02c", fontsize=9)
ax.set_aspect("equal")
ax.set_title("Equal areas in equal times (Kepler 2nd law)")
ax.set_xlabel("x / a")
ax.set_ylabel("y / a")
ax.grid(True, alpha=0.3)

fig.tight_layout()
p1 = os.path.join(HERE, "kleppner_fig_kepler.png")
fig.savefig(p1, dpi=150)
plt.close(fig)

# ---------- الشكل 2: المتذبذب — تخميد تحت الحرج + منحنى الرنين ----------
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
t = np.linspace(0, 20, 2000)
w0 = 5.0
gamma = 1.0
wd = np.sqrt(w0 ** 2 - gamma ** 2 / 4.0)
x = np.exp(-gamma * t / 2.0) * np.cos(wd * t)
env = np.exp(-gamma * t / 2.0)
ax = axes[0]
ax.plot(t, x, color="#1f77b4", lw=1.4)
ax.plot(t, env, "--", color="#d62728", lw=1.2)
ax.plot(t, -env, "--", color="#d62728", lw=1.2)
ax.set_title("Underdamped oscillator: decaying envelope")
ax.set_xlabel("time t")
ax.set_ylabel("x(t)")
ax.grid(True, alpha=0.3)

# يمين: سعة الرنين مقابل تردد القيادة لثلاث قيم تخميد
ax = axes[1]
w = np.linspace(0.01, 10, 800)
for g, label in [(0.4, "light damping"), (1.0, "medium damping"), (3.0, "heavy damping")]:
    X = 1.0 / np.sqrt((w0 ** 2 - w ** 2) ** 2 + (g * w) ** 2)
    ax.plot(w, X, label=label, lw=1.8)
ax.axvline(w0, color="gray", ls=":", lw=1.2)
ax.text(w0 + 0.15, 0.42, "resonance", fontsize=9, color="gray")
ax.set_title("Driven oscillator: resonance amplitude")
ax.set_xlabel("driving frequency")
ax.set_ylabel("amplitude")
ax.set_ylim(0, 0.5)
ax.legend()
ax.grid(True, alpha=0.3)

fig.tight_layout()
p2 = os.path.join(HERE, "kleppner_fig_oscillator.png")
fig.savefig(p2, dpi=150)
plt.close(fig)

print("wrote", p1)
print("wrote", p2)
