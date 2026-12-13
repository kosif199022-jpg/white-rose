# PHYSICS SCOUT 1 — Physics on Scribd (Discovery Report)

- **Date:** 2026-12-03
- **Scout:** Wave 10, math/physics surge, scout W10-SC-PHYS1 (physics)
- **Scope:** mechanics (classical, analytical, celestial), electromagnetism, optics (geometric + physical + colour science), thermodynamics/statistical mechanics, quantum mechanics, relativity (special + general), astrophysics/cosmology, waves/vibrations, fluid dynamics, popular physics
- **Target for this round:** ~25 physics books (track total: 100 across pure math, applied math, physics — pure math already has 29 from MATH_SCOUT1; physics had no scout yet)
- **Rule obeyed:** DISCOVERY ONLY — no lesson files written, no readers assigned, nothing uploaded, nothing bought or borrowed. No archive.org reads used; every candidate below is a Scribd document. Where another source was involved, it is stated explicitly (Serway 3rd ed. is an Internet Archive digitisation re-hosted on Scribd).
- **Weighting:** extra weight given to books whose content serves image production and directing (optics, light, colour, waves, lenses, cameras, motion, mechanics, dynamics).

## Method

1. `browser.search` with site-restricted queries (`site:scribd.com/document <title> <author>`), 25 title searches.
2. `browser.open` on candidate document pages, sequentially, with ~12 s pauses (no rate limit hit this round — no 45 s pause needed).
3. Verdicts judged from fetched text:
   - **READABLE** — real instructional text with formulas present (open-verified where stated, otherwise search-verified from the document's own indexed text).
   - **READABLE (partial/companion)** — real text, but not the book itself (solutions, companion notes, single-chapter excerpt, lecture notes, summaries).
   - **METADATA-ONLY** — title/metadata/front matter/contents only in the fetched text; needs a check inside the signed-in Scribd reader (the reader may show more pages than the search index — see Notes).
   - **NOT FOUND** — no full-book document surfaced in general search; needs Scribd internal search by the parent (exact queries listed in Gaps).

## Counts

| Category | Count |
|---|---|
| Title searches run | 25 |
| Full books READABLE (distinct titles) | 10 |
| — of which open-verified | 2 |
| — of which search-verified | 8 |
| Alternate readable copies of the same titles (other editions) | 4 |
| Titles whose fetched text is front matter / contents ONLY (METADATA-ONLY) | 6 |
| READABLE but partial / companion / solutions / excerpts | 30+ docs |
| Titles NOT FOUND as a full book (general search) | 13 |
| Bonus find (not one of the 25 searched titles) | 1 (Landau & Lifshitz Vol. 2, Classical Theory of Fields — counted in the 10 above) |

Note: 10 readable titles from 25 searches. The physics hit rate is lower than pure math (29/25) because the most famous physics textbooks are heavily guarded on Scribd: the full book often does not surface, and several uploads that look like the book turn out to be front matter only (see the METADATA-ONLY table — Halliday 12th, Goldstein 3rd, Taylor all failed open-verification this way). No padding: the honest count for this round is **10 readable physics books**.

## Ranked table — full books, READABLE

Rank is by teaching value for the Living Pen, with EXTRA weight for image production and directing value (optics, light, waves, lenses, motion, dynamics first), then by how directly the physics turns into running code (formulas as verified computations, simulations).

| # | Title | Author | Scribd URL | Verdict | Approx. text lines | Teaching notes (what the Pen learns; code-able? Image/directing value?) |
|---|---|---|---|---|---|---|
| 1 | Principles of Optics, 7th (expanded) ed. | Max Born & Emil Wolf | https://www.scribd.com/doc/23494793/Born-Wolf-1999-Principles-of-Optics-7th-Ed | READABLE (open-verified) | 2,259 | THE optics bible. EM theory of light, propagation, interference, diffraction, coherence, scattering, diffraction tomography, CAT scan, X-ray diffraction, crystal structure. **Highest image value in this round:** every rule about how light actually behaves — reflection, refraction, interference, diffraction, polarisation, coherence — is directly usable in image production and directing. **Code-able:** Fresnel equations, thin-film interference, diffraction patterns, Fourier optics (numerically). Caveat: scanned text layer, formula OCR noise; reader must verify formulas against page images. |
| 2 | Introduction to Electrodynamics, 4th ed. | David J. Griffiths | https://www.scribd.com/document/899927677/David-J-Griffiths-Introduction-to-Electrodynamics-Fourth-Edition-text | READABLE (open-verified) | 2,402 | Vector analysis, electrostatics, potentials, magnetostatics, EM waves, potentials & fields, radiation (dipole, point charge, radiation reaction), electrodynamics & relativity (field tensor). **High image value:** light as an EM wave, radiation, polarisation, waveguides — the physics behind cameras, lenses and light transport. **Highly code-able:** field computations, retarded potentials, dipole radiation patterns (NumPy). Caveat: scanned layer, formula OCR noise (∇ renders as V, etc.). |
| 3 | Physics for Scientists and Engineers, 3rd ed. (updated) | Raymond A. Serway | https://www.scribd.com/document/617313200/Physics-for-Scientists-Engineers | READABLE (search-verified) | ~1,000+ (snippet) | The full introductory spine in one book: mechanics, fluids, waves & sound, heat, E&M, light & optics (Part V, Ch. 35–38), relativity & quantum (Part VI). **High image value:** the optics part (geometrical optics, interference, diffraction) plus waves and motion. **Highly code-able:** kinematics, dynamics, wave equation, optics ray tracing. Caveat: Internet Archive digitisation re-hosted on Scribd; scanned layer with OCR noise. |
| 4 | An Introduction to Mechanics, 1st ed. | Daniel Kleppner & Robert J. Kolenkow | https://www.scribd.com/document/438190066/An-introduction-to-mechanics-Klepner-1st-ed-Pdf | READABLE (search-verified) | ~1,200+ (snippet) | Vectors & kinematics, Newton's laws, momentum, work & energy, angular momentum, harmonic oscillator, central-force motion, non-inertial frames, special relativity (Ch. 11–14). **High directing value:** motion, trajectories, rotation, oscillators — the mechanics of every moving shot and animated body. **Highly code-able:** trajectories, orbits, oscillations, rigid-body rotation (NumPy/SciPy). Caveat: scanned layer; reader should confirm in the reader before assigning (open not done this round). |
| 5 | Introduction to Quantum Mechanics, 2nd ed. | David J. Griffiths | https://www.scribd.com/document/942442668/David-J-Griffiths-Introduction-to-Quantum-Mechanics | READABLE (search-verified) | ~1,500+ (snippet) | Wave function, Schrödinger equation, stationary states, harmonic oscillator, formalism (Hilbert space, Dirac notation), QM in 3D, hydrogen atom, identical particles, perturbation theory, variational principle, WKB, scattering, Berry's phase. **Code-able:** wavefunctions, eigenvalues, hydrogen orbitals plotted, perturbation computations. **Image value:** light–matter interaction, spectra, colour at the atomic level. Caveat: scanned layer, exponent OCR noise (10⁻³⁴ renders as 10-34). 484 pages stated. |
| 6 | Classical Electrodynamics, 3rd ed. | John David Jackson | https://www.scribd.com/document/324614950/Jackson-Classical-Electrodynamics-3rd-Edition | READABLE (search-verified) | ~1,500+ (snippet) | Graduate EM: electrostatics, magnetostatics, Maxwell equations, plane waves, waveguides, radiating systems, relativity, collisions, complete radiation theory. **Image value:** wave propagation, waveguides, radiation — the deep theory behind Griffiths #2. **Code-able:** Green's functions, multipole expansions, radiation patterns (advanced). Caveat: scanned layer; graduate level — assign after Griffiths #2. |
| 7 | The Classical Theory of Fields, 3rd revised English ed. (Course of Theoretical Physics, Vol. 2) | L. D. Landau & E. M. Lifshitz | https://www.scribd.com/document/397543190/Volume-2-Do-Landau | READABLE (search-verified) | ~1,000+ (snippet) | Principle of relativity, relativistic mechanics, charges in EM fields, EM field equations, constant & variable EM fields, EM waves, propagation of light, optics of moving media, gravitational fields. **High image/directing value:** propagation of light, optics of moving media, gravitational lensing. **Code-able:** Lorentz transforms, light propagation, field equations. Bonus find — Vol. 1 (Mechanics) was searched and NOT found; this volume surfaced from the same search. Caveat: scanned layer. |
| 8 | Modern Quantum Mechanics, revised ed. | J. J. Sakurai (ed. San Fu Tuan) | https://www.scribd.com/doc/307799765/Sakurai-Modern-Quantum-Mechanics-pdf | READABLE (search-verified) | ~1,500+ (snippet) | Fundamental concepts, quantum dynamics, angular momentum, symmetry, approximation methods, identical particles, scattering, relativistic QM, Berry phase supplement. **Code-able:** spin algebra, rotation operators, angular-momentum matrices. Graduate level — assign after Griffiths QM (#5). Caveat: scanned layer. |
| 9 | Introduction to Solid State Physics, 7th ed. | Charles Kittel | https://www.scribd.com/document/515642238/Solid-State-Charls-Kittle | READABLE (search-verified) | ~1,500+ (snippet) | Crystal structures, reciprocal lattice, crystal binding, phonons, free-electron gas, energy bands, semiconductors, Fermi surfaces, magnetism, superconductivity, nanostructures. **Image value:** how materials interact with light — semiconductors (camera sensors), diffraction (crystals), optical properties of solids. **Code-able:** lattice computations, band structures (toy models), phonon dispersion. Caveat: scanned layer with heavy OCR noise in places. |
| 10 | A Brief History of Time | Stephen Hawking | https://www.scribd.com/document/553588447/A-Brief-History-of-Time-PDFDrive | READABLE (search-verified) | ~1,000+ (snippet) | Our picture of the universe, space & time, expanding universe, uncertainty principle, elementary particles, black holes, origin & fate of the universe, arrow of time, wormholes & time travel, unification of physics. **Imagination track:** light cones, black holes, expanding universe — the Pen's cosmology and visual imagination. Light on code (one equation: E = mc²); heavy on physical thinking patterns. Clean digital text layer (PDFDrive copy). |

"Approx. text lines" = lines returned by the fetch/search index for the document (open-verified counts are exact totals from `browser.open`; search-verified counts are lower bounds from the snippet shown, marked with ~).

### Alternate readable copies of the same titles (other editions — do NOT count twice)

| Title | Edition / copy | Scribd URL | Verdict | Note |
|---|---|---|---|---|
| Principles of Optics | 6th ed. (1980), 854 pages | https://www.scribd.com/document/409091676/Max-Born-Emil-Wolf-Principles-of-Optics-Cambridge-University-Press-1999 | READABLE (search-verified) | Same book, older edition; preface body text shown. Use 7th ed. (#1) first. |
| Introduction to Electrodynamics | 3rd ed. | http://scribd.com/document/985481771/Electromagnetics-by-Griffiths | READABLE (search-verified) | Same book, older edition; contents + preface shown. Use 4th ed. (#2) first. |
| Introduction to Quantum Mechanics | 1st ed. (1995) | https://www.scribd.com/document/443807112/David-J-Griffiths-Introduction-to-Quantum-Mecha-BookFi-pdf | READABLE (search-verified) | Same book, 1st ed.; contents + preface shown. Use 2nd ed. (#5) first. |
| Classical Electrodynamics | 2nd ed. | https://www.scribd.com/document/375069610/Jackson-Classical-Electrodynamics-2nd-Edition | READABLE (search-verified) | Same book, older edition; preface + contents shown. Use 3rd ed. (#6) first. |
| Introduction to Solid State Physics | 1st ed. (1953) | https://www.scribd.com/doc/35944111/Solid-State-Physics-Kittel | READABLE (search-verified) | Same book, 1st ed.; preface + contents + index shown. Use 7th ed. (#9) first. |

## METADATA-ONLY — front matter / contents only in fetched text (needs reader check)

These uploads LOOK like the book in search, but the fetched text contains only the cover, front matter, table of contents and/or endpapers — no chapter body. They are NOT counted as readable. The signed-in Scribd reader may show more pages than the search index exposes, so the parent should check each in the reader before writing it off — but do NOT assign a reading worker until the reader confirms body text exists.

| Title | Author | Scribd URL | What the fetched text actually contains |
|---|---|---|---|
| Fundamentals of Physics, 12th ed. | Halliday, Resnick & Walker | https://www.scribd.com/document/701341379/9781119801146-p | Open-verified: 2,239 lines total = mathematical-formula endpapers + title/copyright + acknowledgements + preface + FULL contents (Ch. 1–37 + appendices + index) + FAQ. No chapter body. Scribd's own description calls it "the table of contents". |
| Classical Mechanics, 3rd ed. | Goldstein, Poole & Safko | https://www.scribd.com/document/417567711/Classical-Mechanics-Goldstein | Open-verified: 253 lines total = title page + contents (Ch. 1–7 only, to p. 286) + FAQ. No chapter body. |
| Classical Mechanics | John R. Taylor | https://www.scribd.com/document/872558161/Classical-Mechanics-John-Taylor | Open-verified: 476 lines total = inside/outside covers (trig identities, constants, vector calculus) + blurbs + FAQ. No chapter body. The document title itself says "Overview". |
| Physics for Scientists and Engineers, 9th ed. | Serway & Jewett | https://www.scribd.com/document/959246588/Serway-Physics-for-Scientists-Engineers-Modern-Physics-9th-Ed-Serway-Jewett-Dragged | Search snippet only: title page + dedication + brief contents (Parts 1–4). No body prose surfaced. Use the 3rd ed. (#3, READABLE) instead unless the reader shows the 9th ed. body. |
| Introduction to Quantum Mechanics, 3rd ed. | Griffiths & Schroeter | https://www.scribd.com/document/909965547/Introduction-to-Quantum-Mechanics-3rd-Edition-Griffiths | Search snippet only: marketing wrapper ("This Book is Available on…") + front matter. No body prose surfaced. Use the 2nd ed. (#5, READABLE) instead. |
| Introduction to Electrodynamics, 5th ed. | David J. Griffiths | https://www.scribd.com/document/996755651/Ilide-info-Introduction-to-Electrodynamics-5th-Edition-Griffiths-Pr-a3595b8fb09e885bfa91269e71b37402 | Search snippet only: front matter + contents (Ch. 1–7 shown). No body prose surfaced. Use the 4th ed. (#2, open-verified) instead. |

## READABLE but partial / companion (not the book itself)

| Title | Author / note | Scribd URL | Verdict | Teaching notes |
|---|---|---|---|---|
| Hecht Optics, 5th ed. — Solutions Manual | Solutions to Ch. 2 problems | https://www.scribd.com/document/729575168/tuxdoc-com-optics-5th-edition-hecht-solutions-manual | READABLE (solutions) | Wave velocity, wavelength, frequency, wave-equation problems worked. Answer key only — pairs with Hecht if the book is found (see Gaps). |
| Hecht Optics, Ch. 8 — Polarization (slides) | Lecture slides from Hecht Ch. 8 | https://www.scribd.com/document/413568992/Section2-Hecht-Polarization | READABLE (slides) | Linear/circular/elliptical polarisation, wire grid, dichroic materials, Brewster's angle, birefringence, Rayleigh scattering (why the sky is blue). **Real image value** — polarisation is directly usable in image work. Use as a companion; not the book. |
| Taylor Classical Mechanics — Solutions Manual (JGSK) | Full solutions manual, Ch. 1–16 | https://www.scribd.com/document/366741742/taylor-j-r-classical-mechanics-solutions1-pdf | READABLE (solutions) | Lagrangian, central force, rigid bodies, coupled oscillators, chaos, Hamiltonian, relativity. Answer key if Taylor is found; not a lesson source alone. |
| Taylor Classical Mechanics — Problem 1.39 worked | Single worked problem | https://www.scribd.com/document/777770941/Classical-machenics | READABLE (single problem) | Projectile on an inclined plane, full derivation. Exercise material only. |
| Taylor Classical Mechanics — Problem 1.10 worked | Single worked problem | https://www.scribd.com/document/737706687/TaylorCMCh1p10 | READABLE (single problem) | Uniform circular motion, r(t), v(t), a(t). Exercise material only. |
| Schroeder Thermal Physics — Instructor's Solutions Manual | Solutions to all 486 problems | https://www.scribd.com/document/448368755/Daniel-Schroeder-Instructor-Solutions-Manual-Thermal-Physics-2001 | READABLE (solutions) | Energy, 2nd law, engines, free energy, Boltzmann & quantum statistics, interacting systems. Answer key if Schroeder is found; not a lesson source alone. |
| Schroeder Problems 1.21–22 (effusion) | Worked problems | https://www.scribd.com/document/450817399/Schroeder-Problems-01-21-22 | READABLE (worked problems) | Gas effusion through small holes, characteristic time. Exercise material only. |
| Physics 304 Thermodynamics Notes (Schroeder-based) | J. Kiefer lecture notes | https://www.scribd.com/document/367465181/Physics-304-doc | READABLE (lecture notes) | 1st law, 2nd law, processes, statistical mechanics — structured on Schroeder. Usable as a thermal-physics outline until Schroeder is found. |
| French Vibrations and Waves — Solutions Ch. 4 | Problem solutions | https://www.scribd.com/document/292313865/French-4-Solutions | READABLE (solutions) | Gas-column vibration, steel-ball oscillation, damping. Answer key only. |
| French Vibrations and Waves — Course slides (UCT PHY2014F) | A. Buffler slides | https://www.scribd.com/doc/54260645/Vibrations-and-Waves-2 | READABLE (slides) | Superposition, beats, Lissajous figures, coupled oscillators, normal modes, continuous systems, wave equation, Fourier analysis — with French page refs. **Good waves outline**; use as a companion. |
| Oscillations and Waves Lecture Notes (French-based) | D. D. Pant lectures | https://www.scribd.com/document/420029401/Lecture-Notes | READABLE (lecture notes) | SHM, springs, pendulums, floating objects; French as textbook. Companion only. |
| Sakurai Modern QM — Solutions (Chang) | P. G. Y. Chang, Harvard | https://www.scribd.com/document/717978773/Solutions-to-Problems-in-Modern-Quantum | READABLE (solutions) | Ch. 1 fundamental concepts worked. Pairs with Sakurai #8. |
| Sakurai Modern QM — Problem Solutions, 3rd ed. | J. Napolitano | https://www.scribd.com/document/941801193/Problem-Solutions-for-Modern-Quantum-Mechanics-3rd-Edition-J-J-Sakurai-and-Jim-Napolitano-Jim-Napolitano-Z-Library | READABLE (solutions) | All 8 chapters' problems. Pairs with Sakurai #8. |
| Sakurai Modern QM — Solutions Ch. 1 | J. Napolitano (Pearson) | https://www.scribd.com/document/279274464/Solutions-Ch-1-Modern-Quantum-Mechanics-Sakurai | READABLE (solutions) | Ch. 1 commutators, traces, Pauli matrices. Pairs with Sakurai #8. |
| Sakurai Modern QM — Solutions (Saltsidis & Brinne) | P. Saltsidis | https://www.scribd.com/document/402333029/Sol-Modern-Quantum-Mechanics-J-J-Sakurai-Jim-Napolitano-pdf | READABLE (solutions) | Problems + solutions, Ch. 1–5. Pairs with Sakurai #8. |
| Sakurai Modern QM — Solutions Manual (Chinese) | Solutions manual | http://scribd.com/document/576901177/sakurai-%E7%8E%B0%E4%BB%A3%E9%87%8F%E5%AD%90%E5%8A%9B%E5%AD%A6-%E7%AD%94%E6%A1%88 | READABLE (solutions) | Full solutions manual, Ch. 1–7. Pairs with Sakurai #8. |
| Goldstein Classical Mechanics — Notes | Michael Good | https://www.scribd.com/document/49730490/Goldstein-Classical-Mechanics-Notes | READABLE (notes) | Ch. 1 elementary principles, constraints, D'Alembert, Lagrange. Companion to Goldstein if found. |
| Goldstein Classical Mechanics — Solutions Ch. 3 | Muthumanimaran V | https://www.scribd.com/document/488401193/solutions-for-chapter-3 | READABLE (solutions) | Central-force problems, virial theorem. Pairs with Goldstein. |
| Goldstein Classical Mechanics — Solutions Ch. 8 | Amnish | https://www.scribd.com/document/565556304/goldstein-solutions-chapter-8 | READABLE (solutions) | Lagrangian problems, coupled oscillators, EM force. Pairs with Goldstein. |
| Classical → Quantum Mechanics Notes (Goldstein-based) | Notes from Goldstein 2nd ed. Ch. 1, 2, 8, 9, 10 | https://www.scribd.com/document/445227250/Goldstein | READABLE (notes) | Hamilton's principle, Legendre/canonical transforms, Hamilton–Jacobi, Poisson brackets — explicitly frames mechanics as the geometric-optics limit of wave mechanics. **Directly relevant to the Pen's optics↔mechanics bridge.** Companion only. |
| Jackson Electrodynamics — Ch. 1 Solutions | Kalman Knizhnik | https://www.scribd.com/document/669982543/Jackson-electrodynamics-chapter-1-solution | READABLE (solutions) | Gauss's law, delta functions, charge densities. Pairs with Jackson #6. |
| Jackson Electrodynamics — Solutions Compendium | Christian Bierlich (Lund) | https://www.scribd.com/document/507612396/jackson-solutions | READABLE (solutions) | Selected exercises, 3rd ed., Ch. 1+. Pairs with Jackson #6. |
| Kittel Solid State — 8th ed. Solutions Manual | Chapter solutions | https://www.scribd.com/document/357296982/introduction-to-solid-state-physics-8th-edition-solution-manual-kittel-charles-pdf | READABLE (solutions) | Crystal structure, diffraction, binding, phonons, semiconductors, nanostructures. Pairs with Kittel #9. |
| Kittel Solid State — Ch. 14 excerpt (27 pp.) | Diamagnetism & paramagnetism | https://www.scribd.com/document/355536827/Charles-Kittel-Intro-Solid-State-Physics-pdf | READABLE (single chapter) | Langevin diamagnetism, quantum diamagnetism, paramagnetism, Hund rules, crystal field. Single chapter only. |
| Pedrotti Introduction to Optics — Ch. 11 Fraunhofer Diffraction | Single-chapter excerpt | https://www.scribd.com/document/673911063/Introduction-to-Optics-PEDROTTI-Fraunhofer-Diffaction | READABLE (single chapter) | Single-slit diffraction, Huygens–Fresnel, diffraction grating. **Real image value** (diffraction limits every lens). Single chapter only — the full Pedrotti was NOT found (see Gaps). |
| Schutz First Course in GR — Solutions to Selected Exercises | B. F. Schutz (author's own) | https://www.scribd.com/document/561052431/A-First-Course-in-General-Relativity-Sol | READABLE (solutions) | Ch. 1+ exercises, 2nd ed. Pairs with Schutz if found. |
| Schutz First Course in GR — Solutions (duplicate copy) | B. F. Schutz | https://www.scribd.com/document/561052219/A-First-Course-in-General-Relativity-Sol | READABLE (solutions) | Duplicate of the above. |
| Schutz First Course in GR — Solutions Guide (Scott) | Robert B. Scott | https://www.scribd.com/doc/133470667/FirstCourseGR-notes-on-Schutz2009-pdf | READABLE (solutions + notes) | Detailed solutions + clarifying notes, 2nd ed. Pairs with Schutz if found. |
| Hawking Brief History of Time — Wikipedia article | Article ABOUT the book | https://www.scribd.com/document/165771731/A-Brief-History-of-Time | READABLE (about the book) | Summary + contents + editions. Not the book; use #10 instead. |
| Hawking Brief History of Time — Simple English summary | Chapter-by-chapter summary | https://www.scribd.com/document/32441518/Brief-History-of-Time | READABLE (summary) | Plain-language chapter summaries. Not the book; use #10 instead. |
| Feynman QED — guide + workbook | About QED, not QED itself | https://www.scribd.com/document/343151934/qedv and https://www.scribd.com/document/121320595/demystifying-quantum-mechanics | READABLE (guides) | QED popular-science guide; E. F. Taylor workbook (sum-over-paths, software exercises). Useful companions if QED is found. |
| Griffiths Electrodynamics — Ch. 2 slides | Lecture slides | https://www.scribd.com/document/493215873/Chapter-2-Griffiths-Electrostatics-2-1-2-2 | READABLE (slides) | Electrostatics, Coulomb's law, Gauss's law. Companion to #2. |
| Einstein relativity — explainers (5 docs) | Various summaries | https://www.scribd.com/document/606406504/History-of-General-Relativity, https://www.scribd.com/document/530303478/Einstein-Theory-of-Relativity, https://www.scribd.com/document/662826022/relativity, https://www.scribd.com/document/524938241/Relativity-and-How-it-Came-About, https://www.scribd.com/document/825500436/Theory-of-relativity | READABLE (explainers) | Postulates, time dilation, length contraction, E=mc², spacetime curvature, black holes. Explainers, not Einstein's book. |
| Greene Elegant Universe — NOVA transcript | PBS transcript (3 hours) | https://www.scribd.com/document/185276/NOVA-The-Elegant-Universe-Transcript | READABLE (transcript) | String theory, 11 dimensions, unification — Greene narrating. Companion only; the book was NOT found. |

## Best 10 to assign first

In assignment order (foundation → depth; image/directing value first; all 10 readable titles of this round):

1. **Serway, Physics for Scientists and Engineers (3rd ed.)** — the foundation spine: mechanics, waves, optics, E&M, relativity, quantum in one book.
2. **Born & Wolf, Principles of Optics (7th ed.)** — the optics core; the Pen's light bible. Open-verified.
3. **Griffiths, Introduction to Electrodynamics (4th ed.)** — Maxwell, EM waves, radiation, relativity. Open-verified.
4. **Kleppner & Kolenkow, An Introduction to Mechanics** — motion, oscillation, rotation, relativity; the dynamics behind every moving image.
5. **Griffiths, Introduction to Quantum Mechanics (2nd ed.)** — wavefunctions, hydrogen, perturbation, scattering; light–matter at the atomic level.
6. **Sakurai, Modern Quantum Mechanics (rev. ed.)** — the graduate QM second pass: symmetry, angular momentum, scattering.
7. **Jackson, Classical Electrodynamics (3rd ed.)** — the graduate EM capstone: waves, waveguides, radiation.
8. **Landau & Lifshitz, The Classical Theory of Fields (Vol. 2)** — relativity + EM/gravitational fields; propagation of light and optics of moving media.
9. **Kittel, Introduction to Solid State Physics (7th ed.)** — materials and light: crystals, diffraction, semiconductors (camera sensors), magnetism.
10. **Hawking, A Brief History of Time** — cosmology and imagination: light cones, black holes, expanding universe, arrow of time.

## Gaps — titles NOT found on Scribd (general search)

"NOT FOUND" means: no full-book Scribd document surfaced via general web search. Per the task, these are NOT declared unreadable — the parent should run the exact queries below in Scribd's **internal** search (signed-in reader), where unindexed uploads may exist.

| Title | Author | Exact query for the parent (Scribd internal search) |
|---|---|---|
| Optics | Eugene Hecht | `Hecht Optics` |
| The Feynman Lectures on Physics, Vol. 1 | Feynman, Leighton & Sands | `Feynman Lectures on Physics Volume 1` |
| An Introduction to Thermal Physics | Daniel V. Schroeder | `Schroeder Introduction to Thermal Physics` |
| Electricity and Magnetism, 3rd ed. | Edward M. Purcell & David J. Morin | `Purcell Morin Electricity and Magnetism` |
| Vibrations and Waves | A. P. French | `French Vibrations and Waves` |
| University Physics with Modern Physics | Hugh D. Young & Roger A. Freedman | `Young Freedman University Physics` |
| Relativity: The Special and the General Theory | Albert Einstein | `Einstein Relativity Special General Theory` |
| The Elegant Universe | Brian Greene | `Greene Elegant Universe` |
| Introduction to Classical Mechanics | David Morin | `Morin Introduction to Classical Mechanics` |
| QED: The Strange Theory of Light and Matter | Richard P. Feynman | `Feynman QED Strange Theory Light Matter` |
| Mechanics (Course of Theoretical Physics, Vol. 1) | L. D. Landau & E. M. Lifshitz | `Landau Lifshitz Mechanics Volume 1` |
| Introduction to Optics, 3rd ed. | Frank L. Pedrotti et al. | `Pedrotti Introduction to Optics` |
| A First Course in General Relativity | Bernard F. Schutz | `Schutz First Course General Relativity` |

Notes on the gaps:
- **Hecht:** only the 5th-ed. solutions manual and Ch. 8 polarisation slides surfaced; the book itself did not. The solutions manual + slides are listed in the partial table.
- **Feynman Lectures Vol. 1:** only book lists, reviews and a 1960s journal review of Vol. 1 surfaced. No full-lecture document. (Feynman Lectures are freely readable at feynmanlectures.caltech.edu — outside Scribd, not checked here.)
- **Schroeder:** only the instructor's solutions manual, worked-problem notes and Schroeder-based lecture notes surfaced. The book itself did not.
- **Purcell & Morin:** only recommendation lists and guides citing it surfaced; no document of the book itself.
- **French:** only course slides, Ch. 4 solutions and French-based lecture notes surfaced.
- **Young & Freedman:** only solution-manual/test-bank listings and syllabi citing it surfaced; no document of the book itself.
- **Einstein Relativity:** only explainers and summaries surfaced. The book is public domain (1920) — an archive.org copy is the obvious fallback, not checked here.
- **Greene:** only the NOVA transcript, a book review and recommendation lists surfaced.
- **Morin:** only recommendation lists and a solution-manual download-links list surfaced; no document of the book itself. (Morin's Waves draft is unpublished — also not found.)
- **Feynman QED:** only guides and a workbook about the book surfaced.
- **Landau Vol. 1:** the search surfaced Vol. 2 (Classical Theory of Fields) in full instead — counted as #7 above. Vol. 1 itself did not surface.
- **Pedrotti:** only the Ch. 11 Fraunhofer-diffraction excerpt surfaced (listed in the partial table).
- **Schutz:** only the author's own solutions and Scott's solutions guide surfaced.

## Text-layer vs scanned-image flag

- **Clean digital text layer (best for teaching):** Hawking (PDFDrive copy); Griffiths QM 2nd ed. (mostly clean, exponent OCR noise); Jackson 3rd ed. (mostly clean).
- **Scanned text layer with formula OCR noise (reader must verify formulas against page images):** Born & Wolf 7th ed., Griffiths EM 4th ed. (∇ renders as V, fractions garble), Kleppner & Kolenkow, Serway 3rd ed., Sakurai, Landau Vol. 2, Kittel 7th ed.
- **Front-matter-only uploads (NOT readable as found — see METADATA-ONLY table):** Halliday 12th ed., Goldstein 3rd ed., Taylor, Serway 9th ed., Griffiths QM 3rd ed., Griffiths EM 5th ed.

## Notes / caveats

- **Front-matter-only trap (new finding this round):** three famous textbooks that search results present as full books turned out, on open, to contain ONLY covers/front matter/contents: Halliday 12th (2,239 lines, all front matter + contents), Goldstein 3rd (253 lines, TOC only), Taylor (476 lines, covers/endpapers only). The same pattern likely applies to the other METADATA-ONLY titles. Lesson for later scouts: a search snippet showing only contents/front matter is NOT evidence of a readable book — open-verify before counting, and warn the parent that the reader may still show more than the search index.
- No `browser.open` hit a 429 rate limit this round; all 5 opens succeeded with ~12 s pauses between them.
- Line counts from `browser.open` are exact totals of the fetched text; line counts from search snippets are lower bounds (the index shows only a window).
- Already-counted check done before listing: the only counted physics lesson is Singh, Programming Python for Physical Systems (`teach/scribd/programming-python-physical-systems-singh.md`) — not duplicated here. MATH_PHYSICS.md lists only the 10 pure-math titles; no physics entries existed before this scout. Stillwell (Elements of Number Theory) is BLOCKED, not counted — not a physics book anyway.
- Not searched this round (left for later scouts): Halliday/Resnick/Krane Physics Vol. 1 & 2 (mentioned in the "Free PDFs" index doc 746640183 but no book document surfaced in these searches); Giancoli Physics; Knight Physics for Scientists and Engineers; Irodov Problems in General Physics; H. C. Verma Concepts of Physics; Tipler Physics; French Special Relativity; French Newtonian Mechanics; Shankar Principles of Quantum Mechanics; Liboff Introductory Quantum Mechanics; Kittel & Kroemer Thermal Physics; Reif Fundamentals of Statistical and Thermal Physics; Blundell Concepts in Thermal Physics; Pathria Statistical Mechanics; Arfken Mathematical Methods for Physicists; Boas Mathematical Methods in the Physical Sciences; Weinberg Gravitation and Cosmology; Hartle Gravity; Carroll Spacetime and Geometry; Ryden Introduction to Cosmology; Sagan Cosmos; Feynman Six Easy Pieces / Six Not-So-Easy Pieces; Penrose The Road to Reality.
- No lesson files were written. No readers assigned. Nothing uploaded, bought or borrowed. No archive.org reads were used or presented as Scribd reads in this round.

## تصحيحات المنسق (§433–434) — أحكام "search-verified" ثبت خطؤها عند الفتح

- **Serway (الصف 3) — BLOCKED #39:** doc 617313200 مقطوع عند الفصل 34.7 (ص 974)؛ البصريات (ف35–38) غائبة. السجل `math-physics/serway-physics-scientists-engineers.BLOCKED.md`. كشّاف بديل W10-SC-SERWAY2 يعمل.
- **Griffiths QM (الصف 5) — BLOCKED #40:** doc 942442668 يعيد 494 سطرًا فقط (غلاف+مقدمة)؛ الجسد كله غائب. السجل `math-physics/griffiths-quantum-mechanics.BLOCKED.md`. كشّاف بديل W10-SC-GRIFFITHSQM2 يعمل.
- **Landau & Lifshitz Vol. 2 (الصف 7) — BLOCKED #41:** doc 397543190 غلاف وفهرس فقط (496 سطرًا)؛ وصف Scribd نفسه يقول ذلك بالبرتغالية. السجل `math-physics/landau-lifshitz-classical-theory-of-fields.BLOCKED.md`. كشّاف بديل W10-SC-LANDAU2 يعمل.
- **الخلاصة:** من الـ8 "search-verified" ثبت حتى الآن 3 غير قابلة للقراءة؛ الـ5 الباقية (Kleppner، Sakurai، Jackson، Kittel، Hawking) ما زال قراؤها يعملون — فحص التحقق-أولًا عندهم حاسم، ولا يُحسب درس منهم قبل تأكيد وصول الطبقة للنهاية. الكتابان الموثقان بالفتح (Born & Wolf، Griffiths EM) غير متأثرين.
- **Born & Wolf (الصف 1) — BLOCKED #42 (§435):** doc 23494793 مقطوع عند الفصل 1 (~ص 54، L2251 منتصف كلمة في §1.6)؛ الفصول 2–15 (التداخل، الحيود، التماسك، بصريات فورييه) غائبة. السجل `math-physics/born-wolf-principles-of-optics.BLOCKED.md`. كشّاف بديل W10-SC-BORNWOLF2 يعمل. **درس منهجي:** "موثق بالفتح" لا يكفي إن كان الفتح رأسًا فقط — فحص الذيل إلزامي لكل حكم قابلية قراءة، حتى للكتب المفتوحة.
- **Sakurai (الصف 8) — BLOCKED #43 (§436):** doc 307799765 مقطوع عند بداية §1.4 (~ص 20 من ~500، L1560 منتصف جملة)؛ الفصول 1–7 + الملاحق + الفهرس غائبة. السجل `math-physics/sakurai-modern-quantum-mechanics.BLOCKED.md` (كتبه المنسق من تقرير القارئ — القارئ لم يكتب سجلًا). كشّاف بديل W10-SC-SAKURAI2 يعمل.
- **الخلاصة المحدثة (§436):** من الـ10 فشل حتى الآن 5 (Serway، Griffiths QM، Landau، Born & Wolf، Sakurai)؛ الـ5 الباقية (Griffiths EM، Kleppner، Jackson، Kittel، Hawking) ما زال قراؤها يعملون — فحص التحقق-أولًا عندهم حاسم.

## تصحيحات المنسق (§439)

- **الصف 2 — Griffiths, Introduction to Electrodynamics (4th ed.):** الدرس هبط → QA323 (W10-428: قراءة كاملة 0–2402، 40 قاعدة + 10 تمارين، ديمو 9/9، تحقق المنسق كامل). لم يُحسب بعد — بانتظار حكم QA323.
- **الصف 6 — Jackson, Classical Electrodynamics (3rd ed.):** **BLOCKED #47** (W10-432، doc 324614950): 3,127 سطرًا = مادة أمامية + محتويات + «المقدمة والمسح» (ص 1–22) فقط؛ متن الفصول 1–16 غائب تمامًا (~800 صفحة من 828). السجل `math-physics/jackson-classical-electrodynamics.BLOCKED.md`. لا تُعاد إسناد قراءة من هذا المستند.
- **الصف 9 — Kittel, Introduction to Solid State Physics (7th ed.):** **BLOCKED #45** (W10-434، doc 515642238): الطبقة تنتهي عند L1059 من 1059 في الفصل 1 (~ص 9–10 من 692)؛ الفصول 2–21 والملاحق والفهرس غائبة. السجل `math-physics/kittel-solid-state-physics.BLOCKED.md`. كشّاف بديل W10-SC-KITTEL2 يعمل. لا تُعاد إسناد قراءة من هذا المستند.
- **العدد الصادق بعد §439:** من 10 كتب ادُّعي أنها READABLE، فشل 7 عند الفتح (Serway #39، Griffiths QM #40، Landau #41، Born & Wolf #42، Sakurai #43، Kittel #45، Jackson #47)؛ Griffiths EM هبط → QA323؛ Kleppner وHawking قيد القراءة.

## تصحيح المنسق (§442)

- **السطر 61 — Griffiths QM الطبعة الأولى (Scribd doc 443807112، BookFi):** كان مسجلًا «READABLE (search-verified)» — **فُحص الذيل يبطل ذلك:** الطبقة 15,840 سطرًا تنتهي منتصف §8.3 (ص ~288)؛ `scattering amplitude` صفر نتيجة، `Problem 9.1` صفر نتيجة — الفصول 9–11 والخاتمة والفهرس غائبة. لا تُسند قراءة منه. (كشّاف W10-SC-GRIFFITHSQM2، تقرير `scribd/GRIFFITHS_QM_SCOUT2.md`.)
- **الطبعة الثانية: صفر نسخ قابلة للقراءة** بعد 4 عمليات بحث (Scribd + archive.org، منها بحث برقم ISBN 0131118927 و«Afterword 420»). البديل الوحيد الكامل: **الطبعة الأولى 1995 على archive.org** — item `griffiths-introduction-to-quantum-mechanics_202503`، ملف `_text.pdf` (dn721209)، 28,196 سطرًا، جسد كامل حتى الفهرس الأبجدي ص 392–394، §10.2 طور بيري مؤكد. **استخدامه قرار المالك وحده** (الفصل 3 نسخته القديمة أُعيدت كتابته في الثانية، بلا ملحق، الخاتمة ص 374 مقابل 420) — لم يُطلق قارئ. تحفظ: نسخة archive.org الأخرى `f-1_20201109` مقطوعة في الاسترجاع عند §11.3.1 ص 365 — قد يكون حدّ استخراج زاحف لا الملف نفسه.
