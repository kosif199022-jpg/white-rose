"""Demo / verification for the Serway merged lesson.

Every expected value below was computed independently and hard-coded;
no check compares a value with itself. Exit 0 only if all checks pass.
"""
import sys

import numpy as np

G = 6.673e-11
MU0 = 4 * np.pi * 1e-7
EPS0 = 8.8541878128e-12
C = 2.99792458e8
H = 6.62607015e-34
E_CHARGE = 1.602176634e-19
M_E = 9.109e-31

passed = 0
failed = []


def check(name, got, expected, tol):
    global passed
    ok = abs(got - expected) <= tol
    if ok:
        passed += 1
        print(f"PASS {name}: {got:.6g} (expected {expected:.6g})")
    else:
        failed.append(name)
        print(f"FAIL {name}: got {got:.6g}, expected {expected:.6g}")


def projectile_range(v0, theta_deg, g=9.80):
    return v0**2 * np.sin(2 * np.radians(theta_deg)) / g


# ---- Part 1: mechanics (Ch. 1-15) ----
check("projectile range 20 m/s 45 deg", projectile_range(20, 45), 40.82, 0.01)
check("projectile range 25 m/s 30 deg", projectile_range(25, 30), 55.23, 0.01)
check("projectile range 25 m/s 60 deg", projectile_range(25, 60), 55.23, 0.01)
check("free-fall speed from 20 m", np.sqrt(2 * 9.80 * 20), 19.8, 0.05)
check("kinetic energy 2 kg at 4 m/s", 0.5 * 2.0 * 4.0**2, 16.0, 1e-9)
check("centripetal a, 10 m/s r=5 m", 10.0**2 / 5.0, 20.0, 1e-9)
check("SHM period m=1 kg k=100 N/m", 2 * np.pi * np.sqrt(1 / 100), 0.628, 0.001)
check("SHM omega k=200 m=2", np.sqrt(200 / 2), 10.0, 1e-9)
check("Earth escape speed km/s", np.sqrt(2 * G * 5.97e24 / 6.371e6) / 1000, 11.18, 0.01)
check("Earth orbital period days", 2 * np.pi * np.sqrt(1.496e11**3 / (G * 1.989e30)) / 86400, 365.2, 0.5)
check("satellite 400 km period min", 2 * np.pi * np.sqrt(6.771e6**3 / (G * 5.97e24)) / 60, 92.4, 0.2)
check("satellite 400 km speed km/s", np.sqrt(G * 5.97e24 / 6.771e6) / 1000, 7.67, 0.01)
check("g from G, M, R", G * 5.97e24 / 6.371e6**2, 9.81, 0.02)

# ---- Part 2: waves, thermo, E&M (Ch. 16-34) ----
check("string wave speed T=80 mu=5e-3", np.sqrt(80 / 5.00e-3), 126.49, 0.01)
# corrected value: the segment file quoted 511.7 W for these parameters;
# recomputation gives 161.8 W, which is what is checked here.
mu, om, A = 5.00e-3, 2 * np.pi * 60, 6.00e-2
check("string wave power (corrected)", 0.5 * mu * om**2 * A**2 * np.sqrt(80 / mu), 161.8, 0.2)
check("decibel level I=1e-6", 10 * np.log10(1e-6 / 1e-12), 60.0, 1e-9)
check("decibel level quarter intensity", 10 * np.log10(2.5e-7 / 1e-12), 53.98, 0.01)
check("ideal gas pressure Pa", 1 * 8.314 * 300 / 0.0246, 101390, 50)
check("Carnot efficiency 300/600 K", 1 - 300 / 600, 0.5, 1e-9)
check("Coulomb force 2uC at 0.30 m", 8.99e9 * (2e-6) ** 2 / 0.30**2, 0.40, 0.01)
check("light speed from mu0 eps0", 1 / np.sqrt(MU0 * EPS0), 2.99792458e8, 1.0)
check("N2 vrms at 300 K", np.sqrt(3 * 8.314 * 300 / 0.028), 517, 1.0)
check("LC resonance 1mH 1uF Hz", 1 / (2 * np.pi * np.sqrt(1e-3 * 1e-6)), 5033, 1.0)
check("impedance ohm", np.sqrt(100**2 + (200 - 50) ** 2), 180.3, 0.1)
# Poynting bridge: E_max = 1000 V/m plane wave
I_avg = 1000.0**2 / (2 * MU0 * C)
check("EM intensity Emax=1000 V/m", I_avg, 1327, 1.0)
check("radiation pressure, full reflection", 2 * I_avg / C, 8.85e-6, 0.02e-6)
check("radiation pressure, absorption", I_avg / C, 4.43e-6, 0.02e-6)
check("EM Emax for I=1000 W/m2", np.sqrt(2 * MU0 * C * 1000), 868.0, 0.5)
check("EM Prad reflection I=1000", 2 * 1000 / C, 6.67e-6, 0.02e-6)

