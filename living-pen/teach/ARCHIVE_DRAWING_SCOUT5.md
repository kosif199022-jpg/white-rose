# Archive.org Drawing Scout Report — Scout-5 (Wave 10)

**Scout date:** 2026-12-03. **Source:** archive.org only (advancedsearch API + metadata API).
No Scribd, no lesson files written, no GitHub touched.
**Job:** DISCOVERY ONLY — next 10 books for the next reader batch.

## Method & cross-checks

- Read first: `PROGRESS.md` (counted lessons, blocked list, partial list — incl. the
  AUDIT_VERIFY1 partial-Dow note and the W10-90/W10-96 counted anatomy lessons),
  `ARCHIVE_DRAWING.md` (slice 1 top-30 + scout-2/3/4 assignment §279/§281),
  `ARCHIVE_DRAWING_SCOUT2.md`, `ARCHIVE_DRAWING_SCOUT3.md`,
  `ARCHIVE_DRAWING_SCOUT4.md` (S4-1–S4-10 + R1–R5 + verified extras),
  `DRAWING100_CANON.md`, `DRAWING_THOUSANDS.md`, and the lesson filenames in
  `teach/archive/` (83 `.md` files) and `teach/drawing/` (155 `.md` files) —
  checked together, per the §330 lesson (archive.org lessons live in `teach/archive/`).
- Collision list: 1,111 identifiers extracted from all of the above files
  (backticked identifiers + lesson-file stems); every candidate below was checked
  against it (identifier grep) AND by author/title against the lesson files
  before listing. Author-level check was done separately (see Held section).
- Advancedsearch queries run (all `mediatype:texts`, year-filtered `[* TO 1928]`
  unless noted):
  1. `title:(figure drawing)` — numFound 41, 50 rows examined.
  2. `title:(anatomy) AND title:(art OR artist OR drawing)` — numFound 146, 50 rows.
  3. `title:(portrait) AND title:(drawing OR painting)` — numFound 59, 50 rows.
  4. `title:(flower OR botanical) AND title:(drawing OR painting)` — numFound 40, 50 rows.
  5. `title:(composition) AND title:(painting OR drawing OR art)` — numFound 150, 50 rows.
  6. `title:(engraving)` — numFound 777, 50 rows.
  7. `title:(drawing) AND title:(school OR schools OR beginner OR elementary)` — numFound 332, 50 rows.
  8. `title:(animal drawing)` p.2 — numFound 8, 0 new rows (exhausted).
- Verification: every candidate below was checked via the metadata API
  (`archive.org/metadata/<id>`) — `_djvu.txt` present with exact byte size, date,
  and `possible-copyright-status` / licence recorded. **48 metadata checks in this
  run, all 48 confirmed a `_djvu.txt`; nothing was padded.**
- No 429 rate-limit was hit in this run (8 search calls + 48 metadata calls, 2–3 s gaps).
- Status of the previous batch: Scout-4's S4-1–S4-10 + R1–R5 are ALL assigned
  (W10-256–W10-266, W10-287–W10-289, ARCHIVE_DRAWING.md §281) and Scout-3's
  extras are all assigned (W10-220–W10-230) — none of them is re-listed here.
  The only Scout-4 verified extras still unassigned were Saward, Weisman, Harper,
  Holme and Merrifield *Original Treatises*; of those, Saward is promoted to R5
  below, Merrifield goes to Held (same author as a counted lesson), and Weisman /
  Harper / Holme are re-verified and carried as extras for a future scout.

## Ranked candidates S5-1–S5-10 (all PD + `_djvu.txt` verified)

