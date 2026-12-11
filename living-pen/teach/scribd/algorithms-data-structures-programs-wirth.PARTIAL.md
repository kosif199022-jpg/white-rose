# Lesson — Algorithms + Data Structures = Programs (Niklaus Wirth, 1976)

**Source:** Niklaus Wirth, *Algorithms + Data Structures = Programs*,
Prentice-Hall Series in Automatic Computation, Prentice-Hall, 1976.
ISBN 0-13-022418-9. Scribd document 842596610:
https://www.scribd.com/document/842596610/Prentice-Hall-Series-in-Automatic-Computation-Niklaus-Wirth-Algorithms-Data-Structures-Programs-Prentice-Hall-1976

**Wirth's thesis, in one line:** a program is an algorithm acting on a
data structure, and the two cannot be designed separately — the choice
of structure drives the choice of algorithm, and vice versa.

**What this lesson is:** a teaching of Wirth's *framing* — stepwise
refinement, data-first design, types, invariants, recursion as a
generalisation of repetition — grounded in the parts of the book actually
read (see Honesty Notes). It deliberately does **not** duplicate the
Karumanchi / Mastering Algorithms lessons (other workers): no generic
sorting-method catalogue, no interview-style algorithm list. Sorting,
recursion, trees, hashing and compilers appear here only as Wirth
*frames* them — as consequences of a data-structure decision.

**Code:** `wirth_ch1.py` (same directory) — every program below is
re-implemented in modern Python from Wirth's Pascal originals and was
actually run; see the verified output in the CODE section.

---

## RULES

### A. The equation itself — data first, algorithm second

1. **Algorithms + Data Structures = Programs.** Never design one half
   in isolation. A program is a concrete formulation of an abstract
   algorithm applied to a particular representation of data; change the
   representation and the algorithm must change with it.
2. **Data precede algorithms.** You must have objects before you can
   perform operations on them. Start a design by asking what the data
   *are* — what abstraction of reality they represent — before asking
   what steps to perform on them.
3. **Decisions about structuring data cannot be made without knowledge
   of the algorithms applied to the data — and vice versa.** Wirth
   (following Hoare) states this as a two-way dependence, not a slogan:
   the structure and choice of algorithms often strongly depend on the
   structure of the underlying data. If you pick a structure first and
   only later discover the operations, expect to redesign.
4. **An abstraction is a simplification.** Data represent a *selected*
   set of facts about the real world — the set considered relevant to the
   problem. A personnel file records name and salary, not hair colour.
   Choosing the abstraction is the first design decision, and it must be
   guided by the problem to be solved, not by what is easy to store.
5. **Representation is a chain of decisions at several levels.** For a
   position: Cartesian vs polar coordinates (problem level), then
   floating-point fraction/exponent (language level), then binary digits
   (machine level). Early decisions are governed by the problem, later
   ones by the tool. Do not let a low-level decision leak upward: the
   programmer should not have to decide number representation or storage
   device characteristics.
6. **Judge a representation by the operations on it.** Tally marks make
   addition trivial and multiplication painful; Arabic numerals reverse
   the trade-off. There is no best representation in the abstract — only
   a best representation *for the operations you will actually perform*.
   This is the same test as Rule 3, applied concretely: list the
   operations first, then score representations against them.

### B. Types — the compiler as a proof assistant

7. **Every constant, variable, expression and function is of a certain
   type, and the type is declared before use.** A type is the set of
   values a thing may assume. Declaring it up front is not bureaucracy:
   it lets the compiler choose storage, avoid dynamic allocation, and —
   most importantly — *check legality without executing the program*.
8. **A type error caught by the compiler is a bug prevented.** Assigning
   a Boolean to a real variable, or applying arithmetic to an enumerated
   type such as `sex` or `rank`, is detectable from the text alone. That
   redundancy in the program text is the primary advantage of a good
   high-level language over machine code.
