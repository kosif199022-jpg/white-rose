# Archive.org Drawing Scout Report — Scout-6 (Wave 10)

**Scout date:** 2026-12-03. **Source:** archive.org only (advancedsearch API + metadata API).
No Scribd, no lesson files written, no GitHub touched.
**Job:** DISCOVERY ONLY — next 10 books for the next reader batch.

## Method & cross-checks

- Read first: `PROGRESS.md` (counted lessons, blocked list, partial list),
  `ARCHIVE_DRAWING.md` (slice 1 top-30 + scout-2/3/4/5 assignment §279/§281/§398/§401/§404/§407),
  `ARCHIVE_DRAWING_SCOUT5.md` (S5-1–S5-10 + R1–R5 + verified extras + Held list),
  `DRAWING100_CANON.md`, `DRAWING_THOUSANDS.md`, and the lesson filenames in
  `teach/archive/` (113 `.md` files) and `teach/drawing/` (160 `.md` files) —
  checked together, per the §330 lesson (archive.org lessons live in `teach/archive/`).
- Collision check: every candidate below was checked by identifier grep AND by
  author/title against the lesson files, `PROGRESS.md`, `DRAWING100_CANON.md`,
  `DRAWING_THOUSANDS.md` and the scout-2/3/4 reports before listing. The check
  caught one live collision this run (Collins, see Excluded) and confirmed the
  "unrelated mention" flags (Carmichael 561 = number theory; Mackendrick =
  film; Russell = film Archiveology; Mansion = a word in Framed Perspective
  notes; Pratt = Pratt Institute; Ibbetson = an OCR-typo mention inside the
  Fielding lesson; Nichols ≠ Nicholson) are NOT collisions.
- Advancedsearch queries run (all `mediatype:texts`, year-filtered `[* TO 1928]`
  unless noted; `rows=50`):
  1. `title:(watercolour OR watercolor)` — numFound 48, 48 rows examined.
  2. `title:(oil) AND title:(painting)` — numFound 180, 50 rows.
  3. `title:(pastel)` — numFound 114, 50 rows.
  4. `title:(charcoal)` — numFound 179, 50 rows.
  5. `title:("pen and ink")` — numFound 122, 50 rows.
  6. `title:("still life")` — numFound 34, 34 rows.
  7. `title:(landscape) AND title:(painting)` p.2 — numFound 151, 50 rows.
  8. `title:(portrait) AND title:(painting)` p.2 — numFound 45, 0 rows (single
     page; S5 already covered p.1 — portrait is exhausted).
  9. `title:(perspective) AND title:(drawing OR artist OR art)` — numFound 174, 50 rows.
  10. `title:(marine) AND title:(painting OR drawing)` — numFound 10, 10 rows.
  11. `title:(miniature) AND title:(painting)` — numFound 50, 50 rows.
  12. `title:(trees) AND title:(drawing OR painting OR sketching)` — numFound 12, 12 rows.
  13. `title:(illuminating OR illumination)` — numFound 738, 50 rows.
  14. `title:(drawing) AND title:(school OR schools OR beginner OR elementary)` p.2 — numFound 332, 50 rows.
  15. `title:(accidence OR gamut) AND title:(painting)` — numFound 1, 1 row (Ibbetson identifier hunt).
  Total rows examined: 555.
- Verification: every candidate below was checked via the metadata API
  (`archive.org/metadata/<id>`) — `_djvu.txt` present with exact byte size, date,
  and `possible-copyright-status` / licence recorded. **47 metadata checks in this
  run, 46 confirmed a `_djvu.txt`, 1 failed (Andrews *Practical Perspective* —
  no `_djvu.txt` at all; see Excluded). Nothing was padded.**
- No 429 rate-limit was hit in this run (15 search calls + 47 metadata calls, 2–3 s gaps).
- Status of the previous batch: Scout-5's S5-1–S5-10 are ALL counted (archive
  #70–79); S5 reserves R1–R3 landed → QA278–280 (Hawkins, Camper, Hatton —
  numbers #80–82 reserved); R4 Burbidge and R5 Saward have landed (lesson files
  on disk in `teach/archive/`). Scout-5 verified extras W10-345–358 are
  assigned and landed (Whittock Oxford, Progressive Drawing-Book, Rosenberg,
  Hulme, Syme, Templeton, Michel Jacobs, Prout, Johnson, Kirkbride, Herkomer,
  Blanc, Baker, Augsburg — all have lesson files on disk). The remaining S5
  extras (Whittock *British Drawing-Book*, Weisman, Harper, Holme, G. Brown
  flower treatise, *Series of Progressive Lessons* flower painting, Kettelle,
  Ropes, Perkins) are already assigned in this sweep per the task guard and are
  NOT re-listed here.