| # | Identifier | Title | Author | Year | `_djvu.txt` bytes (verified) | Rights basis | Notes (why it fits, caveats) |
|---|---|---|---|---|---|---|---|
| S5-1 | `handbookofanatom00thom` | A Handbook of Anatomy for Art Students | Arthur Thomson | 1915 | 914,618 | PD by date (1915, pre-1929); rights field blank in metadata | **Anatomy for art students — largest anatomy text layer in this batch.** The classic art-student anatomy handbook. Duplicate 1899 2nd-ed. scan `india.history.resource.94425` NOT used. NOTE: Arthur Thomson is a different person from Ralph Thompson, co-author of the counted Fripp & Thompson anatomy lesson (W10-90). |
| S5-2 | `graphicartstreat00hame_0` | The Graphic Arts: a treatise on the varieties of drawing, painting, and engraving in comparison with each other and with nature | Philip Gilbert Hamerton | 1882 | 1,258,964 | PD by date (1882, pre-1929); rights field blank in metadata | **Drawing vs painting vs engraving, compared — second-largest text layer in this batch.** Cross-medium treatise; fills the graphic-arts gap. Duplicate scan `graphicarts00unkngoog` (1883) NOT used. |
| S5-3 | `gri_33125008682177` | A Treatise on Wood Engraving, Historical and Practical | William Andrew Chatto (illus. John Jackson) | 1839 | 1,671,262 | PD — `NOT_IN_COPYRIGHT` | **Wood engraving — a NEW topic for the track, and the largest text layer in this batch.** Historical + practical. Getty scan. |
| S5-4 | `lecturesonpainti0000brha_l3d5` | Lectures on Painting and Design: Origin of the art — Anatomy the basis of drawing — The skeleton — The muscles of man and quadruped — Standard figure — Composition — Colour — Ancients and moderns — Invention | B. R. Haydon | 1844 | 529,492 | PD by date (1844, pre-1929); rights field blank in metadata | **Anatomy as the basis of drawing + composition + colour in one lecture course.** Skeleton and muscles of man and quadruped; standard figure. |
| S5-5 | `anatomyinitsrela00mccl_0` | Anatomy in Its Relation to Art: an exposition of the bones & muscles of the human body with especial reference to their influence upon its actions & external form | George McClellan | 1900 | 493,478 | PD by date (1900, pre-1929); rights field blank in metadata | **Anatomy for artists — bones & muscles, action and external form.** Complements Thomson (S5-1) with an American medical-art voice. |
| S5-6 | `essentialsofcomp00vanp` | The Essentials of Composition as Applied to Art | John Vredenburgh Van Pelt | 1913 | 456,352 | PD by date (1913, pre-1929); rights field blank in metadata | **Composition — first dedicated composition manual in the track.** A new topic: no composition-only teaching book had been ranked before this round. Duplicate DLI copy `dli.ernet.214441` NOT used. |
| S5-7 | `cihm_39524` | The National Drawing Master: on a new principle greatly facilitating self-instruction in landscape and figure drawing, with several hundred illustrations | W. A. Nicholls | 1850 | 464,982 | PD by date (1850, pre-1929); rights field blank in metadata | **Self-instruction drawing master — landscape + figure.** Microform (CIHM) scan; text layer substantial. |
| S5-8 | `cu31924020489047` | Pictorial Composition and the Critical Judgment of Pictures: a handbook for students and lovers of art | Henry Rankin Poore | 1903 | 314,315 | PD by date (1903, pre-1929); rights field blank in metadata | **Pictorial composition + critical judgment of pictures.** Second composition title in this batch; pairs with Van Pelt (S5-6). Duplicate scan `pictorialcompos00poorgoog` NOT used. |
| S5-9 | `drawingforprinte00knau` | Drawing for Printers: a practical treatise on the art of designing and illustrating in connection with typography | Ernest Knaufft | 1899 | 306,095 | PD by date (1899, pre-1929); rights field blank in metadata | **Drawing for print — designing and illustrating + typography.** Adjacent to the counted Pennell *Modern Illustration* but a different, practical manual. |
| S5-10 | `gri_artistsassis00oste` | The Artist's Assistant, or, School of Science: forming a practical introduction to the polite arts, in painting, drawing, designing, perspective, engraving, colouring, &c. | — (anonymous) | 1803 | 678,390 | PD — `NOT_IN_COPYRIGHT` | **General foundations — painting, drawing, designing, perspective, engraving in one early manual.** Getty scan. Same broad-manual class as the counted Enfield (S3-4). |

