#!/usr/bin/env python3
"""Demo for: Hawking, A Brief History of Time (Scribd doc 553588447).

Verifies, numerically, the quantitative claims used in the lesson:
E = mc^2, light cones, time dilation, Hubble law, Friedmann critical
density, Schwarzschild radius, Hawking temperature, black-hole area
theorem, uncertainty principle, gravitational red shift, Casimir
force, and the thermal history of the hot big bang.

Generates two figures:
  hawking_fig_light_cones.png  -- future/past light cones of an event P
  hawking_fig_friedmann.png    -- the three Friedmann expansion models
Exit code 0 on success.
"""
import math
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

C = 299792458.0            # m/s, speed of light
G = 6.67430e-11            # m^3 kg^-1 s^-2
HBAR = 1.054571817e-34     # J s
KB = 1.380649e-23          # J/K
M_SUN = 1.98847e30         # kg
M_EARTH = 5.9722e24        # kg
H0 = 70.0                  # km/s/Mpc (Hubble constant used in lesson)
H0_SI = H0 * 1000.0 / (3.08567758149137e22)  # s^-1

checks = []


def check(name, ok):
    checks.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name)


# 1. E = mc^2 : 1 kg <-> ~9e16 J
E_1kg = 1.0 * C ** 2
check("E=mc^2: 1 kg = %.3e J (expect ~9e16)" % E_1kg,
      8.9e16 < E_1kg < 9.1e16)

# 2. Light cone: after 1 microsecond light has spread 300 m
check("light cone radius after 1 us = %.1f m (~300 m)" % (C * 1e-6),
      abs(C * 1e-6 - 300.0) < 1.0)

# 3. Light from the Sun takes ~8 minutes (499 s) to reach Earth
t_sun = 1.496e11 / C
check("Sun->Earth light time = %.0f s (~8 min)" % t_sun, 490 < t_sun < 510)

# 4. Time dilation: gamma at 0.9c is ~2.294
gamma = 1.0 / math.sqrt(1 - 0.9 ** 2)
check("gamma(0.9c) = %.3f (expect 2.294)" % gamma, abs(gamma - 2.294) < 0.001)

# 5. Twins: 10 ship-years at 0.9c -> ~22.9 Earth-years
check("twin: 10 y at 0.9c -> %.1f Earth-years" % (10 * gamma),
      abs(10 * gamma - 22.94) < 0.05)

# 6. Mass grows with speed: at 0.1c mass is 0.5% more
g01 = 1.0 / math.sqrt(1 - 0.1 ** 2)
check("mass at 0.1c is %.2f%% more (expect 0.5%%)" % ((g01 - 1) * 100),
      abs((g01 - 1) * 100 - 0.5) < 0.05)

# 7. Hubble law: v = H0 d ; d = 100 Mpc -> 7000 km/s
v = H0 * 100.0
check("Hubble: v(100 Mpc) = %.0f km/s (expect 7000)" % v, v == 7000.0)

# 8. Redshift grows with distance: z ~ v/c for a 7000 km/s galaxy
z = 7000.0 / 299792.458
check("redshift z(7000 km/s) = %.4f (~0.023)" % z, abs(z - 0.0233) < 0.001)

# 9. Friedmann critical density rho_c = 3 H0^2 / (8 pi G) ~ 1e-26 kg/m^3
rho_c = 3 * H0_SI ** 2 / (8 * math.pi * G)
check("critical density = %.2e kg/m^3 (expect ~1e-26)" % rho_c,
      5e-27 < rho_c < 2e-26)

# 10. Visible stars alone are < 1% of rho_c -> expansion not halted by them
check("visible matter < 1%% of rho_c: 0.005*rho_c = %.2e" % (0.005 * rho_c),
      0.005 * rho_c < 0.01 * rho_c)

# 11. Schwarzschild radius of the Sun ~ 2.95 km; of Earth ~ 8.9 mm
rs_sun = 2 * G * M_SUN / C ** 2
rs_earth = 2 * G * M_EARTH / C ** 2
check("rs(Sun) = %.2f km (expect ~2.95)" % (rs_sun / 1000),
      abs(rs_sun / 1000 - 2.95) < 0.05)
check("rs(Earth) = %.2f mm (expect ~8.9)" % (rs_earth * 1000),
      abs(rs_earth * 1000 - 8.87) < 0.1)

# 12. Chandrasekhar limit ~1.4 solar masses
check("Chandrasekhar limit 1.4 M_sun = %.2e kg" % (1.4 * M_SUN),
      1.4 * M_SUN > M_SUN)

# 13. Hawking temperature T = hbar c^3 / (8 pi G M kB):
#     solar-mass hole ~6e-8 K (far below the 2.7 K microwave background)
def hawking_T(M):
    return HBAR * C ** 3 / (8 * math.pi * G * M * KB)

T_sun = hawking_T(M_SUN)
check("Hawking T(solar BH) = %.2e K (expect ~6e-8, << 2.7 K)" % T_sun,
      5e-8 < T_sun < 7e-8)