## Ranked candidates S6-1–S6-10 (all PD + `_djvu.txt` verified)

| # | Identifier | Title | Author | Year | `_djvu.txt` bytes (verified) | Rights basis | Notes (why it fits, caveats) |
|---|---|---|---|---|---|---|---|
| S6-1 | `gri_33125008248540` | Polygraphice: or The arts of drawing, engraving, etching, limning, painting, washing, varnishing, gilding, colouring, dying, beautifying and perfuming — to which is added a discourse of perspective and chiromancy | William Salmon | 1675 | 767,305 | PD — `NOT_IN_COPYRIGHT` | **Largest text layer in this run, and the earliest broad manual in the track.** Drawing + engraving + etching + limning + painting + a perspective discourse in one 17th-century manual — same class as the counted *Excellency of the Pen and Pencil* (1668). Caveat: archaic spelling/typography — OCR will be rough in places; visual page reading alongside the text layer, as with the 1668 book. |
| S6-2 | `gri_33125011165624` | The practice of perspective, or, An easy method of representing natural objects according to the rules of art | Jean Dubreuil (trans. Ephraim Chambers) | 1765 | 488,352 | PD — `NOT_IN_COPYRIGHT` | **Perspective classic — 150 copper-plates.** Landscapes, gardens, buildings, figures in draught and relievo, shadows by natural and artificial light, drawing after nature. Getty scan. The 1698 *Perspective practical* (same author, `perspectivepract00dubr`) is a different, earlier work — NOT metadata-checked this run; see "seen but not verified". |
| S6-3 | `howtopaintphotog00ayre_0` | How to paint photographs in water colors and in oil: how to work in crayon, make the chromo-photograph, retouch negatives and instructions in ceramic painting | George B. Ayres | 1883 | 439,986 | PD by date (1883, pre-1929); rights field blank in metadata | **Photograph painting / retouching — a NEW topic for the track.** Brush-work in all kinds of photo-portraiture, crayon, chromo-photograph, ceramic painting. Practical handbook for students and photographers. |
| S6-4 | `gri_33125010814511` | An introduction to perspective, drawing, and painting in a series of pleasing and familiar dialogues between the author's children | Charles Hayter | 1815 | 368,723 | PD — `NOT_IN_COPYRIGHT` | **Foundations — perspective + practical geometry + colour mixture + miniature, crayon and oil directions, taught as dialogues.** Getty scan. Later scans exist (`introductiontope00hayt_0` 1845, `introductiontope00hayt_1` 1825, `in.ernet.dli.2015.511581`) — same work, NOT used. |
| S6-5 | `10800458` | The art of illuminating as practised in Europe from the earliest times: illustrated by borders, initial letters and alphabets selected & chromolithographed by W. R. Tymms; with an essay and instructions | William Robert Tymms | 1860 | 343,101 | PD by date (1860, pre-1929); rights field blank in metadata | **Illumination / missal painting — a NEW topic for the track.** Essay + instructions: what illumination was, what it should be, how it may be practised. Pairs with the illuminating extras below (Bradley, Audsley, Laurent de Lara, Redgrave). |
| S6-6 | `youngpaintersmau00malt` | The young painter's maulstick: being a practical treatise on perspective, containing rules and principles for delineation on planes | James Malton | 1800 | 283,889 | PD by date (1800, pre-1929); rights field blank in metadata | **Perspective treatise — Vignola/Sirigatti mechanical process united with Brook Taylor's theory, addressed to students in drawing.** |
| S6-7 | `artofminiaturepa00pars` | The art of miniature painting on ivory | Arthur Parsey | 1831 | 241,588 | PD by date (1831, pre-1929); rights field blank in metadata | **Miniature painting on ivory — a NEW topic for the track** (the counted Templeton covers miniature + colouring photographs generally; Parsey is ivory-specific). Companion scan `artofminiaturepa00parsgoog` is the same work, NOT used. |
| S6-8 | `landscapepaintin00dapl` | Landscape painting from nature in Australia: a manual for the student in oil and water colours | A. J. Daplyn (with W. Lister Lister) | 1902 | 235,755 | PD by date (1902, pre-1929); rights field blank in metadata | **Landscape manual with a new geography (Australia) — oil and water colours from nature.** |
| S6-9 | `gri_33125013604554` | Second grade perspective, (theory and practice): specially prepared for the use of art students | H. J. Dennis | 1893 | 192,059 | PD by date (1893, pre-1929); rights field blank in metadata | **Perspective for art students — theory and practice, graded course.** Getty scan. |
| S6-10 | `marinelandscapep00carm` | Marine and landscape painting in oil | J. W. Carmichael | 1880 | 176,329 | PD by date (1880, pre-1929); rights field blank in metadata | **Marine painting — a NEW topic for the track.** Oil; companion water-colours volume (1885) is R5 below — same author, different book/medium, held as reserve rather than ranked alongside. |

