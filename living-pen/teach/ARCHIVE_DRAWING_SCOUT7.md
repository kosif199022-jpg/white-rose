# Archive.org Drawing Scout Report — Scout-7 (Wave 10)

**Scout date:** 2026-12-03. **Source:** archive.org only (metadata API + direct
`_djvu.txt` downloads, browser User-Agent, 45 s gaps).
No Scribd, no lesson files written, no GitHub touched.
**Job:** DISCOVERY ONLY — next 10 books for the next reader batch + 5 reserves.

## Method & cross-checks

- Read first: `PROGRESS.md`, `ARCHIVE_DRAWING.md` (numbered entries #1–#108 +
  HELD lists), `ARCHIVE_DRAWING_SCOUT5.md`, `ARCHIVE_DRAWING_SCOUT6.md`
  (S6-1–S6-10 + R1–R5 + verified extras + held list + seen-but-not-verified
  list), `DRAWING100_CANON.md`, and the lesson filenames in `teach/archive/`
  (136 `.md` files) and `teach/drawing/` (160 `.md` files).
- This run worked from the Scout-6 verified-extras pool and its
  seen-but-not-verified list (no new advancedsearch queries — the S6 pool was
  large enough for a full batch). 36 metadata checks in this run (20 + 16),
  all 36 confirmed a `_djvu.txt`.
- **Every candidate below was downloaded in full** (`curl -L`, browser
  User-Agent, 45 s gaps, 16 files / 3,786,664 bytes including the Pocock
  check-download) and verified: exact byte size
  matches the metadata size, `wc -l` line count, SHA-256 (first 16 chars in
  the tables), and a skim of the head + mid-text samples confirming
  instructional content (rules, methods, exercises, chapters — not a gallery
  or catalogue). No HTTP 500s, no retries needed.
