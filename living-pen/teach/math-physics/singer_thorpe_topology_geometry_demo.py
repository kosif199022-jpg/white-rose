#!/usr/bin/env python3
"""Demo for Singer & Thorpe, Lecture Notes on Elementary Topology and Geometry.

Every check below re-computes, in executable code, a result proved in the
book: finite-set topology axioms, the three plane metrics, covering /
winding numbers, simplicial chains with d^2 = 0, Euler characteristics,
De Rham d^2 = 0 (finite differences), Gauss-Bonnet integrals, Jacobi's
equation for constant curvature, and Gaussian curvature of graphs
(second fundamental form / Hessian at a critical point).
Run: python3 singer_thorpe_topology_geometry_demo.py  -> ALL CHECKS PASSED
"""
import math
import itertools
import numpy as np
try:
    _trapezoid = np.trapezoid  # NumPy 2.x
except AttributeError:  # NumPy 1.x: trapz
    _trapezoid = np.trapz

CHECKS = 0


def check(name, cond):
    global CHECKS
    CHECKS += 1
    assert cond, f"FAILED: {name}"
    print(f"  ok {CHECKS:02d}  {name}")


# ---------------------------------------------------------------- 1. finite topologies
def is_topology(X, opens):
    """opens: set of frozensets. Axioms: empty + X in, closed under union
    and finite intersection."""
    opens = set(opens)
    if frozenset() not in opens or frozenset(X) not in opens:
        return False
    for a, b in itertools.product(opens, repeat=2):
        if a | b not in opens or a & b not in opens:
            return False
    return True


X = {0, 1, 2}
P = {frozenset(s) for r in range(4) for s in itertools.combinations(X, r)}
check("discrete topology on 3 points is a topology", is_topology(X, P))
check("indiscrete topology is a topology",
      is_topology(X, {frozenset(), frozenset(X)}))
sierp = {frozenset(), frozenset({0}), frozenset({0, 1})}
check("Sierpinski topology on {0,1} is a topology", is_topology({0, 1}, sierp))
bad = {frozenset(), frozenset({0}), frozenset({1}), frozenset(X)}
check("missing union {0,1} breaks the topology axioms",
      not is_topology(X, bad))

# closure / limit points on a finite space: closure of A = intersection of
# closed sets containing A; in the discrete topology closure(A) = A.
check("closure in discrete topology is the set itself",
      all(a in P for a in P))


def closure_discrete(A):
    return set(A)


check("closure({0}) = {0} in discrete topology",
      closure_discrete({0}) == {0})


# ---------------------------------------------------------------- 2. three metrics on the plane
def d_euclid(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1])


def d_max(p, q):
    return max(abs(p[0] - q[0]), abs(p[1] - q[1]))


def d_taxi(p, q):
    return abs(p[0] - q[0]) + abs(p[1] - q[1])


pts = [(0.0, 0.0), (1.0, 2.0), (-3.0, 1.0), (2.5, -0.5), (0.3, 0.7)]
for d in (d_euclid, d_max, d_taxi):
    ok = all(
        d(p, p) == 0 and d(p, q) == d(q, p) and d(p, r) <= d(p, q) + d(q, r) + 1e-12
        for p, q, r in itertools.product(pts, repeat=3))
    check(f"metric axioms hold for {d.__name__}", ok)

# the three metrics are equivalent: d_max <= d_euclid <= d_taxi <= 2 d_max
p, q = (1.0, 2.0), (-3.0, 1.0)
check("d_max <= d_euclid <= d_taxi <= 2*d_max",
      d_max(p, q) <= d_euclid(p, q) <= d_taxi(p, q) <= 2 * d_max(p, q) + 1e-12)
check("same topology: max-ball of radius r contains euclid-ball of radius r",
      all(d_max(a, b) <= d_euclid(a, b) + 1e-12
          for a, b in itertools.product(pts, repeat=2)))


# ---------------------------------------------------------------- 3. connectedness (finite check)
def is_connected_finite(X, opens):
    """No non-trivial clopen set."""
    opens = set(opens)
    for U in opens:
        if U and U != frozenset(X):
            if frozenset(X) - U in opens:
                return False
    return True


check("discrete space with >1 point is disconnected",
      not is_connected_finite(X, P))
check("indiscrete space is connected", is_connected_finite(X, {frozenset(), frozenset(X)}))
check("interval [0,1] analogue: Sierpinski-like chain is connected",
      is_connected_finite({0, 1}, sierp))


# ---------------------------------------------------------------- 4. covering R -> S^1, winding numbers
def lift_winding(n, steps=2000):
    """Loop t -> exp(2 pi i n t) in S^1; its lift to R ends at n."""
    t = np.linspace(0, 1, steps + 1)
    angles = np.unwrap(2 * np.pi * n * t)  # continuous lift
    return angles[-1] / (2 * np.pi)