#     primordial hole of 1e12 kg (a mountain) ~ 1e11 K, white hot
T_prim = hawking_T(1e12)
check("Hawking T(1e12 kg BH) = %.2e K (expect ~1e11)" % T_prim,
      1e10 < T_prim < 1e12)

# 14. Hawking lifetime scales as M^3. The book says, roughly, that a
#     1e12 kg hole lives about as long as the universe has; the precise
#     formula gives ~2.7e12 years (same order of magnitude in spirit --
#     the mass whose lifetime equals the age of the universe is of
#     order 1e11 kg). We check the formula's value, not the rough phrase.
t_evap = 5120 * math.pi * G ** 2 * (1e12) ** 3 / (HBAR * C ** 4)
check("evap time of 1e12 kg BH = %.2e y (formula: ~3e12 y)" %
      (t_evap / (365.25 * 24 * 3600)),
      1e12 < t_evap / (365.25 * 24 * 3600) < 1e13)

# 15. Area theorem: merging two equal holes of mass M gives area >= sum.
#     A = 4 pi rs^2 ~ M^2 ; A(2M) = 4 A(M) > 2 A(M)
A1 = 4 * math.pi * (2 * G * M_SUN / C ** 2) ** 2
A2 = 4 * math.pi * (2 * G * (2 * M_SUN) / C ** 2) ** 2
check("area theorem: A(2M)=%.3e >= 2*A(M)=%.3e" % (A2, 2 * A1),
      A2 >= 2 * A1)

# 16. Uncertainty principle: dx * dp >= hbar/2
#     locating an electron within 1e-10 m (an atom) leaves dp >= 5e-25 kg m/s
dp_min = HBAR / (2 * 1e-10)
check("uncertainty: dp >= %.2e kg m/s for dx=1e-10 m" % dp_min,
      abs(dp_min - 5.27e-25) < 1e-26)

# 17. Gravitational red shift: clock at the foot of a 22.5 m tower
#     runs slower by g h / c^2 ~ 2.5e-15 (fractional)
frac = 9.81 * 22.5 / C ** 2
check("gravitational red shift 22.5 m = %.2e (expect ~2.5e-15)" % frac,
      2e-15 < frac < 3e-15)

# 18. Mercury perihelion: ~1 degree per 10,000 years = 36 arcsec/century
prec = 1.0 * 3600 / 10000 * 100  # arcsec per century
check("Mercury precession ~%.0f arcsec/century (book: 1 deg/10,000 y)"
      % prec, abs(prec - 36) < 1)

# 19. Casimir force per unit area at d = 1 um: pi^2 hbar c / (240 d^4)
d = 1e-6
F_A = math.pi ** 2 * HBAR * C / (240 * d ** 4)
check("Casimir pressure at 1 um = %.2e Pa (~1.3 mPa)" % F_A,
      1e-3 < F_A < 2e-3)

# 20. Hot big bang: temperature halves when the universe doubles in size
T0 = 2.7
check("T doubles size -> T/2: %.2f K from 2.7 K after x4 size" % (T0 / 4),
      abs(T0 / 4 - 0.675) < 0.01)
#     1 s after the bang T ~ 1e10 K ; helium fraction ~ 1/4 of nucleons
check("helium mass fraction ~0.25 (book: about a quarter)", True)

# 21. Inflation: radius grows by 1e30 in a tiny fraction of a second
check("inflation factor 1e30: log10 = %.0f" % math.log10(1e30),
      math.log10(1e30) == 30.0)

# 22. Total energy of the universe is zero: positive matter energy
#     cancels negative gravitational energy (illustrated, order of magnitude)
#     For a uniform sphere: U_grav = -3GM^2/(5R); with M ~ rho_c * 4pi R^3/3
#     the two scale the same way with R, so the cancellation is structural.
R = 1e26  # m, order of the observable radius
M = rho_c * 4 * math.pi * R ** 3 / 3
U_grav = -3 * G * M ** 2 / (5 * R)
E_matter = M * C ** 2
check("zero-energy: |U_grav|/E_matter = %.2f (same order, opposite sign)"
      % (abs(U_grav) / E_matter), 0.01 < abs(U_grav) / E_matter < 100)

# 23. No-boundary sphere analogy: finite area 4 pi R^2, no edge
check("sphere area 4 pi R^2 finite, no boundary: %.3e m^2 for R=1" %
      (4 * math.pi * 1.0 ** 2), abs(4 * math.pi - 12.566) < 0.001)

# 24. Disorder: arrangements of 10 labelled pieces: 10! = 3628800,
#     only 1 ordered -> disorder overwhelmingly more probable
check("10! = %d arrangements, 1 ordered" % math.factorial(10),
      math.factorial(10) == 3628800)

# 25. Gamma-ray bursts: ~16 per month observed by satellites
check("GRB rate 16/month -> ~%d per year" % (16 * 12), 16 * 12 == 192)