## Reserves R1–R5 (also verified PD + `_djvu.txt`; held for the next batch)

| # | Identifier | Title | Author | Year | `_djvu.txt` bytes | Rights | Note |
|---|---|---|---|---|---|---|---|
| R1 | `preceptsobservat00oram_0` | Precepts and observations on the art of colouring in landscape painting | William Oram (ed. Charles Clarke) | 1810 | 173,984 | PD by date (1810); rights field blank | Colouring in landscape painting — colour practice to pair with the landscape manuals. |
| R2 | `practiceofpainti00bard` | The practice of painting and perspective made easy: in which is contained, the art of painting in oil, with the method of colouring … and a new, short, and familiar account of the art of perspective | Thomas Bardwell | 1756 | 160,384 | PD by date (1756); rights field blank | Oil painting + perspective in one early manual, copper-plates by Vivares. Duplicate 1795 scan `gri_33125010872170` (same work) NOT used. |
| R3 | `treestreedrawing00clif` | Trees and Tree Drawing | Edward C. Clifford | 6th ed. (later reprint; catalogue 1 Mar 1928) | 145,836 | PD (6th-ed. text; scan is a later reprint); rights field blank | Trees — the track's tree shelf is Needham/Francia/Cole (all counted); Clifford is the next tree book. CAVEAT: text file is named `Trees and Tree Drawing by Edward C. Clifford_djvu.txt` (spaces/caps), NOT `<id>_djvu.txt` — same class as the scout-5 Hatton/Koller items. CORRECTION (QA312): the retained text layer IS the `treestreedrawing00clif` scan — the bound catalogue is priced 1 March 1928, so the scanned copy is a later reprint, not the 1909 printing; the lesson was corrected to say so. |
| R4 | `conversationsona00kend` | Conversations on the art of miniature painting | Emma Eleanora Kendrick | 1830 | 129,626 | PD by date (1830); rights field blank | Miniature painting taught as conversations — pairs with Parsey (S6-7) from the learner's side. |
| R5 | `artofmarinepaint00carm` | The art of marine painting in water-colours | J. W. Carmichael | 1885 | 119,811 | PD by date (1885); rights field blank | Marine painting in water-colours — sibling of S6-10 (same author, different book/medium). Rank one Carmichael per batch; this one waits. |

## Held for owner call (same author as an already-counted lesson — different book)

New this run (all found in the queries above; none metadata-checked — the hold
is on authorship, not readability):

