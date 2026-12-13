# BLOCKED — Keys to Drawing — Bert Dodson

**Book:** Keys to Drawing — Bert Dodson (North Light Books, 1st ed. 1985, 224 pp.; ISBN 0891341137 / 9780891341130; 1990 ed. ISBN 0891343377)
**Owner canon:** #1, TOP PRIORITY — the owner's chosen starting book.
**Worker:** W10-01, Wave 10 (DRAWING-100 track), 2026-12-03
**Worker verdict: UNREAD / BLOCKED — no lesson delivered (full-read rule; partial reads count for nothing).**

## Why it is blocked

Every text-layer copy of this book that is reachable without a live browser is
**corrupt or truncated**. The body text of chapters 2–8 is not readable from any
of them:

- **Scribd doc 983560704** (`Keys-to-Drawing-Copy-1`) — `browser.open` serves
  236 lines total: contents + chapter headings only. The body OCR is destroyed
  (garbled fragments such as `T A m M ■K§|||kH ImmE-m`, `gsessssaEr*`,
  `••SSr^SSSSSF`); no readable body text survives.
- **Scribd doc 409294380** (`Keys-to-Drawing-by-Bert-Dodson-artschoolbd-blogspot-com-pdf`,
  226 pp., 9K views) — `browser.open` serves 908 lines of page chrome
  (recommendations) and **zero lines of book text**.
- **archive.org item `Keys_to_Drawing`** (227 page images, folkscanomy scan,
  ABBYY FineReader 11.0) — the full-text file `Keys_to_Drawing_djvu.txt` is
  only **4,527 bytes / 1,581 lines**, SHA-256
  `26dc431cf5351e32c96e98fe6cf1730436e924d9266fface2cde993ac0d01b70`, and the
  word-level OCR `Keys_to_Drawing_djvu.xml` contains only **479 words for the
  whole 227-page book** — headings and cover blurb only. The OCR run captured
  essentially nothing of the body text; it is not a truncation, it is a
  destroyed text layer.
- **Everand book 769152077** — the ONLY clean readable text found, but it is a
  **truncated preview**: 274 lines total, ending mid-sentence in Project 1-B
  ("Allow at least fifteen minutes for the"). It covers the Introduction and
  Chapter 1 only.
- **Google Books** (`t_dOPgAACAAJ`) — fetch returned HTTP 429; not retried.

No 429 was hit on Scribd or archive.org; this is corruption/truncation of the
available text layers, not a rate limit.

## Exactly what WAS read (clean text, Everand 769152077, lines 0–274 of 274)

| Section | Coverage |
|---|---|
| Introduction (pp. 8–9) | FULL — Danny Kaye anecdote, "trust our eyes", curiosity (scientific vs visual), projects / self-evaluation structure, sequence note |
| Ch. 1 The Drawing Process (pp. 10–~39) | PARTIAL — internal dialogue (critical vs practical), triggering words, look-hold-draw, drawing blind, Project 1-A Feet, restating, seeing vs. knowing, squinting (heading + first lines), "What is it?" (hand end-view), Project 1-B Hand — **text cuts off mid-sentence at "Allow at least fifteen minutes for the"** |
| Ch. 2–8, Conclusion, Bibliography, Index | NOT READ — no clean text exists in any reachable source (see above) |

First line read (Everand L4): "There is a scene in an old Western film in which Danny Kaye, as the hero, is challenged by a dangerous gunslinger to a shootout in the street."
Last line read (Everand L263–264): "Allow at least fifteen minutes for the" — truncated mid-sentence.

## Book structure (from contents pages, all 8 chapters known by heading only)

Introduction p. 8 · 1 The Drawing Process p. 10 · 2 The Artist's Handwriting
p. 40 · 3 Proportions: Taking the Measure of Things p. 70 · 4 The Illusion of
Light p. 102 · 5 The Illusion of Depth · 6 The Illusion of Texture · 7 Pattern
and Design · 8 Drawing and Imagination · Conclusion · Bibliography · Index
p. 223. Advertised: 55 keys, 48 mini-lessons, 8 self-evaluation checklists.

Chapter key-lists known from headings only (no body text): Ch. 1 internalizing
practical dialogue / triggering words / drawing blind / restating / seeing vs.
knowing / individualizing / squinting / shape consciousness / focusing; Ch. 2
separating your two handwritings / freeing your hand / controlling your hand /
copying / emulating / exploring; Ch. 3 sighting / finding the midpoint / using
plumb and level / comparative measurements / foreshortening / intensifying
proportions; Ch. 5 overlapping forms / diminishing sizes / converging lines /
softening edges and contrasts / drawing through / sighting angles / eye level
and vanishing points / drawing ellipses; Ch. 6 articulating and suggesting /
sensing the stroke / repeating and varying / contrasting textures / unifying
textures / shifting strokes for distance; Ch. 8 joining two bags / creative
playing / making the familiar strange / working in sequence / drawing on
diverse sources / exploring themes.

## What would unblock it

- A **live-browser visual read** of the Scribd reader for doc 983560704 or
  doc 409294380 (226 pages, scanned pages — read visually page by page), OR
- A **live-browser visual read** of the archive.org BookReader for item
  `Keys_to_Drawing` (227 page images), OR
- A different complete copy with an intact text layer (another Scribd upload
  of the same ISBN, or a clean EPUB/PDF text layer).

Do NOT re-assign the text-fetch route expecting a full read: the Scribd and
archive.org text layers for this title are destroyed, and the Everand preview
is capped at Chapter 1. A browser-capable worker is required. Resume point
for that worker: Introduction + Chapter 1 (through Project 1-B) already read
in clean text above; start the visual read at Chapter 2, p. 40.

## Counts

- Rules written: 0 (blocked — no partial lesson)
- Exercises: 0
- Lesson file: NOT created (`teach/drawing/keys-to-drawing-dodson.md` does not exist)
- Code file: NOT created (`teach/drawing/keys_to_drawing_dodson.py` does not exist)
- Figures: none
- No existing lesson for this book was found in `teach/drawing/` or `teach/scribd/` before starting (checked 2026-12-03).
