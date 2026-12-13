# Wave-2 D4 — Code Books on Scribd: Discovery Scout

**Scout:** Wave-2 D4 (discovery only — no lessons written)
**Date:** 2026-12-02
**Scope:** Python, JavaScript, algorithms & data structures, clean code / software design, AI/ML
**Method:** site-restricted web searches for Scribd documents, then `browser.open` on each
document page, fetched **sequentially with ~10 s pauses**. Verdict per candidate:
**READABLE** = real instructional text visible in the fetched page (line counts are the
total text lines the fetch returned for the document); **METADATA-ONLY** = title/description
only; **NOT FOUND** = dead/missing page.
**Rate limits:** none hit — no HTTP 429 during the whole run (13 document fetches).

## Summary

- Candidates verified: **13**
- **READABLE: 13** — Metadata-only: 0 — Not found: 0
- Every candidate found by search turned out to have a real text layer in the fetch.
  (Caveat: the fetch view truncates long documents, so line counts are a lower bound on
  the full text; one case — Karumanchi — returned an unusually small line total, flagged below.)
- The Scribd search page itself (`scribd.com/search?query=...`) was **not** needed: the
  general web search returned document URLs directly with rich text excerpts, and direct
  document fetches worked throughout.

## Ranked table (by teaching value for the Living Pen)

