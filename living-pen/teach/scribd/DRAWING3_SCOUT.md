# Wave-4 — Drawing Scout Round 3 (figure / anatomy / head / hands)

**Date:** 2026-12-02
**Scout:** Wave-4 retry discovery scout (drawing books round 3)
**Method:** `browser.open` text fetch on each Scribd document page (NOT the signed-in reader). Verdict is based on what the text fetch returned: real instructional book text vs. title/metadata/recommendations only. Fetches done SEQUENTIALLY, one at a time, ~10 s apart. **No HTTP 429 was hit in this run** (15 opens, all succeeded).
**Scope:** (a) the 10 remaining DRAWING_SCOUT2 figure/anatomy leads (docs 697274163, 863668803, 499098895, 813183456, 880861082, 673501872, 86947148, 504221030, 492673334, 352281368); (b) new searches for figure/anatomy/head/hands books not yet covered (2 site-restricted searches + outlink harvest from the doc-352281368 page). **No lesson files written** — discovery and readability verification only.

## ⚠️ Same caveat as WAVE2_SCOUT.md / DRAWING_SCOUT2.md — read before assigning workers

**"METADATA-ONLY" here does NOT mean "unreadable in the Scribd reader."** The parent already verified that documents which look metadata-only in a text fetch ARE fully readable in the signed-in reader. Most of these drawing books are scanned page images: the text fetch returns no selectable text layer, but the pages are still viewable in the reader. Treat METADATA-ONLY as **"needs a reader/OCR check, not a text worker"** — do not discard those books outright.

## Summary

| Verdict | Count |
|---|---|
| READABLE — full text in fetch | **11** (7 of the 10 leads + 4 new) |
| READABLE — partial / thin text layer | **3** (2 leads + 1 new) |
| METADATA-ONLY (text fetch) | **1** (1 lead) |
| NOT FOUND | 0 |
| Rate-limited (429) | 0 — none hit this run |
| **Total verified this round** | **15** (target was ≥ 12 — met) |

## (a) Verdicts — the 10 DRAWING_SCOUT2 leads

