# Archive.org Drawing Scout Report — Scout-3 (W10-205, Wave 10)

**Scout date:** 2026-12-03. **Source:** archive.org only (advancedsearch API + metadata API
+ direct `_djvu.txt` GET range-checks). No Scribd, no lesson files written, no GitHub touched.
**Job:** DISCOVERY ONLY — next 10 books for readers W10-206+.

## Method & cross-checks

- Read `ARCHIVE_DRAWING.md` (both ranked top-30 slices + scout-2 batch S2-1–S2-10 and its
  reserves) and `ARCHIVE_DRAWING_SCOUT2.md` first; checked `teach/archive/*.md` filenames
  (40 lesson files) for already-counted books.
- Advancedsearch queries run (all `mediatype:texts`, year-filtered `[1800 TO 1928]` unless noted):
  1. `title:(pen AND ink)` — 126 hits, 50 rows examined.
  2. `title:(flowers) AND title:(drawing OR painting)` — 14 hits, all examined.
  3. `title:(portrait) AND title:(drawing OR painting)` — 58 hits, 50 rows examined.
  4. `title:(trees) AND title:(drawing OR sketching OR painting)` — 9 hits, all examined.
  5. `title:(landscape) AND title:(painting)` — 142 hits, 50 rows examined.
  6. `title:(lettering)` — 162 hits, 50 rows examined.
  7. `title:(animal) AND title:(drawing OR painting)` — 17 hits, all examined.
  8. `title:(watercolour OR watercolor)` — 46 hits, all examined.
  9. `title:(drawing) AND creator:(Howard)` — 16 hits, all examined (to check the Howard
     *Science of Drawing* tree volume).
- Verification: every candidate below was checked via the metadata API
  (`archive.org/metadata/<id>`) — `_djvu.txt` present with byte size, date, and
  `possible-copyright-status` recorded. Two DLI items (S3-5, S3-7) were additionally confirmed
  by direct GET of the first 400 bytes of the text file (real OCR text read, title confirmed).
- No 429 rate-limit was hit in this run (9 search calls + 32 metadata calls + range GETs,
  2–3 s gaps).

## Ranked candidates S3-1–S3-10 (all PD + `_djvu.txt` verified)

| # | Identifier | Title | Author | Year | `_djvu.txt` bytes (verified) | Rights status | Notes (why it fits, caveats) |
|---|---|---|---|---|---|---|---|
| S3-1 | `artisticanatomyo00cole` | The Artistic Anatomy of Trees: their structure & treatment in painting | Rex Vicat Cole | 1920 | 461,362 | PD — `NOT_IN_COPYRIGHT` | **Trees — a new topic for the track** (structure/anatomy of trees, treatment in painting). Largest trees text layer found. Same author as the counted Cole *Perspective for Artists* lesson-source, different book. Duplicate 1915 copy `artisticanatomyo1915cole` (453,905 B) NOT used. |
| S3-2 | `elementsofpenand00inte` | Elements of Pen-and-Ink Rendering; Rendering with Pen and Brush; Elements of Water-Color Rendering; Rendering in Water Color; Drawing from Cast; Elements of Figure Drawing; Drawing from the Figure | International Library of Technology | [c1905] | 777,991 | PD — `NOT_IN_COPYRIGHT` | **Pen & ink — first dedicated pen-and-ink manual in the track**, plus figure drawing and watercolour in one volume. Largest text layer in this batch. Duplicate scan `elementsofpenand0000vari` (686,587 B, same 1905 work) NOT used. |
| S3-3 | `gri_c00033125013145921` | The Theory and Practice of Landscape Painting in Water-Colours, illustrated by a series of twenty-six drawings | George Barnard | 1885 | 681,577 | PD — `NOT_IN_COPYRIGHT` | Landscape in watercolour, theory + practice, 26 drawings. Getty scan. Second-largest text layer in this batch. |
| S3-4 | `youngartistsassi00enfiuoft` | Young Artist's Assistant; or, Elements of the Fine Arts, containing the principles of drawing, painting in general, crayon painting, oil painting, portrait painting, miniature painting, designing, colouring, engraving, &c. | William Enfield | 1822 | 603,228 | PD — `NOT_IN_COPYRIGHT` | **General foundations** — principles of drawing + painting in general + crayon/oil/portrait/miniature in one early manual. Good beginner spine. |
| S3-5 | `in.ernet.dli.2015.105487` | Writing and Illuminating, and Lettering | Edward Johnston | 1906 | 541,716 | PD by date (1906, pre-1929); rights field blank in metadata | **Lettering / calligraphy classic** (Johnston). CAVEAT: DLI item — the text file is named `2015.105487.Writing-And-Illuminating-And-Lettering_djvu.txt`, NOT `<id>_djvu.txt`; direct GET confirmed real OCR text. |
| S3-6 | `artrecreationsbe00dayh` | Art Recreations; being a complete guide to pencil drawing, oil painting, water-color painting, crayon drawing and painting, painting on ground glass, Grecian painting, antique painting, oriental painting, sign painting, theorem painting, &c. | Henry Day | 1873 | 433,502 | PD — `NOT_IN_COPYRIGHT` | **Broad multi-medium guide** — pencil, oil, watercolour, crayon in one book; fills several thin topics at once. Some sections (theorem painting, wax work, taxidermy) are craft, not drawing — reader should weight the drawing sections. |
| S3-7 | `in.ernet.dli.2015.167812` | The Art of Portrait Painting | The Hon. John Collier | 1910 | 218,382 | PD by date (1910, pre-1929); rights field blank in metadata | **Portrait painting.** CAVEAT: DLI item — text file named `2015.167812.The-Art-Of-Portrait-Painting_djvu.txt`, NOT `<id>_djvu.txt`; direct GET of first 400 bytes confirmed real OCR text (title page). Same author as the counted Collier oil manual, different book. |
| S3-8 | `landscapepainti01harrgoog` | Landscape Painting | Birge Harrison | 1909 | 218,633 | PD — `NOT_IN_COPYRIGHT` | Landscape painting (theory + practice). Complements Barnard (S3-3) with a later, American voice. |
| S3-9 | `teacherofflowers00camp` | The Teacher of Flowers and Fruit Painting | D. M. Campana | 1924 | 168,654 | PD — LoC: "unaware of any copyright restrictions for this item" | **Flowers & fruit painting** — first dedicated flower-painting teaching book in the track besides the counted Muckley manual (which is oil from nature; this is flowers + fruit). Duplicate copy `teacherofflowers00campiala` (169,431 B, `NOT_IN_COPYRIGHT`, undated `[19--?]`) NOT used. |
| S3-10 | `cu31924008632493` | Portrait and Figure Painting | Frank Fowler | 1894 | 159,338 | PD by date (1894, pre-1929); rights field blank in metadata | **Portrait + figure painting combined.** FLAG for coordinator: same author (Frank Fowler) as the counted charcoal lesson (`drawingsincharco00fowlrich`, S2-6) — a DIFFERENT book, but same-author as a counted lesson, like the held Cross case; assign only on coordinator call. |

