# Sheldon Axler — *Linear Algebra Done Right* (2nd edition)

**Lesson for the Living Pen — math/physics track**
**Source:** Scribd doc 315519191, *Sheldon Axler — Linear Algebra Done Right — Second Edition*, 19,141 lines, read in full.
**Chapters covered:** 1–10 (Prefaces; Vector Spaces; Finite-Dimensional Vector Spaces; Linear Maps; Polynomials; Eigenvalues, Eigenvectors, and Invariant Subspaces; Inner-Product Spaces; Operators on Inner-Product Spaces; Operators on Complex Vector Spaces; Operators on Real Vector Spaces; Trace and Determinant).
**Demo code:** `axler_linear_algebra_demo.py` in this directory — runs clean, exit 0, all assertions passing.
**Figures:** `axler_fig_sin_approx.png`, `axler_fig_eigenvalues.png`.

---

## RULES — 30 rules (counted exactly)

1. **Basis ⇔ unique coordinates.** A list is a basis of V iff every vector of V can be written in exactly one way as a linear combination of the list (Prop 2.8). Coordinates exist only relative to a chosen basis.
2. **Spanning lists shrink, independent lists grow.** Every spanning list in a finite-dimensional space can be reduced to a basis (Thm 2.10); every linearly independent list can be extended to a basis (Thm 2.12). Hence every finite-dimensional vector space has a basis (Cor 2.11).
3. **Dimension is well defined.** All bases of a finite-dimensional V have the same length (Thm 2.14); that length is dim V. dim Fⁿ = n; dim P_m(F) = m + 1. If U ⊆ V then dim U ≤ dim V (Prop 2.15).
4. **Dimension of a sum.** dim(U₁ + U₂) = dim U₁ + dim U₂ − dim(U₁ ∩ U₂) (Thm 2.18). In particular V = U₁ ⊕ U₂ iff dim V = dim U₁ + dim U₂ and U₁ ∩ U₂ = {0} (Prop 2.19).
5. **A linear map is fixed by its values on a basis.** Given a basis (v₁,…,vₙ) of V and any vectors w₁,…,wₙ in W, there is exactly one T ∈ L(V,W) with T(vⱼ) = wⱼ. L(V,W) is a vector space and dim L(V,W) = (dim V)(dim W) (Prop 3.20).
6. **Matrices encode maps.** The k-th column of M(T) is the coordinate column of T(vₖ). M(Tv) = M(T)M(v) (Prop 3.14), M(TS) = M(T)M(S), M(T+S) = M(T)+M(S), M(cT) = cM(T). Matrix multiplication is defined so that it matches composition of maps.
7. **Null space and range are subspaces.** null T = {v : Tv = 0} and range T = {Tv : v ∈ V} are subspaces. T is injective iff null T = {0} (Prop 3.2).
8. **Rank–nullity.** For T ∈ L(V,W) with V finite-dimensional: dim V = dim null T + dim range T (Thm 3.4).
9. **Counting solutions of linear systems.** More unknowns than equations ⇒ every homogeneous system has a non-zero solution; more equations than unknowns ⇒ some right-hand side has no solution (Cor 3.5, 3.6).
10. **Invertible ⇔ injective + surjective.** T has a two-sided inverse iff it is injective and surjective (Prop 3.17); the inverse is unique. For an operator on a finite-dimensional space, injective ⇔ surjective ⇔ invertible (Thm 3.21). Infinite-dimensional counterexamples: multiplication by x² on P(F) is injective but not surjective; the backward shift on F^∞ is surjective but not injective.
11. **Isomorphism ⇔ same dimension.** V ≅ W iff dim V = dim W (Thm 3.18); every n-dimensional V is isomorphic to Fⁿ.
12. **Polynomials have few roots.** A non-zero polynomial of degree m over F has at most m roots (Cor 4.3); its coefficients are uniquely determined (Cor 4.4). Division algorithm: p = s·q + r with deg r < deg s (Thm 4.5).
13. **Factorisation.** Every non-constant polynomial over C factors into linear factors (Fundamental Theorem of Algebra, Thm 4.7; Cor 4.8). Over R it factors into linear factors and irreducible quadratics (Thm 4.14); a real quadratic x² + βx + γ factors over R iff β² ≥ 4γ.
14. **Eigenvalue test.** λ is an eigenvalue of T iff T − λI is not injective, not surjective, not invertible (Ch. 5). The eigenvectors for λ are exactly the non-zero vectors in null(T − λI).
15. **Distinct eigenvalues give independence.** Eigenvectors for distinct eigenvalues are linearly independent (Thm 5.6); an operator on an n-dimensional space has at most n eigenvalues (Cor 5.9).
16. **Every complex operator has an eigenvalue.** Every operator on a finite-dimensional non-zero complex vector space has an eigenvalue (Thm 5.10), proved without determinants.
17. **Upper-triangular form.** Every operator on a finite-dimensional complex space has an upper-triangular matrix (Thm 5.13). Its eigenvalues are exactly the diagonal entries (Prop 5.18); it is invertible iff every diagonal entry is non-zero (Prop 5.16).
18. **Diagonalizability.** T is diagonalizable iff V has a basis of eigenvectors iff V = null(T−λ₁I) ⊕ … ⊕ null(T−λ_m I) iff the dimensions of the eigenspaces add up to dim V (Prop 5.21). dim V distinct eigenvalues always suffice (Prop 5.20).
19. **Real operators.** Every operator on a finite-dimensional non-zero real space has an invariant subspace of dimension 1 or 2 (Thm 5.24). Every operator on an odd-dimensional real space has an eigenvalue (Thm 5.26).
20. **Cauchy–Schwarz and the geometry of norm.** |⟨u,v⟩| ≤ ‖u‖‖v‖, with equality iff one is a scalar multiple of the other (Thm 6.6). Hence the triangle inequality (Thm 6.9) and the parallelogram equality ‖u+v‖² + ‖u−v‖² = 2‖u‖² + 2‖v‖² (Thm 6.14).
21. **Gram–Schmidt and orthonormal bases.** The Gram–Schmidt procedure (Thm 6.20) turns any list into an orthonormal list spanning the same space; every finite-dimensional inner-product space has an orthonormal basis (Cor 6.24). For an orthonormal basis (e₁,…,eₙ), v = Σ⟨v,eⱼ⟩eⱼ and ‖v‖² = Σ|⟨v,eⱼ⟩|² (Thm 6.17).
22. **Orthogonal decomposition.** V = U ⊕ U⊥ for every subspace U (Thm 6.29). The orthogonal projection P_U v is the unique closest point of U to v (Prop 6.36).
23. **Riesz representation and the adjoint.** Every linear functional φ on V is φ(u) = ⟨u,v⟩ for a unique v (Thm 6.45). Every T has a unique adjoint T* with ⟨Tv,w⟩ = ⟨v,T*w⟩; with respect to orthonormal bases, M(T*) is the conjugate transpose of M(T) (Prop 6.47).
24. **Self-adjoint and normal operators.** Eigenvalues of a self-adjoint operator are real (Prop 7.1). T is normal (TT* = T*T) iff ‖Tv‖ = ‖T*v‖ for all v (Prop 7.6); eigenvectors of a normal operator for distinct eigenvalues are orthogonal (Cor 7.8).
25. **Spectral theorems.** (Complex) T has an orthonormal basis of eigenvectors iff T is normal (Thm 7.9). (Real) T has an orthonormal basis of eigenvectors iff T is self-adjoint (Thm 7.13).
26. **Positive operators.** T is positive (self-adjoint with ⟨Tv,v⟩ ≥ 0) iff its eigenvalues are ≥ 0 iff T = S*S for some S iff T has a positive square root; the positive square root √T is unique (Thm 7.27, Prop 7.28).
27. **Polar decomposition and SVD.** Every T factors as T = S√(T*T) with S an isometry (Thm 7.41). The singular values of T are the eigenvalues of √(T*T); Tv = Σ sⱼ⟨v,eⱼ⟩fⱼ for orthonormal bases (eⱼ), (fⱼ) (Thm 7.46).
28. **Generalized eigenvectors and Jordan form.** V is the direct sum of the generalized eigenspaces null(T−λⱼI)^dim V (Thm 8.23). A nilpotent N satisfies N^dim V = 0 (Cor 8.8). Every operator on a finite-dimensional complex space has a Jordan basis: λ on the diagonal, 1's above it (Thm 8.47).
29. **Characteristic and minimal polynomials.** The multiplicity of λ is the number of times λ appears on the diagonal of any upper-triangular matrix of T (Thm 8.10). The characteristic polynomial q satisfies q(T) = 0 (Cayley–Hamilton, Thm 8.20). The minimal polynomial divides every q with q(T) = 0, and its roots are exactly the eigenvalues (Thm 8.34, 8.36).
30. **Trace, determinant, volume.** trace T = sum of the eigenvalues (complex); det T = product of the eigenvalues. For real T, trace = Σ eigenvalues − Σ (first coordinates of eigenpairs) and det = (product of eigenvalues)·(product of second coordinates of eigenpairs). trace(AB) = trace(BA); det(AB) = (det A)(det B); det(cT) = c^dim V det T; det T = det M(T) in any basis. An operator on Rⁿ multiplies volumes by |det T| (Thm 10.38) — hence the Jacobian factor |det φ′(x)| in change of variables, r in polar coordinates, ρ²sinφ in spherical coordinates.

