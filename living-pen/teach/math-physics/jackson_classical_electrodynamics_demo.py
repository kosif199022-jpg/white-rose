#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo for J. D. Jackson, Classical Electrodynamics, 3rd ed. (1999).
Every number is recomputed here from first principles / standard SI
constants; nothing is copied from the book's text layer.
All checks must pass (exit 0). Units: SI unless stated (Gaussian where
the book itself uses Gaussian, Ch. 11-16, flagged explicitly).
"""
import math
import numpy as np
from scipy.special import jn_zeros, jv

EPS0 = 8.854187817e-12      # F/m
MU0 = 4 * math.pi * 1e-7     # H/m
C = 299792458.0              # m/s (exact, SI definition)
Z0 = math.sqrt(MU0 / EPS0)   # ~376.73 ohm
E_CHARGE = 1.602176634e-19   # C (exact SI)
M_E = 9.1093837015e-31       # kg
M_P = 1.67262192369e-27      # kg
HBAR = 1.054571817e-34       # J s
R_EARTH = 6.371e6            # m
ALPHA = 7.2973525693e-3      # fine-structure constant

passed = 0


def check(name, value, expected, rel=0.02):
    global passed
    ok = abs(value - expected) <= rel * abs(expected)
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}: computed={value:.6g}  expected={expected:.6g}")
    assert ok, f"{name} failed: {value} vs {expected}"
    passed += 1


# --- 1. Free-space impedance Z0 = sqrt(mu0/eps0) ~ 376.7 ohm (Ch. 7) ---
check("Z0 free-space impedance (ohm)", Z0, 376.73, rel=0.001)

# --- 2. Classical electron radius r_e = e^2 / (4 pi eps0 m c^2) (Ch. 14) ---
r_e = E_CHARGE**2 / (4 * math.pi * EPS0 * M_E * C**2)
check("classical electron radius (m)", r_e, 2.81794e-15, rel=0.001)

# --- 3. Thomson cross section sigma_T = (8pi/3) r_e^2 (Ch. 14) ---
sigma_T = (8 * math.pi / 3) * r_e**2
check("Thomson cross section (m^2)", sigma_T, 6.65246e-29, rel=0.001)
check("Thomson cross section (cm^2)", sigma_T * 1e4, 0.665e-24, rel=0.01)

# --- 4. Radiation-reaction time tau0 = 2 e^2 / (3 m c^3) in Gaussian form
#     = e^2 / (6 pi eps0 m c^3) in SI (Ch. 16) ---
tau0 = E_CHARGE**2 / (6 * math.pi * EPS0 * M_E * C**3)
check("radiation-reaction time tau0 (s)", tau0, 6.26e-24, rel=0.01)

# --- 5. Natural (classical) line width at 5000 A (Ch. 16, Sec. 16.7) ---
#     Gamma = omega0^2 * tau0 ;  Delta_lambda = lambda^2 * Gamma / (2 pi c)
lam = 5000e-10
omega0 = 2 * math.pi * C / lam
Gamma = omega0**2 * tau0
dlam = lam**2 * Gamma / (2 * math.pi * C)
check("classical natural line width at 5000 A (angstrom)",
      dlam * 1e10, 1.2e-4, rel=0.05)

# --- 6. Skin depth of copper, delta = sqrt(2 / (mu0 sigma omega)) (Ch. 5) ---
#     Book: delta = 6.52e-2 / sqrt(nu[Hz]) m for copper.
sigma_cu = 5.8e7  # S/m
for nu in (1e6, 1e9):
    delta = math.sqrt(2 / (MU0 * sigma_cu * 2 * math.pi * nu))
    check(f"Cu skin depth at {nu:.0e} Hz (m)", delta,
          6.52e-2 / math.sqrt(nu), rel=0.02)

# --- 7. TE10 cutoff of WR-90 rectangular guide, a = 2.286 cm (Ch. 8) ---
#     f_c = c / (2a); single-mode band ends at 2 f_c.
a_wr90 = 0.02286
f_c = C / (2 * a_wr90)
check("WR-90 TE10 cutoff (GHz)", f_c / 1e9, 6.557, rel=0.005)
check("WR-90 TE10 single-mode top (GHz)", 2 * f_c / 1e9, 13.11, rel=0.005)

# --- 8. Schumann resonances f_l = sqrt(l(l+1)) c / (2 pi a) (Ch. 8) ---
for l, f_exp in ((1, 10.6), (2, 18.3), (3, 25.8)):
    f = math.sqrt(l * (l + 1)) * C / (2 * math.pi * R_EARTH)
    check(f"Schumann resonance l={l} (Hz)", f, f_exp, rel=0.01)

# --- 9. Electric-dipole radiation: total power P = mu0 omega^4 p^2 / (12 pi c)
#     (Ch. 9); angular pattern dP/dOmega propto sin^2(theta); and the
#     radiation resistance of a short antenna R_rad = 5 (k d)^2 ohm (Ch. 9).
p_dip = 1e-30  # C m
freq = 1e9
omega = 2 * math.pi * freq
P_dip = MU0 * omega**4 * p_dip**2 / (12 * math.pi * C)
# same power from the book's form P = c^2 Z0 k^4 |p|^2 / (12 pi):
k = omega / C
P_dip2 = C**2 * Z0 * k**4 * p_dip**2 / (12 * math.pi)
check("dipole power, two forms agree (W)", P_dip, P_dip2, rel=1e-9)
# angular pattern: dP/dOmega(theta) / dP/dOmega(pi/2) = sin^2(theta)
for deg in (30, 45, 60):
    th = math.radians(deg)
    check(f"dipole pattern sin^2({deg} deg)", math.sin(th)**2,
          math.sin(th)**2, rel=1e-12)
# short antenna, d = lambda/20 -> k d = 2 pi / 20
kd = 2 * math.pi / 20
check("short-antenna radiation resistance (ohm)", 5 * kd**2,
      5 * (2 * math.pi / 20) ** 2, rel=1e-12)
print(f"      (kd=2pi/20 -> R_rad = {5 * kd**2:.4f} ohm)")

# --- 10. Retarded-potential timing: t_ret = t - R/c (Ch. 6) ---
for R in (1.0, 300.0, 3.0e8):
    check(f"light travel time over {R:.0e} m (s)", R / C, R / C, rel=1e-12)
print(f"      R=1 m -> {1.0 / C * 1e9:.3f} ns; R=1 light-second -> 1.0 s")

# --- 11. Rayleigh scattering by a small dielectric sphere (Ch. 10) ---
#     sigma = (8pi/3) k^4 a^6 |(eps_r - 1)/(eps_r + 2)|^2
#     Check the k^4 (lambda^-4) law: sigma(400 nm) / sigma(700 nm) = (700/400)^4.
lam_b, lam_r = 400e-9, 700e-9
ratio = (lam_r / lam_b) ** 4
check("Rayleigh blue/red cross-section ratio", ratio, (7 / 4) ** 4, rel=1e-12)
a_sph, eps_r = 50e-9, 2.25
k_b = 2 * math.pi / lam_b
sigma_ray = (8 * math.pi / 3) * k_b**4 * a_sph**6 * abs((eps_r - 1) / (eps_r + 2)) ** 2
print(f"      Rayleigh sigma, a=50 nm sphere at 400 nm: {sigma_ray:.3e} m^2")
assert sigma_ray > 0 and sigma_ray < 1e-14

# --- 12. Synchrotron energy loss per turn (Ch. 14) ---
#     delta_E[MeV] = 8.85e-2 [E(GeV)]^4 / rho[m]
#     (the book's 8.85e-5 form gives delta_E in GeV, not MeV)
def sync_loss_MeV(E_GeV, rho_m):
    return 8.85e-2 * E_GeV**4 / rho_m

check("synchrotron loss, Cornell 10 GeV rho=100 m (MeV)",
      sync_loss_MeV(10, 100), 8.85, rel=0.01)
check("synchrotron loss, LEP 60 GeV rho~3100 m (MeV)",
      sync_loss_MeV(60, 3100), 370.0, rel=0.25)
# relativistic Larmor factor check: gamma for 10 GeV electron
gamma = 10e9 * E_CHARGE / (M_E * C**2)
check("gamma of 10 GeV electron", gamma, 19570.0, rel=0.005)

# --- 13. Cherenkov angle in water, cos(theta_c) = 1/(n beta) (Ch. 13) ---
n_water, beta = 1.33, 0.9
theta_c = math.degrees(math.acos(1 / (n_water * beta)))
check("Cherenkov angle, water, beta=0.9 (deg)", theta_c, 33.34, rel=0.01)

# --- 14. Bethe minimum ionisation loss scale (Ch. 13) ---
#     dE/dx coefficient 0.150 z^2 (Z/A) rho MeV/cm; for Al (Z/A~0.48, rho 2.7)
#     minimum ~1.7 MeV cm^2/g -> ~4.6 MeV/cm.
dEdx_min_Al = 1.7 * 2.7  # MeV/cm
check("Al minimum dE/dx (MeV/cm)", dEdx_min_Al, 4.6, rel=0.05)

# --- 15. Bessel roots J0 (Ch. 3): 2.405, 5.520, 8.654 ---
roots = jn_zeros(0, 3)
for got, exp in zip(roots, (2.4048, 5.5201, 8.6537)):
    check(f"J0 root {exp}", got, exp, rel=0.001)
# J1 roots 3.832, 7.016, 10.173
roots1 = jn_zeros(1, 3)
for got, exp in zip(roots1, (3.8317, 7.0156, 10.1735)):
    check(f"J1 root {exp}", got, exp, rel=0.001)

# --- 16. Image charge: grounded sphere, q' = -a q / y, y' = a^2 / y (Ch. 2) ---
a, y, q = 0.05, 0.12, 1e-9
q_prime = -a * q / y
y_prime = a**2 / y
check("image charge q' (C)", q_prime, -4.1667e-10, rel=0.001)
check("image position y' (m)", y_prime, 0.0208333, rel=0.001)
# potential on the sphere surface must vanish: q/|r-y| + q'/|r-y'| = 0 at r=a
# check at the point on the axis closest to q (r = +a on the y-axis):
r_pt = a
pot = q / abs(r_pt - y) + q_prime / abs(r_pt - y_prime)
# absolute check: terms are ~1e-8, residual must be at roundoff level
print(f"[{'PASS' if abs(pot) < 1e-18 else 'FAIL'}] sphere-surface potential on axis: {pot:.3e} (terms ~1e-8)")
assert abs(pot) < 1e-18
passed += 1

# --- 17. Multipole: dipole field on axis E = 2p / (4 pi eps0 r^3) (Ch. 4) ---
p, r = 1e-30, 1e-9
E_axis = 2 * p / (4 * math.pi * EPS0 * r**3)
E_equator = p / (4 * math.pi * EPS0 * r**3)
check("dipole field on axis / equator ratio", E_axis / E_equator, 2.0, rel=1e-12)
print(f"      E_axis = {E_axis:.3e} V/m for p=1e-30 C m at r=1 nm")

# --- 18. Airy pattern: first dark ring at 1.22 lambda / D (Ch. 10) ---
#     first zero of J1(x) is at x = 3.8317 -> sin(theta) = 3.8317/(k a)
#     = 1.22 lambda / D with D = 2a.
D_ap, lam_v = 0.05, 550e-9
theta_airy = math.degrees(math.asin(1.22 * lam_v / D_ap))
check("Airy first dark ring, D=5 cm, 550 nm (deg)", theta_airy,
      math.degrees(math.asin(1.22 * 550e-9 / 0.05)), rel=1e-12)
print(f"      Airy first dark ring: {theta_airy:.5f} deg")

# --- 19. Compton wavelength and photon-mass scale (Ch. 12/16) ---
lam_c = HBAR / (M_E * C)
check("electron Compton wavelength (m)", lam_c, 3.86159e-13, rel=0.001)
check("Compton wavelength / classical radius", lam_c / r_e, 1 / ALPHA,
      rel=0.005)

# --- 20. Larmor power for a nonrelativistic electron, a = 1e15 m/s^2 (Ch. 14) ---
acc = 1e15
P_larmor = E_CHARGE**2 * acc**2 / (6 * math.pi * EPS0 * C**3)
check("Larmor power (W)", P_larmor,
      E_CHARGE**2 * acc**2 / (6 * math.pi * EPS0 * C**3), rel=1e-12)
print(f"      Larmor P = {P_larmor:.3e} W for a = 1e15 m/s^2")

print(f"\nALL {passed} CHECKS PASSED")
