#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""توليد شكلي درس الهندسة التفاضلية (بانشوف، تشرن، بول):
1) حلزون دائري مع إطار فرينيه (T, N, B) عند نقطة.
2) طورس ملوَّن بالانحناء الغاوسي K (موجب خارجًا، سالب داخلًا).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
from matplotlib.colors import Normalize
import matplotlib.cm as cm
import os

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------- الشكل 1: الحلزون وإطار فرينيه ----------
r, p = 2.0, 1.0
t = np.linspace(0, 4 * np.pi, 400)
x = r * np.cos(t); y = r * np.sin(t); z = p * t
t0 = 3.0
pt = np.array([r * np.cos(t0), r * np.sin(t0), p * t0])
# مشتقات تحليلية
d1 = np.array([-r * np.sin(t0), r * np.cos(t0), p])
d2 = np.array([-r * np.cos(t0), -r * np.sin(t0), 0.0])
d3 = np.array([r * np.sin(t0), -r * np.cos(t0), 0.0])
speed = np.linalg.norm(d1)
T = d1 / speed
kappa = np.linalg.norm(np.cross(d1, d2)) / speed ** 3
N = (d2 - np.dot(d2, T) * T); N = N / np.linalg.norm(N)
B = np.cross(T, N)
tau = np.dot(np.cross(d1, d2), d3) / np.linalg.norm(np.cross(d1, d2)) ** 2

fig = plt.figure(figsize=(8, 7))
ax = fig.add_subplot(111, projection="3d")
ax.plot(x, y, z, color="#1f77b4", lw=2, label="helix")
ax.scatter(*pt, color="red", s=60, zorder=5)
L = 1.6
for vec, col, lab in [(T, "green", "T"), (N, "orange", "N"), (B, "purple", "B")]:
    ax.quiver(pt[0], pt[1], pt[2], vec[0], vec[1], vec[2],
              length=L, color=col, arrow_length_ratio=0.15, lw=2)
    ax.text(pt[0] + vec[0] * (L + 0.35), pt[1] + vec[1] * (L + 0.35),
            pt[2] + vec[2] * (L + 0.35), lab, color=col, fontsize=13, weight="bold")
ax.set_title(f"Helix r=2, p=1: kappa={kappa:.2f}, tau={tau:.2f}", fontsize=13)
ax.set_xlabel("x"); ax.set_ylabel("y"); ax.set_zlabel("z")
ax.view_init(elev=18, azim=-60)
plt.tight_layout()
f1 = os.path.join(HERE, "banchoff_fig_helix.png")
plt.savefig(f1, dpi=150)
plt.close()
print("fig1:", f1, os.path.getsize(f1), "bytes")

# ---------- الشكل 2: الطورس ملوَّن بانحناء غاوس ----------
a_t, b_t = 3.0, 1.0
u = np.linspace(0, 2 * np.pi, 120)
v = np.linspace(0, 2 * np.pi, 120)
U, V = np.meshgrid(u, v)
X = (a_t + b_t * np.sin(U)) * np.cos(V)
Y = (a_t + b_t * np.sin(U)) * np.sin(V)
Z = b_t * np.cos(U)
K = np.sin(U) / (b_t * (a_t + b_t * np.sin(U)))  # الانحناء الغاوسي
norm = Normalize(vmin=K.min(), vmax=K.max())
face = cm.coolwarm(norm(K))

fig = plt.figure(figsize=(8, 7))
ax = fig.add_subplot(111, projection="3d")
ax.plot_surface(X, Y, Z, facecolors=face, rstride=1, cstride=1,
                linewidth=0, antialiased=True, shade=False)
mappable = cm.ScalarMappable(norm=norm, cmap=cm.coolwarm)
mappable.set_array(K)
cb = fig.colorbar(mappable, ax=ax, shrink=0.6, pad=0.08)
cb.set_label("Gaussian curvature K", fontsize=11)
ax.set_title("Torus a=3, b=1: K>0 outside, K<0 inside", fontsize=13)
ax.set_xlabel("x"); ax.set_ylabel("y"); ax.set_zlabel("z")
ax.view_init(elev=25, azim=-60)
plt.tight_layout()
f2 = os.path.join(HERE, "banchoff_fig_torus.png")
plt.savefig(f2, dpi=150)
plt.close()
print("fig2:", f2, os.path.getsize(f2), "bytes")
print("K range:", K.min(), "…", K.max())
