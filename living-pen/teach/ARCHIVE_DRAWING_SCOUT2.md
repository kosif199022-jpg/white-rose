# Archive.org Drawing Scout Report — Scout W10-188 (Wave 10, worker 401/1,000)

**Scout date:** 2026-12-03. **Source:** archive.org only (advancedsearch API + metadata API
+ one direct `_djvu.txt` download). No Scribd, no lesson files written, no GitHub touched.

---

## Task 1 — ARCHIVE_DRAWING.md row #29: VERDICT: **BLOCKED (in-copyright)**

| Field | Fact |
|---|---|
| Identifier | `cartooning-caricature-and-animation-made-easy` |
| Exact title (metadata) | Cartooning, Caricature And Animation Made Easy |
| Author | **Chuck Thorndike** — NOT in archive.org metadata; established from the Dover/Perlego catalogue entry and library records (NSU Libraries: "Cartooning, caricature and animation made easy / Chuck Thorndike") |
| Year | **Dover compilation 2003 (library cat.) / 2004 (Dover)**. Source works: *The Secrets of Cartooning* **1936**, *The Art of Cartooning* **1937/1938** (Stripper's Guide bibliography of Thorndike; AbeBooks lists *The Art of Cartooning* 1937). All post-1929. |
| `_djvu.txt` | **EXISTS — 87,657 bytes** (`Cartooning, caricature, and animation made easy _djvu.txt`, format DjVuTXT). Text layer is fine. |
| Rights metadata | None — no `licenseurl`, no `possible-copyright-status`, no date/year in metadata. Collections: `opensource`, `community` (user upload, not a library PD scan). |
| Verdict | **BLOCKED — in-copyright.** The scan is of a Dover 2003/2004 reprint of 1936/1938 works; nothing in it is pre-1929, so no PD portion can be salvaged either. Do NOT assign for a lesson. |
| Correction to earlier notes | The "1897" seen in one catalogue line ("Thorndike Chuck 1897 Secrets of cartooning") is Thorndike's birth year, not the book's year. The books are 1936/1938. |

---

## Task 2 — Next batch: NEW verified-READABLE PD drawing-teaching books

**Queries run (advancedsearch, `mediatype:texts`, year-filtered `[* TO 1928]` unless noted):**
1. `title:(watercolour OR watercolor) AND year:[* TO 1928]` p.1 — numFound 54, 50 rows. Mostly catalogues/exhibitions; 1 teaching book (Tayler 1884).
2. `title:(sketching) AND year:[* TO 1928]` p.2 — numFound 258, 50 rows. Rich: Green, Littlejohns, Delamotte, Penley, Hassell, Nicholson/Fielding, Norton, Ivey, Rowbotham, Ellis (found via follow-up search), Sweeney (military — excluded).
3. `title:(charcoal OR pastel) AND year:[* TO 1928]` p.1 — numFound 304, 50 rows. Fowler, Karl Robert, Goupil, Sprinck, Guérin.
4. `title:("animal drawing" OR "drawing animals") AND year:[* TO 1928]` p.2 — numFound 4, 0 rows on p.2 (exhausted; p.1 already covered by scout B).
5. Follow-up web search for Littlejohns year + Ellis/Rowbotham discovery.

**Verification:** every candidate below was checked via the metadata API — `_djvu.txt`
present with size, pre-1929 date, not access-restricted. (Littlejohns' `_djvu.txt` was
also downloaded directly: HTTP 200, 55,414 bytes, 1,457 lines, real title-page text.)

**Cross-check:** none of these identifiers appears in either ranked top-30 list in
`ARCHIVE_DRAWING.md`, none has a lesson file in `teach/archive/` or `teach/drawing/`,
and none is in the 28 counted archive.org lessons in `PROGRESS.md`.

### Ranked new candidates (all READABLE — PD + `_djvu.txt` verified)

| # | Identifier | Title | Author | Year | `_djvu.txt` size | What it teaches |
|---|---|---|---|---|---|---|
| 1 | `watercolorpainti00herr` | Water color painting: description of materials with directions for their use in elementary practice; sketching from nature in water color | Henry Walker Herrick | 1882 | 230,276 B | **Fills the known watercolour gap** (scout B gap #1): watercolour materials + elementary practice + sketching from nature in watercolour. Getty scan. |
| 2 | `gri_33125011900046` | The practice of drawing and painting landscape from nature, in water colours | Francis Nicholson & T. H. Fielding | 1820 | 243,356 B | Landscape drawing/painting from nature in watercolour; elements of perspective applied to sketching; colouring processes to a finished picture. `NOT_IN_COPYRIGHT`, Getty scan. |
| 3 | `cu31924014454692` | Freehand perspective and sketching: principles and methods of expression in the pictorial representation of common objects, interiors, buildings and landscapes | Dora Miriam Norton | 1909 | 226,001 B | Freehand perspective + sketching combined — perspective for common objects, interiors, buildings, landscapes. Cornell scan. (Same book also as `freehandperspec00nortgoog` — duplicate, not used.) |
| 4 | `sketchingfromnat00elli` | Sketching from nature: a handbook for students and amateurs | Tristram James Ellis (illus. Henry Stacy Marks) | 1887 | 554,760 B | Sketching-from-nature handbook; 30 sketches; figures in landscape, tone/values. Largest text layer in this batch. BYU scan. |
| 5 | `hintsonsketching00gree` | Hints on sketching from nature | Nathaniel Everett Green | 1874 | 122,317 B | Sketching from nature, short practical hints. Getty scan. |
| 6 | `drawingsincharco00fowlrich` | Drawings in charcoal and crayon for the use of students and schools | Frank Fowler | c. 1885 | 90,300 B | **Charcoal + crayon drawing for students/schools — first charcoal manual in the track.** `NOT_IN_COPYRIGHT`. |
| 7 | `charcoaldrawingw00karl` | Charcoal drawing without a master: a complete practical treatise on landscape drawing in charcoal | Karl Robert (trans. Elizabeth Haven Appleton) | 1880 | 102,100 B | Self-taught charcoal landscape drawing + lessons after Allongé. Getty scan. (French edition `lefusaincharcoa00meusgoog` is the same book — duplicate, not used.) |
| 8 | `pastelpaintingsi00goup` | Pastel painting simplified and perfected, after the methods compared with the studies of the best masters | Frédéric-Auguste-Antoine Goupil | 1890 | 103,019 B | **Pastel painting — first pastel manual in the track.** Getty scan. |
| 9 | `artofsketchingfr00dela` | The art of sketching from nature | Philip Henry Delamotte | 1888 | 165,830 B | Sketching from nature (Delamotte; Bell 1888 ed.). Getty scan. |
| 10 | `outdoorsketchin00smitgoog` | Outdoor sketching: four talks given before the Art Institute of Chicago | Francis Hopkinson Smith | 1915 | 134,266 B | Outdoor sketching as four talks; late-period practical advice. `NOT_IN_COPYRIGHT`. |

### Reserve (also verified READABLE, held back for the next batch)

| Identifier | Title | Author | Year | `_djvu.txt` size | Note |
|---|---|---|---|---|---|
| `sketchingfromnat00littiala` | Sketching from nature in line and tone | John Littlejohns | c. 1900 (search index; metadata date `[19--?]`; title page undated) | 55,414 B | `NOT_IN_COPYRIGHT` in metadata; text layer downloaded and read (1,457 lines, real title page). Year approximate — coordinator to confirm before counting as PD-by-date; the `NOT_IN_COPYRIGHT` flag is the PD evidence. |
| `SketchingFromNatureInWaterColours` | Sketching from nature in water-colours | Aaron Edwin Penley | 1875 | 125,970 B | CC public-domain mark; community upload (not a library scan) — text verified via metadata. |
| `artsketchingfro01rowbgoog` | The art of sketching from nature | Thomas Leeson Rowbotham | 1851 | 94,114 B | `NOT_IN_COPYRIGHT`. Winsor & Newton classic. |
| `studiesinanimalp1884tayl` | Studies in animal painting, with eighteen coloured plates, from watercolour drawings | Frederick Tayler | 1884 | 18,449 B | Thin text layer (plate book, 18 coloured plates) — read visually alongside the text. (Duplicate `studiesinanimalp00tayl_2` not used.) |
| `pastelpainting00spri` | Pastel-painting | J. L. Sprinck | 1889 | not re-checked in this run | Second pastel manual; verify `_djvu.txt` via metadata before assigning. |
| `handbooktopastel00guri` | Handbook to pastel | Marie Guérin / Gustave A. Bouvier | 1898 | not re-checked in this run | Third pastel manual; verify `_djvu.txt` via metadata before assigning. |

### Excluded (with reason — no padding)

- `lightshadewithch00cros` / `lightshadewithch00crosuoft` / `cu31924032652434` etc. — Cross, *Light and shade with chapters on charcoal, pencil, and brush drawing* (1897/1901): a DIFFERENT Cross book from the counted `freehanddrawingl00cros`, but same author as an already-counted lesson — held out for a coordinator call, not counted as new here.
- `cu31924059053607`, `essaysonpictures00gilp` — Gilpin *Three Essays* 1808: duplicate of the counted Gilpin lesson (1792 ed.).
- `talksinmystudio00iveygoog` — duplicate of Ivey *Talks in my studio* 1903 (same query page); `plainguidetoland00ivey` (Ivey 1891, landscape painting + sketching) is a different Ivey book and remains an unmetered extra candidate.
- `gri_33125009359627` — Francia, *Progressive lessons… character of trees* 1813: real candidate (trees/landscape sketching) but not metadata-verified in this run — needs a `_djvu.txt` check before assigning.
- `sketchingmethods00sweerich` — Sweeney, *Sketching methods* 1917: military sketching, off-topic for art teaching.
- Military/topographical sketching rows (Root, Stuart, Grieves, Barnes, Sherrill, etc.), auction/exhibition catalogues, and the Andrew Garrett fish-drawings sets: off-topic, excluded.
- No 429 rate-limit was hit in this run (4 search calls + 14 metadata calls + 2 downloads, 3–4 s gaps).

**Bottom line:** 10 new READABLE books ready to assign (plus 6 verified/near-verified reserves) — the archive.org drawing track has a genuine next batch, concentrated in sketching-from-nature, watercolour, charcoal and pastel, the topics the earlier slices flagged as thin.