## Reserves (also verified PD + `_djvu.txt`; held for the next batch)

| # | Identifier | Title | Author | Year | `_djvu.txt` bytes | Rights | Note |
|---|---|---|---|---|---|---|---|
| R1 | `studiesoftreesle00need` | Studies of Trees: lessons in foliage contrasts, oak, ash, beech | J. Needham | 1884 | 122,701 | PD by date (1884); rights field blank | Trees — companion to S3-1 (species-by-species foliage lessons). |
| R2 | `plainguidetoland00ivey` | A Plain Guide to Landscape Painting and Sketching from Nature | John Ivey | 1891 | 151,598 | PD — LoC "unaware of any copyright restrictions" | Landscape + sketching. Scout-2's unmetered extra, now metadata-verified. |
| R3 | `letteringforcomm00gordrich` | Lettering for Commercial Purposes | William Hugh Gordon | [1918] | 213,788 | PD — `NOT_IN_COPYRIGHT` | Lettering — commercial/pen-and-brush use; complements Johnston (S3-5). |
| R4 | `verefosterssimpl00fost` | Vere Foster's Simple Lessons in Water-Color: Flowers | Vere Foster | 1884 | 78,278 | PD by date (1884); rights field blank | Flowers in watercolour, 8 facsimiles + outline drawings; thin-ish text layer (plate book — read visually too). |
| R5 | `with-pen-and-ink-by-james-hill` | With Pen and Ink | James Hill | 1913 | 83,554 | PD by date (1913); rights field blank | Pen & ink companion to S3-2. CAVEAT: text file is named `With Pen and Ink by James Hill_djvu.txt` (spaces/caps), NOT `<id>_djvu.txt`. |

## Further verified extras (metadata-checked this run, not ranked — for a future scout)

