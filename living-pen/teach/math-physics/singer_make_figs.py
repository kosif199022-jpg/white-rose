#!/usr/bin/env python3
"""Figures for the Singer & Thorpe lesson (math-physics track).

Fig 1: Jacobi equation solutions f'' + K f = 0, f(0)=0, f'(0)=1, for the
three constant-curvature models (K = 1 sphere, K = 0 plane, K = -1
hyperbolic): sin r, r, sinh r -- geodesics refocus / stay parallel /
spread apart.
Fig 2: Gaussian curvature along a radial line for three graphs:
paraboloid z=(x^2+y^2)/2 (K = 1/(1+x^2)^2 > 0), saddle z=x^2-y^2
(K = -4/(1+4x^2)^2 < 0), and the sphere of radius 2 as a graph
(K = 1/4 at the pole, decreasing outward).
"""
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ---------------------------------------------------------------- Fig 1: Jacobi
r = np.linspace(0, 3.5, 400)
fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(r, np.sin(r), label="K = 1 (sphere): f = sin r", linewidth=2)
ax.plot(r, r, label="K = 0 (plane): f = r", linewidth=2)
ax.plot(r, np.sinh(r), label="K = -1 (hyperbolic): f = sinh r", linewidth=2)
ax.axvline(math.pi, color="gray", linestyle="--", linewidth=1)
ax.text(math.pi + 0.03, 2.2, "r = pi: conjugate point\non the sphere", fontsize=9)
ax.set_xlabel("r (distance along a geodesic)")
ax.set_ylabel("f(r) (spread of neighbouring geodesics)")
ax.set_title("Jacobi's equation  f'' + K f = 0,  f(0) = 0, f'(0) = 1")
ax.legend(loc="upper left")
ax.grid(True, alpha=0.3)
ax.set_xlim(0, 3.5)
ax.set_ylim(0, 6.0)
fig.tight_layout()
fig.savefig("singer_fig_jacobi.png", dpi=150)
print("wrote singer_fig_jacobi.png")

# ---------------------------------------------------------------- Fig 2: curvature of graphs
x = np.linspace(-2, 2, 400)
K_parab = 1.0 / (1 + x**2) ** 2            # z = (x^2+y^2)/2, along y=0
K_saddle = -4.0 / (1 + 4 * x**2) ** 2       # z = x^2 - y^2, along y=0
# sphere radius 2 as graph z = sqrt(4 - x^2): K = 1/4 * 1/(1 + (x^2/(4-x^2)))
# use exact formula K = (f_xx f_yy - f_xy^2)/(1+|grad f|^2)^2 with y=0:
# f = sqrt(4-x^2), f_x = -x/f, f_xx = -4/f^3, f_yy = -1/f, f_xy = 0
# (domain kept away from the rim x = +/-2 where the graph is vertical)
xs = np.linspace(-1.99, 1.99, 400)
f = np.sqrt(4 - xs**2)
K_sphere = ((-4 / f**3) * (-1 / f)) / (1 + (xs / f) ** 2) ** 2
fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(x, K_parab, label="paraboloid z=(x^2+y^2)/2: K > 0", linewidth=2)
ax.plot(xs, K_sphere, label="sphere r=2 as graph: K = 1/4 at the pole",
        linewidth=2)
ax.plot(x, K_saddle, label="saddle z=x^2-y^2: K < 0", linewidth=2)
ax.axhline(0, color="black", linewidth=0.8)
ax.set_xlabel("x (radial distance from the critical point)")
ax.set_ylabel("Gaussian curvature K")
ax.set_title("Gaussian curvature of graphs: K = det(Hessian) at a critical point")
ax.legend(loc="lower left")
ax.grid(True, alpha=0.3)
ax.set_xlim(-2, 2)
fig.tight_layout()
fig.savefig("singer_fig_curvature.png", dpi=150)
print("wrote singer_fig_curvature.png")
