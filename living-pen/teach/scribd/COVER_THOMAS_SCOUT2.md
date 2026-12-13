# COVER–THOMAS SCOUT 2 — Elements of Information Theory (Discovery Report)

- **Date:** 2026-12-03
- **Scout:** W10-SC-COVER2 (Wave 10, math/physics surge)
- **Scope:** one blocked book — Thomas M. Cover & Joy A. Thomas, *Elements of Information Theory* — hunt for a COMPLETE readable copy to replace Scribd doc 472858766
- **Rule obeyed:** DISCOVERY ONLY — no lesson written, no reader assigned, nothing uploaded, nothing bought or borrowed.

## The blocked book (background — NOT re-examined, NOT re-assigned)

- Scribd doc **472858766** is BLOCKED per `math-physics/cover-thomas-elements-of-information-theory.BLOCKED.md` (reader W10-436, 2026-12-03): 2,702 lines = title page + copyright (Wiley 1991, ISBN 0-471-06259-6) + Preface (L146–545) + Contents Ch. 1–16 (L546–1077) + List of Figures (L1077–1239) + alphabetical Index (L1240–2702, last line "Zvonkin, A. K., 519"). **No body text of Ch. 1–16 at all** — no entropy definitions, no theorems, no proofs, no problems. The index at the end only proves the body is absent.
- Do NOT re-assign doc 472858766.

## Method

1. Read the BLOCKED record first.
2. **archive.org first:** `advancedsearch.php` title+creator, then title-only; `metadata` for both Cover items; attempted download of both `_djvu.txt` files with `curl -L` and recorded HTTP status + byte counts.
3. **Scribd:** two general searches (`site:scribd.com/document "Elements of Information Theory" Cover Thomas`; `scribd "Elements of Information Theory" Cover Thomas 2nd edition document`); `browser.open` on each solutions-manual doc found, head + tail windows.
4. **Other open sources:** one general web search for a PDF copy (`"Elements of Information Theory" Cover Thomas pdf full text download -scribd`); downloaded + end-checked the KU Leuven FTP copy; HEAD-checked the GitHub raw mirror.
5. **End-check rule applied throughout:** a verdict of READABLE requires a downloaded/opened full text layer with head + middle + tail body confirmed. Never a verdict from a search snippet, a head-only open, or the mere presence of an index.
6. **Stagger:** 30 s wait before the first fetch; ~15–45 s between fetches (one 30 s, one 25 s, one 20 s sleep before successive curl/search calls; 30 s before the solutions-manual tail open). **No HTTP 429 encountered anywhere in this round.** (The two archive.org 401s below are authorization responses, not rate limits.)

## Counts

| Category | Count |
|---|---|
| archive.org items for the title (title+creator search) | 2 |
| archive.org items for the title (title-only search) | 6 (2 Cover + 4 unrelated) |
| Candidates downloaded and end-checked (full text layer) | 2 (2nd-ed PDF, KU Leuven 1st-ed PDF) |
| Candidates open-verified on Scribd (head + tail) | 1 (2nd-ed solutions manual) |
| Candidates head-only on Scribd (fetch window truncated) | 1 (1st-ed solutions manual) |
| Full books READABLE | 1 (2nd edition, archive.org) |
| READABLE but companion (solutions manual, not the book) | 1 (2nd-ed solutions manual, open-verified head + tail) |
| METADATA-ONLY / head-only companion | 1 (1st-ed solutions manual) |
| BLOCKED (front matter + index only, no body) | 1 new (KU Leuven 1st-ed PDF) + the known Scribd 472858766 |
| Partial (single chapter only) | 2 (Ch. 2 excerpts, Columbia + retrolib) |
| Unverified backups (existence confirmed, text layer NOT end-checked) | 2 (GitHub raw 2nd-ed PDF; archive.org business-information-technology zip) |

## Ranked table — candidates

Rank is by teaching value for the Living Pen: a complete readable body first, then companions.

