# UNREAD / BLOCKED — Judgment in Managerial Decision Making (8th ed.), Bazerman & Moore

**Status: UNREAD/BLOCKED — local file is corrupted/fake; the book's body text is not in the file.**
**Date checked:** 2026-12-02
**Worker:** wave-5 lesson worker (sprint)

## Book as assigned

- Title: Judgment in Managerial Decision Making, 8th Edition
- Authors: Max H. Bazerman (Harvard Business School), Don A. Moore (UC Berkeley)
- Source file: `~/workspace/books/judgment-managerial-decision-making.pdf` (846,829 bytes, 208 pages, A4)
- Existing extraction: `~/workspace/books/txt/judgment-managerial-decision-making.txt` (2,104 lines)
- Fresh extraction made for this check: `/tmp/jmd_full.txt` (2,390 lines, 29,946 words, via `pdftotext`)

## What IS real in the file (read in full)

- pp. 1–2: a pirate-store sales page ("Ebook PDF Version", $35.00, "578 reviews", QR-code instant access) — not book content.
- pp. 3–4 (printed pp. 1–2): title page + copyright page (Wiley, © 2013, ISBN 978-1-118-06570-9). Real.
- pp. 5–6 (printed p. 5): Table of Contents, real but cut off mid-way — Chapters 1–5 listed (Introduction, Overconfidence, Common Biases, Bounded Awareness, Framing…), then the TOC itself is interleaved with garbage text. Chapters 6+ of the TOC are not present.

## What is WRONG with the body (pp. ~7–208)

1. **The body text is word salad from a different book.** The extracted words are from a 19th-century Project Gutenberg novel (character names Hildebrand, Vernon, Dromore, Ravenglass; Hungarian words: és, hogy, nem, volt, az; repeated "Project Gutenberg" boilerplate — 102 lines mention "Gutenberg" or "Project"). It is not decision-making text.
2. **Zero occurrences of the book's core vocabulary in the whole 208-page extraction:**
   - Kahneman: 0, Tversky: 0, sunk cost: 0, escalation: 0, BATNA: 0, decision tree: 0,
     expected utility: 0, prospect theory: 0, confirmation bias: 0, base rate: 0,
     regression to the mean: 0, endowment: 0, status quo: 0, anchoring: 0, hiring: 0.
   - "Bazerman": 3 and "Moore": 3 — all three hits are on the title/copyright pages only.
   - "overconfidence", "availability", "System 1", "framing", "bounded awareness", "heuristic":
     1–4 hits each, all in the Table of Contents only.
3. **The body text is invisible.** `pdftohtml -xml` shows the body font as `AAAAAA+ArialMT`, size 15, **color `#ffffff`** (white on white). Rendering p. 20 and p. 100 with `pdftoppm` produces visually blank pages (3 KB PNGs, all white). The file has only 7 embedded images total, all on pp. 1–3 — there are no scanned book pages to OCR.
4. **File size confirms it:** 846 KB for a 208-page Wiley textbook is far too small for real content; the bulk is the garbage text layer.

## Conclusion

This local file is a fake/corrupt "ebook PDF version" sold by a pirate store: genuine front matter (title, copyright, partial TOC) wrapped around ~200 pages of invisible, scrambled novel text. **The actual Bazerman & Moore content is not present in this file in any form** — not as text, not as images, not recoverable by re-extraction, un-hiding, or OCR (nothing is visible to OCR).

## Exact stopping point

- Read in full: pp. 1–6 (sales page, title, copyright, partial TOC) + full-text extraction of pp. 7–208 (verified by keyword counts, per-page sampling at pp. 10, 20, 40, 60, 100, 150, 200, 208, and visual render of pp. 20 and 100).
- Stopped at: p. 7 — the first body page — because from there on the file contains no book content at all. No lesson was written, no rules extracted, no demo code written: writing any of those would have meant inventing content or copying it from memory/other sources, which the standing rules forbid.

## What is needed to teach this book

A genuine copy of the book — e.g. a real copy on Scribd (the teaching program's normal source; this task was LOCAL FILE ONLY, so no Scribd read was attempted), a Drive upload of the real book, or a legitimate replacement PDF. Until then this title stays UNREAD/BLOCKED; do not count it toward lesson totals.

*No lesson file `judgment-managerial-decision-making.md` and no `judgment_demo.py` were created, deliberately — a partial/fake lesson must not exist.*