9. **Use enumerated types instead of magic integers.** `d := Sunday`
   and `r := major` say what they mean; `d := 7` and `r := 6` say
   nothing, and they invite nonsense such as adding two ranks together.
   Naming the values is a design act, not a cosmetic one.
10. **Build new types from old ones; the ultimate components must be
    atomic.** Structured types are conglomerates of constituent types,
    nested to any depth, but the hierarchy must bottom out in primitive,
    unstructured types (enumeration, numbers, logical values). If you
    cannot name the atoms, the structure is not yet understood.
11. **Cardinality is a design number, not trivia.** The number of
    distinct values of a type measures the storage a variable needs.
    For a record (Cartesian product) cardinalities *multiply*; for a
    variant record (union) they *add*. Compute them when choosing
    between two representations — a record with many impossible
    combinations is paying storage for values that can never legally
    occur.

### C. The fundamental structures — array, record, set, sequence

12. **There are only a few fundamental structures, and everything else
    is built from them.** Wirth's molecules: the **array** (fixed size,
    computable selectors), the **record** (named selectors, mixed
    constituent types), the **set**, and the **sequence/file**. Lists,
    trees and graphs are "advanced" structures, dynamically generated
    during execution — they are the subject of Chapter 4, not Chapter 1.
13. **Array vs record is a selector trade-off, not a size trade-off.**
    Both are random-access. The record is more general (constituents may
    differ in type); the array is more flexible (its selectors are
    computable expressions, not fixed identifiers). Pick by how you need
    to *select* components: by computed index, or by name?
14. **A record type does not mirror reality — it only approximates it.**
    Wirth's `Date` type admits (31, 4, 1973) and (29, 2, 1815), days
    that never occurred. The type is "close enough for practical
    purposes"; it is the *programmer's* responsibility to ensure
    meaningless values never occur during execution. Never trust a type
    to enforce a fact it was never told.
15. **When one thing has several shapes, use a variant record with a
    tag field — and always check the tag before touching a variant
    field.** A `Coordinate` is Cartesian `(x, y)` *or* polar `(r, θ)`,
    told apart by `kind`. The tag is what makes the union safe; reading
    `x` when `kind = polar` is a category error, not a data error. (In
    modern terms: a tagged union / sum type, not a bare union.)
16. **A set is the right structure when membership and combination are
    the operations.** Wirth's timetable example builds conflict sets
    with union (`+`) and tests membership (`in`) — no loops over
    elements, no index arithmetic. If your algorithm keeps asking "is
    this in that collection?" and "what is in both / either?", reach for
    a set before reaching for a list.

### D. Stepwise refinement and invariants — how programs are actually built

17. **Develop programs by stepwise refinement, and show the snapshots.**
    Wirth's method (from his 1971 paper of the same name): start from a
    vague statement — "session := next suitable selection" — and refine
    it step by step until it is executable. Each refinement replaces one
    abstract step by concrete ones; data representation is refined *in
    step with* the algorithm. A finished program with no visible
    refinement history hides how it was found — and is harder to trust.
18. **State the loop invariant, and check it.** For linear search the
    invariant is `a[j] ≠ x for j < i`; for binary search, "if x is
    present it lies in `a[lo..hi]`"; for counting, `count = C(i)`, the
    number of qualifying elements among the first `i`. The invariant is
    what makes the loop *provably* correct, not merely tested. Write it
    in a comment (or an assert) before you write the loop body.
19. **A sentinel is a legitimate design move: change the data so the
    algorithm gets simpler.** Posting `x` at the end of the array (1.16)
    removes one termination test from the search loop. One extra slot
    buys a simpler, faster loop. The general lesson: you are allowed to
    reshape the data structure to simplify the algorithm — that is the
    equation working in your favour.
20. **Recursion is a generalisation of repetition — use it where the
    *data* are recursive, not where iteration would do.** Wirth's
    warning: most tutorials exemplify recursion with cases where simple
    iteration would suffice. Recursion earns its place where the problem
    has a naturally recursive formulation (backtracking, recursively
    defined data such as trees and languages) and iteration would be
    obscure and cumbersome. If the loop is clear, the loop wins.