| # | Title | Author | Pages | Scribd URL | Verdict | Approx. text lines | Teaching notes |
|---|-------|--------|-------|------------|---------|--------------------|----------------|
| 1 | Introduction to Python Programming | OpenStax (Das, Lawson, Mayfield, Norouzi) | ~410 | https://www.scribd.com/document/721542269/Introduction-to-Python-Programming-WEB | READABLE | ~24,600 | **Best single Python foundation.** Peer-reviewed, CC BY 4.0 (freely reusable with attribution). 15 chapters: statements → OOP → recursion → files/exceptions → data science (NumPy/Pandas). Learning objectives + programming practice per section, integrated code runner. Ideal first Python lesson source. |
| 2 | Ultimate Python Programming | Deepali Srivastava (BPB, 2024) | ~700* | https://www.scribd.com/document/777322462/UltimatePythonProgramming-DeepaliSrivastava | READABLE | ~72,000 | **Biggest Python haul.** 21 chapters beginner→advanced (OOP, iterators, generators, decorators, functional programming, context managers). 650+ programs, 900+ practice questions, 5 projects, Python 3.11. Code bundle on GitHub. Best source for code-heavy rules + exercises. |
| 3 | Clean Code Principles and Patterns, 2nd ed. | Petri Silen (Leanpub, 2024) | ~500* | https://www.scribd.com/document/1006005476/Clean-Secure-Code | READABLE | ~51,700 | **Best design/clean-code source.** Architecture principles, SOLID, DDD (strategic + tactical), design patterns (creational/structural/behavioural), microservices, clean architecture. All examples in Python (some JS/TS). Directly feeds "professional code writer" goal. |
| 4 | Data Structures and Algorithms Made Easy | Narasimha Karumanchi (2017) | ~430* | https://www.scribd.com/document/1035158324/Data-Structures-and-Algorithms-Narasimha-Karumanchi | READABLE | ~2,700 ⚠️ | **Core algorithms source.** ~700 algorithmic problems with multiple solutions at decreasing complexity; analysis, recursion, lists, trees, heaps, graphs, sorting, hashing, DP, greedy, complexity classes. ⚠️ Fetch returned only ~2,700 lines (vs. 20–70k for peers) — text is real and readable, but the fetch may have truncated; the in-browser reader should be re-checked before assigning, or use it alongside #6. |
| 5 | The JS Handbook | Flavio Copes (updated Aug 2022) | ~150* | https://www.scribd.com/document/753915651/The-JS-Handbook | READABLE | ~2,300 | **Best compact JS foundation.** 25 short chapters: syntax → types → functions → objects/classes → async/promises. Clear, plain-English, code-first. Small enough to teach in one lesson round; pairs well with #9/#10 for depth. |
| 6 | Mastering Algorithms: A Systematic Approach to Data Structures and Problem-Solving | Rahul Bhandari & Om Prakash Suthar (BPB, 2025) | ~450* | https://www.scribd.com/document/899826020/Mastering-Algorithms-a-Systematic-Approach-to-Data-Structures-And | READABLE | ~34,200 | **Newest algorithms book (2025).** 12 units: performance analysis, data structures review, sorting, searching, divide & conquer, greedy, DP, backtracking, branch & bound, graphs, complexity, advanced algorithms + interview FAQ. Good fallback/partner for #4. |
| 7 | Python Code for Artificial Intelligence: Foundations of Computational Agents, v0.8.3 | David L. Poole & Alan K. Mackworth (2020) | ~225 | https://www.scribd.com/document/551118359/Artificial-Intelligence-With-Python | READABLE | ~17,100 | **Best AI/ML source.** Agents, search (incl. A*), CSPs, logic/proofs, planning, supervised ML, deep nets, uncertainty, MDPs, reinforcement learning, relational learning. All code CC BY-NC-SA and downloadable. Bridges Python → thinking/AI. Note: an older v0.7.1 copy also exists (doc 400731378) — use v0.8.3. |
| 8 | Learning Python by Building Games | Sachin Kafle (Packt, 2019) | ~470 | https://www.scribd.com/document/550570397/Learning-Python-by-Building-Games | READABLE | ~30,100 | **Project-based Python.** Tic-tac-toe → snake (curses/turtle/Pygame) → Pymunk/Angry-Birds-style physics → game AI bot. Teaches OOP, data structures, decorators, data model via building games. Great for "code that does something visible" lessons; overlaps nicely with the drawing/animation side of the Pen. |
| 9 | Mastering JavaScript: A Complete Guide | Dhanian (2025) | ~350* | https://www.scribd.com/document/936972591/Mastering-JavaScript-From-Beginner-to-Advanced-1 | READABLE | ~10,800 | **Fullest modern JS book.** Beginner→advanced: fundamentals, closures, DOM, events, async, APIs, Node, plus 15 chapters of projects (calculator, to-do, weather app, e-commerce cart, chat app) and a clean-code chapter. 2025, ES6+. |
| 10 | The JavaScript Development Workbook | Mark Lassoff (Framework Tech Media, 2023) | ~190 | https://www.scribd.com/document/673306080/The-JavaScript-Workbook-Download-Edition | READABLE | ~11,100 | **Exercise-heavy JS.** Practice-based: dozens of coding exercises with solutions, FAQs and "critical points" per section; DOM, async/fetch, Node/npm, Webpack/Babel, React intro, Jest/Mocha, 9 projects. Best JS source for exercises. (Minor OCR noise in the first lines of the fetch; body text is clean.) |
| 11 | Implementing the Clean Architecture | Sebastian Buczyński | 239 | https://www.scribd.com/document/697431419/1 | READABLE | ~11,100 | **Advanced software design in Python.** Supplement to Uncle Bob's Clean Architecture: use cases, DI/IoC, CQRS, event sourcing, modularity, testing strategy, legacy migration. Intermediate/senior level — assign after #3, not before. |
| 12 | Introductory Guide to Python Programming (100 Page Python Intro), v1.2 | Sundeep Agarwal | ~110 | https://www.scribd.com/document/687109801/100-page-python-intro | READABLE | ~7,400 | **Fast Python reference.** CC BY-NC-SA 4.0, code under MIT. Aimed at people who already know another language; REPL-driven, all programs on GitHub. Best as a quick second pass / reference, not a first book. |
| 13 | Python for Absolute Beginners | Oliver Theobald (2021) | ~200* | https://www.scribd.com/document/698090548/2021-Python-for-Absolute-Beginners | READABLE | ~4,200 | **Gentlest Python intro.** Jupyter-based, hands-on, quizzes + video resources; basics → OOP → Pandas. Short and friendly; good warm-up lesson, but less depth than #1/#2. |

\* Page counts marked with an asterisk are estimates (not stated in the fetched text).

## Best 5 to assign first

1. **Introduction to Python Programming (OpenStax)** — https://www.scribd.com/document/721542269/Introduction-to-Python-Programming-WEB — CC BY, complete beginner→data-science spine; the safest, most reusable first assignment.
2. **Ultimate Python Programming (Srivastava)** — https://www.scribd.com/document/777322462/UltimatePythonProgramming-DeepaliSrivastava — the code volume: 650+ programs and 900+ questions for rules + executable examples.
3. **Clean Code Principles and Patterns (Silen)** — https://www.scribd.com/document/1006005476/Clean-Secure-Code — the design brain: SOLID, architecture, patterns, all in Python.
4. **Data Structures and Algorithms Made Easy (Karumanchi)** — https://www.scribd.com/document/1035158324/Data-Structures-and-Algorithms-Narasimha-Karumanchi — the algorithms core (~700 solved problems); re-verify full text in the reader first (see ⚠️ above), with Mastering Algorithms (#6) as backup.
5. **The JS Handbook (Copes)** — https://www.scribd.com/document/753915651/The-JS-Handbook — the JavaScript foundation, compact enough to complete fast, then follow with Mastering JavaScript (#9) and the Workbook (#10).