- Collision check: every candidate was checked by identifier grep AND by
  author/title against the lesson files, `PROGRESS.md`, `ARCHIVE_DRAWING.md`,
  `DRAWING100_CANON.md`, `ARCHIVE_DRAWING_SCOUT5.md` and
  `ARCHIVE_DRAWING_SCOUT6.md` before listing. Disambiguations resolved this
  run (all NOT collisions):
  - Bradley (illumination) = John W. Bradley ≠ Thomas Bradley, *Practical
    Geometry* (counted #15).
  - Smith (teacher's manual) = Walter Smith ≠ Francis Hopkinson Smith,
    *Outdoor Sketching* (BLOCKED, different book/author).
  - Richmond (landscape) = Leonard Richmond ≠ Tom Richmond, *MAD Art of
    Caricature* (Scribd, 2011).
  - Taylor = Brook Taylor; the lesson-file hits are only mentions of his
    theory inside the Malton / Poore / Mérimée lessons — no Taylor-authored
    lesson exists.
  - Pratt = Robert Pratt; the one lesson-file hit is "Pratt Institute" in
    the Guptill lesson.
  - Nichols = George Ward Nichols; the `ARCHIVE_DRAWING.md` / lesson hits
    are Francis **Nicholson** (substring match), a different person.
  - Clark = John Heaviside Clark ≠ Charles Clarke (Oram's editor).
  - Thomas = William Cave Thomas ≠ Thomas Hatton / Thomas Bradley (counted).
  - Sargent = Elisa A. Sargent ≠ John Singer Sargent (name mention only).
  - Russell = John Russell (1773 crayons) ≠ the film *Archiveology*
    (Russell) in PROGRESS.md.
  - Day was NOT used: the miniature Day is Charles William Day ≠ Henry Day
    of the counted *Art Recreations* (1873) — kept out of this batch anyway.
  - Payne was NOT used: the Scribd "Payne" is Edgar A. Payne, *Composition
    of Outdoor Painting* (1941) ≠ John Payne (miniature on ivory, 1829).
  - Mansion = a word ("mansion") in a PROGRESS.md note, not a lesson.
- Status of the previous batch (per task handoff): Scout-6's S6-1–S6-10 +
  R1–R5 have all landed as lessons or QA items.

## Ranked candidates S7-1–S7-10 (all PD + `_djvu.txt` downloaded & verified)

| # | Identifier | Title | Author | Year | `_djvu.txt` lines / bytes | SHA-256 (first 16) | Rights basis | Notes (why it fits, caveats) |
|---|---|---|---|---|---|---|---|---|
| S7-1 | `muralormonumenta00thom` | Mural, or monumental decoration: its aims and methods, comprising fresco, water-glass, encaustic, mosaic, oil painting | W. Cave Thomas | 1869 | 30,896 / 576,766 | `ff8334edeadda95c` | PD by date (1869) | **Largest text layer in this run; a NEW topic — mural/monumental decoration.** Fresco, water-glass, encaustic, mosaic and oil painting as wall decoration: aims + methods + appendix. |
| S7-2 | `teachersmanualf00smitgoog` | Teacher's Manual for Freehand Drawing in Intermediate Schools | Walter Smith | 1879 | 10,333 / 352,995 | `828225ca1e982b9e` | PD — `NOT_IN_COPYRIGHT` | **Schools — freehand drawing taught as a course.** Chaptered manual with review questions per chapter ("they refer to the principal points which have been explained in the chapter"). |
| S7-3 | `manualofillumina00brad_1` | A manual of illumination on paper and vellum | John W. Bradley | 1870 | 15,535 / 338,210 | `bd0da7b1e74ab6e2` | PD by date (1870) | **Illumination — the full manual.** Winsor & Newton hand-book; contents + chapters incl. gilding, vermilion initials, missal work. Pairs with S6-5 Tymms. |
| S7-4 | `gri_33125011161045` | Letters upon the art of miniature painting | Léon Larue Mansion | 1822 | 6,175 / 231,761 | `f70fd187fd715891` | PD — `NOT_IN_COPYRIGHT` | **Miniature painting taught as letters** (Paris, 1821, to "charming Ellen"). English text confirmed (`colour` 200 hits, `couleur` 0). Getty scan. |
| S7-5 | `cu31924031224334` | Pottery; how it is made, its shape and decoration; practical instructions for painting on porcelain and pottery | George Ward Nichols | 1878 | 5,727 / 225,631 | `a793a03769e17f46` | PD by date (1878) | **A NEW topic — painting on porcelain/pottery.** Colouring matter (cobalt blues, copper greens, iron reds), fluxes, firing; Cornell scan. Partly descriptive (how pottery is made) — the painting instruction is the lesson core. |
| S7-6 | `bim_eighteenth-century_the-art-of-painting-in-m_boutet-claude_1739` | The art of painting in miniature: teaching the speedy and perfect acquisition of that art without a master | Claude Boutet | 1739 | 11,128 / 218,985 | `af9729cb465ece7d` | PD by date (1739) | **Earliest miniature manual in the track.** English edition confirmed (`colour` 247, `couleur` 0; dedication to the polite arts in Great Britain). Archaic spelling/long-s OCR — visual read alongside, as with S6-1 Salmon. |
| S7-7 | `b30542595` | Perspective, or, the art of drawing the representation of all objects upon a plane | William Emerson | 1768 | 7,907 / 206,918 | `a4acc4600c94d715` | PD by date (1768) | **Perspective classic — optics-first.** Preface: "The Art of Perspective is properly a branch of Opticks". |
| S7-8 | `drbrooktaylorsp00taylgoog` | Dr. Brook Taylor's Principles of Linear Perspective, or, The art of delineating all kinds of objects in a true manner | Brook Taylor | 1835 (ed. of 1715/1719 work) | 5,434 / 187,554 | `48909810dbdeaca4` | PD — `NOT_IN_COPYRIGHT` | **The foundational linear-perspective text** (definitions XVIII–XIX on distance of picture / directing plane verified in-text). 1835 edition of the 1715/1719 work. |
| S7-9 | `amateursassistan00clar` | The amateur's assistant, or, A series of instructions in sketching from nature, the application of perspective, tinting of sketches, drawing in water-colours, &c. | John Heaviside Clark | 1826 | 5,076 / 166,867 | `5808042ea676335e` | PD by date (1826) | **Sketching from nature + perspective + tinting + water-colours in one amateur manual.** Caveat: OCR is rough in places (plate pages garble); contents list verified in-text ("THE APPLICATION OF PERSPECTIVE, TINTING OF SKETCHES, DRAWING IN WATER-COLOURS") — visual read alongside. |
| S7-10 | `bwb_KS-813-984` | The Art of Landscape Painting | Leonard Richmond | 1927 | 4,332 / 146,344 | `a278eca1bbb0ed09` | PD by date (1927 — last pre-1929 year) | **Landscape manual, modern (1927).** Chapter VI "Outdoor Sketching" verified in-text; lightest-outfit advice, mountain districts. |

## Reserves R1–R5 (also downloaded & verified PD + `_djvu.txt`)

| # | Identifier | Title | Author | Year | `_djvu.txt` lines / bytes | SHA-256 (first 16) | Rights | Note |
|---|---|---|---|---|---|---|---|---|
| R1 | `guidetoartofillu00auds_0` | Guide to the art of illuminating and missal painting | W. Audsley & G. A. Audsley | 1867 | 5,206 / 167,809 | `671f57cde1cdd02d` | PD by date (1867) | Illumination — scroll-work, shading, composition; pairs with S7-3 Bradley. Mid-text sample readable and instructional. |
| R2 | `treatiseoftheory00four` | A treatise of the theory and practice of perspective | Daniel Fournier | 1761 | 3,428 / 152,798 | `201c9f6f50cfd675` | PD by date (1761) | Perspective — worked constructions, vanishing points ("Draw CA perpendicular to AB… which will be the vanishing point sought"). Proposition/diagram-heavy; thin on prose keywords (14 hits) but the constructions ARE the instruction. Co-authors listed incl. Brook Taylor as a source. |
| R3 | `manualofsuggesti00sargrich` | Manual of suggestions in form, drawing, and color for the public schools of New York | Elisa A. Sargent | c1898 | 4,176 / 151,914 | `ea3cba6e17d6caf6` | PD — `NOT_IN_COPYRIGHT` | Schools — form/drawing/colour; vanishing + measuring points, pictorial drawing ("REPRESENTATION OR PICTORIAL DRAWING"). Pairs with S7-2 Smith. |
| R4 | `bim_eighteenth-century_elements-of-painting-wit_russell-john_1773` | Elements of painting with crayons | John Russell | 1773 | 7,488 / 139,456 | `201570b353de4153` | PD by date (1773) | **Crayons/pastel — a NEW medium for the track.** Sections incl. "Of rolling the Crayons"; "lead them to the Study of Painting with Crayons". 18th-century long-s OCR. |
| R5 | `PerspectiveIncluding` | Perspective: including the projection of shadows and reflections, specially prepared for art students | Robert Pratt | 1901 | 27,729 / 127,912 | `e1d6a3477f6334e1` | PD — CC public-domain mark | Perspective — shadows & reflections for art students. Contents verified: 40+ plates (vanishing points, circles, square pier, pyramid, cylinder/cone, writing-desk…). Caveat: line count is inflated by fragmented OCR (many 1-character lines; only 127,912 B) — a plate-driven book; visual read carries the lesson. |

## Held for owner call (same author as an already-counted lesson — different book)

New this run (metadata-checked; two downloaded):

| Identifier | Title | Author | Year | Counted lesson of the same author |
|---|---|---|---|---|
| `secretofpictoria00mors` | The secret of pictorial art, or, Self-instructor in painting on glass, china, satin, paper, oil photo-miniature, &c. | D. D. Morse | 1879 | Morse, *Morse's Manual* (`teach/archive/morse-manual-of-art.md`, counted). Same author, different book — held. (Metadata-checked: 158,538 B `_djvu.txt`.) |
| `perspectivepract00dubr` | Perspective practical, or, A plain and easie method of true and lively representing all things to the eye | Jean Dubreuil | 1698 | Dubreuil, *The practice of perspective* (S6-2, just landed). Same author, different (earlier) work — held. (Metadata-checked: 457,278 B `_djvu.txt` — the largest perspective text layer seen; do NOT re-list without an owner call.) |

Still held from earlier rounds (not re-listed as new): Weigall (any);
Koller 1925 ICS reissue; Merrifield *Original Treatises*; Cross *Light and
Shade*; Fowler *Portrait and Figure Painting*; Pennell *Etchers and Etching*;
Fielding *The Art of Engraving*; Howard *Science of Drawing* Part I (Trees);
Burnet portrait/landscape extras; Muckley (any); Fielding oil/water 1839;
Templeton oil 1870; Burnet landscape oil 1849; Barnard 1871; Harrison 1909
(Birge); Hamerton imagination 1896; Whittock miniature manual 1844; Weigall
manual 1853.
Dow *Composition* lead (unchanged): the Cornell scan `cu31924058780218`
(155,174 B, full text) may complete the PARTIAL Dow lesson (chs X–XIII,
pp. 69–99) — completion source, NOT a new lesson.

## Checked and excluded (with reason — no padding)

- **NOT a drawing book at all (downloaded + skimmed — nature now confirmed):**
  `bwb_KU-190-994` — Pocock, *Pen and Ink* (1925, 394,744 B, 9,480 lines).
  The title page reads: "**PEN AND INK — Twelve Practical Talks on the Art
  of Writing English Prose**, by Guy N. Pocock, J. M. Dent & Sons, 1925."
  It is a book about writing prose, not pen-and-ink drawing. **Do NOT
  assign as a drawing lesson.** (This settles the S6 "genre unconfirmed"
  flag: it is a teaching manual, but for prose-writing, not drawing.)
- **Foreign-language items (carried from S6, not verified this run):**
  Jozan *Du pastel* (1847, French), Poleró *Tratado de la pintura en
  general* (1886, Spanish), Jany *Le pastel* (1910, French), Boogert
  *Traité des couleurs* (1692, French) — French/Spanish-capable reader only.
- **Duplicates of counted lessons (same work, second scan):** none new this
  run — the S6 pool had already been de-duplicated.

## Further verified extras (metadata-checked this run, `_djvu.txt` confirmed, not downloaded — for a future scout)

- **Perspective / geometry:** `architecturalper00ferg` — Ferguson,
  *Architectural perspective* (1903, 54,477 B); `cihm_09604` — McGuirl,
  *Perspective and geometrical drawing* (1887, 130,742 B); `cihm_97846` —
  Shaw Correspondence School, *Perspective* (1910, 12,429 B — very thin
  microform); `elementary-perspective-drawing-part-iii` — Cartlidge &
  Hirst, *Elementary Perspective Drawing — Part III* (1892, 41,893 B;
  nonstandard text filename).
- **Miniature:** `artminiaturepai00daygoog` — C. W. Day, *The art of
  miniature painting* (1852, 63,076 B; author is Charles William Day, NOT
  Henry Day of the counted *Art Recreations* — clear, but not ranked this
  run); `b3192041x` — John Payne, *The art of painting in miniature on
  ivory* (1829, 67,387 B; author is John Payne, NOT Edgar A. Payne of the
  Scribd composition lesson — clear, but not ranked this run);
  `frick-31072002474643` — Harvey, *Modern miniature painting* (1894,
  22,681 B; nonstandard text filename `31072002474643_djvu.txt`; genre
  unconfirmed — manual or catalogue).
- **Illuminating:** `elementaryinstru00lauriala` — Laurent de Lara,
  *Elementary instruction in The art of illuminating and missal painting on
  vellum* (1856, 81,285 B); `emblematicillumi00redg` — Redgrave,
  *Emblematic illumination* (1862, 82,063 B); `gri_33125001402557` — Lucien,
  *Hints on illuminating* (1870, 73,982 B).
- **Landscape / general:** `artistspointofvi00mill` — Milleson, *The
  artist's point of view* (1912, 171,692 B — letters on landscape painting;
  epistolary, borderline teaching, not ranked); `seriesofprogress00coxd` —
  Cox, *A series of progressive lessons … landscape painting in water
  colours* (1816, 28,310 B — thin, plate book); `gri_33125011899925` —
  Alston, *Hints to young practitioners, in the study of landscape
  painting* (1820, 45,712 B — thin); `isbn_9781297562525` — Gregg,
  *Rendering in pen and ink; Instruction Paper* (1906, 27,924 B — thin,
  short instruction paper); `instructionsform00harr` — Henry Harrison,
  *Instructions for the mixture of water-colours* (1830, 76,901 B; author
  is Henry Harrison, NOT Birge Harrison — clear, but not ranked this run).
- **Schools:** `teachersguideco00sticgoog` — Stickney, *Teacher's Guide:
  Companion to Bartholomew's Primary School Drawing Cards* (1870, 115,439
  B); `elementarydrawin0000hfos` — Newey, *Elementary Drawing* (1894,
  86,805 B).
- **Craft / oil:** `artofenamellingu00fish` — Alexander Fisher, *The art of
  enamelling upon metal* (1906, 89,498 B; author is Alexander Fisher, NOT
  Ann D. Fisher of the counted *Draw Begin* — clear, but not ranked this
  run); `ibbetson-1828-an-accidence-or-gamut-of-painting-in-oil` —
  Ibbetson, *An Accidence, or Gamut, of Painting in Oil* (1828, 64,845 B;
  nonstandard text filename); `ladiesmanualofar00phil` — *Ladies' manual
  of art, or, Profit and pastime* (1887, 612,093 B — self-teacher in
  decorative art; author unrecorded in metadata; the largest unverified
  text layer left in the pool).

## Bottom line

**15 new verified-READABLE PD books ready to assign (S7-1–S7-10 + R1–R5)**,
every one downloaded in full and skimmed (16 downloads incl. the Pocock
check, 3,786,664 bytes total, 45 s gaps,
no errors, all sizes matching metadata exactly). New topics opened: mural /
monumental decoration (S7-1), school freehand-drawing courses (S7-2, R3),
painting on porcelain/pottery (S7-5), crayons (R4) — plus the earliest
miniature manual in the track (S7-6 Boutet 1739), the foundational
linear-perspective text (S7-8 Taylor), and the last pre-1929 landscape manual
(S7-10 Richmond 1927). Two new same-author holds (Morse *Secret of pictorial
art*, Dubreuil *Perspective practical* 1698). One genre question settled by
download: Pocock *Pen and Ink* (1925) is a prose-writing book, NOT a drawing
manual — excluded, not listed.