21. **Sorting is the ideal teaching vehicle — because it is one problem
    with many data-dependent answers.** Wirth devotes a whole chapter to
    sorting not because sorting is the goal, but because the *same*
    purpose served by many methods, compared by analysis, teaches
    method choice; and because internal (array) vs external (file)
    sorting exhibits "the crucial influence of data representation on
    the choice of applicable algorithms and on their complexity." When
    comparing algorithms, compare them on the same data representation —
    or say explicitly that the representation changed.
22. **Programs are a constructive art; there is no recipe.** "The belief
    that [programming] could ever be condensed into a sort of pure
    'recipe teaching' is mistaken." What can be taught is master
    examples, carefully selected and presented — and the discipline of
    *reading* programs, not only writing them. Study long programs in
    full: "in programming, the devil hides in the details," and a
    principle without its final, runnable program is "dishonest to the
    engineering practitioner."

---

## KNOWLEDGE

- **The book's architecture (from the contents, read in full).**
  Ch. 1 Fundamental Data Structures · Ch. 2 Sorting (arrays, then
  sequential files; straight insertion/selection/exchange, diminishing
  increment, tree sort, partition sort, median, merging, polyphase) ·
  Ch. 3 Recursive Algorithms (when *not* to use recursion, backtracking,
  eight queens, stable marriage, optimal selection) · Ch. 4 Dynamic
  Information Structures (recursive types, pointers, lists, topological
  sorting, trees, balanced trees, B-trees, hashing/key transformation) ·
  Ch. 5 Language Structures and Compilers (syntax graphs, parsers,
  PL/0, error recovery, code generation). Appendices: ASCII, Pascal
  syntax diagrams, subject index, index of programs.
- **Intellectual lineage (Preface).** Dijkstra ("Notes on Structured
  Programming") and Hoare ("Axiomatic Basis of Computer Programming",
  "Notes on Data Structuring") are credited as the founders of
  programming as a scientific discipline; Pascal is Wirth's compromise
  notation — machine-executable yet machine-independent enough to teach
  in. The book condenses ETH Zürich courses.
- **Fundamental vs advanced structures.** Fundamental structures
  (array, record, set, sequence) change value but never structure, so
  their storage size is constant. Advanced structures (lists, trees,
  graphs) change value *and* structure during execution and need
  pointers/references — hence Chapter 4 is "programming with pointers".
  The sequential file is a hybrid: its length varies, but trivially.
- **Binary search costs ⌈log₂(n+1)⌉ comparisons** (Wirth §1.6); linear
  search costs up to n. The speedup is bought entirely by the data
  being *ordered* — representation again.
- **The scanner (Program 1.2).** A tokeniser built on character *sets*:
  skip blanks; letters start an identifier, digits a number, other
  characters map through a symbol table `S`. Using sets makes the
  scanner independent of the ordering of the underlying character set —
  a small example of representation-independence.
- **The timetable ( §1.9).** A two-phase design: first a *data
  reduction* (registrations → conflict sets by union), then a greedy
  construction (repeatedly pick a non-conflicting session and subtract
  it from `remaining`). The sets do the work; the loop is trivial.
- **The Voltaire "Declaration" (p. xv).** Euler confesses he will "no
  more compute sixty pages (of output) for a result that one can deduce
  in ten lines after some careful deliberations" — and will "spend a
  quarter of an hour before to think which principles (of computation)
  shall be most appropriate." Wirth's epigraph for the whole book:
  think before computing.
- **What this lesson does not claim about Chapters 2–5.** Their
  *contents* were read (titles, section numbers, page numbers); their
  *bodies* were not available in the fetched text (see Honesty Notes).
  Rules 20–21 therefore state Wirth's framing of recursion and sorting
  as given in the Preface and contents, not the detailed algorithms.

---

## CODE

