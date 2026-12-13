# BORN & WOLF SCOUT 2 — Principles of Optics, Full-Copy Search (Discovery Report)

- **Date:** 2026-12-03
- **Scout:** W10-SC-BORNWOLF2 (Wave 10, math/physics surge)
- **Coordinator:** e830c261
- **Target:** Max Born & Emil Wolf, *Principles of Optics*, 7th (expanded) ed. (1999) — the highest image-value book of the physics round, currently BLOCKED.
- **Blocked source:** Scribd doc 23494793 — text layer 2,259 lines, cut at ~p. 54 (Ch. 1, §1.6, mid-sentence, mid-word at L2251); Ch. 2–15 entirely absent. Full record: `~/workspace/living-pen-build/teach/math-physics/born-wolf-principles-of-optics.BLOCKED.md`
- **Rule obeyed:** DISCOVERY ONLY — no lesson written, no readers assigned, nothing uploaded, nothing bought, nothing borrowed.

## Method

1. Read the BLOCKED record first.
2. Waited 45 s before the first search/open; ~45 s between openings.
3. `browser.search`: general web + `site:archive.org` + `site:scribd.com/document` queries (7 search rounds) for a complete copy — 7th ed. first, 6th ed. as second choice.
4. `browser.open` on the archive.org advancedsearch API (title + creator query), which returned **5 items**; then opened the metadata record of **all 5 items** one by one.
5. End-check applied per candidate: a candidate counts as READABLE only if its text layer itself was opened and shown to contain the body chapters (interference, diffraction, coherence, Fourier optics, scattering) + index. A title, a contents list, or an intact Ch. 1 is NOT enough — the blocked Scribd copy itself looked "open-verified" on Ch. 1, and only the tail exposed the cut.
6. Direct open attempted on the 7th-ed. `_djvu.txt` file itself to test free readability.

## Counts

| Category | Count |
|---|---|
| archive.org items found (advancedsearch, title + creator) | 5 |
| — of which metadata-opened and checked | 5 / 5 |
| Freely READABLE full copies (text layer opened, body + index verified) | **0** |
| METADATA-ONLY (exists, but text layer locked / paywalled / preview-only) | 8 |
| Alternate Scribd documents found | 0 |
| HTTP 429 errors in the whole round | **0** |

## Verdicts

### A. archive.org — the 7th (expanded) edition exists, but locked

| # | Item | Edition | archive.org identifier | Verdict | Evidence |
|---|---|---|---|---|---|
| A1 | Principles of Optics, CUP 1999, xxxiii + 952 pp., ISBN 0521642221 / 9780521642224 | **7th (expanded) ed. — the wanted edition** | `principlesofopti0006born` — https://archive.org/details/principlesofopti0006born | **METADATA-ONLY (access-restricted / borrow-only)** | Metadata: `access-restricted-item: true`, collections `internetarchivebooks` + `printdisabled`, `imagecount: 878`, scan complete in principle; `_djvu.txt` **exists** (2,262,510 bytes, ABBYY FineReader 11 OCR) but flagged `"private":"true"`, as are the PDF/EPUB/hOCR derivatives. Loans status: `AVAILABLE`, 0 active loans, 32 loans in history. **Direct open of the `_djvu.txt` returned HTTP 403 — access denied.** The metadata `description` lists the full contents (Ch. 1–15 incl. interference, diffraction, coherence, scattering from inhomogeneous media, optics of metals/crystals + 12 appendices + indexes), so the scan is complete — but the body text itself could NOT be opened or end-checked by this scout. No 429. |
| A2 | Principles of Optics, Pergamon 1980, xxvii + 808 pp., ISBN 0080264824 | 6th (corrected) ed. — second choice | `principlesofopti0000born` — https://archive.org/details/principlesofopti0000born | **METADATA-ONLY (access-restricted / borrow-only)** | Metadata: `access-restricted-item: true`, `imagecount: 876`, `_djvu.txt` 1,958,549 bytes `"private":"true"`. **Defects recorded in the item itself:** "Missing pages 789-792; Obscured text back cover"; a user review adds "page 62 blurry, 2 pages missing in index" and advises "use principlesofopti0006born instead". No 429. |
| A3 | Principles of Optics, Pergamon 1959, 803 pp. | 1st ed. | `principlesofopti00born` — https://archive.org/details/principlesofopti00born | **METADATA-ONLY (access-restricted / borrow-only)** | Metadata: `access-restricted-item: true`, `imagecount: 842`, `_djvu.txt` 2,235,892 bytes `"private":"true"`. Oldest edition — predates most of the modern material. No 429. |
| A4 | Principles of Optics, Pergamon 1964 | 2nd ed. | `principlesofopti0000maxb` — https://archive.org/details/principlesofopti0000maxb | **METADATA-ONLY (access-restricted / borrow-only)** | Metadata: `access-restricted-item: true`, `imagecount: 876`, `_djvu.txt` 1,934,518 bytes `"private":"true"`. No 429. |
| A5 | Principles of Optics, Second (Revised) Edition, Pergamon 1964 | 2nd (revised) ed. | `principlesofopti0000born_o7m7` — https://archive.org/details/principlesofopti0000born_o7m7 | **METADATA-ONLY (access-restricted / borrow-only)** | Metadata: `access-restricted-item: true`, `imagecount: 880`, `_djvu.txt` 1,950,471 bytes `"private":"true"`. No 429. |

