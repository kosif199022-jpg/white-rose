"""Figures for the Serway merged lesson.

Fig 1: thin-lens ray diagram (p = 0.30 m, f = 0.20 m -> q = 0.60 m, M = -2.0).
Fig 2: projectile trajectories at 30 / 45 / 60 deg, v0 = 20 m/s
      (ranges 35.35 / 40.82 / 35.35 m).
"""
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ---- Fig 1: thin lens ----
fig, ax = plt.subplots(figsize=(9, 5))
p, f, q = 0.30, 0.20, 0.60
h_obj, h_img = 0.10, -0.20
# lens
ax.plot([0, 0], [-0.28, 0.28], color="black", lw=2)
ax.plot([0, 0], [-0.28, 0.28], color="black", lw=2)
ax.annotate("", xy=(0, 0.32), xytext=(0, 0.28),
            arrowprops=dict(arrowstyle="-|>", color="black"))
ax.annotate("", xy=(0, -0.32), xytext=(0, -0.28),
            arrowprops=dict(arrowstyle="-|>", color="black"))
# optical axis
ax.axhline(0, color="gray", lw=0.8, ls="--")
# focal points
for fx in (-f, f):
    ax.plot(fx, 0, "ko", ms=5)
    ax.text(fx, -0.045, "F", ha="center", fontsize=11)
# object arrow
ax.annotate("", xy=(-p, h_obj), xytext=(-p, 0),
            arrowprops=dict(arrowstyle="-|>", color="tab:blue", lw=2))
ax.text(-p, h_obj + 0.02, "object", ha="center", fontsize=10, color="tab:blue")
ax.text(-p, -0.045, "p = 0.30 m", ha="center", fontsize=9)
# image arrow (inverted)
ax.annotate("", xy=(q, h_img), xytext=(q, 0),
            arrowprops=dict(arrowstyle="-|>", color="tab:red", lw=2))
ax.text(q, h_img - 0.05, "image, M = -2.0", ha="center", fontsize=10, color="tab:red")
ax.text(q, 0.03, "q = 0.60 m", ha="center", fontsize=9)
ax.text(f, 0.03, "f = 0.20 m", ha="center", fontsize=9)
# ray 1: parallel from object top, then through far focal point
ax.plot([-p, 0], [h_obj, h_obj], color="tab:green", lw=1.4)
x1 = np.linspace(0, 0.75, 50)
ax.plot(x1, h_obj - (h_obj / f) * x1, color="tab:green", lw=1.4)
# ray 2: through lens centre, straight
x2 = np.linspace(-p, 0.75, 50)
ax.plot(x2, h_obj - (h_obj / p) * (x2 + p), color="tab:orange", lw=1.4)
# ray 3: through near focal point, then parallel
slope3 = (0 - h_obj) / (-f - (-p))
x3 = np.linspace(-p, 0, 50)
ax.plot(x3, h_obj + slope3 * (x3 + p), color="tab:purple", lw=1.4)
y_at_lens = h_obj + slope3 * p
ax.plot([0, 0.75], [y_at_lens, y_at_lens], color="tab:purple", lw=1.4)
ax.set_xlim(-0.45, 0.80)
ax.set_ylim(-0.35, 0.35)
ax.set_xlabel("distance along optical axis (m)")
ax.set_ylabel("height (m)")
ax.set_title("Thin lens: p = 0.30 m, f = 0.20 m  ->  q = 0.60 m, M = -2.0 (real, inverted, enlarged)")
ax.set_aspect("equal")
fig.tight_layout()
fig.savefig("serway_fig_lens.png", dpi=150)
plt.close(fig)

# ---- Fig 2: projectile trajectories ----
fig, ax = plt.subplots(figsize=(9, 5))
v0, g = 20.0, 9.80
for theta, color in ((30, "tab:blue"), (45, "tab:red"), (60, "tab:green")):
    th = np.radians(theta)
    t_f = 2 * v0 * np.sin(th) / g
    t = np.linspace(0, t_f, 200)
    x = v0 * np.cos(th) * t
    y = v0 * np.sin(th) * t - 0.5 * g * t**2
    R = v0**2 * np.sin(2 * th) / g
    ax.plot(x, y, color=color, lw=1.8, label=f"{theta} deg, range {R:.2f} m")
ax.axhline(0, color="black", lw=0.8)
ax.set_xlabel("horizontal distance (m)")
ax.set_ylabel("height (m)")
ax.set_title("Projectile trajectories, v0 = 20 m/s: 45 deg gives the longest range (40.82 m)")
ax.legend(fontsize=9)
ax.set_xlim(0, 45)
ax.set_ylim(0, 22)
fig.tight_layout()
fig.savefig("serway_fig_projectile.png", dpi=150)
plt.close(fig)
print("figures written")
