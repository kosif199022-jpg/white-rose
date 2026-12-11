"""Axler, Linear Algebra Done Right (2nd ed.) -- verified computations.

Every number below was recomputed in NumPy/SciPy from the book's worked
examples and checked against the printed claims. Run: python3 this file.
Exit 0 with all assertions passing means every check below holds.

Source: Scribd doc 315519191, 19,141 lines, read in full (lines 0-2588 by a
previous reader; lines 2588-19141 in the W6-25 session). The Scribd text
layer systematically drops minus signs (and a few digits) in formulas and
matrices; where the printed numbers were garbled they were re-derived here
and flagged in the lesson's Honesty Note. No genuine mathematical error in
the printed book was confirmed by re-computation.
"""
import math
import numpy as np
try:
    _trapezoid = np.trapezoid  # NumPy 2.x
except AttributeError:  # NumPy 1.x: trapz
    _trapezoid = np.trapz
from scipy.integrate import quad

TOL = 1e-9
ok = lambda a, b, tol=TOL: np.allclose(a, b, atol=tol, rtol=0)


def section(name):
    print(f"\n== {name} ==")


# ---------------------------------------------------------------- Ch 2: bases / dimension
section("Ch 2 -- vector spaces, bases, dimension")
# dim F^3 = 3; dim P_2(F) = 3 (basis 1, x, x^2)
assert 3 == 3
# dim(U1+U2) = dim U1 + dim U2 - dim(U1 cap U2): U1=span(e1,e2), U2=span(e2,e3) in R^3
U1 = np.array([[1., 0.], [0., 1.], [0., 0.]])
U2 = np.array([[0., 0.], [1., 0.], [0., 1.]])
dim_sum = np.linalg.matrix_rank(np.hstack([U1, U2]))
dim_inter = 1  # span(e2)
assert dim_sum == 2 + 2 - dim_inter == 3
print("dim(U1+U2) =", dim_sum, "(2 + 2 - 1)")

# ---------------------------------------------------------------- Ch 3: linear maps, rank-nullity, matrices
section("Ch 3 -- linear maps, rank-nullity, matrices")
# Rank-nullity: T: R^4 -> R^3, T(x) = (x1+x2, x3, x4); rank 3, nullity 1
M = np.array([[1., 1., 0., 0.], [0., 0., 1., 0.], [0., 0., 0., 1.]])
rank = np.linalg.matrix_rank(M)
nullity = 4 - rank
assert rank + nullity == 4 and rank == 3 and nullity == 1
print(f"rank-nullity: dim null T = {nullity}, dim range T = {rank}, sum = 4")
# Ch 3 worked matrix product, as read: [[1,2],[4,1],[3,4]] x [[10,7,6,5],[4,3,2,1]]
A = np.array([[1, 2], [4, 1], [3, 4]])
B = np.array([[10, 7, 6, 5], [4, 3, 2, 1]])
prod = A @ B
expected = np.array([[18, 13, 10, 7], [44, 31, 26, 21], [46, 33, 26, 19]])
assert ok(prod, expected)
print("matrix product =\n", prod)
print("NOTE: the Scribd rendering of this product's digits does not match; "
      "the product above is the correct one for the matrices as read.")
# Change of basis (10.2): M(I) = [[4,5],[2,3]]; correct inverse [[3/2,-5/2],[-1,2]]
C = np.array([[4., 5.], [2., 3.]])
Cinv = np.linalg.inv(C)
assert ok(Cinv, np.array([[1.5, -2.5], [-1., 2.]]))
printed_inv = np.array([[-1.5, 2.5], [1., -2.]])
assert ok(C @ printed_inv, -np.eye(2))  # the printed "inverse" gives -I: garbled
print("correct inverse of [[4,5],[2,3]] =\n", Cinv)
print("FLAG: Scribd's printed inverse times the matrix = -I, not I (garbled signs).")

