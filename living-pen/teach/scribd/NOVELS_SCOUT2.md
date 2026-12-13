# NOVELS Track — Scout 2: Catalogue Remainder + Arabic Classics (Discovery Report)

- **Date:** 2026-12-02
- **Scout:** novels scout 2 (catalogue remainder + Arabic classics)
- **Scope:** DISCOVERY ONLY — no lesson files written.
- **Track target:** 100 novels total (scout 1 covered 39 candidates / 32 usable leads; this round adds the rest of the catalogue + the Arabic classics).

## Method

1. Read `NOVELS_SCOUT1.md` first; did NOT re-check its 39 titles as candidates (its 28 listed titles, 7 not-found, 2 false positives are taken as given — except where this scout's own checks correct them, see Corrections below).
2. Mined catalogue doc 794392185 ("Free PDF Downloads of English Novels", 3,484 lines):
   - Paged directly through lines 576–1131 (one `browser.open`, then a second open was cut off by HTTP 429 — see Rate-limit note).
   - Mined the rest (lines 1131–3484) with ~58 targeted `browser.find` checks on the already-fetched page text for candidate titles/authors (no further full-page opens).
3. `browser.search` with `site:scribd.com/document` queries for 12 Arabic-classic searches (Mahfouz Cairo Trilogy, Arabian Nights, Season of Migration to the North, The Prophet, Children of Gebelawi, The Thief and the Dogs, Midaq Alley, Palace Walk, The Yacoubian Building, Woman at Point Zero, The Open Door, Miramar).
4. `browser.open` on the two strongest Arabic candidates (Arabian Nights doc 639497589; Season of Migration doc 934360246), plus a tail-page read of the Season document. Sequential, with pauses; no 429 on these opens.

**Rate-limit note:** one `browser.open` (catalogue, lines 1131+) failed with HTTP 429 from the browser service. Per instruction it was NOT retried. The catalogue remainder was therefore mined with `browser.find` on the already-fetched page instead of paging — this still covers the whole 3,484-line text for every title explicitly searched, but titles never searched by name could still hide in lines 1131–3484. A later scout with a fresh rate-limit budget should page lines 1131–3484 directly to catch anything this pass missed.

**No archive.org reads were used.** Nothing in this report is presented as a Scribd read unless it came from scribd.com.

## Corrections to Scout 1

Two of scout 1's "absent from the catalogue" claims are WRONG — both titles ARE in doc 794392185:

- **Emma (Jane Austen)** — catalogue L652–654: "Emma - Rehbar" and "Emma - Readings". Scout 1 listed it as NOT FOUND and absent from the catalogue. It is LISTED (needs reader check).
- **The Hobbit (J.R.R. Tolkien)** — catalogue L2464: "The Hobbit J.R.R. Tolkien". Scout 1 listed it as NOT FOUND and absent from the catalogue. It is LISTED (needs reader check). (The LitCharts study guide doc 754802352 remains NOT the novel — assign from the catalogue lead, not from that doc.)

Scout 1's other absence claims were re-verified with `browser.find` and hold: The Idiot (only a false match, "Surrounded by Idiots" L1246), Don Quixote, Les Misérables, East of Eden, The Hunchback of Notre-Dame — none appear in the catalogue.

## Counts

| Category | Count |
|---|---|
| Candidate titles checked (this scout) | ~110 (58 targeted catalogue finds + ~40 spotted in the direct page-through of catalogue L576–1131 + 12 Arabic web searches) |
| Documents opened and judged | 3 (catalogue 794392185 — partial; Arabian Nights 639497589; Season of Migration 934360246) + 1 tail-page read of the Season document |
| READABLE — opened, full text verified | 2 (Arabian Nights selection; Season of Migration to the North) |
| READABLE — search-snippet verified | 3 (Children of Gebelawi; The Prophet; Arabian Nights Gutenberg #19860 — second copy) |
| LISTED in Scribd catalogue (doc 794392185) — needs reader check | 67 novel titles in lines 576–3484 (plus 2 short-story collections, Manto) |
| NOT FOUND via general search — needs Scribd internal search | 7 Arabic titles (see Gaps) |
| False positives caught (about-the-book / study material, not the novel) | 5 (see below) |
| **Total new usable Scribd leads (readable + listed)** | **72** |

Running track total after scout 2: scout 1's 32 usable leads + this scout's 72 = **104 leads** — enough, on paper, for the 100-novel target, subject to reader verification of every LISTED entry (several will turn out to be summaries, scans or wrong editions).

## Ranked table — best assignable novels first

Ranked by (a) verification strength, then (b) teaching value for the imagination skills, with the Arabic classics first (this scout's brief).

| # | Title | Author | Scribd URL / lead | Verdict | Approx. text size | Teaching notes (imagination skills fed) |
|---|---|---|---|---|---|---|
| 1 | Season of Migration to the North | Tayeb Salih (tr. Denys Johnson-Davies) | https://www.scribd.com/document/934360246/Season-of-Migration-to-the-North-by-Salih-Tayeb-Z-lib-org (alt: doc 787626122, 69-pp ProQuest PDF, Ch. 1 text shown in snippet) | READABLE (opened) | 370 dense lines; full novel text incl. Ch. 1 opening "It was, gentlemen, after a long absence — seven years to be exact…" verified | **The Arabic anchor.** Frame/doubling (narrator vs Mustafa Sa'eed as Conrad's Marlow/Kurtz reversed); **character** (Mustafa as seducer-avenger), **plot** (mystery of the stranger in Wad Hamid), **world-building** (Sudanese village vs London), **imagery** (the Nile, the doum tree, the secret room). Note: OCR is rough (typos throughout) — flag in Honesty Notes; check the ProQuest copy (787626122) for a cleaner text |
| 2 | The Arabian Nights (Tales from a Thousand and One Nights) | Anon., tr. Richard F. Burton (Modern Library selection, intro by A. S. Byatt) | https://www.scribd.com/document/639497589/The-Arabian-Nights-Tales-from-a-Thousand-and-One-Nights-Modern-Library-PDFDrive | READABLE (opened) | 5,561 lines; 29 tales incl. frame, Fisherman and the Jinni, Porter and the Three Ladies, Sindbad (7 voyages), Aladdin, Ali Baba | **The frame-story masterclass.** Nested tales within tales; **plot** (cliffhanger-as-survival: Scheherazade deferring death by story), **world-building** (Baghdad, the sea, jinn), **imagery** (the city of brass, the ebony horse), **character** (Shahryar/Scheherazade). NOTE: a SELECTION (29 tales), not the complete 1001 Nights — the worker reads this whole selection and says so in Honesty Notes |
| 3 | Children of Gebelawi (Children of the Alley / Children of Our Alley) | Naguib Mahfouz (tr. Philip Stewart) | https://www.scribd.com/document/577114488/Children-of-Gebelaawi | READABLE (snippet) | Contents shown: Prologue, Adham, Gebel, Rifaa, Qaasim, Arafa; Prologue + Adham chapter text shown | **The Mahfouz anchor.** Allegory as world-building (one Cairo alley = human history; prophets as reformers); **character** (Gebelaawi the unreachable patriarch), **plot** (five successive hero-cycles), **imagery** (the Great House, the Trust). Banned/controversial history is itself a teaching point on how allegory smuggles meaning |
| 4 | The Prophet | Khalil Gibran | https://www.scribd.com/doc/48789735/Kahlil-Gibran-The-Prophet (also 913918267; 47176745, 49-pp PDF) | READABLE (snippet) | Full text shown: "The Coming of the Ship" through Love, Marriage, Children, Giving…; 49 pp in one copy | **Prose-poetry, not a novel — borderline for the track.** Assign as a short poetic-prose lesson, or count as novel-adjacent. **Imagery** (the archer's bow, the threshing floor), **voice** (prophetic address, second-person sermons), **character** (Almustafa/Almitra as questioner and answerer). Also LISTED in catalogue L1120 |
| 5 | The Arabian Nights Entertainments (Gutenberg #19860) | Anon. (Scott text, illus. Milo Winter) | https://www.scribd.com/document/934655799/Pg19860-Images | READABLE (snippet) | Full Gutenberg etext shown (Sultan and his Vow, Merchant and the Genie, Aladdin, Ali Baba, Sindbad…) | Second, cleaner copy of the Nights (children's/family selection, 1914 Windermere edition). Use if the Burton selection proves hard to read; note it is a different, shorter selection |
| 6 | The Great Gatsby | F. Scott Fitzgerald | Catalogue doc 794392185, L2614–2616 (two entries: "Readings" + "Black") | LISTED — needs reader check | — | **Imagery** (green light, valley of ashes, the eyes of T. J. Eckleburg), **character** (Gatsby's self-invention, Nick as witness-narrator), **plot** (mystery of the host → revelation → death), **world-building** (West Egg/East Egg as class map) |
| 7 | Emma | Jane Austen | Catalogue doc 794392185, L652–654 (two entries: "Rehbar" + "Readings") | LISTED — needs reader check | — | **Character** (Emma's self-deception, the novel of misreading), **dialogue** (Highbury gossip as plot engine), **plot** (matchmaking errors → recognition). CORRECTION to scout 1 — it IS in the catalogue |
| 8 | The Hobbit | J.R.R. Tolkien | Catalogue doc 794392185, L2464 | LISTED — needs reader check | — | **World-building** (the Shire → the Misty Mountains → the Lonely Mountain), **plot** (there-and-back-again quest), **character** (Bilbo's growth), **imagery** (riddles in the dark, Smaug's hoard). CORRECTION to scout 1 — it IS in the catalogue. Do NOT use LitCharts doc 754802352 |
| 9 | To Kill a Mockingbird | Harper Lee | Catalogue doc 794392185, L1136–1138 (two entries) | LISTED — needs reader check | — | **Character** (Scout's child-eye narration, Atticus as moral centre), **plot** (trial as moral test), **world-building** (Maycomb as a complete small town), **imagery** (the mockingbird, Boo's house) |
| 10 | Brave New World | Aldous Huxley | Catalogue doc 794392185, L2406 | LISTED — needs reader check | — | **World-building** (the World State, conditioning, soma), **character** (Bernard/John the Savage as outsiders), **plot** (utopia → Savage's revolt), **dialogue** (the Controller's debate with John) |
| 11 | Things Fall Apart | Chinua Achebe | Catalogue doc 794392185, L1782 | LISTED — needs reader check | — | **World-building** (Igbo village life before/after colonisation), **character** (Okonkwo's pride and fear), **plot** (rise → collision → fall), **imagery** (proverbs, the locusts, the yam harvest). The track's African anchor |
| 12 | The Catcher in the Rye | J. D. Salinger | Catalogue doc 794392185, L1774 | LISTED — needs reader check | — | **Character** (Holden's voice — the unreliable first-person teenager), **imagery** (the rye field, the ducks, the red hunting hat), **plot** (three days of wandering New York) |
| 13 | Ulysses | James Joyce | Catalogue doc 794392185, L1690 | LISTED — needs reader check | — | **Character** (Bloom/Stephen/Dedalus interior monologue — the stream-of-consciousness benchmark), **world-building** (one Dublin day as a whole world), **imagery** (the Martello tower, the sea). Long and hard — assign to a strong worker, or as a multi-part lesson |
| 14 | Lolita | Vladimir Nabokov | Catalogue doc 794392185, L2654 | LISTED — needs reader check | — | **Character** (Humbert's seductive unreliable narration — voice as trap), **imagery** (American motels, the road), **plot** (confession as manipulation). Flag content sensitivity in the lesson |
| 15 | Gone with the Wind | Margaret Mitchell | Catalogue doc 794392185, L3200 | LISTED — needs reader check | — | **World-building** (plantation South → burning Atlanta → Reconstruction), **character** (Scarlett's survival will), **plot** (war as the engine of a love story), **imagery** (Tara, the red earth) |
| 16 | Life of Pi | Yann Martel | Catalogue doc 794392185, L1596 | LISTED — needs reader check | — | **World-building** (the lifeboat as a whole world: boy, tiger, ocean), **plot** (two versions of the same story — which do you believe?), **imagery** (the sea, Richard Parker), **character** (Pi's faith under pressure) |
| 17 | The Handmaid's Tale | Margaret Atwood | Catalogue doc 794392185, L2636–2638 (two entries) | LISTED — needs reader check | — | **World-building** (Gilead, the Commanders, the Eyes), **character** (Offred's interior resistance), **plot** (flashback structure, the open ending), **imagery** (red/white, the Wall) |
| 18 | The White Tiger | Aravind Adiga | Catalogue doc 794392185, L2626 | LISTED — needs reader check | — | **Character** (Balram's letters to the Chinese Premier — voice as confession), **world-building** (Darkness vs Light India), **plot** (servant → murderer → entrepreneur), **dialogue** (the master's house talk) |
| 19 | Little Women | Louisa May Alcott | Catalogue doc 794392185, L3426 | LISTED — needs reader check | — | **Character** (four sisters as four temperaments), **plot** (domestic episodic structure), **world-building** (the March household economy), **dialogue** (sister talk) |
| 20 | Notes from Underground | Fyodor Dostoevsky | Catalogue doc 794392185, L2082 | LISTED — needs reader check | — | **Character** (the Underground Man — spite as a philosophy), **dialogue** (a novella that argues with an imagined reader), **plot** (confession → humiliation → retreat). Short; pairs with Crime and Punishment |
| 21 | The Secret History | Donna Tartt | Catalogue doc 794392185, L2382–2384 (two entries, one "Photocopy") | LISTED — needs reader check | — | **Character** (the Greek class as a closed circle), **plot** (murder told backwards: we know the killer from page one), **world-building** (Vermont college as a hothouse), **imagery** (Greek, snow, the bacchanal) |
| 22 | The Forty Rules of Love | Elif Shafak | Catalogue doc 794392185, L774–780 (four entries) | LISTED — needs reader check | — | **Plot** (two timelines: Ella in the present, Rumi/Shams in the 13th century), **character** (Shams as the disruptive teacher), **world-building** (Konya, Sufi lodges), **imagery** (the forty rules as aphoristic craft). The track's Sufi/Rumi anchor |
| 23 | The Bastard of Istanbul | Elif Shafak | Catalogue doc 794392185, L768–770 (two entries) | LISTED — needs reader check | — | **Character** (two families, Turkish and Armenian-American), **plot** (a family secret across generations), **world-building** (Istanbul households, food as memory), **dialogue** (women's talk as history) |
| 24 | The Island of Missing Trees | Elif Shafak | Catalogue doc 794392185, L700 | LISTED — needs reader check | — | **Imagery** (the fig tree as narrator — non-human point of view), **world-building** (divided Cyprus), **character** (a love across the Green Line), **plot** (a daughter uncovering her parents' past) |
| 25 | Honour | Elif Shafak | Catalogue doc 794392185, L702 | LISTED — needs reader check | — | **Character** (a Kurdish family in London; twins as doubles), **plot** (honour killing as the hidden centre), **world-building** (London immigrant life) |
| 26 | Three Daughters of Eve | Elif Shafak | Catalogue doc 794392185, L782 | LISTED — needs reader check | — | **Character** (three friends: the Believer, the Sinner, the Confused), **plot** (one dinner party, a life reviewed), **dialogue** (theology argued between friends) |
| 27 | The Flea Palace | Elif Shafak | Catalogue doc 794392185, L772 | LISTED — needs reader check | — | **World-building** (one Istanbul apartment building, ten flats, one shared story), **character** (ensemble cast), **plot** (interlinked lives) |
| 28 | The Broken Wings | Khalil Gibran | Catalogue doc 794392185, L2066 | LISTED — needs reader check | — | **Character** (Selma as the unattainable beloved), **imagery** (Lebanon, the church, the broken wing), **plot** (love vs arranged marriage). Gibran's early novel (1912); pairs with The Prophet |
| 29 | Robinson Crusoe | Daniel Defoe | Catalogue doc 794392185, L634–636 (two entries) | LISTED — needs reader check | — | **World-building** (the island as a one-man civilisation: list-making as narrative), **character** (Crusoe's providence and guilt), **plot** (shipwreck → mastery → Friday), **imagery** (the footprint) |
| 30 | Gulliver's Travels | Jonathan Swift | Catalogue doc 794392185, L578 | LISTED — needs reader check | — | **World-building** (four voyages, four satirical worlds), **character** (Gulliver's shrinking/growing perspective), **plot** (travel as argument), **imagery** (Lilliput, the Houyhnhnms) |
| 31 | Heart of Darkness | Joseph Conrad | Catalogue doc 794392185, L694 | LISTED — needs reader check | — | **Character** (Marlow as witness, Kurtz as the horror), **plot** (river journey into the interior), **imagery** (fog, the river, the ivory). Pairs with Season of Migration (Salih rewrites it) — assign together if possible |
| 32 | Siddhartha | Hermann Hesse | Catalogue doc 794392185, L750 | LISTED — needs reader check | — | **Character** (Siddhartha's search across a lifetime), **plot** (renunciation → indulgence → the river), **imagery** (the river as teacher, Om). Short and teachable |
| 33 | Mansfield Park | Jane Austen | Catalogue doc 794392185, L648 | LISTED — needs reader check | — | **Character** (Fanny Price — the quiet moral centre), **plot** (the theatricals as moral test), **world-building** (the country house and its Antigua income — empire in the background) |
| 34 | Sense and Sensibility | Jane Austen | Catalogue doc 794392185, L650 | LISTED — needs reader check | — | **Character** (Elinor/Marianne as two temperaments), **dialogue** (restraint vs feeling in speech), **plot** (two sisters, two betrayals, two recoveries) |
| 35 | The Mill on the Floss | George Eliot | Catalogue doc 794392185, L806 | LISTED — needs reader check | — | **Character** (Maggie Tulliver's hunger for more life), **imagery** (the river Floss, the flood), **plot** (sibling love vs social duty) |
| 36 | Adam Bede | George Eliot | Catalogue doc 794392185, L808 | LISTED — needs reader check | — | **Character** (Hetty, Dinah, Adam — three kinds of goodness), **world-building** (rural carpentry and Methodism), **plot** (seduction → trial → exile) |
| 37 | Hard Times | Charles Dickens | Catalogue doc 794392185, L810 | LISTED — needs reader check | — | **World-building** (Coketown, the circus vs the school), **character** (Gradgrind's facts vs Sissy Jupe's fancy), **imagery** (the factory, the elephant) |
| 38 | Far from the Madding Crowd | Thomas Hardy | Catalogue doc 794392185, L1106 | LISTED — needs reader check | — | **Character** (Bathsheba and her three suitors), **imagery** (Wessex farming, the sheep-shearing, the storm), **plot** (choice → consequence → choice) |
| 39 | The Portrait of a Lady | Henry James | Catalogue doc 794392185, L1108 | LISTED — needs reader check | — | **Character** (Isabel Archer's freedom and her fatal choice), **dialogue** (Jamesian talk as consciousness), **plot** (inheritance → marriage → entrapment), **world-building** (America vs Europe) |
| 40 | A Farewell to Arms | Ernest Hemingway | Catalogue doc 794392185, L1090 | LISTED — needs reader check | — | **Character** (Frederic Henry's desertion), **dialogue** (Hemingway's clipped speech under fire), **imagery** (rain, the retreat from Caporetto), **plot** (war → love → loss) |
| 41 | The Call of the Wild | Jack London | Catalogue doc 794392185, L864 | LISTED — needs reader check | — | **Character** (Buck's reversion to the wild), **imagery** (the Yukon, the club and the fang), **plot** (domestication in reverse) |
| 42 | Dr Jekyll and Mr Hyde | Robert Louis Stevenson | Catalogue doc 794392185, L872 | LISTED — needs reader check | — | **Character** (the double — one body, two selves), **plot** (mystery told through documents), **imagery** (the foggy London street, the door), **world-building** (the respectable house and its back door) |
| 43 | Kidnapped | Robert Louis Stevenson | Catalogue doc 794392185, L874 | LISTED — needs reader check | — | **Plot** (kidnapping → escape across the Highlands), **character** (David and Alan Breck — an unlikely pair), **world-building** (Jacobite Scotland), **dialogue** (Scots speech) |
| 44 | And Then There Were None | Agatha Christie | Catalogue doc 794392185, L870 | LISTED — needs reader check | — | **Plot** (the closed-circle murder puzzle, ten little soldiers), **character** (ten guilty strangers), **world-building** (the island as a trap), **dialogue** (accusation as plot) |
| 45 | Lord of the Flies | William Golding | Catalogue doc 794392185, L904–906 (two entries) | LISTED — needs reader check | — | **World-building** (the island as a state in miniature), **character** (Ralph/Jack/Piggy as order vs savagery), **plot** (rescue → rule → murder), **imagery** (the conch, the beast, the fire) |
| 46 | The Time Machine | H. G. Wells | Catalogue doc 794392185, L1220 | LISTED — needs reader check | — | **World-building** (the Eloi and the Morlocks — class made into species), **plot** (time travel as social argument), **imagery** (the machine, the dying sun) |
| 47 | The Invisible Man | H. G. Wells | Catalogue doc 794392185, L2256 | LISTED — needs reader check | — | **Character** (Griffin's invisibility as power and curse), **plot** (discovery → terror → hunt), **imagery** (bandages, the empty clothes) |
| 48 | Around the World in Eighty Days | Jules Verne | Catalogue doc 794392185, L2068 | LISTED — needs reader check | — | **Plot** (the race against the clock — the deadline novel), **character** (Fogg's precision vs Passepartout's chaos), **world-building** (the world as a timetable) |
| 49 | Burnt Shadows | Kamila Shamsie | Catalogue doc 794392185, L842 | LISTED — needs reader check | — | **Plot** (Nagasaki → Delhi → Pakistan → New York, three generations), **character** (Hiroko's journey), **world-building** (Partition, the Cold War, 9/11), **imagery** (the burnt kimono) |
| 50 | Home Fire | Kamila Shamsie | Catalogue doc 794392185, L854 | LISTED — needs reader check | — | **Character** (three siblings, a father who joined ISIS — Antigone retold), **plot** (family loyalty vs the state), **dialogue** (the Home Secretary's son vs the sister) |
| 51 | Kartography | Kamila Shamsie | Catalogue doc 794392185, L852 | LISTED — needs reader check | — | **World-building** (Karachi mapped by love and violence), **character** (childhood friends across ethnic lines), **plot** (a map that hides a murder) |
| 52 | The Kite Runner — NOTE | Khaled Hosseini | Catalogue doc 794392185, L198–200 (in lines 0–576, scout 1's range — NOT in scout 1's table) | LISTED — needs reader check | — | Listed here only to flag the gap: scout 1 read lines 0–576 but did not table this or the other titles in the "Catalogue remainder (lines 0–576)" section below. Same for A Thousand Splendid Suns, And the Mountains Echoed, Beloved, The Godfather, The God of Small Things, A Passage to India, The Alchemist, The Architect's Apprentice, The Midnight Library, Gone Girl, The Silent Patient, The Notebook, Verity, The Return of the Native, Manto Saheb (stories), Bitter Fruit (stories) |

### Further LISTED titles (catalogue, lines 576–3484) — popular / YA / thriller, assignable after the literary core

- **Harry Potter, books 1–8** (Rowling) — L816–840, multiple editions incl. complete set. World-building benchmark for younger readers; assign per book.
- **The Hunger Games, Catching Fire, Mockingjay, The Ballad of Songbirds and Snakes** (Collins) — L1042–1050 (two "Photocopy" entries — likely scans).
- **Divergent, Insurgent, Allegiant** (Roth) — L918–922.
- **Me Before You, After You** (Moyes) — L1028–1030; **The Last Letter from Your Lover** (Moyes) — L1026.
- **The Girl on the Train, Into the Water, A Slow Fire Burning** (Hawkins) — L1060, L1056–1058, L1110.
- **The Da Vinci Code, Angels & Demons, Inferno, Origin, The Lost Symbol** (Brown) — L596, L706–714. Plot/puzzle craft; flag the "Photocopy"/scan risk on some.
- **Sophie's World** (Gaarder) — L676. Philosophy as a novel; pairs with the thinking track.
- **A Walk to Remember** (Sparks) — L940.
- **Salt and Saffron, Best of Friends, A God in Every Stone** (Shamsie) — L846, L848–850, L844.
- **Red Birds** (Hanif) — L688.
- **Sand and Foam, The Eye of the Prophet** (Gibran) — L2254, L2998. Prose poetry, not novels — same caveat as The Prophet.
- **Manto Saheb, Bitter Fruit** (Manto) — L752, L754. Short stories, not novels — do not assign as novels; note for a possible stories track.

### Catalogue remainder (lines 0–576) — titles scout 1 read but did NOT put in its table

These are in the catalogue but were not in scout 1's ranked table; the coordinator should triage them (they were outside this scout's assigned range, so they are flagged, not newly verified):

- **The Alchemist** (Coelho) L414–418 (×3) · **The Kite Runner, A Thousand Splendid Suns, And the Mountains Echoed** (Hosseini) L198–206 · **Beloved** (Morrison) L442–444 (one "Photocopy") · **The Godfather** (Puzo) L452 · **The God of Small Things, The Ministry of Utmost Happiness** (Roy) L172, L174 · **A Passage to India** (Forster) L168 · **A Case of Exploding Mangoes, Our Lady of Alice Bhatti** (Hanif) L170, L366 · **The Wandering Falcon** (Jamil Ahmad) L464 · **The Architect's Apprentice, 10 Minutes 38 Seconds in This Strange World** (Shafak) L180–184 · **The Midnight Library** (Haig) L476 · **Gone Girl, Dark Places** (Flynn) L326, L328 · **The Silent Patient, The Maidens** (Michaelides) L42–46 · **The Notebook, Every Breath** (Sparks) L494, L496 · **Verity** (Hoover) L466–470 · **The Return of the Native** (Hardy) L330 · **The Da Vinci Code** is L596 (in this scout's range, tabled above).

### Bonus search-verified full texts found incidentally (not in the catalogue)

- **The Outsider** (Albert Camus, tr. Joseph Laredo) — https://www.scribd.com/document/787219481/Novel-the-Outsider — full text shown in snippet. This is The Stranger in another translation; scout 1 already has The Stranger LISTED (L1088) — this is an additional, search-verified copy.
- **At Fault** (Kate Chopin) — https://www.scribd.com/document/1040030655/At-Fault-a-Novel-By-Kate-Chopin-1st-Pbk-Ed-Cambridge-MA-USA-Massachusetts-1986-The-Green-Street-Press-9780961428518-4f257ec450 — full novel text shown in snippet.
- **The Picture of Dorian Gray** (Oscar Wilde, Electronic Classics Series) — https://www.scribd.com/document/744391276/Dorian-Gray-Text-All-Novel — full text shown in snippet; scout 1 already has it LISTED (L2000) — this is an additional, search-verified copy.

### Titles checked in the catalogue and NOT found there

The Idiot (only "Surrounded by Idiots" L1246), Don Quixote, Les Misérables, East of Eden, The Hunchback of Notre-Dame, The Grapes of Wrath, The Count of Monte Cristo / anything by Dumas, Shantaram, Midnight's Children, Narnia, Dune, Vanity Fair, The Scarlet Letter, Slaughterhouse-Five, Catch-22, The Color Purple, The Namesake, Disgrace, Americanah, War of the Worlds, The Moonstone, The Master and Margarita, Doctor Zhivago, Treasure Island (only a Famous Five false match L2862), Alice's Adventures in Wonderland (only Alice Oseman / Alice Feeney novels), Rebecca by du Maurier (only Rebecca Serle/Yarros/Ross), The Name of the Rose, Dead Souls, The Shadow of the Wind, Blood Meridian, The Goldfinch, The Road by McCarthy (only "The Road to Character" and "The Road Less Traveled"), Mahfouz, Salih / Tayeb, Naguib, Cairo, Gebelawi — none appear in doc 794392185.

## False positives caught (opened or snippet-checked — NOT the novel)

| # | Title | What it actually is | Scribd URL |
|---|---|---|---|
| 1 | The Thief and the Dogs — "Overview" | Study/overview document (plot summary + Q&A), not the novel | https://www.scribd.com/document/486898865/Mahfouz |
| 2 | Palace Walk — "Palace-Walk-Old" | Essay "Patriarchy in 'Palace Walk' Explored", not the novel | https://www.scribd.com/document/317281946/Palace-Walk-Old |
| 3 | Mahfouz / Cairo Trilogy — "Narrating Postcolonial Arab Nations" | Academic criticism (Routledge, Lindsey Moore) that discusses the novels; not the novels | https://www.scribd.com/document/702017182/Lindsey-Moore-Narrating-Postcolonial-Arab-Nations-Egypt-Algeria-Lebanon-Palestine-Routledge-2017 |
| 4 | Children of Gebelawi — "Allegory in Mahfouz's Children of Alley" | Critical article (Saad El-Gabalawy), not the novel | https://www.scribd.com/document/293832743/Allegorical-Significance-of-Naguib-Mahfouz-s-Children-of-Our-Alley |
| 5 | The Thief and the Dogs — NEA Teacher's Guide | Teaching guide (10 lessons about the novel), not the novel | https://www.scribd.com/document/434268655/Naguib-Mahfouz-Sth-00-Thom |

Note: the criticism documents (esp. #3, #4, #5) are genuinely useful as COMPANION reading for the worker assigned the novel — but they must never be the lesson source.

## Best 10 to assign first

Chosen for verification strength + teaching range (Arabic core first, then the strongest listed classics across eras/regions, mix of lengths).

1. **Season of Migration to the North** (Salih) — READABLE, verified full text (opened). The Arabic anchor; Conrad-reversal, doubling, village-vs-London.
2. **The Arabian Nights** (Burton selection) — READABLE, verified full text (opened), 5,561 lines. The frame-story masterclass.
3. **Children of Gebelawi** (Mahfouz) — READABLE (snippet), full contents + chapter text. The Mahfouz anchor; allegory as world-building.
4. **The Prophet** (Gibran) — READABLE (snippet), 49 pp. Short poetic-prose win; imagery + voice.
5. **The Great Gatsby** (Fitzgerald) — LISTED (×2). Imagery + character + the American Dream; short.
6. **Emma** (Austen) — LISTED (×2). Character + dialogue; corrects scout 1's miss.
7. **The Hobbit** (Tolkien) — LISTED. World-building + quest plot; corrects scout 1's miss.
8. **To Kill a Mockingbird** (Lee) — LISTED (×2). Character + moral plot; very teachable.
9. **Brave New World** (Huxley) — LISTED. Dystopian world-building; short and high-impact.
10. **Things Fall Apart** (Achebe) — LISTED. The African anchor; world-building + tragedy.

## Gaps — Arabic classics NOT found on Scribd (via general search)

These seven were NOT found as full-text documents, and none of them appears in the catalogue doc 794392185 either. **This is not proof of absence** — general search indexes Scribd poorly, and scanned uploads often have no searchable text layer. Each needs Scribd's **internal search** in the signed-in reader.

Exact queries for the parent to run in the Scribd reader (signed in as moovb666):

| # | Title | Author | Exact Scribd internal search query |
|---|---|---|---|
| 1 | The Cairo Trilogy (Palace Walk / Palace of Desire / Sugar Street) | Naguib Mahfouz | `Palace Walk Mahfouz` — then `Palace of Desire Mahfouz`, then `Sugar Street Mahfouz` (search each volume separately; also try `Cairo Trilogy Mahfouz`) |
| 2 | The Thief and the Dogs | Naguib Mahfouz | `The Thief and the Dogs Mahfouz` — filter out the "Overview" doc 486898865 and the NEA teacher's guide (both already checked, not the novel) |
| 3 | Midaq Alley | Naguib Mahfouz | `Midaq Alley Mahfouz` (also try Arabic title `Zuqaq al-Midaq`) |
| 4 | Miramar | Naguib Mahfouz | `Miramar Mahfouz` |
| 5 | The Yacoubian Building | Alaa Al Aswany | `Yacoubian Building Aswany` (also try `Imarat Yaqubyan`) |
| 6 | Woman at Point Zero | Nawal El Saadawi | `Woman at Point Zero Saadawi` |
| 7 | The Open Door | Latifa al-Zayyat | `The Open Door Zayyat` (also try `al-Bab al-Maftuh`) |

Also worth one internal-search pass (Arabic / Arab-world novels named in the reading lists found during this scout, not yet checked anywhere):

- **The Map of Love** (Ahdaf Soueif) — `Map of Love Soueif`
- **Granada** (Radwa Ashour) — `Granada Radwa Ashour`
- **Zayni Barakat** (Gamal al-Ghitani) — `Zayni Barakat Ghitani`
- **Azazil** (Yusef Zeidan) — `Azazil Zeidan`
- **Beer in the Snooker Club** (Waguih Ghali) — `Beer in the Snooker Club Ghali`
- **No One Sleeps in Alexandria** (Ibrahim Abdel Meguid) — `No One Sleeps in Alexandria`
- **Moon Over Samarqand** (Mohamed Mansi Qandil) — `Moon Over Samarqand Qandil`
- **Stealth** (Sonallah Ibrahim) — `Stealth Sonallah Ibrahim`
- **God Dies by the Nile** (Nawal El Saadawi) — `God Dies by the Nile Saadawi`
- **The Beginning and the End** (Mahfouz) — `Beginning and the End Mahfouz`
- **Autumn Quail / The Beggar / Adrift on the Nile / The Harafish** (Mahfouz) — one query each with `Mahfouz`
- **The Wedding of Zein / Bandarshah** (Tayeb Salih) — `Wedding of Zein Salih`, `Bandarshah Salih`
- **Memory in the Flesh** (Ahlam Mosteghanemi) — `Memory in the Flesh Mosteghanemi`
- **Girls of Riyadh** (Rajaa Alsanea) — `Girls of Riyadh Alsanea`
- **Chicago** (Alaa Al Aswany) — `Chicago Aswany`

And the scout-1 gaps still outstanding (from NOVELS_SCOUT1.md, unchanged): The Idiot, Don Quixote, Les Misérables, The Hunchback of Notre-Dame, East of Eden — plus The Great Gatsby, The Catcher in the Rye, Heart of Darkness, The Grapes of Wrath, To Kill a Mockingbird, Brave New World, The Count of Monte Cristo, The Three Musketeers, Around the World in Eighty Days, Alice's Adventures in Wonderland — of which **The Great Gatsby, The Catcher in the Rye, Heart of Darkness, To Kill a Mockingbird, Brave New World and Around the World in Eighty Days are now LISTED in the catalogue** (this scout), leaving The Grapes of Wrath, The Count of Monte Cristo, The Three Musketeers and Alice's Adventures in Wonderland still needing internal search.

## Method notes and caveats

- **Scans vs text layer:** the catalogue marks several entries "Photocopy" (e.g. Beloved L442, The Secret History L2384, The Hunger Games L1042). Expect scanned page images readable in the reader but with no selectable text layer — workers must note this in Honesty Notes and budget extra reading time. The Season of Migration copy (934360246) is OCR text but rough (frequent letter errors); the ProQuest copy (787626122, 69 pp) may be cleaner.
- **Abridged / multiple editions:** the catalogue lists multiple editions for many titles (Emma ×2, Gatsby ×2, Mockingbird ×2, Handmaid's Tale ×2, Secret History ×2, Forty Rules of Love ×4, Harry Potter in many editions). Workers must open the actual document and check page count / chapter list before reading, and flag any abridged, children's or "Readings" (study-notes) edition in Honesty Notes. Entries marked "Readings" or "Rehbar" in the catalogue are often study guides, not the novel — treat with suspicion.
- **Arabic vs English editions:** all Arabic classics found here are in ENGLISH translation (Johnson-Davies for Salih, Stewart for Mahfouz, Burton for the Nights, Gibran wrote The Prophet in English). No Arabic-language edition was verified. If the program wants the Pen to learn Arabic prose style itself, the Arabic originals (Mawsim al-hijra, Awlad Haritna, Alf Layla wa Layla) need a separate search — try internal search with the Arabic titles.
- **The Prophet / Sand and Foam / The Broken Wings:** Gibran's works are prose poetry / lyrical novella, not novels in the strict sense. They are assigned as short poetic-prose lessons; do not count them as full novels without the coordinator's say-so.
- **The Arabian Nights is a selection:** doc 639497589 is the Modern Library Burton SELECTION (29 tales). The Gutenberg copy (934655799) is a different, shorter family selection. Neither is the complete 1001 Nights. A worker assigned "Arabian Nights" reads the whole selection in front of them and states exactly which selection in Honesty Notes.
- **In-copyright pattern confirmed:** as scout 1 found, general search reliably surfaces public-domain Gutenberg uploads (Arabian Nights, The Prophet) but almost never the in-copyright novels (all seven missing Arabic titles are in-copyright, as are most of the LISTED titles). The LISTED leads can only be confirmed in the signed-in reader — the catalogue is a list of links, not the books.
- **Useful companion documents (not lesson sources):** Lindsey Moore, *Narrating Postcolonial Arab Nations* (doc 702017182) — full book, analyses the Cairo Trilogy, The Open Door, Miramar, The Yacoubian Building chapter by chapter; Rasheed El-Enany, *Naguib Mahfouz: The Pursuit of Meaning* (doc 660949313) — full critical study; NEA Teacher's Guide to The Thief and the Dogs (doc 434268655). Workers assigned those novels should read the relevant chapters as companions.
- **Discovery aids found:** "1001 Books You Must Read Before You Die" spreadsheet (doc 45754068) and "Global Reading List by Country" (doc 250976755, with a strong Egypt/Arab list) — good seed lists for later scouts.

## Files / sources referenced

- Catalogue: https://www.scribd.com/document/794392185/English-novels
- Arabian Nights (Burton selection): https://www.scribd.com/document/639497589/The-Arabian-Nights-Tales-from-a-Thousand-and-One-Nights-Modern-Library-PDFDrive
- Arabian Nights (Gutenberg #19860): https://www.scribd.com/document/934655799/Pg19860-Images
- Season of Migration to the North: https://www.scribd.com/document/934360246/Season-of-Migration-to-the-North-by-Salih-Tayeb-Z-lib-org (alt: https://www.scribd.com/document/787626122/ProQuestDocuments-2024-08-30)
- Children of Gebelawi: https://www.scribd.com/document/577114488/Children-of-Gebelaawi
- The Prophet: https://www.scribd.com/doc/48789735/Kahlil-Gibran-The-Prophet (also https://www.scribd.com/document/913918267/The-Prophet and https://www.scribd.com/document/47176745/Kahlil-Gibran-The-Prophet)
- The Outsider (Camus, Laredo tr.): https://www.scribd.com/document/787219481/Novel-the-Outsider
- At Fault (Chopin): https://www.scribd.com/document/1040030655/At-Fault-a-Novel-By-Kate-Chopin-1st-Pbk-Ed-Cambridge-MA-USA-Massachusetts-1986-The-Green-Street-Press-9780961428518-4f257ec450
- The Picture of Dorian Gray (Electronic Classics): https://www.scribd.com/document/744391276/Dorian-Gray-Text-All-Novel
- Companion criticism: https://www.scribd.com/document/702017182/Lindsey-Moore-Narrating-Postcolonial-Arab-Nations-Egypt-Algeria-Lebanon-Palestine-Routledge-2017 and https://www.scribd.com/document/660949313/Rashee-El-Enany-Naguib-Mahfouz-the-Pursuit-of-Meaning-Arabic-Thought-and-Culture
- Scout 1 report: ~/workspace/living-pen-build/teach/scribd/NOVELS_SCOUT1.md
