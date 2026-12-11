# GRIFFITHS QM SCOUT 2 — David J. Griffiths, Introduction to Quantum Mechanics, 2nd ed. (Discovery Report)

- **Date:** 2026-12-03
- **Scout:** Wave 10, math/physics surge, scout W10-SC-GRIFFITHSQM2
- **Target:** one blocked book — a COMPLETE copy of the **2nd edition** to replace Scribd doc 942442668
- **Blocked record read first:** `teach/math-physics/griffiths-quantum-mechanics.BLOCKED.md` (reader W10-430: doc 942442668 returns 494 lines only, ending mid-Preface p. viii; body Ch. 1–12 + Appendix + Index entirely absent; no 429)
- **Rule obeyed:** DISCOVERY ONLY — no lesson written, no readers assigned, nothing uploaded, nothing bought or borrowed, no bulk download. Every candidate below was end-checked by opening it myself; no verdict rests on a title or a table of contents alone.

## Method

1. `browser.search` — 4 queries (Scribd 2nd-ed doc; archive.org 2nd-ed full text; ISBN 0131118927 / "Afterword 420"; `site:scribd.com/document` Griffiths QM).
2. `browser.open` on each candidate, sequentially, with **~45 s pauses** between opens (start delay 45 s before the first search/open, per task).
3. **End-check (تحقق-أولًا) for every candidate:** head opened (edition markers: ISBN, © year, Afterword/Index page numbers in the contents) + tail opened (last lines) + `browser.find` for body-only phrases (e.g. `scattering amplitude`, `Problem 9.1`, `Berry`) to prove the chapter body and the alphabetical index are really in the retrieved text layer.
4. Verdicts:
   - **READABLE** — retrieved text layer runs from cover/front matter through the full chapter body to the alphabetical index (open-verified head + tail).
   - **مقطوع (truncated)** — retrieved text layer stops mid-book; chapters after the cut-off (and/or Afterword/Index) are absent from what was retrieved. Stated with the exact cut-off page/section and last line.
   - **METADATA-ONLY** — front matter / contents only in the fetched text; no chapter body.
   - **ليس الكتاب (not the book)** — the document is a different work that merely shares the title/topic.
   - **NOT FOUND** — no 2nd-edition copy surfaced in any search.

## Edition markers used (2nd ed. vs 1st ed.)

| Marker | 1st ed. (1995) | 2nd ed. (2005) |
|---|---|---|
| Publisher / ISBN | Prentice Hall, ISBN 0-13-124405-1 | Pearson Prentice Hall, ISBN 0-13-111892-7 (CUP 2017 reprint ISBN 978-1-107-17986-8) |
| Afterword | p. 374 | p. 420 |
| Appendix (Linear Algebra) | — (no appendix; Ch. 3 covers linear algebra) | pp. 435–458 |
| Alphabetical Index | p. 386 (book ends p. 394) | p. 459 (book ends p. 484) |
| Chapter 3 (Formalism) | original version | **completely rewritten** |
| Chapters | 11 + Afterword | 12 (Ch. 12 = Afterword) + Appendix |

Sources for the 2nd-ed. markers: Google Books (CUP 2017 reprint of the 2nd ed.: SCATTERING 394, AFTERWORD 420, APPENDIX 435) and Wikipedia, "Introduction to Quantum Mechanics (book)" (publication history: 1st ed. 1995 ISBN 978-0-13-124405-4; 2nd ed. 2005 ISBN 0-13-111892-7; 2017 CUP reprint ISBN 978-1-107-17986-8).

## Counts

| Category | Count |
|---|---|
| Candidates examined (opened + end-checked) | 5 |
| — of which 2nd edition, READABLE | **0** |
| — of which 1st edition, READABLE (complete) | 1 (archive.org dn721209) |
| — of which 1st edition, مقطوع in the retrieved layer | 2 (Scribd 443807112; archive.org dn721904) |
| — of which ليس الكتاب | 1 (Scribd 468843381, Wikipedia article) |
| — of which the original blocked doc (re-stated, not re-opened) | 1 (Scribd 942442668) |
| 2nd-edition copies found on Scribd | 0 |
| 2nd-edition copies found on archive.org | 0 |
| HTTP 429 errors in any step | **0** |
| Unexamined lead (outside assigned sources) | 1 (Google Drive PDF, see below) |

## Candidates — verdicts with evidence

### 1. Scribd doc 942442668 — the ORIGINAL blocked doc (re-stated from the BLOCKED record; not re-opened)