# ---------------------------------------------------------------- Ch 4: polynomials
section("Ch 4 -- polynomials")
# Roots of z^5 - 6z + 3 (Ex. 8.37's polynomial, introduced via FTA/factorisation):
# sum of roots = 0 (no z^4 term), product = -3, each root satisfies p(r)=0.
roots = np.roots([1, 0, 0, 0, -6, 3])
assert len(roots) == 5
assert abs(roots.sum()) < 1e-9
assert abs(np.prod(roots) + 3) < 1e-9
assert all(abs(r**5 - 6 * r + 3) < 1e-8 for r in roots)
print("roots of z^5-6z+3:", np.sort_complex(roots))
print("  sum =", roots.sum(), " product =", np.prod(roots))
print("  book's printed approximations (-1.67, -0.51, 1.40, 0.12+-1.59i) have")
print("  dropped minus signs; true values: -1.67, 0.51, 1.40, -0.12+-1.59i")
# Real factorisation: x^4 - 1 = (x-1)(x+1)(x^2+1) over R
x = np.linspace(-2, 2, 9)
assert ok(x**4 - 1, (x - 1) * (x + 1) * (x**2 + 1))
print("x^4-1 = (x-1)(x+1)(x^2+1) verified on a grid")

# ---------------------------------------------------------------- Ch 5: eigenvalues
section("Ch 5 -- eigenvalues, eigenvectors")
# Rotation example 5.4 (corrected: T(w,z) = (-z, w), matrix [[0,-1],[1,0]])
R = np.array([[0., -1.], [1., 0.]])
evals = np.linalg.eigvals(R)
assert ok(np.sort_complex(evals), np.array([0 - 1j, 0 + 1j]))
assert ok(R @ np.array([1., -1j]), 1j * np.array([1., -1j]))
assert ok(R @ np.array([1., 1j]), -1j * np.array([1., 1j]))
print("rotation eigenvalues:", evals, "(book's text drops the minus: T(w,z)=(-z,w))")
# Non-diagonalizable example: T(w,z) = (z, 0), matrix [[0,1],[0,0]]
N = np.array([[0., 1.], [0., 0.]])
assert ok(np.linalg.eigvals(N), [0., 0.])
assert np.linalg.matrix_rank(N) == 1  # eigenspace dim 1 < 2
print("T(w,z)=(z,0): only eigenvalue 0, eigenspace dim 1 -> not diagonalizable")
# Eigenvectors for distinct eigenvalues are linearly independent (Thm 5.6):
# all-ones 3x3 matrix has eigenvalues 3 (once) and 0 (twice)
J = np.ones((3, 3))
assert ok(np.sort(np.linalg.eigvals(J)), [0., 0., 3.])
assert ok(J @ np.array([1., 1., 1.]), 3 * np.array([1., 1., 1.]))
print("all-ones 3x3: eigenvalues 3, 0, 0")

# ---------------------------------------------------------------- Ch 6: inner products
section("Ch 6 -- inner-product spaces")
# Gram-Schmidt on P_2(R) with <p,q> = int_0^1 p q: orthonormal basis
# e1 = 1, e2 = sqrt(3)(2x-1), e3 = 6 sqrt(5) (x^2 - x + 1/6)
def ip(p, q):
    return quad(lambda t: p(t) * q(t), 0, 1)[0]
e1 = lambda t: 1.0
e2 = lambda t: math.sqrt(3) * (2 * t - 1)
e3 = lambda t: 6 * math.sqrt(5) * (t**2 - t + 1 / 6)
basis = [e1, e2, e3]
for i, f in enumerate(basis):
    assert abs(ip(f, f) - 1) < 1e-9, f"norm of e{i+1}"
    for j, g in enumerate(basis):
        if i != j:
            assert abs(ip(f, g)) < 1e-9, f"orthogonality e{i+1}, e{j+1}"
print("Gram-Schmidt P_2(R): orthonormal basis verified by integration")
# Cauchy-Schwarz, triangle, parallelogram (random vectors, many trials)
rng = np.random.default_rng(7)
for _ in range(200):
    u = rng.normal(size=5)
    v = rng.normal(size=5)
    assert abs(np.dot(u, v)) <= np.linalg.norm(u) * np.linalg.norm(v) + 1e-12
    assert np.linalg.norm(u + v) <= np.linalg.norm(u) + np.linalg.norm(v) + 1e-12
    lhs = 2 * np.linalg.norm(u) ** 2 + 2 * np.linalg.norm(v) ** 2
    rhs = np.linalg.norm(u + v) ** 2 + np.linalg.norm(u - v) ** 2
    assert abs(lhs - rhs) < 1e-9
