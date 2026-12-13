# MATH SCOUT 1 — Pure Mathematics on Scribd (Discovery Report)

- **Date:** 2026-12-02
- **Scout:** math/physics track, scout 1 (pure mathematics)
- **Scope:** algebra (abstract, linear), geometry (Euclidean, analytic, differential), calculus and analysis, number theory, topology, logic and set theory, combinatorics, discrete math
- **Target for this round:** ~25 books (track total: 100 across pure math, applied math, physics)
- **Rule obeyed:** DISCOVERY ONLY — no lesson files written. No archive.org reads used; every candidate below is a Scribd document. Where another source was involved, it is stated explicitly (none in this round).

## Method

1. `browser.search` with site-restricted queries (`site:scribd.com/document <title> <author>`), 25 title searches.
2. `browser.open` on candidate document pages, sequentially, with ~10–12 s pauses (one 45 s pause after a rate limit — see Notes).
3. Verdicts judged from fetched text:
   - **READABLE** — real instructional text with formulas present (open-verified where stated, otherwise search-verified from the document's own indexed text).
   - **READABLE (partial/companion)** — real text, but not the book itself (solutions, companion notes, preview, lecture notes).
   - **METADATA-ONLY** — title/metadata only; needs a check inside the signed-in Scribd reader.
   - **NOT FOUND** — no full-book document surfaced in general search; needs Scribd internal search by the parent (exact queries listed in Gaps).

## Counts

| Category | Count |
|---|---|
| Title searches run | 25 |
| Full books READABLE (text layer) | 29 |
| — of which open-verified | 4 |
| — of which search-verified | 25 |
| READABLE but partial / companion / solutions | 9 |
| Titles NOT FOUND as a full book (general search) | 18 |
| Titles not searched this round (left for later scouts) | 1 (Gleason — see Gaps) |

Note: 29 readable books > 25 searches because several searches surfaced additional full books by the same or related authors (e.g. the Stillwell search found three Stillwell books; the Axler search found Axler's measure-theory book).

## Ranked table — full books, READABLE

Rank is by teaching value for the Living Pen: clean text layer first, then how directly the math turns into running code (formulas as verified computations, proofs-by-computation).

| # | Title | Author | Scribd URL | Verdict | Approx. text lines | Teaching notes (what the Pen learns; code-able?) |
|---|---|---|---|---|---|---|
| 1 | Elementary Number Theory, 7th ed. | David M. Burton | https://www.scribd.com/document/551884841/Elementary-Number-Theory-7th-Edition | READABLE (open-verified) | 38,608 | Cleanest text layer of the round. Induction, divisibility, Euclidean algorithm, congruences, Fermat/Euler/Wilson, primitive roots, quadratic reciprocity, cryptography (RSA, knapsack), Fibonacci, continued fractions, Pell's equation, primality testing. **Highly code-able:** every algorithm is executable (gcd, phi, Legendre symbol, modular exponentiation, RSA, sieve). |
| 2 | Linear Algebra Done Right, 2nd ed. | Sheldon Axler | https://www.scribd.com/doc/315519191/Sheldon-Axler-Linear-Algebra-Done-Right-Second-Edition | READABLE (open-verified) | 19,141 | Clean text layer (minor OCR quirk: "Denition"). Vector spaces, linear maps, eigenvalues, inner-product spaces, spectral theorem, SVD, Jordan form — determinant-free proofs. **Highly code-able:** all of it maps to NumPy (bases, projections, Gram–Schmidt, eigendecomposition, SVD). |
| 3 | Calculus, 8th ed. | James Stewart | https://www.scribd.com/document/1061937401/Calculus-8th-Edition-by-James-Stewart-newest-edition-2026 | READABLE (open-verified) | 5,040 | Full single + multivariable calculus: limits, derivatives, integrals, series, Taylor, vector calculus, Green/Stokes/divergence, 2nd-order ODEs. **Highly code-able:** differentiation, numerical integration, series convergence tests, ODE solvers. Caveat: the page header is a spammy "eBook PDF download" wrapper — the book text itself is embedded below it. Some formulas garbled in the text layer. |
| 4 | Calculus on Manifolds | Michael Spivak | https://www.scribd.com/document/399256456/M-Spivak-Calculus-on-manifolds-pdf | READABLE (open-verified) | 10,736 | Multivariable calculus done rigorously: differentiation, integration, chains, differential forms, Stokes' theorem in full generality. **Code-able:** Jacobians, change of variables, line/surface integrals numerically, forms via sympy. Caveat: scanned text layer — formula OCR noise (e.g. `\|x\|` renders as `!x!`); the teaching reader must cross-check formulas against the page images. |
| 5 | Mathematical Analysis, 2nd ed. | Tom M. Apostol | https://www.scribd.com/doc/52289490/Apostol-Tom-M-Mathematical-Analysis | READABLE (search-verified) | ~2,500+ (snippet) | Rigorous analysis: real/complex number systems, point-set topology, limits, derivatives, Riemann–Stieltjes, Lebesgue integration (Riesz–Nagy approach), Fourier series, Cauchy/residue calculus. **Code-able:** series convergence, Riemann sums, Fourier coefficients, contour integrals. A second copy also exists: https://www.scribd.com/doc/306146145/Mathematical-Analysis-by-Apostol |
| 6 | Abstract Algebra: Theory and Applications | Thomas W. Judson | https://www.scribd.com/document/290766602/abstract-algebra-theory-and-practice | READABLE (search-verified) | ~1,500+ (snippet) | Open-source textbook (free licence). Groups, rings, fields, with Sage exercises. **Highly code-able:** group tables, cosets, homomorphisms, polynomial rings — all executable; the Sage exercises are already code. Other copies: 930592826, 356913516, 453050172. |
| 7 | Elements of Number Theory | John Stillwell | https://www.scribd.com/document/269429239/Stillwell-Elements-of-Number-Theory | READABLE (search-verified) | ~1,000+ (snippet) | Congruences, Fermat/Wilson/Lagrange, RSA, Gaussian integers, rings and ideals, algebraic number theory. **Highly code-able:** modular arithmetic, RSA, Gaussian-integer arithmetic. Pairs with Burton (#1). |
| 8 | Differential Geometry of Curves and Surfaces | Manfredo P. do Carmo | https://www.scribd.com/doc/264682818/Differential-Geometry-of-Curves-and-Surfaces-M-P-Do-Carmo | READABLE (search-verified) | ~1,500+ (snippet) | Curves (arc length, curvature, Frenet), regular surfaces, Gauss map, first/second fundamental forms, covariant derivative, Gauss–Bonnet. **Highly code-able:** parametrised curves/surfaces, curvature and torsion numerically, surface plotting. Caveat: scanned text layer with OCR noise. |
| 9 | Complex Analysis, 2nd ed. | Lars V. Ahlfors | https://www.scribd.com/document/424984337/Complex-Analysis-2nd-Ed-L-Alhfors | READABLE (search-verified) | ~800+ (snippet) | Rigorous complex analysis: analytic functions, power series, conformal mapping, Cauchy's theorem, residues, normal families. **Code-able:** complex arithmetic, power-series expansion, residue computations, conformal maps plotted. Caveat: scanned text layer, some OCR noise. |
| 10 | Algebra with Galois Theory (Courant Lecture Notes 15) | Emil Artin | https://www.scribd.com/document/467445440/Courant-Lecture-Notes-Emil-Artin-Algebra-with-Galois-Theory-American-Mathematical-Society-2007-pdf | READABLE (search-verified) | ~900+ (snippet) | Groups, rings and fields, polynomials and factorisation, field extensions, Galois theory, theory of equations. **Code-able:** finite fields, polynomial factorisation, Galois groups of small polynomials (sympy). |
| 11 | Calculus, Vol. II: Multi-Variable Calculus and Linear Algebra | Tom M. Apostol | https://www.scribd.com/doc/89288532/Apostol-T-M-Calculus-and-Linear-Algebra-Vol-2-Wiley-696S | READABLE (search-verified) | ~1,100+ (snippet) | Linear algebra (transformations, matrices, determinants, eigenvalues), multivariable differential/integral calculus, vector analysis, probability, numerical analysis. **Highly code-able.** Caveat: my direct open of this page hit a Scribd/browser 429 rate limit and was NOT retried — the parent should confirm it in the reader before assigning. |
| 12 | Measure, Integration & Real Analysis (preliminary ed., 2019) | Sheldon Axler | https://www.scribd.com/document/433405800/Mira | READABLE (search-verified) | ~600+ (snippet) | Measure theory, Lebesgue integration, L^p spaces, Hilbert spaces. **Code-able:** Lebesgue vs Riemann sums, measure computations, Fourier in Hilbert space. Pairs with Apostol #5. |
| 13 | Precalculus: Mathematics for Calculus, 7th ed. | Stewart, Redlin & Watson | https://www.scribd.com/document/1067373025/Precalculus-Mathematics-for-Calculus-7th-Edition-by-James-Stewart-Lothar-Redlin-Saleem-Watson-1305537163-9781305537163-Ebook-PDF-download | READABLE (search-verified) | ~700+ (snippet) | Functions, algebra review, trigonometry, exponentials/logs, conic sections — the foundation layer for the calculus books. **Code-able:** function graphing, trig identities, equation solving. |
| 14 | Roads to Infinity: The Mathematics of Truth and Proof | John Stillwell | https://www.scribd.com/document/372421791/Stilwell-Roads-to-Infinity-pdf | READABLE (search-verified) | ~1,200+ (snippet) | Diagonal argument, ordinals, computability, logic, arithmetic, unprovable sentences, axioms of infinity — Cantor and Gödel as one story. **Code-able:** diagonalisation, computable functions, Gödel numbering (toy models). Best logic/set-theory entry point in this round. |
| 15 | A Concise History of Mathematics for Philosophers | John Stillwell | https://www.scribd.com/document/527329200/Elements-in-the-Philosophy-of-Mathematics-John-Stillwell-A-Concise-History-of-Mathematics-for-Philosophers-2019-Cambridge-University-Press-Li | READABLE (search-verified) | ~900+ (snippet) | Irrationals, infinity, imaginary numbers, infinitesimals, continuous functions, non-Euclidean geometry, set-theory paradoxes, formal systems, incompleteness. **Thinking track:** the "why" behind the theorems; light on code, heavy on mathematical thinking patterns. |
| 16 | Algebraic Number Theory for Beginners | John Stillwell | https://www.scribd.com/document/810198645/Algebraic-Number-Theory-for-Beginners | READABLE (search-verified) | ~300+ (snippet) | Euclid to Noether: algebraic integers, ideals, class groups. **Code-able:** algebraic-integer arithmetic, ideal computations (toy cases). |
| 17 | Rings, Fields and Groups: An Introduction to Abstract Algebra | R. B. J. T. Allenby | https://www.scribd.com/document/636159168/Untitled | READABLE (search-verified) | ~1,300+ (snippet) | Gentle first abstract algebra: rings, fields, groups, historical development from al-Khwarizmi onward. **Code-able:** ring/field axioms checked by computation. Good warm-up before Judson (#6) / Artin (#10). |
| 18 | Lecture Notes on Elementary Topology and Geometry | I. M. Singer & J. A. Thorpe | https://www.scribd.com/document/726590871/Lecture-Notes-on-Elementary-Topology-and-Geometry-i-m-Singer-j-a-Thorpe-springer | READABLE (search-verified) | ~900+ (snippet) | Point-set topology, algebraic topology, differential geometry in one short book; starts with naive set theory. **Code-able:** topological constructions on finite sets, simplicial complexes (toy). Note: the copy is an Internet Archive digitisation re-hosted on Scribd. |
| 19 | From Fermat to Minkowski: Lectures on the Theory of Numbers and Its Historical Development | Winfried Scharlau & Hans Opolka | https://www.scribd.com/document/541206120/From-Fermat-to-Minkowski-Lectures-on-the-Theory-of-Numbers-and-Its-Historical-Development-by-Winfried-Scharlau-Hans-Opolka-Z-liborg | READABLE (search-verified) | ~1,000+ (snippet) | Number theory as history: Fermat, Euler, Lagrange, Gauss, Minkowski — theorems with their historical proofs. **Code-able:** the classical theorems (sums of squares, reciprocity) verified computationally. |
| 20 | Differential Geometry of Curves and Surfaces | Thomas Banchoff, Shiing-Shen Chern & William Pohl | https://www.scribd.com/document/405703833/chern-pdf | READABLE (search-verified) | ~1,400+ (snippet) | Euclidean geometry review, curves, fundamental forms, Gauss–Bonnet, global surface theory, moving frames. **Code-able:** same family as do Carmo (#8); a second voice on the same theorems. |
| 21 | Introduction to Lie Groups and Lie Algebras | Alexander Kirillov Jr. | https://www.scribd.com/document/480901006/kirillov-new-pdf | READABLE (search-verified) | ~600+ (snippet) | Lie groups, Lie algebras, representations, semisimple theory. **Code-able:** matrix Lie groups, exponential map, commutators (NumPy/sympy). |
| 22 | Lie Algebras | Shlomo Sternberg | https://www.scribd.com/document/25036009/Lie-Algebras | READABLE (search-verified) | ~700+ (snippet) | Campbell–Baker–Hausdorff, sl(2) and its representations, classical simple algebras, Steinberg's formula. **Code-able:** structure constants, representation matrices. Graduate level; assign after Kirillov (#21). |
| 23 | Introduction to Number Theory (Art of Problem Solving) | Mathew Crawford | https://www.scribd.com/document/1058060394/Introduction-to-Number-Theory-Art-of-Problem-Solving | READABLE (search-verified) | ~900+ (snippet) | Problem-solving number theory for strong students (grades 6–10 level, but deep): divisibility, mods, Diophantine equations, plenty of problems. **Highly code-able:** every problem is a small computation; best source of exercises in this round. |
| 24 | Elementary Number Theory | Peter Hackman | https://www.scribd.com/document/84075710/Book-Elementary-Theory-of-Numbers | READABLE (search-verified) | ~700+ (snippet) | Free/open book: primality and factorisation, congruences, arithmetic functions. **Code-able:** sieve, factorisation, phi/sigma/mu functions. |
| 25 | Projective Geometry | H. S. M. Coxeter | https://www.scribd.com/document/673914694/Projective-Geometry-Coxeter-H-S-M-Harold-Scott-Macdonald-1907-2003-1964-New-York-Blaisdell-Pub-Co-Anna-s-Archive | READABLE (search-verified) | ~1,300+ (snippet) | Ruler-only geometry: projectivities, triangles/quadrangles, duality, Desargues, Pappus, fundamental theorem. **Code-able:** projective transformations as matrices, cross-ratio computations. |
| 26 | Combinatorial Methods in Discrete Mathematics | Vladimir N. Sachkov | https://www.scribd.com/document/737326088/Encyclopedia-of-Mathematics-and-Its-Applications-55-Vladimir-N-Sachkov-Combinatorial-Methods-in-Discrete-Mathematics-Cambridge-University-Press | READABLE (search-verified) | ~1,200+ (snippet) | Combinatorial configurations, enumerative combinatorics, generating functions, asymptotic methods. **Highly code-able:** counting, recurrences, generating functions (sympy). Graduate level. |
| 27 | Beginning Mathematical Logic: A Study Guide (2024) | Peter Smith | https://www.scribd.com/document/905451007/LogicStudyGuide-2024 | READABLE (search-verified) | ~1,000+ (snippet) | A guide *about* logic textbooks: what to read, in what order, for first-order logic, set theory, proof theory, computability. **Teaching value:** meta-map for the whole logic track; use it to plan later logic scouts, not as a lesson source itself. |
| 28 | Group Theory (v3.13, 2013) | J. S. Milne | https://www.scribd.com/doc/252332861/GT | READABLE (search-verified) | ~1,500+ (snippet) | Free lecture notes: basic definitions, free groups, Sylow theorems, representations, Coxeter groups, Todd–Coxeter algorithm. **Highly code-able:** permutation groups, coset enumeration (Todd–Coxeter implemented in code). |
| 29 | Introduction to Group Theory (course notes) | J. S. Milne | https://www.scribd.com/document/162074906/Group-Theory | READABLE (search-verified) | ~600+ (snippet) | Shorter group-theory notes; Todd–Coxeter algorithm worked in detail. **Code-able:** coset enumeration. Companion to #28. |

"Approx. text lines" = lines returned by the fetch/search index for the document (open-verified counts are exact totals from `browser.open`; search-verified counts are lower bounds from the snippet shown, marked with ~).

## READABLE but partial / companion (not the book itself)

| Title | Author / note | Scribd URL | Verdict | Teaching notes |
|---|---|---|---|---|
| Introduction to Combinatorics (preview) | W. D. Wallis & J. C. George | https://www.scribd.com/document/811114770/preview-9781439894996-A37928744 | READABLE (preview only) | Front matter + Chapter 1 only in the preview. Counting, arrangements. Assign only if the reader shows the full book; otherwise use Sachkov (#26) for combinatorics. |
| Companion Notes for Baby Rudin | Evelyn M. Silvia | https://www.scribd.com/doc/62534068/AAA-Companion-Notes-Rudin | READABLE (companion) | A working excursion accompanying Rudin's Principles of Mathematical Analysis — fields, metric spaces, sequences/series, differentiation, function sequences. Useful as a study companion; the Rudin book itself was NOT found (see Gaps). |
| Munkres Topology: Selected Solutions | Takumi Murayama | https://www.scribd.com/doc/284185717/Munkres-Solucionario | READABLE (solutions) | Worked solutions to Munkres exercises (general + algebraic topology). Valuable as an answer key if Munkres is found; not a lesson source alone. |
| Munkres Topology Solutions, Part 1 | Math 205A, Fall 2008 (Stanford) | http://scribd.com/document/690721977/Munkres-Topology-Solutions-Part-1 | READABLE (solutions) | Set theory, metrics/topologies, connectedness, compactness solutions. Same note as above. |
| Solutions to Apostol Calculus, Vol. 1 | Ernest Yeung | https://www.scribd.com/document/233806519/Solutions-to-Apostol | READABLE (solutions) | Exercise solutions for Apostol Vol. 1 (set theory, field axioms). Pairs with Apostol Vol. 2 (#11). |
| Dummit & Foote, Chapter 2: Selected Solutions | Feynman Liang | https://www.scribd.com/document/213115158/Dummit-Foote-chapter-2-selected-solutions | READABLE (solutions) | Group-theory proofs (cyclic groups, subgroup lattices, D8). Not the Dummit & Foote book. |
| Calculus 1 Lecture Notes, Spring 2019 | Jacob Shapiro (Columbia) | https://www.scribd.com/document/579175706/Lecture-Notes | READABLE (lecture notes) | Naive set theory, von Neumann ordinals, calculus foundations. Short; good warm-up material. |
| Coxeter Groups and Cartan Matrices (lecture notes) | Gert Heckman | https://www.scribd.com/doc/312769546/CoxeterGroups-pdf | READABLE (lecture notes) | Finite reflection groups, Coxeter diagrams, hyperbolic reflection groups. **Code-able:** reflection matrices, root systems. |
| Complex Analysis (lecture notes) | (Janich-style course notes) | https://www.scribd.com/doc/246851196/Complex-Analysis | READABLE (lecture notes) | Complex numbers, analytic functions, path integrals, power series, Gamma function. Lighter companion to Ahlfors (#9). |

## Best 10 to assign first

In assignment order (foundation → depth; all highly code-able, cleanest text layers first):

1. **Burton, Elementary Number Theory** — cleanest text, every theorem computable; the ideal first lesson.
2. **Axler, Linear Algebra Done Right** — the Pen's linear-algebra core (NumPy-native).
3. **Stewart, Calculus (8th ed.)** — the full calculus spine.
4. **Spivak, Calculus on Manifolds** — rigour + Stokes; reader must check formulas against page images (OCR noise).
5. **Apostol, Mathematical Analysis** — rigorous analysis + Lebesgue; confirm in reader first (search-verified only).
6. **Judson, Abstract Algebra** — open-source, Sage exercises already code; groups/rings/fields.
7. **Stillwell, Elements of Number Theory** — number theory's second voice; RSA + Gaussian integers.
8. **do Carmo, Differential Geometry of Curves and Surfaces** — geometry you can plot; check formulas against images.
9. **Ahlfors, Complex Analysis** — residues and conformal maps, computable.
10. **Artin (Emil), Algebra with Galois Theory** — the capstone algebra lesson of this round.

## Gaps — titles NOT found on Scribd (general search)

"NOT FOUND" means: no full-book Scribd document surfaced via general web search. Per the task, these are NOT declared unreadable — the parent should run the exact queries below in Scribd's **internal** search (signed-in reader), where unindexed uploads may exist.

| Title | Author | Exact query for the parent (Scribd internal search) |
|---|---|---|
| Calculus (single-variable) | Michael Spivak | `Spivak Calculus` |
| Introduction to Linear Algebra | Gilbert Strang | `Strang Introduction to Linear Algebra` |
| Abstract Algebra | Dummit & Foote | `Dummit Foote Abstract Algebra` |
| Principles of Mathematical Analysis ("Baby Rudin") | Walter Rudin | `Rudin Principles of Mathematical Analysis` |
| Topology | James R. Munkres | `Munkres Topology` |
| An Introduction to the Theory of Numbers | G. H. Hardy & E. M. Wright | `Hardy Wright Introduction to the Theory of Numbers` |
| Visual Complex Analysis | Tristan Needham | `Needham Visual Complex Analysis` |
| Visual Differential Geometry and Forms | Tristan Needham | `Needham Visual Differential Geometry` |
| Mathematics and Its History | John Stillwell | `Stillwell Mathematics and Its History` |
| Naive Lie Theory | John Stillwell | `Stillwell Naive Lie Theory` |
| How to Solve It | George Pólya | `Polya How to Solve It` |
| A Mathematician's Lament | Paul Lockhart | `Lockhart Mathematician's Lament` |
| Naive Set Theory | Paul R. Halmos | `Halmos Naive Set Theory` |
| A Friendly Introduction to Number Theory | Joseph H. Silverman | `Silverman Friendly Introduction to Number Theory` |
| Discrete Mathematics and Its Applications | Kenneth H. Rosen | `Rosen Discrete Mathematics and Its Applications` |
| How to Prove It | Daniel J. Velleman | `Velleman How to Prove It` |
| Topics in Algebra | I. N. Herstein | `Herstein Topics in Algebra` |
| Introductory Combinatorics | Richard A. Brualdi | `Brualdi Introductory Combinatorics` |
| Introduction to Geometry | H. S. M. Coxeter | `Coxeter Introduction to Geometry` |

Notes on the gaps:
- **Halmos, Naive Set Theory:** doc 255844918 ("Undergraduate Text in Mathematics") looked like a hit but is only a *bibliography list* of Springer UTM books that *mentions* Halmos — it is NOT the book. Same for the "Naive Set Theory by Paul Halmos" result in the Axler search.
- **Strang:** no full book found; only syllabi and guides citing it. Strang's MIT OCW lectures are the usual fallback, but that is outside Scribd — not checked here.
- **Rudin:** only Silvia's Companion Notes (#31 above) found; the book itself did not surface.
- **Munkres:** only solutions documents found (two sets, listed above).
- **Needham:** only citations/recommendations found; the book's heavy use of hand-drawn figures means even a found copy is likely scanned images — flag for visual re-read if found.
- **Gleason** (Fundamentals of Abstract Analysis) was on the candidate list but **not searched this round** — left for a later scout.
- **Spivak Calculus (single-variable):** the search surfaced only *Calculus on Manifolds* and reading lists citing *Calculus*; the single-variable book did not surface.

## Text-layer vs scanned-image flag

- **Clean digital text layer (best for teaching):** Burton, Axler (LADR), Apostol Mathematical Analysis, Judson, Stillwell (all four), Allenby, Scharlau & Opolka, Kirillov, Sternberg, AoPS Crawford, Hackman, Milne notes, Coxeter Projective Geometry, Sachkov, Peter Smith guide.
- **Scanned text layer with formula OCR noise (reader must verify formulas against page images):** Spivak Calculus on Manifolds, do Carmo, Ahlfors, Stewart Calculus (partial garbling), Singer & Thorpe.
- **Spam-wrapper caveat:** the Stewart Calculus and Stewart Precalculus pages carry an "eBook PDF download — pay for instant download" header; the genuine book text is embedded below it. The teaching reader should ignore the wrapper.

## Notes / caveats

- One `browser.open` (Apostol Calculus Vol. 2, doc 89288532) failed with HTTP 429 (rate limit) after 3 attempts and was **not retried**, per instructions; its verdict rests on the search-index text (~1,100 lines of preface/contents shown). The parent should confirm it in the reader before assigning.
- After that 429, later opens used a 45 s pause and succeeded (Burton verified after the pause).
- Line counts from `browser.open` are exact totals of the fetched text; line counts from search snippets are lower bounds (the index shows only a window).
- No lesson files were written. No dua-reel or lyric-video work was touched.
- No archive.org reads were used or presented as Scribd reads in this round.

## تصحيحات المنسق (§437) — حكم "search-verified" ثبت خطؤه عند الفتح

- **Stewart Precalculus, 7th ed. (الصف 13) — BLOCKED #44:** doc 1067373025 فاسد: مقدمة حقيقية حتى L1107، ثم شظايا عشوائية من عشرات الكتب غير ذات صلة (L1108–5617) — نفس نمط فساد Stewart Calculus (doc 1061937401). السجل `math-physics/stewart-precalculus-BLOCKED.md`. كشّاف بديل W10-SC-STEWARTPRE2 يعمل.
- **تحذير مشدد على تحذير الترويسة (سطر 139):** ترويسة السبام («eBook PDF download — pay for instant download») لا تعني فقط "تجاهل الترويسة" — بل **ترتبط بالنسخ الفاسدة/المقطوعة** (ثبت في Stewart Calculus وStewart Precalculus وRoss)؛ أي مستند يحملها يحتاج فحص ذيل قبل أي حكم قابلية قراءة.