**Pattern (5/5):** every archive.org copy of this book is an in-copyright controlled-digital-lending item. The full OCR text layer exists for each, but none of it is freely readable — all `_djvu.txt` / PDF / EPUB derivatives are `private:true`. This is a rights restriction, not a missing scan and not a truncation: the 7th-ed. scan (878 images for 952 pp. + front matter) and its metadata contents list cover the whole book.

### B. Scribd — no alternate document

| Search | Result |
|---|---|
| `site:scribd.com/document "Principles of Optics" Born Wolf` | Only mentions inside other documents (syllabi, bibliographies, a Max Born biography doc 818905714) — no copy of the book itself. |
| `"Born-Wolf" OR "Born Wolf" scribd.com doc "Principles of Optics" 1999 952` | Only Google Books hits — no Scribd document. |
| General web searches for the title + Scribd | Same: the only Scribd copy surfaced anywhere is the blocked doc 23494793. |

**Verdict: NO alternate Scribd candidate found.** The blocked doc 23494793 remains the only known Scribd copy, and it is truncated at §1.6.

### C. Other sources — all METADATA-ONLY

| Source | What was checked | Verdict | Evidence |
|---|---|---|---|
| ScienceDirect, 6th ed., Ch. VII (interference) — https://www.sciencedirect.com/science/chapter/monograph/abs/pii/B9780080264820500141 (DOI 10.1016/B978-0-08-026482-0.50014-1) | Page opened directly | **METADATA-ONLY** | Page is 12 lines total: book title, "SIXTH (CORRECTED) EDITION", page range 256–369, chapter title, authors, DOI. No chapter body text — full text is behind access control. One chapter only in any case, not the book. |
| Google Books, id nUHGpfNsGyUC (CUP 1999, 952 pp.) | Search-indexed record | **METADATA-ONLY** | Record itself states "Limited preview - 2000" for the reprint and "No preview available - 1999" for the 7th ed. Contents list visible; body not readable. |
| Google Books, id oV80AAAAIAAJ (CUP Archive 2000, 986 pp.) | Search-indexed record | **METADATA-ONLY** | Contents list + bibliographic data only; no readable body. |
| Cambridge Core, 60th Anniversary Edition chapters (incl. Subject index, pp. 936–952, DOI 10.1017/9781108769914.032) | Search-indexed records | **METADATA-ONLY** | "Get access" / "a preview has been provided" — chapter-level paywall, no full readable text. |
| ebooknetworking / firebaseapp "free PDF" pages | Search-indexed only, **not opened** | **Not a candidate** | Spam/affiliate-style download pages ("Free PDF Downloads", "Read Online ... #53S0FRXTCLU"); no verified full text, no trustworthy provenance. Not counted as a candidate and not recommended. |

