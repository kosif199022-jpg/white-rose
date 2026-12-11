# Wave-2 Scout — Scribd Readability Verification

**Date:** 2026-12-02
**Method:** `browser.open` on each Scribd document page (text fetch, NOT the signed-in reader). Verdict is based on what the text fetch returned: real instructional book text vs. title/metadata/recommendations only.
**Scope:** 17 documents assigned. 16 checked; 1 unverified (rate-limited, see below). No lesson files written.

## ⚠️ Important caveat — read before assigning workers

**"METADATA-ONLY" in this report does NOT mean "unreadable in the Scribd reader."** The parent already verified that 4 documents which look metadata-only in a text fetch ARE fully readable in the signed-in reader. Most of these drawing books are scanned page images: the text fetch returns no selectable text layer, but the pages are still viewable in the reader (several metadata-only entries below even list page-screenshot images, e.g. Goldfinger and Drawing Anime each show 10 page thumbnails). Treat METADATA-ONLY as **"needs a reader/OCR check, not a text worker"** — do not discard those books outright. The TACO books in particular are heavily visual; their value is in the drawings, not in extractable text.

## Summary

| Verdict | Count |
|---|---|
| READABLE (real text in fetch) | 9 entries = **8 distinct books** (the two Loomis entries are duplicate copies of the same book) |
| METADATA-ONLY (text fetch) | 6 |
| NOT FOUND | 1 |
| UNVERIFIED (rate-limited) | 1 |

## Verdicts

| # | Book | Pages | URL | Verdict | Approx. text lines in fetch | Notes |
|---|---|---|---|---|---|---|
| 1 | TACO Point Character Drawing VOL 2 | 236 | https://www.scribd.com/document/761907215/76MB-VOL-2-Point-Character-Drawing-Book-Taco1704-Taco-Lezhin | METADATA-ONLY | 0 (304 lines total = title + recommendations only) | 94% useful, 51K views. No book text in fetch. Visual book — likely readable as page images in the reader; needs reader check. |
| 2 | Point Character Drawing Vol 2 (Taco) | 223 | https://www.scribd.com/document/709414256/Point-Character-Drawing-Vol-2-Taco | METADATA-ONLY | 0 (304 lines total, metadata only) | 100% useful. Chinese-edition upload. Same caveat as #1 — reader check needed. |
| 3 | Secret Character Drawing (Taco), 733-page copy | 733 | https://www.scribd.com/document/693330257/Secret-Character-Drawing-Taco | METADATA-ONLY | 0 (304 lines total, metadata only) | 79% useful, 5K views. Largest TACO volume; visual book, reader check needed. |
| 4 | Character Design (Character Design Quarterly sample issue) | 113 | https://www.scribd.com/document/421899148/Character-Design | READABLE | ~4,900 of 4,939 lines | Full instructional text: Max Ulichney interview, simplicity/impact, gesture, shape language, etc. Strong candidate. |
| 5 | Character Artist Mastery — Jaysen Batchelor | 62 | https://www.scribd.com/document/681246881/Character-Artist-Mastery | READABLE | ~2,400 of 2,496 lines | Full text, clean OCR: intro/KISS principle, belief, visual library, drawing, anatomy, gesture/pose/emotion, story & costume, style. Excellent teaching text. |
| 6 | Xiao Weichun, Human Anatomy for Artists (Principles of Human Body Structure and Painting Teaching) | 328 | https://www.scribd.com/document/813913512/Xiao-Weichun-Human-Anatomy-for-Artists | READABLE | ~5,200 of 5,255 lines | Full text (English translation, 525,000 words per imprint page): skeleton, joints, proportions, head/torso structure, 2,200+ illustrations noted. High-value anatomy lesson source. |
| 7 | Morpho: Face, Head, and Neck — Michel Lauricella | 100 | https://www.scribd.com/document/757610731/Morpho-Book-Face-Head-And-Neck-Anatomy-for-Artists | READABLE | ~1,900 of 1,963 lines | Full text (OCR, some garbling): foreword, intro, proportions, basic shapes, skeleton/bone points, musculature, fat/skin folds, hair. |
| 8 | Eliot Goldfinger, Human Anatomy for Artists | 350 | https://www.scribd.com/document/337346962/Eliot-Goldfinger-Human-Anatomy-for-Artists | METADATA-ONLY | 0 (668 lines total, metadata + recommendations only) | No selectable text, BUT the fetch lists 10 page-screenshot images — scanned pages exist and are likely viewable in the reader. Needs reader/OCR check, not a text worker. |
| 9 | Burne Hogarth, Human Anatomy for Artists | 194 (claimed) | — (no URL on file) | NOT FOUND | — | Web search found no Scribd document page for this title. See "Hogarth leads" below for related Hogarth books that DO exist on Scribd. |
| 10 | Andrew Loomis, Figure Drawing for All It's Worth | 198 | https://www.scribd.com/document/117517201/Figure-Drawing-For-All-It-s-Worth | READABLE (partial text) | ~540 of 562 lines | Real text (contents + "An Opening Chat") but fetch totals only 562 lines — front matter only, far less than the full book. Use copy #11 instead; keep this as backup. |
| 11 | Andrew Loomis, Figure Drawing (same book, other upload) | 197 | https://www.scribd.com/document/50436672/AndrewLoomis-FigureDrawing | READABLE | ~8,500 of 8,546 lines | Full text of the same Loomis book: mannikin frame, bones/muscles, block forms, foreshortening, lighting, live figure, standing/action/balance/rhythm, head/hands/feet, costume. **Best Loomis copy — assign this one.** |
| 12 | Christopher Hart, The Master Guide to Drawing Anime | 223 | https://www.scribd.com/document/299645893/THE-MASTER-GUIDE-TO-DRAWING-ANIME | METADATA-ONLY | 0 (929 lines total; only a 2-line publisher blurb + recommendations) | No book text in fetch. Possibly scanned pages in reader; needs reader check. |
| 13 | Drawing Anime | 162 | https://www.scribd.com/document/384879791/Drawing-Anime | METADATA-ONLY | 0 (638 lines total, metadata + recommendations only) | No selectable text, but 10 page-screenshot images listed — scanned pages likely viewable in reader. Needs reader/OCR check. |
| 14 | How to Draw Manga Vol 1 — Tadashi Ozawa (Basics for Beginners and Beyond) | 155 | https://www.scribd.com/document/74165285/How-to-Draw-Manga-Anime-and-Game-Characters-Volume-1 | READABLE | ~1,900 of 1,941 lines | Full text (OCR, some noise): intro, basics, expressions, bodies, detail, critique chapters. Strong manga teaching source. |
| 15 | Christopher Hart, Figure It Out! Drawing Essential Poses | 148 | https://www.scribd.com/document/656887237/Figure-It-Out-Drawing-Essential-Poses-the-Beginner-s-Guide-to-the-Natural-Looking-Figure-by-Christopher-Hart-Z-lib-org | READABLE | ~3,300 of 3,352 lines | Full text (scanned OCR, noisy but legible): head/body basics, posture, opposing forces, arm/shoulder/leg poses, seated poses, depth, foreshortening. |
| 16 | Figures from Life — Patrick J. Jones | 83 | https://www.scribd.com/document/656814150/Figures-From-Life | READABLE | ~5,200 of 5,301 lines | Full text (OCR, layout noise): gesture, timed poses, long pose, life-drawing studio, rhythm, style. Dense instructional text for a short book. |
| 17 | Figure Drawing | 242 | https://www.scribd.com/document/618114713/Figure-Drawing | UNVERIFIED | — | `browser.open` failed with upstream HTTP 429 (rate limit) after 3 attempts; not retried per instructions. No verdict — needs a fresh check after the rate limit clears. |