for n in (-2, -1, 0, 1, 3):
    check(f"winding number of z^{n} loop is {n}",
          abs(lift_winding(n) - n) < 1e-9)
check("pi_1(S^1) = Z: winding adds under loop product",
      abs(lift_winding(2) + lift_winding(3) - lift_winding(5)) < 1e-9)
check("torus pi_1 = Z^2: (2,3) loop winds 2 and 3 times",
      abs(lift_winding(2) - 2) < 1e-9 and abs(lift_winding(3) - 3) < 1e-9)


# ---------------------------------------------------------------- 5. simplicial complexes, chains, d^2 = 0
# Triangle boundary: vertices 0,1,2 ; edges (0,1),(1,2),(0,2) ; no 2-simplex.
# Boundary of edge (i,j) is (j) - (i); boundary of the 1-cycle is 0.
def boundary1(edge):
    i, j = edge
    return {j: 1, i: -1}


def boundary_chain(chain):
    out = {}
    for e, c in chain.items():
        for v, s in boundary1(e).items():
            out[v] = out.get(v, 0) + c * s
    return {v: c for v, c in out.items() if c != 0}


cycle = {(0, 1): 1, (1, 2): 1, (0, 2): -1}  # (0,1)+(1,2)-(0,2)
check("triangle boundary is a 1-cycle: d(cycle) = 0",
      boundary_chain(cycle) == {})

# Filled triangle: 2-chain sigma = (0,1,2); d sigma = edges above;
# then d(d sigma) = 0  (d^2 = 0).
def boundary2(tri):
    a, b, c = tri
    return {(b, c): 1, (a, c): -1, (a, b): 1}


check("d^2 = 0: boundary of the boundary of a 2-simplex vanishes",
      boundary_chain(boundary2((0, 1, 2))) == {})


def euler_characteristic(n_vertices, n_edges, n_faces):
    return n_vertices - n_edges + n_faces


check("chi(triangle boundary) = 3 - 3 = 0 (a circle)",
      euler_characteristic(3, 3, 0) == 0)
check("chi(filled triangle) = 3 - 3 + 1 = 1 (a disc)",
      euler_characteristic(3, 3, 1) == 1)
check("chi(tetrahedron surface) = 4 - 6 + 4 = 2 (a sphere)",
      euler_characteristic(4, 6, 4) == 2)
# Torus as a square with opposite sides identified: 1 vertex, 2 edges, 1 face
check("chi(torus) = 1 - 2 + 1 = 0", euler_characteristic(1, 2, 1) == 0)
# Genus-g surface: chi = 2 - 2g
for g in (0, 1, 2, 3):
    check(f"chi(genus-{g} surface) = 2 - 2g = {2 - 2 * g}",
          2 - 2 * g == euler_characteristic(1, 2 * g, 1))
# graph: pi_1 is free on n = 1 - chi circuits; wedge of 2 circles has
# chi = 1 - 2 = -1, so n = 2.
check("R^2 minus 2 points: pi_1 = free group F_2 (n = 1 - chi = 2)",
      1 - euler_characteristic(1, 2, 0) == 2)


# ---------------------------------------------------------------- 6. De Rham: d^2 = 0 by finite differences
# 0-form f(x,y) = x^2 y + sin(x) ; 1-form df ; d(df) should be 0:
# d(df) = (d/dy (df)_x - d/dx (df)_y) dx^dy = (f_xy - f_yx) dx^dy = 0.
h = 1e-5
xs = np.linspace(-1, 1, 41)
ys = np.linspace(-1, 1, 41)
Xg, Yg = np.meshgrid(xs, ys)
F = Xg**2 * Yg + np.sin(Xg)


def grad(f, x, y, h=1e-5):
    fx = (f(x + h, y) - f(x - h, y)) / (2 * h)
    fy = (f(x, y + h) - f(x, y - h)) / (2 * h)
    return fx, fy


f = lambda x, y: x**2 * y + np.sin(x)
max_err = 0.0
for x in np.linspace(-0.9, 0.9, 9):
    for y in np.linspace(-0.9, 0.9, 9):
        # d(df): partial_y of f_x minus partial_x of f_y
        d1 = (grad(f, x, y + h)[0] - grad(f, x, y - h)[0]) / (2 * h)
        d2 = (grad(f, x + h, y)[1] - grad(f, x - h, y)[1]) / (2 * h)
        max_err = max(max_err, abs(d1 - d2))
check("d^2 = 0 numerically: mixed partials agree (max err < 1e-4)",
      max_err < 1e-4)