## 7th ed. vs 6th ed. — the differences that matter

If the 6th ed. ever becomes the fallback, the reader must know what is missing vs the 7th (expanded) ed. (per CUP/Google Books descriptions and the 7th-ed. metadata contents list):

- **7th-ed.-only new material:** a section on CAT scans (computerised axial tomography); a whole new chapter on **scattering from inhomogeneous media** (Born series, Rytov series, **diffraction tomography**, scattering from periodic potentials, von Laue/Bragg/Ewald treatment); a section on **Rayleigh–Sommerfeld diffraction theory**; interference with **broad-band light** (Wolf shifts / spectral changes from source coherence).
- **6th ed. (1980, 808 pp.)** ends at Ch. 15 "Optics of crystals" in its older form, without the above; it also carries the scan defects noted in A2 (missing pp. 789–792, blurry p. 62, 2 index pages missing).
- The blocked Scribd copy (7th ed.) cuts at §1.6, so it contains **none** of the above either — the 7th-ed.-only chapters are exactly the material no readable copy currently offers.

## Recommendation for the next reader

**No freely READABLE full copy was found. Do NOT assign a text read from any candidate above — none passed the end-check.**

The recommended route, in order:

1. **First choice — archive.org `principlesofopti0006born` (1999, 7th expanded ed.), https://archive.org/details/principlesofopti0006born — BUT only via controlled digital lending:** the scan is complete (878 images; full OCR layer exists, 2,262,510-byte `_djvu.txt`) and the item is currently **AVAILABLE to borrow (0 active loans)**. A reader can only reach the body text by borrowing it — this scout was forbidden to borrow ("لا تستعِر") and did not. **Decision needed from the coordinator/owner:** authorise an archive.org borrow of this item (or supply another lawful full-copy route). Once borrowed, the assigned reader must still do the verify-first end-check (open the tail: Ch. 13–15 + appendices + subject index, pp. ~936–952) before any counting.
2. **Second choice — archive.org `principlesofopti0000born` (1980, 6th corrected ed.)**, same borrow-only condition, and only if the 7th ed. cannot be borrowed: it lacks the 7th-ed.-only chapters listed above and has the recorded scan defects (missing pp. 789–792, blurry p. 62, 2 index pages missing).
3. **Do not use:** the Scribd doc 23494793 (truncated at §1.6); ScienceDirect chapter pages, Google Books previews, Cambridge Core previews (metadata/preview only); the firebaseapp/ebooknetworking "free PDF" pages (unverified spam mirrors).

## Gaps / open questions for the coordinator

- Whether the program authorises archive.org controlled-digital-lending borrows for in-copyright books (this scout did not borrow, per orders). If yes, the 7th-ed. item is borrowable right now.
- Whether a Scribd internal search (signed-in reader) might surface a second upload of the book that general web search does not index — general search found none, but only the parent browser can check Scribd's own search.
- The 60th Anniversary Edition (CUP 2019, reprint of the 7th ed. with a foreword by Sir Peter Knight) exists as a commercial ebook (ISBN 9781108477437) — buying it was out of scope for this scout.

## Notes

- **429:** none appeared in this entire round — no rate-limit stop line. (One HTTP 403 did appear: the direct `_djvu.txt` fetch for the 1999 item — that is an access restriction on a private file, not a rate limit, and it was not retried.)
- **No lesson, no demo, no figures written; PROGRESS.md untouched; nothing uploaded to GitHub.**
- The book is NOT dropped: a complete scan of the wanted edition exists and is borrowable; the blocker is access rights, not availability of a copy.