- **URL:** https://www.scribd.com/document/942442668/David-J-Griffiths-Introduction-to-Quantum-Mechanics
- **Edition:** 2nd ed. (cover/front matter as retrieved)
- **Verdict:** **METADATA-ONLY / مقطوع** — 494 lines total; last line L494 (`- **Rating:** 5.0 (4 ratings)`); re-open from L494 returns nothing. Contents + start of Preface (to p. viii, "Mark Semon") only. Body Ch. 1–12 (pp. 1–434) + Appendix (435–458) + Index (459–484): **zero lines read**. `Problem 2.1`: no hit. `harmonic oscillator`: one hit only — the chapter title in the contents (L220). Full evidence in `teach/math-physics/griffiths-quantum-mechanics.BLOCKED.md`.

### 2. Scribd doc 443807112 — "(David J. Griffiths) Introduction To Quantum Mecha (BookFi) PDF"

- **URL:** https://www.scribd.com/document/443807112/David-J-Griffiths-Introduction-to-Quantum-Mecha-BookFi-pdf
- **Edition:** **1st ed. (1995)** — ISBN 0-13-124405-1 (L86), © 1995 by Prentice Hall (L106), contents: AFTERWORD 374, INDEX 386 (L304–L306).
- **Verdict:** **مقطوع (truncated) — and wrong edition.**
- **Evidence:**
  - Total retrieved: **15,840 lines**.
  - Head: cover + Fundamental Equations + Fundamental Constants + copyright + full contents + Preface — then real body begins at L490 (CHAPTER 1, THE WAVE FUNCTION, §1.1).
  - Body verified present for Ch. 1–8: e.g. §8.2 Tunneling / §8.3 The Connection Formulas with Airy functions (L15618–L15746).
  - **Last content line L15834** — mid-§8.3, p. ~288: "…supposed to be reasonably close to the turning point at z = 0 (so that the linear approximation to the potential is valid)…"; L15836–L15840 are only Scribd's "Additional Details" footer (`Name: [David_J._Griffiths]_Introduction_to_Quantum_Mecha(BookFi).pdf`, `Rating: 5.0 (1 ratings)`).
  - Body-only checks: `scattering amplitude` — **0 hits**; `optical theorem` — **0 hits**; `Problem 9.1` — **0 hits**; `spontaneous emission` — only the contents entry (L278) + one Ch. 8 alpha-decay mention (L15466). No Ch. 9–11 body, no Afterword, no Index body.
  - **Cut-off: end of §8.3, p. ~288.** Chapters 9 (Time-Dependent Perturbation Theory), 10 (Adiabatic Approximation / Berry's Phase), 11 (Scattering), Afterword and Index are all absent from the retrieved layer.
- **Note:** this is the copy PHYSICS_SCOUT1 listed as an "alternate readable copy (1st ed.)" on search evidence only — open-verification now shows it is NOT complete. Do not count it as readable.

### 3. Scribd doc 468843381 — "Introduction to quantum mechanics"

- **URL:** https://www.scribd.com/document/468843381/Introduction-to-quantum-mechanics
- **Edition:** n/a — not a Griffiths book at all.
- **Verdict:** **ليس الكتاب (not the book)** — rejected.
- **Evidence:**
  - Total retrieved: **2,121 lines**, head-to-tail verified.
  - Head L0–L24: "Quantum mechanics is the science of the very small…" — the Wikipedia article *Introduction to quantum mechanics* (Planck, photons, photoelectric effect, double-slit, Copenhagen interpretation…).
  - Tail L2105–L2121: "Retrieved from … This page was last edited on 14 March 2020, at 01:31 (UTC). Text is available under the Creative Commons Attribution-ShareAlike License… Wikipedia® is a registered trademark…" + "Additional Details — Description: introduccion a la mecanica cuantica".
  - No Griffiths, no Schrödinger-equation chapter body, no problems, no index of the book. Title match only.

### 4. archive.org — item `f-1_20201109`, `_djvu.txt` (dn721904)

- **URL:** https://dn721904.ca.archive.org/0/items/f-1_20201109/Griffiths%20-%20Introduction%20to%20quantum%20mechanics_djvu.txt
- **Edition:** **1st ed. (1995)** — ISBN 0-13-124405-1 (L78), © 1995 (L98), contents: AFTERWORD 374, INDEX 386 (L298–L300).
- **Verdict:** **مقطوع في الطبقة المسترجعة (truncated as retrieved)** — wrong edition in any case.
- **Evidence:**
  - Total retrieved: **20,095 lines**.
  - Head: Fundamental Constants + copyright + full contents + Preface + real body from L488 (CHAPTER 1, §1.1, p. 1).
  - Body verified through Ch. 11: `scattering amplitude` hits at L19695 (§11.2) and L19855 (Problem 11.4); §11.3 The Born Approximation, integral form of the Schrödinger equation, Green's function (L19869–L19915).
  - **Last line L20095** — mid-§11.3.1, p. 365: `f (9,*************~~*~~` — the formula breaks off mid-expression with OCR garbage; nothing follows.
  - Body-only check: `Further Problems for Chapter 11` — **one hit only**, the contents entry (L296). No "Further Problems for Chapter 11" body, no Afterword (374), no Index (386) in the retrieved layer.
  - **Cut-off: §11.3.1, p. 365.** The last ~30 pages (rest of Ch. 11 + Afterword + Index) are not in the retrieved text.
  - **Caveat:** whether the underlying `_djvu.txt` file itself ends there, or the crawl/extraction stopped there, could not be settled from this retrieval — the file on archive.org may continue to the index. A later agent with direct file access should fetch the tail of the file itself (not the crawled rendering) before declaring this copy incomplete. See "Notes / caveats".

### 5. archive.org — item `griffiths-introduction-to-quantum-mechanics_202503`, `_text.pdf` (dn721209) ⭐

- **URL:** https://dn721209.ca.archive.org/0/items/griffiths-introduction-to-quantum-mechanics_202503/Griffiths%20-%20Introduction%20to%20quantum%20mechanics_text.pdf
- **Edition:** **1st ed. (1995)** — ISBN 0-13-124405-1 (L116), © 1995 by Prentice Hall (L132), contents: AFTERWORD 374, INDEX 386 (L328–L330).
- **Verdict:** **READABLE — complete as retrieved (1st edition only).**
- **Evidence:**
  - Total retrieved: **28,196 lines** — the largest retrieval of this round.
  - Head: cover + Fundamental Equations/Constants + copyright + full contents + Preface + real body from L474 (CHAPTER 1, §1.1).
  - Body spot-checks across the whole book: §10.2 Berry's Phase body at L23729–L24728 (pp. 333–347, incl. "Equation 10.49 was first obtained by Berry in 1984… y(T) is called Berry's phase", L23991–L23995); index entry at L27130 ("Bell's theorem, 4, 376-81 … Berry's phase, 333-43, 347-49").
  - **Tail L27900–L28196: the full alphabetical Index**, pp. 392–394 — "Scattering: amplitude, 356-57, 360…", "Schrödinger's cat, 382-83", "WKB approximation, 274-97… tunneling, 280-84", "Spontaneous emission, 307, 311-13", "Zeno effect, 383-85", ending at **last line L28196: "Zeta function, 108, 216"** (Index p. 394, the book's final page).
  - The index page-ranges prove the body is present end to end: Ch. 8 WKB (274–297), Ch. 9 (298–322), Ch. 10 (323–349), Ch. 11 Scattering (352–373), Afterword (374–385, via "Schrödinger's cat, 382-83" / "Zeno effect, 383-85" / "Bell's theorem, 376-81").
  - OCR noise is present (exponents garbled, e.g. `10-34` style), as in all scanned copies — the reader must verify formulas against page images.

## ملاحظة منفصلة — نسخة الطبعة الأولى على archive.org (ليست بديلًا تلقائيًا عن الثانية)

Two distinct 1st-edition copies exist on archive.org; neither is the 2nd edition, and the decision to use either is the owner's, not the scout's:

| Copy | Item | File | Lines retrieved | End-check | Verdict |
|---|---|---|---|---|---|
| A | `f-1_20201109` | `Griffiths - Introduction to quantum mechanics_djvu.txt` (dn721904) | 20,095 | Ends mid-§11.3.1, p. 365 (L20095, truncated mid-formula) | مقطوع في الطبقة المسترجعة — Afterword/Index not reached; underlying file may continue (unverified) |
| B | `griffiths-introduction-to-quantum-mechanics_202503` | `Griffiths - Introduction to quantum mechanics_text.pdf` (dn721209) | 28,196 | Ends at Index p. 394, last line "Zeta function, 108, 216" (L28196) | **READABLE — complete** |

**Differences 1st ed. → 2nd ed. (why the 1st ed. is not an automatic substitute):**

- **Chapter 3 (Formalism) was completely rewritten** in the 2nd edition — the 1st-ed. Ch. 3 (linear algebra, function spaces, generalized statistical interpretation, uncertainty principle, pp. 75–116) is the old version.
- **Afterword:** p. 374 (1st) vs p. 420 (2nd) — the 2nd-ed. Afterword is a different, longer text (Ch. 12 in the 2nd ed.).
- **Appendix (Linear Algebra, pp. 435–458) exists only in the 2nd edition** — the 1st edition has no appendix.
- **Index:** p. 386 / ends p. 394 (1st) vs p. 459 / ends p. 484 (2nd).
- **Chapter numbering:** 11 chapters + Afterword (1st) vs 12 chapters + Appendix (2nd); content otherwise largely parallel (wave function, Schrödinger equation, harmonic oscillator, hydrogen atom, perturbation theory, variational principle, WKB, scattering).
- **What the 1st ed. still teaches well:** the full spine the Pen needs for image/directing work — wavefunctions, harmonic oscillator, hydrogen atom/orbitals, perturbation theory, WKB/tunneling, scattering, Berry's phase — all present and verified in copy B.

## Unexamined lead (not a candidate — outside the assigned sources)

- **Google Drive PDF** — "Griffiths- Introduction to quantum mechanics.pdf", 408 pages, https://drive.google.com/file/d/1YgU1y1bfXUnHxaYynN-uNkxuvbyW3s8X/preview — surfaced in search snippets only, **not opened** (not a Scribd doc and not an archive.org file, so outside this task's sources). The snippet shows the 1st-ed. imprint (Prentice Hall, Upper Saddle River) and the same front matter as the 1st-ed. copies, and 408 pages ≈ the 1st edition's length (394 pp. + covers) rather than the 2nd edition's 484 pp. — all evidence points to the 1st edition again. Listed only so the next scout does not re-discover it as a "new" lead.

## 429 — none

No HTTP 429 (rate-limit) error appeared in any step: 4 searches + 7 opens (heads, tails, re-opens) all returned normally. The stops in this report are all content cut-offs in the retrieved text layers, not rate limits. Start delay (45 s) and ~45 s spacing between opens were observed throughout.

## Recommendation for the next reader

- **For the 2nd edition: no copy found — do not assign a 2nd-ed. reader yet.** No Scribd document and no archive.org item for the 2nd edition surfaced in 4 searches (Scribd search, ISBN search, archive.org search, `site:scribd.com/document` search). The only 2nd-ed. document known is the blocked doc 942442668 itself (494 lines, front matter only).
- **If the owner accepts the 1st edition:** assign copy B — archive.org item `griffiths-introduction-to-quantum-mechanics_202503`, file `Griffiths - Introduction to quantum mechanics_text.pdf` — **READABLE, verified complete head-to-tail (28,196 lines, Index to p. 394)**. The reader must note in the lesson's Honesty Note that it is the 1st edition (1995), with the old Chapter 3 and no Appendix, and must not claim 2nd-edition coverage.
- **If the owner insists on the 2nd edition:** the remaining routes (for the coordinator/parent, not this scout) are: (a) Scribd's **internal** search (signed-in reader) for unindexed uploads — exact queries: `Griffiths Introduction to Quantum Mechanics 2nd edition`, `0131118927`, `Griffiths Quantum Mechanics Pearson 2005`; (b) a **live-browser** check of the blocked doc 942442668 itself — the BLOCKED record notes the retrieved text may be a crawler extraction, not the live reader, which might reach further pages (same caveat applies to Scribd 443807112, whose retrieved layer stops at p. 288); (c) the 3rd edition (Griffiths & Schroeter, 2018) as a different, newer alternative — PHYSICS_SCOUT1 found only a front-matter Scribd doc for it (909965547), so it would need its own scout.
- **Do not re-use as "readable":** Scribd 443807112 (truncated at Ch. 8, p. 288 — PHYSICS_SCOUT1's search-verified "readable" judgement for it is now overturned by open-verification, same lesson as Serway/Landau/Born & Wolf/Sakurai) and archive.org dn721904 (retrieved layer stops at p. 365; needs a direct tail fetch before any use).

## Notes / caveats

- **Crawler-extraction caveat (applies to all Scribd verdicts here):** what was judged is the text layer as returned by `browser.open` (the crawler's extraction of the document page). The live Scribd reader may show more pages than the extraction exposes — the BLOCKED record already raised this for doc 942442668, and it applies equally to 443807112. A live-browser agent is the only way to settle it.
- **The dn721904 vs dn721209 contrast is instructive:** both are 1st-ed. archive.org texts, but the crawler returned 20,095 lines for one (stopping mid-formula at p. 365) and 28,196 lines for the other (complete to the final index page). So a mid-book stop in a crawled rendering does not by itself prove the underlying file is truncated — but per the task's verify-first rule, only what was actually retrieved may be counted, and dn721904's retrieved layer does not reach the index.
- **Search-verified ≠ readable (method lesson, again):** PHYSICS_SCOUT1 listed both the blocked 2nd-ed. doc and the 1st-ed. Scribd copy as "READABLE (search-verified)"; open-verification with a mandatory tail check overturns both. Tail-check is compulsory for every readability verdict.
- No lesson files were written. No readers assigned. Nothing uploaded, bought or borrowed. PROGRESS.md not modified.