| # | Book | Pages | URL | Verdict | Text lines in fetch | Notes |
|---|---|---|---|---|---|---|
| L1 | Mastering Head Drawing Techniques — Oliver Sin (Drawing the Head for Artists) | 263 | https://www.scribd.com/document/697274163 | **READABLE** | ~2,600 of 2,616 | Clean full text. Portraiture: materials/charcoal, essential techniques, poses & features, planes of the head, light/edges, contrapposto of head & neck, children & elderly, toned paper. "Technique without spirit is meaningless" — head vs. portrait distinction is a teachable principle. |
| L2 | Mastering Figure Drawing Fundamentals — Marco Bucci (Debt-Free Art Degree: Foundations in Drawing) | 717 | https://www.scribd.com/document/863668803 | **READABLE** | ~6,400 of 6,474 | Full text, clean. 2D shapes → gesture → 3D form/perspective → building the figure (torso/hips, arms/legs, hands/feet) → poses/character → head-as-box → 6-value shading → color temperature. Assignments per chapter. A whole beginner-to-advanced figure curriculum in one book. |
| L3 | Figure Drawing Techniques for Artists — Steve Huston (Making Every Mark Count) | 321 | https://www.scribd.com/document/499098895 | **READABLE** | ~5,700 of 5,725 | Full text, clean. Two master ideas — gesture + structure — applied from quick sketch to finish: structure, gesture, perspective, laws of light, then head/torso/arms+hands/legs+feet, finishing light & shadow. **Also resolves the wave-4 Huston lead** (docs 543269761 / 322977979 are the same book; 322977979 is a 568 pp copy). |
| L4 | Introduction to Figure Drawing Techniques (Crowood Press life-drawing course) | 691 | https://www.scribd.com/document/813183456 | **READABLE** | ~13,700 of 13,792 | **Largest text haul of this round.** Full text, clean. Learning to see (mark-making, negative space, measuring, tone) → beyond looking (felt gesture, balance, cross-contours, weight) → representation (composition, depth, foreshortening) → construction/anatomy in zones A–D (head/neck, torso, legs, arms — incl. hands, fingers, feet). Life-room method with exercises throughout. Author not shown in the fetch's first lines — worker should confirm from the title page. |
| L5 | Easy Figure Drawing Techniques — Jack Hamm (Drawing the Head and Figure, 1963) | 132 | https://www.scribd.com/document/880861082 | **READABLE** | ~10,200 of 10,249 | Full text, noisy OCR (two-column interleave, garbled words) but real instructional text throughout. Head in six freehand steps, double-circle construction, features, figurette, torso, arms/hands (fist, open hand), legs/feet, clothing folds. **Also resolves the wave-4 Hamm lead** (doc 787963839 is the same book). |
| L6 | Drawing the Clothed Figure Guide — Barbara Bradley (Drawing People: How to Portray the Clothed Figure) | 309 | https://www.scribd.com/document/673501872 | **READABLE (partial — thin)** | ~350 of 427 | Real instructional text (perspective/foreshortening, rhythm & continuity, fold studies, fold types — zigzag, diaper, drop, half-lock — glossary) but the fetch is fragmentary: only 427 lines for a 309 pp book, OCR garbled in places, and a Scribd AI Q&A block at the end. Assignable, but the worker should expect gaps; the only clothed-figure/folds source found so far. |
| L7 | Anatomy Drawing Guide for Artists — ImagineFX Presents: Anatomy (ed. Claire Howlett) | 118 | https://www.scribd.com/document/86947148 | **READABLE** | ~5,400 of 5,409 | Magazine special, not a book — but full text. Human anatomy (basic forms, torso, legs, feet, shoulders, forearms, hands, head) + **animal/creature anatomy** (basic forms, torso, hind/forelegs, neck/head, faces) + creature features (Justin Gerard monster portrait) + quick guides (hands, screaming face, heroic proportions, expressions, posing, shading faces). Noisy magazine OCR. **Only creature/fantasy-anatomy source found — a new gap covered.** |
| L8 | Portrait Drawing: The Quick Guide to Mastering Technique and Style — Miss Led (Joanna Henly), Pocket Art | 115 | https://www.scribd.com/document/504221030 | **READABLE** | ~2,700 of 2,770 | Clean text, but heavy proof/production watermark noise on every page ("Proof 1", job numbers). Setup, pencil holds, mark-making, face structure/shape/form, facial relationships, angles, features (eyes, ears, nose, mouth), expressions, skin tones, hair. Short, practical portrait primer. |
| L9 | 100 Faces and Figures — Chris Legaspi (Draw Like an Artist: 100 Faces and Figures, 2019) | 122 | https://www.scribd.com/document/492673334 | **READABLE (partial) — DUPLICATE** | ~150 of 270 | Real text, but this copy exposes only the intro/method section (gesture → construction → details, line control, whole-body drawing, draw-through, line weight). **Same book as DRAWING_SCOUT2 B2 (doc 562510756, ~600 text lines) — assign the B2 copy, not this one.** Do not assign doc 492673334. |
| L10 | Drawing: The Complete Course | 148 | https://www.scribd.com/document/352281368 | **METADATA-ONLY** | 0 of 580 | Title + contents listing (Fundamentals, Advanced Instruction, Putting It Into Practice) + recommendations only. BUT 10 page screenshots are listed in the fetch, so scanned pages likely viewable in the reader. Needs a reader check; do not assign to a text worker. Its "you may also like" list was the richest lead harvest of this round (see §c). |

**Leads verdict: 9 of 10 READABLE (7 full + 2 partial), 1 METADATA-ONLY, 0 not found.**

## (b) Ranked table — all verified candidates this round

Ranked by teaching value for the Living Pen (gap coverage × text quality × size). All URLs verified by direct open.