## Suggested assignment order (teaching pipeline)

1. Python spine: #1 → #2 (foundations + volume)
2. Thinking spine: #4 + #6 (algorithms) in parallel with #3 (design)
3. JavaScript spine: #5 → #9 → #10 (foundation → depth → exercises)
4. Advanced: #11 (clean architecture), #8 (games/projects), #7 (AI/ML)
5. Reference/quick: #12, #13 as warm-up or refresher material

## Also found (not individually verified — candidates for a follow-up scout)

- **Essential JavaScript for React/Redux** (Tomy Jaya) — https://www.scribd.com/document/436167513/the-minimum-javascript-you-should-know — short pocket book, JS subtleties for React devs.
- **The Ultimate JavaScript Handbook** (Flavio Copes) — https://www.scribd.com/document/622692917/The-Ultimate-JavaScript-Handbook — likely a duplicate/earlier copy of #5.
- **JavaScript Basics for Beginners Guide** — https://www.scribd.com/document/699768502/JavaScript-For-Beginners — another Copes handbook copy.
- **Learn JavaScript in a Day** (Acodemy, 2015) — https://www.scribd.com/document/321434797/Learn-Javascript-in-a-DAY — dated, low priority.
- **24 Patterns for Clean Code** (Robert Beisert, 2016) — https://www.scribd.com/document/458101416/24-Patterns-for-Clean-Code-Techniques-for-Faster-Safer-Code-with-Minimal-Debugging-pdf — C-flavoured clean-code patterns.
- **Clean Code Principles and Practices** (Boja/Iancu/Zamfiroiu, 55 pp deck) — https://www.scribd.com/document/718501229/Clean-Code-v2017-En — slide deck, not a book.
- **Comprehensive Data Structures and Algorithms in Java** (Srivastava & Srivastava, 2026) — https://www.scribd.com/document/931735148/Srivastava-S-Comprehensive-Data-Structures-and-Algorithms-in-Java-2026 — 500+ code samples, Java flavour.
- **Algorithms + Data Structures = Programs** (Niklaus Wirth, 1976) — https://www.scribd.com/document/842596610/Prentice-Hall-Series-in-Automatic-Computation-Niklaus-Wirth-Algorithms-Data-Structures-Programs-Prentice-Hall-1976 — classic, scanned (OCR text present in search excerpts).
- **Learn Autonomous Programming with Python** (Varun P Divadkar, BPB 2024) — https://www.scribd.com/document/849159976/Learn-Autonomous-Programming-with-Python-Utilize-Python-s-capabilities-in-artificial-intelligence-machine-learning-deep-P-Divadkar-Varun-Z-Li — Python + AI/ML/DL/RPA.
- **Python Machine Learning: The Ultimate Beginner's Guide** (Mark Reed, 2020) — https://www.scribd.com/document/566674793/Python-Machine-Learning-The-Ultimate-Beginners-Gui — scikit-learn/TensorFlow beginner book.
- **Machine Learning in Trading** (Shah & Pachanekar, QuantInsti) — https://www.scribd.com/document/704694132/Machine-Learning-Trading-Book-2 — applied ML, niche.
- **Programming with Python and Its Applications to Physical Systems** (M. Shubhakanta Singh, CRC 2024) — https://www.scribd.com/document/657663850/Singh-S-Programming-With-Python-and-Its-Applications-to-Physical-Systems-2023 — Python + computational physics.
- **Learn Python Programming Quickly** (Chris Ford, 2021) — https://www.scribd.com/document/701165812/Chris-Ford-Learn-Python-Programming-Quickly-2021 — beginner crash course.

## Notes for the teaching coordinator

- **Licences worth noting:** #1 is CC BY 4.0 and #12 is CC BY-NC-SA (code MIT) — the most reusable. #7's code is CC BY-NC-SA. The rest are standard commercial books on Scribd; teach from them in our own words, as in Wave 1.
- **No Scribd search-page test was run** — direct document fetches worked, so it wasn't needed. If a future scout needs Scribd's internal search, test `https://www.scribd.com/search?query=...` in the signed-in browser (Wave-1 finding: internal search works in the reader).
- **No 429s** in this run, but keep the sequential + pause discipline — 13 fetches over ~4 minutes stayed clean.