| Identifier | Title | Author | Year | Counted lesson of the same author |
|---|---|---|---|---|
| `gri_33125006526269` (+ `handbookforpaint00muck_0`, 1882 scan) | A handbook for painters and art students on the character, nature, and use of colours … also short remarks on the practice of painting in oil and water colours | William J. Muckley | 1893 | Muckley, *A manual on flower painting in oil colours* (counted). Same author, different book — held. |
| `manualonfruitsti00muck` | A manual on fruit & still-life painting in oil and water colours from nature | William J. Muckley | 1890 | Same as above — held. (Also a still-life angle: would otherwise be the only new still-life teaching book found this run.) |
| `gri_33125012280588` | On painting in oil and water colours, for landscape and portraits … method of painting in wax, or encaustic | T. H. Fielding | 1839 | Fielding, *Painting in oil and water colours* (W10-224, counted #54). Same author, different book — held. |
| `guidetooilpainti13temp` | A guide to oil painting | J. S. Templeton | 1870 | Templeton, *The Guide to Miniature Painting and Colouring Photographs* (counted). Same author, different book — held. |
| `landscapepaintin00burn` | Landscape painting in oil colours, explained in letters on the theory and practice of the art | John Burnet | 1849 | Burnet, *Practical hints on light and shade in painting* (counted). Same author, different book — held (joins the Burnet portrait/landscape extras already held). |
| `theorypracticeof00barn` | The theory and practice of landscape painting in water-colours | George Barnard | 1871 | Barnard, *Landscape painting in water-colours* (S3-9, counted). Same author, different book — held. |
| `landscapepaintin00harr_0` (also `landscapepainti00harrgoog`, `landscapepaintin0000harr`, `landscapepaintin00harriala`, `landscapepainti02harrgoog` 1920) | Landscape painting | Birge Harrison | 1909 | Harrison, *Landscape painting* (S3-8, counted). Same author, different book — held. |
| `imaginationinlan00hameuoft` (also `imaginationinlan00hame_0`) | Imagination in landscape painting | Philip Gilbert Hamerton | 1896 | Hamerton, *The Graphic Arts* (S5-2, counted #72). Same author, different book — held. |
| `miniaturepainter00whit` | The miniature painter's manual | N. Whittock | 1844 | Whittock, *The Oxford Drawing Book* (counted) + *The British Drawing-Book* (assigned this sweep). Same author, different book — held; two Whittock books are already in flight this sweep. |
| `amanualfirstpri00weiggoog` | A manual of the first principles of drawing, with the rudiments of perspective | Charles Harvey Weigall | 1853 | Weigall, *A Guide to Animal Drawing* (counted). Same author, different book — held (joins the held Weigall *Art of Figure Drawing*). |
| `lightandshadewi01crosgoog` (1897) / `lightshadewithch00cros` (1901) | Light and shade with chapters on charcoal, pencil, and brush drawing | Anson K. Cross | 1897/1901 | Cross, *Free-hand drawing, light and shade and free-hand perspective* (counted). Same author, different book — already held since scout-2; re-confirmed this run (both scans found in the charcoal query). |

Still held from earlier rounds (not re-listed as new): Weigall *Art of Figure
Drawing* (1852); Koller 1925 ICS reissue (likely same course text as the counted
1916 scan — needs comparison first); Merrifield *Original Treatises* (1849);
Fowler *Portrait and Figure Painting* (same author as counted Fowler charcoal
lesson); Pennell *Etchers and Etching* (same author as counted Pennell *Modern
Illustration*); Fielding *The Art of Engraving* (same author as W10-224
Fielding); Howard *The Science of Drawing, Part I: Trees* (same author as
counted Howard Part III figure lesson); Burnet portrait/landscape extras (same
author as counted Burnet light-and-shade lesson).
Dow *Composition* lead (unchanged): the Cornell scan `cu31924058780218`
(155,174 B, full text) may complete the PARTIAL Dow lesson (chs X–XIII,
pp. 69–99) — completion source, NOT a new lesson.

## Further verified extras (metadata-checked this run, not ranked — for a future scout)

- **Perspective (more):** `drbrooktaylorsp00taylgoog` — Taylor, *Dr. Brook
  Taylor's Principles of Linear Perspective* (1835, 187,554 B,
  `NOT_IN_COPYRIGHT`); `treatiseoftheory00four` — Fournier, *A treatise of
  the theory and practice of perspective* (1761, 152,798 B);
  `PerspectiveIncluding` — Pratt, *Perspective: including the projection of
  shadows and reflections* (1901, 127,912 B, CC public-domain mark);
  `linearperspecti00andegoog` — Anderson, *Linear perspective and model
  drawing* (1877, 62,205 B, `NOT_IN_COPYRIGHT`);
  `elementary-perspective-drawing-part-iii` — Cartlidge & Hirst, *Elementary
  Perspective Drawing — Part III* (1892, 41,893 B; text file named
  `Elementary Perspective Drawing Part III_djvu.txt`, NOT `<id>_djvu.txt`;
  Parts I–II not found in this run).
- **Miniature (more):** `gri_33125011161045` — Mansion, *Letters upon the art
  of miniature painting* (1822, 231,761 B, `NOT_IN_COPYRIGHT`);
  `bim_eighteenth-century_the-art-of-painting-in-m_boutet-claude_1739` —
  Boutet, *The art of painting in miniature* (1739, 218,985 B);
  `bim_eighteenth-century_elements-of-painting-wit_russell-john_1773` —
  Russell, *Elements of painting with crayons* (1773, 139,456 B — crayons +
  water colours + miniature directions in one volume);
  `artminiaturepai00daygoog` — Day, *The art of miniature painting* (1852,
  63,076 B, `NOT_IN_COPYRIGHT`); `ibbetson-1828-an-accidence-or-gamut-of-painting-in-oil`
  — Ibbetson, *An Accidence, or Gamut, of Painting in Oil* (1828, 64,845 B,
  CC public-domain mark; text file named `Ibbetson 1828
  An_Accidence_Or_Gamut_of_Painting_in_Oil_djvu.txt`, NOT `<id>_djvu.txt` —
  the S5 "nonstandard text filename" item, now verified).
- **Illuminating (more):** `manualofillumina00brad_1` — Bradley, *A manual of
  illumination on paper and vellum* (1870, 338,210 B);
  `guidetoartofillu00auds_0` — Audsley, *Guide to the art of illuminating
  and missal painting* (1867, 167,809 B); `elementaryinstru00lauriala` —
  Laurent de Lara, *Elementary instruction in The art of illuminating and
  missal painting on vellum* (1856, 81,285 B, `NOT_IN_COPYRIGHT`);
  `emblematicillumi00redg` — Redgrave, *Emblematic illumination* (1862,
  82,063 B — illuminating scripture texts in oils or water-colours).
- **Landscape / general:** `muralormonumenta00thom` — Thomas, *Mural, or
  monumental decoration* (1869, 576,766 B — fresco, encaustic, water-glass,
  mosaic, oil painting; aims and methods); `amateursassistan00clar` —
  Clark, *The amateur's assistant* (1826, 166,867 B — sketching from nature,
  perspective, tinting sketches, water-colours, transparent painting);
  `bwb_KS-813-984` — Richmond, *The Art of Landscape Painting* (1927,
  146,344 B — last pre-1929 year); `seriesofprogress00coxd` — Cox, *A
  series of progressive lessons … landscape painting in water colours*
  (1816, 28,310 B — thin, plate book; visual read carries the lesson);
  `gri_33125011899925` — Alston, *Hints to young practitioners, in the
  study of landscape painting* (1820, 45,712 B, `NOT_IN_COPYRIGHT` — thin,
  5 engravings showing stages of the neutral tint);
  `isbn_9781297562525` — Gregg, *Rendering in pen and ink; Instruction
  Paper* (1906, 27,924 B — thin, short instruction paper, not a full book).
