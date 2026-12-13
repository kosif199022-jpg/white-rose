# SERWAY SCOUT 2 — Complete-copy hunt for Serway, Physics for Scientists and Engineers, 3rd ed. (Discovery Report)

- **Date:** 2026-12-03
- **Scout:** W10-SC-SERWAY2 — Wave 10 (coordinator: e830c261)
- **Target:** Raymond A. Serway, *Physics for Scientists and Engineers*, 3rd ed. (updated version) — a COMPLETE replacement for the blocked Scribd doc 617313200, whose text layer stops at Ch. 34.7 (pp. 973–974); Part V (Light and Optics, Ch. 35–38, pp. 984–1093) + Ch. 39–40 + appendices/answers/index (~200 pages) are missing. Full record: `teach/math-physics/serway-physics-scientists-engineers.BLOCKED.md` (read first).
- **Note:** Optics is already covered by the Born & Wolf reader (W10-427, in progress); this copy is wanted for the foundational spine, not for optics alone.
- **Rule obeyed:** DISCOVERY ONLY — no lesson written, no reader assigned, nothing uploaded, nothing bought or borrowed.

## Method

1. Read the BLOCKED record first.
2. Waited 30 s before the first search/open; ~15–45 s between fetches.
3. `browser.search` (general + `site:archive.org/details` + `site:scribd.com/document` queries).
4. archive.org advancedsearch API (title/creator, title+year 1989–1993, ISBN 0-03-096026-6) + metadata API per candidate identifier.
5. Direct download of each candidate `_djvu.txt` and **end-check by grep on the downloaded text**: body of Ch. 35–38 + Ch. 39–40 + answers + index — never title/TOC alone, never the head alone.
6. Verdicts:
   - **READABLE** — full text layer downloaded (HTTP 200) and end-checked: Ch. 35–38 body + Ch. 39–40 body + index all present.
   - **METADATA-ONLY** — the edition/file is proven by metadata but the text layer is not publicly readable (here: borrow-restricted, download 403).
   - **BLOCKED (truncated)** — the known Scribd copy, already judged; cited, not re-opened.

## Counts

| Category | Count |
|---|---|
| Candidates examined | 5 (3 archive.org items + 2 Scribd docs) |
| READABLE, full, end-checked (other editions) | 2 (7th ed., 9th ed. — both archive.org) |
| METADATA-ONLY (exact 3rd ed., borrow-restricted) | 1 (archive.org) |
| BLOCKED / truncated (already judged) | 1 (Scribd 617313200) |
| Previously recorded, not re-verified this round | 1 (Scribd 9th ed. 959246588 — "search excerpt only") |
| HTTP 429 encountered | 0 |

## Ranked table — candidates

| # | Title / edition | Source | Verdict | Text lines | Evidence |
|---|---|---|---|---|---|
| 1 | *Physics for Scientists and Engineers*, 7th ed. (2008), Serway & Jewett | archive.org `physics-for-scientists-7th-ed` — https://archive.org/details/physics-for-scientists-7th-ed — `_djvu.txt` | **READABLE (full, end-checked)** | **175,429 lines / 5,455,167 bytes** (HTTP 200) | Ch. 35 body L115448 (p. 980, "The Nature of Light and the Laws of Geometric Optics") → Ch. 36 L118779 (p. 1010, "Image Formation") → Ch. 37 L123185 (p. 1052, "Interference of Light Waves") → Ch. 38 L126030 (p. 1078, "Diffraction Patterns and Polarization") → Ch. 39 L129673 (p. 1114, "Relativity") → Ch. 40 L134580 (p. 1158, "Introduction to Quantum Physics") → Ch. 41–46 → Answers to Odd-Numbered Problems L168560–L169810 (A-45–A-50) → Index entries to L175052 ("index of refraction, 987, 1019") → ends L175427 (Greek alphabet). |
| 2 | *Physics for Scientists and Engineers with Modern Physics*, 9th ed. (2014), Serway & Jewett | archive.org `physics-for-scientists-and-engineers-with-modern-physics` — https://archive.org/details/physics-for-scientists-and-engineers-with-modern-physics — `_djvu.txt` (collection: opensource) | **READABLE (full, end-checked)** | **197,553 lines / 5,913,728 bytes** (HTTP 200) | Ch. 35 body L130957 (p. 1060, "The Nature of Light and the Principles of Ray Optics") → Ch. 36 L134967 (p. 1092, "Image Formation") → Ch. 37 L139991 (p. 1136, "Wave Optics") → Ch. 38 L143057 (p. 1164, "Diffraction Patterns and Polarization") → Ch. 39 L146866 (p. 1194, "Relativity") → Ch. 40 L151431 (p. 1234, "Introduction to Quantum Physics") → Answers L189116+ → Index L196934–L197332 → ends L197553. |
| 3 | *Physics for scientists & engineers*, **3rd ed., updated version (1992)** — the EXACT edition | archive.org `physicsforscient00serw` — https://archive.org/details/physicsforscient00serw | **METADATA-ONLY** (exact edition, text layer exists but not publicly downloadable) | _djvu.txt listed at 4,381,095 bytes in metadata, 0 bytes actually retrieved | Metadata: creator "Serway, Raymond A", publisher "Philadelphia : Saunders College Pub.", edition "3rd ed., updated version.", description "Includes bibliographical references and index", collections `internetarchivebooks / americana / printdisabled`, `access-restricted-item: true`. Download attempt: `archive.org/download/..._djvu.txt` → HTTP 302 → `ia800505.us.archive.org` → **HTTP 403 "Item not available"** (4,868-byte error page). The retired `fulltext/inside.php` snippet endpoint returns "Page not found", so no snippet-level check of the optics body was possible. No borrow attempted (out of scout scope). |
| 4 | *Physics for Scientists & Engineers*, 3rd ed. updated (Scribd) | Scribd doc 617313200 — https://www.scribd.com/document/617313200/Physics-for-Scientists-Engineers | **BLOCKED — truncated** (already judged; not re-opened) | 98,967 lines (per BLOCKED record) | Last body text Ch. 34.7 (pp. 973–974), then Scribd-generated FAQ to end of layer. Ch. 35–38 appear only in the TOC. See BLOCKED record. Note: the Scribd indexed text itself says "Digitized by the Internet Archive in 2010" — i.e. this upload IS an IA scan, almost certainly the same scan as candidate #3 (`physicsforscient00serw`, the 1992 updated printing). |
| 5 | *Physics for Scientists and Engineers with Modern Physics*, 9th ed. (Scribd) | Scribd doc 959246588 | **Not re-verified this round** (previously recorded "search excerpt only, no body") | — | Cited from the BLOCKED record's recommendation. Superseded by candidate #2 (the same 9th edition, fully readable on archive.org). No Scribd open was spent on it. |

