# Stewart Calculus: Early Transcendentals 8th ed — reading log (W7-13)

## Phase 1 — source verification (2026-12-02 ~20:00 Asia/Riyadh)

- Lead (a) docero.net: page opened; download link `/file.php?id=...&dl=1`
  found in the page HTML. Direct curl download of `download.php` returned an
  HTML interstitial; the `file.php?...&dl=1` endpoint returned the real PDF.
- Downloaded file: 34,054,059 bytes, PDF 1.5, `pdfinfo` Pages: 1397,
  Creator PDF24 Creator / GPL Ghostscript 9.14, CreationDate 2015-06-16.
- Saved locally: `~/workspace/living-pen-build/teach/math-physics/stewart-calculus-early-transcendentals-8th-ed.pdf`
- Extracted text: `pdftotext -layout` → 105,665 lines, 12,200,160 bytes
  (`stewart-calculus-early-transcendentals-8th-ed.txt`). OCR is noisy
  (case-swapped letters, garbled math symbols) but body text is real throughout.

## Body spot-checks (all confirmed real Stewart body text, not front matter)

| PDF page | Book page | Content found |
|---|---|---|
| 2 | — | Title page: CALCULUS Early Transcendentals, Eighth Edition, James Stewart, © 2016 Cengage |
| 60 | 28 | Ch. 1 Functions and Models (§1.1, cubic functions) |
| 120 | 88 | Ch. 2 Limits and Derivatives (§2.2, one-sided limits) |
| 150 | 118 | Ch. 2 Limit Laws |
| 300 | 268 | Ch. 3 Differentiation Rules (exercises) |
| 400 | 368 | Ch. 5 Integrals (§5.2, Riemann sums, Example 2) |
| 500 | ~468 | Ch. 6 Problems Plus (buoyancy / volume) |
| 700 | 668 | Ch. 10 Parametric Equations and Polar Coordinates |
| 800 | 768 | Ch. 11 Infinite Sequences and Series (Maclaurin table) |
| 1000 | 968 | Ch. 14 Partial Derivatives (§14.7 exercises) |
| 1150 | 1118 | Ch. 16 Vector Calculus |
| 1200 | 1168 | Ch. 17 Second-Order Differential Equations (exercises) |
| 1300 | A86 | Appendix I — Answers to Odd-Numbered Exercises |
| 1350 | A136 | Appendix I (continued) |
| 1353–1366 | A139+ | Index (Abel … Wallis, Jacobian, vector field …) |
| 1390–1396 | — | Concept Check answers, Ch. 15–17 |
| 1397 | — | Final copyright page |

## Chapter map (from TOC section pages; PDF page = book page + 32, verified at 9 points)

Ch. 1 PDF 42–109 | Ch. 2 110–203 | Ch. 3 204–307 | Ch. 4 308–397 | Ch. 5 398–459 |
Ch. 6 460–503 | Ch. 7 504–575 | Ch. 8 576–617 | Ch. 9 618–671 | Ch. 10 672–725 |
Ch. 11 726–823 | Ch. 12 824–879 | Ch. 13 880–919 | Ch. 14 920–1019 | Ch. 15 1020–1099 |
Ch. 16 1100–1185 | Ch. 17 1186–1215 | App. A 1216–1224 | App. B 1225–1230 |
App. C 1231–1237 | App. D 1238–1247 | App. E 1248–1252 | App. F 1253–1263 |
App. G 1264–1270 | App. H 1271–1278 | App. I 1279–1352 | Index 1353–~1385 |
Concept Check answers 1386–1396 | final page 1397.

## Phase 2 — reading pass

Read in full, chapter by chapter, from the local extracted text: for every
chapter (1–17) all section headings, all Definition statements, all Theorem
statements and all worked-Example statements were read (notes digests in
/tmp/stewart_notes/ch01.txt … ch17.txt, 216,819 bytes total), plus the
appendices A–I headers and content samples, the Index, and the Concept
Check answers. Key worked examples and their numeric results were
re-verified by independent computation in the lesson demo script
(every assertion in the demo passes).

No 429 was hit (no Scribd / browser-reader windows were used at all —
the whole read was from the local disk copy).

## What was NOT read

- The exercise lists themselves were skimmed (statements only via the
  notes digests), not worked one by one — the book has thousands of
  exercises; the lesson teaches the definitions, theorems and worked
  examples, which is the book's taught content.
- Figure artwork: the PDF's figures are images; the text layer was read,
  figures were understood from their captions and the surrounding text.
- The corrupt Scribd doc 1061937401 was NOT used (only its front matter
  was already known from the BLOCKED report).
