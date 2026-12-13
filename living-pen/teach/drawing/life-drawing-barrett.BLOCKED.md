# Robert Barrett, *Life Drawing: How to Portray the Figure with Accuracy and Expression* — BLOCKED / UNREAD LOG (NOT a completed lesson)

**Status: BLOCKED — served text layer is front matter only. No lesson file was
written, per the full-read rule (partial reads do not count as completed
lessons). No rules, exercises or demo were produced.**

Worker: W10-07 (Wave 10, DRAWING-100 track, owner canon #16). Date: 2026-12-03.

## Source

| Item | Detail |
|---|---|
| Book | Robert Barrett, *Life Drawing: How to Portray the Figure with Accuracy and Expression* (North Light Books, Cincinnati, 1st ed. 2008; paperback 2013; 160 pages; ISBN-13 978-1-58180-979-4 hardcover, 978-1-60061-646-4 EPUB) |
| Scribd | doc 766607325 — https://www.scribd.com/document/766607325/Life-Drawing-How-To-Portray-The-Figure-With-Accuracy-And-Expression |
| Everand | same ID 766607325 — https://www.everand.com/book/766607325/Life-Drawing-How-To-Portray-The-Figure-With-Accuracy-And-Expression |
| Size as served | 244 lines (browser_open page id 645829132627470198), identical on two fetches |
| Book length | 160 pages (159 pp. + index, per library records) |

## What was read (2026-12-03, via browser.open, ~45 s gaps)

- Stagger: 180 s wait before the first Scribd fetch (observed).
- Fetch 1 (Everand URL, verbatim from search): L0–L244.
- Fetch 2 (Scribd document URL, same ID): L0–L244 — identical text, same
  cached crawl (2026-12-03 06:20 UTC).
- Fetch 3 (Scribd document URL again, after a 50 s gap): L0–L244 — identical
  again, crawl still 06:20 UTC. No 429 was encountered at any point; this is
  a preview cap, not a quota stop.
- Total read: lines 0–244 of 244 served. No gaps in the served text.

## Where the text stops — the blocker

- **Last real book content: L227–L231** — the heading "Foreword" and the
  image marker "JAMISON" (the foreword's opening illustration caption).
  The foreword's body text is never served.
- L233–L244 is Scribd "Rating / Additional Details" metadata — **not book
  text** and not usable as a lesson source.
- The served text covers only: title page / frontispiece ("REPOSE",
  Nupastel on paper, Collection of Brian and Ruth Arnst), copyright page
  (L16–L71), About the Author (L73–L103), Acknowledgments (L107–L149),
  Dedication (L151–L153), and the Table of Contents (L155–L225).
- The book's instructional core was **never served at all** — not one line
  of body text from the Foreword, Introduction, or any of the 14 chapters:
  - Foreword; Introduction
  - 1: Studio Lighting and Materials
  - 2: Gesture Drawing
  - 3: Constructing the Figure
  - 4: Proportion
  - 5: Mapping, Measuring, Gridding
  - 6: Design Anatomy
  - 7: Human Anatomy
  - 8: The Face, Hands and Feet
  - 9: Light and Shadow
  - 10: Drapery
  - 11: Edges
  - 12: Atmospheric Perspective
  - 13: Center of Interest
  - 14: The Sketchbook
  - Gallery; Index
- Cause: this Scribd entry is an EPUB ebook, not an uploaded PDF with a
  full text layer. The text fetcher only exposes the free preview (front
  matter through the Foreword heading); the chapter text lives behind the
  JavaScript reader and is not served to the crawler. Re-fetching does not
  help — the crawl is cached and identical.

## What WAS read (usable as orientation for a completion worker only)

- Full Table of Contents with the publisher's one-line tagline per chapter
  (L155–L225) — the chapter list above, verbatim in structure.
- Acknowledgments (L107–L149): Barrett's teacher Alvin Gittins (University
  of Utah, late 1960s) and his thesis — an idea for a drawing fails if the
  artist lacks the technical skill to give it authority; "art that was
  different for the sake of difference failed ultimately to hide its
  mediocrity"; drawing as an act of discrimination that teaches discernment
  as a way of thinking and a way of life; "talent without skills,
  inspiration without knowledge, and creativity without technique count for
  little but lost potential."
- About the Author (L73–L103): professor of visual arts at Brigham Young
  University (Provo, Utah); BFA University of Utah, MA/MFA University of
  Iowa; Karl G. Maeser teaching (1995) and research (2004) awards.
- Bibliographic facts: North Light Books / F+W Publications, 4700 East
  Galbraith Road, Cincinnati, Ohio 45236; edited by Kelly C. Messerly,
  designed by Wendy Dunning; first edition 2008.
- External corroboration (search results, not book text): the book is
  160 pages; a July 2008 review in *The Artist's and Illustrator's* singles
  out the chapter on hard and soft edges ("worth the cover price alone") and
  a seven-step charcoal portrait demonstration; Barrett's constructive
  approach is compared to Walt Reed's *The Figure*. An ArtistsNetwork
  article (May 2009, *The Artist's Magazine*) excerpts the
  constructing-the-figure material — geometric shapes, midlines, "drawing
  through", moving from the known to the unknown. None of this is a
  substitute for reading the book.

## What was NOT read

- All body text of the Foreword, Introduction and chapters 1–14
  (pp. ~10–159) — the entire teaching content of the book.
- All book illustrations, demonstrations, plates and the Gallery
  (only two captions were served: "REPOSE" and "DEAN", both Nupastel).
- The index.

## Other sources checked

- **archive.org:** searched (web search, 2026-12-03) — no
  archive.org/details item for this book was found; Open Library lists the
  2013 edition (OL27153561M) as "currently unavailable". No full-text or
  djvu.txt copy located. A completion worker may re-check, but nothing was
  found in this pass.
- **Google Books / Google Play:** no full-text preview surfaced in search;
  only store listings.
- **Piracy / "free ebook" sites:** several firebaseapp "free PDF download"
  pages appeared in search results. They were **not opened and not used** —
  the brief forbids bulk-downloading commercial books, and those sources
  are not a legitimate reading route for this program.
- No duplicate lesson exists: `teach/drawing/` and `teach/scribd/` were
  checked before reading; no Barrett lesson or log existed.

## Recommendation for completion

Same failure mode class as Simblet (doc 736994949) and Tom Fox
(blocked-pending): the document resolves and opens, but the served text
stops before the teaching begins. The only honest completion route is a
**live-browser visual read of the Scribd reader** (parent agent's browser,
logged-in subscription — the route the program already uses for
JS-gated books), chapter by chapter through the Index (p. 159/160),
or another legitimate full-text source if one appears. Do not count this
book in any completed-lesson total until then. Do not build a lesson from
the front matter, the contents taglines, the review, or the ArtistsNetwork
excerpt: the full-read rule bars partial lessons, and the read portion
contains no instructional content to teach from.
