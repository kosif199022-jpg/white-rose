"""Demo for the Griffiths Electrodynamics lesson (W10-428).

Verifies, with NumPy, the executable core of the lesson:
  * c = 1/sqrt(eps0*mu0)  (wave speed from Maxwell's equations)
  * electric-dipole radiated power  P = mu0 * p0^2 * omega^4 / (12*pi*c)
  * Larmor formula  P = mu0 * q^2 * a^2 / (6*pi*c)
  * retarded time  t_r = t - R/c
  * skin depth  delta = sqrt(2 / (mu*sigma*omega))
  * Fresnel normal-incidence power reflectance  R = ((n1-n2)/(n1+n2))^2
  * rectangular-waveguide TE10 cutoff  f_c = c / (2*a)

Produces two figures next to this file:
  griffiths_fig_dipole.png  (dipole radiation pattern + E-field snapshot)
  griffiths_fig_wave.png    (plane EM wave: E, B in phase; Poynting flux)
"""
import os

import numpy as np
try:
    _trapezoid = np.trapezoid  # NumPy 2.x
except AttributeError:  # NumPy 1.x: trapz
    _trapezoid = np.trapz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

# --- constants (SI) -------------------------------------------------------
EPS0 = 8.8541878128e-12   # F/m
MU0 = 4.0 * np.pi * 1e-7  # N/A^2
C = 299792458.0           # m/s
E_CHARGE = 1.602176634e-19
M_E = 9.1093837e-31

checks = []


def check(name, value, expected, rtol=1e-6):
    ok = abs(value - expected) <= rtol * abs(expected)
    checks.append((name, ok, value, expected))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {value:.6g}  (expected {expected:.6g})")
    return ok


# 1. Wave speed from Maxwell's equations
c_maxwell = 1.0 / np.sqrt(EPS0 * MU0)
check("c = 1/sqrt(eps0*mu0)", c_maxwell, C, rtol=1e-3)

# 2. Electric dipole radiation: p(t) = p0 cos(omega t)
p0 = 1.0e-30          # C m
omega = 2.0 * np.pi * 5.0e14   # optical frequency ~ 500 THz
P_dip = MU0 * p0**2 * omega**4 / (12.0 * np.pi * C)
# independent check: integrate dP/dOmega = mu0 p0^2 omega^4 sin^2(theta)/(32 pi^2 c)
theta = np.linspace(0.0, np.pi, 200001)
dP_dOmega = MU0 * p0**2 * omega**4 * np.sin(theta) ** 2 / (32.0 * np.pi**2 * C)
P_num = _trapezoid(dP_dOmega * 2.0 * np.pi * np.sin(theta), theta)
check("dipole power (analytic vs numeric integral)", P_num, P_dip, rtol=1e-6)

# 3. Larmor formula for an electron oscillating with a = 1e15 m/s^2
a_acc = 1.0e15
P_larmor = MU0 * E_CHARGE**2 * a_acc**2 / (6.0 * np.pi * C)
check("Larmor power > 0 and finite", P_larmor, 5.70833e-24, rtol=1e-6)
assert P_larmor > 0.0 and np.isfinite(P_larmor)

# 4. Retarded time
R = 3.0e8  # 1 light-second away
t = 5.0
t_r = t - R / C
check("retarded time t - R/c", t_r, 3.99931, rtol=1e-5)

# 5. Skin depth of copper at 1 MHz (sigma = 5.96e7 S/m)
sigma_cu = 5.96e7
omega_rf = 2.0 * np.pi * 1.0e6
delta = np.sqrt(2.0 / (MU0 * sigma_cu * omega_rf))
check("skin depth Cu @1MHz ~ 65 um", delta, 6.5e-5, rtol=0.05)

# 6. Fresnel normal incidence: air (n=1) -> glass (n=1.5)
n1, n2 = 1.0, 1.5
R_fres = ((n1 - n2) / (n1 + n2)) ** 2
check("Fresnel R (air->glass) = 0.04", R_fres, 0.04, rtol=1e-9)

# 7. Rectangular waveguide TE10 cutoff, a = 2 cm
a_guide = 0.02
f_c = C / (2.0 * a_guide)
check("TE10 cutoff for a=2cm = 7.4948 GHz", f_c, 7.49481145e9, rtol=1e-6)

# 8. Dipole pattern: zero along the axis, maximum at the equator
pattern = np.sin(theta) ** 2
assert abs(pattern[0]) < 1e-12 and abs(pattern[-1]) < 1e-12
assert abs(pattern[len(theta) // 2] - 1.0) < 1e-6
print("[PASS] dipole pattern: null on axis, max at equator")

# 9. Plane wave: E and B in phase, transverse, |E|/|B| = c
z = np.linspace(0.0, 4.0, 400)          # in wavelengths
k = 2.0 * np.pi
E0 = 1.0
E = E0 * np.cos(k * z)
B = (E0 / C) * np.cos(k * z)
ratio = np.max(np.abs(E)) / np.max(np.abs(B))
check("plane wave |E|/|B| = c", ratio, C, rtol=1e-9)
# Poynting vector time average <S> = E0^2 / (2 mu0 c)
S_avg = E0**2 / (2.0 * MU0 * C)
check("time-averaged <S> = E0^2/(2 mu0 c)", S_avg, 0.00132721, rtol=1e-6)

# --- Figure 1: dipole radiation -------------------------------------------
fig = plt.figure(figsize=(10, 4.2))
ax1 = fig.add_subplot(1, 2, 1, polar=True)
ax2 = fig.add_subplot(1, 2, 2)
th = np.linspace(0.0, 2.0 * np.pi, 400)
ax1.plot(th, np.sin(th) ** 2, lw=2)
ax1.set_title("dP/dΩ ∝ sin²θ\n(electric dipole, axis vertical)", fontsize=10)
ax1.set_rlabel_position(135)
# snapshot of the radiation E-field (theta component) vs angle at fixed r
ax2.plot(np.degrees(theta), np.sin(theta), lw=2)
ax2.set_xlabel("θ (degrees from dipole axis)")
ax2.set_ylabel("E_θ (relative)")
ax2.set_title("Radiation field vs polar angle", fontsize=10)
ax2.grid(True, alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "griffiths_fig_dipole.png"), dpi=150)
plt.close(fig)

# --- Figure 2: plane electromagnetic wave ----------------------------------
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 5.0), sharex=True)
ax1.plot(z, E, lw=2, label="E_x")
ax1.plot(z, B * C, lw=2, label="c·B_y (same scale)")
ax1.set_ylabel("field (relative)")
ax1.set_title("Plane EM wave in vacuum: E and B in phase, transverse to z", fontsize=10)
ax1.legend(loc="upper right")
ax1.grid(True, alpha=0.3)
S_inst = E * (B / MU0)  # S_z = E_x B_y / mu0  (here B scaled back)
S_inst = (E * B) / MU0
ax2.plot(z, S_inst / S_avg, lw=2)
ax2.set_xlabel("z (wavelengths)")
ax2.set_ylabel("S_z / <S>")
ax2.set_title("Instantaneous Poynting flux (always ≥ 0: energy flows +z)", fontsize=10)
ax2.grid(True, alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "griffiths_fig_wave.png"), dpi=150)
plt.close(fig)

print(f"figures written: griffiths_fig_dipole.png, griffiths_fig_wave.png")
n_fail = sum(1 for _, ok, _, _ in checks if not ok)
print(f"checks: {len(checks) - n_fail}/{len(checks)} passed")
raise SystemExit(0 if n_fail == 0 else 1)
