# BLOCKED — James Hill, With Pen and Ink (1913)

**Worker:** W10-219 (Wave 10, archive.org drawing track)
**Date:** 2026-12-03
**Status:** BLOCKED — text layer has two internal gaps; 3 of 21 problems unread. No lesson written, no demo written, nothing counted.

## Source verified

- archive.org identifier: `with-pen-and-ink-by-james-hill`
- Text file (NOT `<id>_djvu.txt`): `With Pen and Ink by James Hill_djvu.txt`
- URL: https://archive.org/download/with-pen-and-ink-by-james-hill/With%20Pen%20and%20Ink%20by%20James%20Hill_djvu.txt
- Local copy: `teach/archive/hill_with_pen_and_ink_djvu.txt`
- Byte size: **83,554** (matches scout expectation exactly)
- SHA-256: `689550f246efff413b18140327a41392b7ddf0b2eecce93e07c4ae9480b6c7f3`
- Lines: **6,093** — read end to end, lines 1–6093
- Metadata API confirms: title "With Pen and Ink by James Hill", creator James Hill, date 1913, public domain by date
- File ends properly (bibliography pp. 79–80, then library stamp `3 9999 05496 709 4`) — NOT end-truncated; the gaps are internal

## Gap A — Sixth Problem entirely missing

- Fifth Problem body ends at **line 2236** (`way of putting the problem.`)
- Garbled page marker at **line 2239** (`[-'<?]`, i.e. p. 26)
- Text resumes at **line 2242** with `SEVENTH PROBLEM`
- Missing: the whole Sixth Problem body (contents p. 28: "To apply outline and black to a figure subject with accessories", plate 6 p. 29) and plate 7 image page (p. 30). Seventh Problem text (p. 31) IS present.
- `grep -i sixth` finds only the contents entry (line 611). No other trace in the file.

## Gap B — tail of Seventeenth Problem + Eighteenth + Nineteenth Problems entirely missing

- Seventeenth Problem's last paragraph is cut **mid-sentence at line 5276**: `It does, however, involve the drawing of a`
- Page marker `[64]` at **line 5279**
- Text resumes at **line 5282** with `TWENTIETH PROBLEM`
- Missing: rest of Problem 17 (pp. 64–66), all of Eighteenth Problem (contents p. 67: "The drawing of buildings", plate 18 p. 69), all of Nineteenth Problem (contents p. 71: "The sketching of figures", plate 19 p. 70) — i.e. pp. 64 (tail) through 72.
- `grep -i eighteenth|nineteenth` finds only the contents entries (lines 719, 726).

## What WAS read in full (lines 1–6093)

Preface, Introduction, Materials (Bristol board, Gillott's 303/404, Esterbrook Bank Pen No. 14, India ink), contents and plate list, Problems 1–5, 7–16, 17 (minus its cut tail), 20–21, and the short book list (pp. 79–80). 18 of 21 problems present; 3 absent.

## OCR-noise caveats (for any future read)

- Word-per-line layout throughout; many garbled words and broken page markers.
- Title page OCR misreads the author as "JAMES HALL" — metadata and spine confirm James Hill.
- Plate-image pages carry no text (only `PLATE n` markers); no plate illustration was viewed as an image in this read.

## Suggested unblock (coordinator decision, NOT attempted)

- The scan itself exists on archive.org: `With Pen and Ink by James Hill_jp2.zip` (27,683,911 bytes) and `_djvu.xml` (1,256,103 bytes) are listed in the item files. The missing pp. 28–30 and 64–72 could be read visually from the page scans, or the gaps checked against the djvu.xml word boxes — a visual-read route like the Proko precedent, to be approved by the coordinator. No bulk download was attempted here.
- Alternative: a different scan/edition of the same 1913 book, if one exists.

## Counts

- Rules: 0 (no lesson written)
- Exercises: 0
- Demo: not written (no exit code, no figures)
- Verbatim max run: not applicable — no lesson text produced