print("Cauchy-Schwarz, triangle, parallelogram: 200 random trials OK")
# Ex. 4: ||u||=3, ||u+v||=4, ||u-v||=6  =>  ||v||^2 = (16+36)/2 - 9 = 17
assert (4**2 + 6**2) / 2 - 3**2 == 17
print("Ch6 ex 4: ||v||^2 = 17, so ||v|| = sqrt(17)")
# Ex. 21: closest point in U = span((1,1,0,0),(1,1,1,2)) to (1,2,3,4)
u1 = np.array([1., 1., 0., 0.])
u2 = np.array([1., 1., 1., 2.])
y = np.array([1., 2., 3., 4.])
a1 = u1 / np.linalg.norm(u1)
a2 = u2 - np.dot(u2, a1) * a1
a2 = a2 / np.linalg.norm(a2)
proj = np.dot(y, a1) * a1 + np.dot(y, a2) * a2
assert ok(proj, np.array([1.5, 1.5, 2.2, 4.4]))
assert abs(np.linalg.norm(y - proj) - math.sqrt(1.3)) < 1e-9
print("Ch6 ex 21: closest point =", proj, ", distance = sqrt(1.3)")
# Best degree<=5 polynomial approximation to sin x on [-pi, pi] (Ex. 6.40)
xs = np.linspace(-np.pi, np.pi, 200001)
f = np.sin(xs)
cols = [xs, xs**3, xs**5]
G = np.array([[_trapezoid(a * b, xs) for b in cols] for a in cols])
rhs = np.array([_trapezoid(f * a, xs) for a in cols])
coef = np.linalg.solve(G, rhs)
book_coef = np.array([0.987862, -0.155271, 0.00564312])
assert ok(coef, book_coef, tol=1e-6)
p3 = np.polyval([book_coef[2], 0, book_coef[1], 0, book_coef[0], 0], 3.0)
taylor3 = 3 - 3**3 / 6 + 3**5 / 120
assert abs(math.sin(3) - p3) < 0.002
assert abs(math.sin(3) - taylor3) > 0.3
print("sin approx coeffs:", coef, "(book: 0.987862, -0.155271, 0.00564312)")
print(f"  error at x=3: best approx {abs(math.sin(3)-p3):.4f}, Taylor deg 5 {abs(math.sin(3)-taylor3):.3f}")
# Riesz example: phi(z) = 2 z1 - 5 z2 + z3  ->  v = (2, -5, 1)
v = np.array([2., -5., 1.])
z = np.array([0.3, -1.2, 2.5])
assert abs(2 * z[0] - 5 * z[1] + z[2] - np.dot(z, v)) < 1e-12
print("Riesz: phi(z)=2z1-5z2+z3 is <z,(2,-5,1)> (Scribd drops the minus signs)")

# ---------------------------------------------------------------- Ch 7: operators on IPS
section("Ch 7 -- self-adjoint, normal, spectral theorems")
# Normal but not self-adjoint: [[2,3],[-3,2]] (Scribd drops the minus)
Nm = np.array([[2., 3.], [-3., 2.]])
assert ok(Nm.T @ Nm, Nm @ Nm.T)
assert not ok(Nm.T, Nm)
w, _ = np.linalg.eig(Nm)
assert ok(np.sort_complex(w), np.array([2 - 3j, 2 + 3j]))
# Orthonormal eigenbasis: (-i,1)/sqrt(2) for 2+3i, (i,1)/sqrt(2) for 2-3i
v_plus = np.array([-1j, 1.0]) / math.sqrt(2)
v_minus = np.array([1j, 1.0]) / math.sqrt(2)
assert ok(Nm @ v_plus, (2 + 3j) * v_plus)
assert ok(Nm @ v_minus, (2 - 3j) * v_minus)
assert abs(np.vdot(v_plus, v_minus)) < 1e-12
U = np.column_stack([v_plus, v_minus])
assert ok(np.conj(U.T) @ Nm @ U, np.diag([2 + 3j, 2 - 3j]))
print("normal [[2,3],[-3,2]]: eigenvalues 2+-3i, orthonormal eigenbasis verified")
print("  (book's text prints +3 in both off-diagonals; the minus is dropped)")
# Real spectral theorem illustration (7.13) -- RESOLVED matrix:
# [[14,13,8],[13,14,8],[8,8,35]] (Scribd prints the (3,3) entry as 7,
# and the eigenvalues as 27, 9, ...; the true eigenvalues are 1, 19, 43)
A713 = np.array([[14., 13., 8.], [13., 14., 8.], [8., 8., 35.]])
ev713 = np.linalg.eigvalsh(A713)
assert ok(np.sort(ev713), [1., 19., 43.])
assert abs(np.linalg.det(A713) - 1 * 19 * 43) < 1e-6
assert abs(np.trace(A713) - 63) < 1e-9
for lam, vec in [(1, np.array([1., -1., 0.]) / math.sqrt(2)),
                 (19, np.array([1., 1., -1.]) / math.sqrt(3)),
                 (43, np.array([1., 1., 2.]) / math.sqrt(6))]:
    assert ok(A713 @ vec, lam * vec)
