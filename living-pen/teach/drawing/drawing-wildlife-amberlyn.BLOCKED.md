# BLOCKED — Drawing Wildlife — J. C. Amberlyn

**Book:** Drawing Wildlife — J. C. Amberlyn (Watson-Guptill, 2005, 184 pages, ISBN 978-0-8230-2379-0 / 0-8230-2379-6)
**Canon:** owner's DRAWING-100 #64
**Worker verdict (2026-12-03, W10-38): UNREAD / BLOCKED — no lesson delivered (full-read rule; partial reads count for nothing).**
**Lines/pages read in full: 0.**

## What the book is (verified bibliographic facts)

- Publisher: Watson-Guptill, New York, 2005; 184 pages; ISBN 9780823023790.
- Subject: drawing North American mammals in still and action poses; opens with animal anatomy, basic structure and characteristics, and the animal's natural environment, examined through 300+ detailed animal studies.
- Three major groups: carnivores/omnivores (wolves, coyotes, weasels, raccoons, bears), hoofed mammals (deer, elk, moose, caribou, sheep), and small mammals (rabbits, squirrels, mice, beaver, armadillo). No sea creatures.
- Intended for artists with foundational drawing skills (intermediate, not a beginner step-by-step); black-and-white illustrations, one colour mule-deer example.

## Why it is blocked

No readable full copy exists in any source this worker can reach. Each route was tested:

### 1. Scribd — NOT TESTED, cannot be tested by this worker

- Web search (`site:scribd.com`, plus two general searches) finds **no Scribd document for this exact book**. The only Scribd hit is doc 441947238, titled "Animal Drawing: Anatomy and Techniques", a spam upload whose description is a copy of a review-site paragraph about this book — it is not the book.
- The signed-in Scribd reader (account moovb666) requires a live browser. A depth-2 subagent cannot operate a live browser, so no Scribd search/reader attempt was possible from here. **This is the one untested route.**
- No Scribd 429 was hit (no Scribd read was attempted).

### 2. archive.org — EXISTS but lending-restricted, full text NOT downloadable

- Identifier: `drawingwildlife0000ambe` — title "Drawing wildlife", creator "Amberlyn, J. C", date 2005, publisher "New York : Watson-Guptill Publications", ISBN 0823023796, 198 scans.
- Metadata: `access-restricted-item: true`; Open Library work OL8557746W lists `public_scan_b: false` for this item.
- The full-text file exists on the record (`drawingwildlife0000ambe_djvu.txt`, 248,953 bytes) but every download attempt returns **HTTP 401 Authorization Required** (nginx error page, 172 bytes saved and deleted; re-tested with a browser User-Agent, same 401; correct file server `ia800403.us.archive.org`, path `/26/items/drawingwildlife0000ambe/`, returns "Item not available").
- HEAD checks on the other full-text derivatives all return **HTTP 302** (redirect to the borrow/login flow): `drawingwildlife0000ambe_djvu.xml`, `drawingwildlife0000ambe.pdf` (Text PDF, 18,516,125 bytes), `drawingwildlife0000ambe_hocr_searchtext.txt.gz`; page image `page/n9_w1000.jpg` also 302.
- BookReader preview endpoint (`BookReaderPreview.php?id=drawingwildlife0000ambe…`) returns **404 Page not found** — no preview pages are viewable without borrowing.
- Borrowing was **not** attempted: the task forbids buying/borrowing/bulk-downloading commercial books.

### 3. User's Google Drive — not present

- Drive search `name contains 'Amberlyn'` → 0 files; `name contains 'Wildlife'` → 0 files; `fullText contains 'Amberlyn'` → 0 files.
- "Books for Muse" folder (id 1YxhHMX7HsFk2ZIYHiIpX_jrFCYUyd-ym) contains only `Safari.pdf`.

### 4. Other sources checked

- Google Books API (`books/v1/volumes?q=isbn:9780823023790`) → **HTTP 429, quota exceeded, quota limit 0** for this project — no preview obtainable that way.
- Local workspace: no file matching `*amberlyn*` or `*wildlife*` (the 172-byte 401 error page briefly saved as `drawingwildlife0000ambe_djvu.txt` was deleted; nothing remains on disk).
- No bulk download from pirate PDF sites was attempted (forbidden by the task).

## Exactly what was read

- **0 lines, 0 pages of the book.** Only bibliographic metadata, the publisher's description, and review summaries (above) were seen. No rule, exercise, or code was derived from the book's text, and none is claimed.

## What would unblock it

- A full read in the signed-in Scribd reader by an agent that can operate the live browser (parent/coordinator route): search Scribd for "Drawing Wildlife Amberlyn" and read the complete document if a full copy exists there. If Scribd has no full copy either, the book stays BLOCKED.
- Or a genuinely unrestricted full-text copy from another source (e.g. a public-scan archive.org item, or the user uploading their own copy to Drive). Borrowing the restricted archive.org item is forbidden, so do not re-assign archive.org expecting a download — its text layer is 401-locked.
- Do NOT re-run the archive.org download checks expecting a different result: the restriction is item-level (`access-restricted-item: true`), not a transient error.

## Counts

- Rules written: 0 (blocked — no partial lesson)
- Exercises: 0
- Lesson file: NOT created
- Code file: NOT created
- Figures: none
- BLOCKED record: `~/workspace/living-pen-build/teach/drawing/drawing-wildlife-amberlyn.BLOCKED.md` (this file)
