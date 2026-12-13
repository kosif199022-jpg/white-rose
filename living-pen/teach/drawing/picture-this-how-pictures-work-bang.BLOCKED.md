# BLOCKED — Picture This: How Pictures Work — Molly Bang

**Book:** Picture This: How Pictures Work — Molly Bang (SeaStar Books, 2000;
revised and expanded 25th anniversary edition, Chronicle Books, 2016, 152 pp.;
ISBN-13 978-1-4571-5422-0 for the 2016 ebook; 2000 edition ISBN 978-1-58717-030-0)
**Owner canon:** #56, DRAWING-100 track, Wave 10.
**Worker:** W10-31, Wave 10 (DRAWING-100 track), 2026-12-03
**Worker verdict: UNREAD / BLOCKED — no lesson delivered (full-read rule; partial reads count for nothing).**

## Why it is blocked

No complete, readable copy of this book is reachable through any channel
available to this worker:

- **Scribd** — no document for the book itself exists on Scribd. Three
  searches (`browser.search`, general + `site:scribd.com` + quoted-title
  variants) returned only documents that *cite* the book: a BA English
  syllabus (Scribd doc 583758213, which lists Bang pp. 1–50 as a reading),
  "Political Illustration" (doc 900189339), "Understanding Narrative Art
  Techniques" (doc 836392520) and "Mastering Composition for Comic Art"
  (doc 688065930). A direct `browser.open` of the Scribd search page was
  rejected upstream (HTTP 406) and was not retried. No Scribd doc ID for
  the book was found anywhere, so there is nothing to read in the Scribd
  reader and no 429 was hit.
- **archive.org** — two items exist, but BOTH are access-restricted
  (controlled digital lending, `access-restricted-item: true`):
  - `picturethishowpi0000bang` — "Picture this : how pictures work"
    (SeaStar Books, 2000, 102 scanned pages). The public file list shows
    `picturethishowpi0000bang_djvu.txt` (DjVuTXT, 68,849 bytes), but
    downloading it returns **HTTP 401 Authorization Required** (nginx).
    The `_hocr_searchtext.txt.gz` endpoint returns HTTP 302. The PDF/EPUB
    are lending-encrypted (`_lcpdf`, `_encrypted.pdf`, `_lcp.epub`).
  - `picturethisperce0000bang` — "Picture this : perception & composition"
    (the 1991 first edition, Little, Brown). Also access-restricted; its
    `_djvu.txt` download returns an "Item not available" page.
  - The 401 HTML error page briefly downloaded as
    `picture_this_how_pictures_work_bang_djvu.txt` was deleted; it was not
    book text (SHA-256 of the error page:
    9371176869a945e2958e43b349397210a1b72b83f11c67e02e0be1f950254ef2).
- **Google Books** — edition `f3QkDAAAQBAJ` (2016, 152 pp.) offers a
  **26-page preview only**; the `browser.open` text fetch serves metadata
  and the publisher's blurb, not the preview pages. Not a full read.