## Readable list for wave-2b assignment (8 distinct books)

1. **Character Design** (113 pp) — https://www.scribd.com/document/421899148/Character-Design
2. **Character Artist Mastery** — Jaysen Batchelor (62 pp) — https://www.scribd.com/document/681246881/Character-Artist-Mastery
3. **Xiao Weichun, Human Anatomy for Artists** (328 pp) — https://www.scribd.com/document/813913512/Xiao-Weichun-Human-Anatomy-for-Artists
4. **Morpho: Face, Head, and Neck** — Michel Lauricella (100 pp) — https://www.scribd.com/document/757610731/Morpho-Book-Face-Head-And-Neck-Anatomy-for-Artists
5. **Andrew Loomis, Figure Drawing for All It's Worth** (197 pp) — use copy https://www.scribd.com/document/50436672/AndrewLoomis-FigureDrawing (full 8,546-line text; the 117517201 copy is the same book with only front-matter text in the fetch)
6. **How to Draw Manga Vol 1** — Tadashi Ozawa (155 pp) — https://www.scribd.com/document/74165285/How-to-Draw-Manga-Anime-and-Game-Characters-Volume-1
7. **Christopher Hart, Figure It Out! Drawing Essential Poses** (148 pp) — https://www.scribd.com/document/656887237/Figure-It-Out-Drawing-Essential-Poses-the-Beginner-s-Guide-to-the-Natural-Looking-Figure-by-Christopher-Hart-Z-lib-org
8. **Figures from Life** — Patrick J. Jones (83 pp) — https://www.scribd.com/document/656814150/Figures-From-Life