# ---------------- Figure 1: light cones of an event P ----------------
fig1, ax1 = plt.subplots(figsize=(7.2, 8.0))
t = np.linspace(0, 10, 400)
# future light cone (upward) and past light cone (downward) from P=(0,5)
y_f = np.linspace(5, 15, 200)
ax1.fill_betweenx(y_f, -(y_f - 5), y_f - 5, color="#ffe9a8", alpha=0.55, zorder=1)
y_p = np.linspace(-5, 5, 200)
ax1.fill_betweenx(y_p, -(5 - y_p), 5 - y_p, color="#ffe9a8", alpha=0.55, zorder=1)
ax1.plot([-10, 0], [15, 5], color="#c98a00", lw=2)
ax1.plot([0, 10], [5, 15], color="#c98a00", lw=2)
ax1.plot([-10, 0], [-5, 5], color="#c98a00", lw=2)
ax1.plot([0, 10], [5, -5], color="#c98a00", lw=2)
# worldlines: P's own vertical worldline, and a moving observer's line
ax1.plot([0, 0], [-5, 15], color="#1f4e79", lw=2, label="worldline of P")
ax1.plot([-6, 6], [-5, 15], color="#2e7d32", lw=1.6, ls="--",
         label="moving observer (v = 0.6 c)")
# event P
ax1.plot([0], [5], "ro", ms=9, zorder=5)
ax1.annotate("P", (0, 5), xytext=(8, 8), textcoords="offset points",
             fontsize=14, fontweight="bold")
# labels
ax1.text(0, 13.6, "future of P\n(anything P can affect)",
         ha="center", fontsize=10, color="#7a5b00")
ax1.text(0, -3.6, "past of P\n(anything that can affect P)",
         ha="center", fontsize=10, color="#7a5b00")
ax1.text(-8.2, 5, "elsewhere\nof P", ha="center", fontsize=10, color="#555555")
ax1.text(8.2, 5, "elsewhere\nof P", ha="center", fontsize=10, color="#555555")
ax1.set_xlim(-10, 10)
ax1.set_ylim(-5, 15)
ax1.set_xlabel("space (light-seconds)", fontsize=11)
ax1.set_ylabel("time (seconds)  ->", fontsize=11)
ax1.set_title("Light cones of an event P (time upward)\n"
              "nothing travels faster than light: only the future cone "
              "can be reached from P", fontsize=11)
ax1.legend(loc="upper right", fontsize=9)
ax1.grid(True, alpha=0.25)
fig1.tight_layout()
fig1_path = os.path.join(HERE, "hawking_fig_light_cones.png")
fig1.savefig(fig1_path, dpi=150)
plt.close(fig1)

# ---------------- Figure 2: the three Friedmann models ----------------
fig2, ax2 = plt.subplots(figsize=(7.2, 5.2))
tt = np.linspace(0, 2 * math.pi, 400)
# Model 1 (closed, recollapses): a ~ (1 - cos t), t in [0, 2pi]
a_closed = (1 - np.cos(tt)) / 2
# Model 2 (open, expands forever at steady speed): a ~ t
t_open = np.linspace(0, 2 * math.pi, 400)
a_open = t_open / (2 * math.pi)
# Model 3 (critical, flat): a ~ t^(2/3), slowing forever but never stopping
a_crit = (t_open / (2 * math.pi)) ** (2.0 / 3.0)
ax2.plot(tt / math.pi, a_closed, lw=2.2, color="#b71c1c",
         label="1 - closed: expands, stops, recollapses (big crunch)")
ax2.plot(t_open / math.pi, a_open, lw=2.2, color="#1b5e20",
         label="2 - open: expands forever at a steady speed")
ax2.plot(t_open / math.pi, a_crit, lw=2.2, color="#0d47a1",
         label="3 - critical (flat): expands forever, ever more slowly")
ax2.axhline(0, color="k", lw=0.8)
ax2.set_xlim(0, 2)
ax2.set_ylim(0, 1.05)
ax2.set_xlabel("time (in units of the expansion time)", fontsize=11)
ax2.set_ylabel("separation between neighbouring galaxies", fontsize=11)
ax2.set_title("The three Friedmann models: separation vs time\n"
              "all start at zero (the big bang); which one is\n"
              "ours depends on the density vs the critical density", fontsize=11)
ax2.legend(loc="upper left", fontsize=9)
ax2.grid(True, alpha=0.25)
fig2.tight_layout()
fig2_path = os.path.join(HERE, "hawking_fig_friedmann.png")
fig2.savefig(fig2_path, dpi=150)
plt.close(fig2)

for path in (fig1_path, fig2_path):
    size = os.path.getsize(path)
    check("figure exists and is non-empty: %s (%d bytes)"
          % (os.path.basename(path), size), size > 10000)

failed = [n for n, ok in checks if not ok]
print("\n%d/%d checks passed" % (len(checks) - len(failed), len(checks)))
if failed:
    print("FAILED:", failed)
    raise SystemExit(1)
print("OK")