## Reserves R1–R5 (also verified PD + `_djvu.txt`; held for the next batch)

| # | Identifier | Title | Author | Year | `_djvu.txt` bytes | Rights | Note |
|---|---|---|---|---|---|---|---|
| R1 | `comparativeanato00hawk` | Comparative Anatomy as Applied to the Purposes of the Artist | B. Waterhouse Hawkins & George Wallis | 1883 | 111,742 | PD by date (1883); rights field blank | Comparative (animal + human) anatomy for the artist — the animal-anatomy angle the track still lacks beyond Weigall/Noble/Tayler. |
| R2 | `bim_eighteenth-century_works-english-the-wo_camper-petrus-professo_1794` | The Works of the Late Professor Camper, on the Connexion Between the Science of Anatomy and the Arts of Drawing, Painting, Statuary, &c. | Petrus Camper | 1794 | 337,335 | PD by date (1794); rights field blank | 18th-century collected works — anatomy/drawing/painting/statuary. Reader should weight the drawing/anatomy sections (it is a works collection, not a single manual). |
| R3 | `hatton-1910-figure-drawing` | Figure Drawing | Richard G. Hatton | 1910 | 449,034 | PD by date (1910); rights field blank | Figure drawing (dedicated manual). CAVEATS: text file is named `Hatton_1910_Figure_Drawing_djvu.txt` (spaces/caps), NOT `<id>_djvu.txt` — same class as the scout-3 DLI items; and the name needs care — Richard G. Hatton is a DIFFERENT person from the counted Thomas Hatton (sketching, 1853), same surname only (same pattern as scout-4's Delamotte note). Also note the scout-A queue listed a "Hatton 1895" figure-drawing candidate that was never assigned or counted; the coordinator should confirm this 1910 scan is that same work in a later edition before assigning. |
| R4 | `artofbotanicaldr00burb` | The Art of Botanical Drawing | F. W. Burbidge | 1873 | 126,382 | PD by date (1873); rights field blank | Botanical drawing — a NEW topic for the track (flowers are covered by Muckley/Campana, botanical drawing proper is not). |
| R5 | `decorativepainti00sawa` | Decorative Painting: a practical handbook of painting & etching upon various objects & materials | Blanche C. Saward | 1910 | 379,368 | PD by date (1910); rights field blank | Scout-4 verified extra, re-verified this run (same size). Decorative painting + etching on objects/materials; reader should weight the painting/etching instruction over the decorative-craft sections. |

## Held for owner call (same author as an already-counted lesson — different book)

| Identifier | Title | Author | Year | `_djvu.txt` bytes | Counted lesson of the same author |
|---|---|---|---|---|---|
| `artfiguredrawin00weiggoog` | The Art of Figure Drawing | Charles Harvey Weigall | 1852 | 78,919 | Weigall, *A Guide to Animal Drawing* (slice-1 #12, counted). Same author, different book — held, same pattern as Cross/Fowler/Pennell. Duplicate community scan `the-art-of-figure-drawing-by-charles-h.-weigall` is the same work, also not listed. |
| `still-life-and-figure-drawing-by-international-correspondence-schools-edmund-leonard-koller` | Still Life and Figure Drawing | E. L. Koller (International Correspondence Schools) | 1925 | 1,011,104 | Koller, *Still Life and Figure Drawing* (S4-3, W10-258, counted). Same author AND very likely the same ICS course text reissued (S4-3 scan is 1916, 565,714 B; this 1925 community upload is 1,011,104 B). Held on both grounds — do not assign without a coordinator comparison of the two scans. CAVEAT: text file is named `Still-Life and Figure Drawing by International Correspondence Schools, Edmund Leonard Koller_djvu.txt`, NOT `<id>_djvu.txt`. |
| `originaltreatis00merrgoog` | Original Treatises, dating from the XIIth to the XVIIIth centuries, on the arts of painting: in oil, miniature, mosaic, and on glass | Mary P. Merrifield | 1849 | 1,432,041 | Merrifield, *Practical Directions for Portrait Painting in Water Colours* (counted #48). Same author, different book — held. (Scout-4 listed it as a reserve-grade extra without the author flag; the flag is applied here.) Largest text layer seen this run, but it is translations of historical treatises — art history as much as teaching. |

Still held from earlier rounds (not re-listed as new): Cross *Light and Shade*
(same author as counted Cross freehand lesson); Fowler *Portrait and Figure
Painting* (S3-10, same author as counted Fowler charcoal lesson); Pennell
*Etchers and Etching* (S4-8, same author as counted Pennell *Modern Illustration*);
Fielding *The Art of Engraving* (same author as W10-224 Fielding); Howard *The
Science of Drawing, Part I: Trees* (same author as counted Howard Part III figure
lesson); Burnet portrait/landscape books (same author as counted Burnet
light-and-shade lesson).

## Further verified extras (metadata-checked this run, not ranked — for a future scout)

- **Whittock drawing-books (siblings — promote one next round, not both):**
  `cu31924082413448` — *The Oxford Drawing Book* (1852, 229,426 B, PD by date);
  `britishdrawingbo00whit` — *The British Drawing-Book* (1845, 203,552 B, PD by
  date). Progressive lessons in landscape/animals/human figure; same author, two
  different books.
- **Figure / general drawing:** `progressivedrawi00lond` — *The Progressive
  Drawing-Book* (anon., 1853, 109,641 B) — landscape, architecture, human figure,
  shipping, animals + a complete treatise on perspective, ~300 engravings.
- **Flowers / botanical (all PD by date, `_djvu.txt` verified):**
  `guidetoflowerpai00rose` — Rosenberg, *Guide to Flower Painting in Water
  Colours* (1867, 84,402 B); `flowerpaintingin00hulm` — Hulme, *Flower Painting
  in Water Colours* (1880, 87,796 B); `syme-6699` — Syme, *Practical Directions
  for Learning Flower-Drawing* (1810, 91,531 B, CC public-domain mark; text file
  named `Syme6699_djvu.txt`, NOT `<id>_djvu.txt`); `seriesofprogress00unse_0` —
  *A Series of Progressive Lessons… Flower Painting in Water Colours* (anon.,
  1824, 44,137 B; duplicate `b22014986` NOT used);
  `bim_eighteenth-century_a-new-treatise-on-flower_brown-g_1799` — G. Brown,
  *A New Treatise on Flower Painting* (1799, 59,735 B);
  `elementsofdrawin00perk` — Perkins, *Elements of Drawing and Flower Painting*
  (1834, 38,782 B — thin text layer, plate book).
- **Miniature:** `gri_33125001119433` — Templeton, *The Guide to Miniature
  Painting and Colouring Photographs, with a few words on portrait painting in
  water colours* (1856, 153,486 B, `NOT_IN_COPYRIGHT`).
- **Composition (more):** `compositioninfin00kett` — Kettelle, *Composition in
  Fine Art* (1900, 44,348 B — thin); `theartofcomposition` — Michel Jacobs,
  *The Art of Composition* (1926, 150,311 B; text file named `The Art of
  Composition_djvu.txt`, NOT `<id>_djvu.txt`; Michel Jacobs is a different person
  from the BLOCKED Ted Seth Jacobs, *Drawing with an Open Mind*, 1986);
  `gri_33125012262610` — Prout, *Hints on Light and Shadow, Composition, etc., as
  applicable to landscape painting* (1838, 50,607 B, `NOT_IN_COPYRIGHT`);
  `wmartinjohnsonsc00john` — W. Martin Johnson, *The W. Martin Johnson School of
  Art: elementary instruction in color, perspective, lights and shadows, pen
  drawing and composition* (1909, 98,057 B, LoC "unaware of any copyright
  restrictions").
- **Engraving / etching (more):** `engravingforillu00kirkrich` — Kirkbride,
  *Engraving for Illustration* (1903, 251,563 B, `NOT_IN_COPYRIGHT`);
  `etchingandmezzo00herkgoog` — Herkomer, *Etching and Mezzotint Engraving:
  Lectures Delivered at Oxford* (1892, 173,984 B, `NOT_IN_COPYRIGHT`);
  `grammarofpaintin00blan` — Blanc (trans. Doggett), *The Grammar of Painting
  and Engraving* (1889, 499,822 B).
- **School / elementary drawing:** `cu31924021897032` — Baker, *The Science and
  Art of Model and Object Drawing* (1883, 142,173 B, textbook for schools and
  self-instruction); `elementarydrawin00augs` — Augsburg, *Elementary Drawing
  Simplified* (1891, 143,538 B, form study for the lower grades);
  `linearperspectiv00rope` — Ropes, *Linear Perspective for the use of schools
  and students in drawing* (1868, 65,613 B).
- **Scout-4 extras, re-verified this run (still unassigned):**
  `treatiseonartist00weis` — Weisman, *A Complete Treatise on Artistic
  Retouching, Modeling, Etching, Art and Nature, Art and Photography, Character,
  Chiaroscuro, Composition, Style and Individuality* (1903, 273,521 B);
  `practicalhandboo00harp` — Harper, *A Practical Hand-book of Drawing for Modern
  Methods of Reproduction* (1894, 180,089 B);
  `flowerstilllifep0000holm` — Holme (ed.), *Flower and Still Life Painting*
  (1928, 91,346 B). Not re-checked this run (remain in the scout-4 extras pool):
  Ibbetson *An Accidence, or Gamut, of Painting in Oil* (1828, nonstandard text
  filename), *Hand-Book of the Elements of Painting in Oil* (1842, 34,913 B,
  thin), Jozan *Du pastel* (1847, French — French-capable reader only).
- **Very thin plate books (verified, but text layer too thin to rank — visual
  read would carry the lesson):** `gri_33125015923242` — Edwards, *The Young
  Artist's Guide to Flower Drawing* (1820, 9,653 B, `NOT_IN_COPYRIGHT`);
  `lessonsinflowerp00andr_0` — Andrews, *Lessons in Flower Painting* (1836,
  7,350 B); `b28760311_0001` — Sowerby, *A Botanical Drawing-Book* (1788,
  26,129 B; part 2 `b28760311_0002` is the same work's second part, NOT a second
  book); `canadiandr85west00obri` — *Canadian Drawing Course* (1885, 25,457 B).

## Checked and excluded (with reason — no padding)

- **Duplicates of counted lessons (same work, second scan — not counted twice):**
  `figure_construction` (Alon Bement, 1921, 109,690 B) — the counted Bement
  *Figure Construction* lesson (`teach/archive/bement-energetic-line.md`,
  source id `figureconstructi0000alon_r3j8`, 97,229 B; Dover reprint title "The
  Energetic Line"). `treatiseonportra00hayn` (Haynes, 1887, 174,203 B) — the
  counted Haynes *Treatise on Portrait Painting* (source id
  `treatiseonport00hayn`, 179,929 B). `a-guide-to-figure-drawing-by-george-edgar-hicks`
  (Hicks, 1853) — the counted Hicks *Guide to Figure Drawing*
  (`aguidetofigured00hickgoog`, ARCHIVE_DRAWING slice). `hintstoyoungpain00sull_0`
  (Sully, 1873) — duplicate scan of the counted Sully lesson
  (`hintstoyoungpain00sull`). `practicaldirect01merrgoog` (Merrifield, 1850) —
  duplicate scan of the counted Merrifield lesson (`practicaldirect00merrgoog`).
  `studiesofhumanfi00ellw` (Ellwood & Yerbury, 1918) — duplicate scan of the
  COUNTED Ellwood & Yerbury *Studies of the Human Figure* (W10-96, lesson
  `teach/drawing/studies-human-figure-ellwood-yerbury.md`; the `…ellwuoft` scan
  is the same work). `humananatomyfora00frip` (Fripp & Thompson, 1920) — the
  COUNTED Fripp & Thompson *Human Anatomy for Art Students* (W10-90, lesson
  `teach/drawing/human-anatomy-art-students-fripp-thompson.md`).
  `india.history.resource.99964` (Collier, *The Art of Portrait Painting*,
  1905) — the counted Collier portrait lesson (S3-7, DLI 1910 ed.), same work.
  `manualonflowerpa00muck` (Muckley, 1888) — same work/author as the counted
  Muckley flower manual (`manualonflowerpa00muck_0`, 1880).
- **PARTIAL lesson, not a new candidate — but a possible completion source:**
  `cu31924058780218` — Dow, *Composition* (1913, 155,174 B, `_djvu.txt`
  verified). The Dow lesson exists but is PARTIAL (AUDIT_VERIFY1: chapters
  X–XIII, pp. 69–99, unread; the copy used, `composition_202112`, has NO
  `_djvu.txt`). This Cornell scan HAS a full text layer and may complete the
  partial — flag to the coordinator as a completion source, NOT as a new lesson.
  Same work, Part I scan `compositionserie00dowa` (1905) likewise not new.
- **JSTOR items are journal articles, not books — excluded:** all `jstor-*`
  hits (Vanderpoel *Figure Drawing* series 1899–1900, Thompson *Art Anatomy*
  1897, Haywood *Portrait Painting in Oils* 1889, flower-painting notes
  1883–1890, etc.). Vanderpoel's *Human Figure* itself is already counted twice
  over (TOP-30 W7-01 + drawing-500 W10-87).
- **Off-topic / not teaching books:** medical and veterinary anatomy (Blankaart,
  Ewell, Hooper, Blaine, White farriery), surgical anatomy papers, farming
  (`scienceartoffarm00damo`), drama/music/grammar composition (Freytag,
  Quackenbos, Reed, Lange), house-painting, jewellery, map/geography, sheet
  music, exhibition and auction catalogues, novels and plays that merely mention
  portraits, the 1743 Edwards natural history (bird plates, not instruction),
  technical/geometrical drawing (Winter, Warren, Binns, Schraidt — engineering
  drawing, not art teaching), and Sweeney-style military sketching. All excluded,
  not padded.
- **Colour theory, not drawing instruction — noted, not ranked:** Chevreul,
  *The Laws of Contrast of Colour* (1857/1861/1868 eds.) and *The Principles of
  Harmony and Contrast of Colours* (1860/1890 eds.) — colour theory with
  applications to the arts, but not a drawing-teaching book; a future colour-theory
  scout could take them up.
- **In-copyright modern books — NOT candidates:** the blocked Ted Seth Jacobs
  (1986, see Held note above), Loomis/Hogarth/Hampton/Hultgren and all other
  post-1929 titles encountered; the 1936 Pennell etching reprint noted in scout-4.
- **No new animal-drawing teaching book found** in this run beyond the
  already-assigned Tayler reserve and the counted Weigall/Noble lessons; animal
  drawing remains thin (Hawkins comparative anatomy, R1, is the nearest new
  coverage).
- **No dedicated pre-1929 "drawing hands" manual found** — hands are taught
  inside figure books (Vanderpoel, Bridgman, Bement, Hatton); the figure query
  returned no usable standalone title.

## Bottom line

**10 new verified-READABLE PD books ready to assign (S5-1–S5-10) + 5 verified
reserves**, opening three NEW topics for the track — composition (S5-6, S5-8),
wood engraving (S5-3) and graphic-arts comparison (S5-2) — plus the strongest
anatomy batch yet (S5-1 Thomson 914,618 B, S5-4 Haydon 529,492 B, S5-5 McClellan
493,478 B), a self-instruction drawing master (S5-7), drawing for printers
(S5-9) and a broad 1803 foundations manual (S5-10). Three same-author holds
(Weigall figure drawing, Koller 1925 reissue, Merrifield historical treatises)
and one partial-completion lead (Dow Composition, Cornell scan) are flagged for
the coordinator/owner instead of being silently counted. All 48 metadata checks
in this run confirmed a `_djvu.txt`; nothing was padded.