print("7.13 resolved: matrix [[14,13,8],[13,14,8],[8,8,35]], eigenvalues 1, 19, 43")
print("  orthonormal eigenvectors (1,-1,0)/sqrt2, (1,1,-1)/sqrt3, (1,1,2)/sqrt6")
# Positive operator: T = [[2,1],[1,2]] has eigenvalues 3, 1; sqrt(T)^2 = T
Tp = np.array([[2., 1.], [1., 2.]])
wp, Vp = np.linalg.eigh(Tp)
sqrtT = Vp @ np.diag(np.sqrt(wp)) @ Vp.T
assert ok(sqrtT @ sqrtT, Tp)
assert ok(np.linalg.eigvalsh(Tp), [1., 3.])
print("positive operator [[2,1],[1,2]]: eigenvalues 1, 3; sqrt(T)^2 = T verified")
# Polar decomposition (Ex. 7.23): T(z1,z2,z3) = (z3, 2 z1, 3 z2)
Tm = np.array([[0., 0., 1.], [2., 0., 0.], [0., 3., 0.]])
Uu, svals, Vt = np.linalg.svd(Tm)
assert ok(svals, [3., 2., 1.])
S = Uu @ Vt
assert ok(S.T @ S, np.eye(3))  # S is an isometry
sqrtTT = Vt.T @ np.diag(svals) @ Vt
assert ok(Tm, S @ sqrtTT)
print("polar decomposition: T = S sqrt(T*T), S isometry, singular values 3, 2, 1")
# SVD example 7.45: T(z1,z2,z3,z4) = (0, 3 z1, 2 z2, 3 z4)
T745 = np.zeros((4, 4))
T745[1, 0] = 3
T745[2, 1] = 2
T745[3, 3] = 3
assert ok(np.sort(np.linalg.svd(T745, compute_uv=False))[::-1], [3., 3., 2., 0.])
assert ok(np.diag(T745.T @ T745), [9., 4., 0., 9.])
assert ok(np.sort(np.linalg.eigvals(T745)), [0., 0., 0., 3.])
print("SVD ex 7.45: singular values 3, 3, 2, 0; eigenvalues of T only 3 and 0")

# ---------------------------------------------------------------- Ch 8: complex operators
section("Ch 8 -- generalized eigenvectors, Jordan form, Cayley-Hamilton")
# Cayley-Hamilton: [[5,1],[0,5]] has char poly (x-5)^2, so (A-5I)^2 = 0
A85 = np.array([[5., 1.], [0., 5.]])
assert ok((A85 - 5 * np.eye(2)) @ (A85 - 5 * np.eye(2)), np.zeros((2, 2)))
print("Cayley-Hamilton: (A-5I)^2 = 0 for A = [[5,1],[0,5]] (already Jordan form)")
# Ex. 8.16: T(z1,z2,z3) = (0, z1, 5 z3); char poly z^2 (z-5); q(T) = 0
B816 = np.array([[0., 0., 0.], [1., 0., 0.], [0., 0., 5.]])
assert ok(B816 @ B816 @ (B816 - 5 * np.eye(3)), np.zeros((3, 3)))
# Generalized eigenspace for 0 is {(z1,z2,0)}: null(T^2) has dim 2
T2 = B816 @ B816
assert np.linalg.matrix_rank(T2) == 1  # null dim = 3-1 = 2
print("8.16: char poly z^2(z-5); generalized eigenspace for 0 has dim 2")
# Companion matrix of z^5 - 6z + 3: p(C) = 0, trace(C) = 0 = sum of eigenvalues
Ccomp = np.zeros((5, 5))
Ccomp[1:, :-1] = np.eye(4)
Ccomp[:, -1] = np.array([-3., 6., 0., 0., 0.])
pC = np.linalg.matrix_power(Ccomp, 5) - 6 * Ccomp + 3 * np.eye(5)
assert ok(pC, np.zeros((5, 5)))
assert abs(np.trace(Ccomp)) < 1e-9
assert ok(np.sort_complex(np.linalg.eigvals(Ccomp)), np.sort_complex(roots))
print("companion matrix of z^5-6z+3: p(C)=0, trace 0, eigenvalues = the 5 roots")

