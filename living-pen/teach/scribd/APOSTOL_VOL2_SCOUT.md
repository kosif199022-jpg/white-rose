# SCOUT — Tom M. Apostol, Calculus Vol. II (APOSTOL_VOL2_SCOUT.md)

**Scout:** W10-SC-APOSTOL2 · **Date:** 2026-12-03 · **Verdict: ONE COMPLETE COPY FOUND — in Spanish translation (archive.org). No complete English copy found in open sources.**
**Status change recommended:** BLOCKED (math-physics/apostol-calculus-vol2.BLOCKED.md) → READABLE **only via the Spanish edition** (Candidate A below), subject to the coordinator accepting a translation; verify-first read still applies.

## 0. Cross-check first (done before scouting)

- **Blocked record read first:** `teach/math-physics/apostol-calculus-vol2.BLOCKED.md` (reader W10-409, 2026-12-03).
- **Known partial — do NOT re-assign to a text reader:**
  - Scribd doc **89288532** — text layer 17,298 lines, ends mid-formula in Ex. 20 of §9.13 (p. 313 of 696); Ch. 10–15 + Index absent.
- **No lesson file exists** for this book; nothing was written, assigned, or uploaded (scout only).
- **Chapter-count correction to the blocked record:** the blocked file says "الفصول 10–16". The English 2nd edition in fact has **15 chapters**, not 16 — its own Contents list Ch. 15 "Introduction to Numerical Analysis" (§15.15 Chebyshev polynomials, p. 596) as the last chapter, then "Index 665" (confirmed in the Scribd search-index snippet and in the PDFRoom fetched TOC, §4 below). The missing span is therefore **Ch. 10–15 + Index**, and the Spanish edition below matches this same 15-chapter structure exactly (its Ch. 15 is "Introducción al análisis numérico").

## 1. archive.org — VERIFIED COMPLETE (1 candidate, Spanish)

Query: archive.org advancedsearch `title:(Apostol) AND title:(Calculus)` (8 hits) + general web search. Verification method (per brief): metadata API + full `_djvu.txt` download to /tmp for verification only; no book PDF was downloaded.

### Candidate A (RECOMMENDED — with a language caveat) — `calculus-tom-m-apostol-volumen-2-2da-edicion`