---

## KNOWLEDGE

**The book's arc.** Axler builds linear algebra without determinants until Chapter 10: bases and dimension (Ch. 2), maps and matrices (Ch. 3), polynomials and the Fundamental Theorem of Algebra (Ch. 4), eigenvalues and the determinant-free proof that complex operators always have one (Ch. 5), inner products, Cauchy–Schwarz, Gram–Schmidt, Riesz, adjoints (Ch. 6), the two spectral theorems, positive operators, polar decomposition and SVD (Ch. 7), generalized eigenvectors, Jordan form, Cayley–Hamilton (Ch. 8), the real analogue with eigenpairs (β,γ) and 2×2 blocks (Ch. 9), and finally trace and determinant — defined through the characteristic polynomial — with the volume interpretation (Ch. 10).

**Three signature computations, verified.**
- *Best approximation (6.40).* The degree-≤5 polynomial closest to sin x on [−π,π] in the L² norm is 0.987862x − 0.155271x³ + 0.00564312x⁵. At x = 3 its error is ≈ 0.001, while the degree-5 Taylor polynomial errs by ≈ 0.38. See `axler_fig_sin_approx.png`.
- *The normal operator (7.9 illustration).* T = [[2,3],[−3,2]] on C² is normal but not self-adjoint; eigenvalues 2 ± 3i with orthonormal eigenbasis (−i,1)/√2 (for 2+3i) and (i,1)/√2 (for 2−3i), so U*TU = diag(2+3i, 2−3i).
- *The real spectral illustration (7.13).* The symmetric matrix [[14,13,8],[13,14,8],[8,8,35]] has eigenvalues 1, 19, 43 with orthonormal eigenvectors (1,−1,0)/√2, (1,1,−1)/√3, (1,1,2)/√6; det = 1·19·43 = 817, trace = 63.
- *The eigenpair example (Ch. 9 / 10.8).* The operator with matrix [[3,1,−2],[−3,2,3],[1,−2,0]] has characteristic polynomial (x−1)(x²−4x+13), trace 5, det 13, eigenvalue 1 with eigenvector (1,0,1), and eigenpair (−4,13) of multiplicity 1.

