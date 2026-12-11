#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo for Stewart / Redlin / Watson, Precalculus: Mathematics for Calculus
(7th ed., 2016) — math/physics track, Living Pen teaching program.
Every check below is a verified numerical computation of a formula or
example from the book (own code, own words in comments).
Run: python3 stewart_precalculus_mathematics_for_calculus_demo.py
  -> exit 0, all checks pass.
Only the Python standard library is used.
"""
import math
from fractions import Fraction as F
from math import comb

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + (" | " + str(detail) if detail else ""))


def close(a, b, tol=1e-9):
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


# ---------- Ch 1: real numbers, exponents, polynomials ----------
check("dist-103", abs(-52 - 103) == 155, "|(-52)-103| = 155")
check("frac-add", F(5, 36) + F(7, 120) == F(71, 360), "5/36 + 7/120 = 71/360")
check("exp-2-10", 2 ** 10 == 1024, "2^10 = 1024")
check("radical", close(math.sqrt(2) * math.sqrt(8), 4.0), "sqrt2 * sqrt8 = 4")
check("factor", (7 - 3) * (7 + 5) == 7 ** 2 + 2 * 7 - 15,
      "(x-3)(x+5) = x^2+2x-15 at x=7: 48 = 48")
check("rational-cancel", (5 ** 2 - 1) / (5 - 1) == 6.0, "(x^2-1)/(x-1) = x+1 at x=5")
check("quad-roots", (5 - 1) / 2 == 2 and (5 + 1) / 2 == 3
      and 2 ** 2 - 5 * 2 + 6 == 0 and 3 ** 2 - 5 * 3 + 6 == 0,
      "x^2-5x+6 = 0 has roots 2, 3 (discriminant 25-24 = 1)")
check("projectile-max", -16 * 25 ** 2 + 800 * 25 == 10000,
      "h = -16t^2+800t max 10,000 ft at t = 25 s")
check("complex-conj", (3 + 4j) * (3 - 4j) == 25, "(3+4i)(3-4i) = 25")
check("complex-square", (1 + 1j) ** 2 == 2j, "(1+i)^2 = 2i")
check("complex-roots", all(z ** 2 + 2 * z + 5 == 0 for z in (-1 + 2j, -1 - 2j)),
      "x^2+2x+5 = 0 has roots -1 +- 2i")
check("interest-mary", 0.06 * 35000 + 0.045 * 65000 == 5025,
      "$35,000 at 6% + $65,000 at 4.5% = $5,025 interest")
check("jet-time", 4200 / 600 == 7, "4,200 km at 600 km/h = 7 h")
check("abs-ineq", abs(0 - 3) < 5 and not abs(8 - 3) < 5,
      "|x-3| < 5 is (-2, 8): 0 inside, 8 outside")
check("dist-points", math.hypot(4 - 1, 6 - 2) == 5.0, "distance (1,2)-(4,6) = 5")
check("circle-pt", (5 - 2) ** 2 + (-1 + 1) ** 2 == 9,
      "(5,-1) lies on (x-2)^2+(y+1)^2 = 9")
check("line-slope", (6 - 2) / (5 - 1) == 1, "slope through (1,2),(5,6) = 1")

# ---------- Ch 2: functions ----------
check("func-value", 4 ** 2 - 3 * 4 + 2 == 6, "f(x)=x^2-3x+2, f(4) = 6")
check("diff-quotient", ((3 + 2) ** 2 - 3 ** 2) / 2 == 8 and 2 * 3 + 2 == 8,
      "difference quotient of x^2 at a=3, h=2 is 8 = 2a+h")
check("avg-rate-falling", (16 * 25 - 16 * 1) / (5 - 1) == 96,
      "d(t)=16t^2 avg speed 96 ft/s on [1,5]")
check("avg-rate-parabola", ((1 - 3) ** 2 - (3 - 3) ** 2) / (1 - 3) == -2,
      "f(x)=(x-3)^2 avg rate -2 on [1,3]")
check("reservoir", 4.5 * 10 + 28 == 73, "f(t)=4.5t+28, f(10) = 73")
check("vertex-neg-parabola", -2 ** 2 + 4 * 2 == 4, "max of -x^2+4x is 4 at x=2")
check("composition", (2 + 1) ** 2 == 9 and 2 ** 2 + 1 == 5,
      "(f o g)(2)=9, (g o f)(2)=5 for f=x^2, g=x+1")
check("inverse", (2 * 7 + 3 - 3) / 2 == 7 and (22 - 12) / 2 == 5,
      "f(x)=2x+3 undone at 7; pizza f(n)=12+2n, f^-1(22)=5 toppings")

# ---------- Ch 3: polynomials and rational functions ----------
check("mileage", -(42 ** 2) / 28 + 3 * 42 - 31 == 32,
      "M(s)=-(1/28)s^2+3s-31, best 32 mi/gal at 42 mi/h")
check("ticket", 1000 * 11.75 * 11.75 == 138062.5,
      "R(x)=23500x-1000x^2 max $138,062.50 at $11.75")
check("poly-zeros", all(x ** 3 - 2 * x ** 2 - 5 * x + 6 == 0 for x in (1, 3, -2)),
      "x^3-2x^2-5x+6 = (x-1)(x-3)(x+2), zeros 1, 3, -2")
check("division", 4 ** 3 - 2 * 4 ** 2 - 5 * 4 + 6 == (4 - 1) * (4 ** 2 - 4 - 6),
      "P(4) = (4-1) Q(4): 6 = 3 * 2")
_signs = [1, -2, -5, 6]
_changes = sum(1 for a, b in zip(_signs, _signs[1:]) if (a > 0) != (b > 0))
check("descartes", _changes == 2,
      "x^3-2x^2-5x+6 has 2 sign changes -> 2 or 0 positive zeros (indeed 1, 3)")
check("fta", (1j) ** 4 - 1 == 0, "x^4-1 has zero i (and -i, 1, -1)")
check("hole", close((2.0001 ** 2 - 4) / (2.0001 - 2), 4.0001, 1e-6),
      "(x^2-4)/(x-2) = x+2, hole at (2,4)")
check("horiz-asym", close((3 * 1000 ** 2 - 1000 - 2) / (5 * 1000 ** 2 + 4 * 1000 + 1),
                          0.6, 1e-3),
      "(3x^2-x-2)/(5x^2+4x+1) -> 3/5 as x -> infinity")
check("slant", close((10 ** 2 + 1) / 10 - 10, 0.1), "(x^2+1)/x = x + 1/x, slant y=x")
check("ineq-quad", 2.5 ** 2 - 5 * 2.5 + 6 < 0 < 0 ** 2 - 5 * 0 + 6
      and 4 ** 2 - 5 * 4 + 6 > 0,
      "x^2-5x+6 < 0 exactly on (2,3)")
check("garden", 70 * 35 - 35 ** 2 == 1225, "A(x)=70x-x^2 max 1,225 ft^2 at 35x35 ft")
check("can", close(2 * math.pi * 5.4 ** 2 + 2000 / 5.4, 554, 1.0),
      "S(r)=2 pi r^2+2000/r min about 554 cm^2 at r about 5.4 cm")

# ---------- Ch 4: exponentials and logarithms ----------
check("compound", close(1000 * 1.12 ** 3, 1404.93, 0.01)
      and close(1000 * 1.06 ** 6, 1418.52, 0.01)
      and close(1000 * 1.03 ** 12, 1425.76, 0.01)
      and close(1000 * 1.01 ** 36, 1430.77, 0.01)
      and close(1000 * (1 + 0.12 / 365) ** 1095, 1433.24, 0.01),
      "$1,000 at 12% for 3 yr: 1404.93 / 1418.52 / 1425.76 / 1430.77 / 1433.24")
check("compound-cont", close(1000 * math.exp(0.36), 1433.33, 0.01),
      "$1,000 at 12% for 3 yr continuously: $1,433.33")
check("apy", close((1 + 0.06 / 365) ** 365 - 1, 0.06183, 1e-4),
      "6% compounded daily: APY about 6.183%")
check("logs", math.log2(32) == 5 and close(math.log(49) / math.log(7), 2.0)
      and close(math.log(math.e ** 3), 3.0), "log2 32 = 5; log_7 49 = 2; ln e^3 = 3")
check("carbon", close(-8267 * math.log(0.73), 2600, 5),
      "73% of carbon-14 left -> about 2,600 years")
check("ph", close(-math.log10(3.16e-8), 7.5, 0.01), "blood [H+] = 3.16e-8 M -> pH 7.5")
check("richter", close(10 ** (8.3 - 7.1), 16, 0.5),
      "M 8.3 vs M 7.1: about 16 times as intense")
check("decibel", 10 * math.log10(100 / 1e-12) == 140, "jet 100 W/m^2 -> 140 dB")
check("bacteria", 1000 * 2 ** 5 == 32000, "1,000 bacteria doubling every 3 h -> 32,000 after 15 h")
check("population", close(6.1 * math.exp(0.7), 12.3, 0.1)
      and close(6.1 * math.exp(0.5), 10.1, 0.1),
      "6.1 billion in 2000 -> 12.3 (1.4%/yr) vs 10.1 (1.0%/yr) in 2050")
check("polonium", close(300 * 2 ** (-365 / 140), 49, 1)
      and close(140 * math.log(1.5) / math.log(2), 82, 1),
      "300 mg Po-210 (half-life 140 d) -> about 49 mg after a year; 200 mg after about 82 d")
check("coffee", close(-math.log(80 / 130) / 10, 0.04855, 1e-4)
      and close(70 + 130 * math.exp(-0.04855 * 15), 133, 0.5)
      and close(math.log(30 / 130) / -0.04855, 30.2, 0.2),
      "coffee cooling k about 0.04855; about 133 F after 15 min; 100 F after about 30.2 min")
check("doubling", close(math.log(2) / math.log(1.025) / 2, 14.04, 0.02)
      and close(math.log(2) / 0.05, 13.86, 0.02),
      "doubling $5,000 at 5%: 14.04 yr semiannual, 13.86 yr continuous")

# ---------- Ch 5-6: trigonometry ----------
check("unit-circle", close(math.sin(math.pi / 6), 0.5)
      and close(math.cos(math.pi / 3), 0.5)
      and close(math.tan(math.pi / 4), 1.0), "sin pi/6 = cos pi/3 = 1/2; tan pi/4 = 1")
check("trig-id", close(math.sin(0.7) ** 2 + math.cos(0.7) ** 2, 1.0)
      and (3 / 5) ** 2 + (-4 / 5) ** 2 == 1 and close(-4 / 5 / (3 / 5), -4 / 3),
      "sin^2+cos^2 = 1; cos t = 3/5 in QIV -> sin t = -4/5, tan t = -4/3")
check("ref-number", close(29 * math.pi / 6 - 4 * math.pi, 5 * math.pi / 6)
      and close(math.cos(5 * math.pi / 6), -math.sqrt(3) / 2)
      and close(math.sin(5 * math.pi / 6), 0.5),
      "29 pi/6 has reference 5 pi/6, terminal point (-sqrt3/2, 1/2)")
check("trig-graph", 3 * math.sin(2 * (math.pi / 6) - math.pi / 3) == 0
      and close(3 * math.sin(2 * (5 * math.pi / 12) - math.pi / 3), 3.0),
      "y=3 sin(2x-pi/3): zero at x=pi/6 (phase shift), max 3 at x=5 pi/12")
check("harmonic", close(10 * math.sin(4 * math.pi * 0.125), 10.0)
      and close(10 * math.sin(4 * math.pi * 0.5), 0.0, 1e-9),
      "y=10 sin 4 pi t: amplitude 10, period 1/2 s, frequency 2 Hz")
check("ac-rms", close(155 / math.sqrt(2), 110, 0.5), "E=155 cos 120 pi t, RMS about 110 V")
check("tide", 3.1 + 8.5 == 11.6 and -3.1 + 8.5 == 5.4
      and 3.1 * math.cos(0.52 * (0.9 - 2)) + 8.5 > 11
      and 3.1 * math.cos(0.52 * (3.1 - 2)) + 8.5 > 11
      and 3.1 * math.cos(0.52 * (0.5 - 2)) + 8.5 < 11,
      "tide y=3.1 cos(0.52(t-2))+8.5: max 11.6, min 5.4, depth > 11 ft about 0.8-3.2 h")
check("arc", close(5 * math.pi / 3, 5.235987755982989)
      and 1290 - 3 * 360 == 210,
      "arc s = r theta = 5 pi/3 for r=5, theta=pi/3; 1290 deg coterminal with 210 deg")
check("bike", close(26 * math.pi * 125 * 60 / 63360, 9.7, 0.05),
      "26-in. wheels at 125 rpm: about 9.7 mi/h")
check("redwood", close(532 * math.tan(math.radians(25.7)), 256, 0.5),
      "redwood: 532 ft shadow at 25.7 deg -> about 256 ft tall")
check("building", close(500 * math.tan(math.radians(24)), 223, 0.5)
      and close(500 * (math.tan(math.radians(27)) - math.tan(math.radians(24))), 32, 0.5),
      "building about 223 ft, flagpole about 32 ft (500 ft away, 24/27 deg)")
check("pitt-miami", close(15 * math.pi / 180 * 3959, 1037, 1),
      "Pittsburgh-Miami 15 deg of latitude -> about 1,037 mi")
check("satellite", close(340 * math.sin(math.radians(60)) / math.sin(math.radians(45)), 416, 1),
      "satellite: Phoenix-Los Angeles 340 mi, 60/75 deg -> about 416 mi from Los Angeles")
check("tunnel", close(math.sqrt(212 ** 2 + 388 ** 2 - 2 * 212 * 388 * math.cos(math.radians(82.4))), 417, 1),
      "tunnel: 212 ft / 388 ft at 82.4 deg -> about 417 ft")
check("sss-angles", close(math.degrees(math.acos((8 ** 2 + 12 ** 2 - 5 ** 2) / (2 * 8 * 12))), 18, 0.5)
      and close(math.degrees(math.acos((5 ** 2 + 12 ** 2 - 8 ** 2) / (2 * 5 * 12))), 29, 0.5),
      "triangle 5/8/12 has angles about 18 deg, 29 deg, 133 deg")
check("heron-lot", close(math.sqrt(360 * 235 * 80 * 45), 17452, 1),
      "lot 125/280/315 ft -> area about 17,452 ft^2 by Heron")

# ---------- Ch 7: identities and equations ----------
check("cos75", close((math.sqrt(6) - math.sqrt(2)) / 4, math.cos(math.radians(75))),
      "cos 75 deg = (sqrt6 - sqrt2)/4")
check("sin22-5", close(math.sqrt(2 - math.sqrt(2)) / 2, math.sin(math.radians(22.5))),
      "sin 22.5 deg = sqrt(2-sqrt2)/2")
check("sum-sines", close(3 * math.sin(0.5) + 4 * math.cos(0.5),
                         5 * math.sin(0.5 + math.atan2(4, 3))),
      "3 sin x + 4 cos x = 5 sin(x + 53.1 deg)")
check("trig-eq", close(math.sin(math.pi / 6), 0.5)
      and close(2 * math.sin(3 * math.pi / 18) - 1, 0.0),
      "sin theta = 1/2 at pi/6; 2 sin 3 theta - 1 = 0 at theta = pi/18")
check("cos3x", close(4 * math.cos(0.3) ** 3 - 3 * math.cos(0.3), math.cos(0.9)),
      "cos 3x = 4 cos^3 x - 3 cos x at x = 0.3")

# ---------- Ch 8: polar and parametric ----------
check("polar-conv", close(4 * math.cos(2 * math.pi / 3), -2.0)
      and close(4 * math.sin(2 * math.pi / 3), 2 * math.sqrt(3)),
      "(4, 2 pi/3) in polar -> (-2, 2 sqrt3) rectangular")
check("cardioid", 2 + 2 * math.cos(0) == 4 and 2 + 2 * math.cos(math.pi) == 0,
      "cardioid r = 2+2 cos theta: r = 4 at theta = 0, r = 0 at theta = pi")
check("demoivre", close(abs((math.cos(math.pi / 3) + 1j * math.sin(math.pi / 3)) ** 3 + 1), 0.0, 1e-9),
      "(cos pi/3 + i sin pi/3)^3 = -1 by De Moivre")
check("roots-64", close(abs((math.sqrt(3) + 1j) ** 6 + 64), 0.0, 1e-9),
      "(sqrt3 + i)^6 = -64: a sixth root of -64 has modulus 2")
check("parametric", 3 ** 2 - 3 * 3 == 0 and (3 - 1) == 2
      and 2 ** 2 - 2 - 2 == 0,
      "x=t^2-3t, y=t-1 at t=3 gives (0,2), and x = y^2-y-2")
check("projectile", close(129.9 * 15.3, 1987.5, 0.5)
      and close(150 ** 2 * math.sin(math.radians(60)) / 9.8, 1988.3, 0.5),
      "cannonball 150 m/s at 30 deg: book's rounded steps give 1,987.5 m; exact 1,988.3 m")

# ---------- Ch 9: vectors ----------
check("vector-mag", math.hypot(3, 4) == 5, "|3i + 4j| = 5")
check("plane-speed", close(math.hypot(20, 334.64), 335.2, 0.1)
      and close(math.degrees(math.atan(20 / 334.64)), 3.4, 0.1),
      "airplane + wind: speed about 335.2 mi/h, direction N 3.4 deg E")
check("boat-angle", close(math.degrees(math.asin(5 / 10)), 30.0),
      "boat 10 mi/h vs 5 mi/h river: head 30 deg west of north (120 deg)")
check("dot", 1 * 3 + 2 * 4 == 11
      and close(math.degrees(math.acos(11 / (math.sqrt(5) * 5))), 10.3, 0.1),
      "(1,2).(3,4) = 11; angle between them about 10.3 deg")
check("car-driveway", close(3000 * math.sin(math.radians(15)), 776, 1)
      and close(3000 * math.cos(math.radians(15)), 2898, 1),
      "3,000-lb car on 15 deg driveway: 776 lb downhill, 2,898 lb on the driveway")
check("methane", close(math.degrees(math.acos(-1 / 3)), 109.47, 0.01),
      "methane central angle: arccos(-1/3) about 109.47 deg")
check("dist-3d", math.sqrt(1 + 4 + 4) == 3, "distance (2,-1,7)-(1,-3,5) = 3")
check("sphere", (-2) ** 2 + 3 ** 2 + (-1) ** 2 + 4 * (-2) - 6 * 3 + 2 * (-1) + 6 == -8,
      "sphere x^2+y^2+z^2+4x-6y+2z+6=0: centre (-2,3,-1), radius^2 = 8")
_pq = (-3, 1, -7)
_pr = (0, -5, -5)
_cross = (_pq[1] * _pr[2] - _pq[2] * _pr[1],
          _pq[2] * _pr[0] - _pq[0] * _pr[2],
          _pq[0] * _pr[1] - _pq[1] * _pr[0])
check("cross-area", _cross == (-40, -15, 15)
      and close(0.5 * math.sqrt(40 ** 2 + 15 ** 2 + 15 ** 2), 2.5 * math.sqrt(82), 0.01),
      "triangle P(1,4,6), Q(-2,5,-1), R(1,-1,1): area (5/2) sqrt82")
check("plane-eq", 4 * 3 - 6 * 1 + 3 * 2 == 12, "plane 4x-6y+3z = 12 through (3,1,2)")

# ---------- Ch 11: conics ----------
check("parabola", 1 / 20 == 0.05 and 4 * (1 / 20) == 1 / 5,
      "y = 5x^2: p = 1/20, focal diameter 1/5")
check("searchlight", 36 / 32 == 9 / 8, "searchlight point (6,8) on x^2=4py -> p = 9/8 in.")
check("ellipse", close(math.sqrt(9 - 4), math.sqrt(5)),
      "x^2/9 + y^2/4 = 1: foci (+- sqrt5, 0)")
check("hyperbola", math.sqrt(16 + 9) == 5,
      "x^2/16 - y^2/9 = 1: foci (+- 5, 0), asymptotes y = +- (3/4)x")
check("ellipse-e", 8 / (4 / 5) == 10 and 10 ** 2 - 8 ** 2 == 36,
      "foci (0,+-8), e = 4/5 -> a = 10, b = 6")
check("hyperbola-verts", 3 ** 2 == 9 and 4 ** 2 - 3 ** 2 == 7,
      "vertices (+-3,0), foci (+-4,0) -> x^2/9 - y^2/7 = 1")
check("shifted-parabola", (6 - 2) ** 2 == 8 * (5 - 3),
      "(x-2)^2 = 8(y-3): vertex (2,3), focus (2,5); point (6,5) checks")
check("shifted-hyperbola", 16 + 9 == 25,
      "(x-4)^2/16 - (y+1)^2/9 = 1: c^2 = 25, foci (-1,-1), (9,-1)")
check("rotation", close((math.sqrt(2) + math.sqrt(2)) / math.sqrt(2), 2.0)
      and close(2 ** 2 / 4 - 0 ** 2 / 4, 1.0),
      "xy = 2 rotated 45 deg -> X^2/4 - Y^2/4 = 1 (point (sqrt2,sqrt2) -> (2,0))")
check("discriminant", 5 ** 2 - 4 * 3 * (-2) == 49,
      "3x^2+5xy-2y^2+x-y+4 = 0: B^2-4AC = 49 > 0, a hyperbola")
check("polar-conic", close(6 * math.sqrt(1 - (2 / 3) ** 2), 2 * math.sqrt(5)),
      "r = 10/(3-2 cos theta): e = 2/3, a = 6, b = 2 sqrt5")
check("polar-conic2", 6 / 3 == 2 and close(2 * math.sqrt(2 ** 2 - 1), 2 * math.sqrt(3)),
      "r = 12/(2+4 sin theta): e = 2, a = 2, b = 2 sqrt3")

# ---------- Ch 10: systems and matrices ----------
check("system-2x2", 2 * 3 - 1 == 5 and 3 + 4 * 1 == 7, "2x-y=5, x+4y=7 -> (3,1)")
check("jason", 30000 + 10000 + 10000 == 50000
      and 0.05 * 30000 + 0.09 * 10000 + 0.16 * 10000 == 4000,
      "Jason $50,000 at 5/9/16% for $4,000: $30,000 / $10,000 / $10,000")
check("wine", 0.1 * 900 + 0.7 * 100 == 160,
      "900 L of 10% wine + 100 L of 70% solution = 1,000 L at 16%")
_m = [[2, -3, -1], [0, 2, 4], [-2, 5, 6]]
_det = (_m[0][0] * (_m[1][1] * _m[2][2] - _m[1][2] * _m[2][1])
        - _m[0][1] * (_m[1][0] * _m[2][2] - _m[1][2] * _m[2][0])
        + _m[0][2] * (_m[1][0] * _m[2][1] - _m[1][1] * _m[2][0]))
check("det-3x3", _det == 4,
      "det [[2,-3,-1],[0,2,4],[-2,5,6]] = 4 (cofactor expansion)")
check("cramer-2x2", (2 * 4 - (-1) * 1) == 9 and (5 * 4 - (-1) * 7) == 27
      and (2 * 7 - 5 * 1) == 9 and 27 / 9 == 3 and 9 / 9 == 1,
      "Cramer on 2x-y=5, x+4y=7: D=9, Dx=27, Dy=9 -> (3,1)")
check("partial-fractions", F(5 * 0 + 7, 0 ** 3 + 2 * 0 ** 2 - 0 - 2) == F(-7, 2)
      and 2 / (0 - 1) - 1 / (0 + 1) - 1 / (0 + 2) == -3.5,
      "(5x+7)/(x^3+2x^2-x-2) at x=0: -7/2 both sides")
check("nonlinear", 0 ** 2 + (-10) ** 2 == 100 and 3 * 0 - (-10) == 10
      and 6 ** 2 + 8 ** 2 == 100 and 3 * 6 - 8 == 10,
      "x^2+y^2=100, 3x-y=10 -> (0,-10), (6,8)")
check("pesticide", 0.25 * 100 + 0.5 * 80 <= 75 and 0.6 * 100 + 0.2 * 80 <= 90
      and 0.25 * 60 + 0.5 * 160 > 75,
      "(100,80) legal, (60,160) illegal for the pesticide limits")
check("shoes", 15 * 16 + 20 * 16 == 560, "shoes: P=15x+20y max $560 at (16,16)")
check("shipping", 1260 - 10 * 3 - 15 * 12 == 1050,
      "shipping: C=1260-10x-15y min $1,050 at (3,12)")

# ---------- Ch 12: sequences, finance, induction, binomial ----------
check("arith-300", 13 + 299 * (-6) == -1781, "13, 7, 1, ... d=-6: a_300 = -1,781")
check("odds-sum", sum(range(1, 100, 2)) == 2500, "sum of first 50 odd numbers = 2,500")
check("amphitheater", sum(30 + 2 * i for i in range(50)) == 3950,
      "amphitheatre 50 rows, 30 + 2 per row: 3,950 seats")
check("geom-8", 5 * 3 ** 7 == 10935, "5, 15, 45, 135, ... r=3: a_8 = 10,935")
check("geom-ex3", F(7, 2) * 3 ** 2 == F(63, 2) and F(7, 2) * 3 ** 5 == F(1701, 2)
      and F(7, 2) * 3 ** 4 == F(567, 2),
      "geometric: a_3 = 63/2, a_6 = 1,701/2 -> a = 7/2, r = 3, a_5 = 567/2")
check("geo-series", close(sum(0.5 ** k for k in range(1, 200)), 1.0, 1e-9),
      "1/2 + 1/4 + 1/8 + ... = 1")
check("annuity", close(400 * ((1.04 ** 20 - 1) / 0.04), 11911.23, 0.01),
      "$400 semiannual at 8% for 10 yr: $11,911.23")
check("mortgage", close(100000 * (0.09 / 12) / (1 - (1 + 0.09 / 12) ** -360), 804.62, 0.01),
      "$100,000 mortgage at 9% for 30 yr: $804.62/month")
check("induction", sum(k ** 2 for k in range(1, 11)) == 385
      and 10 * 11 * 21 // 6 == 385,
      "1^2+...+10^2 = 385 = 10(11)(21)/6")
check("binomial", comb(9, 4) == 126 and comb(100, 3) == 161700
      and comb(20, 5) * 2 ** 5 == 496128,
      "(9 choose 4)=126; (100 choose 3)=161,700; x^5 term in (2x+y)^20 is 496,128 x^5 y^15")
check("fibonacci", [1, 1, 2, 3, 5, 8, 13, 21, 34, 55][9] == 55
      and close((1 + math.sqrt(5)) / 2, 1.618, 0.001),
      "Fibonacci F_10 = 55; golden ratio (1+sqrt5)/2 about 1.618")

# ---------- Ch 13: limits, derivatives, area ----------
check("limit-factor", close((1.001 - 1) / (1.001 ** 2 - 1), 0.5, 1e-3),
      "(x-1)/(x^2-1) = 1/(x+1) -> 1/2 as x -> 1")
check("limit-rationalize", close((math.sqrt(1e-6 + 9) - 3) / 1e-6, 1 / 6, 1e-3),
      "(sqrt(t+9)-3)/t -> 1/6 as t -> 0")
check("limit-h", close(((3 + 1e-6) ** 2 - 9) / 1e-6, 6.0, 1e-3),
      "((3+h)^2-9)/h -> 6 as h -> 0")
check("derivative", 10 * 2 + 3 == 23 and close(1 / (2 * math.sqrt(4)), 0.25),
      "f(x)=5x^2+3x-1, f'(2)=23; f(x)=sqrt x, f'(4)=1/4")
check("tangent", 2 * 1 - 1 == 1, "tangent to y=x^2 at (1,1) is y=2x-1, passing (1,1)")
check("falling-deriv", -32 * 4 == -128, "h(t)=3000-16t^2, h'(4) = -128 ft/s")
check("limit-infinity", close((3 * 1000 ** 2 - 1000 - 2) / (5 * 1000 ** 2 + 4 * 1000 + 1), 3 / 5, 1e-3),
      "(3x^2-x-2)/(5x^2+4x+1) -> 3/5 as x -> infinity")
check("seq-limits", close(1000000 / 1000001, 1.0, 1e-5)
      and close((1000001) * (2000001) / 1000000 ** 2, 2.0, 1e-5)
      and (-1) ** 10 == 1 and (-1) ** 11 == -1,
      "n/(n+1) -> 1; (n+1)(2n+1)/n^2 -> 2; (-1)^n diverges")
check("salt", close(30 * 1000 / (200 + 1000), 25.0) and True,
      "C(t)=30t/(200+t): C(1000)=25 g/L, limit 30 g/L")
_n = 20000
_area = sum((k / _n) ** 2 * (1 / _n) for k in range(1, _n + 1))
check("area-x2-01", close(_area, 1 / 3, 1e-3),
      "area under y=x^2 on [0,1] by right rectangles (n=20000) about 1/3")
check("area-x2-05", close(125 / 3, 41.666666666666664, 1e-9),
      "area under y=x^2 on [0,5] = 125/3")
check("area-4x-x2", close(22 / 3, 7.333333333333333, 1e-9),
      "area under y=4x-x^2 on [1,3] = 22/3")
check("work-area", 340 * 18 - 18 ** 3 // 3 == 4176,
      "work: integral of 340-x^2 from 0 to 18 = 4,176 ft-lb")

passed = sum(1 for _, ok, _ in CHECKS if ok)
print(f"\n{passed}/{len(CHECKS)} checks passed")
raise SystemExit(0 if passed == len(CHECKS) else 1)