| # | Title / edition | Source | URL / identifier | Verdict | Exact size | Teaching notes |
|---|---|---|---|---|---|---|
| 1 | Elements of Information Theory, **2nd ed.** (2006), 17 chapters | archive.org item `gaodengshuxue2` (multi-book collection item, NOT access-restricted) | https://archive.org/download/gaodengshuxue2/ElementsOfInformationTheory.pdf | **READABLE** | PDF 6,266,136 bytes; 747 pages; extracted text 49,786 lines / 1,213,537 bytes (`wc -l -c`) | Complete body Ch. 1–17 + bibliography. Entropy, AEP, data compression, channel capacity, Gaussian channel, rate distortion, network information theory, portfolio theory, inequalities — all present as body text with definitions, theorems, proofs, problems. **Highly code-able:** entropy/Huffman/channel-capacity computations, Gaussian capacity, rate–distortion, Kelly/portfolio growth. Caveats: (a) printed List of Symbols + Index (pp. 722+) are NOT in this file — the text layer ends at the bibliography (see Evidence); the body is complete, the index is missing. (b) Formula OCR/text-layer noise: summation signs render as control characters in places (e.g. L1523–1527); the reader must cross-check formulas against the page images. |
| 2 | Elements of Information Theory, 2nd ed., **Solutions Manual** (Ch. 1–17, ~400 pp.) | Scribd doc 202341618 | https://www.scribd.com/doc/202341618/397-p-COMPLETE-SOLUTIONS-Elements-of-Information-Theory-2nd-Edition-COMPLETE-solutions-manual-chapters-1-17 | **READABLE (companion)** | 13,971 lines (`browser.open` total) | Full solutions to all 2nd-ed problems, Ch. 1–17, head + tail verified (see Evidence). NOT the book itself — use as the answer key / exercise companion to #1. |
| 3 | Elements of Information Theory, 1st ed., **Solutions Manual** (1992, 197 pp.) | Scribd doc 72796417 (fr.scribd.com) | https://fr.scribd.com/doc/72796417/Solution-Manual-of-Elements-of-Information-Theory | **METADATA-ONLY (companion)** | Fetch returned 142 lines only; doc metadata says 197 pages | Head shows real preface text (L66–104) + contents Ch. 1–16 (L32–64) + errata for the 1st printing. Tail NOT verifiable: the fetch window ends at L142 ("Additional Details") with no body/tail lines. Companion only, and for the 1st edition — do not assign as a lesson source without a reader tail-check. |
| 4 | Elements of Information Theory, **1st ed.** (1991), 16 chapters | KU Leuven FTP mirror | https://ftp.esat.kuleuven.be/pub/SISTA/decock/voor_xander/referenties/Cover%26Thomas/0.pdf | **BLOCKED** | PDF 2,183,185 bytes; 36 pages (`pdfinfo`); extracted text 2,709 lines / 64,858 bytes (`wc -l -c`) | **Same truncation pattern as blocked Scribd doc 472858766:** title + series list + preface (L162–~396) + contents (L397–788) + list of figures (L791–~1126) + index (L1127–2745, last line "Zvonkin, A. K., 519"). NO chapter body. All "Entropy / Huffman / Channel Capacity" hits are contents/index entries only. Do NOT assign. |
| 5 | Elements of Information Theory, 1st ed., **Ch. 2 only** | Columbia Univ. (cs.columbia.edu) | https://www.cs.columbia.edu/~vh/courses/LexicalSemantics/Association/Cover&Thomas-Ch2.pdf | **PARTIAL (Ch. 2 only)** | Not downloaded; search-snippet only | Chapter 2 (entropy, relative entropy, mutual information) only. Not the book. Could serve as a cross-check for the Ch. 2 lesson, nothing more. |
| 6 | Elements of Information Theory, 1st ed., **Ch. 2 only** | retrolib.info | https://retrolib.info/_books_/.uns/_2019-05-21/book.itep.ru/depository/entropy/EntropyThomas-Ch2.pdf | **PARTIAL (Ch. 2 only)** | Not downloaded; search-snippet only | Same Ch. 2 excerpt as #5. Not the book. |
| 7 | Elements of Information Theory, 2nd ed. (mirror of #1) | GitHub raw (camoverride/lit) | https://raw.githubusercontent.com/camoverride/lit/2a4302dcf9bdc702c981ab8f725d89d3413beeab/Elements-of-Information-Theory.pdf | **UNVERIFIED backup** | HEAD: HTTP 200, Content-Length 52,851,768 bytes | Existence + size confirmed by HEAD only. Text layer NOT downloaded or end-checked. Backup if the archive.org copy ever goes away — verify (head + middle + tail) before assigning. |
| 8 | Elements of Information Theory (in a zip) | archive.org item `business-information-technology` | https://archive.org/download/business-information-technology/Business%20information%20technology.zip/_OceanofPDF.com_Elements_of_Information_Theory_-_Thomas_M_Cover.pdf | **UNVERIFIED backup** | Not downloaded (whole-zip download required) | Search-index hit only. Backup at most — do not assign without downloading and end-checking. |

### Not re-assignable (known blocked)

| Title / edition | Source | Verdict |
|---|---|---|
| Elements of Information Theory, 1st ed. (1991) | Scribd doc 472858766 | **BLOCKED** — see BLOCKED record; 2,702 lines, front matter + index only. |

### archive.org lending items (exist, but NOT readable without borrowing)

| Item | Year | Verdict |
|---|---|---|
| `elementsofinform0000cove` (1st ed., 1991) | 1991 | **BLOCKED (borrow-only)** — `access-restricted-item: true`; `_djvu.txt` listed in metadata at 1,100,134 bytes but download returns **HTTP 401, 172 bytes** (7-line nginx "401 Authorization Required" page). The full-text-inside endpoint returns a "Page not found" page for this item. Nothing borrowed (out of scope). |
| `elementsofinform0000cove_l9p7` (1999 printing) | 1999 | **BLOCKED (borrow-only)** — `access-restricted-item: true`; `_djvu.txt` listed at 953,905 bytes; download returns **HTTP 401, 172 bytes**, same 7-line error page. |

## Evidence

### #1 — 2nd-ed PDF, archive.org `gaodengshuxue2` (READABLE)

- Download: `curl -L https://archive.org/download/gaodengshuxue2/ElementsOfInformationTheory.pdf` → **HTTP 200, 6,266,136 bytes**, `PDF document, version 1.6`. (First attempt against `ia801203.us.archive.org` failed with HTTP 000 / 0 bytes; the canonical `archive.org/download/` path succeeded.)
- `pdfinfo`: Title "Elements of Information Theory (Wiley Series in Telecommunications and Signal Processing) (Hardcover)", Author Thomas M. Cover, CreationDate 2006-08-11, **747 pages**.
- `pdftotext` → `/tmp/cover_2nd.txt`: **49,786 lines, 1,213,537 bytes** (`wc -l -c`).
- **Head** (extracted-text L2–60): "ELEMENTS OF / INFORMATION THEORY / Second Edition / THOMAS M. COVER / JOY A. THOMAS / A JOHN WILEY & SONS, INC., PUBLICATION", "Copyright © 2006 by John Wiley & Sons, Inc.", "ISBN-13 978-0-471-24195-9 / ISBN-10 0-471-24195-4", "Q360.C68 2005".
- **Ch. 2 body — entropy definition** (L1521–1533): "Definition The entropy H (X) of a discrete random variable X is defined by … H (X) = − Σ p(x) log p(x). (2.1) … The log is to the base 2 and entropy is expressed in bits. For example, the entropy of a fair coin toss is 1 bit." Followed by Lemma 2.1.1 (L1580–1582, "H (X) ≥ 0") and Lemma 2.1.2 (L1588–1594, base change).
- **Middle — Ch. 9 Gaussian channel body** (L18114–20778 hit range): Ch. 9 heading occurrences run L18114–20778; **Ch. 11 problems body** sampled L29001–29080 (running-difference / large-likelihoods / Fisher-information problems, "PROBLEMS", p. 407); **Ch. 15 network information theory body** (L35679–42417 hit range), sampled L35831–35900: "15.1.1 Single-User Gaussian Channel … Y = X + Z … capacity … 15.1.2 Gaussian Multiple-Access Channel with m Users … Ri < C …".
- **Final chapter — Ch. 17 body** (L46291–46360): "This chapter summarizes and reorganizes the inequalities found throughout this book. … 17.1 BASIC INEQUALITIES OF INFORMATION THEORY … Definition A function f is said to be convex if f (λx1 + (1 − λ)x2 ) ≤ λf (x1 ) + (1 − λ)f (x2 ) (17.1) … Theorem 17.1.1 (Theorem 2.6.2: Jensen's inequality) f (EX) ≤ Ef (X). … Theorem 17.1.2 (Theorem 2.7.1: Log sum inequality) …". Ch. 17 hit range runs L46334–49032.
- **Chapter inventory (all 17 present as body):** Ch. 1 Introduction and Preview (L833–1457); Ch. 2 Entropy… (L1476–4450); Ch. 3 AEP (L4519–5322); Ch. 4 Entropy Rates (L5550–7376); Ch. 5 Data Compression (L7450–12882); Ch. 6 Gambling (L11491–12882); Ch. 7 Channel Capacity (L12937–16791); Ch. 8 Differential Entropy (L16859–18002); Ch. 9 Gaussian Channel (L18114–20778); Ch. 10 Rate Distortion (L20909–24370); Ch. 11 Information Theory and Statistics (L24418–29155); Ch. 12 Maximum Entropy (L29221–30327); Ch. 13 Universal Source Coding (L30423–32974); Ch. 14 Kolmogorov Complexity (L33000–35624); Ch. 15 Network Information Theory (L35679–42417); Ch. 16 Portfolio Theory (L42523–46269); Ch. 17 Inequalities (L46291–49032). Bibliography hits L49134–50585.
- **Tail** (L50543–50585, last non-blank line L50585): bibliography entries [592]–[608], ending "[608] W. H. Zurek (Ed.) Complexity, Entropy and the Physics of Information (Proceedings of the 1988 Workshop …). Addison-Wesley, Reading, MA, 1990." Confirmed by a second extraction of PDF pages 740–747 (printed pp. ~714–721, bibliography). **Caveat:** no "INDEX" or "LIST OF SYMBOLS" heading occurs after L49000, and the text layer ends at bibliography printed p. 721 — the printed book's List of Symbols + Index (pp. 722+) are absent from this file. The body (Ch. 1–17, problems, bibliography) is complete; only the back-matter index is missing. This is the inverse of the blocked Scribd doc and does not affect lesson-writing.

### #2 — 2nd-ed Solutions Manual, Scribd doc 202341618 (READABLE, companion)

- `browser.open` total **13,971 lines**, no 429.
- **Head** (L0–51): "Elements of Information Theory Second Edition Solutions to Problems / Thomas M. Cover Joy A. Thomas October 17, 2006 / COPYRIGHT 2006 …", contents Ch. 1–17 (L8–11), preface L17–34 ("Here we have the solutions to all the problems in the second edition … The solution manual comes to some 400 pages.").
- **Body sample** (L53–74): Ch. 2 Problem 1, coin flips — "Find the entropy H (X) in bits … Solution: (a) … H (X) = 2 bits."
- **Tail** (L13750–13971): Ch. 16 portfolio-theory solutions (universal portfolio, growth-optimal, cost of universality, convex families, pp. 387–390), then "Chapter 17 Inequalities in Information Theory" (L13857) with solutions 1–5 (sum of positive definite matrices, Ky Fan's inequality, convexity of determinant ratios, data processing inequality, Markov chains, pp. 391–394), then Bibliography (L13952–13971) ending "[15] J.A. Storer and T.G. Szymanski. Data compression via textual substitution. J. ACM, 29(4):928–951, 1982." — last line of the document.

### #3 — 1st-ed Solutions Manual, Scribd doc 72796417 (METADATA-ONLY, companion)

- `browser.open` returned **142 lines total**; doc metadata in the fetch: "2K vues, 197 pages", "© Attribution Non-Commercial (BY-NC)".
- **Head only:** contents Ch. 1–16 (L32–64, "1 Introduction 3 … 16 Inequalities in Information Theory"), preface (L66–104: "The problems in the book … were chosen from the problems used during the course at Stanford … In Problem 2.35, the problem should read 'increases' rather than 'decreases'. … Tom Cover / Joy Thomas", dated "February 13, 1992", L30). Fetch window ends at L142 ("Rating: 4.9 (19 ratings)") — **no body or tail lines were returned, so no tail verdict is possible from this fetch.** Companion in any case (solutions, not the book), 1st edition.

### #4 — KU Leuven 1st-ed PDF (BLOCKED — same pattern as Scribd 472858766)

- Download: `curl -L https://ftp.esat.kuleuven.be/pub/SISTA/decock/voor_xander/referenties/Cover%26Thomas/0.pdf` → **HTTP 200, 2,183,185 bytes**; `pdfinfo`: Title "Introduction.pdf", **36 pages**; `pdftotext` → **2,709 lines, 64,858 bytes** (`wc -l -c`).
- **Structure:** title page + Wiley series list (L1–~130) + Preface (L162–~396; "Chapter 2, which is the true first chapter of the subject…" L224; "Chapter 16, on inequalities…" L261) + Contents (L397–788; Ch. 1–16, "Bibliography 510 / List of Symbols 526 / Index 529", L778–788) + List of Figures (L791–~1126) + **Index only** (L1127–2745).
- **Tail** (L2731–2745): "Wyner, A. D., xi, 320, 335, 443, 458, 516, 524, 525 / Yamamoto, H., xi / Yao, A. C., 124, 518 / Yeung, R. W., xi, 458, 511 / Young's inequality, 498, 499 / Zero-error capacity, 222, 223 / Zhang, Z., 457, 525 / Ziv, J., xi, 107, 124, 319, 335, 443, 458, 519, 524, 525. See also Lempel-Ziv coding / Ziv's inequality, 323 / Zurek, W. H., 182, 525 / **Zvonkin, A. K., 519**" — the same final index line as blocked doc 472858766.
- **Body check:** "entropy H (X)" occurs 0 times; the 95 "Entropy", 9 "Huffman", 10 "Channel Capacity", 21 "Gaussian Channel" hits are all contents/index entries (e.g. middle sample L1300–1360 is pure index: "Burg, J. P., 273, 278, 512 … INDEX … Caratheodory, 398 … Chain rule, 16, 21–24 …"). No definitions, theorems, proofs or problems anywhere in the file.

### archive.org lending items (BLOCKED, borrow-only)

- `advancedsearch.php?q=title:(Elements of Information Theory) AND creator:(Cover)` → **numFound 2**: `elementsofinform0000cove` (Cover, T. M., 1938-, 1991) and `elementsofinform0000cove_l9p7` (Cover, T. M., 1938-2012, 1999).
- Metadata for both: `access-restricted-item: true`; collections `internetarchivebooks` (+ `trent_university`, `printdisabled` for the 1991 item).
- `curl -L https://archive.org/download/elementsofinform0000cove/elementsofinform0000cove_djvu.txt` → **HTTP 401, 172 bytes** (7 lines: nginx "401 Authorization Required"). Same for `elementsofinform0000cove_l9p7` (`_djvu.txt` 953,905 bytes in metadata; download **HTTP 401, 172 bytes**). The `fulltext/inside.php` probe for the 1991 item returned a "Page not found" HTML page (4,963 bytes). No borrowing was attempted.

## Negative searches

- archive.org `advancedsearch` title-only (`title:(Elements of Information Theory)`, rows 50) → **numFound 6**: the two Cover items above + 4 unrelated items (an information-seeking-behaviour journal article `infosci-volume-6-issue-1-pages-25-47`; Grinbaum's arXiv quantum-theory paper `arxiv-quant-ph0306079`; `elementsofinform0000unse` "elements of the information theory of atmospheric visibility" (1971); Brukner & Zeilinger arXiv `arxiv-quant-ph0212084`). **No 2nd-edition (2006) lending item exists on archive.org under this title.**
- Scribd general search #1 (`site:scribd.com/document "Elements of Information Theory" Cover Thomas`) → 12 results: the two solutions manuals (#2, #3 above) + 10 documents that merely *cite* Cover & Thomas (syllabi, curricula, a complex-systems survey). **No other full-book Scribd doc surfaced.**
- Scribd general search #2 (`scribd "Elements of Information Theory" Cover Thomas 2nd edition document`) → 7 results: the same two solutions manuals + the archive.org 2nd-ed PDF (#1) + Legimi.de e-book store page (commercial, metadata/contents only) + biblio.com + dsprelated.com (retailer/descriptive pages, not readable copies) + a Patras course handout PDF citing the book. **No other Scribd copy of the book itself surfaced in either search.** (Scribd internal search by the parent may still surface unindexed uploads — exact queries: `Cover Thomas Elements of Information Theory`, `Elements of Information Theory 2nd edition`.)
- General web search for a PDF copy → also surfaced the two Ch. 2-only excerpts (#5 Columbia, #6 retrolib) and the two unverified backups (#7 GitHub raw, #8 archive.org zip). No other complete readable copy surfaced.

## Spam-wrapper correlation note

- **None of the candidates examined in this round carried the "This Book is Available on [Link]" / pay-for-download header**, so the correlation (spam header ↔ corrupt/truncated copies, per the MATH_SCOUT1 §437 correction) could not be tested here — no verdict in this report rests on that header either way.
- **A different correlation DID appear twice:** the front-matter + index-only truncation (title + preface + contents + list of figures + index, zero chapter body) occurs in *both* the blocked Scribd doc 472858766 (2,702 lines) *and* the KU Leuven 1st-ed PDF (2,709 lines, 36 pages), both ending on the identical index line "Zvonkin, A. K., 519". Any future candidate whose text ends on that line, or whose page count is ~36 for a 500+ page book, should be treated as the same truncated file and tail-checked before any readability verdict.

## Recommendation

1. **ASSIGN the 2nd-edition PDF (#1) as the reading source** for the Cover & Thomas lesson: https://archive.org/download/gaodengshuxue2/ElementsOfInformationTheory.pdf — downloaded, open-verified, head + middle + tail body confirmed, all 17 chapters + bibliography present (49,786 lines / 1,213,537 bytes of text, 747 pages). The reader should re-download it from that URL (my local copy is at the ephemeral `/tmp/cover_2nd.pdf`) and work from the PDF text layer, cross-checking garbled formulas against the page images.
2. **Note the edition change:** the blocked source was the 1st edition (16 chapters, Wiley 1991); the readable copy is the **2nd edition (17 chapters, Wiley 2006, ISBN 978-0-471-24195-9)** — reorganised chapters, 200+ new problems, new material on source coding, portfolio theory and feedback capacity. The lesson should follow the 2nd-edition chapter structure (Ch. 1–17) and say so.
3. **Pair with the 2nd-ed solutions manual (#2, Scribd doc 202341618)** as the exercise answer key — open-verified head + tail, 13,971 lines, Ch. 1–17.
4. **Do NOT assign:** Scribd doc 472858766 (blocked), the KU Leuven 0.pdf (blocked, same truncation), the two archive.org lending items (borrow-only; nothing borrowed), the 1st-ed solutions manual doc 72796417 (companion, tail unverified), the Ch. 2-only excerpts, or the two unverified backups (#7, #8) without a fresh head + middle + tail check.
5. **Provenance flag for the coordinator:** the readable PDF lives inside archive.org item `gaodengshuxue2` (title "高等数学2", a user-uploaded multi-book collection item, collections `booksbylanguage_chinese` / `booksbylanguage`, NOT access-restricted), not inside a dedicated Cover & Thomas item; the book itself is in-copyright (Wiley 2006). The lesson must be the Pen's own rules + executed code, in its own words — no verbatim book text — per the standing teaching rules.

## Notes / caveats

- No HTTP 429 was encountered in this round (all fetches, opens and searches succeeded on first attempt except the `ia801203.us.archive.org` direct-host attempt, which failed with HTTP 000 / 0 bytes and was replaced by the canonical `archive.org/download/` path).
- Line counts: `wc -l -c` figures are exact for downloaded files; `browser.open` totals are exact for opened Scribd pages; search-snippet counts are lower bounds only and are not used for any READABLE verdict here.
- No lesson files were written. No files were uploaded. Nothing was bought or borrowed.