- `gri_33125009359627` — Francia, *Progressive Lessons… Character of Trees*, 1813, 14,073 B,
  `NOT_IN_COPYRIGHT`. Verified (scout-2's unverified candidate, now confirmed) but text layer
  very thin — plate book, visual read needed; not ranked.
- `studiesoftreesfi00need` — Needham/Foster, *Studies of Trees: fir, larch, elm…*, 1895
  (companion volume to R1; not individually size-checked — verify via metadata before assigning).
- `in.ernet.dli.2015.216809` — Frank Howard, *The Science of Drawing, Part I: Trees*, 1839,
  43,361 B (DLI-named text file `2015.216809.The-Science_djvu.txt`; thin text layer; same author
  as the counted Howard Part III figure lesson — different part, flag like S3-10).
- Portrait extras, all PD-by-date with `_djvu.txt` verified: `hintstoyoungpain00sull`
  (Sully, *Hints to Young Painters… Portrait-Painting*, 1873, 52,619 B);
  `practicaldirect00merrgoog` (Merrifield, *Practical Directions for Portrait Painting in
  Water Colours*, 1850/1851, 85,657 B, `NOT_IN_COPYRIGHT`); `treatiseonport00hayn` (Haynes,
  *A Treatise on Portrait Painting from Life*, 1887, 179,929 B);
  `progressivelesso00lond` (*Progressive Lessons… Art of Portrait Painting*, anonymous, 1828,
  69,999 B); `practicalhintson00burn` (Burnet, *Practical Hints on Portrait Painting*, 1850,
  139,264 B — same author as counted Burnet light-and-shade lesson, different book).
- Landscape extras, all PD with `_djvu.txt` verified: `landscapepaintin00burn` (Burnet,
  *Landscape Painting in Oil Colours*, 1849, 162,929 B — same author as counted Burnet lesson,
  different book); `gri_33125012280588` (Fielding, *On Painting in Oil and Water Colours, for
  Landscape and Portraits*, 1839, 258,384 B, `NOT_IN_COPYRIGHT`);
  `cu31924020704270` (Ganz, *Practical Hints on Painting, Composition, Landscape, and Etching*,
  1905, 133,710 B).
- Lettering extras, all PD with `_djvu.txt` verified: `elementsofletter0000fred` (Goudy,
  *Elements of Lettering*, 1922, 45,083 B — thin text layer); `davidspracticall00hack`
  (Hackes/Binger, *Davids' Practical Letterer*, 1903, 139,720 B, LoC "unaware of any copyright
  restrictions").
- `artofpaintinginw00bowl` — Bowles, *The Art of Painting in Water-Colours… Landscapes,
  Flowers, &c.*, 1826, 116,060 B, PD by date (rights field blank) — watercolour landscapes +
  flowers; not ranked only because S3-3/S3-9 cover the same ground.

## Excluded (with reason — no padding)

- **Duplicates of ranked/reserve books (same work, second scan — not counted twice):**
  `elementsofpenand0000vari` (dup of S3-2), `artisticanatomyo1915cole` (1915 ed. of S3-1),
  `teacherofflowers00campiala` (dup of S3-9). Also `studiesinanimalp00tayl` /
  `studiesinanimalp00tayl_2` (Tayler animal painting — already a scout-2 reserve, assigned).
- **Already counted / assigned:** everything in the two top-30 slices and the scout-2 batch +
  reserves (Cross, Brown, Wilson, Noble, Weigall, Bridgman, Bement, Hatton, Lutz, Herrick,
  Nicholson/Fielding, Norton, Ellis, Green, Fowler charcoal, Karl Robert, Goupil, Delamotte,
  Smith outdoor sketching, Littlejohns, Penley, Rowbotham, Tayler, Sprinck, Guérin, etc.);
  `vilppu-drawing-manual` (lesson file exists in `teach/archive/`).
- **In-copyright modern books — NOT candidates:** Loomis, Hogarth, Hampton, Hultgren, Gallwey,
  Goldstein and all other post-1929 titles encountered; Thorndike cartooning (blocked, scout-2).
- **Off-topic / not teaching books:** watercolour query was dominated by Sotheby's auction
  catalogues, exhibition catalogues and the Andrew Garrett fish-drawings sets (excluded);
  animal query returned history (Gilbey *Animal Painters of England*), art-history (Howe
  *Animal Life in Italian Painting*) and JSTOR journal articles (excluded); pen-and-ink query
  returned mostly literary "pen and ink sketches" (Dix, Fraser, Macrae) and catalogues (excluded);
  portrait query returned portrait *galleries* and single-portrait histories (excluded).
- **No new animal-drawing teaching book found** in this run beyond the already-assigned Tayler
  reserve; animal drawing remains covered only by Weigall (counted) and Noble (counted).
- **Cross *Light and Shade* still held** for a coordinator call (same-author-as-counted case,
  per scout-2) — not re-listed here; S3-10 (Fowler) and the Howard/Burnet extras above are the
  same pattern and are flagged the same way.

## Bottom line

**10 new verified-READABLE PD books ready to assign (S3-1–S3-10) + 5 verified reserves**,
covering trees (new topic), pen & ink (new topic), landscape ×2, portrait ×2, lettering,
flowers, and general foundations — the topics the earlier slices flagged as thin, with no
further sketching-from-nature or charcoal/pastel repetition. All 32 metadata checks in this
run confirmed a `_djvu.txt`; nothing was padded.