| Rank | Book | Pages | URL | Verdict | Text lines in fetch | Notes |
|---|---|---|---|---|---|---|
| 1 | Introduction to Figure Drawing Techniques (Crowood life-drawing course) | 691 | https://www.scribd.com/document/813183456 | **READABLE** | ~13,700 of 13,792 | Largest haul; the most systematic life-drawing course found: seeing → gesture → representation → zone-by-zone construction/anatomy (head, torso, legs, arms, hands, feet). Exercise-based. Top figure assignment. |
| 2 | Foundations in Drawing — Marco Bucci (Debt-Free Art Degree) | 717 | https://www.scribd.com/document/863668803 | **READABLE** | ~6,400 of 6,474 | Whole figure curriculum: shapes, gesture, 3D form, figure construction, head, 6-value light, color temperature. Assignments per chapter. Pairs with L4 (formal life-room vs. self-taught animator's path). |
| 3 | Lessons in Classical Drawing — Juliette Aristides (Watson-Guptill, 2011) | 339 | https://www.scribd.com/document/560144299/Lessons-in-Classical-Drawing-Essential-Techniques-From-Inside-The-Atelier-PDFDrive | **READABLE** | ~8,600 of 8,644 | Cleanest classical text: 6 atelier lessons (lines, proportion/sight-size, contour, depth, tonal composition, light & shadow). The "how to learn to draw, step by step" foundation lesson. New — found via outlinks. |
| 4 | Figure Drawing for Artists: Making Every Mark Count — Steve Huston | 321 | https://www.scribd.com/document/499098895 | **READABLE** | ~5,700 of 5,725 | Gesture + structure as the two master ideas, whole body part by part. Resolves the wave-4 Huston lead. |
| 5 | Anatomy for Artists: A New Approach — Anthony Apesos (illus. Karl Stevens, North Light, 2007) | ~128 | https://www.scribd.com/document/518189423/Anthony-Apesos-Anatomy-for-Artists | **READABLE** | ~5,400 of 5,467 | Movement-based anatomy — unique angle vs. every static anatomy book so far: chapters follow evolution (hand → forearm → elbow → upper arm → rib cage/shoulder → foot → leg → thigh/pelvis → abdomen → head/neck), each part found on your own body. Noisy two-column OCR. New — found via search. |
| 6 | Drawing the Head for Artists — Oliver Sin | 263 | https://www.scribd.com/document/697274163 | **READABLE** | ~2,600 of 2,616 | Best head/portrait book this round: charcoal technique, planes of the head, light/edges, head-neck contrapposto, children & elderly. Complements Loomis Head and Hands (already taught) with a contemporary portrait practice. |
| 7 | Drawing the Head and Figure — Jack Hamm (1963) | 132 | https://www.scribd.com/document/880861082 | **READABLE** | ~10,200 of 10,249 | Dense step-by-step classic: head construction, features, figurette, hands, feet, clothing folds. Noisy OCR. Resolves the wave-4 Hamm lead. |
| 8 | ImagineFX Presents: Anatomy (ed. Claire Howlett) | 118 | https://www.scribd.com/document/86947148 | **READABLE** | ~5,400 of 5,409 | Human anatomy + creature/animal anatomy + fantasy poses. Only creature source; feeds character/monster drawing the Pen lacks. Magazine OCR noise. |
| 9 | The Human Figure: An Anatomy for Artists — David K. Rubins (Penguin, 1953/1976) | ~96 | https://www.scribd.com/document/379462158/287771041-The-Human-Figure-an-Anatomy-for-Artists-pdf | **READABLE** | ~4,500 of 4,595 | Classic plate-based anatomy handbook: body, head/neck, trunk, arm, hand, hip/leg, foot; bones/muscles/joints with functional logic. Old-scan OCR noise. New — found via search. |
| 10 | Design Your Own Anime and Manga Characters — TB Choi (2022) | ~200+ | http://scribd.com/document/990801607/893738202-Design-Your-Own-Anime-and-Manga-Characters-Tb-Choi | **READABLE** | ~1,398 of 1,398 | Clean text. Anime character construction: skeleton/muscles/proportions, skull & features, hands, legs/feet, gestures & poses, hair/clothing/folds, expressions, chibi/pets/anthros. Strong manga-track source. New — found via search. |
| 11 | Pocket Art: Portrait Drawing — Miss Led / Joanna Henly | 115 | https://www.scribd.com/document/504221030 | **READABLE** | ~2,700 of 2,770 | Short practical portrait primer; proof-watermark noise throughout. |
| 12 | Drawing People: How to Portray the Clothed Figure — Barbara Bradley | 309 | https://www.scribd.com/document/673501872 | **READABLE (partial — thin)** | ~350 of 427 | Only clothed-figure/folds source; fragmentary text layer — worker should expect gaps. |
| 13 | Keys to Drawing — Bert Dodson | 226 | https://www.scribd.com/document/499151971 | **READABLE (partial — thin)** | ~150 of 239 | 55 keys / 48 mini-lessons / 8 checklists (drawing process, handwriting, proportions, light, depth, texture, pattern, imagination) — but the fetch is mostly headings and scattered phrases, very fragmented OCR. Low priority; supplementary only. New — found via outlinks. |
| 14 | 100 Faces and Figures — Chris Legaspi | 122 | https://www.scribd.com/document/492673334 | **READABLE (partial) — DUPLICATE** | ~150 of 270 | Do NOT assign this copy — assign DRAWING_SCOUT2 B2, doc 562510756 (fuller text of the same book). |
| 15 | Drawing: The Complete Course | 148 | https://www.scribd.com/document/352281368 | **METADATA-ONLY** | 0 of 580 | Needs a reader check (10 page screenshots present). |