- **Schools / teachers:** `teachersmanualf00smitgoog` — Smith, *Teacher's
  Manual for Freehand Drawing in Intermediate Schools* (1879, 352,995 B,
  `NOT_IN_COPYRIGHT`); `manualofsuggesti00sargrich` — Sargent, *Manual of
  suggestions in form, drawing, and color for the public schools of New
  York* (1898, 151,914 B, `NOT_IN_COPYRIGHT`);
  `teachersguideco00sticgoog` — Stickney, *Teacher's Guide: Companion to
  Bartholomew's Primary School Drawing Cards* (1870, 115,439 B,
  `NOT_IN_COPYRIGHT`); `elementarydrawin0000hfos` — Newey, *Elementary
  Drawing* (1894, 86,805 B); `cihm_92250` — Reading, *The high school
  drawing course, freehand* (1888, 12,700 B — very thin microform);
  `cihm_89804` — Casselman, *The public school drawing course* (1899,
  14,300 B — very thin microform).
- **Decorative / craft:** `cu31924031224334` — Nichols, *Pottery; how it is
  made, its shape and decoration* (1878, 225,631 B — practical instructions
  for painting on porcelain and pottery); `dupasteltraitde00jozagoog` —
  Jozan, *Du pastel* (1847, 118,739 B, `NOT_IN_COPYRIGHT` — **French**,
  French-capable reader only; the 1860 edition `dupasteltraitede00joza` is
  the same work, NOT used); `handbookelement00handgoog` — *The hand-book
  of the elements of painting in oil* (1842, 34,913 B, `NOT_IN_COPYRIGHT` —
  thin; the S5 extra, now re-verified with the same size).
