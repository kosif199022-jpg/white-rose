# SCOUT-2 — Tom M. Apostol, Mathematical Analysis, 2nd ed. (MATH_PHYSICS.md #5)

**Scout:** W10-335 · **Date:** 2026-12-03 · **Verdict: COMPLETE COPY FOUND — 3 independent archive.org candidates, all verified in the text layer.**
**Status change recommended:** BLOCKED #38 → READABLE (verify-first read still applies; see §Recommendation).

## 0. Cross-check first (done before scouting)

- **NOT already counted.** No lesson file exists for this book.
  `teach/math-physics/` holds only `apostol-mathematical-analysis.BLOCKED.md`
  (BLOCKED #38). `PROGRESS.md` §402 records the block; no lesson, no QA entry.
- Known partials (do NOT re-assign to a text reader):
  - Scribd doc **52289490** — Chapters 1–7 only, ends mid-Ex. 7.37 (reader W10-299, L0–12243).
  - Scribd doc **306146145** — Chapters 1–4 only, ends mid-Ch. 4 §4.8 (reader W10-334, L0–4944).

## 1. archive.org — VERIFIED COMPLETE (3 candidates)

Query: metadata API `title:(Mathematical Analysis) AND creator:(Apostol)` (2 hits, both
restricted — see §2) plus full-text query `Apostol Mathematical Analysis` (12 hits).
Verification method (per brief): byte size from the metadata API + spot check of the
`_djvu.txt` text layer only. **Only the ~1 MB text layers were fetched, to /tmp, for
verification; no book PDF was downloaded.**

### Candidate A (RECOMMENDED) — `addison-wesley-mathematical-analysis-apostol-5-th-ed-1981`

- Item: https://archive.org/details/addison-wesley-mathematical-analysis-apostol-5-th-ed-1981
- Edition: Addison-Wesley World Student Series, **Fifth Printing 1981** — a complete and
  unabridged reprint of the 2nd ed. (1974, ISBN 0-201-00288-4). This is the SAME printing
  as Scribd doc 52289490 (its text layer also reads "FIFTH PRINTING 1981"), so the text
  is the exact 2nd-ed text the track wants.
- Access: **NOT restricted** — no `access-restricted-item` flag, no lending flag;
  `_djvu.txt` downloads openly (HTTP 200 via the normal `download/` redirect).
- Sizes (metadata API): PDF 14,692,498 bytes; `_djvu.txt` **943,618 bytes, 33,475 lines**.
- Spot-check evidence (from the fetched `_djvu.txt`):
  - TOC (lines ~114–550) lists **Chapters 1–16 + Index**.
  - Body chapter headings present: CHAPTER 1 (L727), 2 (L2729), 3 (L3627), 4 (L5043),
    5 (L7206), 6 (L8733), 7 (L9607), 8 (L12430), 9 (L14735), 10 (L16967), 11 as
    "CHAPTER II / FOURIER SERIES AND FOURIER INTEGRALS" (~L20680, Th. 11.2–11.18),
    12 (L23433), 13 (L24960), 14 (L26293), 15 (L27336), 16 body §§16.1–16.39
    (Def. 16.2, Th. 16.8, §16.25 "Evaluation of Gauss's sum by residue calculus",
    Th. 16.39; running heads pp. 442–474).
  - Keyword counts: Lebesgue 256, Fourier 157, Cauchy 160, Residue 57,
    Riemann-Stieltjes 42, "Multiple Lebesgue" 14.
  - File ends with the full **Index** (heading L33011, p. 485) through "Zeta function"
    + printer's imprint ("Printed in Hong Kong…") — i.e. the book runs to its last page.
- OCR quality: cleanest of the three (single-spaced text, headings match literally);
  normal scanned-formula noise expected — reader must verify formulas against page images,
  as with Spivak/Ahlfors.

### Candidate B — `mathematical-analysis-css-book`

- Item: https://archive.org/details/mathematical-analysis-css-book
- Edition: same 2nd-ed text (preface identical: "two new chapters have been added on
  Lebesgue integration… Riesz–Nagy approach").
- Access: **NOT restricted**; `_djvu.txt` downloads openly.
- Sizes: PDF 7,693,996 bytes; `_djvu.txt` **957,825 bytes, 34,374 lines**.
- Spot-check evidence: body headings CHAPTER 7 (L10170), 8 (L13039), 9 (L15427),
  10 (L17726), 11 (L21566, §11.4 Fourier series), 12 (L24288), 13 (L25817), 14 (L27131),
  15 (L28157), **CHAPTER 16 (L29995)**, Th. 16.25, §16.25; Index tail through
  "Zeta function" (Euler product / integral / series representation). Complete.

### Candidate C — `[Tom_M._Apostol]_Mathematical_Analysis,_Second_Edi(BookZZ.org).pdf` inside collection `X8QX87XSQY7QX7XSQXS98XQX98`

- Item: https://archive.org/details/X8QX87XSQY7QX7XSQXS98XQX98
  (a bulk "real analysis" collection; the Apostol file is one of ~25 books in it)
- Edition: **2004 China Machine Press English reprint** of the 2nd ed.
  (ISBN 0-201-00288-4, "For sale and distribution in the People's Republic of China
  exclusively") — same 2nd-ed text.
- Access: **NOT restricted**; `_djvu.txt` downloads openly.
- Sizes: PDF 8,189,171 bytes; `_djvu.txt` **1,108,216 bytes, 40,745 lines**.
- Spot-check evidence: TOC lists Ch. 11 "Fourier Series and Fourier Integrals" (L703)
  and Ch. 16 §§16.9–16.17 (L~920–935); body Th. 16.25 (L37125), §16.25 "Evaluation of
  Gauss's sum by residue calculus" (L38197); Index tail through "Zeta function".
  "Lebesgue" occurs 272×. Complete.
- Caveat: noisiest OCR of the three (double-spaced characters, e.g. "Chapter  11",
  "FOURIER  SERIES  AND") — usable, but Candidate A is cleaner. Use only as a backup.

## 2. archive.org — RESTRICTED (do NOT count)

- `mathematicalanal02edtomm` — 1974 2nd ed., `access-restricted-item: true`.
  Direct `_djvu.txt` fetch follows the redirect to **HTTP 403 "Item not available"**
  (verified 2026-12-03). Borrow-only lending copy; no readable full text.
- `mathematicalanal0000unse_c4s5` — 1st ed. (1957/1960, "a modern approach to advanced
  calculus"), `access-restricted-item: true`. Same 403 on the text layer (verified).
  Also the wrong edition for this track even if it were open.

## 3. Scribd — NO new copy found

- Two web searches (general + `site:scribd.com`, 2026-12-03) surfaced only the two
  known partials: doc **52289490** ("Apostol Tom.M. - Mathematical-Analysis", 1981 5th
  printing) and doc **306146145** ("Mathematical Analysis by Apostol", 2004 China reprint).
  No third Scribd document ID for the 2nd-ed book appeared in either search.
- Also seen, NOT the book: doc **743329398** ("Apostol Sol") — Hateley solutions manual
  (GNU FDL, 94 pp.), useful only as an answer key, not a lesson source.
- Doc 89288532 is Apostol *Calculus* Vol. II, a different book — not relevant here.

## 4. Other public sources — none verifiably complete

- **Google Books** (id `Le5QAAAAMAAJ`, 2nd ed., "Original from the University of Michigan,
  Digitized Nov 20, 2007", 492 pp.): the search index shows the contents listing only
  (all 16 chapters named). No evidence of full view — this is an in-copyright 1974 title;
  Google Books offers at most a limited/snippet preview. **Not a complete source.**
- **HathiTrust:** no full-view record found for the 1974 2nd ed. in the searches run;
  the Michigan scan behind the Google Books record is search-only. **Not verified.**
- No university-hosted complete PDF was found in the searches run.

## Recommendation (for the coordinator)

1. **Unblock #38 → assign a verify-first reader to Candidate A**
   (`addison-wesley-mathematical-analysis-apostol-5-th-ed-1981`, `_djvu.txt`,
   943,618 bytes / 33,475 lines). Reader must still confirm the end of the book
   in the reader (Index + last page) before counting, per standing rules — the
   text-layer evidence above is strong but the reader's own end-check is the gate.
2. Candidates B and C are verified backups if A ever becomes unavailable.
3. The three candidates are the same 2nd-ed text in different printings/reprints
   (1981 World Student Series / undated scan / 2004 China reprint) — no edition
   mismatch: all are the 1974 2nd edition (ISBN 0-201-00288-4).
4. No Scribd re-assignment: both Scribd copies are partial (see §0).
5. No purchase/borrow was made; no GitHub API and no browser uploads were used.
   Verification text files (`apostol1981_djvu.txt`, `cssbook_djvu.txt`,
   `apostol_bookzz_djvu.txt`) are in /tmp only, for audit; the full book PDFs were
   NOT downloaded and no lesson was written (scout only).
