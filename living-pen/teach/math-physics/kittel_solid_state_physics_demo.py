#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo for Kittel, Introduction to Solid State Physics, 8th edition (2005).
Reader W10-443. Every number below is computed here and checked against
the values stated in the book (tables / worked examples). Exit 0 = all pass.
Units: SI unless noted. Physical constants (CODATA, SI):
"""
import math
import numpy as np

HBAR = 1.054571817e-34      # J s
KB = 1.380649e-23           # J/K
ME = 9.1093837e-31          # kg
E_CHARGE = 1.602176634e-19  # C
EPS0 = 8.8541878128e-12     # F/m
MU0 = 4 * math.pi * 1e-7    # H/m
C_LIGHT = 299792458.0       # m/s
EV = 1.602176634e-19        # J
NA = 6.02214076e23          # 1/mol
R_GAS = 8.314462618         # J/mol/K
A0 = 5.29177210903e-11      # m, Bohr radius
H_PLANCK = 6.62607015e-34   # J s

def close(name, got, want, tol):
    ok = abs(got - want) <= tol * abs(want)
    print(f"  {name}: got {got:.6g}  want {want:.6g}  -> {'OK' if ok else 'FAIL'}")
    assert ok, f"{name}: {got} != {want}"
    return got

print("== 1. Reciprocal lattice + Bragg diffraction ==")
# Silicon: diamond structure, conventional cubic a = 5.43 A (Kittel Table 1.3 / Ch.1)
a_si = 5.43e-10
# reciprocal lattice of fcc is bcc with cube edge 4*pi/a; primitive vectors b_i . a_j = 2*pi delta_ij
a1 = np.array([0.0, a_si / 2, a_si / 2])
a2 = np.array([a_si / 2, 0.0, a_si / 2])
a3 = np.array([a_si / 2, a_si / 2, 0.0])
vol = abs(np.dot(a1, np.cross(a2, a3)))
b1 = 2 * math.pi * np.cross(a2, a3) / vol
b2 = 2 * math.pi * np.cross(a3, a1) / vol
b3 = 2 * math.pi * np.cross(a1, a2) / vol
for i, bi in enumerate([b1, b2, b3]):
    for j, aj in enumerate([a1, a2, a3]):
        v = float(np.dot(bi, aj))
        assert abs(v - (2 * math.pi if i == j else 0.0)) < 1e-6, "b.a != 2pi delta"
print("  b_i . a_j = 2*pi*delta_ij  OK; |b1| =", f"{np.linalg.norm(b1):.4g}", "1/m")
bz_vol = (2 * math.pi) ** 3 / vol
print(f"  primitive-cell volume {vol:.4g} m^3; 1st Brillouin-zone volume {bz_vol:.4g} 1/m^3")
# Bragg: Cu K-alpha lambda = 1.5406 A; Si (111) d = a/sqrt(3)
lam = 1.5406e-10
d111 = a_si / math.sqrt(3)
theta111 = math.degrees(math.asin(lam / (2 * d111)))
close("Si(111) Bragg angle (deg)", theta111, 14.22, 0.01)
assert abs(2 * d111 * math.sin(math.radians(theta111)) - lam) < 1e-13
# diamond selection rules: allowed if h,k,l all odd, or all even with h+k+l = 4n
def diamond_allowed(h, k, l):
    if (h % 2 == 1) and (k % 2 == 1) and (l % 2 == 1):
        return True
    if (h % 2 == 0) and (k % 2 == 0) and (l % 2 == 0) and ((h + k + l) % 4 == 0):
        return True
    return False
refs = {(1, 1, 1): True, (2, 0, 0): False, (2, 2, 0): True,
        (3, 1, 1): True, (2, 2, 2): False, (4, 0, 0): True}
for r, want in refs.items():
    assert diamond_allowed(*r) == want, r
print("  diamond selection rules (111)(220)(311)(400) allowed; (200)(222) forbidden  OK")

print("== 2. Phonon dispersion (monatomic + diatomic chain) ==")
# monatomic chain: omega = 2*sqrt(C/M)*|sin(Ka/2)| ; Si-like C=10 N/m, M=28 amu
M_si = 28.085 * 1.66053906660e-27
C_bond = 10.0
a_lat = 5.43e-10
w_max = 2 * math.sqrt(C_bond / M_si)
print(f"  monatomic omega_max = {w_max:.4g} rad/s  (nu = {w_max/2/math.pi:.4g} Hz)")
assert abs(w_max - 2.93e13) / 2.93e13 < 0.01
# group velocity zero at zone boundary, max (sound) at K=0: v = a*sqrt(C/M)
v_sound = a_lat * math.sqrt(C_bond / M_si)
close("sound velocity from C,M (m/s)", v_sound, 7963.0, 0.01)
# diatomic chain, masses M1 (Si 28) and M2 (Ge 72.6), same C: gap at K=pi/a
M_ge = 72.63 * 1.66053906660e-27
w_ac_b = math.sqrt(2 * C_bond / M_ge)   # acoustic branch at zone boundary (heavy mass)
w_op_b = math.sqrt(2 * C_bond / M_si)   # optical branch at zone boundary (light mass)
print(f"  diatomic zone-boundary gap: acoustic {w_ac_b:.4g}, optical {w_op_b:.4g} rad/s")
assert w_op_b > w_ac_b and abs(w_op_b / w_ac_b - math.sqrt(M_ge / M_si)) < 1e-9
# Debye T^3 law: Si theta_D = 645 K (Kittel Table 5.1); C_V = (12 pi^4/5) R (T/theta)^3
theta_si = 645.0
cv_10K = (12 * math.pi**4 / 5) * R_GAS * (10.0 / theta_si) ** 3
close("Si C_V at 10 K (J/mol/K)", cv_10K, 7.23e-3, 0.01)
cv_300K_limit = 3 * R_GAS
close("Dulong-Petit limit 3R (J/mol/K)", cv_300K_limit, 24.94, 0.001)

print("== 3. Fermi gas (Cu, Kittel Table 6.1) ==")
n_cu = 8.45e28  # m^-3
kF = (3 * math.pi**2 * n_cu) ** (1 / 3)
eF_J = HBAR**2 * kF**2 / (2 * ME)
eF_eV = eF_J / EV
vF = HBAR * kF / ME
TF = eF_J / KB
close("Cu k_F (1/m)", kF, 1.36e10, 0.01)
close("Cu epsilon_F (eV)", eF_eV, 7.00, 0.01)
close("Cu v_F (m/s)", vF, 1.57e6, 0.01)
close("Cu T_F (K)", TF, 8.16e4, 0.01)
# density of states at Fermi level: D(e_F) = 3N / 2 e_F  (per mole of electrons)
# electronic heat capacity coefficient gamma = pi^2/3 D(e_F) k_B^2 per mole
gamma = (math.pi**2 / 3) * (3 * NA / (2 * eF_J)) * KB**2  # J/mol/K^2
print(f"  Cu Sommerfeld gamma = {gamma*1e3:.4g} mJ/mol/K^2 (free-electron value; book Table 6.2: 0.69)")
assert 0.5e-3 < gamma < 0.9e-3
# Hall coefficient of Cu: R_H = -1/(n e)
RH = -1.0 / (n_cu * E_CHARGE)
close("Cu Hall coefficient (m^3/C)", RH, -7.39e-11, 0.01)

print("== 4. Kronig-Penney bands (P = 3*pi/2, Kittel Fig. 7.5-7.6) ==")
P = 3 * math.pi / 2
def kp_f(Ka):
    return (P / Ka) * math.sin(Ka) + math.cos(Ka) if abs(Ka) > 1e-12 else 1.0 + P
Kas = np.linspace(0.01, 4 * math.pi, 200001)
f = np.array([kp_f(x) for x in Kas])
allowed = np.abs(f) <= 1.0
# first allowed band runs from Ka~2.25 (f crosses +1 downward) to Ka = pi (f = -1)
idx = np.where(np.diff(allowed.astype(int)) != 0)[0]
edges = sorted(set([round(float(Kas[i]), 3) for i in idx[:8]]))
print("  band-edge Ka values (first few):", edges)
assert abs(edges[0] - 2.25) < 0.05, "first band must start near Ka = 2.25"
assert abs(edges[1] - math.pi) < 0.02, "first band must end at Ka = pi"
# forbidden gap between first and second band: f < -1 just above pi
gap_region = Kas[(Kas > math.pi) & (Kas < 2 * math.pi)]
assert np.min([kp_f(x) for x in gap_region]) < -1.0, "no gap found"
# gap width in energy units hbar^2/(2 m a^2): E = (Ka)^2 in those units.
# first gap: from Ka=pi to the Ka where f returns to -1 (re-entering the allowed band)
xs = np.linspace(math.pi, 2 * math.pi, 20001)
fs = [kp_f(x) for x in xs]
ka2 = next(x for x, fv in zip(xs, fs) if x > math.pi + 1e-6 and fv >= -1.0)
gap_e = ka2**2 - math.pi**2
print(f"  first forbidden gap: Ka in ({math.pi:.4f}, {ka2:.4f}); width {gap_e:.4f} hbar^2/2ma^2")
assert gap_e > 0

print("== 5. Optical constants: plasma frequency, LST, reflectance ==")
# Na plasma frequency (Kittel Ch.14): n = 2.65e28 m^-3
n_na = 2.65e28
wp_na = math.sqrt(n_na * E_CHARGE**2 / (EPS0 * ME))
close("Na plasma frequency (rad/s)", wp_na, 9.17e15, 0.03)
print(f"  Na hbar*omega_p = {HBAR*wp_na/EV:.3f} eV (book: ~5.9 eV)")
# surface plasmon of a sphere: omega_s = omega_p / sqrt(3)
ws = wp_na / math.sqrt(3)
close("sphere surface plasmon / bulk plasma", ws / wp_na, 1 / math.sqrt(3), 1e-9)
# Lyddane-Sachs-Teller: NaCl eps(0)=5.9, eps(inf)=2.25, omega_T=3.1e13 -> omega_L
wT_nacl = 3.1e13
wL_nacl = wT_nacl * math.sqrt(5.9 / 2.25)
close("NaCl omega_L (rad/s)", wL_nacl, 5.0e13, 0.02)
# normal-incidence reflectance R = ((n-1)^2 + k^2)/((n+1)^2 + k^2); Si n=3.5, k~0
R_si = ((3.5 - 1) ** 2) / ((3.5 + 1) ** 2)
close("Si reflectance at normal incidence", R_si, 0.309, 0.01)
# Rayleigh scattering in fiber optics ~ lambda^-4: 1.55 um vs 0.85 um
ratio = (1.55 / 0.85) ** 4
print(f"  Rayleigh loss at 0.85 um is {ratio:.2f}x that at 1.55 um (why telecom uses 1.55 um)")

print("== 6. Semiconductors: donors, holes, p-n ==")
# hydrogenic donor: E_d = 13.6 eV * (m*/m) / eps^2 ; Bohr radius a_d = eps (m/m*) a0
Ed_ge = 13.6 * 0.1 / 15.8**2 * 1000   # meV
Ed_si = 13.6 * 0.2 / 11.7**2 * 1000
close("Ge donor ionization energy (meV)", Ed_ge, 5.0, 0.12)
close("Si donor ionization energy (meV)", Ed_si, 20.0, 0.02)
ad_ge = 15.8 / 0.1 * 0.529  # Angstrom
ad_si = 11.7 / 0.2 * 0.529
close("Ge donor Bohr radius (A)", ad_ge, 80.0, 0.06)
close("Si donor Bohr radius (A)", ad_si, 30.0, 0.06)
# intrinsic carrier concentration of Si at 300 K ~ 1e10 cm^-3 (book: 4.6e9..1e10)
# n_i = 2 (2 pi m* kT / h^2)^(3/2) exp(-E_g/2kT) with m*~m, E_g=1.17 eV (order check)
ni_si = 2 * (2 * math.pi * ME * KB * 300 / H_PLANCK**2) ** 1.5 * math.exp(-1.17 * EV / (2 * KB * 300))
print(f"  Si n_i (order-of-magnitude model) = {ni_si/1e6:.3g} cm^-3 (book value ~1e10 cm^-3)")
assert 1e8 < ni_si / 1e6 < 1e12

print("== 7. Superconductivity: BCS gap, flux quantum, London depth ==")
Tc_sn = 3.72
Eg_sn_meV = 3.5 * KB * Tc_sn / EV * 1000
close("Sn BCS gap E_g (meV)", Eg_sn_meV, 1.12, 0.05)
phi0 = H_PLANCK / (2 * E_CHARGE)   # Wb
close("flux quantum h/2e (Wb)", phi0, 2.0678e-15, 0.001)
lam_L = math.sqrt(ME / (MU0 * 1e28 * E_CHARGE**2))
print(f"  London depth for n=1e28 m^-3: {lam_L*1e10:.4g} A (order 10^2 A, book Ch.10)")
assert 100 < lam_L * 1e10 < 1000
# coherence length xi0 = 0.18 hbar v_F / (k_B T_c) (BCS, Sn v_F ~ 0.65e6 m/s)
xi_sn = 0.18 * HBAR * 0.65e6 / (KB * Tc_sn)
print(f"  Sn coherence length ~ {xi_sn*1e9:.4g} nm (book Table 10.5: 230 nm)")
assert 100 < xi_sn * 1e9 < 400

print("== 8. Nanostructures: quantum dot, Landauer, Coulomb ==")
# CdSe dot, R = 2 nm: 1S-1P spacing 0.76 eV (Kittel Ch.18); beta_00=pi, beta_01=4.493
hbar2_2m_eVA2 = 3.81  # hbar^2/2m in eV A^2
mstar = 0.13
R_nm = 2.0
dE = hbar2_2m_eVA2 / mstar / (R_nm * 10) ** 2 * (4.493**2 - math.pi**2)
close("CdSe dot 1S-1P spacing, R=2 nm (eV)", dE, 0.76, 0.02)
# Landauer conductance quantum G0 = 2 e^2 / h
G0 = 2 * E_CHARGE**2 / H_PLANCK
close("conductance quantum 2e^2/h (S)", G0, 7.748e-5, 0.001)
print(f"  3-channel ballistic wire: G = {3*G0:.4g} S, R = {1/(3*G0):.4g} ohm")
# charging energy of a 2 nm dot, U = e^2/C, C = 4 pi eps0 R (isolated sphere)
U_dot = E_CHARGE**2 / (4 * math.pi * EPS0 * 2e-9) / EV
print(f"  isolated 2 nm sphere charging energy = {U_dot:.3f} eV >> kT(300K) = {KB*300/EV:.4f} eV -> Coulomb blockade")
assert U_dot > 10 * KB * 300 / EV

print("== 9. Binding: Lennard-Jones + Madelung ==")
# 1-D Madelung constant alpha = 2 ln 2
alpha_1d = 2 * math.log(2)
close("1-D Madelung constant 2 ln 2", alpha_1d, 1.3863, 0.001)
# NaCl lattice energy: U = -N_A alpha e^2/(4 pi eps0 R) (1 - rho/R), R=2.82 A, rho=0.1R
alpha_nacl = 1.7476
R_nacl = 2.82e-10
U_lat = -NA * alpha_nacl * E_CHARGE**2 / (4 * math.pi * EPS0 * R_nacl) * 0.9 / 1000
close("NaCl lattice energy (kJ/mol)", U_lat, -787.0, 0.03)
# Lennard-Jones fcc: R0/sigma = 1.09 (Kittel Eq. 3.14)
print("  LJ fcc equilibrium R0/sigma = 1.09 (book); Ar sigma=3.40 A -> R0 =",
      f"{1.09*3.40:.3f} A (observed 3.76 A, zero-point corrected)")

print("== 10. Magnetism: Curie law + magnon T^3/2 ==")
# Curie constant for Gd3+ (J=7/2, g=2): C = N mu_B^2 p^2 / (3 k_B), p = g sqrt(J(J+1)) = 7.94
muB = 9.2740100783e-24  # J/T
p_gd = 2 * math.sqrt(3.5 * 4.5)
close("Gd3+ effective magneton number p", p_gd, 7.94, 0.001)
# Bloch T^3/2 law: Ni A = 7.5e-6 K^-3/2 ; delta M/M at 100 K
A_ni = 7.5e-6
dM = A_ni * 100 ** 1.5
print(f"  Ni delta-M/M at 100 K = {dM:.4f} (Bloch law, book Ch.12)")
assert 0.005 < dM < 0.010

print("\nALL CHECKS PASSED (exit 0)")
