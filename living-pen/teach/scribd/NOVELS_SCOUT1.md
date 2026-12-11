# NOVELS Track — Scout 1: World Classics (Discovery Report)

- **Date:** 2026-12-02
- **Scout:** novels scout 1 (world classics)
- **Scope:** DISCOVERY ONLY — no lesson files written.
- **Track target:** 100 novels total (this round ~25; later scouts cover Arabic classics, modern bestsellers, the rest).
- **Books already taught in this track:** none (new track).

## Method

1. `browser.search` with `site:scribd.com/document` queries — first broad author/title queries, then exact-title queries, then distinctive-opening-line queries (e.g. "Call me Ishmael", "It is a truth universally acknowledged").
2. `browser.open` on the strongest candidate document pages, sequentially with ~10–12 s pauses.
3. Verdicts judged from fetched text:
   - **READABLE (opened)** — the page was opened and shows real, complete novel text.
   - **READABLE (snippet)** — search-result text shows real novel text (chapter openings, full Gutenberg etext); the page itself was not opened.
   - **LISTED — needs reader check** — the title appears in the Scribd download-link catalogue doc 794392185 ("Free PDF Downloads of English Novels", 3,484 lines), which lists Scribd uploads by title/author. The catalogue is a list of links, NOT the book itself, so each entry still needs opening in the signed-in reader to confirm it is the full novel and not a summary/scan fragment.
   - **NOT FOUND** — no full-text document surfaced in general search. Per program experience this does NOT mean absent from Scribd — general search indexes Scribd poorly. These need Scribd's internal search in the signed-in reader (exact queries listed in Gaps).
   - **NOT THE NOVEL** — the document found is a study guide / about-the-book work, not the novel itself.

**Rate-limit note:** one `browser.open` (Crime and Punishment doc 830187088) failed with HTTP 429 from the browser service. Per instruction it was NOT retried. Its verdict therefore rests on search-snippet text (full Gutenberg etext shown), not an open.

**No archive.org reads were used.** Nothing in this report is presented as a Scribd read unless it came from scribd.com.

## Counts

| Category | Count |
|---|---|
| Candidate titles checked | 39 |
| READABLE — opened, full text verified | 2 |
| READABLE — search-snippet verified | 2 |
| LISTED in Scribd catalogue (doc 794392185) — needs reader check | 28 |
| NOT FOUND via general search — needs Scribd internal search | 7 |
| False positives opened (study guide / about-the-book, not the novel) | 2 |
| **Total with a usable Scribd lead (readable + listed)** | **32** |

## Ranked table

Ranked by (a) verification strength, then (b) teaching value for the imagination skills (plot, character, world-building, imagery, dialogue).

