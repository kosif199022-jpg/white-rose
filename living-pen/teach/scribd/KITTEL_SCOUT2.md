# KITTEL SCOUT 2 — Complete-copy hunt for Kittel, Introduction to Solid State Physics (Discovery Report)

- **Date:** 2026-12-03 (~18:10–18:20 +03)
- **Scout:** W10-SC-KITTEL2 (Wave 10, math/physics surge)
- **Scope:** Charles Kittel, *Introduction to Solid State Physics* — any edition, complete readable copy, to replace the blocked 7th-ed. Scribd doc.
- **Blocked book:** 7th ed., Scribd doc 515642238 — text layer ends at L1059 in Ch. 1 (~pp. 9–10 of 692); Ch. 2–21 + appendices + index all missing. Full record: `math-physics/kittel-solid-state-physics.BLOCKED.md` (reader W10-434, 2026-12-03 ~18:05 +03). Doc 515642238 was **NOT** re-opened or re-assigned in this round.
- **Rule obeyed:** DISCOVERY ONLY — no lesson files written, no reader assigned, nothing uploaded, nothing bought or borrowed. Every verdict below rests on a downloaded/opened full text layer with the tail confirmed present — never on a search snippet or a head-only open.

## Method

1. `archive.org/advancedsearch.php` — `title:(Introduction to Solid State Physics) AND creator:(Kittel)`, 50 rows: **7 items**.
2. `archive.org/metadata/<id>` for all 7 items (files list + `access-restricted-item` flag), sequential, ~15 s gaps.
3. Downloaded `_djvu.txt` for the two unrestricted 8th-ed. items and **end-checked each** (head + middle + tail: TOC, final chapters, appendices, index to Z, final constants table). Exact `wc -l -c -w` + md5 recorded.
4. Download test on two access-restricted items' `_djvu.txt` (HTTP status recorded honestly).
5. `browser.open` on Scribd doc 35944111 (1st ed., the reader's-note candidate) — head (L0–459), middle (L13000–13458, Ch. 10), tail (L27000–27476, Subject Index to Z).
6. Two general web searches for any other Scribd copy of any edition (7th/8th ed. phrasings) — negative results recorded.
7. Staggering: 30 s wait before the first fetch; ~15–45 s between fetches. **No HTTP 429 anywhere** (none on archive.org, none on Scribd).

## Counts

| Category | Count |
|---|---|
| archive.org advancedsearch hits | 7 |
| — unrestricted, `_djvu.txt` downloaded + end-checked | 2 (same 8th-ed. scan, two OCR passes) |
| — access-restricted (borrow-only), `_djvu.txt` returns HTTP 401 | 5 |
| archive.org solution manual (companion), downloaded + end-checked | 1 |
| Scribd docs opened + end-checked | 1 (1st ed., doc 35944111) |
| Scribd docs found complete for 7th/8th ed. | 0 |
| Candidates verdict READABLE (full book) | 3 (8th ed. ×2 copies + 1st ed.) |
| Candidates verdict READABLE (companion) | 1 (8th-ed. solution manual) |
| Candidates verdict BLOCKED | 6 (5 restricted archive.org + the known Scribd 515642238, not re-opened) |

## Ranked table — full books, READABLE

Rank is by teaching value for the Living Pen: closest to the blocked 7th ed. first, then completeness of the text layer.

| # | Title | Edition / year | Source | Verdict | Exact text size | Teaching notes |
|---|---|---|---|---|---|---|
| 1 | Introduction to Solid State Physics | 8th ed., 2005 (Wiley; ISBN 978-0-471-41526-8) | archive.org item `IntroductionToSolidStatePhysics` — https://archive.org/details/IntroductionToSolidStatePhysics — file `81060415-Introduction-to-Solid-State-Physics-8th-Edition-by-Charles-Kittel_djvu.txt` | **READABLE** (download-verified, end-checked) | **73,673 lines / 219,858 words / 1,268,250 bytes**; md5 `c6bf12df7f206ab94f9846b32a30c47e` | **First choice — assign this.** The 8th ed. is the direct successor of the blocked 7th ed.: same core (crystal structure, reciprocal lattice, phonons, Fermi gas, bands, semiconductors, Fermi surfaces, superconductivity, magnetism, resonance, plasmons, optics, dielectrics, surfaces) **plus** Ch. 18 Nanostructures, Ch. 19 Noncrystalline solids, Ch. 20 Point defects, Ch. 21 Dislocations, Ch. 22 Alloys, and Appendices A–J. Highly code-able for the Pen's image/directing work: reciprocal lattice + Bragg diffraction, phonon dispersion, Fermi surfaces, band structure (Kronig–Penney), optical constants, magnetism. Caveat: scanned OCR text layer — formula noise (e.g. π renders as "77", "1 4tt x 10\" 7" for 1/4πε₀); the teaching reader must verify formulas against the page images (the `_jp2.zip` scan is in the same item). |
| 2 | Introduction to Solid State Physics | 8th ed., 2005 (same scan, second OCR pass) | archive.org item `81060415-introduction-to-solid-state-physics-8th-edition-by-charles-kittel` — https://archive.org/details/81060415-introduction-to-solid-state-physics-8th-edition-by-charles-kittel — same `_djvu.txt` filename | **READABLE** (download-verified, end-checked) | **38,372 lines / 203,377 words / 1,195,929 bytes**; md5 `925be72d5aee31f42cd54768f9444396` | Backup copy of #1 (same underlying scan, different OCR pass — fewer, longer lines, cleaner layout in places). Use only if #1's file is ever unavailable; do **not** count as a second book. Same OCR-noise caveat. |
| 3 | Introduction to Solid State Physics | 1st ed., 1953 (Wiley, 396 pp.) | Scribd doc 35944111 — https://www.scribd.com/doc/35944111/Solid-State-Physics-Kittel | **READABLE** (open-verified, head + middle + tail) | **27,526 lines** (browser.open total) | Fallback only. Complete 1st ed.: 16 chapters + Appendix + Subject Index (see Evidence). But it predates BCS theory, band-structure methods, nanostructures, and modern semiconductor device physics — the 8th ed. (#1) teaches far more of what the surge needs (optics, light, color, surfaces, nanostructures). Same OCR-noise caveat (scanned text layer; e.g. "PERROMAGNETISM", "fcrrito-type"). The Scribd-added FAQ block after the index (L27459+) is **not** part of the book and must be ignored by the reader. |

## READABLE but companion (not the book itself)

| Title | Source | Verdict | Exact text size | Teaching notes |
|---|---|---|---|---|
| Introduction to Solid State Physics, 8th Edition — Solution Manual (Kittel) | archive.org item `IntroductionToSolidStatePhysics8ThEditionSolutionManualKittelCharles` — https://archive.org/details/IntroductionToSolidStatePhysics8ThEditionSolutionManualKittelCharles — file `Introduction_To_Solid_State_Physics_8Th_Edition_-_Solution_Manual-Kittel__Charles_djvu.txt` | **READABLE (companion)** (download-verified, end-checked) | **5,778 lines / 16,054 words / 71,745 bytes**; md5 `249dd39e290a9017e09df45cdeb99714` | Worked solutions for all 22 chapters of the 8th ed. (Ch. 1 L7 → Ch. 22 L297; tail = problem 22-1). Assign **alongside** #1 as the answer key / exercise source — the Pen's exercises can be checked against it. Not a lesson source alone. |

## BLOCKED / not readable

| # | Title | Edition / year | Source | Verdict | Evidence |
|---|---|---|---|---|---|
| B1 | Introduction to Solid State Physics | 7th ed., 1996 | Scribd doc 515642238 — https://www.scribd.com/document/515642238/Solid-State-Charls-Kittle | **BLOCKED** (known; not re-opened) | See `math-physics/kittel-solid-state-physics.BLOCKED.md`: text layer ends L1059 in Ch. 1, ~pp. 9–10 of 692; Ch. 2–21 + appendices + index missing; re-open after 45 s returned the identical 1,059-line crawl. Do NOT re-assign. |
| B2 | Introduction to solid state physics | 8th ed., 2005 (ISBN 9780471415268) | archive.org item `isbn_9780471415268` | **BLOCKED** (access-restricted) | `access-restricted-item: true`; `_djvu.txt` download returns **HTTP 401 Authorization Required** (172-byte nginx error page, tested 2026-12-03 15:15 UTC). Borrow-only (controlled digital lending) — no open full text without an archive.org borrow, which this scout did not do. |
| B3 | Introduction to solid state physics | (1976; 5th ed. era) | archive.org item `introductiontoso0000kitt_a5x8` | **BLOCKED** (access-restricted) | `access-restricted-item: true`; `_djvu.txt` listed (1,065,665 bytes) but not downloaded — same restriction class as B2 (401 expected; only B2 and B4 were download-tested). |
| B4 | Introduction to solid state physics | (1986; 6th ed.) | archive.org item `introductiontoso0000kitt_06ed` | **BLOCKED** (access-restricted) | `access-restricted-item: true`; `_djvu.txt` listed (1,132,417 bytes). |
| B5 | Introduction to solid state physics | (1966; 3rd ed.) | archive.org item `introductiontoso0000kitt` | **BLOCKED** (access-restricted) | `access-restricted-item: true`; `_djvu.txt` listed (1,263,825 bytes); download test returns **HTTP 401 Authorization Required** (172-byte nginx error page, tested 2026-12-03 15:15 UTC). |
| B6 | Introduction to solid state physics | (1956; 2nd ed.) | archive.org item `introductiontoso00kitt` | **BLOCKED** (access-restricted) | `access-restricted-item: true`; `_djvu.txt` listed (1,280,072 bytes) but not downloaded — same restriction class as B2/B5. |

## Evidence — end-checks (line citations)

### #1 — 8th ed., archive.org `IntroductionToSolidStatePhysics` (73,673 lines)

- **Head:** L1–6 = "EIGHTH EDITION / Introduction to / Solid State Physics / CHARLES KITTEL", then the periodic-table front matter.
- **TOC (in-text):** L1391 "CHAPTER I: CRYSTAL STRUCTURE 1" through L2752 "Chapter 2 1 : dislocations 597" and L2752–2824 "Chapter 22: alloys 619" + Appendices A–J listed (L2776–2824: A Temperature Dependence of the Reflection Lines 641; B Ewald Calculation of Lattice Sums 644; C Quantization of Elastic Waves: Phonons 648; D Fermi-Dirac Distribution Function 652; E Derivation of the dk/dt Equation 655; F Boltzmann Transport Equation 656; G Vector Potential, Field Momentum; H Cooper Pairs 665; I Ginzburg-Landau Equation 667; J Electron-Phonon Collisions 671).
- **Body, first → last chapter:** Ch. 1 L2967 → Ch. 2 L6513 → Ch. 3 L8286 → Ch. 4 L16660 → Ch. 5 L18135 → Ch. 6 L21245 → Ch. 7 L25712 → Ch. 8 L27363 → Ch. 9 L31104 → Ch. 10 "SUPERCONDUCTIVITY" L35810 → Ch. 11 L39607 → Ch. 12 L41677 → Ch. 13 L45421 → Ch. 14 L48544 → Ch. 15 L52537 → Ch. 16 L54506 → Ch. 17 L58135 → Ch. 18 "NANOSTRUCTURES" L60481 → Ch. 19 L63249 → Ch. 20 L64648 → Ch. 21 "DISLOCATIONS" L66048 → Ch. 22 "ALLOYS" L67613.
- **Middle spot-check:** L70000–70030 = Appendix B, "EWALD CALCULATION OF LATTICE SUMS" — real body text mid-book (p. 644).
- **Appendices in body:** A L69680, B L70020, C L70265, D L70530, E L70677, F L70762, G L71089, H "COOPER PAIRS" L71471, I "GINZBURG-LANDAU EQUATION" L71613, J "ELECTRON-PHONON COLLISIONS" L71869.
- **Index:** starts L72065 ("Index" / "Absolute thermoelectric power, 215"); runs through L73033 ("Refractive index, 429") and on to "Youngs modulus, 87" near the end.
- **Tail (last 25 lines, L73649–73673):** the physical-constants table ("Permeability of free space … 1 4tt x 10\" 7") ending with the source citation "Source. D. N. Taylor, W. H. Parker, and D Nl. Langenberg, Kcv. Mod. Phys.4t, :V7. r > (1969). See also E, R. Cohen and B. N. Taylor, Journal of Physical and Chemical Reference Data 2(4 >, 663 (1973)." — the final page of the printed book. **Tail confirmed present.**
- `wc`: `73673 219858 1268250` (lines / words / bytes). File on disk for this scout: `/tmp/kittel-scout2/kittel8_djvu.txt` (ephemeral; the canonical copy is the archive.org item above).

### #2 — 8th ed., archive.org `81060415-…-8th-edition-…` (38,372 lines)

- **Head:** L1–6 = "EIGHTH EDITION / Introduction to / Solid State Physics / CHARLES KITTEL".
- **TOC:** Ch. 22 "ALLOYS" L936; Ch. 18 "NANOSTRUCTURES" L835; Appendix J L1057.
- **Body:** Ch. 18 L29342; Ch. 22 L34357; Appendix J "ELECTRON-PHONON COLLISIONS" L37103.
- **Index:** starts L37286 ("Index" / "Absolute thermoelectric power, 215"); last entries L38305 "Young's modulus, 87", L38309 "Zener breakdown, 217", L38310 "Zener tunneling, 217".
- **Tail (L38311–38372):** the "Table of Values" of physical constants ("Velocity of light c 2.997925 10” cms…", "Boltzmann constant kp 1.38062…") ending with the same Taylor/Parker/Langenberg source citation, then a few lines of OCR margin noise (".com/") after the citation — the book content itself ends at the constants table. **Tail confirmed present.**
- `wc`: `38372 203377 1195929`. Different md5 from #1 (`925be72d…` vs `c6bf12df…`): a second OCR pass of the same scan, not a byte-identical file.

### #3 — 1st ed., Scribd doc 35944111 (27,526 lines)

- **Head:** L0–4 title page ("Introduction to / SOLID STATE PHYSICS / Charles Kittel"); L16 "COPYRIGHT, 1953"; L34–224 Preface (Berkeley, April 1953); L226–458 Contents: Ch. 1 "CLASSIFICATION OF SOLIDS AND CRYSTAL STRUCTURES 1" → Ch. 16 "IMPERFECTIONS IN SOLIDS: II 323" + "APPENDIX 345" (L458).
- **Middle spot-check:** L13000–13458 = Ch. 10, "ANISOTROPY ENERGY 181" through "THE BLOCH WALL 185" and "ANTIFERROMAGNETISM 187" — real body text with equations (10.31)–(10.52), figures 10.16–10.19.
- **Tail:** Subject Index runs L27000–27458; last entries L27439–27458 ("Weiss field, 160, 190, 191, 198 … Wigner-Seitz method, 271 … Work function … Young's modulus, 59 … Zener current, 261, 299 … Zinc sulfide, copper-activated, 318 … Zone, Brillouin, 70, 259, 368"). **Tail confirmed present — index ends at Z.**
- L27459+ is a Scribd-added "Frequently Asked Questions" block (not book content).
- Page-count cross-check: index cites "Physical constants, values of, 377" (L27105) — consistent with the 396-page 1st ed.

### Companion — 8th-ed. Solution Manual (5,778 lines)

- **Head:** L1–4 "Introduction to Solid State Physics, 8th Edition / Charles Kittel"; L7 "CHAPTER 1: CRYSTAL STRUCTURE."
- **Chapters:** all 22 present — Ch. 1 L7, Ch. 2 L23, Ch. 3 L33, Ch. 4 L53, Ch. 5 L65, Ch. 6 L73, Ch. 7 L92, Ch. 8 L104, Ch. 9 L120, Ch. 10 "SUPERCONDUCTIVITY" L130, Ch. 11 L138, Ch. 12 L152, Ch. 13 L173, Ch. 14 L191, Ch. 15 L207, Ch. 16 L217, Ch. 17 L231, Ch. 18 L249, Ch. 19 L263, Ch. 20 L277, Ch. 21 L285, Ch. 22 "ALLOYS" L297.
- **Middle spot-check:** L2900–2915 = worked algebra mid-manual (Ch. ~11 region).
- **Tail (L5770–5778):** "From Fig. 7b, … in this region a treatment based on P alone gives Cconfig = 0. We should look at the short range order! / 22-1" — the last problem of the last chapter. **Tail confirmed present.**
- `wc`: `5778 16054 71745`.

## Negative searches (nothing else found)

1. **General search `site:scribd.com/document Kittel "Introduction to Solid State Physics"`** — 12 results: only result 0 is a Kittel book (doc 35944111, 1st ed.); the other 11 are university syllabi/course lists that merely *cite* Kittel (7th/8th ed. as a textbook reference), not copies of the book.
2. **General search `scribd Kittel "Solid State" 7th edition OR "8th edition" document`** — 11 results: no Scribd copy of the 7th or 8th ed. surfaced. Notable non-Scribd hits: the archive.org 8th-ed. solution manual (result 0, verified above as companion) and syllabus citations of the 7th/8th eds. only.
3. **archive.org advancedsearch `title:(Introduction to Solid State Physics) AND creator:(Kittel)`** — exactly the 7 items listed above; no 7th-ed. item, no 9th-ed. item, no other Kittel solid-state item exists under that title/creator query.
4. **No 7th-ed. complete copy was found anywhere in this round** — not on archive.org (no 7th-ed. item), not on Scribd (only the blocked 515642238 and the 1st-ed. 35944111). The 8th ed. (#1) is the replacement, not a 7th-ed. re-find.

## Recommendation

**Assign the 8th edition from archive.org as the Kittel lesson source — item `IntroductionToSolidStatePhysics`, file `81060415-Introduction-to-Solid-State-Physics-8th-Edition-by-Charles-Kittel_djvu.txt` (73,673 lines).** It is complete (Ch. 1–22 + Appendices A–J + Index + constants table, tail verified), unrestricted, and one edition *newer* than the blocked 7th ed., so no content is lost — the reader gains Nanostructures, Noncrystalline solids, Point defects, Dislocations and Alloys on top of the 7th-ed. core. Pair it with the 8th-ed. Solution Manual (same archive.org family) as the exercise/answer key. Reader instructions: read the `_djvu.txt` straight from disk (fastest path); verify every formula against the page images in the same item's `_jp2.zip` (OCR noise is real — π → "77", garbled exponents in the constants table); full-read rule applies as usual; do **not** touch doc 515642238.

Fallback, only if the archive.org item ever becomes unavailable: Scribd doc 35944111 (1st ed., 27,526 lines, complete to the Z-end of the index) — but flag to the coordinator that it is a 1953 text without BCS, modern band theory, or nanostructures, so the lesson would be thinner and dated; prefer re-trying archive.org first.

**Not recommended:** borrowing any of the five access-restricted archive.org items (B2–B6) — they add nothing: the unrestricted 8th ed. already covers the newest content, and the restricted ones are older editions (2nd/3rd/5th-era/6th/8th-2005-duplicate).

## Notes / caveats

- **No HTTP 429** during this scout — archive.org metadata (7 calls), archive.org downloads (4 files), Scribd opens (3 windows on doc 35944111), and 2 general searches all succeeded first try. No retry logic was needed.
- Staggering obeyed: 30 s before the first fetch; ~15–45 s between fetches (15 s between metadata calls, 20–30 s before downloads, 25 s before the solution-manual fetch).
- The two 8th-ed. archive.org items are the **same scan under two item records** (identical `_djvu.txt` filename, near-identical byte size) with different OCR passes — counted as ONE book, two copies.
- OCR noise is present in all three readable copies (scanned text layers). It does not affect the READABLE verdicts — the body, chapters, appendices and index are all present end-to-end — but the assigned reader must cross-check formulas against page images, as with Spivak/do Carmo/Ahlfors in MATH_SCOUT1.
- No lesson files were written. No reader was assigned. Nothing was uploaded, bought, or borrowed. Scout working files live only in `/tmp/kittel-scout2/` (ephemeral): `kittel8_djvu.txt`, `kittel8_copy2_djvu.txt`, `kittel8_solman_djvu.txt`, `test_restricted.txt`, `test_restricted2.txt`, `ia-title.json`.
- Edition facts cross-checked: 7th ed. Wiley 1996, 673 pp., ISBN 978-0-471-11181-8; 8th ed. Wiley 2005, 680 pp., ISBN 978-0-471-68057-4 (2011 reprint ISBN 978-0-471-41526-8 — the restricted item B2); 1st ed. Wiley 1953, 396 pp.
