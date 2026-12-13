# Sin Identity Verdict — Canon #39 vs Canon #40 (Wave 10, W10-71)

**Date:** 2026-12-03
**Worker:** W10-71 (verification only — no lesson written, no book read in full)
**Question:** Is the counted lesson titled "Facial Expressions: Artist's Guide"
the SAME book as canon #40 "Drawing the Head for Artists", or a DIFFERENT Sin book?

## VERDICT: DIFFERENT

The counted lesson `drawing/sin-facial-expressions-artists-guide.md` and the
canon #40 lesson `drawing/drawing-the-head-for-artists-sin.md` are two
different books by the same author (Oliver Sin), both in Quarto's
"For Artists" series. They are NOT the same book under a different title.
Canon #39 must NOT be marked DONE-duplicate; it stands as its own counted
lesson, and no re-read of #39 is needed on identity grounds.

## Evidence — side by side

| Item | #39 — Facial Expressions (counted lesson) | #40 — Drawing the Head (landed, QA19) |
|---|---|---|
| Full title | *Facial Expressions: Artist's Guide — Techniques for Capturing Emotion and Mood in Portrait and Character Drawings* | *Drawing the Head for Artists: Techniques for Mastering Expressive Portraiture* |
| Author | Oliver Sin | Oliver Sin |
| Publisher / year | Rockport, 2024 (digital edition 2025) | Quarry Books, 2019 |
| ISBN | 978-0-7603-8240-0 | 978-1-63159-692-6 (digital 978-1-63159-693-3) |
| Pages | Lesson says ~180 pp. (Scribd text layer 4,078 lines); publisher listings say 160 pp. | 160 pp. (lesson text 1,954 lines) |
| Source actually read | Scribd doc **879584658** — https://www.scribd.com/document/879584658/ — full text layer, lines 0–4078, no gaps, no 429 (per lesson Honesty Note) | **NOT on Scribd** (3 searches found nothing) and **not on archive.org**; read from a publicly indexed full-text PDF copy, lines 0–1954, no download (per lesson Honesty Note — source route flagged for coordinator decision, same pattern as Sheppard/Robertson) |
| Structure | Intro + 5 chapters (skull & facial muscles; eye; ear/mouth/nose; expressions & facial aging; capturing expressions — six emotions + life stages) + self-portrait challenge + about the author + thanks + index | Intro ("Creating Portraits with Spirit") + 7 chapters (materials; basic concepts & techniques; poses & features; depth & dimension; enlivening portraits; children & elderly; alternative approaches) + sources + thanks + about the author + index |
| Lesson | 30 rules / 10 exercises; code `sin_facial_expressions.py` exit 0; 4 figures (`sin_fig1_six_emotions`, `sin_fig2_age_stages`, `sin_fig3_emotion_vectors`, `sin_fig4_eye_spacing`) | 44 rules / 10 exercises; code `drawing_the_head_for_artists_sin.py` exit 0; 5 figures (thirds, five values, poses, lighting, edges) |
| Lesson files | `teach/drawing/sin-facial-expressions-artists-guide.md` (330 lines, 29,759 B, 2026-12-02) | `teach/drawing/drawing-the-head-for-artists-sin.md` (452 lines, 40,601 B, 2026-12-03) |
| Recorded in PROGRESS.md | W6-33 — COMPLETE, +1 lesson, 30 rules, code "ALL ASSERTIONS PASSED" | Wave 10, W10-19, 44 rules / 10 ex., in QA19; counts only on QA PASS |

## External confirmation (web search, 2026-12-03)

- *Facial Expressions for Artists* is a real, distinct publication:
  Google Books / NetGalley / Chaucer's Books all list ISBN 9780760382400,
  Rockport Publishers, pub. date Dec 31, 2024, 160 pp., and describe it as
  Sin's follow-up ("author of *Drawing the Head for Artists*") about
  capturing emotion/mood — skull and musculature, features, aging face,
  discrete emotions. Library Journal's review confirms the narrower focus
  (anatomy → features → aging → discrete emotions).
- *Drawing the Head for Artists* is a real, distinct publication:
  Google Books / NetGalley / booksellers list ISBN 9781631596926,
  Quarry Books, Aug 6, 2019, 160 pp.
- The two ISBNs differ, the publishers/imprints differ (Rockport 2024 vs
  Quarry 2019), and the publisher blurbs explicitly present *Facial
  Expressions* as a later book by the author of *Drawing the Head*.

## Important nuance — page count is NOT a discriminator here

Both books are officially 160 pages (both "For Artists" series volumes), so
the near-identical length does not indicate sameness. The #39 lesson's
"~180 pages" is the worker's estimate from the Scribd text layer, not the
publisher's count. Identity rests on title, subtitle, ISBN, publisher/year,
source document, chapter structure and lesson contents — all of which differ.

## Overlap (expected, not identity)

Both books share Sin's foundational head construction (skull, planes,
egg/helmet head, eye spacing = one eye-width, ear as a tilted C) — that is
the author's reused core method, and it explains why the two lessons look
related. The overlap is in method, not in book: #39's core is expressions
(six emotions as measurable displacement vectors, aging, life stages);
#40's core is portraiture technique (charcoal media, five-value system,
poses/lighting, 85% soft / 15% hard edges, nine-step portrait process,
children & elderly, alternative approaches).

## Where a full readable copy of #39 could come from

Already read in full: Scribd doc 879584658 (the counted lesson's source).
No further copy is needed for #39. For any future re-check, the same Scribd
document is the canonical source; the book is also sold as Rockport
paperback/ebook (ISBN 978-0-7603-8240-0) and was listed on NetGalley
(archived Dec 13, 2024). No archive.org copy was needed or sought.

## Recommendation to the coordinator

- Mark DRAWING100.md #39 as DONE (counted, distinct book) — do NOT mark
  DONE-duplicate, do NOT re-assign a #39 read.
- #40 remains as landed in QA19; its own source-route question (read from a
  publicly indexed PDF, not Scribd/archive.org) is separate from this
  identity question and still awaits the coordinator's decision, as its
  Honesty Note states.
- Update the DRAWING-100 discovery note in PROGRESS.md (line ~2300) that
  flagged #39 as "may be the same book under a different title" — resolved:
  different book.
