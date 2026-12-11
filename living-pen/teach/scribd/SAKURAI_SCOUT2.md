# SAKURAI SCOUT 2 — Sakurai, Modern Quantum Mechanics (Discovery Report)

- **Date:** 2026-12-03
- **Scout:** W10-SC-SAKURAI2 — Wave 10, math/physics track (coordinator e830c261)
- **Scope:** ONE blocked book only — find a complete alternative copy. No lesson written, no readers assigned, nothing uploaded, nothing bought or borrowed.
- **Blocked source:** Scribd doc 307799765 — https://www.scribd.com/doc/307799765/Sakurai-Modern-Quantum-Mechanics-pdf — J. J. Sakurai (ed. San Fu Tuan), Modern Quantum Mechanics, revised ed. (Addison-Wesley, 1994; ISBN 0-201-53929-2). Text layer 1,565 lines only, ending mid-sentence at L1560 in the opening of §1.4 (book p. ~20 of ~500); Chapters 1–7 body + appendices + supplements + references + index all absent. Record: `math-physics/sakurai-modern-quantum-mechanics.BLOCKED.md`.
- **Rule obeyed:** DISCOVERY ONLY. End-check (فحص النهاية) applied to every candidate: the text layer itself had to show the chapter bodies (quantum dynamics, angular momentum, symmetry, approximation methods, identical particles, scattering theory, Berry phase) + references + index. A title or table of contents alone was never accepted as READABLE.

## Method

1. `browser.search` (general web search): archive.org first, then revised-edition-specific and Scribd-specific queries — 4 searches.
2. `browser.open` on candidate pages, sequentially, with a 45 s wait before the first search/open and ~45 s pauses between openings, per task instructions.
3. End-checks by `browser.find` inside each opened page (chapter headings, Berry phase, bibliography, index) plus a direct read of the last lines of each fetched text.
4. Verdicts:
   - **READABLE** — full body verified in the fetched text layer: chapters 1–8 (or 1–7 for the revised edition) + references/bibliography + index, with the last line quoted.
   - **مقطوع (truncated)** — the fetched text layer ends mid-book; chapters after the cut-off are absent from the verified text.
   - **METADATA-ONLY** — title/metadata only; no body verified (none in this round — every candidate opened had a real text layer).
   - **Companion / solutions** — real text, but not the book itself.

## Counts

| Category | Count |
|---|---|
| Searches run | 4 |
| Candidate pages opened (incl. one 404 probe) | 4 opens + 3 tail re-reads of already-open pages |
| Candidates READABLE (open-verified, full body + index) | 2 |
| Candidates مقطوع (truncated, by end-check evidence) | 1 |
| Scribd alternative textbook docs found | 0 |
| HTTP 429 encountered | 0 (every fetch succeeded) |

## Ranked table — candidates

Rank is by teaching value for the Living Pen: exactness of edition first, then cleanliness of the text layer, then completeness of the verified body.

