# Wave-2 D4 — Drawing Scout Round 2

**Date:** 2026-12-02
**Scout:** Wave-2 D4 discovery scout (drawing books round 2)
**Method:** `browser.open` text fetch on each Scribd document page (NOT the signed-in reader). Verdict is based on what the text fetch returned: real instructional book text vs. title/metadata/recommendations only. Fetches done SEQUENTIALLY, one at a time, ~10 s apart. **No HTTP 429 was hit in this run** (17 opens, all succeeded).
**Scope:** (a) the 4 remaining bonus titles from `WAVE2_SCOUT.md` (never opened — the earlier scout's attempts were 429-blocked); (b) new drawing books in under-covered areas — perspective, color theory, composition, portrait drawing, figure drawing, caricature; (c) the wave-2 gap title Figure Drawing (doc 618114713). **No lesson files written** — discovery and readability verification only.

## ⚠️ Same caveat as WAVE2_SCOUT.md — read before assigning workers

**"METADATA-ONLY" here does NOT mean "unreadable in the Scribd reader."** The parent already verified that documents which look metadata-only in a text fetch ARE fully readable in the signed-in reader. Most of these drawing books are scanned page images: the text fetch returns no selectable text layer, but the pages are still viewable in the reader. Treat METADATA-ONLY as **"needs a reader/OCR check, not a text worker"** — do not discard those books outright.

## Summary

| Verdict | Count |
|---|---|
| READABLE (real text in fetch) | **15** (3 bonus + 12 new) |
| METADATA-ONLY (text fetch) | **3** (1 bonus + 2 figure books) |
| UNVERIFIED / NOT FOUND | 0 |
| Rate-limited (429) | 0 — none hit this run |

## (a) Verdicts — the four remaining bonus titles

| # | Book | Pages | URL | Verdict | Text lines in fetch | Notes |
|---|---|---|---|---|---|---|
| B1 | Special Training in Human Body Animation — Shi Tong / TC Chen (People's Post Press, 2022) | 776 | https://www.scribd.com/document/736111368 | **READABLE** | ~6,200 of 6,229 | Full text (English, machine-translated from Chinese, some garbling). 9 chapters: head, trunk, arms, legs, hands, feet, dynamics, light & shadow, folds/pleats. Structured as modular special-training exercises — very close in spirit to the Living Pen teaching format. 97% (65 votes). **High-value figure/animation source.** |
| B2 | Drawing Faces and Figures: A Guide — Chris Legaspi (Draw Like an Artist: 100 Faces and Figures) | 134 | https://www.scribd.com/document/562510756 | **READABLE** | ~600 of 889 (rest = pose captions) | Clean text. Intro + 5 line-control tips (whole-body drawing, draw-through, line weight, light/shadow, intersections) with exercises, then 100 step-by-step face/figure studies (captions only for the studies themselves — the drawings carry the teaching). 96% (23). **Best short portrait/figure process book.** |
| B3 | Head Drawing Techniques and Resources ("Head Drawing 1") | 201 | https://www.scribd.com/document/829781963 | **METADATA-ONLY** | 0 of 26 | Fetch is only repeated "HEAD DRAWING" page captions + a description line ("a collection of illustrations or diagrams related to head drawings"). No instructional text at all. Visual-only collection; needs a reader check to judge whether the drawings alone are worth a lesson. 5.0 (33 ratings). |
| B4 | Perspective Sketching — Freehand and Digital Drawing Techniques for Artists & Designers — Jorge Paricio (Rockport, 2015) | 227 | https://www.scribd.com/document/260228849 | **READABLE** | ~14,300 of 14,335 | Full text, clean. Scale drawing, linear perspective theory, eye level, contour, tone/texture, intuitive perspective, dynamic views, concept/narrative sketching, shooting boards, digital block-outs, Photoshop painting. **The largest perspective text haul in this round; also covers digital workflow.** 97% (90). |

**Bonus verdict: 3 of 4 READABLE.**

## (b) Ranked table — new candidates verified this round

Ranked by teaching value for the Living Pen (gap coverage × text quality × size). All URLs verified by direct open.

| Rank | Book | Pages | URL | Verdict | Text lines in fetch | Notes |
|---|---|---|---|---|---|---|
| 1 | Perspective Drawing — Sarah Haley (Tempe Digital, 2018) | ~245 (glossary p. 245) | https://www.scribd.com/document/763246779/Perspective-Drawing-by-Sarah-Haley | **READABLE** | ~4,750 of 4,750 | **Cleanest perspective textbook found.** 16 chapters: linear perspective, tools, 1/2/3-point, non-rectangular forms, proportion & scaling, cone of vision, grids/squares/cubes, plans & elevations, dynamic planes, combining perspectives, cast shadows, reflections, multi-point, shade & texture. Written for art/design/animation/game students. Top perspective assignment. |
| 2 | Color: A Workshop for Artists and Designers, 2nd ed. — David Hornung (Laurence King, 2012) | 167 | https://www.scribd.com/document/447106230/Color-pdf | **READABLE** | ~9,180 of 9,180 | **Deepest color book found.** RISD course text: seeing color, first principles (hue/value/saturation, temperature), materials, color studies, color interaction, applying principles, harmony, research, experience/interpretation, computer color studies. Hands-on exercises throughout. The color-theory foundation lesson. |
| 3 | The MAD Art of Caricature — Tom Richmond (2011) | ~176 (conclusion p. 166) | https://www.scribd.com/document/705505142/MAD-Art-of-Caricatures-by-Tom-Richmond-Do-Word | **READABLE** | ~15,480 of 15,480 | **Only caricature source; huge text haul.** What caricature is, basic theory (relationships, five shapes), head shape (alpha shape), exaggerating eyes/nose/mouth, rest of head, beyond the face (neck, hands, sexes), live caricature, caricature illustration, MAD work. OCR noisy (two-column interleave) but real text throughout. Directly feeds the Pen's exaggeration/shape-language skills. |
| 4 | Composition for Artists — Phil Davies | 137 | https://www.scribd.com/document/454109436/composition-for-artists-pdf | **READABLE** | ~3,480 of 3,482 | Clean, plain-language composition guide: elements (value, colour, leading lines, detail), principles (chaos/order, rule of thirds, golden ratio, breathing space, balance, filling the frame, vantage point), all built around one core idea — a single strong focal point. **Best first composition lesson.** |
| 5 | How to Draw Manga: Sketching Manga-Style Vol. 4 — All About Perspective — Hikaru Hayashi (Graphic-sha, 2008) | ~130+ | https://www.scribd.com/document/328332972/How-to-Draw-Manga-Sketching-Manga-Style-Vol-4-All-About-Perspective | **READABLE** | ~9,827 of 9,827 | Perspective taught the manga way: diagonal lines, horizon/eye level, solids-to-spaces, 1/2/3-point, figures as cylinders, depth through size/position. Pairs perfectly with Haley (formal) — same rules, character-first framing. Some OCR noise. |
| 6 | Color Choices: Mastering Color Theory — Stephen Quiller (Watson-Guptill, 1989; pbk 2002) | ~144 (index p. 144) | https://www.scribd.com/document/801982528/Color-Choices-Making-Color-Sense-Out-of-Color-Theory-9780823006977-0823006972-0823006964-Compress | **READABLE** | ~9,967 of 9,967 | The Quiller Wheel: five structured color schemes (monochromatic, complementary, analogous, split-complementary, triadic) with studies, workshops, glazing, master colorists ch. 6. Complements Hornung (theory) with scheme practice. OCR noisy but full text. |
| 7 | Composition of Outdoor Painting, 7th ed. — Edgar A. Payne (1941; DeRu's 2016) | ~200+ | https://www.scribd.com/document/441994611/Edgar-Payne-Composition-of-Outdoor-Painting-pdf | **READABLE** | ~9,929 of 9,929 | Classic composition treatise: approach to art, selection & composition, balance, mass principle, decorative approach, landscape/figure arrangement. Dense, aphoristic, principle-first — the "thinking" counterpart to Davies' practical guide. OCR noisy. |
| 8 | The Complete Book of Poses for Artists — Ken Goldman & Stephanie Goldman (Walter Foster, 2017) | 240 | https://www.scribd.com/document/416709558/Poses | **READABLE** | ~8,328 of 8,328 | Techniques (drawing, form & value, people in perspective, portraiture basics, anatomy, head/face, child proportions) + basic/dynamic/expressive poses + compositions, 150+ photo references. Same author family as the already-verified Essential Human Anatomy. Strong figure-pose reference lesson. |
| 9 | Artists' Master Series: Perspective & Depth — 3dtotal Publishing (2024), intro by Mike Hernandez | ~240+ (tutorials pp. 84–202+) | https://www.scribd.com/document/807928095/Artists-Master-Series-Perspective-and-Depth | **READABLE** | ~7,906 of 7,906 | Modern digital-art perspective: history, types of perspective (1–4+ point, worm's/bird's-eye), foreshortening, depth of field, atmospheric perspective, shadows, breaking the rules + 4 full tutorials (Devin Elle Kurtz, Nathan Fowkes, Orenjikun, Guweiz). OCR very noisy (missing spaces) but full text. Best "perspective in digital/concept art" source. |
| 10 | Sketching Techniques for Artists — Alex Hillkurtz (Rockport, 2021) | 143 | https://www.scribd.com/document/724868689/Alex-Hillkurtz-Sketching-Techniques-for-Artists-for-Artists-2021 | **READABLE** | ~5,880 of 5,880 | Storyboard/film illustrator's sketching: materials & tools, general techniques, composition, perspective, still life, landscape, architecture, figures, watercolor. One book touching every round-2 gap at intro level — good "sketching practice" lesson. Some two-column interleave in OCR. |
| 11 | Drawing Portraits (Faces and Figures: The Art of Drawing) — Giovanni Civardi (Search Press, 2002) | ~64 | https://www.scribd.com/document/382039140/Drawing-Portraits | **READABLE** | ~1,666 of 1,666 | Tools/techniques, portrait types, framing, size, clothing, background, hands, children, elderly, self-portrait, portrait studies. Short, clean, practical — pairs with Legaspi (B2) for the portrait track. Some column interleave. |
| 12 | Color Theory: An Essential Guide — Patti Mollica (Walter Foster, 2013) | 64 | https://www.scribd.com/document/918123865/OceanofPDF-com-Color-Theory-Patti-Mollica | **READABLE** | ~3,033 of 3,033 | Short, friendly color primer: light, pigments (opacity, organic/inorganic), color wheel, schemes, mixing, psychology, painting styles. OCR noisy. Good as the first/shortest color lesson before Hornung/Quiller. |
| 13 | Figure Drawing (242 pp, uploader "John", author not stated on page) | 242 | https://www.scribd.com/document/618114713/Figure-Drawing | **METADATA-ONLY** | 0 of 524 | Wave-2 gap title, now resolved: fetch is title + recommendations only, no book text, no page screenshots. 91% (11), 3K views. Needs a reader check; author/title are ambiguous (generic title, unknown book). **Do not assign to a text worker.** |
| 14 | Figure Drawing: Design and Invention — Michael Hampton | 241 | https://www.scribd.com/document/190136285 | **METADATA-ONLY** | 0 of 938 | The most-recommended figure book in the whole scout (97%, 246 votes, 60K views) — but this copy has NO text layer in the fetch (title + recommendations only). Almost certainly scanned pages; needs a reader/OCR check. Many duplicate copies exist on Scribd (docs 534486501, 528201433, 642397291, 656664843, 561331839, 253655120, 698568878, 360354206, 658252749) — **try another copy for a text layer before giving up on a text lesson.** |

### Coverage check after this round

| Area | Before this round | After this round |
|---|---|---|
| Perspective | Paricio only (bonus, unverified) | Haley, Paricio, Hayashi (manga), 3dtotal — **covered** |
| Color theory | none | Hornung, Quiller, Mollica — **covered** |
| Composition | none | Davies, Payne — **covered** |
| Portrait drawing | Morpho face/head (anatomy) | Civardi, Legaspi (B2) — **covered** |
| Figure drawing / poses | Loomis, Hart, Jones, Xiao, Goldfinger | + Goldman Poses, Special Training (B1); Hampton still needs reader check |
| Caricature | none | Richmond — **covered** |
| Sketching practice | none | Hillkurtz — **covered** |
| Head drawing | Morpho, Loomis head/hands | Head Drawing Techniques (B3) is visual-only; see leads below for Loomis Head and Hands |

## (c) Best 5 to assign first

One per gap, in assignment order:

1. **Sarah Haley — Perspective Drawing** (perspective) — https://www.scribd.com/document/763246779/Perspective-Drawing-by-Sarah-Haley — cleanest, most systematic perspective text; the foundation lesson for all spatial drawing.
2. **David Hornung — Color: A Workshop for Artists and Designers** (color) — https://www.scribd.com/document/447106230/Color-pdf — deepest color source; exercise-based, directly teachable as rules + studies.
3. **Tom Richmond — The MAD Art of Caricature** (caricature / exaggeration) — https://www.scribd.com/document/705505142/MAD-Art-of-Caricatures-by-Tom-Richmond-Do-Word — the only caricature source and the largest text haul; teaches shape language and exaggeration the Pen lacks.
4. **Shi Tong / TC Chen — Special Training in Human Body Animation** (figure / animation) — https://www.scribd.com/document/736111368 — 776 pp of modular figure training (head→trunk→limbs→dynamics→light→folds); biggest figure source in this round.
5. **Phil Davies — Composition for Artists** (composition) — https://www.scribd.com/document/454109436/composition-for-artists-pdf — shortest path to composition rules (focal point, thirds, golden ratio, balance); clean text, fast lesson.

Next 5 in line (assign after the first five): Paricio Perspective Sketching (perspective + digital), Quiller Color Choices (color schemes), Hayashi Manga Vol. 4 Perspective (manga perspective), Civardi Drawing Portraits (portrait), Goldman Complete Book of Poses (poses).

## Needs a signed-in reader check (metadata-only in text fetch)

- Head Drawing Techniques and Resources (201 pp) — https://www.scribd.com/document/829781963 — visual-only captions; judge the drawings in the reader.
- Figure Drawing, doc 618114713 (242 pp) — https://www.scribd.com/document/618114713/Figure-Drawing — no text layer; reader check needed, and identify which book it actually is.
- Michael Hampton — Figure Drawing: Design and Invention (241 pp) — https://www.scribd.com/document/190136285 — most-recommended figure book; try other copies (listed in #14 above) for a text layer, else reader/OCR.

## Not opened — search-snippet evidence only (text visible in the search index, likely READABLE; verify with one open each before assigning)

From the round-2 searches; the search engine had already indexed full book text for these:

| Book | Scribd doc ID | URL | Evidence |
|---|---|---|---|
| Basic Rendering: Effective Drawing for Designers, Artists and Illustrators — R. W. Gill (Thames & Hudson, 1991) | 523637337 | https://www.scribd.com/document/523637337/Basic-Rendering-Effective-Drawing-for-Designers-Artists-and-Illustrators-R-W-Gill-PDF | Search snippet shows preface, contents (light, shade/shadow, tonal pattern, rendering cylinders/cones/spheres/glass), 255 illustrations |
| Composition — Arthur Wesley Dow (7th ed., 1913) | 346497486 | https://www.scribd.com/document/346497486/Dow-Composition-pdf | Search snippet shows full contents (line, notan, color; harmony principles) and text |
| Color Theory Guide for Artists — Tanya (NID/NIFT exam guide) | 594429920 | https://www.scribd.com/document/594429920/Book-of-Color-Theory-Tanya | Snippet shows wheel, schemes, hue/saturation/value, temperature |
| Color Theory in Procreate — Art with Flo | 489348783 | https://www.scribd.com/document/489348783/Color-Theory-in-Procreate-by-Art-with-Flo-pdf | Snippet shows hue/value/saturation, color wheel, Procreate harmonies — digital color, directly relevant to digital Pen work |
| Karen Hull's Realistic Portraits in Colored Pencil | 842047434 | https://www.scribd.com/document/842047434/Karen-Hull-Realistic-Portraits-in-Colored-Pencil-2019-Conv-1 | Snippet shows contents (emotion, textures, features, hair, 5 projects) |
| Drawing on the Right Side of the Brain — Betty Edwards (summary doc, not the book itself) | 920619055 | https://www.scribd.com/document/920619055/Drawing-on-the-Right-Side-of-the-Brain-PDF | Snippet is a chapter-summary document ("Written by Bookey") — **summary, not the book; low priority** |

## Further leads — seen in "you may also like" outlinks, NOT verified (doc IDs recovered from thumbnails; verify before assigning)

Figure / anatomy / head / hands:
- Steve Huston — Figure Drawing for Artists: Making Every Mark Count, 195 pp — doc 543269761 (also a 568 pp copy, doc 322977979, 95% / 174 votes)
- Jack Hamm — Drawing the Head and Figure, 129 pp, 100% — doc 787963839
- Andrew Loomis — Drawing the Head and Hands, 140 pp, 94% (146) — doc 15354718
- Andrew Loomis — Fun With a Pencil, 122 pp, 100% (20) — doc 358639372
- Andrew Loomis — Creative Illustration, 290 pp, 100% (11) — doc 222231257
- George Bridgman — Constructive Anatomy, 217 pp, 100% (11) — doc 116510116
- Bridgman's Complete Guide to Drawing from Life, 346 pp, 93% (14) — doc 362570966
- Burne Hogarth — Dynamic Figure Drawing, 177 pp, 90% (10) — doc 392217868
- Burne Hogarth — Drawing Dynamic Hands, 142 pp, 98% (90) — doc 140639386 (confirmed twice)
- Mike Mattesi — Force: Dynamic Life Drawing for Animators (Russian edition), 245 pp, 100% (3) — doc 687978481; English Force excerpt, 52 pp — doc 527177790
- Peter Han — Dynamic Bible 1, 80 pp, 100% (41) — doc 815185670
- Joseph Sheppard — Drawing the Living Figure (1984), 147 pp, 100% (11) — doc 500884250
- Ron Tiner — Figure Drawing Without a Model, 164 pp, 97% (72) — doc 103174602
- Hands & Feet: Drawing Hands and Feet, 115 pp, 100% (16) — doc 781741129
- Mastering Head Drawing Techniques, 263 pp, 100% (18) — doc 697274163
- Mastering Figure Drawing Fundamentals, 717 pp, 100% (4) — doc 863668803
- Figure Drawing Techniques for Artists, 321 pp, 100% (10) — doc 499098895
- Introduction to Figure Drawing Techniques, 691 pp, 93% (14) — doc 813183456
- Easy Figure Drawing Techniques, 132 pp, 100% (10) — doc 880861082
- Drawing the Clothed Figure Guide, 309 pp, 81% (16) — doc 673501872
- Anatomy Drawing Guide for Artists, 118 pp, 98% (141) — doc 86947148
- Portrait Drawing: The Quick Guide to Mastering Technique and Style, 115 pp, 100% (25) — doc 504221030
- 100 Faces and Figures, 122 pp, 83% (6) — doc 492673334

Perspective / environment / sketching:
- Scott Robertson & Thomas Bertling — How to Draw: Drawing and Sketching Objects and Environments from Your Imagination, 204 pp (211 pp copy), 86% (21) — doc 436479368 (also doc 556631788)
- Framed Perspective Vol. 1, 229 pp, 87–90% — docs 400586593 / 549114544
- Space Drawing Perspective, 228 pp, 97% (37) — doc 863131685
- Perspective Drawing Handbook — Joseph D'Amelio, 98 pp, 97% (71) — doc 103179453
- The Art of Urban Sketching, 324 pp, 97% (32) — doc 237368610
- Sorie Kim's Sketching Basics Guide, 473 pp, 94% (16) — doc 796661996
- Drawing: The Complete Course, 148 pp, 100% (9) — doc 352281368

Imagination / observation:
- Sketching from the Imagination, 321 pp, 98% (124) — doc 376615370 (still unverified from WAVE2)
- Transforming Observation into Imagination, 326 pp, 100% (39) — doc 782870920 (still unverified from WAVE2)
- Multidimensional Drawing, 131 pp, 100% (54) — doc 425791269

Still unverified from WAVE2_SCOUT.md bonus list (not re-attempted this round — no new info):
- Valerie L. Winslow — Classic Human Anatomy, 304 pp — docs 302933692 / 398273331
- Tom Fox — Anatomy for Artists: Drawing Form & Pose, 297 pp, 98% (55) — doc 664078595
- Sarah Simblet — Anatomy for the Artist, 266 pp, 98% (203) — doc 346821261
- Morpho: Muscled Bodies — Michel Lauricella, 96 pp — doc 694743258
- Christopher Hart — Figure It Out! Human Proportions, 148 pp — doc 465503949
- How to Draw Clothing for Manga, 348 pp, 98% (41) — doc 621764335
- Fundamentals of Character Design, 306 pp, 100% (29) — doc 669311763
- Burne Hogarth — Dynamic Anatomy (Revised and Expanded), 256 pp — docs 414203619 / 205969104
- Burne Hogarth — Drawing the Human Head — old-style link http://www.scribd.com/doc/959209/Burne-Hogarth-Drawing-the-Human-head-eng

## Method note for the next scout

17 sequential opens with ~10 s pauses produced ZERO 429s this run (the previous scout hit 429 after ~16 rapid opens). Pacing works. Keep the same pace, and keep harvesting doc IDs from "you may also like" thumbnails — that is now the richest lead source (30+ new titles this round).
