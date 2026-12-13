# BLOCKED — Botanical Drawing in Color — Wendy Hollender

**Book:** Botanical Drawing in Color: A Basic Guide to Mastering Realistic Form and Naturalistic Color — Wendy Hollender (Watson-Guptill, 2010; paperback, 144 pp.)
**Owner canon:** #67, DRAWING-100 track, Wave 10.
**Worker:** W10-41, Wave 10 (DRAWING-100 track), 2026-12-03
**Worker verdict: UNREAD / BLOCKED — no lesson delivered (full-read rule; partial reads count for nothing).**

## Why it is blocked

No readable full copy of this book is reachable from this worker:

- **Scribd — no document found, and no live-browser access.** Three public
  web searches ("Wendy Hollender Botanical Drawing in Color Scribd",
  "archive.org Botanical Drawing in Color Wendy Hollender",
  "\"Botanical Drawing in Color\" Hollender scribd.com document", plus a
  fourth "scribd.com \"Botanical Drawing in Color\" Hollender") returned
  library catalogues, reviews, the author's own book pages and best-book
  lists — **no Scribd document link or doc ID for this title anywhere**.
  As a subagent I have no live browser, so I cannot run the Scribd reader
  search myself even if a copy exists there; a Scribd URL cannot be guessed.
  It is therefore NOT established whether Scribd holds this book at all.
  No 429 was hit; this is a discovery/access limit, not a rate limit.
- **archive.org — item EXISTS but is lending-locked.** Item
  `botanicaldrawing0000holl` ("Botanical drawing in color : a basic guide
  to mastering realistic form and naturalistic color", Hollender, Wendy,
  2010, New York : Watson-Guptill Publications, 150 leaves) was found via
  the archive.org advancedsearch API (numFound 1) and its metadata confirms
  the correct book. But every text route returns an authorization error:
  `botanicaldrawing0000holl_djvu.txt` → **HTTP 401** (172-byte nginx
  "401 Authorization Required" page, via both
  `archive.org/download/...` and the `dn720405.ca.archive.org` redirect
  target); `botanicaldrawing0000holl_djvu.xml` → **401**;
  `botanicaldrawing0000holl_hocr_searchtext.txt.gz` → **401**;
  `botanicaldrawing0000holl_page_numbers.json` → **401**;
  page images (`page/n10.jpg`, `page/n10_w1000.jpg`) → **HTTP 403**;
  `BookReaderPreview.php` → **404**. The full-text stream page
  (`archive.org/stream/botanicaldrawing0000holl/botanicaldrawing0000holl_djvu.txt`)
  returns only a 143,490-byte HTML shell with an empty text container — no
  book text embedded. The item is a controlled-digital-lending (borrow-only)
  scan, and **borrowing is explicitly forbidden by this task**
  ("Do NOT buy, borrow, or bulk-download commercial books"), so the loan
  route was not attempted and must not be attempted by a re-assigned worker
  under the same orders.
- **User's Google Drive — no copy.** Drive name searches for "Hollender"
  and "Botanical"/"botanical" returned zero files; a fullText search for
  "Botanical Drawing in Color" returned only five unrelated files (a
  Midjourney prompts PDF, a design-system markdown, two Red Rose patch
  zips, a decision-making ebook). The book is not in the user's Drive
  books collection.
- **Open Library — no readable edition.** Work `/works/OL13820070W`
  ("Botanical drawing in color"), `ebook_access: printdisabled`, no
  edition key, no readable copy.
- **Google Books API — no items.** Query
  `intitle:Botanical Drawing in Color inauthor:Hollender` returned zero
  volumes (no preview at all).
- **Local workspace — no copy.** No file matching `*hollender*` or
  `*botanical*drawing*` exists under `~/workspace/` (checked 2026-12-03);
  the only match found during the search was the 172-byte 401 error page
  this worker itself downloaded, which has been deleted.

The 30-second pre-read stagger and the ~45 s gap before the metadata fetch
were observed. No Scribd 429 was encountered because no Scribd read was
ever reached.

## Exactly what WAS read (book text: 0 lines)

| Source | Coverage |
|---|---|
| archive.org metadata for `botanicaldrawing0000holl` | FULL metadata record: title, creator "Hollender, Wendy", date 2010, publisher "New York : Watson-Guptill Publications", 150 leaves, full file list (incl. `_djvu.txt` 238,626 bytes, Text PDF, EPUB — all lending-gated) |
| archive.org stream page shell (143,490 bytes HTML) | Shell only — title in `<title>`, no book text |
| Secondary descriptions (author's site drawbotanical.com/books, botanicalartandartists.com, conceptartempire.com, pencildrawinghub.com) | Book-level facts only: 144 pp., coloured-pencil focus, form first then colour, single-light-source toning, perspective for flowers, plant anatomy, colour theory, step-by-step projects; lesson topics named on the author's site: Measuring in Perspective; Drawing Three Views of a Daisy; Basic Color Theory; Studying a Plant Throughout the Seasons (also "Studying a Tree or Plant Year Round"); Observing and Drawing Under Magnification; Planning a Composition (How to Plan a Composition) |
| Book text (any page, any chapter) | NOT READ — 0 lines. Nothing from the book's own prose, demonstrations or captions was read, so no rules, knowledge or exercises could honestly be written from it |

First line read: none. Last line read: none.

## Book structure (from secondary sources only — NOT from reading the book)

Known only by the author's own lesson list and reviewers' summaries:
Measuring in Perspective · Drawing Three Views of a Daisy · Basic Color
Theory · Studying a Plant Throughout the Seasons · Observing and Drawing
Under Magnification · Planning a Composition — plus, per reviewers,
single-light-source toning, principles of perspective for drawing flowers,
fundamentals of plant anatomy, coloured-pencil techniques and colour theory
of the natural world, art supplies, and step-by-step projects building in
complexity. The chapter order, headings and full contents are NOT known
from any source read; do not treat this list as the contents page.

## What would unblock it

- A **live-browser Scribd search and read with the owner's active Scribd
  subscription** (active until Dec 30, 2026): first establish whether
  Scribd holds this title at all (no doc ID is known — the search must
  start from scratch in the Scribd reader), then read the full text layer
  in sequential windows (144 pp.). A browser-capable worker (or the parent
  agent's live browser) is required; the text-fetch route cannot do it.
- OR a different complete copy with an intact, openly reachable text layer
  (another Scribd upload of the same book, or a clean EPUB/PDF text layer
  outside lending controls).
- NOT a re-run of the archive.org download route: all text files and page
  images on `botanicaldrawing0000holl` are 401/403 without a loan, and
  borrowing is forbidden under current orders — a coordinator decision
  would be needed before any loan-based route is considered.

Do NOT re-assign the text-fetch route expecting a full read: public search
finds no Scribd doc ID, and archive.org serves no readable text for this
item. A browser-capable worker is required. Resume point for that worker:
nothing — 0 lines read; start from the beginning of the book.

## Counts

- Rules written: 0 (blocked — no partial lesson)
- Exercises: 0
- Lesson file: NOT created (`teach/drawing/botanical-drawing-in-color-hollender.md` does not exist)
- Code file: NOT created (`teach/drawing/botanical_drawing_in_color_hollender.py` does not exist)
- Figures: none
- No existing lesson for this book was found in `teach/drawing/` before starting (checked 2026-12-03); no file under `teach/` references `botanicaldrawing0000holl`.