| # | Title | Edition | URL | Verdict | Text lines | Teaching notes |
|---|---|---|---|---|---|---|
| 1 | Modern Quantum Mechanics | **3rd ed.** — J. J. Sakurai & Jim Napolitano, Cambridge University Press, 2021. ISBN 978-1-108-47322-4, DOI 10.1017/9781108587280 | https://archive.org/download/modern-quantum-mechanics-j.-j.-sakurai-3rd-edition/Modern%20Quantum%20Mechanics%20-%20J.%20J.%20Sakurai%20-%203rd%20Edition.pdf (archive.org item `modern-quantum-mechanics-j.-j.-sakurai-3rd-edition`) | **READABLE (open-verified)** | **34,006** | Cleanest text layer of the round. Full body verified: Ch 1 Fundamental Concepts; Ch 2 Quantum Dynamics (contents L196–L298); Ch 3 Theory of Angular Momentum (L301); Ch 4 Symmetry in Quantum Mechanics (L457); Ch 5 Approximation Methods incl. §5.6.3 Berry's Phase (L20458) and §5.6.4 Example: Berry's Phase for Spin (L20579); Ch 6 Scattering Theory (heading L22874); Ch 7 Identical Particles (heading L26354, body through L29132); Ch 8 Relativistic Quantum Mechanics (heading L29452); references — e.g. Newton, R. G. (1982). Scattering Theory of Waves and Particles (L33444); index ends L34006: `zero point energy, 468, 487`. **Edition differences vs the blocked revised ed.:** Chapters 6/7 are reordered (scattering first, identical particles second); a new Ch 8 (relativistic QM) and second quantization are added; Berry phase sits in §5.6.3 of Ch 5 rather than in Supplement I; the revised edition's Supplements I (Berry) and II (non-exponential decays) are folded into the main text. The reader must map section numbers when teaching from it. |
| 2 | Modern Quantum Mechanics | **2nd ed.** — J. J. Sakurai & Jim Napolitano, Pearson / Addison-Wesley, 2011. ISBN 978-0-8053-8291-4 | https://epage.pub/doc/modern-quantum-mechanics-sakurai-yz57dz7r1q | **READABLE (open-verified)** | **9,931** | Full body verified: 570 pages, 200,464 words, 11 MB (uploaded 2021-07-06). Contents list Ch 6 Scattering Theory, Ch 7 Identical Particles, Ch 8 Relativistic Quantum Mechanics, Appendices A–C, Bibliography p. 535, Index p. 537 (L100–L153). Body verified: Ch 8 Relativistic Quantum Mechanics heading at L8817; Bibliography at L9485; index entries through the last line L9931: `Zero-point (vacuum) energy, 476 Zeroth-order eigenkets, 316 Zeroth-order energy eigenstates, 377` (index also cites "Berry's Phase for [spin], 351-353" at L9862). **Caveat:** scanned text layer with heavier OCR noise than #1 (e.g. "Stem-Gerlach", "S0(3)", broken spacing in formulas); the teaching reader must verify formulas against the page images. Same chapter order as the 3rd ed. (scattering Ch 6, identical particles Ch 7). Backup if #1 is ever unavailable. |
| 3 | Modern Quantum Mechanics | **Revised ed. (THE blocked edition itself)** — J. J. Sakurai, ed. San Fu Tuan, Addison-Wesley, 1994. ISBN 0-201-53929-2 | https://silo.pub/modern-quantum-mechanics.html | **مقطوع (truncated)** | **1,967** | Exact edition match — title page (L2–L8), CIP data "Rev. ed. … ISBN 0-201-53929-2" (L15–L17), Preface to the Revised Edition describing the three revisions + Supplement I (Berry) + Supplement II (non-exponential decays) (L46–L64), and a full contents list: Ch 1–7 (Ch 6 Identical Particles, Ch 7 Scattering Theory), Appendices A–C, Supplement I, Supplement II, Bibliography, Index (L113–L159). **But the fetched text layer ends mid-§2.6** (Potentials and Gauge Transformations), book p. 131: last content lines L1954–L1960 break off mid-sentence — "The only term with which we have to be careful is eA(x)". Chapters 3–7, the appendices, both supplements, the bibliography and the index are all **absent from the verified text**. `browser.find` for "SCATTERING THEORY" and "Supplement I" returned matches ONLY in the frontmatter/contents (L150, L157), never in the body. **Caveat:** the underlying file behind the page may be complete — only the text layer I could fetch was verifiable, and it stops at §2.6. Do NOT assign from this copy without a parent-browser check of the underlying file. |

## Companion / solutions (not the book itself)

| Title | Note | Scribd URL | Verdict |
|---|---|---|---|
| Problem Solutions for Modern Quantum Mechanics, 3rd Edition (J. J. Sakurai and Jim Napolitano, by Jim Napolitano) | Solutions only; contents Ch 1–8 listed (L14–L21) but the document is the answer key, not the textbook | https://www.scribd.com/document/941801193/Problem-Solutions-for-Modern-Quantum-Mechanics-3rd-Edition-J-J-Sakurai-and-Jim-Napolitano-Jim-Napolitano-Z-Library | READABLE (solutions) — useful as an answer key once the textbook is assigned; not a lesson source alone |
| J. J. Sakurai, Jim J. Napolitano — Instructor's Solutions Manual to Modern Quantum Mechanics (2nd Edition), Pearson (2010) | Solutions manual; chapter-one solutions visible in the search index | https://www.scribd.com/document/327359986/J-J-Sakurai-Jim-J-Napolitano-Instructor-s-Solutions-Manual-to-Modern-Quantum-Mechanics-2nd-Edition-Pearson-2010 | READABLE (solutions) — same note as above |

