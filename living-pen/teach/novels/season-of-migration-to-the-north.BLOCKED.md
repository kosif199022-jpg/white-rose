# UNREAD / BLOCKED — Season of Migration to the North (موسم الهجرة إلى الشمال)

- **Novel:** Season of Migration to the North — Tayeb Salih (الطيب صالح), translated by Denys Johnson-Davies, introduction by Wail S. Hassan.
- **Source:** Scribd document 934360246 — https://www.scribd.com/document/934360246/ (fallback https://www.scribd.com/doc/934360246/ also tried).
- **Date of attempt:** 2026-12-02.
- **Status:** UNREAD / BLOCKED — no partial lesson delivered, per the owner's standing full-read rule.

## What was read

- Lines L0–L370 of the Scribd text extraction, in three sequential `browser.open` windows with ~45-second gaps:
  - Window 1: L0–L236 (front matter, author/translator bios, full introduction by Wail S. Hassan, opening of the novel).
  - Window 2: L236–L344 (end of introduction, opening chapter: narrator's return to Wad Hamid, first meeting with Mustafa Sa'eed).
  - Window 3: L344–L370 (drinking session, Mustafa Sa'eed reciting English poetry, narrator's suspicion).
- No HTTP 429 was hit at any point.

## Exact stop line

- **L370** — the extraction ends mid-sentence, mid-chapter 1, at an unclosed HTML fragment (`i< div>`). The last readable content is the narrator, after the drinking session, convinced something lies behind Mustafa Sa'eed and determined to find it out.

## Why it is blocked

- The Scribd text crawl for this document is capped at **370 lines total** — both URL forms (`/document/934360246/` and `/doc/934360246/`) return the identical 370-line extraction, ending at the same point. The novel itself is far longer (the full Heinemann edition runs to roughly 169 pages); only the front matter, the introduction, and the first few pages of chapter 1 are exposed through this text fetch.
- The scout's "READABLE with full text" verdict describes the Scribd reader (interactive, page-by-page), not this text extraction. The full novel is therefore **not readable in full via `browser.open` in this run** — a live-browser, page-by-page read in the Scribd reader is needed instead.
- The text that WAS exposed is also heavily OCR-garbled in places (dropped letters, mangled words, HTML-attribute leakage in L255–L259), so even the read portion is not clean.

## What was NOT read

- Everything after L370: the rest of chapter 1, all of Mustafa Sa'eed's London story, the trial, Hosna's story, the ending — i.e. essentially the whole novel.
- No lesson file, no rules, no code, no exercises were produced from this partial read.

## Recommended next step

- Assign to a worker with live-browser access to read the document page by page in the Scribd reader (signed in), resuming from the drinking-session scene (early chapter 1), or find an alternate full-text source for this novel.
