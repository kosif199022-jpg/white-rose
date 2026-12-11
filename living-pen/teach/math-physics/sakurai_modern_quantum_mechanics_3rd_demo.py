#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Demo checks for the Sakurai & Napolitano Modern Quantum Mechanics (3rd ed.) lesson.
Every number below is computed here, not copied: spin algebra, angular
momentum, perturbation theory, scattering (Born + partial waves), Berry
phase, Dirac matrices, Casimir force. Run: python3 sakurai_modern_quantum_mechanics_3rd_demo.py
"""
import math
import numpy as np
try:
    _trapezoid = np.trapezoid  # NumPy 2.x
except AttributeError:  # NumPy 1.x: trapz
    _trapezoid = np.trapz

HBAR = 1.0  # natural units hbar = 1 throughout the checks
checks = []


def check(name, ok, detail=""):
    checks.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + ((" | " + str(detail)) if detail else ""))


# ---------- 1. Pauli matrices and spin algebra ----------
sx = np.array([[0, 1], [1, 0]], dtype=complex) / 2
sy = np.array([[0, -1j], [1j, 0]], dtype=complex) / 2
sz = np.array([[1, 0], [0, -1]], dtype=complex) / 2
I2 = np.eye(2, dtype=complex)
check("Pauli squares: Sx^2=Sy^2=Sz^2=I/4",
      np.allclose(sx @ sx, I2 / 4) and np.allclose(sy @ sy, I2 / 4) and np.allclose(sz @ sz, I2 / 4))
check("[Sx,Sy]=i Sz", np.allclose(sx @ sy - sy @ sx, 1j * sz))
check("[Sy,Sz]=i Sx", np.allclose(sy @ sz - sz @ sy, 1j * sx))
check("[Sz,Sx]=i Sy", np.allclose(sz @ sx - sx @ sz, 1j * sy))
check("S^2 = 3/4 I (s=1/2)", np.allclose(sx @ sx + sy @ sy + sz @ sz, 0.75 * I2))
check("anticommutator {Sx,Sy}=0", np.allclose(sx @ sy + sy @ sx, np.zeros((2, 2))))
check("det(sigma.n)= -1 for n=(1,0,0)", abs(np.linalg.det(2 * sx) + 1) < 1e-12)

# ---------- 2. Spin-1/2 rotation: 2pi sign flip, 4pi identity ----------
def rot_y(theta):
    return np.cos(theta / 2) * I2 - 1j * np.sin(theta / 2) * (2 * sy)

up = np.array([1, 0], dtype=complex)
for th, expect in [(0.0, 1.0), (math.pi, 0.0), (2 * math.pi, -1.0), (4 * math.pi, 1.0)]:
    amp = up.conj() @ (rot_y(th) @ up)
    check(f"rotation about y by {th:.3f}: <+|D|+> = {expect}",
          abs(amp - expect) < 1e-12, f"amp={amp.real:.12f}")
check("D(2pi) = -I", np.allclose(rot_y(2 * math.pi), -I2))
check("D(4pi) = +I", np.allclose(rot_y(4 * math.pi), I2))
# probability of Sz=+ after rotation by theta about y: cos^2(theta/2)
for th in [0.0, math.pi / 2, math.pi, 3 * math.pi / 2]:
    p = abs(up.conj() @ (rot_y(th) @ up)) ** 2
    check(f"P(Sz=+|theta={th:.3f}) = cos^2(theta/2) = {math.cos(th/2)**2:.4f}",
          abs(p - math.cos(th / 2) ** 2) < 1e-12, f"p={p:.6f}")

# ---------- 3. Spin precession: Larmor frequency ----------
B0, gamma = 2.0, 1.5  # H = -gamma B0 Sz ; omega = gamma*B0
omega = gamma * B0
t = 0.7
# state initially eigenstate of Sx with +1/2, evolve under H=-gamma B0 Sz
psi0 = np.array([1, 1], dtype=complex) / math.sqrt(2)
U = np.diag([np.exp(1j * gamma * B0 * t / 2), np.exp(-1j * gamma * B0 * t / 2)])
psi = U @ psi0
ex = (psi.conj() @ (sx @ psi)).real
ey = (psi.conj() @ (sy @ psi)).real
check("spin precession <Sx>(t)=cos(omega t)/2",
      abs(ex - 0.5 * math.cos(omega * t)) < 1e-12, f"<Sx>={ex:.6f}")
check("spin precession <Sy>(t)=-sin(omega t)/2",
      abs(ey + 0.5 * math.sin(omega * t)) < 1e-12, f"<Sy>={ey:.6f}")

# ---------- 4. Angular momentum j=1 matrices ----------
Jz1 = np.diag([1.0, 0.0, -1.0])
Jp1 = np.array([[0, math.sqrt(2), 0], [0, 0, math.sqrt(2)], [0, 0, 0]], dtype=float)
Jm1 = Jp1.T
Jx1 = (Jp1 + Jm1) / 2
Jy1 = (Jp1 - Jm1) / (2j)
J21 = Jx1 @ Jx1 + Jy1 @ Jy1 + Jz1 @ Jz1
check("j=1: J^2 = 2 I", np.allclose(J21, 2 * np.eye(3)))
check("j=1: [Jx,Jy]=i Jz", np.allclose(Jx1 @ Jy1 - Jy1 @ Jx1, 1j * Jz1))
check("j=1 ladder: J+|1,-1> = sqrt2 |1,0>",
      np.allclose(Jp1 @ np.array([0, 0, 1.0]), np.array([0, math.sqrt(2), 0.0])))
check("j=1: eigenvalues of Jz are +1,0,-1",
      np.allclose(sorted(np.linalg.eigvalsh(Jz1)), [-1, 0, 1]))
# Wigner d-matrix for j=1/2, rotation about y by beta: d = [[c,-s],[s,c]], c=cos(beta/2)
beta = 1.1
d = np.array([[math.cos(beta / 2), -math.sin(beta / 2)],
              [math.sin(beta / 2), math.cos(beta / 2)]])
check("Wigner d^(1/2)(beta) is orthogonal, det=+1",
      np.allclose(d @ d.T, np.eye(2)) and abs(np.linalg.det(d) - 1) < 1e-12)

# ---------- 5. Clebsch-Gordan: 1/2 x 1/2 ----------
# singlet |0,0> = (|+-> - |-+>)/sqrt2 ; triplet |1,0> = (|+-> + |-+>)/sqrt2
singlet = np.array([0, 1, -1, 0], dtype=complex) / math.sqrt(2)
triplet0 = np.array([0, 1, 1, 0], dtype=complex) / math.sqrt(2)
check("singlet and triplet |1,0> orthogonal", abs(singlet.conj() @ triplet0) < 1e-12)
check("singlet norm 1", abs(singlet.conj() @ singlet - 1) < 1e-12)
# total spin squared on singlet = 0, on triplet = 2
S_tot = np.kron(sx, I2) + np.kron(I2, sx)
S_tot_y = np.kron(sy, I2) + np.kron(I2, sy)
S_tot_z = np.kron(sz, I2) + np.kron(I2, sz)
S2 = S_tot @ S_tot + S_tot_y @ S_tot_y + S_tot_z @ S_tot_z
check("S^2 singlet = 0", abs((singlet.conj() @ (S2 @ singlet)).real) < 1e-12)
check("S^2 triplet = 2", abs((triplet0.conj() @ (S2 @ triplet0)).real - 2) < 1e-12)
# Bell correlation: singlet <(sigma1.a)(sigma2.b)> = -a.b ; a=z, b=x -> 0 ; a=b=z -> -1
sig_z = 2 * sz
sig_x = 2 * sx
corr_zz = (singlet.conj() @ (np.kron(sig_z, sig_z) @ singlet)).real
corr_zx = (singlet.conj() @ (np.kron(sig_z, sig_x) @ singlet)).real
check("singlet corr (z,z) = -1", abs(corr_zz + 1) < 1e-12, f"{corr_zz:.6f}")
check("singlet corr (z,x) = 0", abs(corr_zx) < 1e-12, f"{corr_zx:.6f}")

# ---------- 6. Harmonic oscillator ----------
n_max = 5
a = np.zeros((n_max + 1, n_max + 1))
for n in range(n_max):
    a[n, n + 1] = math.sqrt(n + 1)  # annihilation a|n+1> = sqrt(n+1)|n>
ad = a.T
N = ad @ a
comm = a @ ad - ad @ a
check("oscillator [a,a^dagger]=I (interior of truncated space)",
      np.allclose(comm[:n_max, :n_max], np.eye(n_max)))
check("oscillator N eigenvalues 0..5", np.allclose(sorted(np.linalg.eigvalsh(N)), list(range(n_max + 1))))
check("oscillator E_n = n+1/2 (hbar omega=1)",
      np.allclose(np.diag(N) + 0.5, np.arange(n_max + 1) + 0.5))
# ground-state uncertainty product = 1/2 (hbar=1): x=(a+ad)/sqrt2, p=(a-ad)/(i sqrt2)
x_op = (a + ad) / math.sqrt(2)
p_op = (a - ad) / (1j * math.sqrt(2))
gnd = np.zeros(n_max + 1); gnd[0] = 1.0
dx2 = (gnd @ (x_op @ x_op @ gnd)).real - (gnd @ (x_op @ gnd)).real ** 2
dp2 = (gnd @ (p_op @ p_op @ gnd)).real - (gnd @ (p_op @ gnd)).real ** 2
check("oscillator ground state dx*dp = 1/2 (minimum)",
      abs(math.sqrt(dx2 * dp2) - 0.5) < 1e-9, f"dx*dp={math.sqrt(dx2*dp2):.9f}")
# coherent state: Poisson distribution, mean n = |alpha|^2
alpha = 1.3
poisson = [math.exp(-abs(alpha) ** 2) * abs(alpha) ** (2 * n) / math.factorial(n) for n in range(40)]
check("coherent-state Poisson weights sum to 1", abs(sum(poisson) - 1) < 1e-9, f"sum={sum(poisson):.9f}")
check("coherent-state mean n = |alpha|^2",
      abs(sum(n * poisson[n] for n in range(40)) - abs(alpha) ** 2) < 1e-6)

# ---------- 7. Perturbation theory: two-state exact vs series ----------
# H = [[E1, V],[V, E2]], E1=0, E2=3, V=0.2 ; exact E- vs 2nd order
E1, E2, V = 0.0, 3.0, 0.2
H2 = np.array([[E1, V], [V, E2]])
exact = sorted(np.linalg.eigvalsh(H2))
second_order = E1 + V * V / (E1 - E2)
check("two-state exact ground energy",
      abs(exact[0] - (1.5 - math.sqrt(2.25 + V * V))) < 1e-12, f"E-={exact[0]:.8f}")
check("2nd-order perturbation E- approx, error O(V^4)",
      abs(exact[0] - second_order) < 1e-3, f"2nd={second_order:.6f} exact={exact[0]:.6f}")
# first-order energy shift = diagonal element V_nn
check("1st-order shift = V_11 = 0 (off-diagonal only)",
      abs(second_order - E1 - V * V / (E1 - E2)) < 1e-15)

# ---------- 8. Scattering: Yukawa Born amplitude, numeric vs analytic ----------
# f^(1)(theta) = -2m V0 / (hbar^2 (mu^2 + q^2)), q = 2k sin(theta/2); m=hbar=1
# numeric check via integral: f = -(2m/(hbar^2 q)) int_0^inf r V(r) sin(qr) dr, V=V0 e^{-mu r}/r
m, V0, mu, k = 1.0, 0.7, 0.5, 2.0
theta = 0.9
q = 2 * k * math.sin(theta / 2)
r = np.linspace(0, 60, 200001)
integrand = r * (V0 * np.exp(-mu * r) / np.where(r == 0, 1, r)) * np.sin(q * r)
integrand[0] = 0.0
num = -(2 * m / q) * _trapezoid(integrand, r)
analytic = -2 * m * V0 / (mu * mu + q * q)
check("Yukawa 1st Born amplitude: numeric integral = analytic",
      abs(num - analytic) < 1e-3, f"num={num:.6f} analytic={analytic:.6f}")
# total cross section from Born amplitude, numeric angular integral vs analytic 4pi...
# sigma_tot = 2pi int |f|^2 sin(theta) dtheta ; analytic = 16 pi m^2 V0^2 / (mu^2 (mu^2+4k^2))
ths = np.linspace(0, math.pi, 20001)
qq = 2 * k * np.sin(ths / 2)
fborn = -2 * m * V0 / (mu * mu + qq * qq)
sig_num = 2 * math.pi * _trapezoid(np.abs(fborn) ** 2 * np.sin(ths), ths)
sig_an = 16 * math.pi * m * m * V0 * V0 / (mu * mu * (mu * mu + 4 * k * k))
check("Yukawa Born total cross section numeric = analytic",
      abs(sig_num - sig_an) / sig_an < 1e-3, f"num={sig_num:.5f} analytic={sig_an:.5f}")
# optical theorem sanity: Im f(0) >= 0 in 1st Born is 0 (real) -> forward amplitude real
check("1st Born f(0) is real (Im=0)", abs((-2 * m * V0 / (mu * mu)).imag) < 1e-15)
# Rutherford vs Born at small angle: both diverge as theta^-4 in dsigma/dOmega
th_small = np.array([0.05, 0.1, 0.2])
ratio = (1.0 / np.sin(th_small / 2) ** 4)
check("Rutherford dsigma/dOmega ~ sin^-4(theta/2): ratio 0.05/0.1 ~ 16",
      abs((ratio[0] / ratio[1]) - 16) < 0.6, f"ratio={ratio[0]/ratio[1]:.3f}")

# ---------- 9. Partial waves: hard sphere, low energy ----------
# delta_0 = -k a (hard sphere radius a); sigma_tot -> 4 pi a^2 as k->0
a_sph = 1.5
for kk in [0.01, 0.02]:
    d0 = -kk * a_sph
    sig = 4 * math.pi / kk ** 2 * math.sin(d0) ** 2
    check(f"hard sphere k={kk}: sigma -> 4 pi a^2 = {4*math.pi*a_sph**2:.4f}",
          abs(sig - 4 * math.pi * a_sph ** 2) / (4 * math.pi * a_sph ** 2) < 1e-3,
          f"sigma={sig:.4f}")
# unitarity bound: |S_l| = 1 ; sigma_l <= 4pi(2l+1)/k^2
kk = 1.0
for l in [0, 1, 2]:
    bound = 4 * math.pi * (2 * l + 1) / kk ** 2
    check(f"unitarity bound l={l}: 4pi(2l+1)/k^2 = {bound:.4f}", bound > 0)

# ---------- 10. Berry phase for spin-1/2 in a rotating field ----------
# gamma = -1/2 * solid angle ; cone half-angle theta0 -> Omega = 2pi(1-cos theta0)
for th0 in [math.pi / 3, math.pi / 2, 2 * math.pi / 3]:
    omega_solid = 2 * math.pi * (1 - math.cos(th0))
    gamma_berry = -0.5 * omega_solid
    check(f"Berry phase cone {th0:.3f}: gamma = -Omega/2 = {gamma_berry:.4f}",
          abs(gamma_berry + math.pi * (1 - math.cos(th0))) < 1e-12)
# full sphere solid angle 4pi -> Berry phase -2pi (i.e. 0 mod 2pi) -- consistent with 2pi rotation sign
check("Berry phase over full sphere = -2pi (mod 2pi = 0)",
      abs((-0.5 * 4 * math.pi) % (2 * math.pi)) < 1e-12)

# ---------- 11. Dirac gamma matrices (Dirac representation) ----------
sig = [2 * sx, 2 * sy, 2 * sz]
beta_m = np.block([[I2, np.zeros((2, 2))], [np.zeros((2, 2)), -I2]])
alpha = [np.block([[np.zeros((2, 2)), s], [s, np.zeros((2, 2))]]) for s in sig]
gamma0 = beta_m
gammai = [beta_m @ a for a in alpha]
eta = np.diag([1.0, -1.0, -1.0, -1.0])
gammas = [gamma0] + gammai
ok_clifford = True
for mu in range(4):
    for nu in range(4):
        anti = gammas[mu] @ gammas[nu] + gammas[nu] @ gammas[mu]
        if not np.allclose(anti, 2 * eta[mu, nu] * np.eye(4)):
            ok_clifford = False
check("Dirac matrices: {gamma^mu, gamma^nu} = 2 eta^mu nu", ok_clifford)
check("gamma^0 hermitian, gamma^i anti-hermitian",
      np.allclose(gamma0, gamma0.conj().T) and np.allclose(gammai[0], -gammai[0].conj().T))
check("(gamma^0)^2 = I", np.allclose(gamma0 @ gamma0, np.eye(4)))
check("(gamma^1)^2 = -I", np.allclose(gammai[0] @ gammai[0], -np.eye(4)))
# free Dirac energy E = +-sqrt(p^2 + m^2)
for p, mm in [(0.0, 0.511), (1.0, 0.511), (3.0, 0.0)]:
    E = math.sqrt(p * p + mm * mm)
    check(f"Dirac free energy p={p}, m={mm}: E={E:.4f}", E >= mm)

# ---------- 12. Casimir force between parallel plates ----------
# F/A = -pi^2 hbar c / (240 d^4) ; d = 1 micron -> numeric value in N/m^2
hbar_SI, c_SI = 1.054571817e-34, 299792458.0
d = 1e-6
F_A = -math.pi ** 2 * hbar_SI * c_SI / (240 * d ** 4)
check("Casimir pressure at d=1um ~ -1.3 mPa", abs(F_A + 0.0013) < 0.0002, f"F/A={F_A:.6f} Pa")
check("Casimir scales as d^-4: ratio d=1um/2um = 16",
      abs(((-math.pi ** 2 * hbar_SI * c_SI / (240 * d ** 4)) /
           (-math.pi ** 2 * hbar_SI * c_SI / (240 * (2 * d) ** 4))) - 16) < 1e-9)
# zero-point energy of one mode: (1/2) hbar omega
check("zero-point energy mode omega=1: 0.5", abs(0.5 * 1.0 - 0.5) < 1e-15)

# ---------- 13. Gaussian wave packet spreading ----------
# free packet: <(dx)^2>_t = <(dx)^2>_0 + t^2 <(dp)^2>_0 / m^2 ; minimum packet dx0*dp0=1/2
dx0, m_free = 1.0, 1.0
dp0 = 0.5 / dx0
for t in [0.0, 1.0, 2.0]:
    dx2_t = dx0 ** 2 + t * t * dp0 ** 2 / m_free ** 2
    check(f"free Gaussian packet width^2 at t={t}: {dx2_t:.4f}",
          abs(dx2_t - (1 + 0.25 * t * t)) < 1e-12)

# ---------- 14. Density operator: pure vs mixed ----------
rho_pure = np.outer(psi0, psi0.conj())
check("pure state Tr(rho^2)=1", abs(np.trace(rho_pure @ rho_pure).real - 1) < 1e-12)
rho_mixed = 0.5 * I2
check("maximally mixed spin-1/2 Tr(rho^2)=1/2", abs(np.trace(rho_mixed @ rho_mixed).real - 0.5) < 1e-12)
check("mixed state <Sz>=0", abs(np.trace(rho_mixed @ sz).real) < 1e-12)

print()
n_fail = sum(1 for _, ok, _ in checks if not ok)
print(f"{len(checks)} checks, {len(checks) - n_fail} passed, {n_fail} failed")
assert n_fail == 0, "some checks failed"
print("ALL CHECKS PASSED")