## Needs a signed-in reader check (metadata-only in text fetch, may still be readable as page images)

- TACO Point Character Drawing VOL 2 (236 pp) — https://www.scribd.com/document/761907215/76MB-VOL-2-Point-Character-Drawing-Book-Taco1704-Taco-Lezhin
- Point Character Drawing Vol 2 (223 pp) — https://www.scribd.com/document/709414256/Point-Character-Drawing-Vol-2-Taco
- Secret Character Drawing (733 pp) — https://www.scribd.com/document/693330257/Secret-Character-Drawing-Taco
- Eliot Goldfinger, Human Anatomy for Artists (350 pp) — https://www.scribd.com/document/337346962/Eliot-Goldfinger-Human-Anatomy-for-Artists (page screenshots present)
- Christopher Hart, The Master Guide to Drawing Anime (223 pp) — https://www.scribd.com/document/299645893/THE-MASTER-GUIDE-TO-DRAWING-ANIME
- Drawing Anime (162 pp) — https://www.scribd.com/document/384879791/Drawing-Anime (page screenshots present)

## Hogarth leads (requested title not found on Scribd)

- No Scribd document page was found for "Burne Hogarth, Human Anatomy for Artists" (194 pp) via web search.
- Related Hogarth books that DO appear on Scribd (from "you may also like" outlinks on the Goldfinger page; **not opened/verified** — the verification attempts hit the same 429 rate limit):
  - Burne Hogarth — Dynamic Anatomy (Revised and Expanded), 256 pp, 100% (2 votes) and 93% (85 votes) copies — doc IDs 414203619 / 205969104
  - Burne Hogarth — Drawing the Human Head — old-style link surfaced in search: http://www.scribd.com/doc/959209/Burne-Hogarth-Drawing-the-Human-head-eng (unverified; open attempt rate-limited)
  - Burne Hogarth — Drawing Dynamic Hands, 142 pp — doc ID 140639386 (from Goldfinger page outlinks)

## Bonus discoveries — other drawing books seen in "you may also like" outlinks (NOT verified; open attempts blocked by the 429 rate limit — verify before assigning)

Top candidates, with Scribd doc IDs recovered from the outlink thumbnails:

| Book | Pages | Scribd doc ID / notes |
|---|---|---|
| Michael Hampton — Figure Drawing: Design and Invention | 241 | doc 190136285 — 97% (246 votes), most-recommended title across all pages checked |
| Valerie L. Winslow — Classic Human Anatomy | 304 | docs 302933692 / 398273331 (two copies) |
| Tom Fox — Anatomy for Artists: Drawing Form & Pose | 297 | doc 664078595 — 98% (55) |
| George Bridgman — Constructive Anatomy | 217 | doc 116510116 |
| Sarah Simblet — Anatomy for the Artist | 266 | doc 346821261 — 98% (203) |
| Morpho: Muscled Bodies — Michel Lauricella | 96 | doc 694743258 |
| Christopher Hart — Figure It Out! Human Proportions | 148 | doc 465503949 |
| How to Draw Clothing for Manga | 348 | doc 621764335 — 98% (41) |
| Sketching from the Imagination | 321 | doc 376615370 — 98% (124) |
| Transforming Observation into Imagination | 326 | doc 782870920 — 100% (39) |
| Special Training in Human Body Animation | 776 | doc 736111368 — 97% (65) |
| Fundamentals of Character Design | 306 | doc 669311763 — 100% (29) |
| Drawing Faces and Figures: A Guide | 134 | doc 562510756 — 96% (23) |
| Head Drawing Techniques and Resources | 201 | doc 829781963 — 100% (33) |
| Perspective Sketching (Freehand and Digital) | 227 | doc 260228849 — 97% (90) |
| Ken Goldman — Essential Human Anatomy for Artists | 495 | doc 707642514 — already verified READABLE in wave-1 (parent's signed-in check); listed for completeness, not re-checked here |

## Gaps / follow-ups for the coordinator

1. **Figure Drawing (242 pp, doc 618114713)** — unverified; re-check once the Scribd text-fetch rate limit clears.
2. **Bonus-discovery table above** — none of these were opened (429 rate limit hit after the 16th check); each needs its own `browser.open` verification before assignment.
3. **Hogarth "Human Anatomy for Artists" (194 pp)** — no Scribd page found; if the coordinator still wants it, try Scribd's internal search in the signed-in browser, or substitute Hogarth's Dynamic Anatomy (above).
4. Rate limiting: the text-fetch service started returning HTTP 429 after ~16 rapid opens; future scouts should pace opens or split the list.