| # | Title | Author | Scribd URL / lead | Verdict | Approx. text size | Teaching notes (imagination skills fed) |
|---|---|---|---|---|---|---|
| 1 | Jane Eyre | Charlotte Brontë | https://www.scribd.com/doc/283305131/Jane-Eyre | READABLE (opened) | 23,958 lines; all 38 chapters; Project Gutenberg eBook #1260 | First-person voice + Gothic atmosphere; **character** (Jane's interiority, Rochester), **imagery** (moor, Thornfield, fire), **plot** (mystery-revelation structure), dialogue as power negotiation |
| 2 | Frankenstein | Mary Shelley | https://www.scribd.com/document/794034027/Frankenstein | READABLE (opened) | 15,690 lines; Planet eBook full text | Epistolary frame + nested narration; **world-building** (Arctic, Ingolstadt, sublime landscape), **character** (creator/creature doubling), **imagery** (creation scene, ice), **plot** (frame-within-frame) |
| 3 | Crime and Punishment | Fyodor Dostoevsky | https://www.scribd.com/document/830187088/Crime-and-Punishment-1866-Fyodor (also 643845832 — 879 pp; 385767836 Oxford World's Classics, Coulson tr.; 1017495625 scanned Modern Library) | READABLE (snippet) | 879 pp in one copy; full Gutenberg text (Garnett tr.) shown in search text | Psychological interiority masterclass; **character** (Raskolnikov, Sonia, Porfiry), **dialogue** (interrogation scenes, confession), **plot** (crime → guilt → redemption arc), **imagery** (St Petersburg heat, the garret) |
| 4 | Madame Bovary | Gustave Flaubert | https://www.scribd.com/document/399249358/gu002413-2-pdf (Gutenberg #2413, Marx-Aveling tr.; also 76044081) | READABLE (snippet) | Full Gutenberg etext shown in search text | Free indirect style; **imagery** (provincial detail, the ball, the arsenic), **character** (Emma's romantic imagination vs reality), **plot** (desire → debt → ruin), **world-building** (Yonville as a complete social world) |
| 5 | The Brothers Karamazov | Fyodor Dostoevsky | Catalogue doc 794392185, L1870 ("The Karamazov Brothers") | LISTED — needs reader check | — | **Dialogue** (Ivan/Alyosha debates, the Grand Inquisitor), **character** (four brothers as four worldviews), **plot** (murder-mystery + courtroom), **imagery** (monastery, sensual vs holy) |
| 6 | War and Peace | Leo Tolstoy | Catalogue doc 794392185, L762 | LISTED — needs reader check | — | **World-building** (Napoleonic Russia, 580 characters, salon → battlefield), **character** (Pierre/Andrei/Natasha arcs), **plot** (history vs individual will), **imagery** (Austerlitz sky, the oak tree) |
| 7 | Anna Karenina | Leo Tolstoy | Catalogue doc 794392185, L210 | LISTED — needs reader check | — | **Character** (Anna/Levin parallel lives), **plot** (two intercut storylines), **imagery** (the train, the mowing scene), **dialogue** (society talk as moral judgement) |
| 8 | Pride and Prejudice | Jane Austen | Catalogue doc 794392185, L644–646 (two entries) | LISTED — needs reader check | — | **Dialogue** (wit as weapon: Elizabeth/Darcy), **character** (first-impression reversal), **plot** (misunderstanding → recognition), **world-building** (the Bennet household economy) |
| 9 | Wuthering Heights | Emily Brontë | Catalogue doc 794392185, L1112–1114 (Wordsworth Classics + Puffin editions) | LISTED — needs reader check | — | **World-building** (the moors as a character), **character** (Heathcliff/Catherine obsession), **plot** (two-generation revenge structure, nested narrators), **imagery** (storm, ghosts, windows) |
| 10 | Moby-Dick | Herman Melville | Catalogue doc 794392185, L2098–2100 (two entries) | LISTED — needs reader check | — | **World-building** (the Pequod as a floating world, whaling lore), **imagery** (the whiteness of the whale), **character** (Ahab's monomania), **plot** (quest structure) |
| 11 | The Lord of the Rings (3 books combined) | J.R.R. Tolkien | Catalogue doc 794392185, L4 | LISTED — needs reader check | — | **World-building** (the benchmark: Middle-earth, languages, histories), **plot** (quest + fellowship structure), **character** (Frodo/Sam/Gollum), **imagery** (Shire → Mordor journey) |
| 12 | Great Expectations | Charles Dickens | Catalogue doc 794392185, L230–232 (two entries) | LISTED — needs reader check | — | **Character** (Pip's shame/ambition, Miss Havisham), **imagery** (the forge, Satis House, the marshes), **plot** (mystery benefactor reveal), **dialogue** (Joe Gargery's voice) |
| 13 | A Tale of Two Cities | Charles Dickens | Catalogue doc 794392185, L1242 | LISTED — needs reader check | — | **Plot** (doubles, resurrection, sacrifice), **character** (Carton/Sydney doubling), **imagery** (the guillotine, the wine cask), **world-building** (London/Paris, revolution) |
| 14 | Oliver Twist | Charles Dickens | Catalogue doc 794392185, L1244 | LISTED — needs reader check | — | **Character** (Fagin, the Artful Dodger, Nancy), **world-building** (London underworld), **plot** (orphan quest + hidden parentage), **dialogue** (cant/slang voices) |
| 15 | 1984 | George Orwell | Catalogue doc 794392185, L224 | LISTED — needs reader check | — | **World-building** (Oceania, Newspeak, the Ministry), **plot** (surveillance → rebellion → breaking), **character** (Winston's interior rebellion), **imagery** (Big Brother, Room 101) |
| 16 | Animal Farm | George Orwell | Catalogue doc 794392185, L1672 | LISTED — needs reader check | — | **Plot** (allegory: revolution → tyranny), **character** (animals as political types), **dialogue** (the Seven Commandments as shrinking language), **world-building** (the farm as a state) |
| 17 | One Hundred Years of Solitude | Gabriel García Márquez | Catalogue doc 794392185, L1810 | LISTED — needs reader check | — | **World-building** (Macondo, magical realism), **plot** (100 years, circular time, Buendía generations), **imagery** (ice, yellow butterflies, the train), **character** (solitude as inheritance) |
| 18 | The Picture of Dorian Gray | Oscar Wilde | Catalogue doc 794392185, L2000 | LISTED — needs reader check | — | **Character** (Dorian/Lord Henry influence), **imagery** (the portrait as soul), **dialogue** (epigrammatic wit), **plot** (bargain → corruption → exposure) |
| 19 | Dracula | Bram Stoker | Catalogue doc 794392185, L2848 ("Dracula - Photocopy") | LISTED — needs reader check | — | **Plot** (epistolary collage: journals, letters, logs), **character** (multiple viewpoints on one monster), **world-building** (Transylvania → London), **imagery** (the castle, the count's gaze) |
| 20 | The Trial | Franz Kafka | Catalogue doc 794392185, L1444 | LISTED — needs reader check | — | **Plot** (arrest without charge, labyrinthine law), **world-building** (the court as an absurd bureaucracy), **character** (Joseph K.'s compliance), **dialogue** (interrogation as nightmare) |
| 21 | The Metamorphosis | Franz Kafka | Catalogue doc 794392185, L1446 | LISTED — needs reader check | — | **Imagery** (the insect body, the room, the apple), **character** (Gregor's family turning), **plot** (transformation → isolation → death), **dialogue** (what is NOT said) |
| 22 | The Stranger | Albert Camus | Catalogue doc 794392185, L1088 | LISTED — needs reader check | — | **Character** (Meursault's flat affect), **plot** (murder → trial of character, not act), **imagery** (Algiers sun, the beach), **dialogue** (courtroom as absurd theatre) |
| 23 | The Plague | Albert Camus | Catalogue doc 794392185, L1072 | LISTED — needs reader check | — | **World-building** (Oran under quarantine), **character** (Rieux, Tarrou, Rambert), **plot** (epidemic arc), **imagery** (rats, the sea, the plague as metaphor) |
| 24 | The Fall | Albert Camus | Catalogue doc 794392185, L1086 | LISTED — needs reader check | — | **Dialogue** (a whole novel as one man's monologue/confession), **character** (Clamence the judge-penitent), **plot** (confession as trap), **imagery** (Amsterdam canals, the bridge) |
| 25 | The Old Man and the Sea | Ernest Hemingway | Catalogue doc 794392185, L1442 | LISTED — needs reader check | — | **Imagery** (the sea, the marlin, the sharks — pure image-driven prose), **character** (Santiago's endurance), **plot** (single struggle, three days), **dialogue** (sparse, with the boy Manolin) |
| 26 | For Whom the Bell Tolls | Ernest Hemingway | Catalogue doc 794392185, L2612 | LISTED — needs reader check | — | **Plot** (three days, a bridge to blow), **character** (Robert Jordan, Pilar, Maria), **world-building** (Spanish Civil War mountains), **dialogue** (Hemingway's clipped speech) |
| 27 | Of Mice and Men | John Steinbeck | Catalogue doc 794392185, L1990 | LISTED — needs reader check | — | **Dialogue** (George/Lennie — the dream repeated), **character** (the pair as one unit), **plot** (dream → accident → mercy killing), **imagery** (the river, the farm, the rabbits) |
| 28 | Norwegian Wood | Haruki Murakami | Catalogue doc 794392185, L2650 | LISTED — needs reader check | — | **Character** (Toru, Naoko, Midori — grief and youth), **imagery** (Tokyo, the sanatorium, the Beatles song), **plot** (love triangle + loss), **dialogue** (quiet, elliptical) |
| 29 | Love in the Time of Cholera | Gabriel García Márquez | Catalogue doc 794392185, L26 | LISTED — needs reader check | — | **Plot** (50-year wait for love), **character** (Florentino's lifelong fidelity), **imagery** (the river, cholera, old age), **world-building** (Caribbean port city) |
| 30 | Bleak House | Charles Dickens | Catalogue doc 794392185, L234 | LISTED — needs reader check | — | **World-building** (Chancery fog, London), **plot** (Jarndyce case + detective thread), **character** (Esther's narration vs omniscient voice), **imagery** (fog, mud, the Dedlock house) |
| 31 | Middlemarch | George Eliot | Catalogue doc 794392185, L576 | LISTED — needs reader check | — | **World-building** (a whole provincial town), **character** (Dorothea, Lydgate — idealism vs compromise), **plot** (interwoven lives), **dialogue** (social intelligence) |
| 32 | Tess of the d'Urbervilles | Thomas Hardy | Catalogue doc 794392185, L236 | LISTED — needs reader check | — | **Character** (Tess vs fate/society), **imagery** (Wessex landscape, the Chase), **plot** (seduction → ruin), **world-building** (rural England) |
| 33 | The Hobbit | J.R.R. Tolkien | https://www.scribd.com/document/754802352/The-Hobbit | NOT THE NOVEL — opened: LitCharts study guide "Facts About Bilbo Baggins and The Hobbit" (4,185 lines, ©2020 LitCharts) | — | Novel itself NOT found via general search; the study guide is useful only as a companion, never as the lesson source |
| 34 | The Idiot | Fyodor Dostoevsky | — | NOT FOUND via general search | — | Needs Scribd internal search (see Gaps) |
| 35 | Emma | Jane Austen | — | NOT FOUND via general search; also absent from catalogue doc 794392185 | — | Needs Scribd internal search (see Gaps) |
| 36 | Don Quixote | Miguel de Cervantes | — | NOT FOUND via general search; also absent from catalogue doc 794392185 | — | Needs Scribd internal search (see Gaps) |
| 37 | Les Misérables | Victor Hugo | — | NOT FOUND via general search; also absent from catalogue doc 794392185 | — | Needs Scribd internal search (see Gaps) |
| 38 | The Hunchback of Notre-Dame | Victor Hugo | — | NOT FOUND via general search; also absent from catalogue doc 794392185 | — | Needs Scribd internal search (see Gaps) |
| 39 | East of Eden | John Steinbeck | — | NOT FOUND via general search; also absent from catalogue doc 794392185 | — | Needs Scribd internal search (see Gaps) |

### Notes on the two false positives (opened, not the novel)

- **The Hobbit** — doc 754802352 is a LitCharts guide (biography, key facts, plot summary, character lists). It quotes no novel text beyond the famous first line in a "first lines" list. Do NOT assign this as the novel.
- **Pride and Prejudice** — doc 475529971 ("Pride-Prejudice" slug) is actually "Jane Austen: Life and Literary Legacy", a critical study (6,125 lines: biography, features of her fiction, Cazamian's view). It is about Austen, not the novel. The novel itself IS listed in the catalogue (two entries) — assign from the catalogue lead, not from doc 475529971.

### Abridgement flags

- No abridged edition was confirmed among the verified/listed titles. The catalogue lists multiple editions for several titles (e.g. Wuthering Heights — Wordsworth Classics + Puffin; Moby-Dick — two entries; Great Expectations — two entries; Pride and Prejudice — two entries). Workers must open the actual document and check page count / chapter list before reading, and flag any abridged/children's edition in the lesson's Honesty Notes.
- **Dracula** is listed as "Dracula - Photocopy" — likely a scanned copy; expect a scan (readable in the reader, possibly no text layer). Flag in Honesty Notes.

## Best 10 to assign first

Chosen for verification strength + teaching range (different imagination skills, different eras/regions, mix of lengths so early workers get quick wins and long epics).

1. **Jane Eyre** (Brontë) — READABLE, verified full text, 23,958 lines. Character + imagery + Gothic atmosphere.
2. **Frankenstein** (Shelley) — READABLE, verified full text, 15,690 lines. World-building + nested narration + creation imagery.
3. **Crime and Punishment** (Dostoevsky) — READABLE (snippet), multiple copies incl. 879-pp edition. Psychological character + interrogation dialogue.
4. **Madame Bovary** (Flaubert) — READABLE (snippet), Gutenberg full text. Free indirect style + provincial world-building.
5. **The Brothers Karamazov** (Dostoevsky) — LISTED. Dialogue masterclass (Grand Inquisitor) + four-brother character system.
6. **Pride and Prejudice** (Austen) — LISTED (×2). Dialogue/wit + character reversal; short and teachable.
7. **One Hundred Years of Solitude** (García Márquez) — LISTED. Magical-realist world-building + circular plot; the track's Latin American anchor.
8. **Moby-Dick** (Melville) — LISTED (×2). World-building (the Pequod) + imagery (whiteness) + quest plot.
9. **1984** (Orwell) — LISTED. World-building (Oceania/Newspeak) + surveillance plot; short and high-impact.
10. **The Lord of the Rings, 3 books combined** (Tolkien) — LISTED. The world-building benchmark; assign as three lessons (one per volume) or one long lesson.

## Gaps — famous novels NOT found on Scribd (via general search)

These seven were NOT found as full-text documents, and five of them are also absent from the Scribd download catalogue (doc 794392185). **This is not proof of absence** — general search indexes Scribd poorly, and scanned uploads often have no searchable text layer. Each needs Scribd's **internal search** in the signed-in reader.

Exact queries for the parent to run in the Scribd reader (signed in as moovb666):

| # | Title | Author | Exact Scribd internal search query |
|---|---|---|---|
| 1 | The Hobbit | J.R.R. Tolkien | `The Hobbit Tolkien` — then filter to the novel itself (NOT the LitCharts guide, doc 754802352, already checked) |
| 2 | The Idiot | Fyodor Dostoevsky | `The Idiot Dostoevsky` |
| 3 | Emma | Jane Austen | `Emma Jane Austen` |
| 4 | Don Quixote | Miguel de Cervantes | `Don Quixote Cervantes` |
| 5 | Les Misérables | Victor Hugo | `Les Miserables Victor Hugo` |
| 6 | The Hunchback of Notre-Dame | Victor Hugo | `Hunchback of Notre Dame Victor Hugo` |
| 7 | East of Eden | John Steinbeck | `East of Eden Steinbeck` |

Also worth one internal-search pass (not in the original candidate list, but named in the catalogue's neighbourhood / course lists): **The Great Gatsby** (Fitzgerald), **The Catcher in the Rye** (Salinger), **Heart of Darkness** (Conrad), **The Grapes of Wrath** (Steinbeck), **To Kill a Mockingbird** (Harper Lee), **Brave New World** (Huxley), **The Count of Monte Cristo** (Dumas), **The Three Musketeers** (Dumas), **Around the World in Eighty Days** (Verne), **Alice's Adventures in Wonderland** (Carroll).

## Method note for later scouts

- General web search finds Scribd's **public-domain Gutenberg uploads** reliably (Crime and Punishment, Jane Eyre, Frankenstein, Madame Bovary all surfaced this way) but almost never finds the **in-copyright / scanned uploads** directly — those only surfaced through the download catalogue doc 794392185 and need the signed-in reader to verify.
- Opening-line phrase searches mostly return quote collections and study guides, not the novels — low value; title + author queries work better.
- The catalogue doc 794392185 ("Free PDF Downloads of English Novels") is the single best lead source found: 3,484 lines, hundreds of titles. Later scouts should mine the rest of it (lines 576–3484 were only spot-checked by find) for the remaining ~60 novels of the track.
- `browser.open` hit HTTP 429 once after several rapid opens; keep the ~10–12 s pauses and expect occasional rate-limiting.

## Files / sources referenced

- Catalogue: https://www.scribd.com/document/794392185/English-novels
- Jane Eyre: https://www.scribd.com/doc/283305131/Jane-Eyre
- Frankenstein: https://www.scribd.com/document/794034027/Frankenstein
- Crime and Punishment: https://www.scribd.com/document/830187088/Crime-and-Punishment-1866-Fyodor
- Madame Bovary: https://www.scribd.com/document/399249358/gu002413-2-pdf
- The Hobbit (study guide, NOT the novel): https://www.scribd.com/document/754802352/The-Hobbit
- Pride and Prejudice (about-Austen study, NOT the novel): https://www.scribd.com/document/475529971/Pride-Prejudice