## Best 5 to assign first

One per gap, in assignment order:

1. **Introduction to Figure Drawing Techniques** (figure / life drawing) — https://www.scribd.com/document/813183456 — biggest, most systematic figure text; the life-room method with exercises and zone anatomy.
2. **Marco Bucci — Foundations in Drawing** (figure fundamentals) — https://www.scribd.com/document/863668803 — the self-taught curriculum: shapes → gesture → form → figure → light → color.
3. **Juliette Aristides — Lessons in Classical Drawing** (classical foundations) — https://www.scribd.com/document/560144299/Lessons-in-Classical-Drawing-Essential-Techniques-From-Inside-The-Atelier-PDFDrive — atelier method in 6 lessons; the "learn to draw properly" spine.
4. **Steve Huston — Figure Drawing for Artists** (gesture + structure) — https://www.scribd.com/document/499098895 — the two-idea method, whole body part by part; also closes the wave-4 Huston lead.
5. **Anthony Apesos — Anatomy for Artists** (movement anatomy) — https://www.scribd.com/document/518189423/Anthony-Apesos-Anatomy-for-Artists — the only movement/function-first anatomy book; complements the static anatomy books already taught.

Next 5 in line (assign after the first five): Oliver Sin head/portrait (697274163), Jack Hamm head & figure (880861082), ImagineFX Anatomy — creature anatomy (86947148), David K. Rubins Human Figure (379462158), TB Choi anime/manga characters (990801607).

## Needs a signed-in reader check (metadata-only in text fetch)

- Drawing: The Complete Course (148 pp) — https://www.scribd.com/document/352281368 — 10 page screenshots present; judge the pages in the reader.

## (c) Unverified leads — seen in searches / outlinks, NOT opened

### From the doc-352281368 "you may also like" thumbnails (doc IDs recovered; verify with one open each before assigning)