All code is in `wirth_ch1.py` (same directory), re-implemented in Python
from Wirth's Pascal. Run it with `python3 wirth_ch1.py`.

**Verified output (run 2026-12-02, Python 3.12.3):**

```text
search: linear/sentinel/binary OK; binary_search(19998) = 9999
powers of 2: ['0.5', '0.25', '0.125', '0.0625', '0.03125', '0.015625',
  '0.0078125', '0.00390625', '0.001953125', '0.0009765625']
records: count_single_females = 2; polar(5, atan2(4,3)) -> cartesian (3, 4) OK
scanner: [('identifier', 'count'), ('symbol', ':'), ('symbol', '='),
  ('identifier', 'count'), ('symbol', '+'), ('number', 1)]
timetable conflict sets: {1: [1, 2, 3, 4], 2: [1, 2, 3], 3: [1, 2, 3, 4], 4: [1, 3, 4]}
timetable sessions: [[1], [2, 4], [3]]
ALL WIRTH CH.1 CHECKS PASSED
```

Cross-checks also run: the powers match 2⁻ᵏ to within 1e-15, and binary
search finds 19998 in a 10,000-element list (logarithmic, not linear).

What the script contains, mapped to the book:

| Function | Book reference | What it proves |
|---|---|---|
| `linear_search` | (1.15) | invariant `a[j] ≠ x, j < i`, asserted each step |
| `sentinel_search` | (1.16) | one termination test; absent ⇔ index past the end |
| `binary_search` | (1.17) | bisection; ≤ ⌈log₂(n+1)⌉ comparisons |
| `negative_powers_of_two` | Program 1.1 | digit array halved each round; output matches Wirth's printed `.5, .25, .125, …` exactly |
| `Person` / `count_single_females` | §1.7, (1.22)–(1.23) | record as Cartesian product; counting invariant `count = C(i)` asserted |
| `Coordinate` | §1.8 | variant record with tag field; polar (5, atan2(4,3)) ↔ Cartesian (3, 4) |
| `scan` | Program 1.2 (simplified) | identifiers / numbers / symbols from character sets |
| `conflict_sets` / `timetable` | (1.28)–(1.29) | set union builds conflicts; greedy sessions schedule every course once, with no conflicting pair in a session |

Deliberate simplifications (not hidden): the scanner omits Wirth's
two-character symbols (`<=`, `:=`, `>=`) look-ahead detail in favour of
single-character tokens, and the timetable's "next suitable selection"
is a deterministic greedy choice (smallest candidate first) rather than
Wirth's unspecified selection. Both are noted here so the code is not
mistaken for a literal transcription.

---

## EXERCISES

1. **Sentinel, measured.** Time `linear_search` vs `sentinel_search`
   on a 1,000,000-element list with the target absent. Explain, from the
   loop bodies, why the sentinel version wins — and why the win is
   small in Python but large in Wirth's Pascal. When would you *not*
   use a sentinel?
2. **Invariant as assert.** Rewrite `binary_search` with the invariant
   "if x is present, it lies in `a[lo..hi]`" as an `assert` at the top
   of each iteration (you will need a helper that checks membership in
   the slice). Run it on 100 random sorted lists. What breaks if you
   write `lo = k` instead of `lo = k + 1`?
3. **Illegal dates.** Wirth's `Date` admits (31, 4, 1973). Add a
   validation function `valid_date(d)` (month lengths, leap years) and a
   constructor that refuses illegal dates. Where should the check live —
   in the type, in the constructor, or at every use site? Defend your
   answer with Rule 14.
4. **Cardinality arithmetic.** A `Person` record has name (26³ possible
   3-letter codes), birthdate (31 × 12 × 2000 as Wirth defines it),
   sex (2), marital status (4). Compute its cardinality. Then compute
   it for the variant `Person` of §1.8 (male: weight + bearded; female:
   3 measurements) and show where the product becomes a sum.