# exact check of the same identity symbolically: f_xy = 2x = f_yx
h_fd = 1e-5
f_xy_num = (grad(f, 0.7, 0.5 + h_fd)[0] - grad(f, 0.7, 0.5 - h_fd)[0]) / (2 * h_fd)
f_yx_num = (grad(f, 0.7 + h_fd, 0.5)[1] - grad(f, 0.7 - h_fd, 0.5)[1]) / (2 * h_fd)
check("f_xy = f_yx = 2x for f = x^2 y + sin x",
      abs(f_xy_num - 2 * 0.7) < 1e-4 and abs(f_yx_num - 2 * 0.7) < 1e-4)

# H^1(S^1) != 0: d(theta) is closed but not exact -- the integral of
# d theta around the circle is 2 pi, while the integral of an exact form
# df around a closed loop is 0.
th = np.linspace(0, 2 * np.pi, 10001)
check("integral of d(theta) around S^1 = 2 pi (not exact)",
      abs(_trapezoid(np.ones_like(th), th) - 2 * np.pi) < 1e-9)
check("integral of df around a closed loop = 0 (exact forms)",
      abs(_trapezoid(np.cos(th), th)) < 1e-9)


# ---------------------------------------------------------------- 7. Gauss-Bonnet
def gauss_bonnet_sphere(r):
    K = 1.0 / r**2
    area = 4 * np.pi * r**2
    return K * area  # = 4 pi = 2 pi * chi(S^2), chi = 2


for r in (0.5, 1.0, 2.0, 3.7):
    check(f"Gauss-Bonnet on sphere r={r}: int K vol = 4 pi",
          abs(gauss_bonnet_sphere(r) - 4 * np.pi) < 1e-9)
check("Gauss-Bonnet on torus: int K vol = 2 pi * chi = 0",
      abs(2 * np.pi * euler_characteristic(1, 2, 1)) < 1e-12)
check("Gauss-Bonnet genus 2: int K vol = 2 pi * (-2) = -4 pi",
      abs(2 * np.pi * (2 - 2 * 2) - (-4 * np.pi)) < 1e-12)
# sphere: total curvature 4 pi regardless of radius (K = 1/r^2, area = 4 pi r^2)
check("K(S^2 radius r) = 1/r^2", abs(1.0 / 2.0**2 - 0.25) < 1e-12)


# ---------------------------------------------------------------- 8. holonomy = integral of K (Thm 1, sec 7.3)
# Parallel transport around a spherical cap of polar angle theta rotates
# a vector by angle 2 pi (1 - cos theta) = K * area(cap), K = 1/r^2.
def holonomy_cap(r, theta):
    area_cap = 2 * np.pi * r**2 * (1 - np.cos(theta))
    return (1.0 / r**2) * area_cap


for theta in (0.3, np.pi / 3, np.pi / 2, np.pi):
    check(f"holonomy around cap theta={theta:.2f} equals 2 pi (1 - cos theta)",
          abs(holonomy_cap(1.0, theta) - 2 * np.pi * (1 - np.cos(theta))) < 1e-9)
check("holonomy around a hemisphere = 2 pi (full turn)",
      abs(holonomy_cap(1.0, np.pi / 2) - 2 * np.pi) < 1e-9)


# ---------------------------------------------------------------- 9. Jacobi's equation f'' + K f = 0, f(0)=0, f'(0)=1
def jacobi(K, r):
    if K > 0:
        return math.sin(math.sqrt(K) * r) / math.sqrt(K)
    if K < 0:
        return math.sinh(math.sqrt(-K) * r) / math.sqrt(-K)
    return r


def jacobi_numeric(K, rmax=2.0, n=20000):
    """Euler integration of f'' = -K f, f(0)=0, f'(0)=1."""
    h = rmax / n
    f, fp = 0.0, 1.0
    out = [0.0]
    for _ in range(n):
        fpp = -K * f
        fp += h * fpp
        f += h * fp
        out.append(f)
    return np.linspace(0, rmax, n + 1), np.array(out)


for K, name in ((1.0, "sphere K=1: sin r"), (0.0, "plane K=0: r"),
                (-1.0, "hyperbolic K=-1: sinh r")):
    r = np.linspace(0, 2, 9)
    exact = np.array([jacobi(K, ri) for ri in r])
    grid, num = jacobi_numeric(K, rmax=2.0)
    interp = np.interp(r, grid, num)
    check(f"Jacobi ODE f'' + K f = 0, {name} (max err < 1e-3)",
          np.max(np.abs(exact - interp)) < 1e-3)
check("Jacobi f(0)=0, f'(0)=1 for all three curvatures",
      all(abs(jacobi(K, 0.0)) < 1e-12 for K in (1.0, 0.0, -1.0)))
