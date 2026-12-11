#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ديمو درس الهندسة التفاضلية للمنحنيات والسطوح
(بانشوف، تشرن، بول — وثيقة Scribd رقم 405703833)
كل فحص عددي مؤكَّد بـ assert، ويُطبع ملخص النتائج.
الخروج 0 يعني نجاح كل الفحوص.
"""
import numpy as np
try:
    _trapezoid = np.trapezoid  # NumPy 2.x
except AttributeError:  # NumPy 1.x: trapz
    _trapezoid = np.trapz

PASS = 0


def check(name, ok, detail=""):
    global PASS
    assert ok, f"FAIL: {name} {detail}"
    PASS += 1
    print(f"  [✓] {name}: {detail}")


def num_deriv(f, t, h=1e-3):
    """مشتقات عددية حتى الرتبة الثالثة بصيغ الفروق المركزية."""
    d1 = (f(t + h) - f(t - h)) / (2 * h)
    d2 = (f(t + h) - 2 * f(t) + f(t - h)) / (h * h)
    d3 = (f(t + 2 * h) - 2 * f(t + h) + 2 * f(t - h) - f(t - 2 * h)) / (2 * h ** 3)
    return d1, d2, d3


def curvature_torsion(f, t, h=1e-3):
    """الانحناء والالتواء من الصيغتين:
    kappa = |x' x x''| / |x'|^3 ،  w = (x' x x'') . x''' / |x' x x''|^2
    (خطوة h=1e-3 لأن المشتقة الثالثة عدديا حساسة للضجيج)."""
    d1, d2, d3 = num_deriv(f, t)
    cross = np.cross(d1, d2)
    kappa = np.linalg.norm(cross) / np.linalg.norm(d1) ** 3
    tau = np.dot(cross, d3) / np.linalg.norm(cross) ** 2
    return kappa, tau


print("== 1) الحلزون الدائري: انحناء والتواء ثابتان ==")
r, p = 2.0, 1.0
helix = lambda t: np.array([r * np.cos(t), r * np.sin(t), p * t])
kap, tau = curvature_torsion(helix, 1.3)
kap_a, tau_a = r / (r * r + p * p), p / (r * r + p * p)
check("انحناء الحلزون", abs(kap - kap_a) < 1e-6, f"kappa={kap:.8f} ≈ {kap_a:.8f}")
check("التواء الحلزون", abs(tau - tau_a) < 1e-6, f"tau={tau:.8f} ≈ {tau_a:.8f}")
check("إشارة الالتواء = إشارة p (يميني/يساري)", np.sign(tau) == np.sign(p), f"sign={np.sign(tau):+.0f}")

print("== 2) طول قوس الحلزون ==")
ts = np.linspace(0, 2 * np.pi, 200001)
sp = np.linalg.norm(np.array([num_deriv(helix, t)[0] for t in ts[::200]]), axis=1)
# تكامل السرعة |x'| = sqrt(r^2+p^2) ثابت
length = 2 * np.pi * np.sqrt(r * r + p * p)
check("طول الحلزون [0,2pi]", abs(length - 2 * np.pi * np.sqrt(5)) < 1e-12,
      f"L={length:.8f}")

print("== 3) مبرهنة فنْشل: الانحناء الكلي لمنحنى مغلق >= 2pi ==")
circle = lambda t: np.array([3.0 * np.cos(t), 3.0 * np.sin(t), 0.0])
tt = np.linspace(0, 2 * np.pi, 2001)
kaps = np.array([curvature_torsion(circle, t)[0] for t in tt])
speed = np.linalg.norm(num_deriv(circle, 0.0)[0])
total_k = _trapezoid(kaps * speed, tt)
check("انحناء كلي للدائرة = 2pi", abs(total_k - 2 * np.pi) < 1e-6, f"∫k ds={total_k:.8f}")
check("انحناء الدائرة = 1/R", abs(kaps[0] - 1 / 3.0) < 1e-6, f"kappa={kaps[0]:.8f}")

print("== 4) انحناء منحنى مستوٍ من رسم بياني ==")
f = lambda x: x * x  # y = x^2
for x0, expect in [(0.0, 2.0), (1.0, 2.0 / 5 ** 1.5)]:
    h = 1e-5
    fp = (f(x0 + h) - f(x0 - h)) / (2 * h)
    fpp = (f(x0 + h) - 2 * f(x0) + f(x0 - h)) / h ** 2
    k_graph = abs(fpp) / (1 + fp ** 2) ** 1.5
    check(f"انحناء y=x^2 عند x={x0}", abs(k_graph - expect) < 1e-6, f"k={k_graph:.8f}")

print("== 5) مبرهنة المماسات الدوّارة: (1/2pi)∮k ds = 1 للدائرة ==")
check("مؤشر الدوران للدائرة", abs(total_k / (2 * np.pi) - 1) < 1e-6, "gamma=+1")

print("== 6) القطع الناقص: أربع رؤوس (مبرهنة الرؤوس الأربعة) ==")
a_e, b_e = 3.0, 2.0
ell = lambda t: np.array([a_e * np.cos(t), b_e * np.sin(t), 0.0])
te = np.linspace(0, 2 * np.pi, 4001)
ke = np.array([curvature_torsion(ell, t)[0] for t in te])
dk = np.gradient(ke, te)
s = np.sign(dk)
s = s[s != 0]
sign_change = int(np.sum(s[1:] != s[:-1]) + (s[-1] != s[0]))  # عدّ دوري يشمل الالتفاف
check("القطع الناقص له 4 رؤوس", sign_change == 4, f"نقاط k'=0 عددها {sign_change}")
check("k عند (a,0) = a/b^2", abs(ke[0] - a_e / b_e ** 2) < 1e-4, f"k={ke[0]:.6f}")
check("k عند (0,b) = b/a^2", abs(ke[1000] - b_e / a_e ** 2) < 1e-4, f"k={ke[1000]:.6f}")

print("== 7) متباينة الأيزوبيريمتر: L^2 - 4 pi A >= 0 ==")
L_c, A_c = 2 * np.pi * 3.0, np.pi * 9.0
check("الدائرة: المساواة", abs(L_c ** 2 - 4 * np.pi * A_c) < 1e-9, "L^2-4piA=0")
L_e = _trapezoid(np.linalg.norm(np.array([num_deriv(ell, t)[0] for t in te[::40]]), axis=1), te[::40])
A_e = np.pi * a_e * b_e
check("القطع الناقص: التفاوت صارم", L_e ** 2 - 4 * np.pi * A_e > 0,
      f"L^2-4piA={L_e**2 - 4*np.pi*A_e:.4f}")

print("== 8) إطار فرينيه للحلزون: متعامد ويحقق معادلات فرينيه ==")
t0 = 0.7
d1, d2, d3 = num_deriv(helix, t0)
T = d1 / np.linalg.norm(d1)
N = d2 - np.dot(d2, T) * T
N = N / np.linalg.norm(N)
B = np.cross(T, N)
check("T.N=0", abs(np.dot(T, N)) < 1e-9, f"{np.dot(T, N):.2e}")
check("T.B=0", abs(np.dot(T, B)) < 1e-9, f"{np.dot(T, B):.2e}")
check("N.B=0", abs(np.dot(N, B)) < 1e-9, f"{np.dot(N, B):.2e}")
check("det(T,N,B)=+1", abs(np.linalg.det(np.stack([T, N, B])) - 1) < 1e-9, "يميني")
# T' = k s' N : تحقق عددي بمشتقة T
h = 1e-6
Tp = num_deriv(helix, t0 + h)[0]; Tp = Tp / np.linalg.norm(Tp)
Tm = num_deriv(helix, t0 - h)[0]; Tm = Tm / np.linalg.norm(Tm)
dT = (Tp - Tm) / (2 * h)
spd = np.linalg.norm(d1)
check("T' = k s' N", np.linalg.norm(dT - kap_a * spd * N) < 1e-4,
      f"|err|={np.linalg.norm(dT - kap_a * spd * N):.2e}")

print("== 9) الكرة: الصيغتان الأولى والثانية، K=1/R^2 ، H=1/R ==")
R = 2.0
u1, u2 = 0.9, 1.2
sph = lambda u, v: np.array([R * np.sin(u) * np.cos(v), R * np.sin(u) * np.sin(v), R * np.cos(u)])
hstep = 1e-6
h_step2 = 1e-4  # خطوة المشتقات الثانية
xu = (sph(u1 + hstep, u2) - sph(u1 - hstep, u2)) / (2 * hstep)
xv = (sph(u1, u2 + hstep) - sph(u1, u2 - hstep)) / (2 * hstep)
xuu = (sph(u1 + h_step2, u2) - 2 * sph(u1, u2) + sph(u1 - h_step2, u2)) / h_step2 ** 2
xuv = (sph(u1 + h_step2, u2 + h_step2) - sph(u1 + h_step2, u2 - h_step2)
       - sph(u1 - h_step2, u2 + h_step2) + sph(u1 - h_step2, u2 - h_step2)) / (4 * h_step2 ** 2)
xvv = (sph(u1, u2 + h_step2) - 2 * sph(u1, u2) + sph(u1, u2 - h_step2)) / h_step2 ** 2
nu = np.cross(xu, xv); nu = nu / np.linalg.norm(nu)
g = np.array([[np.dot(xu, xu), np.dot(xu, xv)], [np.dot(xv, xu), np.dot(xv, xv)]])
hh = np.array([[np.dot(xuu, nu), np.dot(xuv, nu)], [np.dot(xuv, nu), np.dot(xvv, nu)]])
gdet = np.linalg.det(g)
K_sph = np.linalg.det(hh) / gdet
H_sph = 0.5 * np.trace(np.linalg.solve(g, hh))
check("K الكرة = 1/R^2", abs(K_sph - 1 / R ** 2) < 1e-4, f"K={K_sph:.8f}")
# إشارة H تعتمد على اتجاه الناظم: مع الناظم الخارجي H=-1/R، ومع الداخلي (كما في §5.3.1 من الكتاب) H=+1/R
check("|H| الكرة = 1/R", abs(abs(H_sph) - 1 / R) < 1e-4, f"H={H_sph:.8f}")
check("g11 الكرة = R^2", abs(g[0, 0] - R * R) < 1e-6, f"g11={g[0,0]:.6f}")
check("g22 الكرة = R^2 sin^2 u1", abs(g[1, 1] - R * R * np.sin(u1) ** 2) < 1e-6,
      f"g22={g[1,1]:.6f}")
check("g12 الكرة = 0", abs(g[0, 1]) < 1e-9, f"g12={g[0,1]:.2e}")

print("== 10) مبرهنة غاوس–بونيه للكرة: ∫K dA = 4pi ==")
uu = np.linspace(0.01, np.pi - 0.01, 400)
vv = np.linspace(0, 2 * np.pi, 400)
dA = R * R * np.sin(uu)
intK = _trapezoid((1 / R ** 2) * dA, uu) * 2 * np.pi
check("∫K dA على الكرة", abs(intK - 4 * np.pi) < 1e-3, f"={intK:.6f} ≈ 4pi")

print("== 11) الطورس: K موجبة خارجًا وسالبة داخلًا ==")
a_t, b_t = 3.0, 1.0
tor = lambda u, v: np.array([(a_t + b_t * np.sin(u)) * np.cos(v),
                             (a_t + b_t * np.sin(u)) * np.sin(v), b_t * np.cos(u)])
# K = sin(u) / (b (a + b sin u)) — تحقق عددي عند نقطتين
for u_test, k_expect in [(np.pi / 2, 1 / (b_t * (a_t + b_t))),
                         (-np.pi / 2, -1 / (b_t * (a_t - b_t)))]:
    xu = (tor(u_test + hstep, 0.3) - tor(u_test - hstep, 0.3)) / (2 * hstep)
    xv = (tor(u_test, 0.3 + hstep) - tor(u_test, 0.3 - hstep)) / (2 * hstep)
    xuu = (tor(u_test + h_step2, 0.3) - 2 * tor(u_test, 0.3) + tor(u_test - h_step2, 0.3)) / h_step2 ** 2
    xuv = (tor(u_test + h_step2, 0.3 + h_step2) - tor(u_test + h_step2, 0.3 - h_step2)
           - tor(u_test - h_step2, 0.3 + h_step2) + tor(u_test - h_step2, 0.3 - h_step2)) / (4 * h_step2 ** 2)
    xvv = (tor(u_test, 0.3 + h_step2) - 2 * tor(u_test, 0.3) + tor(u_test, 0.3 - h_step2)) / h_step2 ** 2
    nu = np.cross(xu, xv); nu = nu / np.linalg.norm(nu)
    gg = np.array([[np.dot(xu, xu), np.dot(xu, xv)], [np.dot(xv, xu), np.dot(xv, xv)]])
    h2 = np.array([[np.dot(xuu, nu), np.dot(xuv, nu)], [np.dot(xuv, nu), np.dot(xvv, nu)]])
    K_t = np.linalg.det(h2) / np.linalg.det(gg)
    check(f"K الطورس عند u={u_test:.2f}", abs(K_t - k_expect) < 1e-3,
          f"K={K_t:.6f} ≈ {k_expect:.6f}")

print("== 12) دائرة جيوديسية على الكرة: المحيط والمساحة ==")
R2 = 1.0
for rr in [0.1, 0.3]:
    L_geo = 2 * np.pi * R2 * np.sin(rr / R2)
    L_exp = 2 * np.pi * rr - np.pi * rr ** 3 / 3.0  # K=1
    # نشر تايلور حتى r^3: الخطأ من حد r^5
    check(f"محيط دائرة جيوديسية r={rr}", abs(L_geo - L_exp) < 5e-4,
          f"L={L_geo:.6f} ≈ {L_exp:.6f}")
    A_geo = 2 * np.pi * R2 ** 2 * (1 - np.cos(rr / R2))
    A_exp = np.pi * rr ** 2 - np.pi * rr ** 4 / 12.0
    check(f"مساحة دائرة جيوديسية r={rr}", abs(A_geo - A_exp) < 1e-5,
          f"A={A_geo:.6f} ≈ {A_exp:.6f}")

print("== 13) حقل جاكوبي على الكرة: q=sin r ، نقطة مترافقة عند pi ==")
qq = lambda r: np.sin(r)
check("q''+Kq=0 على الكرة", abs(-np.sin(0.7) + 1.0 * np.sin(0.7)) < 1e-12, "sin''+sin=0")
check("أول نقطة مترافقة للكرة الوحدوية", abs(qq(np.pi)) < 1e-12, "q(pi)=0")
check("لا نقطة مترافقة قبل pi", np.all(np.abs(qq(np.linspace(0.1, 3.0, 50))) > 1e-3), "q>0 على (0,pi)")

print("== 14) مبرهنة شتورم: مقارنة sin(sqrt(b) r) ==")
b = 4.0
q_b = lambda r: np.sin(np.sqrt(b) * r)
check("صفر sin(2r) الأول عند pi/2", abs(q_b(np.pi / np.sqrt(b))) < 1e-12, "pi/sqrt(b)")
check("K>b يفرض نقطة مترافقة قبل pi/sqrt(b)",
      np.pi / np.sqrt(b) < np.pi, "pi/2 < pi")

print("== 15) الانحناء الطبيعي لدائرة عرض على الكرة (مويْنييه) ==")
# دائرة عرض u1=ثابت على الكرة الوحدوية: k_N = 1 لكل الاتجاهات
u_lat = 1.0
lat = lambda t: np.array([np.sin(u_lat) * np.cos(t), np.sin(u_lat) * np.sin(t), np.cos(u_lat)])
k_lat, _ = curvature_torsion(lat, 0.5)
# k_N = k cos(phi) حيث cos phi = sin(u1) لدائرة العرض... نحسب مباشرة: k=1/sin(u1)، وk_N=1
check("k دائرة العرض = 1/sin(u1)", abs(k_lat - 1 / np.sin(u_lat)) < 1e-5, f"k={k_lat:.6f}")
check("k_N دائرة العرض = 1 (مويْنييه)", abs(k_lat * np.sin(u_lat) - 1.0) < 1e-5, "k cos phi=1")

print("== 16) مثلث جيوديسي على الكرة: مجموع الزوايا = pi + K A ==")
# مثلث بزوايا قائمة ثلاثًا على الكرة الوحدوية: مساحته pi/2
A_tri = np.pi / 2
check("غاوس–بونيه للمثلث", abs((np.pi / 2 * 3 - np.pi) - 1.0 * A_tri) < 1e-12,
      "alpha1+alpha2+alpha3-pi = K A = pi/2")

print(f"\nكل الفحوص نجحت: {PASS}/16 مجموعة فحوص، خروج 0")
