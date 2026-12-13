# Archive.org Drawing Track — Discovery (ARCHIVE_DRAWING.md)

**Track:** Living Pen teaching program, wave 5 — NEW archive.org drawing track.
**Target:** 30,000 drawing-teaching books overall (all scouts combined).
**Method:** archive.org advancedsearch API (`advancedsearch.php`, `mediatype:texts`, title queries,
`rows=50`) + per-item metadata API (`archive.org/metadata/<identifier>`) to verify the
`_<identifier>_djvu.txt` full-text file and the `possible-copyright-status` field.
**Rule applied:** prefer items WITH a `_djvu.txt` file (direct fast text layer) and PUBLIC-DOMAIN
items (pre-1929 / `NOT_IN_COPYRIGHT`). No Scribd, no lesson files written here — discovery only.
**Scout slices are appended as separate headed sections; do not overwrite another scout's section.**

---

## Slice: illustration, painting (watercolor/oil/acrylic), calligraphy/lettering, manga/anime/cartooning, children's illustration, landscape/environment, animals, clothing/folds, light and shadow, digital drawing, sketching

**Scout date:** 2026-12-02. **Source:** archive.org only.

### Counts (this slice)

| Measure | Count |
|---|---|
| Advancedsearch queries run | 13 (drawing; watercolour/watercolor; calligraphy/lettering; manga/cartoon; illustration; cartooning/"how to draw"; sketching/light-and-shade/chiaroscuro; "oil painting"; landscape+drawing/painting; animal drawing; drapery/costume/fashion illustration; drawing for children; digital drawing/acrylic) |
| Result rows examined (first 50 per query, 29 for the children's query) | 629 |
| Distinct on-topic teaching books identified in this slice (after de-duplication, best estimate from the result pages) | ~110 |
| Of those, in the ranked top 30 below | 30 |
| `_djvu.txt` verified present via metadata API (8 items checked, 8 confirmed) | 8 verified; remaining top-30 items NOT individually metadata-checked — marked "not verified" below (they are Google Books / Getty / Boston Public Library / Library of Congress scans of pre-1929 books, the same scan families as the 8 verified ones, so a `_djvu.txt` is likely but NOT confirmed) |
| Scanned-images-only (no `_djvu.txt` found) | 0 among the 8 metadata-checked; 0 confirmed overall — no scanned-only item was established in this slice |
| Public-domain (pre-1929 or `NOT_IN_COPYRIGHT` in metadata) | 29 of the top 30 (see table; #30 is 1928, still pre-1929) |
| In-copyright modern items noted but NOT ranked in the top 30 | many (see Gaps) |
| Duplicate identifiers found (same book under 2+ identifiers) | ~20 duplicate identifiers across ~7 titles (see Duplicates) |
| Not found / unreadable / off-topic rows in the 629 examined | ~500 rows were off-topic for this slice (manga comics themselves, not instruction; novels; ERIC papers; auction/exhibition catalogues; technical/engineering drawing; patents; DTIC reports; sheet music; unrelated "drawing" hits) — excluded, not padded |

**Honest distinct-count note for the track total:** the raw `numFound` figures from the
queries are wildly inflated (e.g. title:drawing = 9,201; title:manga/cartoon = 30,051 — the
latter is almost entirely manga comics, not teaching books). The REAL distinct,
on-topic, public-domain teaching-book count found in this slice is **~110**, not thousands.
The 30,000 overall target cannot be met from this slice alone; it will need the other
scouts' slices plus deeper paging (pages 2+ of each query were not examined) and
subject-based searches.

### Ranked top 30 candidates (this slice)

`_djvu.txt` column: **YES (verified)** = confirmed in the metadata file list;
**likely** = not individually checked, same scan family as verified items.
Rights: **PD** = public domain (pre-1929 and/or `NOT_IN_COPYRIGHT` in metadata).

| # | Identifier | Title | Author | Year | _djvu.txt | Rights | Teaching notes |
|---|---|---|---|---|---|---|---|
| 1 | `gri_33125008530426` | Cipriani's Rudiments of drawing | Giovanni Battista Cipriani | 1796 | YES (verified, 105 KB) | PD — `NOT_IN_COPYRIGHT` (Getty) | Foundational figure-drawing plates; earliest in slice. Text layer thin (plates book) — read visually as well. **DONE 2026-12-02 (W6-21): lesson 73 rules / 10 ex.** |
| 2 | `artdrawinginper00unkngoog` | The Art of Drawing in Perspective | — | 1797 | YES (verified, 124 KB) | PD (1797) | Perspective — core Living Pen skill. **DONE 2026-12-02 (W8-13): lesson 36 rules / 10 ex., demo exit 0, 4 figures.** |
| 3 | `freehanddrawingl00cros` | Free-hand drawing, light and shade and free-hand perspective | Anson K. Cross | 1904 | YES (verified, 289 KB) | PD | Directly covers TWO slice topics: light & shade + perspective. 172 pp + plates. **DONE 2026-12-02 (W6-04, PROGRESS §93): lesson 30 rules / 10 ex., archive/cross-freehand-drawing.md.** |
| 4 | `modernillustrat00penngoog` | Modern illustration | Joseph Pennell | 1895 | YES (verified, 184 KB) | PD — `NOT_IN_COPYRIGHT` | Illustration core text; reproduction of drawings for print. **DONE 2026-12-02 (W8-01, PROGRESS §165): lesson 36 rules / 10 ex.** |
| 5 | `gri_33125014432484` | Practical hints on light and shade in painting | John Burnet | 1826 | YES (verified, 94 KB) | PD — `NOT_IN_COPYRIGHT` (Getty) | Light & shadow from Italian/Flemish/Dutch masters. **DONE 2026-12-02 (W8-02, PROGRESS §163): lesson 36 rules / 10 ex.** |
| 6 | `hintsforsketchi01hattgoog` | Hints for Sketching in Water-colours from Nature | Thomas Hatton | 1853 | likely | PD (1853) | Sketching + watercolour from nature. **DONE 2026-12-02 (W8-11, PROGRESS §164): lesson 36 rules / 10 ex.** |
| 7 | `sketchingandren00guptgoog` | Sketching and rendering in pencil | Arthur Leighton Guptill | 1922 | YES (verified, 463 KB) | PD — `NOT_IN_COPYRIGHT` | Sketching core text; also architectural rendering. **DONE 2026-12-02 (W6-08): lesson 30 rules / 10 ex.** |
| 8 | `practiceoilpain00sologoog` | The practice of oil painting and of drawing as associated with it | Solomon J. Solomon | 1911 (metadata date 1911; search year 1910) | YES (verified, 273 KB) | PD — `NOT_IN_COPYRIGHT` | Oil painting + drawing together; 399 images. **DONE 2026-12-02 (W6-12): lesson 41 rules / 10 ex.** |
| 9 | `sciencepracticeo0000haro` | The science & practice of oil painting | Harold Speed | 1926 | YES (verified, 466 KB) | PD (1926) | Oil technique + colour science; Speed is a classic teacher. **DONE 2026-12-02 (W8-12): lesson 46 rules / 10 ex., demo exit 0, 4 figures.** |
| 10 | `manualofoilpaint00coll_0` | A manual of oil painting | John Collier | 1889 | likely | PD (1889) | Straight oil-painting manual. **DONE 2026-12-02 (W8-14, PROGRESS §177): lesson 40 rules / 10 ex.** |
| 11 | `artpaintinginoi01taylgoog` | The Art of Painting in Oil and in Fresco | Mérimée / trans. W. B. S. Taylor | 1839 | YES (verified, 534 KB) | PD (1839) | Historical oil + fresco technique; includes history of materials. **DONE 2026-12-02 (W8-17): lesson 40 rules / 10 ex., demo exit 0, 4 figures.** |
| 12 | `aguidetoanimald00weiggoog` | A guide to animal drawing | Charles Harvey Weigall | 1862 | YES (verified, 87 KB) | PD — `NOT_IN_COPYRIGHT` | Animals core text; horse/anatomy focus, 117 images. **DONE 2026-12-02 (W6-28, sprint): lesson 28 rules / 10 ex., `_djvu.txt` 2,361 lines retained (SHA 832bfc63…f0c75), code exit 0, 3 figures.** |
| 13 | `zanerianmanualof00zane` | The Zanerian manual of alphabets and engrossing | C. P. Zaner | 1918 | YES (verified, 188 KB) | PD — LoC "unaware of any copyright restrictions" | Calligraphy/lettering core: round hand, engrossing, pen & brush art. 146 images. **DONE 2026-12-02 (W6-26, PROGRESS §123): lesson 40 rules / 10 ex.** |
| 14 | `letterslettering0000fran_r8b0` | Letters and Lettering | Frank Chouteau Brown | 1921 | likely | PD (1921) | Lettering treatise. **COUNTED 40/10 — Wave 10, W10-184 (PROGRESS §363): `_djvu.txt` L1–7388 read in full; 211 plates not seen as images (disclosed).** |
| 15 | `letteringinorna00daygoog` | Lettering in Ornament | Lewis Foreman Day | 1902 | likely | PD (1902) | Decorative use of lettering — lettering + ornament. **COUNTED 2026-12-03 (W10-185, QA145 CONDITIONAL PASS → FIX-61, PROGRESS §347 — 40 rules / 10 exercises)** |
| 16 | `freehandletteri02wilsgoog` | Free-hand Lettering | Victor Tyson Wilson | 1903 | likely | PD (1903) | Plain/practical lettering. **COUNTED 40/10 — Wave 10, W10-186 (PROGRESS §363): `_djvu.txt` L1–5384 read in full; 33 plates not visually examined (disclosed).** |
| 17 | `letteringfordraf00rein` | Lettering for draftsmen, engineers and students | Charles William Reinhardt | 1897 | likely | PD (1897) | Lettering for technical drawing. **COUNTED 2026-12-03 (W10-187, QA150 CONDITIONAL PASS → FIX-65, PROGRESS §358 — 40 rules / 10 exercises, 6 figures)** |
| 18 | `gri_33125013607151` | Principles of effect and colour, as applicable to landscape painting | G. F. Phillips | 1839 | YES (verified, 36,763 B) | PD (1839) | Landscape + colour/effect; Getty scan. **DONE 2026-12-02 (W8-21): lesson 38 rules / 10 ex., demo exit 0, 4 figures.** |
| 19 | `gri_33125009359684` | An essay on the study of nature in drawing landscape | W. M. Craig | 1793 | YES (verified, 24,291 B) | PD (1793) | Landscape drawing from nature; Getty scan. **DONE 2026-12-02 (W8-22): lesson 36 rules / 10 ex., `_djvu.txt` 605 lines read in full (wc -l verified by coordinator), demo exit 0, 4 figures; QA W8-QA14 PASS.** |
| 20 | `bim_eighteenth-century_three-essays-on-picture_gilpin-william_1792` | Three essays: on picturesque beauty; on picturesque travel; and on sketching landscape | William Gilpin | 1792 | YES (verified, 175,150 B) | PD (1792) | Landscape sketching + picturesque theory. **DONE 2026-12-02 (W8-23): lesson 40 rules / 10 ex., `_djvu.txt` 7,322 lines read in full, demo exit 0, 4 figures; QA W8-QA21 PASS.** |
| 21 | `figuredrawingfor00rimm` | Figure drawing for children | Caroline Hunt Rimmer | 1893 | YES (verified, 100,901 B) | PD (1893) | Children's illustration/figure teaching. (Same book also under `figure-drawing-for-children-by-caroline-hunt-rimmer-1893_202611` — duplicate, not used.) **DONE 2026-12-02 (W8-24): lesson 36 rules / 10 ex., `_djvu.txt` 3,119 lines read in full, demo exit 0, 4 figures; QA W8-QA15 FAIL (verbatim) → fixed in place → QA W8-QA20 re-check PASS; coordinator reworded 2 rule-title headings (Rules 18, 24) flagged by the re-check and re-verified 0 eight-gram overlaps.** |
| 22 | `drawingforyoung01grangoog` | Drawing for Young Children | Horace Grant | 1841 | YES (verified, 90,875 B) | PD (1841) | Children's drawing copies (150 copies). Also `drawingforyoung00grangoog` (1838) — same/earlier edition, correctly not used. **DONE 2026-12-02 (W8-25): lesson 36 rules / 10 ex., `_djvu.txt` 3,457 lines read in full, demo exit 0, 4 figures; QA W8-QA23 CONDITIONAL PASS → D1–D4 fixed by coordinator (No. counts 126/84/max 468; "852" = 252; running heads Feb./March 1839; unverifiable citations 175/230 dropped and recorded).** |
| 23 | `drawingforchildr00blak` | Drawing for children and others | Vernon Blake | 1946 (assigned identifier; its metadata `date` is 1946 — the 1927 edition is `b1597901`; 1946 reprint `drawingforchildr0000vern`) | YES (verified, 285,437 B) | PD (1927) | Children's drawing teaching. **DONE 2026-12-02 (W8-26): lesson 40 rules / 10 ex., `_djvu.txt` 6,865 lines read in full from the unrestricted 1927 copy `b1597901` (assigned identifier access-restricted, 401), demo exit 0, 4 figures; QA W8-QA16 PASS.** |
| 24 | `artistoryounglad00gand` | The artist, or, Young ladies' instructor in ornamental painting, drawing, &c. | B. F. Gandee | 1835 | YES (verified, 318,531 B) | PD (1835) | Ornamental painting/drawing lessons; Grecian/Japan painting, tinting. **DONE 2026-12-02 (W8-27): lesson 36 rules / 10 ex., `_djvu.txt` 8,890 lines read in full, demo exit 0, 4 figures; QA W8-QA17 PASS (caption wording tidy-up applied by coordinator after QA: 20 shades, 16 tried too large).** |
| 25 | `excellencyofpenp1668lond` | The Excellency of the Pen and Pencil | — (anonymous; no author in metadata/MARC) | 1668 | YES (verified, 158,608 B) | PD (1668) | Earliest technique text in slice: drawing, etching, engraving, limning, oil painting. Archaic spelling — OCR rough in places. **DONE 2026-12-02 (W8-28): lesson 45 rules / 10 ex., `_djvu.txt` 8,276 lines read in full, demo exit 0, 4 figures; QA W8-QA24 CONDITIONAL PASS → defects fixed by coordinator (3 stale exercise cross-refs from the 50→45 renumbering; alum-water ratio 1:4 → 1:8; face/head absolute inches labelled as assumptions).** |
| 26 | `manualonflowerpa00muck_0` | A manual on flower painting in oil colours from nature | William J. Muckley | 1880 | YES (verified, 86,185 B) | PD (1880) | Oil + watercolour flower painting from nature. **DONE 2026-12-03 (W9-01): lesson 37 rules / 10 ex., `_djvu.txt` 2,394 lines read in full, demo exit 0, 4 figures; QA W9-QA2 CONDITIONAL PASS → 1 defect fixed by coordinator (daffodil/primula petal counts disclosed as botanical convention, not book-given).** |
| 27 | `artoflandscapepa00will_0` | The art of landscape painting in oil colours | W. Williams / Winsor & Newton list | 1863 | likely | PD (1863) | Landscape in oils. **DONE 2026-12-03 (W9-02): lesson 32 rules / 10 ex., `_djvu.txt` 5,321 lines read in full, demo exit 0, 4 figures; QA W9-QA3 CONDITIONAL PASS → defects fixed (nine sky tints restored, fig4 label made readable), re-QA W9-QA3b PASS.** |
| 28 | `applied-cartooning-division-9-by-the-federal-school-of-applied-cartooning` | Applied Cartooning, Division 9 | Federal School of Applied Cartooning | 1919 | likely | PD (1919) | The only pre-1929 cartooning *instruction* course found; correspondence-course format. **DONE 2026-12-03 (W9-03): lesson 42 rules / 10 ex., `_djvu.txt` 34,260 lines read in full via a verified reflow (letter streams identical: 142,253 chars, zero differences; reflow at /tmp/applied_reflow.txt), demo exit 0, 4 figures; QA W9-QA4 PASS. Scope: Division 9 only (pp. 2–64), not Divisions 1–8 or 10.** |
| 29 | `cartooning-caricature-and-animation-made-easy` | Cartooning, Caricature and Animation Made Easy | Chuck Thorndike | Dover 2003/2004 (works 1936/1938) | verified | **BLOCKED — in-copyright (PROGRESS §365, scout W10-188)** | `_djvu.txt` exists (87,657 B) but the scan is a Dover reprint of 1936/1938 works — post-1929, no PD portion. Do NOT assign. ("1897" in one catalogue line is Thorndike's birth year.) |
| 30 | `bwb_W8-BNZ-497` | Animal Drawing and Anatomy | Edwin Noble, F.Z.S. | 1928 | YES (verified, 94,387 B) | PD (1928) | Animals + anatomy; last pre-1929 year. **DONE 2026-12-03 (W9-04): lesson 42 rules / 10 ex., `_djvu.txt` 3,887 lines read in full, demo exit 0, 4 figures; QA W9-QA1 PASS (7 spot-checks vs djvu text all match).** |

### Duplicates found (same book, multiple identifiers — do NOT count twice)

- Ken Hultgren, *The Art of Animal Drawing* — ~8 identifiers
  (`the_art_of_animal_drawing`, `the-art-of-animal-drawing-construction-action-analysis-caricature-dover-art-inst`,
  `The_Art_of_Animal_Drawing_Construction_Action_Analysis_Caricature_Dover_Art_Inst`,
  `the-art-of-animal-drawing-ken-hultgren-espanol-traducido` [Spanish], `theartofanimaldrawing_201911`,
  `the-art-of-animal-drawing-by-ken-hultgren`, `The_Art_Of_Animal_Drawing_1993.pdf`,
  `the-art-of-animal-drawing-construction-action-analysis-caricature-dover-books-on`, …).
  1950 original — NOT public domain; Dover reprint. Kept out of the top 30 for that reason.
- Kay Gallwey, *An introduction to drawing animals* — 4 identifiers
  (`introductiontodr0000gall`, `introductiontodr0000gall_d1v3`, `introductiontodr0000gall_j3w6`,
  `introductiontodr0000gall_x5j0`), 1994–2004, in copyright.
- Caroline Hunt Rimmer, *Figure drawing for children* (1893) — 3 identifiers
  (`figuredrawingfor00rimm`, `figure-drawing-for-children-by-caroline-hunt-rimmer-1893`,
  `figure-drawing-for-children-by-caroline-hunt-rimmer-1893_202611`).
- Vernon Blake, *Drawing for children and others* — 3 identifiers
  (`drawingforchildr00blak` 1927, `b1597901` 1927, `drawingforchildr0000vern` / `drawingforchildr0000vern_e5r1` 1946 reprint).
- Horace Grant, *Drawing for Young Children* — 2 identifiers
  (`drawingforyoung00grangoog` 1838, `drawingforyoung01grangoog` 1841).
- *How to Draw Manga* Vol. 1 — 3+ uploads (`HowToDrawManga1A`,
  `HowToDrawMangaUltimateMangaLessonsVol.1DrawingMadeEasyDecrypted`, `HowToDrawManga142NotComplete`
  [Vols 1–42 bundle, marked "Not Complete"]).
- Solomon, *The practice of oil painting* — search year 1910 vs metadata date 1911 (same item,
  `practiceoilpain00sologoog`); year discrepancy noted, not a duplicate.
- *Landscape painting and modern Dutch artists* (Greenshields, 1906) — 2 identifiers
  (`cu31924016785804`, `landscapepaintin00greerich`).

### Gaps — what was looked for but could not be verified

1. **Year-filtered watercolour query blocked by rate limit.** The query
   `title:(watercolour OR watercolor) AND year:[* TO 1928]` and the query
   `title:(cartoon) AND year:[* TO 1928]` both failed with archive.org HTTP 429
   ("exceeded the maximum number of requests") at 12:35 UTC after 20 successful
   `browser.open` calls. Pre-1929 watercolour-technique books are therefore
   under-covered in this slice: the unfiltered watercolour query (1,208 hits) was
   dominated by post-1929 books and exhibition catalogues, and only Hatton (1853,
   #6) made the top 30. A re-run after a cooldown should page the year-filtered
   watercolour query.
2. **`_djvu.txt` not individually verified for top-30 items #2, #6, #9–#11, #14–#28, #30.**
   Only 8 items were metadata-checked (all 8 confirmed). The rest are marked
   "likely" — same scan families (Google Books / Getty / BPL / LoC), but a reader
   must confirm each file at `https://archive.org/download/<id>/<id>_djvu.txt`
   before counting it as fast-readable.
3. **Manga/anime + digital drawing: almost no public-domain teaching books exist.**
   Title searches return manga *comics* (30,051 hits, nearly all in-copyright
   series/chapters) and modern how-to-draw-manga books (1999–2016, in copyright,
   e.g. `howtodrawmanga00coop` 2002, `manganowhowtodra0000spar` 2014). Digital
   drawing is likewise modern only (`photoshoppainter0000thre` 2005,
   `digitalpaintingf0000becc` 2012, `digitaldrawingfo0000matt` 2016,
   `Creative_Photoshop_Digital_Illustration_and_Art_Techniques` 2007). These
   topics cannot be filled from public-domain archive.org books; they need
   in-copyright controlled-lending items or other sources — NOT claimed here.
4. **Clothing/folds (drapery) as a *drawing-teaching* topic is thin.**
   The drapery/costume query (2,515 hits) returned mostly costume *history*
   (Racinet, Ferrario, Quicherat, Heuzey), dressmaking/cutting
   (`practicaldrapery00lark` 1897 — drapery cutting, not drawing folds) and
   theatre costume. No dedicated pre-1929 "drawing drapery/folds" manual was
   found in the first 50 rows; folds are taught inside figure-drawing books
   (e.g. #1 Cipriani, #21 Rimmer) instead. Pages 2+ not examined.
5. **Acrylic technique: no pre-1929 books possible** (acrylic paint is a
   1940s+ medium). The acrylic query returned materials-science/patent noise;
   only `creativewayswith0000broo_p1z0` (Brooks, *Creative ways with acrylic
   painting*, 1974, in copyright) is on-topic.
6. **Children's illustration as a distinct topic is thin on archive.org.**
   The children's query returned only 29 hits, mostly ERIC research papers
   about children's drawing (not teaching books). Genuine teaching books found:
   Rimmer 1893, Grant 1838/1841, Blake 1927, Shimer 1990 (in copyright).
7. **Pages 2+ of every query not examined.** All counts above rest on the first
   50 rows per query. Deeper paging (and subject-field searches, e.g.
   `subject:(drawing)` + `year:[* TO 1928]`) will add more PD titles, but the
   slice total is realistically in the low hundreds, not thousands.
8. **Item #29 year/author unknown** (`cartooning-caricature-and-animation-made-easy`) —
   metadata not checked; do not use until verified.
9. **OCR quality caveat:** the oldest items (1668, 1792–1797) have 18th-century
   spelling/long-s typography; their `_djvu.txt` layers will be rough and the
   books are largely plate-based — visual page reading will be needed alongside
   the text layer (same caveat as scanned-only books, even though a text file exists).
---

## Slice: figure drawing, anatomy, perspective, composition, proportion, gesture, portrait/head/hands

**Scout date:** 2026-12-02. **Source:** archive.org only (advancedsearch API + direct `_djvu.txt` URL opens). No Scribd, no lesson files.

### Counts (this slice)

| Measure | Count |
|---|---|
| Advancedsearch queries run | 8 (title:"figure drawing" pp. 1–2; title:anatomy + drawing/artist; title:perspective [too broad]; title:"perspective drawing"/"practical perspective"/"perspective for artists"; title:"portrait drawing"/"drawing the head"/"drawing hands"; title:"gesture drawing"/"figure composition"/"human proportion"; subject:"life drawing"; title:composition + subject:drawing) |
| Result rows examined (first 50 per query) | ~360 rows across the 8 queries (100 figure-drawing, 50 anatomy, 50 perspective-title, 16 perspective-drawing, 29 head/hands, 11 gesture/proportion, 50 life-drawing-subject, 36 composition) |
| Distinct on-topic teaching books identified in this slice (after de-duplication, best estimate) | ~150–250 distinct titles across all rights statuses; **~25–40 distinct public-domain titles with a verified-or-likely full-text layer** (see honest-count note below) |
| Of those, in the ranked top 30 below | 30 |
| `_djvu.txt` verified present by DIRECT OPEN of `https://archive.org/download/<id>/<id>_djvu.txt` (real OCR text read, title page confirmed) | **18 verified** |
| `_djvu.txt` check FAILED (404 at the standard URL = no full-text file under that name) | 4 (see Gaps: Hartley NLM item, Cole 1921 user upload, Dow Composition 1913, Hamm Head and Figure) |
| `_djvu.txt` check outcome UNKNOWN / access-denied | 2 (Loomis Head & Hands — network error, outcome unknown; Cole Perspective for Artists 1976 reprint — HTTP 401, controlled-lending restricted) |
| Scanned-images-only (no `_djvu.txt` at the standard URL) | 4 confirmed (the four 404s above); user-uploaded modern books (Loomis, Hogarth, Hampton, Hamm) are PDF/scan-only in practice even where not individually checked |
| Public-domain (pre-1929) in the top 30 | 22 of 30 (all 18 verified items are PD; the other 4 PD items are the unverified ones) |
| In-copyright modern items in the top 30 (listed for completeness, NOT usable as free text) | 8 (Loomis ×2, Hogarth, Hampton, Hamm, Smith 1984, Kramer 1972, Peraro 1931) |
| Duplicate identifiers found (same book under 2+ identifiers) | ~35 duplicate identifiers across ~12 titles (see Duplicates) |
| Not found / unreadable / off-topic rows in the ~360 examined | ~200 rows off-topic or unusable for this slice (medical anatomy papers, novels, ERIC reports, tapas webcomics in the "life drawing" subject search, art-history/exhibition catalogues, unrelated "perspective" hits — title:perspective alone returned 26,027, almost all non-drawing) — excluded, not padded |

**Honest distinct-count note for the track total:** the raw `numFound` figures are inflated
(title:"figure drawing" = 227; title:anatomy + drawing/artist = 221; title:perspective = 26,027;
subject:"life drawing" = 357 — mostly noise). After de-duplication and removing off-topic,
in-copyright lending-only and user-uploaded pirated copies, the REAL distinct,
on-topic, public-domain, full-text teaching-book count in this slice is **~25–40 titles**,
of which **18 are verified _djvu.txt here**. The 30,000 overall target cannot be met from
this slice: figure/anatomy/perspective/composition/proportion/gesture/head/hands on
archive.org yields at most a few hundred distinct titles in total, and only a few dozen
public-domain ones with a verified text layer. Pages 3+ of the figure-drawing and anatomy
queries were not examined and may add a few dozen more, but not thousands.

### Ranked top 30 (this slice)

Ranked by teaching value × verified full-text × public-domain status. `_djvu.txt` = verified
by direct open unless marked otherwise. Rights: PD = public domain (pre-1929, US);
IC = in-copyright (borrow-only / user upload, do not treat as free text).

| # | Identifier | Title | Author | Year | _djvu.txt | Rights | Teaching notes |
|---|---|---|---|---|---|---|---|
| 1 | `constructiveanat00briduoft` | Constructive Anatomy | George B. Bridgman | 1920 | YES | PD | Core construction: masses, wedging, planes; hand/wrist chapters. Highest-value anatomy text in the slice. OCR is noisy but readable. |
| 2 | `figureconstructi0000alon_r3j8` | Figure Construction: A Brief Treatise on Drawing the Human Figure | Alon Bement (intro by Arthur Wesley Dow) | 1921 | YES | PD | 30 lessons; action via two curves, timed 4-minute drawings, whole-figure-first method. Gesture/construction classic. |
| 3 | `figuredrawingcom00hatt` | Figure Drawing and Composition | Richard G. Hatton | 1895 | YES | PD | Full course: pose/gesture, proportion, head, trunk, arm, hand; composition chapters. Best single PD figure+composition volume. |
| 4 | `practicalartanat00lutz` | Practical Art Anatomy | Edwin George Lutz | 1918 | YES | PD | Systematic skeleton → muscles, trunk/head/limbs; ~19,400 OCR lines. Best PD muscle-by-muscle reference. |
| 5 | `studiesofhumanfi00ellwuoft` | Studies of the Human Figure, with some notes on drawing and anatomy | G. Montague Ellwood & Francis R. Yerbury | 1918 | YES | PD | Photo-based life study, anatomy-from-casts method, proportion from photographs. |
| 6 | `artoffiguredrawi00weig` | The Art of Figure Drawing | Charles H. Weigall | 1852 | YES | PD | Line control, 8-heads proportion scale, arm/hand measures. Early but sound proportion rules. |
| 7 | `aguidetofigured00hickgoog` | A Guide to Figure Drawing | George Edgar Hicks | 1853 | YES | PD | Outline, light/shade, proportion, features, figure, living model. Google Books PD scan. |
| 8 | `anartistictreat00warrgoog` | An Artistic Treatise on the Human Figure (Proportion, Color, and Composition) | Henry Warren | 1881 | YES | PD | Proportion + composition + colour in one short book; Putnam's Art Hand-Books series. |
| 9 | `freehanddrawingg00arts` | Free-hand Drawing: a guide to ornamental, figure, and landscape drawing | An Art Student | 1868 | YES | PD | Line power, shading, figure section; good beginner foundations. OCR ~6,100 lines. |
| 10 | `b22016752` | The Science of Drawing, Part III: The Human Figure | Frank Howard | 1839 (title page 1840) | YES | PD | Characteristic form, balance/motion, trunk/arms/hands/legs/head; Egyptian/Greek proportion history. Wellcome Library scan. |
| 11 | `figuredrawingfor00rimm` | Figure Drawing for Children | Caroline Hunt Rimmer | 1893 | YES | PD | Child-figure proportions (5 heads), single-line action figures, foreshortening + composition. Only PD child-proportion book found. |
| 12 | `b33543756` | An Illustration of the Human Head (beauty and proportion of its external form) | Mary Baldwin Williamson | 1834 | YES | PD | Head-only: skull bones, face muscles, expression, age/sex differences. Earliest head-proportion book in the slice. |
| 13 | `gri_33125010911010` | The Artist's Vade Mecum (whole art of drawing, 100 plates) | Robert Sayer | 1762 | YES | PD | Face/head/hands/feet proportions (10 faces, 8 heads), feature placement, anatomy, composition. Getty scan; oldest item in the slice. |
| 14 | `elementarylinear00warr` | Elementary Linear Perspective of Form and Shadow | S. Edward Warren | 1891 | YES | PD | Vanishing points, projections, shadows, aerial perspective, reflections; 100+ worked problems. Best PD perspective textbook found. |
| 15 | `practicalgeomet00bradgoog` | Practical Geometry, Linear Perspective, and Projection | Thomas Bradley | 1834 | YES | PD | Geometry + linear/isometrical perspective + shadows for artists/architects; 33,000+ OCR lines. Google Books PD scan. |
| 16 | `cihm_80089` | How to Teach Drawing (teacher's manual; figure-drawing lessons) | The Prang Company | 1914 | YES | PD | Classroom figure-drawing lessons + glossary + colour theory. Note: microfilm source, pp. 31–32 missing. |
| 17 | `bwb_W8-BNZ-497` | Animal Drawing and Anatomy | Edwin Noble | 1928 | YES | PD (pre-1929) | Animal anatomy (sheep, horse, cow, dog, birds); adjacent to this slice — figure-anatomy method transfers, but it is animal, not human figure. |
| 18 | `anatomyandart00fletgoog` | Anatomy and Art (annual address) | Robert Fletcher | 1895 | YES | PD | Short essay, not a course: history of anatomy in art, Ruskin/Leonardo debate. Useful context only. |
| 19 | `perspectiveforar00cole` | Perspective for Artists | Rex Vicat Cole | 1976 (reprint; orig. 1921) | NOT VERIFIED — HTTP 401 | PD (orig. 1921) | Controlled-lending copy; _djvu.txt not publicly downloadable. The 1921 original is PD but this copy is access-restricted. |
| 20 | `perspective-for-artists-by-rex-vicat-cole` | Perspective for Artists by Rex Vicat Cole | Rex Vicat Cole | 1921 | NO (404) | PD | User upload; scanned-images/PDF only, no _djvu.txt at the standard URL. Same book as #19, different copy. |
| 21 | `composition_202112` | Composition | Arthur Wesley Dow | 1913 | NO (404) | PD | The composition classic — but this copy has no _djvu.txt at the standard URL; visual/scanned read only unless another copy is found. |
| 22 | `03710490R.nlm.nih.gov` | Anatomy in Art: a practical text book for the art student (laws of proportion) | Jonathan Scott Hartley | 1891 | NOT VERIFIED (404) | PD | NLM scan; _djvu.txt absent at the standard URL (NLM items use different file naming). Text layer unverified. |
| 23 | `andrew-loomis-drawing-the-head-hands` | Drawing the Head & Hands | Andrew Loomis | 1956 | UNKNOWN (network error on check) | IC | Head/hands classic; user upload, almost certainly PDF/scan-only. One of ~10 duplicate Loomis Head & Hands uploads. |
| 24 | `figuredrawingfor0000andr_z7w8` | Figure Drawing for All It's Worth | Andrew Loomis | 1944 | NOT VERIFIED | IC | Controlled-lending scan; _djvu.txt not verified as publicly downloadable. Do not treat as free text. |
| 25 | `drawing-the-head-and-figure-by-jack-hamm` | Drawing the Head and Figure | Jack Hamm | 1982 (ed.) | NO (404) | IC | User upload; no _djvu.txt. Head/figure construction, but in-copyright and scan-only. |
| 26 | `drawing-dynamic-hands-by-burne-hogarth` | Drawing Dynamic Hands | Burne Hogarth | 1988 | NOT VERIFIED | IC | Hands specialist; one of ~5 duplicate Hogarth hands uploads. In-copyright, scan-only in practice. |
| 27 | `figure-drawing-design-and-invention-1` (also `michael-hampton-figure-drawing-design-and-invention-1_202508`, `733633933-copia-traducida-...`) | Figure Drawing: Design and Invention | Michael Hampton | 2009/2010 | NOT VERIFIED | IC | Modern gesture/design standard; multiple user uploads (incl. a Spanish translation copy). In-copyright, scan-only. |
| 28 | `anatomyperspecti0000smit` | Anatomy, Perspective and Composition for the Artist | Stan Smith | 1984 | NOT VERIFIED | IC | All three slice topics in one modern volume; controlled-lending copy. In-copyright. |
| 29 | `humananatomyfigu0000unse` | Human Anatomy & Figure Drawing | Jack Kramer | 1972 | NOT VERIFIED | IC | Structure + form integration; lending copy. In-copyright. |
| 30 | `bwb_P8-ASE-211` | Anatomy and Drawing | Victor Peraro | 1931 | NOT VERIFIED | IC (post-1928) | Just past the PD cutoff; in-copyright. Listed only because it is the closest PD-adjacent anatomy title. |

### Duplicates found (same book, multiple identifiers — do NOT count twice)

- **Loomis, Drawing the Head & Hands (1956):** ≥10 identifiers — `andrew-loomis-drawing-the-head-hands`, `andrew-loomis-drawing-the-head-and-hands`, `andrew-loomis-drawing-the-head-and-hands_202307`, `..._202212`, `..._202312`, `..._202209`, `Andrew_Loomis_Drawing_the_Head_and_Hands`, `AndrewLoomisDrawingTheHeadAndHands`, `drawing-the-head-and-hands-by-andrew-loomis_202611`, `drawingtheheadandhandsandrewloomis_201912`, `andrew-loomis-drawing-heads-and-hands`, `drawing-the-head-and-hands-by-andrew-loomis`.
- **Hampton, Figure Drawing: Design and Invention:** ≥5 identifiers (incl. `figure-drawing-design-and-invention-pdfdrive`, `...-1`, `..._202508`, `..._202609`, `733633933-copia-traducida-...` Spanish translation).
- **Hogarth, Drawing Dynamic Hands:** ≥5 identifiers (`drawing-dynamic-hands-by-burne-hogarth`, `BurneHogarthDrawingDynamicHands`, `burne-hogarth-drawing-dynamic-hands_202606`, `drawingdynamicha0000hoga`, `Drawing_Dynamic_Hands_Burne_Hogarth_English`, plus `micro_IA41153411_0278`).
- **Cole, Perspective for Artists:** ≥3 identifiers (`perspectiveforar00cole`, `perspective-for-artists-by-rex-vicat-cole`, plus a 1976-dated lending copy).
- **Goldstein, Figure Drawing: Structure, Anatomy, and Expressive Design:** ≥3 identifiers/editions (`figuredrawingstr0000gold`, `figuredrawingstr0000gold_y3k2`, `figuredrawingstr0000gold_v6d1`, `figuredrawingstr0000nath`).
- **Loomis, Figure Drawing for All It's Worth:** ≥3 identifiers (`figuredrawingfor0000andr_z7w8`, `andrew-loomis-figure-drawing-for-all-its-worth`, `drawinghumanfigu0000unse_x3h5`).
- **Hatton, Figure Drawing:** 1965-dated `figuredrawing00hatt` vs 1895 `figuredrawingcom00hatt` (different works — figure drawing vs figure drawing + composition; not counted as the same book, but easy to confuse).
- **Caligor, A New Approach to Figure Drawing:** 2 identifiers (`newapproachtofig0000cali`, `newapproachtofig0000leop`).
- **Gallwey, An Introduction to Drawing Animals:** ≥5 identifiers/editions (1994/1996/2002/2004 + ISBN copy) — animal slice overlap, not counted in this slice's total.
- **Bradley, Practical Geometry, Linear Perspective:** 3 identifiers (`bub_gb_I7ztypF_9asC`, `practicalgeomet01bradgoog`, `practicalgeomet00bradgoog`) — same 1834 work, Google Books variants.
- **Bridgman, Drawing the Draped Figure:** 2 identifiers (`drawing-the-draped-figure-by-george-b.-bridgman`, `drawing-the-draped-figure-by-george-b.-bridgman_202611`).

### Gaps: what was looked for but could not be verified (exact reason)

1. **Loomis Head & Hands `_djvu.txt`** — `andrew-loomis-drawing-the-head-hands`: the direct `_djvu.txt` open failed with a network error (no HTTP status), so existence is UNKNOWN, not confirmed absent. User uploads of this book are normally PDF-only; re-check via the metadata API (`archive.org/metadata/<id>`) before any reading plan.
2. **Cole Perspective for Artists (1976 reprint)** — `perspectiveforar00cole`: `_djvu.txt` open returned HTTP 401 (access rejected). This is a controlled-digital-lending copy; the text file exists in the item but is not publicly downloadable. The 1921 original is PD, but this copy cannot be read as free text.
3. **Hartley, Anatomy in Art (1891)** — `03710490R.nlm.nih.gov`: `_djvu.txt` returned HTTP 404. NLM (National Library of Medicine) items do not use the standard `<id>_djvu.txt` name; the item may have a differently-named text file (e.g. `_text.txt`) that was not checked. Needs a metadata-API file listing.
4. **Dow, Composition (1913)** — `composition_202112`: `_djvu.txt` returned HTTP 404. No full-text file at the standard URL; the item is readable only as page scans unless another copy (e.g. `compositionunder0000dowa`, the 2007 reprint — in-copyright) is used.
5. **Hamm, Drawing the Head and Figure** — `drawing-the-head-and-figure-by-jack-hamm`: `_djvu.txt` returned HTTP 404. No text layer at the standard URL.
6. **Cole Perspective for Artists (1921 user upload)** — `perspective-for-artists-by-rex-vicat-cole`: `_djvu.txt` returned HTTP 404. Scan/PDF only.
7. **Gesture drawing as its own topic:** no dedicated pre-1929 gesture-drawing book was found — `title:(gesture drawing)` returned 0 usable hits; gesture is covered inside Bement (#2), Hatton (#3) and Hampton (#27, in-copyright), not as a standalone PD title.
8. **Pages 3+ of the figure-drawing (227 hits) and anatomy (221 hits) queries were not examined** — a few dozen further distinct titles may exist there, but the first 100 rows already show heavy duplication (same titles re-appearing), so the upside is small.
9. **`title:(perspective)` (26,027 hits) was unusable** — the word is dominated by non-art senses (sociology, health, economics). Only the narrow `title:(perspective drawing)` / `title:(practical perspective)` query (16 hits) was usable for this slice.
10. **`subject:(life drawing)` (357 hits) was mostly noise** — dominated by tapas.io webcomics with "drawing" in the subject; only a handful of real life-drawing books, already covered by the title queries.
11. **No Arabic-language figure/anatomy/perspective teaching books were found in this slice's queries** — all queries were English-title based; an Arabic-title search was not run.
12. **In-copyright modern standards (Loomis, Hogarth, Hampton, Goldstein, Huston, Smith) are present on archive.org only as lending-restricted or user-uploaded copies** — their `_djvu.txt` files were not verified as publicly readable, and they must not be treated as free-text sources for the teaching program without a rights check.


## Scout-2 batch (W10-188, 2026-12-03, PROGRESS §365) — 10 new PD books, all `_djvu.txt`-verified, ASSIGNED to readers W10-189–198

| # | Identifier | Title | Author | Year | `_djvu.txt` | Reader |
|---|---|---|---|---|---|---|
| S2-1 | `watercolorpainti00herr` | Water Color Painting | Henry Walker Herrick | 1882 | 230,276 B | W10-189 — COUNTED 40/10 (§372) |
| S2-2 | `gri_33125011900046` | The Practice of Drawing and Painting Landscape from Nature, in Water Colours | Francis Nicholson & T. H. Fielding | 1820 | 243,356 B | W10-190 — COUNTED 40/10 (§371) |
| S2-3 | `cu31924014454692` | Freehand Perspective and Sketching | Dora Miriam Norton | 1909 | 226,001 B | W10-191 — COUNTED 40/10 (§371) |
| S2-4 | `sketchingfromnat00elli` | Sketching from Nature | Tristram James Ellis | 1887 | 554,760 B | W10-192 — COUNTED 40/10 (§372) |
| S2-5 | `hintsonsketching00gree` | Hints on Sketching from Nature | Nathaniel Everett Green | 1874 | 122,317 B | W10-193 — COUNTED 40/10 (§371) |
| S2-6 | `drawingsincharco00fowlrich` | Drawings in Charcoal and Crayon | Frank Fowler | c. 1885 | 90,300 B | W10-194 — COUNTED 40/10 (§372) |
| S2-7 | `charcoaldrawingw00karl` | Charcoal Drawing Without a Master | Karl Robert | 1880 | 102,100 B | W10-195 — COUNTED 40/10 (§373) |
| S2-8 | `pastelpaintingsi00goup` | Pastel Painting Simplified and Perfected | Frédéric-Auguste-Antoine Goupil | 1890 | 103,019 B | W10-196 — COUNTED 40/10 (§372) |
| S2-9 | `artofsketchingfr00dela` | The Art of Sketching from Nature | Philip Henry Delamotte | 1888 | 165,830 B | W10-197 — COUNTED 40/10 (§372) |
| S2-10 | `outdoorsketchin00smitgoog` | Outdoor Sketching | Francis Hopkinson Smith | 1915 | 134,266 B | **BLOCKED — W10-198 (PROGRESS §368): `_djvu.txt` truncated mid-sentence at ~p. 144 (Talk IV Charcoal); coordinator checked `abbyy.gz` — same truncation, no tail. Unblock: visual read of the scan's final pages / another copy.** |

Reserves — ALL ASSIGNED: Rowbotham `artsketchingfro01rowbgoog` (1851) — W10-199 (§368) → COUNTED 40/10 (§374); Littlejohns `sketchingfromnat00littiala` (undated 20th c., `_djvu.txt` 55,414 B) → W10-200 (§370) — COUNTED 40/10 (§385, archive #27; QA164 → FIX-73: fig6 legend, fig2 label, year wording fixed to undated/[19--?], NOT_IN_COPYRIGHT as the basis); Penley `SketchingFromNatureInWaterColours` (1875, `_djvu.txt` 125,970 B) → W10-201 (§370) — COUNTED 40/10 (§385, archive #28; QA165 → FIX-74: O named in R22, R34 narrowed to sky wash); Tayler `studiesinanimalp1884tayl` (1884, `_djvu.txt` only 498 lines / 18,449 B — very thin) → W10-202 (§370) — COUNTED 40/10 (§385, archive #29; QA166 → FIX-72: Indian Red added, 17→18 pigments, R14/R19 fixed; thin source verified grounded); Sprinck `pastelpainting00spri` (1889, `_djvu.txt` 77,593 B, 1,877 lines) → W10-203 (§370) — COUNTED 40/10 (§386, archive #30; QA167 PASS, no defects — Goupil disambiguation clean, zero goupil hits in source, disclaimer L856–859); Guérin `handbooktopastel00guri` (1898, `_djvu.txt` 72,152 B, 1,959 lines) → W10-204 (§372) — COUNTED 40/10 (§389, archive #31; QA168 PASS, no defects — verbatim true max 6 on sources-table lines, worker's "max 2" claim inaccurate but not a file defect; Goupil/Sprinck disambiguation clean, zero hits; source catalogue advertises a Sprinck pastel book, line 1908, nothing used from it). Reserve pool now EMPTY. Held for a coordinator call: Cross *Light and Shade* (same author as the counted Cross lesson). Full scout report: `ARCHIVE_DRAWING_SCOUT2.md`.

## Scout-3 assignments (W10-206–225, §384)

S3-1 Cole → W10-206 — LANDED → QA171 (§392); S3-2 Pen-and-Ink → W10-207 — LANDED → QA172 (§392); S3-3 Barnard → W10-208 — LANDED → QA170 (§391); S3-5 Johnston → W10-210 — LANDED → QA173 (§392); S3-7 Collier → W10-212 — LANDED → QA169 (§391); S3-9 Campana → W10-214 — LANDED → QA182 (§395); S3-4 Enfield → W10-209 — LANDED → QA175 (§393); S3-6 Day → W10-211 — LANDED → QA176 (§393) — COUNTED 40/10 (§396, archive #33; QA176 → FIX-76: title split across 7 rows ≤6 words + no-429 phrase); S3-8 Harrison → W10-213 — LANDED → QA174 (§393) — COUNTED 40/10 (§396, archive #32; QA174 → FIX-75: Honesty Note numbers 3→4 / 6→10 + line range 1–7752 + no-429 phrase). Reserves R1–R5 → W10-215–219 (Needham — LANDED → QA177, §395: file is Second Series fir/larch/elm, NOT First Series oak/ash/beech; orphan needham-figN files flagged for deletion; overlap warning vs W10-230's Needham/Foster volume; Ivey — LANDED → QA179, §395; Gordon — LANDED → QA180 (§395) — COUNTED 40/10 (§397, archive #34; QA180 → FIX-77: bare URLs wrapped in backticks, title split into 2 rows ≤3 words, no-429 phrase; post-fix verbatim max 7); Vere Foster — LANDED → QA181 (§395) — COUNTED 40/10 (§397, archive #35; QA181 → FIX-78: title split into 2 rows 5/4 words, bare URLs wrapped, no-429 phrase, Honesty Note max corrected 7→5; post-fix verbatim max 5); Hill — *With Pen and Ink* BLOCKED #33, §393: Problems 6, 18, 19 missing from text layer; visual-read unblock via _jp2.zip pp. 28–30, 64–72). Verified extras → W10-220–225 (Sully — LANDED → QA178, §395; Merrifield, Haynes, Progressive Lessons, Fielding, Ganz). HELD for owner call: S3-10 Fowler `cu31924008632493` (same author as counted Fowler charcoal lesson — same pattern as held Cross *Light and Shade*); Howard Part I Trees + Burnet portrait/landscape extras (same-author-as-counted). Replacements launched: W10-228 Bowles (§391), W10-229 Goudy thin (§391), W10-230 Needham/Foster fir-larch-elm — size verified 118,698 B (§392). Scout-4 W10-231 launched for the next 10 PD books (§392). Remaining replacement: Francia 1813 (very thin, visual read needed). Davids' Practical Letterer → W10-226 (§388). Full scout report: `ARCHIVE_DRAWING_SCOUT3.md`.

S4-1–S4-10 + R1–R5 (Scout-4, W10-231, §398): S4-1 Gullick/Timbs `gri_33125003362106` (1859, 893,894 B) → W10-256; S4-2 Bye `potspansorstudie00byea` (1921, 412,196 B) → W10-257; S4-3 Koller `stilllifefigured0000elko` (1916, 565,714 B) → W10-258; S4-4 Parkhurst `gri_33125012646291` (1898, 461,017 B) → W10-259; S4-5 Laurie `paintersmethodsm0000laur` (1926, 495,735 B) → W10-260; S4-6 Rhead `cu31924015757457` (1904, 147,840 B) → W10-261; S4-7 Cawse `gri_c00033125008522282` (1840, 76,776 B, plate-heavy) → W10-262; S4-9 Hassell `gri_33125011166408` (1826, 37,642 B, thin) → W10-263; S4-10 Clayton `crayonchalkpenci00clay` (1911, 101,800 B) → W10-264; R1 Morse `morsesmanualofar00mors` (1884, 403,023 B) → W10-265; R2 Delamotte `amateurartistoro00dela` (1906, 325,137 B — different Delamotte from counted P. H. Delamotte) → W10-266. HELD for owner call (same author as counted): S4-8 Pennell `etchersetchingch00penn_0` (same author as counted Modern Illustration) + Fielding *The Art of Engraving* `gri_33125008739464` (same author as W10-224 Fielding). Counted in §398: Sully #36, Ivey #37, Needham (Second Series) #38, Collier #39, Barnard #40, Cole #41, Pen-and-Ink #42, Johnston #43, Enfield #44, Campana #45. QA177 correction: `needham-figN-*.png` are the LIVE figures of W10-230's sibling lesson — DO NOT DELETE. Counted in §399: Goudy #46, Davids #47, Merrifield #48, Haynes #49, Progressive Lessons #50, Ganz #51, Bowles #52, Needham/Foster First Series (delta 26 rules / 10 exercises) #53, Fielding #54, Francia #55. S4 landings → QA203–212 (Lohan, Gullick, Bye, Koller, Parkhurst, Laurie, Rhead, Cawse, Clayton, Delamotte); S4-9 Hassell → W10-263 landed → QA218; R1 Morse → W10-265 landed → QA219; reserves R3 McLaughlin, R4 East, R5 Browne → W10-287–289. Counted in §400: Gullick #56, Parkhurst #57, Morse #58, Bye #59, Koller #60, Laurie #61, Rhead #62, Cawse #63, Clayton #64, Delamotte #65, Hassell #66. In QA (§401 pending): McLaughlin → QA241, East → QA242, Browne → QA245. Full scout report: `ARCHIVE_DRAWING_SCOUT4.md`.

S5-1–S5-10 + R1–R5 (Scout-5, W10-295, §401): S5-1 Thomson `handbookofanatom00thom` (1915, 914,618 B) → W10-316; S5-2 Hamerton `graphicartstreat00hame_0` (1882, 1,258,964 B) → W10-317; S5-3 Chatto `gri_33125008682177` (1839, 1,671,262 B, NOT_IN_COPYRIGHT) → W10-318; S5-4 Haydon `lecturesonpainti0000brha_l3d5` (1844, 529,492 B) → W10-319; S5-5 McClellan `anatomyinitsrela00mccl_0` (1900, 493,478 B) → W10-320; S5-6 Van Pelt `essentialsofcomp00vanp` (1913, 456,352 B) → W10-321; S5-7 Nicholls `cihm_39524` (1850, 464,982 B) → W10-322; S5-8 Poore `cu31924020489047` (1903, 314,315 B) → W10-323; S5-9 Knaufft `drawingforprinte00knau` (1899, 306,095 B) → W10-324; S5-10 *The Artist's Assistant* `gri_artistsassis00oste` (1803, 678,390 B, NOT_IN_COPYRIGHT — different book from counted Enfield *Young Artist's Assistant*) → W10-325. HELD for owner call (same author as counted): Weigall *Art of Figure Drawing* 1852; Koller 1925 ICS reissue (likely same course text as counted 1916 scan — needs comparison first); Merrifield *Original Treatises* 1849. Dow *Composition* lead: Cornell scan `cu31924058780218` (155,174 B, full text) may complete the PARTIAL Dow lesson (chs X–XIII, pp. 69–99) — completion source, NOT a new lesson; not yet assigned. Reserves R1–R5 (Hawkins, Camper, Hatton, Burbidge, Saward) — next in line when S5 readers finish. Counted in §401: McLaughlin #67, East #68, Browne #69 (McLaughlin D1 overruled: archive-track exercises as `### التمرين` headings is the accepted format — Harrison §393 precedent). Full scout report: `ARCHIVE_DRAWING_SCOUT5.md`.

Counted in §403: Knaufft #70 (QA257 CONDITIONAL PASS → FIX-157: D1 resolved — the note's figures were verified exact: file 306,095 B, 7,974 lines, SHA-256 9c8d582b…f799f; the source file is now retained in teach/archive/). S5-1–S5-9 landed → QA258–266 (Thomson, Hamerton, Chatto, Haydon, McClellan, Van Pelt, Nicholls, Poore, Artist's Assistant) — all 40/10, demos exit 0, 6/6 byte-identical; coordinator fixes FIX-158–160 added the missing figures tables (Thomson/Hamerton/Artist's Assistant referenced no figures at all). S5 reserves R1–R5 (Hawkins, Camper, Hatton, Burbidge, Saward) still next in line when segment readers finish.

Counted in §404: Thomson #71, Hamerton #72, Chatto #73, Haydon #74, McClellan #75, Van Pelt #76, Nicholls #77, Poore #78, Artist's Assistant #79 (QA258–266: 6 PASS + 3 CONDITIONAL fixed by the coordinator FIX-166–168 — Haydon source restored + verified exact, McClellan fig4 size 83699→85266, Poore docstring renumbered + demo re-run byte-identical). S5 reserves R1–R5 → readers W10-340–344 (Hawkins, Camper, Hatton — edition check 1910 vs 1895 candidate + Richard G. ≠ Thomas Hatton, Burbidge, Saward). Scout-5 verified extras → W10-345–358 (Whittock Oxford, Progressive Drawing-Book, Rosenberg, Hulme, Syme, Templeton, Michel Jacobs — ≠ blocked Ted Seth Jacobs, Prout, Johnson, Kirkbride, Herkomer, Blanc, Baker, Augsburg). HELD (unchanged): Weigall, Koller 1925, Merrifield.

Correction §405: Hamerton #72 count WITHDRAWN — the read was a sentence-level survey (first sentence of each of 1,882 paragraphs + long stretches + full index), not a literal line-by-line full read (Honesty Note L565–599; QA259 left the decision to the coordinator). Lesson marked PARTIAL with a banner + `hamerton-graphic-arts.PARTIAL.md` record; completion reader W10-359 assigned (full literal re-read of all 21,223 lines, then QA). Corrected totals in PROGRESS §405.

**§407 (2026-12-04):** احتياطيات S5 ‏R1–R3 هبطت → QA278–280: Hawkins ‏`comparativeanato00hawk`‏ (W10-340، 40/10، 4,300 سطر / 111,742 بايتًا) → QA278؛ Camper ‏(W10-341، 40/10، 17,096 سطرًا / 337,335 بايتًا) → QA279؛ Hatton 1910 ‏(W10-342، 40/10، 14,301 سطرًا / 449,034 بايتًا؛ اكتشاف 1895=1910 نفس العمل، طبعة لاحقة؛ Richard G. ‏≠ Thomas Hatton) → QA280. ‏R4 Burbidge وR5 Saward ما زالا يعملان (W10-343/344). **Hamerton #72:** الإكمال W10-359 اكتمل (قراءة حرفية كاملة L1–21223، قاعدة 31 معدَّلة، اللافتة أُزيلت) → QA276 يقرر إعادة الاحتساب. الأرقام #80–82 محجوزة لهاوكينز/كامبر/هاتون عند العدّ (بترتيب QA).

**§408 (2026-12-04):** أحكام QA275–280 عولجت — 6 دروس حُسبت بإصلاحات المنسق FIX-175–179: **Hamerton #72 يُستعاد** (QA276 + FIX-176: عنوانا fig2/fig3 أُصلحا بـ tight_layout؛ fig2 ‏28,368 ← 30,502 وfig3 ‏121,617 ← 141,399)؛ **Hawkins #80** (QA278 + FIX-177: عدّ الواجهة صُحح من المصدر المنزَّل — 13 شكلًا: 3 بشر + 4 قردة + دبان + فيلان + جملان؛ fig2 ‏41,530 ← 41,755 وfig5 ‏45,054 ← 44,799؛ المصدر محفوظ ومتحقق)؛ **Camper #81** (QA279 + FIX-178: الملف الروماني 90 ← 95°، تسميات fig6 قُصّرت، خط الأساس نُقل؛ fig1 ‏42,952 ← 43,996 وfig3 ‏29,245 ← 29,232 وfig6 ‏42,367 ← 41,227؛ المصدر محفوظ ومتحقق)؛ **Hatton #82** (QA280 + FIX-179: المصدر محفوظ ومتحقق + جملة الحارس). **7 دروس جديدة → QA281–287:** Burbidge ‏(W10-343) → QA281؛ Whittock ‏(W10-345) → QA282؛ Progressive Drawing-Book ‏(W10-346) → QA283؛ Rosenberg ‏(W10-347، المؤلف George F. لا «W.») → QA284؛ Hulme ‏(W10-348) → QA285؛ Jacobs Michel ‏(W10-351، ≠ Ted Seth Jacobs المحظور) → QA286؛ Prout ‏(W10-352) → QA287. ما زال يعمل: Saward ‏(W10-344) وSyme ‏(W10-349) وTempleton ‏(W10-350) وJohnson ‏(W10-353) وKirkbride ‏(W10-354) وHerkomer ‏(W10-355) وBlanc ‏(W10-356) وBaker ‏(W10-357) وAugsburg ‏(W10-358) يعملون.

**§409 (2026-12-04):** أحكام QA281–287 عولجت — 7 دروس حُسبت بإصلاحات المنسق FIX-180–184: **Burbidge #83** (QA281 + FIX-180: عدّ اللوحات 20 ← 19 مع بند السطر المشوّه؛ تسميات fig3 نُقلت من فوق الكأسية العليا إلى الهامش الأيسر و«العمود» فوق العمود؛ fig3 87,933 ← 87,842)؛ **Whittock Oxford #84** (QA282 PASS — 6,182 سطرًا / 229,426 بايتًا؛ الشقيق British لم يُمسّ)؛ **Progressive Drawing-Book #85** (QA283 PASS — 1,790 سطرًا / 109,641 بايتًا؛ كتاب مختلف عن Progressive Lessons 1828)؛ **Rosenberg #86** (QA284 + FIX-181: العنوان قُسم على 3 أسطر — المسح النثري 8 ← 3؛ سطر تصحيح المؤلف George F. لا «W.»؛ القاعدة 10 الزنبق ← التيوليب من المصدر س 458)؛ **Hulme #87** (QA285 + FIX-182: تشكيل عربي `ar()` + font.family في الديمو؛ fig1 أُعيد تخطيطه (8×6.2، الصفوف 3.1 − r) فالتسميات الثماني عشرة والتذييل واضحون؛ الأحجام الجديدة 53,742/28,274/69,090/54,135/130,976/78,081؛ المصدر نُزّل وحُفظ ومتحقق 1,841/87,796/SHA `70417b7e…`؛ ملاحظة بيئة: arabic_reshaper اختفى مجددًا من python3 النظامي فأُعيد تثبيته 3.1.0)؛ **Jacobs Michel #88** (QA286 + FIX-183: حُذفت عبارة «حد الستة والعشرين جذرًا» المعلّقة؛ «كلمتان فقط» ← «ثلاث كلمات»)؛ **Prout #89** (QA287 + FIX-184: قمة fig2 6.0 ← 7.0 خارج الوسط؛ تسمية «خط الأفق» في fig6 0.7 ← 1.6؛ fig2 50,306 ← 50,829 وfig6 56,026 ← 56,082). **9 دروس جديدة → QA288–296:** Saward (W10-344) → QA288؛ Syme (W10-349، المؤلف Patrick لا «John Thomas») → QA289؛ Templeton (W10-350، J. S. لا «W.») → QA290؛ Johnson (W10-353) → QA291؛ Kirkbride (W10-354، Joseph لا «F. W.») → QA292؛ Herkomer (W10-355) → QA293؛ Blanc (W10-356، 12,122 سطرًا — أكبر طبقة في الدفعة) → QA294؛ Baker (W10-357، LUCAS لا «George A.» — QA295 يتحقق بنفسه؛ الأشكال في `figures/` — مقبول) → QA295؛ Augsburg (W10-358) → QA296. المصادر الثمانية كلها نُزّلت وحُفظت ومتحقق منها SHA تمامًا (Saward 8,602/379,368؛ Syme 2,821/91,531؛ Templeton 5,740/153,486؛ Johnson 3,150/98,057؛ Kirkbride 5,608/251,563؛ Herkomer 4,539/173,984؛ Blanc 12,122/499,822؛ Baker 4,879/142,173؛ Augsburg 5,273/143,538). **قرّاء جدد W10-380–388 من مخزون Scout-5 الإضافي:** Whittock British (W10-380)، Weisman (W10-381)، Harper (W10-382)، Holme (W10-383)، Brown (W10-384)، Series Progressive Lessons (W10-385، رقيق)، Kettelle (W10-386، رقيق)، Ropes (W10-387)، Perkins (W10-388، رقيق). **Scout-6 (W10-389)** أُطلق لاكتشاف الدفعة التالية. توضيح: درسا Koller وMerrifield في teach/archive/ هما المحسوبان (S4-3؛ #48) لا المحتجزان (Koller 1925؛ Merrifield Original Treatises). HELD (بلا تغيير): Weigall، Koller 1925، Merrifield، Cross، Fowler، Pennell، Fielding، Howard، Burnet.

**§410 (2026-12-03):** أحكام QA288–296 عولجت — 9 دروس حُسبت بإصلاحات المنسق FIX-185–190، أرشيف #90–98: **Syme #90** (QA289 PASS — 2,821/91,531؛ Patrick Syme)؛ **Templeton #91** (QA290 PASS — 5,740/153,486؛ J. S. Templeton)؛ **Johnson #92** (QA291 + FIX-185: التمرين 8 «أربع» ← «خمس» نقاط؛ القاعدة 21 فُصلت (الشكل 5: 3 نقاط، الشكل 6: 4)؛ تعليق fig6 صار سطرًا واحدًا وتسميتا «horizon» رُفعتا؛ عدد الأحرف 98,057 ← 97,851؛ والتقاط إضافي: تعليق fig3 «four» ← «five»؛ fig3 ‏70,168 ← 70,028 وfig6 ‏88,901 ← 88,471)؛ **Kirkbride #93** (QA292 PASS — 5,608/251,563؛ Joseph Kirkbride)؛ **Herkomer #94** (QA293 + FIX-186: تسميتا fig6 نُقلتا -0.5 ← -1.0 فابتعدتا عن الإطار — تحقق بصري؛ سطر إجمالي أُضيف؛ fig6 ‏37,505 ← 37,651)؛ **Baker #95** (QA295 + FIX-187: تسمية fig4 «0.32» ← «0.58; ratio 0.32»؛ عنوان fig3 قُصّر وT ظاهر كاملًا في تكبير 2×؛ fig3 ‏91,307 ← 90,426 وfig4 ‏54,944 ← 56,078؛ QA295 أكد بنفسه: LUCAS Baker و«George» صفر ظهور)؛ **Augsburg #96** (QA296 + FIX-188: المؤلف ← «D. R. Augsburg» (س 47) + سطر تصحيح؛ صياغة السطر 1 (ختم BYU 1–7، العنوان ~28)؛ التأكيدات الفارغة الثلاث استُبدلت بفحوص حقيقية؛ الديمو 6/6 مطابقة بايتًا)؛ **Saward #97** (QA288 + FIX-189: «أبيض زيتيًا» ← «أبيض صينيًا»؛ لوحة المشاهد 5 ← 6 ألوان (+ والقرمزي)؛ أعداد الغسلات/الطبقات اختيار عملي من الديمو)؛ **Blanc #98** (QA294 + FIX-190: هالة بيضاء لتسمية «نقطة النظر» في fig4 — تحقق بصري؛ fig4 ‏55,462 ← 55,378). **هاربر → QA297:** Harper (W10-382) 40/10، المصدر 4,358/180,089/SHA `15dc9cbc…` (نُزّل وحُفظ بعد خطأ 500 عابر)؛ الديمو exit 0 و6/6 مطابقة بايتًا. **TACO 20/20:** المقاطع 15–20 هبطت (427 قاعدة مقطعية إجمالًا)؛ الدمج W10-390 أُطلق (40 قاعدة + كود + 10 تمارين). **كشّاف Scout-6 (W10-389) ما زال يعمل** لقائمة الدفعة التالية؛ القرّاء W10-380/381/383–388 يعملون. HELD (بلا تغيير): Weigall، Koller 1925، Merrifield، Cross، Fowler، Pennell، Fielding، Howard، Burnet.

**§411 (2026-12-03):** **هاربر #99** (QA297 + FIX-191: تسميتا fig4 بُدّلتا — أسود المصباح 0.08 قبل الحبر الهندي 0.15 — والترتيب نفسه في التمرين 4؛ ملاحظة: وصفة QA حرفيًا بتبديل قيم الرمادي كانت ستكسر `assert greys == sorted(greys)`؛ fig4 ‏38,664 ← 38,657 وتُحقق بصريًا). **3 دروس جديدة → QA298–300:** Weisman (W10-381، 5,705/273,521، المصدر نزّله المنسق وحفظه) → QA298؛ Holme (W10-383، 1,813/91,346 — ألبوم محرَّر، القواعد من مقدمة Earp، QA299 يتحقق من الصدق) → QA299؛ Series Progressive Lessons 1824 (W10-385، 1,095/44,137 — طبقة رقيقة، QA300 يتحقق من عدم الحشو) → QA300. **Scout-6 هبط** (`ARCHIVE_DRAWING_SCOUT6.md`، 347 سطرًا) و**S6-1–S6-10 أُسندت W10-391–400:** Salmon 1675 (767,305)؛ Dubreuil 1765 (488,352)؛ Ayres 1883 (439,986)؛ Hayter 1815 (368,723)؛ Tymms 1860 (343,101)؛ Malton 1800 (283,889)؛ Parsey 1831 (241,588)؛ Daplyn 1902 (235,755)؛ Dennis 1893 (192,059)؛ Carmichael 1880 (176,329). الاحتياطيات R1–R5 (Oram، Bardwell، Clifford، Kendrick، Carmichael المائي) محفوظة. **11 محتجزًا جديدًا من نفس المؤلف:** Muckley ×2، Fielding (زيتي/مائي 1839)، Templeton (زيتي 1870)، Burnet (مناظر زيتية 1849)، Barnard 1871، Harrison 1909، Hamerton (خيال 1896)، Whittock (مصغّرات 1844)، Weigall (مبادئ 1853)، Cross (أُعيد تأكيده). Collins استُبعد (محسوب عبر Scribd)؛ Andrews بلا `_djvu.txt`؛ Pocock نوعه غير مؤكد — يتحقق المنسق قبل التكليف. **الدمج W10-390 ما زال يعمل.** HELD (مع الجديد): Weigall، Koller 1925، Merrifield، Cross، Fowler، Pennell، Fielding، Howard، Burnet + الأحد عشر أعلاه.

## §412 — Holme #100 + Weisman #101 + Series #102 محسوبة؛ TACO → QA301؛ Whittock British + Brown + Kettelle + Perkins → QA302–305؛ احتياطيات R1–R4 أُسندت W10-401–404 (2026-12-03 ~17:10)

**Holme #100** (QA299 PASS)؛ **Weisman #101** (QA298 + FIX-192: سهم الفم صار قوسًا `rad=0.55`، fig4 ‏50,564 ← 52,936؛ + رابطان عاريان لُفّا بعلامتي backtick بعد أن أعطى مسح المنسق تتابع 10)؛ **Series #102** (QA300 + FIX-193: «سخف» ← «سخافة» في العنوان والجسم؛ سهم fig6 إلى (5.0, 5.9) على المركز الأبيض، fig6 ‏82,869 ← 83,230). **دمج TACO هبط → QA301** (40/10؛ خريطة الدمج متحقق منها: مجموع المقاطع 427 بالضبط؛ فجوة م8 مصرّح بها). **قرّاء جدد → QA:** Whittock British (W10-380، 2,794/203,552) → QA302؛ Brown (W10-384، 3,534/59,735) → QA303؛ Kettelle (W10-386، 2,026/44,348) → QA304؛ Perkins (W10-388، 1,893/38,782) → QA305. المصادر الأربعة نزّلها المنسق وحفظها (مطابقة تمامًا). **احتياطيات R1–R4 أُسندت:** Oram W10-401؛ Bardwell W10-402؛ Clifford W10-403 (ملف غير قياسي)؛ Kendrick W10-404. R5 (Carmichael المائي) محفوظ. **MOOT:** QA168 (Guérin، محسوب §389 #31) وتقرير Davids (محسوب §399 #47) — بلا إعادة عدّ. **الدفع التلقائي 16:41:** التزامان 40 ملفًا (`c3099d2` + `8cb8c6b`). **أرشيف #100–102 محسوبة. يعمل الآن: 20** (10 S6 + Ropes + 5 QA + 4 قرّاء جدد).

## §413 — TACO + Brown #103 + Whittock British #104 + Kettelle #105 + Perkins #106 محسوبة؛ Ropes → QA306؛ Carmichael المائي (R5) أُسند W10-405 (2026-12-03 ~17:15)

**TACO COUNTED 40/10** (QA301 + FIX-194: خلية المستند الاحتياطي صُححت — تطابق SHA-256 لصفحة 1 فقط؛ سطر اصطلاح التسميات الإنجليزية أُضيف في §4؛ الخريطة 427/427 مرة واحدة بالضبط). **Brown #103** (QA303 PASS)؛ **Whittock British #104** (QA302 PASS)؛ **Kettelle #105** (QA304 PASS — القواعد الأربعون كلها مفحوصة)؛ **Perkins #106** (QA305 PASS — الفهرس الشهري 191 أُعيد عدّه مستقلًا مطابقًا). **Ropes هبط → QA306** (تقرير مسترد من قاعدة البيانات، حدث 2343: 1,847/65,613؛ الديمو exit 0، 6/6 مطابقة بايتًا في `figures/`). **W10-405 Carmichael المائي** (R5، 119,811 ب) — احتياطيات Scout-6 مستنفدة بالكامل؛ الدفعة التالية تحتاج Scout-7. **الدفع التلقائي 17:00:** التزامان 34 ملفًا (`53de537` + `443e67c`). **أرشيف #103–106 محسوبة. يعمل الآن: 16** (10 S6 + 4 W10-401–404 + QA306 + W10-405).

## §414 — لا دروس أرشيف جديدة؛ تقارير W10-339–358 المتأخرة كلها MOOT (2026-12-03 ~17:16)

**لا أرقام أرشيف جديدة.** تقارير القرّاء العشرين W10-339–358 وصلت متأخرة — كل دروسها محسوبة أصلًا في §§408–410 (أرشيف #80–98): Hawkins #80، Camper #81، Hatton #82، Burbidge #83، Whittock Oxford #84، Progressive Drawing-Book #85، Rosenberg #86، Hulme #87، Jacobs #88، Prout #89، Syme #90، Templeton #91، Johnson #92، Kirkbride #93، Herkomer #94، Baker #95، Augsburg #96، Saward #97، Blanc #98 (+ Apostol رياضيات بلا رقم أرشيف). الملفات على القرص بلا تغيير؛ لا إعادة QA ولا إعادة عدّ (§342). QA306 (Ropes) ما زال يعمل؛ قرّاء S6 (W10-391–400) وقرّاء الاحتياطيات (W10-401–405) ما زالوا يعملون — Malton يكتب أشكاله الآن؛ Scout-7 يُطلق بعد انتهاء قرّاء S6. **أرشيف #100–106 محسوبة. يعمل الآن: 16.**

## §415 — Ropes #107 محسوب (FIX-195)؛ Oram → QA307 وMalton → QA308 (2026-12-03 ~17:21)

**Ropes #107** (QA306 + FIX-195: عدّ الأسئلة 40 ← 73 (تحقق مستقل)؛ تسميات fig1 (نقطة المسافة 6.35، نقطة النظر s_y−0.5)؛ قوس fig3 صار 75°…105° بين الشعاعين؛ تسمية «خط الأرض الأصلي» تحت الوتر (dist−0.35)؛ «الوجه الأمامي» في fig4 إلى y=0.2؛ «مغلق» في fig6 للأسفل 0.45؛ خطا fig5 المتقطعان يتوقفان عند y=5.3 تحت العنوان. الديمو exit 0 مرتين، 6/6 مطابقة بايتًا، الأحجام الجديدة 72,032/61,991/96,446/65,651/71,981/94,545، فحص بصري مكبّر للخمسة المُصلحة). **Oram → QA307** (W10-401، 4,634/173,984، 40/10، الديمو exit 0 و6/6 مطابقة بايتًا، المسح النثري 1؛ المصدر نزّله المنسق وحفظه). **Malton → QA308** (W10-396، 4,791/283,889، 40/10، الديمو exit 0 و6/6 مطابقة بايتًا، المسح النثري 3؛ QA308 يتحقق من غياب فصل الظلال وملحق الانعكاسات من طبقة النص ومن عدم التسرب من دروس المنظور). **أرشيف #107 محسوب. يعمل الآن: 15** (13 قارئًا + QA307–308).

## §416 — Parsey وAyres وTymms وClifford هبطوا → QA309–312 (2026-12-03 ~17:23)

**Parsey → QA309** (W10-397، مصغّرات على العاج، 6,134/241,588)؛ **Ayres → QA310** (W10-393، تلوين الصور، 10,107/439,986 — QA310 يتحقق من خلو القواعد من ذيل الإعلانات)؛ **Tymms → QA311** (W10-395، التذهيب، 10,364/343,101 — QA311 يتحقق بصريًا من التفاف libraqm في التسميات العربية)؛ **Clifford → QA312** (W10-403، الأشجار، تقرير مسترد من قاعدة البيانات حدث 2361، 15,722/145,836، الماسح 1920 لم يُستخدم — QA312 يتحقق من التمييز عن Needham/Francia/Cole). تقرير Malton المكرر MOOT (أُرسل إلى QA308 في §415). **الدفع التلقائي:** التزام `119280c` (6 ملفات — أشكال Fielding). **في QA: 6 (QA307–312). يعمل الآن: 15** (9 قرّاء + 6 QA).

## §417 — Dennis وBardwell وKendrick هبطوا → QA313–315 (2026-12-03 ~17:24)

**Dennis → QA313** (W10-399، منظور الدرجة الثانية، 6,070/192,059 — QA313 يتحقق من غموض السنة ومن عدم التسرب من دروس المنظور)؛ **Bardwell → QA314** (W10-402، تقرير مسترد من قاعدة البيانات حدث 2365، 3,073/160,384، المصدر نزّله المنسق وحفظه — تمارينه قائمة مرقّمة لا عناوين، أُبلغ QA314 بذلك)؛ **Kendrick → QA315** (W10-404، تقرير مسترد حدث 2364، 4,331/129,626 — QA315 يتحقق من عدم التسرب من دروس المصغّرات). **في QA: 9 (QA307–315). يعمل الآن: 15** (6 قرّاء + 9 QA). Scout-7 ما زال مؤجلًا حتى انتهاء قرّاء S6 (5 باقون + الاحتياطي W10-405).

## §418 — Oram #108 محسوب (FIX-196)؛ Carmichael الزيتي والمائي → QA316–317 (2026-12-03 ~17:26)

**Oram #108** (QA307 + FIX-196: التمرين 1 «ثماني درجات للظلال» ← «سبع درجات» عنوانًا وجسمًا، والدخول الثامن في الديمو حُذف — `shadow_steps` صار 7؛ صياغة الرسوم الخمسة صُححت إلى الذكر الجماعي (أسطر 372–376) بلا أسماء منفردة. الديمو exit 0 مرتين، fig1 41,214 ← 38,797 ومطابقة بايتًا بين التشغيلين، فحص بصري — 7 أشرطة ظل و8 أنوار). **Carmichael الزيتي → QA316** (W10-400، 3,821/176,329، 40/10، الديمو exit 0 و18 فحصًا و6/6 مطابقة بايتًا؛ اللوحات لم تُرَ كصور — QA316 يتحقق من الإفصاح). **Carmichael المائي → QA317** (W10-405، 6,902/119,811، 40/10، الديمو exit 0 و6/6 مطابقة بايتًا؛ تقرير القارئ لم يصل كتسليم — الأرقام من تحقق المنسق؛ QA317 يتحقق من عدم التسرب من الزيتي). **أرشيف #108 محسوب. في QA: 10 (QA308–317). يعمل الآن: 14** (4 قرّاء S6 + 10 QA).

## §419 — Hayter وDaplyn وDubreuil هبطوا → QA318–320؛ Scout-7 أُطلق (2026-12-03 ~17:30)

**Hayter → QA318** (W10-394، منظور ورسم وتلوين 1815، 8,549/368,723 — اللوحات الـ17 لم تُرَ كصور؛ «Back of Foldout Not Imaged» في الطبقة)؛ **Daplyn → QA319** (W10-398، مناظر أستراليا 1902، 11,740/235,755 — النصف الثاني كتالوج بنفولد التجاري، بلا قواعد منه — QA319 يتحقق)؛ **Dubreuil → QA320** (W10-392، ممارسة المنظور 1765، 9,040/488,352 — اللوحات النحاسية الـ150 لم تُرَ كصور؛ مسح المنسق 6 هو بصمة SHA-256 في س 215 — سابقة §363 — والمسح الصحيح 3). **Scout-7 أُطلق (W10-406)** لقائمة S7-1–S7-10 + R1–R5 — الدفعة S6 شبه منتهية (بقي Salmon). **في QA: 13 (QA308–320). يعمل الآن: 15** (Salmon + 13 QA + Scout-7).

## §420 — Carmichael الزيتي #109 (FIX-197) + Carmichael المائي #110 (QA317 PASS) (2026-12-03 ~17:31)

**Carmichael الزيتي #109** (QA316 + FIX-197: فقرة البنية «ستة دروس» تسرد سبعة — صارت «درس نهار صافٍ مفتاحًا لما بعده، ثم بستة دروس» بصيغة QA حرفيًا؛ إصلاح نصي فقط بلا إعادة ديمو. 25 قاعدة مفحوصة؛ الديمو exit 0 و6/6 مطابقة بايتًا؛ التسرب PASS). **Carmichael المائي #110** (QA317 PASS — بلا أي عيب: القواعد الأربعون كلها مفحوصة باستشهادات سطرية؛ الديمو exit 0 و6/6 مطابقة بايتًا؛ التسرب PASS — 0 تداخل مع الزيتي). **أرشيف #109–110 محسوبة. في QA: 11 (QA308–315 + QA318–320). يعمل الآن: 13** (Salmon + 11 QA + Scout-7).

## §421 — 4 تقارير قرّاء متأخرة كلها MOOT (2026-12-03 ~17:32)

**لا أرقام أرشيف جديدة.** تقارير W10-401–404 المتأخرة (Oram، Bardwell، Kendrick، Clifford) — كل دروسها عولجت أصلًا: Oram محسوب #108 في §418 (الملف على القرص هو النسخة المُصلحة FIX-196، لا حالة التقرير القديمة)؛ Bardwell → QA314 في §417 (الملف بلا تغيير، 35,289 بايتًا)؛ Kendrick → QA315 في §417؛ Clifford → QA312 في §416. لا إعادة QA ولا إعادة عدّ (§342). **في QA: 11. يعمل الآن: 13** (Salmon + 11 QA + Scout-7).

## §422 — Malton #111 محسوب (FIX-198)؛ تسليم QA307 المباشر مكرر MOOT (2026-12-03 ~17:33)

**Malton #111** (QA308 + FIX-198: تسمية fig1 العليا +0.32؛ تسمية fig2 الطويلة إلى (−0.25, 0.8, ha=right) و«i» إلى (+0.14, −0.28)؛ تسمية fig3 «العين» إلى (0.15, 0.45)؛ تعليق الجملون R35 ← R33. الديمو exit 0 مرتين، fig1 ‏27,706 وfig2 ‏39,147 وfig3 ‏41,938، وfig4–6 مطابقة لبصمات QA308؛ فحص بصري للثلاثة المُصلحة. فصل الظلال وملحق الانعكاسات غائبان فعلًا ولا قاعدة عليهما). **تسليم QA307 المباشر MOOT** (نفس الحكم المسترد حدث 2368 — Oram محسوب #108 في §418). **أرشيف #111 محسوب. في QA: 10 (QA309–315 + QA318–320). يعمل الآن: 12** (Salmon + 10 QA + Scout-7).

## §423 — Hayter #112 محسوب (QA318 PASS) (2026-12-03 ~17:34)

**Hayter #112** (QA318 PASS — بلا أي عيب: 21 قاعدة مفحوصة باستشهادات سطرية؛ الديمو exit 0 و6/6 مطابقة بايتًا؛ التسرب PASS — «ربع نور وربع ظلام» قاعدة رينولدز مشتركة مؤسسة في طبقة Hayter نفسه لا نسخ؛ اللوحات الـ17 لم تُرَ كصور و«Back of Foldout Not Imaged» ×6 في الطبقة — الإفصاح دقيق). **أرشيف #112 محسوب. في QA: 9 (QA309–315 + QA319–320). يعمل الآن: 11** (Salmon + 9 QA + Scout-7).

## §424 — تقرير قارئ Carmichael المائي المتأخر MOOT (2026-12-03 ~17:34)

**لا أرقام أرشيف جديدة.** تقرير W10-405 المتأخر (Carmichael المائي) — الدرس محسوب #110 في §420 (QA317 PASS)؛ الملف بلا تغيير (53,690 بايتًا). ملاحظة مسح: القارئ يذكر 3 (أمثلة OCR في ملاحظة الصدق) مقابل 2 عند المنسق وQA317 — كلها دون 8، بلا إعادة فتح (§399). لا إعادة QA ولا إعادة عدّ (§342). **في QA: 9. يعمل الآن: 11** (Salmon + 9 QA + Scout-7).

## §425 — Daplyn #113 محسوب (FIX-199) (2026-12-03 ~17:35)

**Daplyn #113** (QA319 + FIX-199: نقطة الباخرة في fig6 من y=4.05 إلى y=3.72 على خط الأفق. الديمو exit 0 مرتين، fig6 ‏44,739 ← 44,755 ومطابقة بايتًا بين التشغيلين، وfig1–5 مطابقة بايتًا؛ فحص بصري. 30+ قاعدة مفحوصة؛ التسرب PASS. **تصحيح لسجل §419:** كتالوج بنفولد يبدأ ~س 3164 لا ~3900 (النص التعليمي ينتهي ~س 3150) — ليس عيبًا في الدرس: الدرس لا يذكر رقم سطر للكتالوج ولا قاعدة مبنية عليه). **أرشيف #113 محسوب. في QA: 8 (QA309–315 + QA320). يعمل الآن: 10** (Salmon + 8 QA + Scout-7).

## §426 — Dubreuil #114 محسوب (FIX-200)؛ الدفع التلقائي 39 ملفًا (2026-12-03 ~17:36)

**Dubreuil #114** (QA320 + FIX-200: القاعدة 33 «نصف قدم» ← «أربع بوصات إذا كان مربع المخطط قدماً» (المصدر س 5369–5371)؛ إصلاح نصي فقط بلا إعادة ديمو. ملاحظة: الجملة في س 104 لا س 116 كما ذكر QA320. 20+ قاعدة مفحوصة؛ الديمو exit 0 و6/6 مطابقة بايتًا؛ المسح الصحيح 3 (الساذج 15 والمنسق 6 كلاهما بصمة SHA-256 في س 217 — سابقة §363)؛ R30 برّأه QA320. **الدفع التلقائي 17:18:** التزامان 39 ملفًا (`2e081a2` 31 ملفًا teach/drawing + `13c15b0` 8 ملفات teach/archive — Francia). **أرشيف #114 محسوب. في QA: 7 (QA309–315). يعمل الآن: 9** (Salmon + 7 QA + Scout-7).

## §427 — 7 دروس تُحسب #115–121 (QA309–315 + FIX-201–206)؛ Salmon ← QA321 (2026-12-03 ~17:37–17:45)

**Parsey #115** (QA309 + FIX-201: 5 مواضع «archive.org» عارية لُفّت في backticks؛ ملاحظة الأمانة «بعد كلمة النهاية» ← «بعد خاتمة الكتاب (ختم الطباعة في السطر 6039)». المسح بعد الإصلاح 1؛ أطول رمز لاتيني «Scribd»). **Ayres #116** (QA310 + FIX-202: جملة «التدريب بالسيبيا وحدها» في القاعدة 22 حُذفت بصيغة QA حرفيًا؛ عنوان القاعدة تبعها «...والتدريب»). **Tymms #117** (QA311 PASS — بلا أي عيب؛ تحقق المنسق على القرص: ديمو /tmp exit 0 و6/6 مطابقة بايتًا؛ مسار raqm مؤكد). **Clifford #118** (QA312 + FIX-203: تصحيح النسب — الطبقة المحفوظة هي مسح `treestreedrawing00clif` (الطبعة السادسة) لا عنصر 1909؛ الكتالوج بأسعار 1 مارس 1928؛ صُحّح جدول المصادر وملاحظة الأمانة وصف R3 في SCOUT6). **Dennis #119** (QA313 + FIX-204: «أربعين مسألة» ← 21 ورقة/52 جزءًا؛ القاعدة 20 كتوضيح للتعريف السابع عشر؛ fig2 التسمية إلى اليسار + خلفية بيضاء؛ fig2 ‏41,394 ← 41,386). **Bardwell #120** (QA314 + FIX-205: القاعدة 34 «الأربعة الرئيسية» ← «من ألوان التزجيج الرئيسية... ومنها أيضًا الألترامارين والأزور والكارمين»؛ fig4 التسمية (3.0، 2.5) ← (2.2، 2.5)؛ fig4 ‏52,414 ← 52,379). **Kendrick #121** (QA315 + FIX-206: fig3 أخذ عينات بالرفض بدل مسار القطع غير المؤثر؛ fig3 ‏94,284 ← 98,729؛ الألواح الثلاثة فُحصت عند 3× — لا نقطة تعبر الحدّ). كلها 40/10؛ كل الديموهات exit 0 مرتين؛ كل الأشكال غير المُصلحة مطابقة بايتًا؛ كل الأشكال المُصلحة فُحصت بصريًا. **أرشيف #115–121 محسوبة. في QA: 1 (QA321 Salmon). يعمل الآن: 2** (QA321 + Scout-7). **أمر المالك 17:45: تحويل كل العمال إلى الرياضيات والفيزياء — التنفيذ §428.**

## §429 — Scout-7 سلّم — 10 + 5، يُحفظ ولا يُطلق (الأرشيف متوقف مؤقتًا) (2026-12-03 ~17:51)

`ARCHIVE_DRAWING_SCOUT7.md` (180 سطرًا): S7-1 Thomas زخرفة جدارية (1869، 30,896)؛ S7-2 W. Smith دليل المعلم للرسم الحر (1879، 10,333)؛ S7-3 Bradley دليل الإضاءة (1870، 15,535)؛ S7-4 Mansion رسائل التصوير المصغّر (1822، 6,175)؛ S7-5 Nichols الفخار (1878، 5,727)؛ S7-6 Boutet التصوير المصغّر (1739، 11,128)؛ S7-7 Emerson المنظور (1768، 7,907)؛ S7-8 Taylor مبادئ المنظور الخطي (1835، 5,434)؛ S7-9 Clark مساعد الهاوي (1826، 5,076)؛ S7-10 Richmond فن رسم المناظر (1927، 4,332). احتياط: R1 Audsley (1867)؛ R2 Fournier (1761)؛ R3 Sargent (~1898)؛ R4 Russell الطباشير (1773)؛ R5 Pratt (1901، OCR مفتت).
**تحقق المنسق:** كل المعرّفات الـ15 غير موجودة في الدروس المحسوبة/PROGRESS.md — لا تصادم. **Pocock *Pen and Ink* (1925) محسوم: ليس كتاب رسم** (دليل كتابة نثر) — لا يُسند أبدًا. **حجزان جديدان بنفس المؤلف:** Morse *Secret of pictorial art* (1879)؛ Dubreuil *Perspective practical* (1698) — لقرار المالك. **لا قرّاء S7 الآن** — الأرشيف متوقف مؤقتًا بأمر 17:45 (كل العمال إلى الرياضيات والفيزياء)؛ القائمة محفوظة للاستئناف.

## §430 — Salmon يُحسب — أرشيف #122 (2026-12-03 ~17:55)

Salmon *Polygraphice* (1675) حُسب 40/10 — أرشيف #122. حكم QA321 (CONDITIONAL PASS، 4 عيوب) أُصلح شخصيًا (FIX-207): R36 القرمز "أكثر من مئة وخمسة وعشرين ألف ضعف وزنها"؛ R35 حُذفت جملة التبليل الأربع/خمس مرات؛ R2 حُذفت "يومين أو ثلاثة"؛ fig5 الشجرة (760,100)→(540,100) مع إعادة تشغيل الديمو (exit 0، fig5 36,905→37,015 بايتًا، الأشكال 1–4 و6 md5-identical، وfig5 فُحصت بصريًا — الشجرة بعيدة عن اللافتة). ملاحظة QA321 عن تليين R20 سُجلت ولم تُطبق (ملاحظة لا عيب).
