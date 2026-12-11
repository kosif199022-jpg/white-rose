# Archive.org Drawing Scout Report — Scout-4 (W10-231, Wave 10)

**Scout date:** 2026-12-03. **Source:** archive.org only (advancedsearch API + metadata API).
No Scribd, no lesson files written, no GitHub touched.
**Job:** DISCOVERY ONLY — next 10 books for the next reader batch (escalation toward
40 concurrent workers).

## Method & cross-checks

- Read first: `PROGRESS.md` (spot-checked the archive/Scribd counted lists),
  `ARCHIVE_DRAWING.md` (both ranked top-30 slices + scout-2 batch S2-1–S2-10 and its
  reserves + scout-3 assignments §384), `ARCHIVE_DRAWING_SCOUT3.md` (S3-1–S3-10,
  reserves R1–R5, verified extras), `DRAWING.md` (Scribd drawing-500 list),
  `DRAWING100_CANON.md`, `TOP30_DRAWING.md`.
- Built a collision list of 283 identifiers from those files + `teach/archive/*.md`
  lesson filenames; every candidate below was checked against it (identifier grep)
  before listing.
- Advancedsearch queries run (all `mediatype:texts`, year-filtered `[1800 TO 1928]`
  unless noted):
  1. `title:(charcoal) AND title:(drawing)` — 108 hits, 50 rows examined.
  2. `title:(pastel) AND mediatype:texts` — 479 hits, 50 rows examined.
  3. `title:(still life) AND title:(painting OR drawing)` — 82 hits, 50 rows examined.
  4. `title:(drapery) AND mediatype:texts` — 134 hits, 50 rows examined.
  5. `title:(etching) AND title:(drawing OR art OR painting)` — 94 hits, 50 rows examined.
  6. `title:(crayon) AND title:(drawing OR painting)` — 26 hits, all examined.
  7. `title:(miniature) AND title:(painting)` — 215 hits, 50 rows examined.
  8. `creator:(Vanderpoel) AND title:(figure)` — 19 hits, all examined.
  9. `title:(oil painting) AND year:[1800 TO 1928]` — 176 hits, 50 rows examined.
  10. `title:(drawing) AND title:(hands OR hand)` — 177 hits, 50 rows examined.
  11. `title:(watercolour OR watercolor) AND title:(painting) AND year:[1800 TO 1928]` —
      4 hits (query returned almost nothing — the year filter behaves oddly here;
      watercolour already covered by scout-3, not re-run).
- Verification: every candidate below was checked via the metadata API
  (`archive.org/metadata/<id>`) — `_djvu.txt` present with exact byte size, date,
  and `possible-copyright-status` recorded. 24 metadata checks in this run, all
  confirmed a `_djvu.txt`; nothing was padded.
- No 429 rate-limit was hit in this run (11 search calls + 24 metadata calls,
  2–3 s gaps).

## Ranked candidates S4-1–S4-10 (all PD + `_djvu.txt` verified)