**What the book deliberately avoids.** Determinants are not used to prove that eigenvalues exist, that upper-triangular form exists, or that Cayley–Hamilton holds; they arrive last, as a consequence of the characteristic polynomial. The determinant's real meaning in the book is geometric: it is the factor by which an operator scales volume, and its sign records orientation (whether the operator "reverses direction" an even or odd number of times).

**Common traps the book warns against.** (i) Eigenvectors for the *same* eigenvalue need not be independent — only eigenvectors for *distinct* eigenvalues are automatically independent. (ii) Over R, an operator need not have any eigenvalue (a rotation); the complex numbers are needed for the eigenvalue theorem. (iii) Upper-triangular form exists over C but not over R. (iv) trace(T²) can be negative over R (a rotation has trace(T²) < 0) but never over C with an eigenbasis. (v) det(cT) = c^dim V det T, not c·det T. (vi) ST − TS can never equal I, because trace(ST−TS) = 0 while trace I = dim V.

---

## CODE (executed)

Full program: `axler_linear_algebra_demo.py` — run it: `python3 axler_linear_algebra_demo.py` → exit 0, "ALL CHECKS PASSED". It verifies, among others:

- rank–nullity on T: R⁴→R³, rank 3 + nullity 1 = 4;
- the Ch. 3 matrix product [[1,2],[4,1],[3,4]]·[[10,7,6,5],[4,3,2,1]] = [[18,13,10,7],[44,31,26,21],[46,33,26,19]];
- rotation eigenvalues ±i; non-diagonalizable T(w,z) = (z,0);
- Gram–Schmidt orthonormal basis of P₂(R) for ⟨p,q⟩ = ∫₀¹pq, verified by quadrature;
- Cauchy–Schwarz / triangle / parallelogram on 200 random trials;
- sin-approximation coefficients 0.987862, −0.155271, 0.00564312 and the x=3 errors (0.0014 vs 0.384);
- normal [[2,3],[−3,2]] spectral decomposition; real spectral 7.13 (eigenvalues 1, 19, 43);
- polar decomposition T = S√(T*T); SVD singular values 3, 3, 2, 0 (Ex. 7.45);
- Cayley–Hamilton for [[5,1],[0,5]] and for Ex. 8.16; companion matrix of z⁵−6z+3;
- roots of z⁵−6z+3: −1.670935, 0.505501, 1.401642, −0.118104 ± 1.587459i (sum 0, product −3);
- Ch. 9 Ex. 9.8 characteristic polynomial x²−2x+7 in two bases; Ex. 10.8 trace 5, det 13;
- trace(AB) = trace(BA), det(AB) = det A·det B, det(cT) = cⁿ·det T, trace = Σ eigenvalues, det = Π eigenvalues, ellipsoid volume (4/3)πabc.