| Book | Pages | Doc ID / notes |
|---|---|---|
| How To Draw What You See — Blixer | 176 | doc 524404415, 80% (5) |
| Debt-Free Art Degree: Drawing Foundations | 332 | doc 798505269, 75% (24) — check whether this is a different volume/edition from Bucci doc 863668803 (717 pp) |
| Advanced Drawing Skills | 210 | doc 315839660, 100% (9) |
| Lee Hammond — Lifelike Drawing | 163 | doc 392112436, 100% (12) |
| Artist's Drawing Techniques | 312 | doc 1044245582, 100% (4) |
| Drawing Fundamentals and Techniques | 150 | doc 677492554, 91% (11) |
| Drawing Portraits Faces and Figures | 66 | doc 35757213, 90% (42) |
| Drawing Complete Question Handbook — Trudy Friend | 131 | doc 753214328, 100% (12) |
| The Art Pencil Drawing — Gene Franks | 148 | doc 753722687, 100% (10) |
| How To Draw The Human Figure | 144 | doc 539493743, 100% (11) |
| Drawing From Photos: The Lying Eye | 83 | doc 740937047, 100% (10) |
| Pencil Shading Techniques Guide | 33 | doc 334507708, 100% (10) |
| Human Figure Drawing Techniques | 66 | doc 722122560, 100% (2) |
| Figure Drawing Methods For Artists — Over 130 Methods | 194 | doc 419475459, 100% (6) |
| Mastering Figure Drawing Techniques | 696 | doc 857911627, 100% (4) — check relation to Bucci doc 863668803 |
| Gesture Drawing Techniques and Tips | 21 | doc 493704092, 83% (12) |
| How To Paint — Draw People | 72 | doc 384753689, 100% (4) |
| How To Draw EXACTLY What You See V1.4 | 78 | doc 586047880, 92% (13) |
| Drawing The Human Head | 157 | doc 203172078, 100% (5) |
| Drawing The Head & Figure | 131 | doc 312359937, 100% (3) |
| Harold Speed — The Practice and Science of Drawing (listed as "Harold Speed's Drawing Principles") | 332 | doc 815618027, 100% (12) |
| Figure Drawing — Step-by-Step | 66 | doc 384677973, 100% (6) |
| Art of Drawing People | 144 | doc 302269674, 100% (9) |
| Figure Drawing Cheat Sheet | 29 | doc 360196232, 94% (16) |
| Juliette Aristides — Classical Drawing Atelier | 161 | doc 556237951, 100% (15) |
| The Human Figure — John H. Vanderpoel | 148 | doc 559176852, 100% (10) |
| Anatomy For The Artist: The Dynamics of the Human Form — Flint / Stanyer (Arcturus, 2003) | 210 | doc 725464365, 90% (10) |
| Drawing and Painting Animals — Bill Tilton | 132 | doc 751863418, 100% (5) |
| Mastering Realistic Face Drawing | 42 | doc 615707582, 100% (6) |
| Gesture Drawing Techniques for Anatomy | 32 | doc 58878686, 86% (7) |
| Drawing Magazine Spring Special Edition 2013 | 51 | doc 253983267, 100% (12) |
| How To Draw The Head From Any Angle — Proko | 26 | doc 481357882, 83% (6) |

### From the new searches — search-snippet evidence only (text visible in the search index, likely READABLE; verify with one open each before assigning)

| Book | Scribd doc ID | URL | Evidence |
|---|---|---|---|
| Drawing the Human Body: A Primer — Sandrine Pelissier & Paul Heaston (Craftsy) | 270005469 | https://www.scribd.com/doc/270005469/Drawing-the-Body | Snippet shows full text: 5 tips, hands, torso, feet, proportions, life-drawing sessions |
| Human Proportions for Artists Guide (Don Jusko, Real Color Wheel) | 17134783 | https://www.scribd.com/document/17134783/Full-Real-Color-Wheel-Course | Snippet shows proportion rules (8 heads, face triangle, head divisions) |
| Drawing Manga Anatomy & Poses Guide (ch. 3 excerpt) | 822943586 | https://www.scribd.com/document/822943586/Chapter-3-Anatomy-Poses-The-Art-of-Drawing-Manga | Snippet shows anatomy/poses text, age proportions, chibi |
| How to Draw Your Heroic Character — Flik Silverpen (zine) | 872492965 | https://www.scribd.com/document/872492965/Drawing-Heroes-v10-Pages | Snippet shows block-figure method, hands, heroic anatomy |

