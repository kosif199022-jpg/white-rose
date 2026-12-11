# RESUME NOTE — Simblet, Anatomy for the Artist (Wave-2 D3) — DEFERRED, RATE LIMIT

**Status:** DEFERRED — rate limit (HTTP 429 from the browser service, 2026-12-02 ~12:47 +03).
**NO lesson file was written.** Do not treat this note as a lesson.

## UPDATE — Wave-6 worker W6-03, 2026-12-02 ~16:50 +03: RESUME READ COMPLETE, BOOK BLOCKED

- Resumed at L811 and read to the end of the served text (L811–L2086, 4
  sequential windows, ~45 s gaps, no 429). Full served text now read: L0–L2086.
- **Verdict: UNREAD / BLOCKED — text layer truncated mid-book.** Last real book
  content is L1957–L2005 (nervous system / brain, Systems pp. ~40–43 of 256).
  L2009–L2081 is Scribd-generated FAQ (not book text); L2082–L2086 metadata.
- The entire instructional core (Bones & Muscles pp. 46–158, Body & Balance
  pp. 160–192, Drawing Classes pp. 194–243, Glossary/Index) is NOT in the
  served text. Same failure mode as Vanderpoel/Hart.
- **No lesson file was written**, per the full-read rule. Full record:
  `~/workspace/living-pen-build/teach/drawing/simblet-anatomy-for-the-artist-partial-read-log.md`
- Completion needs a visual read of the remaining ~213 pages (Scribd page
  images) or another full-text source; doc 346821261 is metadata-only and is
  not a substitute.

## What was verified
- Target doc 346821261 ("Simblet - Anatomy For The Artist PDF", 266 pp, uploaded by
  Paco Marquez Ruiz, 98% useful / 203 votes, 22K views) is the REAL Simblet book,
  but its page fetch returns metadata/recommendations only — no instructional text.
- Alternate upload **doc 736994949** ("Sarah Simblet - Anatomy For The Artist - Ocred",
  70 pp on Scribd) IS the real book with a readable OCR text layer:
  Sarah Simblet, *Anatomy for the Artist*, Dorling Kindersley, first published 2001,
  photography by John Davis, ISBN 0 7513 3441 3.
  URL: https://www.scribd.com/document/736994949/Sarah-Simblet-Anatomy-for-the-Artist-ocred
  Fetched text: **2086 lines** total (browser_open page id 223878368392919933).

## What was actually read (lines 0–811 of 2086, ~39%)
- Front matter, credits, contents (chapters run to p. 256: Structure, Bones & Muscles,
  The Head, Spine, Torso, Shoulder/Arm, Forearm/Hand, Hip/Thigh, Leg/Foot,
  The Body & Balance, Drawing Classes, Transparent Bodies, Skeleton in Perspective…).
- Introduction + "The Art of Anatomy — A Brief History" (pp. ~6–23): Simblet's thesis
  (anatomy as celebration of physicality; art reveals hidden knowledge), Galen,
  Ptolemaic Alexandria, Padua anatomical theatre (1594), Vesalius 1543, Leonardo
  (inside-out layered method, scalpel/pen mirror), Gautier d'Agoty mezzotints,
  medieval bone/muscle/vein-men, body-snatching/resurrectionists, Hunter/Smugglerius,
  Albinus (skeleton-first), Visible Human Project, von Hagens.
- OCR is dirty (broken words, column interleaving) but content is recoverable.

## Resume point
- **Next read: line 811 of 2086** on the same page id / URL (browser_open line_start=811).
- Still unread: the instructional core — Structure/Systems, Bones & Muscles chapters
  (head, spine, torso, arm, hand, hip, leg, foot), The Body & Balance, Poses,
  The Model on Paper, Movement, Masterclasses, Drawing Classes (skeleton, head,
  ribcage, pelvis, hands, feet, perspective), Transparent Bodies, Key Terms/Glossary.
- The wave-1 lesson to avoid duplicating:
  ~/workspace/living-pen-build/teach/scribd/human-anatomy-for-artists-guide.md
  (Dan Gheno article — different source; the Simblet lesson must be built from Simblet).

## Do NOT retry the thumbnail route
- The screenshot-thumbnail pattern (screenshots.scribd.com) was NOT attempted for
  this book — no 403 was hit. It returned 403 for Rinotuna; if a future worker tries
  it here and gets 403, stop that route immediately per task instructions.

## Rate-limit guidance for the next worker
- Reads were sequential with natural pauses; the 429 came on the 3rd consecutive
  browser_open of the same page. Wait a substantial interval before resuming, then
  fetch sequentially with ~10 s pauses. If 429 recurs, stop again and update this note.