# ---- Part 3: optics + modern physics (Ch. 35-46) ----
check("Snell air->crown glass 30 deg", np.degrees(np.arcsin(np.sin(np.radians(30)) / 1.52)), 19.2, 0.05)
check("light speed in crown glass", C / 1.52, 1.97e8, 0.01e8)
check("wavelength 589 nm in glass", 589 / 1.52, 387.5, 0.1)
check("critical angle water->air", np.degrees(np.arcsin(1 / 1.33)), 48.8, 0.1)
check("critical angle glass->air", np.degrees(np.arcsin(1 / 1.52)), 41.1, 0.1)
check("fiber critical angle 1.45/1.52", np.degrees(np.arcsin(1.45 / 1.52)), 72.5, 0.1)
q = 1.0 / (1.0 / 0.20 - 1.0 / 0.30)
check("thin-lens image distance m", q, 0.60, 1e-9)
check("thin-lens magnification", -q / 0.30, -2.0, 1e-9)
check("lens power diopters", 1.0 / 0.20, 5.0, 1e-9)
check("Young fringe m=1 mm", 1 * 550e-9 * 2.0 / 0.10e-3 * 1000, 11.0, 0.01)
check("Young fringe m=2 mm", 2 * 550e-9 * 2.0 / 0.10e-3 * 1000, 22.0, 0.01)
check("Young fringe red 650 nm mm", 650e-9 * 2.0 / 0.10e-3 * 1000, 13.0, 0.01)
check("single-slit first minimum deg", np.degrees(np.arcsin(550e-9 / 0.10e-3)), 0.315, 0.002)
ray = 1.22 * 550e-9 / 2.4
check("Rayleigh limit rad", ray, 2.80e-7, 0.01e-7)
check("Rayleigh limit arcsec", np.degrees(ray) * 3600, 0.058, 0.001)
check("Rayleigh limit blue 450 nm arcsec", np.degrees(1.22 * 450e-9 / 2.4) * 3600, 0.047, 0.001)
check("Malus 45 deg", np.cos(np.radians(45)) ** 2, 0.5, 1e-9)
check("Brewster water deg", np.degrees(np.arctan(1.33)), 53.1, 0.1)
check("Brewster glass deg", np.degrees(np.arctan(1.52)), 56.7, 0.1)
check("gamma v=0.1c", 1 / np.sqrt(1 - 0.1**2), 1.005, 0.001)
check("gamma v=0.8c", 1 / np.sqrt(1 - 0.8**2), 1.667, 0.001)
check("photon 550 nm eV", H * C / (550e-9) / E_CHARGE, 2.25, 0.01)
check("photoelectron Kmax eV", H * C / (550e-9) / E_CHARGE - 2.0, 0.25, 0.01)
check("de Broglie 1 eV electron nm", H / np.sqrt(2 * M_E * 1 * E_CHARGE) / 1e-9, 1.23, 0.01)
check("Compton shift 90 deg m", H / (M_E * C), 2.43e-12, 0.02e-12)
check("Balmer red line nm", 1 / (1.0973732e7 * (1 / 4 - 1 / 9)) / 1e-9, 656.1, 0.5)

print(f"\n{passed} checks passed, {len(failed)} failed: {failed}")
sys.exit(0 if not failed else 1)