- **Genre unconfirmed from metadata alone — coordinator must confirm it is a
  teaching manual before assigning:** `bwb_KU-190-994` — Pocock, *Pen and
  Ink* (1925, 394,744 B). Title only, no subtitle in the metadata; it may be
  a drawing manual or a book of pen-and-ink pictures. Do NOT assign on the
  title alone.

## Seen in search results but NOT metadata-checked (a future scout must verify)

- `gri_33125001402557` — Lucien, *Hints on illuminating* (1870).
- `architecturalper00ferg` — Ferguson, *Architectural perspective* (1903 —
  linear perspective + hints on pen-and-ink drawing; architectural).
- `b3192041x` — Payne, *The art of painting in miniature on ivory* (1829 —
  + wax-crayons + burnishing/gilding on glass).
- `b30542595` — Emerson, *Perspective, or, the art of drawing the
  representation of all objects upon a plane* (1768).
- `perspectivepract00dubr` — Dubreuil, *Perspective practical* (1698 —
  same author as S6-2, earlier work).
- `instructionsform00harr` — Harrison, *Instructions for the mixture of
  water-colours* (1830 — miniature + landscape/flower/fruit painting).
- `artistspointofvi00mill` — Milleson, *The artist's point of view* (1912 —
  letters on landscape painting; epistolary, borderline teaching).
- `frick-31072002474643` — Harvey, *Modern miniature painting* (1894 —
  genre unconfirmed: manual or catalogue).
- `ladiesmanualofar00phil` / `ladiesmanualofar00unse` — *Ladies' manual of
  art, or, Profit and pastime* (1887 — self-teacher in decorative art:
  china/glass/velvet painting, sketching, pastel, crayon; decorative-craft).
- `tratadodelapintu00pole` — Poleró, *Tratado de la pintura en general*
  (1886 — **Spanish** general painting treatise: encaustic, tempera, fresco,
  oil, watercolour, miniature, pastel + restoration).
- `lepastelavecleco00jany` — Jany, *Le pastel* (1910 — **French**, written
  lesson + 3 colour plates).
- `boogert1692traitedescouleursbmejanes` — Boogert, *Traité des couleurs
  servant à la peinture à l'eau* (1692 — **French** watercolour colours).