### Still unverified from DRAWING_SCOUT2 leads (not re-attempted this round — no new info)

- George Bridgman — Constructive Anatomy, 217 pp — doc 116510116
- Mike Mattesi — Force: Dynamic Life Drawing for Animators, English excerpt, 52 pp — doc 527177790 (Russian edition doc 687978481 also unverified)
- Peter Han — Dynamic Bible 1, 80 pp — doc 815185670
- Ron Tiner — Figure Drawing Without a Model, 164 pp — doc 103174602
- Hands & Feet: Drawing Hands and Feet, 115 pp — doc 781741129
- Scott Robertson & Thomas Bertling — How to Draw, 204 pp — docs 436479368 / 556631788
- Joseph D'Amelio — Perspective Drawing Handbook, 98 pp — doc 103179453
- The Art of Urban Sketching, 324 pp — doc 237368610
- Multidimensional Drawing, 131 pp — doc 425791269
- Christopher Hart — Figure It Out! Human Proportions, 148 pp — doc 465503949
- Burne Hogarth — Dynamic Anatomy (Revised and Expanded), 256 pp — docs 414203619 / 205969104
- Transforming Observation into Imagination, 326 pp — doc 782870920
- Valerie L. Winslow — Classic Human Anatomy, 304 pp — docs 302933692 / 398273331
- Sarah Simblet — Anatomy for the Artist, 266 pp — doc 346821261 (a RESUME file exists in the teach folder — check whether a worker is already on it before re-assigning)

### Resolved this round — do NOT re-scout

- Steve Huston — Figure Drawing for Artists (wave-4 lead docs 543269761 / 322977979) = doc 499098895, READABLE.
- Jack Hamm — Drawing the Head and Figure (wave-4 lead doc 787963839) = doc 880861082, READABLE.
- Chris Legaspi — 100 Faces and Figures: use doc 562510756 (DRAWING_SCOUT2 B2), not doc 492673334.
- Joseph Sheppard — Drawing the Living Figure: search hit doc 352115554 is a duplicate of the already-taught doc 500884250 — skip.
- Ken Goldman — Essential Human Anatomy: already taught — skip.

## Skip list used (already taught or assigned in waves 1–4)

Loomis (Figure Drawing, Head and Hands, Fun With a Pencil, Creative Illustration), Hampton, Morpho (Anatomy, Face/Head/Neck, Hands and Feet, Muscled Bodies), Tom Fox, Ken Goldman (Essential Anatomy + Poses), Hart (Figure It Out poses), How to Draw Manga Vol 1, Character Design, Character Artist Mastery, Xiao Weichun, Figures from Life (Jones), Special Training, Paricio, Haley, Hornung, Richmond, Davies, Hayashi Manga Vol 4, Quiller, Payne, 3dtotal Perspective & Depth, Hillkurtz, Civardi, Mollica, Hogarth (Dynamic Hands, Human Head), Bridgman Complete Guide, Sheppard, Goldfinger, Taco (Anatomy + Secret Character), Drawing Anime, Hart Master Guide (metadata-only, reader queue), Rinotuna (metadata-only, reader queue), Sorie Kim, Space Drawing Perspective, Sketching from the Imagination, Fundamentals of Character Design, How to Draw Clothing for Manga, Tanya Color Theory, Edwards Right Side of the Brain (summary).

## Method note for the next scout

15 sequential opens with ~10 s pauses produced ZERO 429s. The doc-352281368 "you may also like" list alone yielded 30+ fresh doc IDs — harvesting outlink thumbnails from a verified page remains the richest lead source. The two site-restricted searches also surfaced 4 genuinely new books with indexed text (Apesos, Rubins, TB Choi, Craftsy primer). Next round should open the §c outlink leads in the same paced way, starting with: Vanderpoel, Harold Speed, Aristides Classical Drawing Atelier, Flint/Stanyer Dynamics of the Human Form, Lee Hammond Lifelike Drawing, and the Craftsy primer.
