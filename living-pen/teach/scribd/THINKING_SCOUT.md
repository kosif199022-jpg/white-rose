# Wave-2 D4 — Thinking Books Scout (Scribd)

**Date:** 2026-12-02
**Scout:** D4 discovery — thinking, reasoning, decision-making, creativity
**Method:** `browser.search` (site-restricted queries) to find Scribd document pages, then `browser.open` on each document page, fetched **sequentially** with ~10 s pauses. No HTTP 429 encountered during this scout.
**Note on Scribd search pages:** `https://www.scribd.com/search?query=critical+thinking` returns **HTTP 406** in text fetch — Scribd's own search page is NOT usable via text fetch. Discovery therefore relied on general web search, which indexes Scribd document pages well.
**Note on "pages":** the text fetch does not expose Scribd's page count, so the table gives **approximate text lines** (total lines in the fetched document) as the readability measure instead.

## Verdict key
- **READABLE (full book)** — complete book text extractable in the fetch.
- **READABLE (summary)** — a full chapter-by-chapter Bookey-style summary, not the original book text; still rich, teachable material.
- **READABLE (partial)** — real instructional text, but only part of the document is on-topic (compilation / deck).
- **METADATA-ONLY / NOT FOUND** — none encountered in this round (all 11 opened pages had real text).

## Ranked candidates

| Rank | Title | Author | Scribd URL | Verdict | Approx. text lines | Teaching notes |
|---|---|---|---|---|---|---|
| 1 | Predictably Irrational: The Hidden Forces That Shape Our Decisions (Revised & Expanded Edition) | Dan Ariely | https://www.scribd.com/document/530600952/Predictable-Irrationality | READABLE (full book) | ~20,248 | Best single book in this round. 13 chapters, each one experiment-driven bias (relativity, zero cost, social norms, arousal, procrastination, ownership, options, expectations, price, dishonesty). Direct complement to Kahneman: same territory, different experiments, very teachable rules. |
| 2 | Critical Thinking & Logic Mastery: How To Make Smarter Decisions, Conquer Logical Fallacies and Sharpen Your Thinking (3-in-1) | Thinknetic / Shaiel Ben-Ephraim | https://www.scribd.com/document/845107123/Critical-Thinking-Logic-Mastery-How-To-Make-Smarter-Decisions-Conquer-L | READABLE (full book) | ~20,658 | Three books in one: critical-thinking framework, formal + informal logical fallacies, habit-building. The most complete "how to think" manual found; maps cleanly onto rules + exercises. |
| 3 | The Art of Thinking Clearly (Bookey summary) | Rolf Dobelli | https://www.scribd.com/document/1031471836/The-Art-of-Thinking-Clearly-PDF | READABLE (summary) | ~27,582 | All 99 cognitive biases, chapter by chapter, each with summary + example + critical interpretation. The bias catalogue the Pen still lacks; pairs with #1 and #2. Summary, not original text — teach from the bias entries, not as a verbatim book. |
| 4 | Techniques for Creative Thinking | Robert Harris (comp. Charles Cave) | https://www.scribd.com/document/406637852/Techniques-for-Creative-Thinking-Robert-Harris-pdf | READABLE (full text) | ~7,840 | Technique-by-technique creativity manual: random input, problem reversal, 5 Whys, six universal questions, Osborn's Applied Imagination checklist (SCAMPER-style), lateral thinking, Six Thinking Hats summary. The lateral/creative-thinking workhorse. |
| 5 | Clear Thinking (Bookey summary) | Shane Parrish | https://www.scribd.com/document/826941669/Clear-Thinking-PDF | READABLE (summary) | ~8,658 | Farnam Street mental-models approach: the four defaults (emotion, ego, social, inertia), self-accountability / self-knowledge / self-control, safeguards, margin of safety, decision process. Best "decision-making under pressure" source in the round. |
| 6 | Critical Thinking: Proven Strategies To Improve Decision Making Skills, Increase Intuition and Think Smarter | Simon Bradley & Nicole Price | https://www.scribd.com/document/479342082/Critical-Thinking-Proven-Strategies-To-Improve-Decision-Making-Skills-Increase-Intuition-And-Think-Smarter-PDFDrive-pdf | READABLE (full book) | ~3,184 | 15 chapters: inductive/deductive reasoning, group decision-making, questioning, brain exercises. Lighter and more popular than #2, but a complete book with a clean chapter structure. |
| 7 | Edward de Bono and the Mechanism of Mind (Great Minds Series, Vol. 5) | Peter Fritz Walter | https://www.scribd.com/doc/272008044/Edward-de-Bono-and-the-Mechanism-of-Mind | READABLE (full book) | ~3,786 | Biography + de Bono's training concepts (lateral thinking, alternatives, focus, challenge, random entry, provocation & movement, harvesting, Six Hats) + reviews/quotes from The Mechanism of Mind, Serious Creativity, Sur/Petition, Tactics. **CC-BY 4.0, free Scribd edition** — the cleanest-licensed source in the round. |
| 8 | Critical Thinking: 50 Best Strategies to Think Smart and Clear, Get Logical Thinking, and Improve Your Decision Making Skills | Christ Lewis | https://www.scribd.com/document/641443369/Untitled | READABLE (full book) | ~1,996 | 50 short strategies with drills (accept, evaluate, character traits, emotions, groups, perception, problem steps, intellectual standards). Lightweight; good for exercises, weak on depth. Note: document title on Scribd is "Untitled" — search by author/title. |
| 9 | Systematic and Lateral Thinking in Innovation (course unit) | — (EPSM Unit 3) | https://www.scribd.com/document/619276759/EPSM-Unit-3-Innovation-and-Scepticism | READABLE (full text) | ~1,303 | Systematic vs lateral thinking, de Bono's techniques, lateral-thinking exercises (9-dot / Gauss anecdotes), the 4 Ps of innovation, innovator case studies (Fleming, Curie, Dyson). Good supplementary material for the lateral-thinking lesson. |
| 10 | Lateral Thinking in Design and Engineering | Shahzaib Malik (uploader) | https://www.scribd.com/document/753216684/Lateral-Thinking-Design-Nikos | READABLE (partial — slide deck) | ~523 | Slide deck: de Bono definition + applied engineering cases (Citigroup Centre columns, truss/Vierendeel solutions, footbridges). Real content, but a deck, not a book; niche (engineering). Use as applied examples only. |
| 11 | Six Thinking Hats (Method Explained) | Edward de Bono (via study notes) | https://www.scribd.com/document/531745020/Six-Thinking-Hats | READABLE (partial — compilation) | ~3,354 (only ~55 lines on Six Hats) | School study-notes compilation: the Six Hats summary itself is real and clear, but the rest of the doc is unrelated summaries (Sam Horn, Gandhi, Indira Gandhi, Achebe…). Use only for the Six Hats section; the full method is better covered by #4 and #7. |