- `cihm_97846` — Shaw Correspondence School, *Perspective* (1910).
- `cihm_09604` — McGuirl, *Perspective and geometrical drawing* (1887 —
  teachers' certificates).
- `icsreferencelibr0000vari_u0s9` — *I.C.S. Reference Library* (1904 —
  geometrical/freehand drawing, perspective, ornamental + architectural
  drawing; big reference volume).
- `artofenamellingu00fish` / `artofenamellingu00fishuoft` — Fisher, *The art
  of enamelling upon metal* (1906 — + appendix on miniature painting on
  enamel; craft-adjacent).
- `secretofpictoria00mors` — Morse, *The secret of pictorial art* (1879 —
  self-instructor in painting on glass/china/satin/paper, oil
  photo-miniature; decorative-craft).

## Checked and excluded (with reason — no padding)

- **Duplicates of counted lessons (same work, second scan — not counted twice):**
  `perspectiveorart00coll_0` (Collins, 1872, 131,535 B) — the COUNTED Collins
  *Perspective, or, The art of drawing what one sees* (lesson
  `teach/drawing/perspective-art-drawing-what-one-sees-collins.md`, read from
  Scribd doc 725734154). Caught by the author/title collision grep this run.
  `paintinginoilam01mclagoog` (McLaughlin, 1888) — the counted McLaughlin
  *Painting in Oil* (`paintinginoilam00mclagoog`). `writingilluminat00johnuoft`
  (Johnston, 1917) — the counted Johnston *Writing & Illuminating, &
  Lettering* lesson. `progressivelesso00lond` — the counted S3 Progressive
  Lessons portrait-painting lesson. `artisticanatomyo00cole_0` (1916) /
  `artisticanatomyo1915cole` (1915) — the counted Cole *Artistic Anatomy of
  Trees* (`artisticanatomyo00cole`, 1920). `lepastelsimplifi00goup` (Goupil,
  1858) — the French edition of the counted Goupil *Pastel Painting
  Simplified* (1890 English). `artoflandscapepa00east` /
  `artoflandscapepa0000alfr_q4s9` / `bwb_P4-AGI-761` (East, 1907) — the
  counted East *Art of Landscape Painting in Oil Colour*
  (`india.history.resource.100639`). `painterinoilcomp00park` /
  `cu31924008636155` (Parkhurst, 1898) — the counted Parkhurst *Painter in
  Oil*. `practiceofoilpai00solo` (Solomon, 1919) — the counted Solomon
  *Practice of Oil Painting*. `paintersmethodsm00lauruoft` (Laurie, 1926) —
  the counted Laurie *Painter's Methods & Materials*.
  `dli.bengal.10689.14992` / `in.ernet.dli.2015.95244` /
  `manualofoilpaint00colliala` / `manualofoilpaint0000honj` /
  `manualofoilpaint00coll` (Collier, 1886–1900) — the counted Collier *Manual
  of Oil Painting*. `studiesoftreesle00need` (Needham, 1884) — the counted
  Needham oak/ash/beech *Studies of Trees*. `threeessaysonpic00gilp` /
  `bim_eighteenth-century_three-essays-on-picture_gilpin-william_1794` /
  `cu31924059053607` (Gilpin, 1792–1808) — the counted Gilpin *Three Essays*.
  `potspansorstudie00byea_0` / `potsandpansorstudie001102mbp` /
  `in.ernet.dli.2015.151425` / `potspansorstudie0000arth` /
  `potspansorstudie00byearich` (Bye, 1921) — the counted Bye *Pots and Pans*.
  `paintingpopularl00gull_0` (1873) / `paintingpopularl00gull_1` (1876) —
  later editions of the counted Gullick & Timbs *Painting Popularly
  Explained* (1859). `youngartistsassi00enfiuoft` (Enfield, 1822) — the
  counted Enfield *Young Artist's Assistant*. `originaltreatis0x*` variants
  (Merrifield, 1849) — the HELD *Original Treatises* (same work, several
  scans). `manualonflowerpa00muck` (Muckley, 1888) — same work as the counted
  Muckley flower manual (`manualonflowerpa00muck_0`, 1880).
- **Partial duplicate — only part of the volume is new:** `elementsofdrawin0000john_b9b3`
  (Ruskin, *The Elements of Drawing & the Elements of Perspective*, 1912
  edition). The *Elements of Drawing* portion is COUNTED
  (`teach/drawing/elements-of-drawing-ruskin.md`, source
  `elementsdrawing00ruskgoog`, 1857); only the *Elements of Perspective*
  portion is uncounted. Not a new lesson as-is; a future reader could take
  the Perspective portion alone, with that scope stated up front.
- **No `_djvu.txt` (scan-only — visual read only):** `PracticalPerspective`
  — Andrews, *Practical Perspective. Andrews' School of Art.* (1880, CC
  public-domain mark). The metadata file list contains no `_djvu.txt` at all
  — the only failed check in this run (1 of 47). Do not assign as a
  fast-text read.
- **Already assigned in this sweep — do NOT re-list:** Whittock *British
  Drawing-Book* (`britishdrawingbo00whit`), Weisman
  (`treatiseonartist00weis`), Harper (`practicalhandboo00harp`), Holme
  (`flowerstilllifep0000holm`), G. Brown *New Treatise on Flower Painting*
  (`bim_eighteenth-century_a-new-treatise-on-flower_brown-g_1799`), *Series
  of Progressive Lessons … Flower Painting* (`seriesofprogress00unse_0`),
  Kettelle (`compositioninfin00kett`), Ropes (`linearperspectiv00rope`),
  Perkins (`elementsofdrawin00perk`).