## Gaps — NOT found

| What was sought | Result |
|---|---|
| archive.org `_djvu.txt` for the 3rd edition | **No such file exists for this item.** Probe of `https://archive.org/download/modern-quantum-mechanics-j.-j.-sakurai-3rd-edition/modern-quantum-mechanics-j.-j.-sakurai-3rd-edition_djvu.txt` returned HTTP 404. The item is a bare user-uploaded PDF; its own embedded text layer (34,006 lines, verified above) is the readable copy. The `_djvu.txt` route is therefore closed for this item — the PDF text is the source to use. |
| archive.org copy of the **1994 revised edition** (Tuan, ISBN 0-201-53929-2) | **Not found.** Two archive.org-targeted searches surfaced only the 3rd-edition PDF (#1 above) and the 1967 *Advanced Quantum Mechanics* (a different book — NOT a candidate). No revised-edition item appeared. |
| Alternative **Scribd** textbook doc (any edition) | **Not found.** Two targeted Scribd searches surfaced only the two solutions manuals above plus syllabi/bibliographies citing the book. No alternative full-textbook Scribd doc was found in general search; the parent may still try Scribd's internal search (`Sakurai Modern Quantum Mechanics`) in the signed-in reader, where unindexed uploads may exist. |
| archive.org *Advanced Quantum Mechanics* (1967) | Different book by the same author (found at `archive.org/stream/advanced-quantum-mechanics-by-j.-j.-sakurai-z-lib.org/`). Excluded — it is not *Modern Quantum Mechanics*. |

## Recommended copy for the next reader

**#1 — archive.org, 3rd edition (Sakurai & Napolitano, CUP 2021), PDF text layer, 34,006 lines.** It is the only candidate that is both fully verified end-to-end (chapters 1–8 + references + index, last line quoted) and hosted on archive.org with a clean digital text layer. The next reader should read from that PDF and note the edition mapping in the lesson's Honesty Note: chapter order 6 = Scattering / 7 = Identical Particles (reversed vs the revised edition), Berry phase at §5.6.3 (not Supplement I), plus the added Ch 8 on relativistic quantum mechanics and second quantization. **Backup:** #2 (epage.pub, 2nd edition, 9,931 lines, also fully verified, noisier OCR). **Do not assign #3 (silo.pub revised edition)** until the parent browser confirms the underlying file is complete — its verified text stops at §2.6, p. 131.

## Text-layer vs scanned-image flag

- **Clean digital text layer (best for teaching):** #1 archive.org 3rd edition (34,006 lines; minor spacing quirks only, e.g. "twentyfirst", "timedependent").
- **Scanned text layer with formula OCR noise (reader must verify formulas against page images):** #2 epage.pub 2nd edition (9,931 lines; "Stem-Gerlach", "S0(3)", broken formula spacing).
- **Truncated text layer (do not use as-is):** #3 silo.pub revised edition (1,967 lines; ends mid-§2.6, p. 131).

## Notes / caveats

- **No HTTP 429 anywhere in this round.** All searches and all four opens (archive.org PDF, the `_djvu.txt` 404 probe, silo.pub, epage.pub) succeeded on first attempt; the 404 was a genuine missing file, not a rate limit. No stop line was triggered.
- The 45 s start delay and ~45 s gaps between openings were observed (sleep 45 before the first search/open and before each subsequent open).
- Line counts from `browser.open` are exact totals of the fetched text ("viewing lines [0–N] of N"); the archive.org PDF page was crawled 2026-07-18, silo.pub crawled 2026-12-03 15:08 UTC (fresh), epage.pub crawled 2026-03-13.
- The blocked Scribd doc 307799765 was NOT re-opened or re-read; its state is taken from `math-physics/sakurai-modern-quantum-mechanics.BLOCKED.md` (W10-431, 2026-12-03).
- No lesson files were written, no readers assigned, nothing uploaded, nothing bought or borrowed. Discovery only.