## Already taught — do NOT re-assign
- **Thinking, Fast and Slow — Daniel Kahneman**: already taught in wave 1 (`teach/thinking/thinking-fast-and-slow.md`). Encountered again in search as several Scribd summary/review docs (e.g. https://www.scribd.com/document/419988518/Thinking-Fast-and-Slow-PDF-Summary-From-Allencheng-com, https://www.scribd.com/document/709706017/1-2-Thinking-Fast-and-Slow, https://www.scribd.com/document/407296723/Babetski-Thinking-Fast-and-Slow-pdf) — not re-listed as new.

## Gaps / not found as Scribd documents this round
- **Thinking in Bets** (Annie Duke), **Nudge** (Thaler & Sunstein), **Superforecasting** (Tetlock & Gardner), **Decisive** (Heath brothers), **Steal Like an Artist** (Austin Kleon), **Creative Confidence** (Kelley brothers), **Creativity, Inc.** (Ed Catmull): searched, but no Scribd document URL surfaced — only book-list pages and non-Scribd sources. Worth a second attempt via Scribd's internal search in the signed-in reader (the parent's browser), since general search does not index all Scribd pages.
- **The Great Mental Models** (Parrish) and **Super Thinking** (Weinberg & McCann): same — no Scribd doc URL found this round.

## Best 5 to assign first
1. **Predictably Irrational** (Ariely) — https://www.scribd.com/document/530600952/Predictable-Irrationality — the flagship: experiment-backed biases, complements Kahneman.
2. **Critical Thinking & Logic Mastery** (Thinknetic) — https://www.scribd.com/document/845107123/Critical-Thinking-Logic-Mastery-How-To-Make-Smarter-Decisions-Conquer-L — the framework + fallacies core.
3. **The Art of Thinking Clearly** (Dobelli, Bookey summary) — https://www.scribd.com/document/1031471836/The-Art-of-Thinking-Clearly-PDF — the 99-bias catalogue.
4. **Techniques for Creative Thinking** (Harris) — https://www.scribd.com/document/406637852/Techniques-for-Creative-Thinking-Robert-Harris-pdf — the lateral/creative techniques manual.
5. **Clear Thinking** (Parrish, Bookey summary) — https://www.scribd.com/document/826941669/Clear-Thinking-PDF — defaults + safeguards + decision process; the mental-models bridge.

## Counts
- Candidates opened and judged: **11**
- READABLE (full book): **6** (#1, #2, #6, #7, #8 + #4 full text)
- READABLE (summary): **2** (#3, #5)
- READABLE (partial): **3** (#9 course unit, #10 deck, #11 compilation)
- METADATA-ONLY: **0**
- NOT FOUND: **0** (of opened pages)
- Rate-limit hits (429): **0**