| # | Identifier | Title | Author | Year | `_djvu.txt` bytes (verified) | Rights basis | Notes (why it fits, caveats) |
|---|---|---|---|---|---|---|---|
| S4-1 | `gri_33125003362106` | Painting Popularly Explained: including fresco, oil, tempera, mosaic, encaustic, water-colour, miniature, missal, painting on pottery, porcelain, enamel, glass, &c., with historical sketches of the progress of the art | Thomas John Gullick & John Timbs | 1859 | 893,894 | PD — `NOT_IN_COPYRIGHT` | **General painting techniques — largest text layer in this batch.** Covers fresco, oil, tempera, mosaic, encaustic, watercolour, miniature in one volume. Duplicate scans `paintingpopular00timbgoog` (1864) / `paintingpopularl00gull` (1876) NOT used. |
| S4-2 | `potspansorstudie00byea` | Pots and Pans; or, Studies in Still-Life Painting | Arthur Edwin Bye | 1921 | 412,196 | PD by date (1921, pre-1929); rights field blank in metadata | **Still life — a NEW topic for the track** (first dedicated still-life teaching book). Duplicate scans `potspansorstudie00byea_0` / `potsandpansorstu001102mbp` NOT used. |
| S4-3 | `stilllifefigured0000elko` | Still Life and Figure Drawing | E. L. Koller | 1916 | 565,714 | PD by date (1916, pre-1929); rights field blank in metadata | **Still life + figure drawing combined** — second-largest text layer in this batch. School-textbook format; reader should weight the drawing instruction over any exam-style framing. |
| S4-4 | `gri_33125012646291` | The Painter in Oil: a complete treatise on the principles and technique necessary to the painting of pictures in oil colors | Daniel Burleigh Parkhurst | 1898 | 461,017 | PD — `NOT_IN_COPYRIGHT` | **Oil painting — complete treatise**, principles + technique. Getty scan. Complements the counted Solomon/Speed/Collier oil lessons with a later American voice. |
| S4-5 | `paintersmethodsm0000laur` | The Painter's Methods & Materials: the handling of pigments in oil, tempera, water-colour & in mural painting, the preparation of grounds & canvas, & the prevention of discolouration, together with the theories of light & colour applied to the making of pictures | Arthur Pillans Laurie | 1926 | 495,735 | PD by date (1926, pre-1929); rights field blank in metadata | **Materials & methods — a NEW topic for the track** (pigments, grounds, canvas prep, discolouration, light & colour theory). |
| S4-6 | `cu31924015757457` | The Treatment of Drapery in Art | G. Woolliscroft Rhead | 1904 | 147,840 | PD by date (1904, pre-1929); rights field blank in metadata | **Drapery / folds — a NEW topic for the track** (fills the drapery gap flagged in slice 1, gap #4: no dedicated pre-1929 drawing-drapery manual had been found). |
| S4-7 | `gri_c00033125008522282` | The Art of Painting Portraits, Landscapes, Animals, Draperies, Satins, &c. in Oil Colours, practically explained by coloured palettes | John Cawse | 1840 | 76,776 | PD — `NOT_IN_COPYRIGHT` | **Multi-topic oil manual** — portraits + landscapes + animals + draperies in one early book, with coloured palettes. Text layer moderate (76 KB); plate-heavy — read visually too. |
| S4-8 | `etchersetchingch00penn_0` | Etchers and Etching: chapters in the history of the art, together with technical explanations of modern artistic methods | Joseph Pennell | 1926 | 532,752 | PD by date (1926, pre-1929); rights field blank in metadata | **Etching — a NEW topic for the track** (history + modern technique). FLAG for coordinator: same author (Joseph Pennell) as the counted *Modern Illustration* lesson (`modernillustrat00penngoog`, slice 1 #4) — a DIFFERENT book, but same-author as a counted lesson, like the held Cross/Fowler cases; assign only on coordinator call. The 1936 reprint `etchersetchingch0000penn` is NOT PD — do not use. |
| S4-9 | `gri_33125011166408` | Graphic Delineation: a practical treatise on the art of etching, or, Manner of copying pictures and drawings by a method at once scientific, tasteful, and amusing | John Hassell | 1826 | 37,642 | PD — `NOT_IN_COPYRIGHT` | **Etching treatise** — practical, process-focused companion to S4-8. FLAG: thin text layer (<50 KB) — plate book, visual read needed. |
| S4-10 | `crayonchalkpenci00clay` | Crayon, Chalk, and Pencil Drawing | Gertrude L. Clayton | 1911 | 101,800 | PD — LoC: "unaware of any copyright restrictions for this item" | **Crayon / chalk / pencil — a NEW medium topic for the track.** |

## Reserves (also verified PD + `_djvu.txt`; held for the next batch)

| # | Identifier | Title | Author | Year | `_djvu.txt` bytes | Rights | Note |
|---|---|---|---|---|---|---|---|
| R1 | `morsesmanualofar00mors` | Morse's Manual of Art: a self teacher in all branches of decorative art, embracing almost every variety of painting and drawing … pastel and crayon drawing, etc. | D. D. Morse | 1884 | 403,023 | PD by date (1884); rights field blank | Broad self-teacher incl. pastel & crayon; some sections are craft/decorative, not drawing — reader should weight the drawing sections (same caveat class as S3-6 Day). |
| R2 | `amateurartistoro00dela` | The Amateur Artist; or, Oil and Water Color Painting Without the Aid of a Teacher | Frances George Delamotte | 1906 | 325,137 | PD by date (1906); rights field blank | Self-teaching oil + watercolour, nine branches of decorative art. NOTE: a different Delamotte from the counted Philip Henry Delamotte (sketching, S2-9) — same surname, different person/book. |
| R3 | `paintinginoilam00mclagoog` | Painting in Oil: a manual for use of students | M. Louise McLaughlin | 1888 | 135,860 | PD — `NOT_IN_COPYRIGHT` | Oil manual for students. Duplicate scan `paintinginoilam01mclagoog` NOT used. |
| R4 | `artlandscapepai01eastgoog` | The Art of Landscape Painting in Oil Colour | Alfred East | 1910 | 196,280 | PD — `NOT_IN_COPYRIGHT` | Landscape in oils; complements the counted Williams landscape-in-oils lesson with a later voice. |
| R5 | `gri_arspictoriao00brow` | Ars Pictoria: or, An Academy treating of drawing, painting, limning and etching | Alexander Browne | 1669 | 244,762 | PD — `NOT_IN_COPYRIGHT` | Earliest academy-style manual in this batch (drawing/painting/limning/etching + symmetry plates). CAVEAT: 17th-century spelling — OCR rough in places; visual read alongside the text layer. |

## Further verified extras (metadata-checked this run, not ranked — for a future scout)

- `gri_33125008739464` — Fielding, *The Art of Engraving* (etching, soft-ground, line
  engraving, chalk/stipple, aquatint, mezzotint, lithography, wood engraving), 1844,
  198,241 B, `NOT_IN_COPYRIGHT`. FLAG: same author (T. H. Fielding) as the scout-3
  extra assigned to W10-224 (*On Painting in Oil and Water Colours*, 1839) — hold for
  a coordinator call, same pattern as S4-8.
- `flowerstilllifep0000holm` — Holme (ed.), *Flower and Still Life Painting*, 1928,
  91,346 B, PD by date (1928); rights field blank. Flowers + still life; complements
  S4-2/S4-3.
- `ibbetson-1828-an-accidence-or-gamut-of-painting-in-oil` — Ibbetson, *An Accidence,
  or Gamut, of Painting in Oil*, 1828, 64,845 B, PD by date. CAVEAT: text file is
  named `Ibbetson 1828 An_Accidence_Or_Gamut_of_Painting_in_Oil_djvu.txt`
  (spaces/caps), NOT `<id>_djvu.txt` — same class as the DLI items in scout-3.
- `handbookelement00handgoog` — *The Hand-Book of the Elements of Painting in Oil*,
  1842, 34,913 B, `NOT_IN_COPYRIGHT`. Thin text layer (<50 KB); anonymous author
  ("Handbook").
- `dupasteltraitde00jozagoog` — Jozan, *Du pastel* (treatise on pastel: composition,
  fabrication, use in painting), 1847, 118,739 B, `NOT_IN_COPYRIGHT`. FLAG: French
  language — assign only if a French-capable reader is available.
- `decorativepainti00sawa` — Saward, *Decorative Painting: a practical handbook of
  painting & etching upon various objects & materials*, 1910, 379,368 B, PD by date.
- `treatiseonartist00weis` — Weisman, *A Complete Treatise on Artistic Retouching,
  Modeling, Etching, Art and Nature, Art and Photography, Character, Chiaroscuro,
  Composition, Style and Individuality*, 1903, 273,521 B, PD by date. Mixed topics;
  reader should weight the drawing/etching/composition chapters.
- `practicalhandboo00harp` — Harper, *A Practical Hand-book of Drawing for Modern
  Methods of Reproduction*, 1894, 180,089 B, PD by date. Drawing for print
  reproduction — adjacent to the counted Pennell *Modern Illustration*.
- `originaltreatis00merrgoog` — Merrifield, *Original Treatises, dating from the
  XIIth to the XVIIIth centuries, on the arts of painting: in oil, miniature,
  mosaic, and on glass*, 1849, 1,432,041 B, `NOT_IN_COPYRIGHT`. Largest text layer
  found this run, but it is translations of historical treatises (art history as
  much as teaching) — reserve-grade, not ranked.

## Checked and excluded (with reason — no padding)

- **Already counted / assigned (collisions found in the searches):**
  - Vanderpoel *The Human Figure* — DONE twice over (TOP-30 lesson W7-01 +
    drawing-500 W10-87); every archive.org copy (`human-figure-john-vanderpoel`
    1907, `humanfigure0000unse_h4b2` 1921, `bwb_S0-BSO-550`, `humanfigure0000john`)
    is the same counted work — NOT re-listed.
  - Cross *Light and Shade* (`lightshadewithch00crosuoft` / `lightandshadewi01crosgoog`,
    1897) — HELD (same author as counted Cross lesson); not re-listed.
  - Karl Robert *Le fusain* (`lefusaincharcoa00meusgoog`, 1880) — French edition of
    the counted S2-7 charcoal book; same work, not re-listed.
  - Muckley *Manual on Fruit & Still-Life Painting* (`manualonfruitsti00muck`, 1890)
    — same author as the counted Muckley flower manual (slice 1 #26); same-author
    pattern, held — not listed (the still-life topic is covered instead by the
    unrelated Bye and Koller books, S4-2/S4-3).
  - Muckley *Handbook for Painters* (`handbookforpaint00muck`, 1880) — same author,
    same reason.
  - Collier oil manuals (`manualofoilpaint00coll`, `manualofoilpaint0000honj`,
    `in.ernet.dli.2015.95244`) — same author as the counted Collier oil manual
    (slice 1 #10); not listed.
  - Fielding *On Painting in Oil and Water Colours* (`gri_33125012280588`, 1839) —
    already assigned W10-224 (scout-3 extra); not re-listed. Its sibling Fielding
    engraving book is in the extras above with a flag, not ranked.
  - Pennell *Modern Illustration* (`modernillustrat00penngoog`) — counted; the NEW
    Pennell etching book is ranked S4-8 with a same-author FLAG, not silently.
  - Enfield *Young Artist's Assistant* (`youngartistsassi00enfiuoft`) — assigned
    W10-209 (S3-4); appeared again in the crayon query, not re-listed.
  - Day *Art Recreations* (`artrecreationsbe00dayh`) — assigned W10-211 (S3-6);
    appeared again in the crayon query, not re-listed.
  - Francia *Character of Trees* (`gri_33125009359627`, 1813) — already in the
    replacement pool per the brief; NOT re-listed here.
  - Bridgman *Drawing the Draped Figure* (2 identifiers) — Bridgman is the parked
    case; not listed.
- **Duplicates of ranked/reserve books (same work, second scan — not counted twice):**
  `paintingpopular00timbgoog` / `paintingpopularl00gull` (dups of S4-1),
  `potspansorstudie00byea_0` / `potsandpansorstu001102mbp` (dups of S4-2),
  `paintinginoilam01mclagoog` (dup of R3), `etchersetchingch0000penn` (1936 reprint
  of S4-8 — also NOT public domain, do not use).
- **In-copyright modern books — NOT candidates:** Lumsden *Art of Etching* 1962
  reprint (`artofetchingcomp0000lums`, `artofetching0000eslu`), Rodwell *Drawing: a
  complete course* 2004, Fitzgerald *Painting and drawing in charcoal and oil*
  1959, Graves *Life drawing in charcoal* 1994, Goldman *Charcoal drawing* 1996,
  Hogarth *Dynamic Wrinkles and Drapery* (in copyright), Barber/Barrington
  still-life/drawing books 2004–2013, Graham still-life books 2001–2004.
- **Off-topic / not teaching books:** the charcoal query was dominated by digital
  charcoal drawings (Charles W. Bailey Jr.) and JSTOR journal articles; the pastel
  query by exhibition catalogues, paint-product listings and novels; the drapery
  query by drapery-hardware catalogues and upholstery manuals; the miniature query
  by Indian/Persian miniature-painting art history and 3D-printer accessories;
  the hands query by engineering/hand-railing and unrelated "hand" hits; the oil
  query by Eastlake *Materials for a History of Oil Painting* (art history, not
  teaching — excluded on that ground) and exhibition catalogues. All excluded,
  not padded.
- **No new animal-drawing teaching book found** in this run; animal drawing remains
  covered only by Weigall (counted), Noble (counted) and the assigned Tayler reserve.
- **No dedicated pre-1929 "drawing hands" manual found** — hands are taught inside
  figure books (Vanderpoel, Bridgman, etc.); the hands query returned no usable
  standalone title.

## Bottom line

**10 new verified-READABLE PD books ready to assign (S4-1–S4-10) + 5 verified reserves**,
covering four NEW topics for the track — still life (S4-2, S4-3), drapery/folds
(S4-6, plus S4-7), etching/engraving (S4-8, S4-9), crayon/chalk/pencil (S4-10) —
plus general painting techniques (S4-1, largest text layer: 893,894 B), oil-painting
method (S4-4, S4-5) and multi-topic oil (S4-7). Two thin/plate-book flags (S4-9
Hassell 37,642 B; S4-7 Cawse 76,776 B, plate-heavy) and one same-author flag
(S4-8 Pennell — coordinator call, same pattern as scout-3's S3-10). All 24 metadata
checks in this run confirmed a `_djvu.txt`; nothing was padded.