5. **Array vs record, decided by operations.** You must store 10,000
   chess positions, each with 64 squares. Operation set A: "give me
   square (file, rank)". Operation set B: "give me the king's square".
   Design a representation for each set and argue which of Wirth's
   fundamental structures fits, using Rule 6 and Rule 13.
6. **Stepwise refinement, on paper.** Take the vague statement
   "timetable := a conflict-free schedule" and refine it in three
   snapshots à la Wirth §1.9 — first the data reduction, then the
   session loop, then the candidate test — writing the invariant of
   each loop. Compare your third snapshot with `timetable()` in
   `wirth_ch1.py`.
7. **Variant record in your language.** Re-implement `Coordinate` in a
   language with real sum types (e.g. Rust `enum`, TypeScript union,
   Python `dataclass` + `Literal` tag). Show what the compiler now
   forbids that Wirth's Pascal tag field only *asked* you to check
   (Rule 15). What did Wirth lose by having only a tag, not a sum type?
8. **Scanner extension.** Extend `scan()` to recognise `:=`, `<=`,
   `>=` as single symbols (Wirth's two-character look-ahead) and
   string literals `'...'` . Write tests. Then explain why Wirth built
   the scanner on *sets* of characters rather than on ranges or
   comparisons.
9. **Recursion vs iteration (Rule 20).** Implement factorial both ways
   and the eight-queens backtracking search (Ch. 3, §3.5 — contents
   only) recursively. For each, state in one sentence why recursion is
   or is not the natural formulation. (Do not claim the queens
   implementation is Wirth's: his body text was not read.)
10. **The Euler quarter-hour.** Pick a program you wrote recently that
    took >1 hour to debug. Reconstruct, honestly, what a 15-minute
    "which principles shall be most appropriate" pause (Voltaire's
    Declaration) would have changed: which representation decision, made
    earlier, would have removed the bug class entirely? Write it up in
    five lines.

---

## HONESTY NOTES

- **Verified by a direct open (2026-12-02):** Scribd document 842596610
  returned real, selectable OCR text — not metadata-only. One
  `browser.open` fetch, read sequentially in four chunks (lines 0–1954).
  No thumbnail route was needed; no HTTP 429 was encountered.
- **Actually read, in full:** title page and publication data; the
  complete Contents (Ch. 1–5, appendices, indexes, with section titles
  and page numbers); the complete Preface (pp. x–xvi, including the
  Dijkstra/Hoare lineage, stepwise refinement, and the Pascal rationale);
  the Voltaire "Declaration" (p. xv); Chapter 1 §§1.1–1.9 (pp. 1–27):
  introduction and abstraction, the concept of data type, primitive
  types, arrays (linear/sentinel/binary search, Program 1.1 powers of
  2), records, variant records, the set structure (scanner Program 1.2,
  timetable conflict sets). OCR is noisy in places (garbled formulas
  and Pascal fragments), so no rule above depends on a garbled line.
- **Read only as titles (contents page):** Chapters 2–5. Their section
  titles and Wirth's Preface summaries of them are used for framing
  (Rules 20–21, Knowledge section); no sorting, recursion, tree,
  hashing or compiler algorithm in this lesson is presented as read in
  detail. The eight-queens exercise (Ex. 9) is explicitly flagged as
  contents-only.
- **Not read:** the fetched text ends mid-sentence at line 1954, in the
  middle of the timetable elaboration (§1.9, p. ~27). The remaining
  ~340 pages of the book were not available through this fetch. Nothing
  in this lesson is invented from them.
- **Attribution and copying:** all rules and explanations are paraphrase
  in our own words. Short phrases that are Wirth's own ("Algorithms +
  Data Structures = Programs", "the devil hides in the details") are
  quoted as such. No extended verbatim copying. The Pascal programs
  are re-implemented in Python, not transcribed.
- **Scope note:** this lesson covers Wirth's *framing* (data-first
  design, types, refinement, invariants). It is not a substitute for
  the Karumanchi / Mastering Algorithms lessons, which cover algorithm
  catalogues; overlap was avoided by design.