- Item: https://archive.org/details/calculus-tom-m-apostol-volumen-2-2da-edicion
- Edition: **Spanish translation** — "Calculus Tom M Apostol Volumen 2 (2da Edición)", metadata `language: spa`. Digitised by the UNAM student project "Educación para todos" (front matter, L1–30). Same 2nd-edition text, translated; pagination differs from the English (runs to p. 813 incl. front matter/index, vs. English 696 pp.).
- Access: **NOT restricted** — no `is_dark`, no access-restricted flag; `_djvu.txt` downloads openly (HTTP 200 via the normal `download/` redirect).
- Sizes (metadata API): PDF 31,300,098 bytes; `_djvu.txt` **1,468,794 bytes, 61,747 lines** (verified by `wc` on the downloaded file).
- Spot-check evidence (from the fetched `_djvu.txt`):
  - TOC (L273–~1160) lists **Chapters 1–15 + índice analítico**: 1. ESPACIOS LINEALES (L273), 2. TRANSFORMACIONES LINEALES, 3. DETERMINANTES, 4. AUTOVALORES Y AUTOVECTORES, 5. AUTOVALORES DE OPERADORES, 6. ECUACIONES DIFERENCIALES, 7. SISTEMAS DE ECUACIONES, 8. CÁLCULO DIFERENCIAL EN CAMPOS, 9. APLICACIONES DE CÁLCULO, 10. INTEGRALES DE LÍNEA (L768), 11. INTEGRALES MÚLTIPLES, 12. INTEGRALES DE SUPERFICIE, 13. FUNCIONES DE CONJUNTO, 14. CÁLCULO DE PROBABILIDADES, 15. INTRODUCCIÓN AL ANÁLISIS NUMÉRICO (L1104, §§15.1–15.23, pp. 695–745+).
  - Body chapter headings present: INTEGRALES DE LÍNEA (L29720), INTEGRALES MÚLTIPLES (L31853), INTEGRALES DE SUPERFICIE (L36444), FUNCIONES DE CONJUNTO (L40611) — i.e. the chapters missing from the Scribd copy are all present in the body, not just the TOC.
  - Last chapter in the body: "Introducción al análisis numérico" opens ~L49231 (running heads pp. 695–696), through §15.22 Fórmula de sumación de Euler (L52839, Th. 15.16–15.19 incl. Stirling's formula) and §15.23 Ejercicios (L53304).
  - File ends with the full **ÍNDICE ALFABÉTICO** (heading L60702, running heads pp. 809–813) through "Z" — last entries "ZUCKERMAN, HERBERT, S., 680" and "Young, W. H., 315"; final page marker "813" (L61717). Index references reach p. 754 ("zeta de Riemann, 752", "gamma de Euler … 754"), i.e. the index covers the whole book including the last chapter.
- OCR quality: usable but noisy scanned-formula OCR (e.g. "todoís", "J0TRGEN Pedersen", broken accents) — reader must verify formulas against page images, as with Spivak/Ahlfors.
- **Verdict: READABLE (complete) — Spanish translation.** The mathematics is the same book, but the reader must read Spanish, and any lesson written from it should note it was taught from the Spanish 2nd edition, not the English original.

## 2. archive.org — NOT the book / NOT accessible (do NOT count)

- **`calculus-tom-m.-apostol-calculus-volume-2-2nd-edition-proper-2-1975-wiley-sons-libgen.lc`** (the Libgen English scan surfaced by web search, PDF at `ia803403.us.archive.org/28/items/.../Apostol T. M. - Calculus vol II (1967).pdf`) — **inaccessible**: metadata API returns `is_dark: true` with **no files listed**; direct `download/` fetch returns **HTTP 403 "Item not available"** (verified 2026-12-03); direct ia803403 fetch fails to connect (HTTP 000). Dark-archive item; no readable full text. **NOT FOUND (inaccessible).**
- **`ApostolCalculusIngles`** — **wrong volume**: `_djvu.txt` is listed in metadata (1,443,136 bytes) but the download returns **HTTP 404**; the item's PDF XMP metadata (first 5,001 bytes fetched, HTTP 206) gives `dc:title "Calculus 1"` by "Tom A. Apostol" — this is **Volume I**, not Volume II. **NOT FOUND (wrong volume; text layer also 404).**
- The other advancedsearch hits were Volume I items (`CalculusApostol1`, `apostol-calculusi`, `apostolt.calculus2edvol1`, `tom-apostol-calculus-vol.-1-...`), a Spanish Vol. I, and an unrelated arXiv paper — none is Vol. II.

## 3. Scribd — NO alternative copy found

- Two web searches (general + `site:scribd.com`, 2026-12-03) surfaced only the known blocked doc **89288532** ("Apostol T M Calculus and Linear Algebra Vol 2 (Wiley) (696S)"). No second Scribd document ID for Vol. II appeared in either search.
- Also seen, NOT the book: `cs.appstate.edu/.../Apostol - 8.1-8.14.pdf` — a Chapter 8 excerpt only (university class notes). **NOT FOUND (Scribd alternative).**

## 4. Other public sources — none verifiably complete

- **PDFRoom** (`pdfroom.com/books/tom-m-apostol-calculus-vol-2pdf/9zk2AZVe5PJ`, "696 Pages, 13.02 MB") — **METADATA-ONLY**: the fetched page text shows only pp. 1–10 (title page, preface, Contents through Ch. 2/3) plus the "696 Pages" claim; no evidence of the tail (Ch. 10–15, Index p. 665) was in the fetched text. Outside the brief's two sources (archive.org / Scribd) and not verified to the end — **not recommended as a reading source**; listed here only so the next scout does not re-discover it as if it were verified.
- **1library.net** (same 696-page / 13.02 MB PDF, "Download now") — same-file mirror of the PDFRoom file; not opened/verified, same METADATA-ONLY status by association.
- **Google Books** (id `uiPvAAAAMAAJ`, 2nd ed., Michigan scan, digitised 4 Feb 2010) — contents listing only in the search index; no full view evidenced for this in-copyright 1969 title. **Not a complete source.**

## Counts

| Category | Count |
|---|---|
| Candidates examined | 5 |
| READABLE (complete, verified to the end) | 1 — Spanish edition, archive.org (Candidate A) |
| READABLE in English | 0 |
| NOT FOUND / inaccessible / wrong volume | 3 (dark Libgen item; ApostolCalculusIngles = Vol. I; no Scribd alternative) |
| METADATA-ONLY | 1 (PDFRoom mirror; tail unverified) |
| HTTP 429 encountered | 0 — none in any search, metadata call, or download this round |

## Method / pauses (per brief)

- 300 s start delay observed before the first search/open; ~45 s gaps between all fetches/opens thereafter (sleep 45 before each curl / browser.open).
- Hard-stop rule: no 429 appeared, so no stop was triggered.
- Only text layers / metadata were fetched, to /tmp, for verification (`apostol_vol2_spa_djvu.txt`, `ApostolCalculusIngles_djvu.txt` [404 page], `ingles_head.bin`, `darklibgen_head2.bin`); the full book PDFs were NOT downloaded. No lesson was written, no reader assigned, nothing uploaded, nothing bought or borrowed.

## Recommendation (for the coordinator)

1. **If a Spanish-reading worker is acceptable:** unblock → assign a verify-first reader to Candidate A (`calculus-tom-m-apostol-volumen-2-2da-edicion`, `_djvu.txt`, 1,468,794 bytes / 61,747 lines). The reader must still confirm the end of the book in the reader (last chapter + Index) before counting, per standing rules — the text-layer evidence above is strong but the reader's own end-check is the gate. The lesson must record that it was taught from the **Spanish 2nd edition** (language: spa), not the English original.
2. **If the track requires the English original:** the book stays BLOCKED — no complete English copy was found in open sources this round (the one English archive.org scan is dark/inaccessible; Scribd has only the truncated doc 89288532). Next step would be a Scribd internal-search check by the parent for an unindexed upload, or a fresh scout after a delay.
3. Do NOT re-assign doc 89288532, the dark Libgen item, or `ApostolCalculusIngles` (Vol. I) for Vol. II.