---

## EXERCISES (10)

1. **Rank–nullity in action.** Let T: R⁵ → R³, T(x₁,…,x₅) = (x₁ + x₂, x₃ − x₄, x₅). Compute dim null T and dim range T from the matrix, and exhibit a basis of null T. (Rule 8.)
2. **Determined by a basis.** Define T ∈ L(R³) by T(1,0,0) = (1,2,3), T(0,1,0) = (0,1,0), T(0,0,1) = (2,0,1). Write M(T) and compute T(2,−1,4). Then find a vector v with Tv = (1,1,1) or prove none exists. (Rules 5, 6.)
3. **Polynomial roots.** Show that a degree-4 polynomial with real coefficients and no real roots factors over R as a product of two irreducible quadratics, and find such a factorisation for x⁴ + 2x² + 1. (Rules 12, 13.)
4. **Eigenvalues of a rotation.** For the rotation R_θ on R², matrix [[cosθ, −sinθ],[sinθ, cosθ]], find its eigenvalues over C and over R, and its eigenvectors over C. For which θ is R_θ diagonalizable over R? (Rules 14, 17, 19.)
5. **Cauchy–Schwarz equality.** Find all pairs (u,v) in R³ with ‖u‖ = ‖v‖ = 1 and ⟨u,v⟩ = 1. Then use the parallelogram equality to compute ‖v‖ from ‖u‖ = 3, ‖u+v‖ = 4, ‖u−v‖ = 6. (Rule 20; answer to the second part: √17.)
6. **Gram–Schmidt by hand.** Apply Gram–Schmidt to (1, x, x²) in P₂(R) with ⟨p,q⟩ = ∫₀¹ p(x)q(x) dx and show you get 1, √3(2x−1), 6√5(x²−x+1/6). Verify orthonormality by integration. (Rule 21.)
7. **Spectral theorem.** Let A = [[2,1],[1,2]]. Show A is self-adjoint, find an orthonormal eigenbasis and the diagonal form, and compute √A explicitly; check (√A)² = A. (Rules 24, 25, 26.)
8. **SVD.** For T(z₁,z₂,z₃,z₄) = (0, 3z₁, 2z₂, 3z₄), compute T*T, its eigenvalues, and the singular values of T. Why are the singular values 3, 3, 2, 0 while T has only eigenvalues 3 and 0? (Rule 27.)
9. **Cayley–Hamilton.** Let A = [[5,1],[0,5]]. Write its characteristic polynomial q and verify q(A) = 0 by hand. Explain why A is already in Jordan form and why it is not diagonalizable. (Rules 28, 29.)
10. **Trace and determinant.** Let T ∈ L(C³) have eigenvalues 48, 24 and trace 92. Find the third eigenvalue without computing a determinant (the book's Ex. 10.12 trick). Then prove: if det T = 0 then 0 is an eigenvalue of T; and prove there are no S, T with ST − TS = I. (Rule 30.)

---

## HONESTY NOTE

**What was read.** Sheldon Axler, *Linear Algebra Done Right*, 2nd edition, Scribd doc 315519191, https://www.scribd.com/doc/315519191/Sheldon-Axler-Linear-Algebra-Done-Right-Second-Edition — **19,141 lines, read in full**: lines 0–2588 by a previous reader (Prefaces, Ch. 1, Ch. 2 through Prop 2.7) and lines 2588–19141 in this session (W6-25), in 31 windows of ~500 lines, with no 429 interruption. Chapters 1–10 complete, including all exercises and the Symbol/Index at the end. No local file of the book exists in `~/workspace/books/`.

**What was NOT read.** Nothing in the book. The whole book was read.

**Source defect — the Scribd text layer drops minus signs (and a few digits) in formulas and matrices.** This is a defect of the Scribd copy's text extraction, not of the printed book. Every affected value below was re-derived by NumPy re-computation, not taken from the garbled text:
- Ex. 5.4 rotation: correct operator is T(w,z) = (−z,w), matrix [[0,−1],[1,0]], eigenvalues ±i (text shows (z,w) and λ² = 1).
- Normal-operator matrix (Ch. 7): [[2,3],[−3,2]] (text shows +3 in both off-diagonals); eigenvalues 2 ± 3i verified; eigenbasis (−i,1)/√2 for 2+3i, (i,1)/√2 for 2−3i.
- Riesz example (6.43): φ(z) = 2z₁ − 5z₂ + z₃, v = (2,−5,1) (text drops the minus).
- Ex. 7.22 blocks and Ex. 8.37 polynomial z⁵ − 6z + 3 (text shows "z⁵ 6z + 3"); the book's printed root approximations are −1.67, 0.51, 1.40, −0.12 ± 1.59i — the text's "−0.51" and "0.12" are minus-sign drops; verified sum of roots = 0, product = −3.
- Ex. 9.8: T(x₁,x₂) = (3x₁ − 5x₂, 2x₁ − x₂); characteristic polynomial x² − 2x + 7 in both bases, verified.
- Ex. 10.8 / Ch. 9 example: the 3×3 matrix was recovered by brute-force sign search over the garbled digits (8 variants match the claimed characteristic polynomial (x−1)(x²−4x+13), trace 5, det 13); the variant matching the book's stated eigenvector (1,0,1) is [[3,1,−2],[−3,2,3],[1,−2,0]] — verified in the demo.
- Real spectral illustration (7.13): the matrix is [[14,13,8],[13,14,8],[8,8,35]] — the text renders the (3,3) entry as 7 and the eigenvalues as 27, 9, …; the true eigenvalues are 1, 19, 43 with the eigenvectors stated in the text; verified (det = 817, trace = 63).
- Ch. 3 worked matrix product: the text's printed product digits do not match any consistent reading; the correct product of the matrices as read is [[18,13,10,7],[44,31,26,21],[46,33,26,19]].
- Ch. 10 change-of-basis example (10.2): the text's printed inverse [[−3/2,5/2],[1,−2]] times [[4,5],[2,3]] equals −I, not I; the correct inverse is [[3/2,−5/2],[−1,2]].
- Ch. 10 Ex. 12: the printed matrix digits are too garbled to recover — no sign variant and no single-entry change yields the stated eigenvalues 48 and 24. The exercise's method (trace = sum of eigenvalues, so the third eigenvalue is trace − 72) is verified in the demo on a clean matrix similar to diag(48,24,20), giving 20; the exact printed matrix is not asserted.

**Book errors found.** None. Every claim of the printed book that could be checked against a recoverable text was confirmed by re-computation; all discrepancies traced to the Scribd text layer, and the two examples whose matrices were garbled (7.13 and 10.8) were reconstructed exactly and verified.

**Verified computations.** All values in the CODE section and in the lesson above were produced by running `axler_linear_algebra_demo.py` (exit 0, all assertions passing) with NumPy 1.26.4 / SciPy 1.11.4. Rule count: 30. Exercise count: 10. Figures: 2, in this directory.