- **Google Drive (user's books collection)** — searched 2026-12-03:
  `name contains 'Picture This'` → no files; `fullText contains
  'How Pictures Work'` → only unrelated files (skill docs, Safari PDFs).
  No copy of the book is in Drive.
- **Web summaries are NOT the book.** Full secondary decks exist
  (slidetodoc "Picture This How Pictures Work: A Companion to Molly Bang's
  Book", 49 slides; slideshare "Picture This", 15 slides; a class PPT
  hosted on padlet-uploads). They summarise the book's argument and list
  its 10 (2000 edition) / 12 (2016 edition) principles, but reading a
  summary is not reading the book, so no lesson was written from them.

No 429 was hit on any source; this is an access restriction, not a rate
limit. The 30-second stagger before the first Scribd fetch was observed.

## Exactly what WAS read

Nothing of the book's own text. What was verified instead:

| Source | Coverage |
|---|---|
| Scribd search (3 queries) | No book document exists; only citing documents found (listed above) |
| archive.org metadata for `picturethishowpi0000bang` | FULL file list read: 2000 SeaStar edition, 102 pages, restricted; `_djvu.txt` 401 |
| archive.org metadata for `picturethisperce0000bang` | 1991 edition, restricted; `_djvu.txt` unavailable |
| Google Books edition `f3QkDAAAQBAJ` | Metadata only: 2016 Chronicle edition, 152 pp., ISBN 9781452154220, 26-page preview |
| Google Drive search | No copy found |
| Secondary decks (search snippets only) | Confirmed the book's structure: Little Red Riding Hood built from triangles/rectangles in 4 colours (red, black, white, lavender/purple); 10 principles in the 2000 edition (horizontal calm, vertical energy, diagonal tension, upper-half freedom vs lower-half threat, centre of attention, light backgrounds safer, pointed vs rounded shapes, larger = stronger, colour association stronger than shape association, contrast enables seeing); 2016 edition adds a chapter deconstructing four compositions from *When Sophie Gets Angry* and experiments |

First line of book text read: none. Last line of book text read: none.
**Pages of the book read in full: 0 of 152 (2016 ed.) / 0 of 102 scans (2000 ed.).**

## Book structure (from publisher + secondary sources, for the resume worker)

1. Building the picture step by step: Little Red Riding Hood as a red
   triangle; the mother as a larger, rounded, purple triangle; the basket
   (black); the forest (triangles, then plump piled triangles, then long
   vertical trunk rectangles); depth by placing thinner bases higher;
   shrinking and repositioning Red Riding Hood; tilting the trees; the wolf.
2. The principles (2000 edition, 10 numbered; 2016 edition, 12): shape
   orientation and gravity (horizontal / vertical / diagonal); placement
   (upper vs lower half, centre vs edges/corners); background light vs
   dark; pointed vs curved shapes; size = strength; colour association;
   contrast; space (isolation, movement through gaps, overlap, depth).
3. 2016 edition only: deconstruction of four full-colour compositions
   from *When Sophie Gets Angry—Really, Really Angry…* and reader
   experiments at the end.

## What would unblock it

- A **live-browser Scribd/Everand search and read** with the owner's
  active Scribd subscription (active until Dec 30, 2026): the book may be
  findable inside the Scribd reader's own search even though web search
  finds no public doc page. If found, read the full text layer in
  sequential windows (152 pp., 2016 ed.) or visually page by page.
- OR an **archive.org borrow** of `picturethishowpi0000bang` (2000 ed.,
  102 scans) or `picturethisperce0000bang` (1991 ed.) through a logged-in
  archive.org account with an available lending copy, read visually page
  by page — the text files are locked behind the lending wall, so the
  text-fetch route cannot work.
- OR a copy uploaded by the owner to the "Books for Muse" Drive folder
  (checked 2026-12-03: not there).
- OR a different complete copy with an intact text layer (another Scribd
  upload of the same ISBN, or a clean EPUB/PDF text layer).

Do NOT re-assign the text-fetch route expecting a full read: Scribd has
no public doc page for this title, both archive.org `_djvu.txt` files are
401/unavailable, and Google Books serves only a 26-page preview. A
browser-capable worker (or the parent agent's live browser) is required.
Resume point for that worker: page 1 — nothing of the book has been read.

## Counts

- Rules written: 0 (blocked — no partial lesson)
- Exercises: 0
- Lesson file: NOT created (`teach/drawing/picture-this-how-pictures-work-bang.md` does not exist)
- Code file: NOT created (`teach/drawing/picture_this_how_pictures_work_bang.py` does not exist)
- Figures: none
- No existing lesson for this book was found in `teach/drawing/` or
  `teach/scribd/` before starting (checked 2026-12-03); no file references
  this book anywhere under `teach/`.