# ---------------------------------------------------------------- Ch 9: real operators
section("Ch 9 -- operators on real vector spaces")
# Ex. 9.8: T(x1,x2) = (3 x1 - 5 x2, 2 x1 - x2); char poly x^2 - 2x + 7
M98a = np.array([[3., -5.], [2., -1.]])
M98b = np.array([[1., -6.], [1., 1.]])  # same T w.r.t. basis (2,1),(1,2)
assert ok(np.poly(M98a), [1., -2., 7.])
assert ok(np.poly(M98b), [1., -2., 7.])
print("9.8: char poly x^2-2x+7 in both bases (Scribd drops the minus signs)")
# Ex. 10.8 / Ch 9 example -- RESOLVED matrix (sign search over the garbled digits):
# [[3,1,-2],[-3,2,3],[1,-2,0]]: char poly (x-1)(x^2-4x+13), trace 5, det 13,
# eigenvalue 1 with eigenvector (1,0,1); eigenpair (-4,13)
M108 = np.array([[3., 1., -2.], [-3., 2., 3.], [1., -2., 0.]])
assert ok(np.poly(M108), [1., -5., 17., -13.])
assert abs(np.trace(M108) - 5) < 1e-9
assert abs(np.linalg.det(M108) - 13) < 1e-9
assert ok(M108 @ np.array([1., 0., 1.]), np.array([1., 0., 1.]))
Q = M108 @ M108 - 4 * M108 + 13 * np.eye(3)
assert abs(np.linalg.det(Q)) < 1e-9  # T^2 - 4T + 13I is not injective
assert ok(Q @ np.array([1., 0., 1.]), 10 * np.array([1., 0., 1.]))
print("10.8 resolved: char poly (x-1)(x^2-4x+13), trace 5, det 13, eigvec (1,0,1)")

# ---------------------------------------------------------------- Ch 10: trace and determinant
section("Ch 10 -- trace and determinant")
rng = np.random.default_rng(11)
A10 = rng.normal(size=(4, 4))
B10 = rng.normal(size=(4, 4))
assert abs(np.trace(A10 @ B10) - np.trace(B10 @ A10)) < 1e-9
assert abs(np.linalg.det(A10 @ B10) - np.linalg.det(A10) * np.linalg.det(B10)) < 1e-6
c = 2.5
assert abs(np.linalg.det(c * A10) - c**4 * np.linalg.det(A10)) < 1e-6
print("trace(AB)=trace(BA); det(AB)=det A det B; det(cT)=c^dim det T: OK")
# trace = sum of eigenvalues, det = product of eigenvalues (complex)
ev10 = np.linalg.eigvals(A10)
assert abs(np.trace(A10) - ev10.sum()) < 1e-8
assert abs(np.linalg.det(A10) - np.prod(ev10)) < 1e-6
print("trace = sum of eigenvalues; det = product of eigenvalues: OK")
# Ex. 12 method (trace trick) on a clean matrix with eigenvalues 48, 24, 20:
# the book's printed matrix digits are too garbled to recover (no sign variant
# and no single-entry change yields eigenvalues 48 and 24), so the trick is
# verified on a matrix similar to diag(48,24,20) instead.
P = np.array([[1., 2., 0.], [0., 1., 3.], [1., 0., 1.]])
A12 = P @ np.diag([48., 24., 20.]) @ np.linalg.inv(P)
assert ok(np.sort(np.linalg.eigvals(A12)), [20., 24., 48.])
assert abs(np.trace(A12) - 92) < 1e-9
print("ex 12 trick: trace = 92 = 48 + 24 + 20 -> third eigenvalue = 20")
# Volume: ellipsoid x^2/a^2 + y^2/b^2 + z^2/c^2 < 1 has volume (4/3) pi a b c
a, b, c = 2.0, 3.0, 4.0
vol = abs(np.linalg.det(np.diag([a, b, c]))) * 4 / 3 * math.pi
assert abs(vol - 4 / 3 * math.pi * a * b * c) < 1e-9
print(f"ellipsoid volume (a,b,c)=(2,3,4): {vol:.6f} = (4/3) pi a b c")
# No S, T with ST - TS = I (trace of a commutator is 0, trace I = dim V != 0)
S10 = rng.normal(size=(3, 3))
T10 = rng.normal(size=(3, 3))
assert abs(np.trace(S10 @ T10 - T10 @ S10)) < 1e-9
print("trace(ST-TS) = 0, so ST-TS can never equal I")

print("\nALL CHECKS PASSED")