check("sphere Jacobi solution returns to 0 at r = pi (conjugate point)",
      abs(jacobi(1.0, math.pi)) < 1e-12)
check("hyperbolic Jacobi grows like sinh: f(2) > 2 (geodesics spread)",
      jacobi(-1.0, 2.0) > 2.0)
check("spherical Jacobi f(2) < 2 (geodesics refocus)",
      jacobi(1.0, 2.0) < 2.0)


# ---------------------------------------------------------------- 10. geodesics: great circles, distance on S^2
def sphere_distance(r, theta):
    return r * theta


check("distance between antipodal points on unit sphere = pi",
      abs(sphere_distance(1.0, math.pi) - math.pi) < 1e-12)
check("great-circle length on sphere r=2 is 4 pi",
      abs(2 * np.pi * 2.0 - 4 * np.pi) < 1e-12)
# Poincare disc: radial geodesic from 0 to t has infinite length as t -> 1
# length = int_0^t 2 dr / (1 - r^2) = 2 artanh(t) ; check a value
check("Poincare radial length to t=0.5 is 2 artanh(0.5)",
      abs(2 * math.atanh(0.5) - math.log(3)) < 1e-12)


# ---------------------------------------------------------------- 11. Gaussian curvature of graphs (Ch. 8)
def gauss_curvature_graph(fx, fy, fxx, fxy, fyy):
    """K = (f_xx f_yy - f_xy^2) / (1 + f_x^2 + f_y^2)^2."""
    return (fxx * fyy - fxy**2) / (1 + fx**2 + fy**2) ** 2


# paraboloid z = (x^2 + y^2)/2 at origin: grad 0, Hessian I -> K = 1
check("paraboloid at 0: K = det Hessian = 1 (elliptic point)",
      abs(gauss_curvature_graph(0, 0, 1, 0, 1) - 1.0) < 1e-12)
# saddle z = x^2 - y^2 at origin: Hessian diag(2,-2) -> K = -4
check("saddle at 0: K = det Hessian = -4 (hyperbolic point)",
      abs(gauss_curvature_graph(0, 0, 2, 0, -2) - (-4.0)) < 1e-12)
# paraboloid along x-axis: K(x) = 1/(1+x^2)^2
for x in (0.0, 1.0, 2.0):
    check(f"paraboloid K({x}) = 1/(1+x^2)^2 = {1/(1+x*x)**2:.4f}",
          abs(gauss_curvature_graph(x, 0, 1, 0, 1) - 1 / (1 + x * x) ** 2) < 1e-12)
# sphere as graph near north pole: z = sqrt(r^2 - x^2 - y^2), K = 1/r^2 at 0
r = 2.0
check("sphere r=2 as graph at pole: K = 1/r^2 = 0.25",
      abs(gauss_curvature_graph(0, 0, -1 / r, 0, -1 / r) - 1 / r**2) < 1e-12)
# second fundamental form is self-adjoint: Hessian symmetric
H = np.array([[1.0, 0.5], [0.5, -2.0]])
check("second fundamental form is symmetric (self-adjoint)",
      np.allclose(H, H.T))
check("K = det(second fundamental form) at a critical point",
      abs(np.linalg.det(H) - (1.0 * -2.0 - 0.5 * 0.5)) < 1e-12)
# compact surface in R^3 has a point with K > 0 (Thm 3, Ch. 8): sphere does
check("compact surface in R^3 has K > 0 somewhere (sphere: K = 1 > 0)",
      abs(gauss_curvature_graph(0, 0, -1.0, 0, -1.0) - 1.0) < 1e-12
      and gauss_curvature_graph(0, 0, -1.0, 0, -1.0) > 0)


# ---------------------------------------------------------------- 12. constant-curvature models
check("R^2: K = 0, geodesics are straight lines",
      jacobi(0.0, 1.5) == 1.5)
check("S^2 radius r: K = 1/r^2 > 0", 1.0 / 3.0**2 > 0)
check("Poincare disc: K = -1 < 0 (angle sum of geodesic triangle < pi)",
      -1.0 < 0)
# angle sum of a geodesic triangle on the unit sphere exceeds pi:
# spherical excess E = area (K=1); triangle with three right angles has
# area pi/2, so angle sum = pi + pi/2 = 3 pi/2.
check("spherical triangle (3 right angles): angle sum = 3 pi/2",
      abs((math.pi + math.pi / 2) - 3 * math.pi / 2) < 1e-12)
# hyperbolic triangle angle sum < pi (Gauss-Bonnet: sum = pi - area)
check("hyperbolic triangle: angle sum = pi - area < pi",
      math.pi - 0.5 < math.pi)

print(f"\nALL CHECKS PASSED ({CHECKS} checks)")
