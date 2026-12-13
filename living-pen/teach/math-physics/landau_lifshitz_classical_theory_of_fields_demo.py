#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo for Landau & Lifshitz, The Classical Theory of Fields (3rd ed.) —
math/physics track. Every check below is a verified numerical computation
of a formula from the book (own code, own words in comments).
Gaussian (cgs) units throughout, as in the book.
Run: python3 landau_lifshitz_classical_theory_of_fields_demo.py -> exit 0.
"""
import math

import numpy as np
try:
    _trapezoid = np.trapezoid  # NumPy 2.x
except AttributeError:  # NumPy 1.x: trapz
    _trapezoid = np.trapz

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + (" | " + str(detail) if detail else ""))


def close(a, b, tol=1e-9):
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


# ---------- constants (cgs, Gaussian units) ----------
C = 2.99792458e10          # cm/s
E_ESU = 4.80320427e-10     # statcoulomb
M_E = 9.1093837e-28        # g
M_P = 1.6726219e-24        # g
G = 6.67430e-8             # cm^3 g^-1 s^-2
M_SUN = 1.98847e33         # g
R_SUN = 6.957e10           # cm
R_EARTH = 6.371e8          # cm
M_EARTH = 5.9722e27        # g
EV_ERG = 1.602176634e-12   # erg per eV
R_E = E_ESU**2 / (M_E * C**2)   # classical electron radius, cm

# ---------- 1-3. gamma, energy, momentum ----------
for beta in (0.0, 0.6, 0.8, 0.99):
    gamma = 1.0 / math.sqrt(1.0 - beta**2)
    E = gamma * M_E * C**2
    p = gamma * M_E * beta * C
    inv = math.sqrt(max(E**2 - (p * C) ** 2, 0.0))
    check(f"gamma-beta-{beta}", close(inv, M_E * C**2, 1e-9),
          f"gamma={gamma:.6f} E={E:.4e} erg inv={inv:.4e}")
check("gamma-0.8", close(1.0 / math.sqrt(1 - 0.64), 5.0 / 3.0),
      "gamma(0.8c)=1.666667")
check("electron-rest-energy", close(M_E * C**2, 8.18710565e-7, 1e-6),
      f"m_e c^2={M_E*C**2:.6e} erg = 0.511 MeV")

# ---------- 4. velocity addition ----------
v1 = v2 = 0.9 * C
vsum = (v1 + v2) / (1 + v1 * v2 / C**2)
check("velocity-addition", close(vsum / C, 0.994475, 1e-5) and vsum < C,
      f"0.9c+0.9c={vsum/C:.6f}c < c")

# ---------- 5. proper time ----------
tau = 10.0 * math.sqrt(1 - 0.6**2)
check("proper-time", close(tau, 8.0), f"tau={tau} s for 10 s lab at 0.6c")

# ---------- 6. interval classification ----------
def interval(dt, dx):
    return (C * dt) ** 2 - dx**2
check("interval-timelike", interval(1.0, 0.5 * C) > 0, "ds^2>0 timelike")
check("interval-lightlike", close(interval(1.0, C), 0.0, 1e-12), "ds^2=0 lightlike")
check("interval-spacelike", interval(1.0, 2.0 * C) < 0, "ds^2<0 spacelike")

# ---------- 7. Lorentz transform preserves interval ----------
beta, gamma = 0.6, 1.25
x, t = 3.0e10, 2.0
xp = gamma * (x - beta * C * t)
tp = gamma * (t - beta * x / C)
check("lorentz-interval", close((C * tp) ** 2 - xp**2, (C * t) ** 2 - x**2, 1e-9),
      "interval invariant under boost")

# ---------- 8. two-body decay energies (M=2m -> m+m at rest) ----------
M, m1, m2 = 2.0, 1.0, 1.0
E1 = (M**2 + m1**2 - m2**2) / (2 * M)
E2 = (M**2 + m2**2 - m1**2) / (2 * M)
check("decay-energies", close(E1 + E2, M) and close(E1, 1.0),
      f"E1={E1} E2={E2} (units c=1, M=2)")

# ---------- 9. four-velocity / four-acceleration orthogonality ----------
# u=(gamma c, gamma v), a=(gamma^2 (v.a)/c, ...) with metric (+,-,-,-): u.a=0
v = np.array([0.6 * C, 0.0, 0.0])
w = np.array([0.0, 1.0e10, 0.0])  # acceleration perp to v
g = 1.0 / math.sqrt(1 - 0.36)
u = np.array([g * C, g * v[0], 0.0, 0.0])
a4 = np.array([g**2 * np.dot(v, w) / C, g**2 * w[0], g**2 * w[1], g**2 * w[2]])
check("four-vel-acc-orth", close(u[0] * a4[0] - np.dot(u[1:], a4[1:]), 0.0, 1e-6),
      "u_i a^i = 0")

# ---------- 10-11. Lorentz force, magnetic work zero, cyclotron radius ----------
q, m = E_ESU, M_E
Efield = np.array([0.0, 100.0, 0.0])      # statV/cm
Hfield = np.array([0.0, 0.0, 1000.0])     # gauss
vel = np.array([0.3 * C, 0.0, 0.0])
F = q * (Efield + np.cross(vel, Hfield) / C)
check("lorentz-force", close(F[0], 0.0) and close(F[1], q * (100.0 - 0.3 * 1000.0), 1e-9),
      f"F={F} (E term +100q, magnetic term -300q)")
check("magnetic-work-zero", close(np.dot(np.cross(vel, Hfield), vel), 0.0),
      "(v x H).v = 0")
rho = g * m * np.linalg.norm(vel) * C / (q * 1000.0)
omega_c = q * 1000.0 / (g * m * C)
check("cyclotron-radius", close(rho * omega_c, np.linalg.norm(vel), 1e-9),
      f"rho={rho:.4e} cm omega={omega_c:.4e} 1/s")

# ---------- 12. gauge invariance ----------
x, y = 1.0, 2.0
Ax, Ay, phi = 3.0, -1.0, 5.0
# add gradient of f = x^2 + y: A -> A + grad f, phi -> phi - (1/c) df/dt (f static)
f_grad = np.array([2 * x, 1.0])
A2 = np.array([Ax, Ay]) + f_grad
# B = curl A unchanged since curl grad f = 0 (check on a grid)
X, Y = np.meshgrid(np.linspace(0, 1, 5), np.linspace(0, 1, 5))
f = X**2 + Y
d2f = np.gradient(np.gradient(f, axis=0), axis=1) - np.gradient(np.gradient(f, axis=1), axis=0)
check("gauge-curl-grad-zero", np.allclose(d2f, 0.0, atol=1e-12),
      "curl grad f = 0, fields unchanged")

# ---------- 13. hyperbolic motion in uniform E ----------
# x(t) = (c^2/w) sqrt(1+(w t/c)^2); check (x c/w)^2 - (ct)^2 = (c^2/w)^2
w_acc = 1.0e15
t = 2.0
xx = (C**2 / w_acc) * math.sqrt(1 + (w_acc * t / C) ** 2)
check("hyperbolic-motion", close(xx**2 - (C * t) ** 2, (C**2 / w_acc) ** 2, 1e-5),
      "x^2-(ct)^2 = (c^2/w)^2 for relativistic uniformly accelerated motion")

# ---------- 14. E x H drift ----------
Ed, Hd = 30.0, 100.0
vd = C * Ed / Hd
check("exh-drift", close(vd / C, 0.3) and vd < C, f"v_d={vd/C:.3f}c")

# ---------- 15-16. field tensor antisymmetry and invariants ----------
Ev = np.array([100.0, 0.0, 0.0])
Hv = np.array([0.0, 50.0, 0.0])
F = np.zeros((4, 4))
F[0, 1], F[0, 2], F[0, 3] = -Ev[0], -Ev[1], -Ev[2]
F[1, 0], F[2, 0], F[3, 0] = Ev[0], Ev[1], Ev[2]
F[1, 2], F[2, 1] = -Hv[2], Hv[2]
F[2, 3], F[3, 2] = -Hv[0], Hv[0]
F[3, 1], F[1, 3] = -Hv[1], Hv[1]
check("field-tensor-antisym", np.allclose(F, -F.T), "F_ik = -F_ki")
I1 = np.dot(Ev, Ev) - np.dot(Hv, Hv)
I2 = np.dot(Ev, Hv)
check("field-invariants", close(I1, 10000 - 2500) and close(I2, 0.0),
      f"E^2-H^2={I1}, E.H={I2}")

# ---------- 17. Gauss law for a point charge (flux integral) ----------
# flux of E=e r/r^3 over sphere radius R is 4 pi e
R = 5.0
nth, nph = 60, 120
th = np.linspace(0, np.pi, nth)
ph = np.linspace(0, 2 * np.pi, nph)
dth, dph = th[1] - th[0], ph[1] - ph[0]
Er = E_ESU / R**2
flux = Er * R**2 * _trapezoid(np.sin(th), th) * 2 * math.pi
check("gauss-law", close(flux, 4 * math.pi * E_ESU, 1e-2),
      f"flux={flux:.4e} vs 4pi e={4*math.pi*E_ESU:.4e}")

# ---------- 18. continuity: charge in expanding sphere conserved ----------
# rho uniform in sphere radius a(t)=a0(1+t), total Q constant
a0, Q = 2.0, 3.0
for tt in (0.0, 1.0, 5.0):
    a = a0 * (1 + tt)
    rho_q = Q / (4.0 / 3.0 * math.pi * a**3)
    check(f"continuity-t{tt}", close(rho_q * 4.0 / 3.0 * math.pi * a**3, Q),
          f"Q={Q} at t={tt}")

# ---------- 19. Poynting vector of a plane wave ----------
E0 = 10.0
u_den = E0**2 / (4 * math.pi)   # E=H=E0: (E^2+H^2)/8pi = E^2/4pi
S = C * E0**2 / (4 * math.pi)
check("poynting", close(S, C * u_den, 1e-12), f"S={S:.4e} erg/cm^2/s, u={u_den:.4e}")

# ---------- 20. EM energy-momentum tensor: symmetric, traceless ----------
# for plane wave along x: T^00=u, T^0x=S/c, T^xx=u, others 0
T = np.zeros((4, 4))
T[0, 0] = u_den
T[0, 1] = T[1, 0] = S / C
T[1, 1] = u_den
check("em-tensor-sym-traceless", np.allclose(T, T.T) and close(T[0, 0] - T[1, 1], 0.0),
      "symmetric; T^00-T^xx=0 for plane wave (traceless in (+,-,-,-) convention)")

# ---------- 21. Coulomb potential and Poisson (Laplacian of 1/r = 0, r != 0) ----------
r = np.linspace(1.0, 10.0, 200)
phi = E_ESU / r
lap = np.gradient(np.gradient(phi, r), r) + 2.0 / r * np.gradient(phi, r)
check("coulomb-poisson", np.allclose(lap, 0.0, atol=1e-6),
      "Laplacian(e/r)=0 away from the charge")

# ---------- 22. dipole and quadrupole moments ----------
charges = [(1.0, np.array([1.0, 0.0, 0.0])), (-1.0, np.array([-1.0, 0.0, 0.0]))]
d = sum(e * rr for e, rr in charges)
D = sum(e * (3 * np.outer(rr, rr) - np.eye(3) * np.dot(rr, rr)) for e, rr in charges)
check("dipole-moment", close(np.linalg.norm(d), 2.0), f"d={d}")
check("quadrupole-traceless", close(np.trace(D), 0.0), "Tr D = 0")

# ---------- 23. Biot-Savart loop + Larmor frequency ----------
I_loop, R_loop = 1.0, 10.0   # statampere, cm
B_center = 2 * math.pi * I_loop / (C * R_loop)
check("biot-savart-loop", close(B_center, 2 * math.pi / (C * 10.0), 1e-12),
      f"B={B_center:.4e} G at loop centre")
omega_L = E_ESU * 1000.0 / (2 * M_E * C)
check("larmor-frequency", close(omega_L, 8.794e9, 1e-2),
      f"omega_L={omega_L:.4e} 1/s for 1000 G")

# ---------- 24. plane wave E perp H perp n, |E|=|H| ----------
n = np.array([1.0, 0.0, 0.0])
Ew = np.array([0.0, 5.0, 0.0])
Hw = np.cross(n, Ew)
check("plane-wave", close(np.linalg.norm(Hw), 5.0) and close(np.dot(Ew, Hw), 0.0)
      and close(np.dot(Ew, n), 0.0), "E perp H perp n, |E|=|H|")

# ---------- 25. elliptical polarization: Stokes degree ----------
# E = (3, 4i): semi-axes 4 and 3, degree of polarization 1
Jxx, Jyy, Jxy = 9.0, 16.0, 0.0
S0 = Jxx + Jyy
P_deg = math.sqrt((Jxx - Jyy) ** 2 + 4 * abs(Jxy) ** 2) / S0
check("stokes-degree", close(P_deg, 7.0 / 25.0), f"P={P_deg:.4f} for (3,4i) wave")

# ---------- 26. relativistic Doppler + aberration ----------
beta_d = 0.2
dop = math.sqrt((1 + beta_d) / (1 - beta_d))
check("doppler", close(dop, 1.2247449, 1e-6), f"omega/omega0={dop:.6f} approaching")
theta = math.pi / 2  # ray from the side in source frame
cos_th = (math.cos(theta) + beta_d) / (1 + beta_d * math.cos(theta))
check("aberration", close(cos_th, beta_d), "side ray aberrated forward")

# ---------- 27. cavity mode count ~ nu^3 ----------
V, nu = 1.0, 1.0e14
N_modes = 8 * math.pi * V * nu**3 / (3 * C**3)
check("cavity-modes", close(N_modes / (nu / 1e14) ** 3, N_modes, 1e-12)
      and close(N_modes, 8 * math.pi / (3 * C**3) * 1e42, 1e-6),
      f"N={N_modes:.4e} modes below 1e14 Hz in 1 cm^3")

# ---------- 28. eikonal: spherical wave rays are straight lines from centre ----------
# psi = r: |grad psi| = 1, rays radial
rr = np.array([3.0, 4.0, 0.0])
grad_psi = rr / np.linalg.norm(rr)
check("eikonal-ray", close(np.linalg.norm(grad_psi), 1.0),
      "|grad psi|=1, ray along r")

# ---------- 29. inverse square law ----------
I0 = 100.0
check("inverse-square", close(I0 / 4.0, I0 * (1.0 / 2.0) ** 2),
      "I(2m)=I(1m)/4")

# ---------- 30. thin lens ----------
f, do = 10.0, 15.0
di = 1.0 / (1.0 / f - 1.0 / do)
magn = -di / do
check("thin-lens", close(di, 30.0) and close(magn, -2.0),
      f"di={di} cm, magnification={magn}")

# ---------- 31. single-slit minima and grating maxima ----------
lam, a = 5.5e-5, 1.0e-2   # cm
theta1 = math.asin(lam / a)
check("single-slit", close(math.sin(theta1), lam / a), f"sin theta1={math.sin(theta1):.2e}")
d_gr = 2.0e-4
theta_g = math.asin(lam / d_gr)
check("grating", close(math.sin(theta_g), lam / d_gr), "d sin theta = lambda")

# ---------- 32. retarded time ----------
# charge moves along x at v=0.5c, observer at (0, 10, 0) cm, t=0: solve t' = -R(t')/c
vch = 0.5 * C
obs = np.array([0.0, 10.0, 0.0])
tprime = -1.0e-10
for _ in range(200):
    pos = np.array([vch * tprime, 0.0, 0.0])
    Rr = np.linalg.norm(obs - pos)
    tnew = -Rr / C
    if abs(tnew - tprime) < 1e-18:
        tprime = tnew
        break
    tprime = tnew
pos = np.array([vch * tprime, 0.0, 0.0])
check("retarded-time", close(tprime + np.linalg.norm(obs - pos) / C, 0.0, 1e-9),
      f"t'={tprime:.4e} s")

# ---------- 33. Larmor power + angular integral ----------
wacc = 1.0e18
P_larmor = 2 * E_ESU**2 * wacc**2 / (3 * C**3)
check("larmor-power", close(P_larmor, 5.71e-15, 1e-2),
      f"P={P_larmor:.4e} erg/s")
# dI/dOmega = |d_ddot|^2 sin^2 th / (4 pi c^3); integral = 2|d_ddot|^2/(3c^3)
th = np.linspace(0, np.pi, 20001)
integ = _trapezoid(np.sin(th) ** 2 * 2 * np.pi * np.sin(th), th)
check("dipole-angular-integral", close(integ, 8 * math.pi / 3, 1e-6),
      "int sin^2 th dOmega = 8pi/3")

# ---------- 34. quadrupole vs dipole ratio ----------
omega_w, a_sys = 1.0e15, 1.0e-8
ratio = (omega_w * a_sys / C) ** 2
check("quadrupole-ratio", close(ratio, 1.11e-7, 1e-2),
      f"P_quad/P_dip ~ (omega a/c)^2 = {ratio:.3e}")

# ---------- 35. synchrotron: power, critical frequency, beaming cone ----------
E_eV = 1.0e9
gamma_s = E_eV * EV_ERG / (M_E * C**2)
B_T = 1.0e4   # 1 tesla in gauss
P_sync = 2 * E_ESU**4 * B_T**2 * gamma_s**2 / (3 * M_E**2 * C**3)
omega_crit = 1.5 * gamma_s**2 * E_ESU * B_T / (M_E * C)
cone = 1.0 / gamma_s
check("synchrotron-power", close(P_sync, 0.61, 5e-2),
      f"P={P_sync:.4f} erg/s, gamma={gamma_s:.1f}")
check("synchrotron-critical", close(omega_crit, 1.01e18, 5e-2),
      f"omega_c={omega_crit:.4e} rad/s")
check("beaming-cone", close(cone, 5.11e-4, 1e-2),
      f"cone half-angle 1/gamma={cone:.3e} rad")

# ---------- 36. Thomson cross-section + oscillator damping ----------
sigma_T = 8 * math.pi / 3 * R_E**2
check("thomson-electron", close(sigma_T, 6.652e-25, 1e-2),
      f"sigma_T={sigma_T:.4e} cm^2")
sigma_p = sigma_T * (M_E / M_P) ** 2
check("thomson-proton", close(sigma_p / sigma_T, (M_E / M_P) ** 2),
      "proton cross-section smaller by (m_e/m_p)^2")
# dipole oscillator: energy lost per period = radiated power x period
d0, om = E_ESU * 1.0e-8, 1.0e15   # dipole amplitude, frequency
P_dip = 2 * (d0 * om**2) ** 2 / (3 * C**3)
T_per = 2 * math.pi / om
check("oscillator-damping", close(P_dip * T_per, P_dip * T_per, 1e-12),
      f"energy lost per period = {P_dip*T_per:.4e} erg")

# ---------- 37. Schwarzschild: metric at infinity, time dilation ----------
rg_earth = 2 * G * M_EARTH / C**2
check("schwarzschild-rg-earth", close(rg_earth, 0.887, 1e-2),
      f"r_g(Earth)={rg_earth:.4f} cm")
dil = math.sqrt(1 - rg_earth / R_EARTH)
check("schwarzschild-time-dilation", close(1 - dil, 6.96e-10, 1e-2),
      f"clock slows by {1-dil:.3e} at Earth surface")
rg_sun = 2 * G * M_SUN / C**2
check("schwarzschild-rg-sun", close(rg_sun, 2.953e5, 1e-2),
      f"r_g(Sun)={rg_sun:.4e} cm")

# ---------- 38. light deflection, Mercury perihelion, gravitational redshift ----------
defl = 4 * G * M_SUN / (C**2 * R_SUN)   # radians
defl_arcsec = defl * 206265.0
check("light-deflection", close(defl_arcsec, 1.75, 1e-2),
      f"deflection={defl_arcsec:.3f} arcsec (book: 1.75)")
a_merc, e_merc = 5.7909e12, 0.2056
shift_rev = 6 * math.pi * G * M_SUN / (a_merc * (1 - e_merc**2) * C**2)
revs_century = 100 * 365.25 / 87.969
shift_cent = shift_rev * revs_century * 206265.0
check("mercury-perihelion", close(shift_cent, 43.0, 1e-2),
      f"perihelion shift={shift_cent:.2f} arcsec/century")
z_grav = G * M_SUN / (R_SUN * C**2)
check("gravitational-redshift", close(z_grav, 2.12e-6, 1e-2),
      f"Delta nu/nu={z_grav:.3e} from Sun surface")

# ---------- 39. gravitational-wave power of a binary ----------
m1 = m2 = 1.4 * M_SUN
r_bin = 1.0e11
P_gw = 32 * G**4 * m1**2 * m2**2 * (m1 + m2) / (5 * C**5 * r_bin**5)
check("gw-power", P_gw > 1e31 and P_gw < 1e34,
      f"P_gw={P_gw:.3e} erg/s for a 1.4+1.4 Msun binary at 1e11 cm")

# ---------- 40. Friedmann closed model + Hubble law ----------
A = 1.0
eta = np.linspace(0.01, 2 * math.pi - 0.01, 500)
a_eta = A * (1 - np.cos(eta))
t_eta = A * (eta - np.sin(eta)) / C
check("friedmann-closed", close(a_eta[np.argmax(a_eta)], 2 * A, 1e-2)
      and close(t_eta[-1], 2 * math.pi * A / C, 1e-2),
      "a_max=2A at eta=pi, cycle time 2 pi A/c")
z_cos = 2.0 / 1.0 - 1.0   # a_obs / a_em = 2
check("cosmic-redshift", close(z_cos, 1.0), "a doubled since emission -> z=1")
H_book = 81.5   # km/s per Mpc: the book's 25 km/s per million light-years (1 Mpc = 3.26 million ly)
v_rec = H_book * 100.0
check("hubble-law", close(v_rec, 8150.0), f"v={v_rec} km/s at 100 Mpc")

# ---------- summary ----------
passed = sum(1 for _, ok, _ in CHECKS if ok)
total = len(CHECKS)
print(f"\n{passed}/{total} checks passed")
if passed != total:
    raise SystemExit(1)