## Differences vs the 3rd edition (for the next reader)

- **7th ed. (candidate #1, recommended):** 46 chapters instead of 40; optics chapters keep the SAME numbers and titles as the 3rd ed. (35 Nature of Light / Geometric Optics, 36 Image Formation, 37 Interference, 38 Diffraction & Polarization); co-author Jewett throughout; modernised constants, problems and pedagogy. Scanned OCR layer with noise (e.g. head renders "FOR SCIENTI", some formulas garbled) — the reader must cross-check formulas against page images, as with other scanned Serway copies.
- **9th ed. (candidate #2, second choice):** also 46 chapters; Ch. 35 retitled "The Nature of Light and the Principles of Ray Optics", Ch. 37 retitled "Wave Optics" (same content family, reorganised); heavier OCR noise at the head ("Saher … Ninth Edition … tay SICS"). Same end-check passed.
- **3rd ed. (candidate #3):** exact edition, but borrow-restricted on archive.org; only usable if the coordinator/owner decides to borrow it (scout did not borrow).

## Negative searches (what does NOT exist)

- archive.org advancedsearch `title:(physics for scientists and engineers) AND creator:(serway)` — 40 hits; no 3rd-edition full book among them (only the 3rd-ed. **study guide** `studyguidewithco0000serw`, 1990, and the instructor's solutions manual `instructorssolut0000unse_g3a9`, 1990).
- archive.org advancedsearch `title:(...) AND year:[1989 TO 1993]` — 11 hits; the Serway hits are the study guide + solutions manual only; the other same-title hits are **Tipler** (1991, Worth) and **Giancoli** (1989, Prentice Hall) — different books, same title.
- ISBN search (`isbn:0030960266`, the 3rd-ed. updated ISBN from the Scribd text) — 2 hits: `physicsforscient00serw` (1992, candidate #3) and an unrelated 2014 item.
- `browser.search` `site:scribd.com/document Serway "third edition"` — the only 3rd-ed. book hit is the blocked doc 617313200 itself; no second Scribd copy of the 3rd edition surfaced.
- Duplicate upload noted but not separately examined: `physics-for-scientists-7th-ed_202601` (appeared in advancedsearch; the verified copy is `physics-for-scientists-7th-ed`).

## Recommendation for the coordinator

- **Assign the 7th-edition archive.org text (candidate #1) as the backbone reader** for the Serway spine: `https://archive.org/download/physics-for-scientists-7th-ed/physics-for-scientists-7th-ed_djvu.txt` (175,429 lines, end-checked complete through Ch. 46 + answers + index). It preserves the 3rd edition's optics chapter numbering (35–38), so lesson mapping against the blocked copy's TOC stays 1-to-1 for Part V.
- Second choice: the 9th-edition archive.org text (candidate #2) — equally complete, but reorganised/retitled in the optics chapters.
- The exact 3rd edition (candidate #3) is NOT assignable as-is: its text layer is borrow-restricted (HTTP 403). If the owner wants the exact edition, that needs an explicit borrow decision — the scout did not borrow.
- No new Scribd copy of the 3rd edition exists in search; do not re-assign doc 617313200.

## Notes / caveats

- **No HTTP 429 anywhere in this round** — all searches, API calls and downloads succeeded or failed on their own merits (the only failure is the 403 on the restricted 3rd-ed. item, which is an access restriction, not a rate limit).
- Line counts above are exact `wc -l` totals of the downloaded `_djvu.txt` files (7th/9th ed.), not search snippets. The 3rd-ed. byte count (4,381,095) is from archive.org file metadata; 0 bytes were actually retrieved.
- Both READABLE copies are scanned OCR layers: formulas may be garbled in places; the teaching reader must verify formulas against the page images (standard scanned-text caveat).
- Local working copies of the two downloaded text layers are in `/tmp/serway_scout2/` (`7th_djvu.txt`, `9th_djvu.txt`) — ephemeral scratch, not part of the deliverable; the canonical sources are the archive.org URLs above.
- No lesson files were written. No readers assigned. Nothing uploaded, bought or borrowed.