- **Off-topic / not teaching books:** auction and exhibition catalogues
  (Sotheby's, Salmagundi, Worcester, Fifth Avenue — the bulk of the
  watercolour/pastel hits); JSTOR journal articles (S5 precedent — articles,
  not books); novels and memoirs (Guedalla *Still Life* 1923; Thorpe *The
  Still Life of the Middle Temple* 1892); house/sign painting
  (`paintersmanualco00prac`, 1868 — trade painting, not fine-art teaching);
  technical/mechanical/geometrical drawing (Worthen *Appleton's cyclopaedia*
  1869, Minifie, Winter, Aborn, Pike, French, Leeds, Rouillion, Sopwith
  isometrical, Nicholson carpentry — engineering drawing, not art teaching);
  art history and criticism (Eastlake *Materials for a History of Oil
  Painting* 1847/1869; Greenshields *Landscape painting and modern Dutch
  artists* 1906; Finberg *Development of British landscape painting*
  1918; Martin *Miniature Painting and Painters of Persia, India and
  Turkey* 1912; Samson *Elements of art criticism* 1867); medical and
  industrial charcoal (Mint reports, Lambert bone products); shipbuilding
  (Sutherland *The ship-builder's assistant* 1784); literary "charcoal
  sketches" and "pen and ink sketches" (Neal 1838, Macrae 1870, Phillips
  1847, Dix 1846 — sketches in words, not drawing instruction); Brander
  Matthews *Pen and Ink* (1888/1902 — literary papers); electrical
  illumination (Bell 1902, Cravath/Lansingh 1907, Bloch 1912 — electric
  lighting, not manuscript illumination). Chevreul colour theory (*Laws of
  Contrast of Colour*, *Principles of Harmony and Contrast of Colours*) —
  colour theory, not drawing instruction; noted, not ranked (S5 precedent).
- **Watercolour query came back almost entirely catalogues:** the
  year-filtered watercolour title query (48 hits) is dominated by auction
  catalogues, exhibition records and plate albums (Garrett fishes, Cowan
  orchids, Passmore album); the genuine watercolour-teaching books were
  already taken in slices 1–2 (Herrick, Nicholson, Bowles, Barnard, Penley,
  Littlejohns). No new watercolour-teaching book found in this run.
- **Still life is exhausted on archive.org:** the still-life title query (34
  hits, all rows) returns only Bye (counted, 5 scans), Muckley fruit &
  still-life (held, same author), Koller 1925 (held), Holme (assigned),
  Thorpe (memoir), Guedalla (novel) and JSTOR articles. No new still-life
  teaching book exists in this angle.
- **Portrait painting is exhausted:** p.2 of the portrait query returned 0
  rows (numFound 45 < 50 — a single page, already covered by S5 p.1).
- **In-copyright modern books — NOT candidates:** post-1929 titles
  encountered in passing (none new in this run beyond those already known:
  Loomis/Hogarth/Hampton/Hultgren, Thorndike 1936/1938, Peraro 1931).

## Bottom line

**10 new verified-READABLE PD books ready to assign (S6-1–S6-10) + 5 verified
reserves**, opening FOUR new topics for the track — marine painting (S6-10 +
R5 sibling), photograph painting/retouching (S6-3), illumination (S6-5) and
miniature painting on ivory (S6-7) — plus the strongest perspective batch yet
(S6-2 Dubreuil 488,352 B, S6-4 Hayter 368,723 B, S6-6 Malton 283,889 B, S6-9
Dennis 192,059 B) and the earliest broad manual in the track (S6-1 Salmon
1675, 767,305 B, the largest text layer this run). Eleven same-author holds
are flagged for the coordinator/owner (Muckley ×2, Fielding 1839, Templeton
oil guide, Burnet landscape, Barnard theory, Harrison landscape, Hamerton
imagination, Whittock miniature manual, Weigall first principles, Cross light
and shade) plus the carried-over holds and the Dow partial-completion lead.
One live collision was caught before listing (Collins — already counted via
Scribd). 46 of 47 metadata checks confirmed a `_djvu.txt`; one failed
(Andrews *Practical Perspective* — no text layer). Nothing was padded.
