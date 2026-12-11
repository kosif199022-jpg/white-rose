# Lesson — Lateral Thinking in Design and Engineering

**Source:** "Lateral Thinking in Design and Engineering" — slide deck
presented 20/01/2014 (University of Portsmouth context), uploaded to
Scribd by Shahzaib Malik.
**Scribd:** https://www.scribd.com/document/753216684/Lateral-Thinking-Design-Nikos
**Status:** slide deck, NOT a book. See HONESTY NOTES below.
**Use:** applied examples only — lateral thinking applied to structural
engineering cases. All rules below are paraphrased in our own words;
short phrases from the deck are not reproduced at length.

---

## RULES

1. **Define lateral thinking before you use it.** Solving a problem
   through an indirect, creative approach — reasoning that is not
   immediately obvious and ideas not obtainable by traditional
   step-by-step logic alone (de Bono, 1967). In engineering it means
   using available technology in a novel way to design and build more
   efficiently — not inventing new materials.
2. **Judge a wild idea by its mechanism, not its strangeness.** De Bono's
   Marmite-for-the-Middle-East proposal (zinc deficiency → aggression →
   distribute a zinc-rich food) was condemned, but the lesson is the
   method: find a causal chain nobody else is looking at, then test it.
   A lateral idea earns its hearing from its chain of reasons, and dies
   if the chain breaks.
3. **Ban the exotic-material escape hatch.** When a problem looks
   unsolvable, forbid "Unobtanium / Superexpensium" — exotic concrete,
   steel or other premium grades. Forcing the solution to come from
   ordinary materials and known technology is what makes the thinking
   lateral instead of expensive.
4. **Name the problem precisely before solving it.** Step 1 of the deck's
   method: state the exact obstruction — e.g. "a regular pattern of
   column support cannot be enforced" over a road or an existing
   building — not "the site is difficult".
5. **Find where the problem occurs naturally.** Step 2: ask where else
   this same difficulty is normal. A building that cannot have columns
   in the middle is, structurally, a bridge — and bridge designers
   already solve "great spans between supports" every day.
6. **Import the mature solution from the other field.** Step 3–4:
   list the existing solutions to the natural version of the problem
   (cable-stayed, suspended, girder, cantilever, arch, inverted arch)
   and pick the family that fits — here, girder/truss systems.
   Lateral thinking is often just disciplined borrowing.
7. **Know the truss bargain.** Trusses beat frames on efficiency, span
   large openings, are light and stiff — but one failed member can fail
   the whole system, diagonals block clear space, and thin members give
   poor fire resistance. Take the bargain only with eyes open.
8. **Depth is the cheapest strength — until it isn't.** A truss works
   better with every increase in overall depth (chord force ≈ moment /
   depth), but depths over ~1.5 m are hard to fit as horizontal elements
   inside a building. When the efficient answer does not fit the
   building, change the geometry, not the physics (Rule 9).
9. **Use the full floor height as the structure.** Instead of shrinking
   the truss with 3D tricks and complicated elements, put the top chord
   under one floor slab and the bottom chord under the next — the whole
   storey becomes the girder. The cost is the diagonals, which restrict
   the architecture; the answer to that cost is Rule 10.
10. **When diagonals are the problem, delete them — and pay the joint
    price.** A Vierendeel girder has verticals and horizontals only, no
    diagonals, so it imposes no architectural constraint. The price: its
    joints must be fixed (moment-resisting) rather than pinned, because
    without diagonals shear is carried by bending, not axial action.
    Every simplification moves the difficulty somewhere else; name
    where it moved.
11. **Always optimise against the brief's constraints, and no further.**
    "Look for the best possible solution according to the brief's
    constraints. DO NOT overcomplicate your designs. Unlike Gaudi, you
    have both a budget and a time limit." The brief — not novelty — is
    the judge.
12. **Respect the constraint you did not choose.** Citigroup Centre
    (New York): St. Peter's Lutheran Church occupied the NW corner and
    would only allow demolition if the new church stood on the same
    corner with no columns through it and no connection to the tower.
    The answer was to move the columns from the corners to the middle
    of each facade, over an augmented superstructure carrying the upper
    loads around the church. The immovable constraint became the design.
13. **Design for the people, not just the loads.** Functionality means
    occupancy, not only structure: the Empire State Building was
    planned so occupants are always within ~10 m of a window, with 73
    elevators at 180–430 m/min; the Commerzbank tower puts indoor
    gardens opposite the offices. Comfort and use are design loads too.
14. **Treat lateral movement as a comfort problem, not only a strength
    problem.** Skyscrapers can sway several metres without damage, but
    the sway makes occupants ill. Increase stiffness, or add passive,
    semi-active or active damping — and check the resulting
    acceleration against a comfort limit, not just the stress.
15. **Use materials the way they want to be used.** Concrete in
    compression, steel/FRP in tension; do not underestimate wood and
    glass when properly detailed. Good design complements its
    surroundings (urban or rural), makes use of the chosen material's
    strengths, and borrows established ideas (e.g. box-girder) before
    inventing new ones.
16. **Be brave, but keep it real.** Pushing boundaries can produce
    unexpected behaviour — Tacoma Narrows, the Millennium Bridge. Great
    structures came from innovative engineering with ordinary materials,
    not exotic ones. Innovate simply, and judge the result against every
    aspect of the brief.

---

## KNOWLEDGE

- **De Bono's definition (1967):** lateral thinking = solving problems
  through an indirect and creative approach, using reasoning that is not
  immediately obvious, involving ideas not obtainable by traditional
  step-by-step logic.
- **The deck's 7-step method:** (1) identify the problem; (2) find its
  "natural" occurrence (where else does this problem live?); (3) list
  existing solutions there; (4) pick a solution family; (5) apply it in
  buildings (trusses); (6) incrementally improve it (use full floor
  height); (7) resolve the new constraint it creates (Vierendeel).
- **Truss types named:** Warren, Warren with verticals, Pratt, K-truss.
  Materials: steel, timber.
- **Truss vs frame:** trusses are more efficient, lighter, stiffer, span
  further; they are less redundant, less fire-resistant, and their
  diagonals intrude on space.
- **Chord force rule:** for a simply supported truss, midspan moment
  M = w·L²/8 and chord force ≈ M / depth. Doubling depth halves chord
  force. Verified numerically in `truss_load_check.py`.
- **Vierendeel girder:** a truss without diagonals; verticals + chords
  only; joints must be fixed; carries shear by bending, so it is far
  more flexible than a triangulated truss of the same depth (our model:
  ~4.2× more flexible with the chosen stiffnesses). Used at Yale
  University Library and the Salk Institute for Biological Studies.
- **Citigroup Centre:** columns moved from corners to mid-facade over a
  transfer superstructure, to keep St. Peter's Church corner completely
  clear. Transfer moment grows linearly with the shift distance
  (M = P·e) — verified in `citigroup_column_shift.py`.
- **Somerstown Central (Portsmouth):** community hub spanning a major
  dual carriageway, solved with oval-shaped light glulam timber
  elements and a reinforced substructure bridging the road.
- **Kingston Power Station encapsulation:** a 4-storey, blast- and
  fire-resistant enclosure with NO intermediate supports, built from
  offsite-engineered steel-lined precast concrete columns, infill
  panels and bridge beams — units over 65 tonnes, average 35 m long,
  1.7 m deep.
- **Footbridge design rules:** fit for purpose, cost-effective, a
  landmark, safe and comfortable; choose material by site constraints
  (timber, steel, FRP, concrete); form follows function; use
  established ideas (box-girder) or newly inspired ones.
- **Wind/sway:** tall buildings move metres; the governing check is
  often occupant comfort (peak acceleration), fixed by stiffening or
  by passive / semi-active / active damping. Our model: sway
  acceleration a = A·(2π/T)²; a 0.30 m sway at T = 6 s gives
  0.329 m/s², far over a ~0.05 m/s² comfort limit — damping must cut
  the motion ~7×, not just 2×.
- **Failure caution:** Tacoma Narrows and the Millennium Bridge are the
  deck's warnings that pushing design boundaries creates unexpected
  behaviour. Innovation without checking dynamics fails in public.

---

## CODE

Three runnable Python mini-models, saved next to this lesson. All were
executed and passed on 2026-12-02 (Python 3, no external dependencies).

### 1. `truss_load_check.py` — chord force vs depth + member-loss risk
- M = w·L²/8; chord force = M / depth. 20 kN/m over 30 m: depth 1.5 m →
  1,500 kN; depth 3.0 m → 750 kN (doubling depth halves the force).
- Depths ≤ 1.5 m fit a normal floor zone; deeper does not.
- 10 diagonals share 300 kN shear (30 kN each, 5% spare capacity);
  losing one pushes survivors to 33 kN — overload. The deck's warning
  holds: one member can fail the system.
- Output: `ALL CHECKS PASSED`.

### 2. `vierendeel_vs_truss.py` — the price of deleting diagonals
- Same span (24 m) and depth (3 m): Vierendeel deflection index 0.160
  vs truss 0.038 — ~4.2× more flexible; matching the truss needs ~4.2×
  heavier chords (EI 100,000 → ~417,000 kN·m²).
- Pinned joints + zero diagonals = a mechanism (the frame racks); fixed
  moment joints are mandatory.
- Output: `ALL CHECKS PASSED`.

### 3. `citigroup_column_shift.py` — transfer moment + sway comfort
- Corner-column load 40,000 kN shifted 15 m → transfer moment
  600,000 kN·m (linear in shift distance).
- Sway: 0.04 m amplitude at T = 6 s → 0.044 m/s² (comfortable);
  1.00 m → 1.097 m/s² (uncomfortable, though the structure is safe).
- Damping must cut a 0.30 m sway to ~0.046 m to get under the
  0.05 m/s² comfort limit.
- Output: `ALL CHECKS PASSED`.

> Note: these are teaching mini-models with round-number assumptions
> (loads, stiffnesses, the 0.05 m/s² comfort limit), not structural
> designs. They verify the deck's qualitative claims and their scaling
> laws; real design needs a licensed engineer and full analysis.

---

## EXERCISES

1. **Reproduce the chord-force curve.** Run `truss_load_check.py`, then
   change the span from 30 m to 45 m. How much does the chord force at
   1.5 m depth grow? Explain why span hurts quadratically (M ∝ L²)
   while depth helps only linearly.
2. **Find the depth limit.** For a 40 m span at 25 kN/m, what truss
   depth keeps the chord force under 1,000 kN? Is that depth buildable
   inside a normal floor? What does the deck say to do instead?
3. **Break the truss.** In `truss_load_check.py`, raise the spare
   capacity from 5% to 25%. Does a single member loss still overload
   the survivors? What spare capacity would a "one member may fail"
   design need — and what does that cost in weight?
4. **Price the Vierendeel.** In `vierendeel_vs_truss.py`, double the
   number of panels from 6 to 12. Does the Vierendeel get stiffer or
   more flexible, and why? Then find the EI that matches the truss at
   12 panels.
5. **Move the church yourself.** In `citigroup_column_shift.py`, the
   corner load is 40,000 kN. If the tower were half as tall (20,000 kN)
   but the shift grew to 20 m, is the transfer moment bigger or smaller
   than the 15 m / 40,000 kN case? What does that say about which
   variable matters more?
6. **Comfort budget.** Using the sway formula a = A·(2π/T)², find the
   largest sway amplitude allowed at T = 8 s and T = 4 s for the
   0.05 m/s² limit. Why does a stiffer (shorter-period) building need
   tighter sway control for the same comfort?
7. **Borrow a solution.** Pick a non-structural problem you know (a
   software bottleneck, a crowded schedule, a tight budget). Apply the
   deck's 7 steps: name it, find its "natural" occurrence in another
   field, list that field's solutions, and import one. Write the
   7 steps in one page.
8. **Ban the exotic.** Take a design problem and solve it twice: once
   allowing any material or budget, once with the deck's ban on exotic
   materials and a fixed budget. Compare the two solutions — which one
   is more lateral, and why?
9. **Footbridge brief.** Write a one-page brief for a footbridge over a
   busy road in your own city, using the deck's checklist: fit for
   purpose, cost-effective, landmark, safe and comfortable, material
   chosen by site constraints, form from function. Name the material
   and justify it in two sentences.
10. **Brave vs real.** Research one of the deck's cautionary cases
    (Tacoma Narrows or the Millennium Bridge) in your own words: what
    boundary was pushed, what unexpected behaviour appeared, and what
    check would have caught it? End with one rule you would add to the
    deck's final slide.

---

## HONESTY NOTES

- **This is a slide deck, not a book.** The source is a ~523-line
  Scribd text layer of a presentation ("Lateral Thinking in Design
  and Engineering", dated 20/01/2014, UoP context), uploaded by
  Shahzaib Malik. It is a set of slides with headings, bullet points
  and case summaries — not a continuous text, not a textbook, and not
  a deep treatment of de Bono or of structural engineering.
- **Exactly what was read:** the full Scribd text layer, lines 0–523
  (all 523 lines), fetched in two sequential `browser.open` reads on
  2026-12-02 (lines 0–502, then 502–523 after a ~10 s pause). No HTTP
  429 was encountered. No images/diagrams in the deck were readable
  from the text layer (truss diagrams, the Citigroup Centre and
  Somerstown images, footbridge photos), so structural details that
  live only in the figures are NOT in this lesson.
- **What is NOT here:** no full de Bono theory, no calculations from
  the deck (it contains none), no verified engineering data beyond the
  numbers printed on the slides (e.g. 73 elevators, 180–430 m/min,
  65-tonne / 35 m / 1.7 m Kingston units, depths > 1.5 m). The Empire
  State "within 10 m of a window" and elevator figures are reported
  as the deck states them, not independently verified.
- **The FAQ section** at the end of the text layer (lines ~462–523)
  appears to be Scribd-generated Q&A summarising the deck, not part
  of the original slides; its claims were used only where they match
  the slide content.
- **The code is ours, not the deck's.** All formulas (M = wL²/8,
  chord ≈ M/depth, a = A·(2π/T)², M = P·e) and all numbers in the
  scripts are teaching models built to test the deck's qualitative
  claims; the comfort limit (0.05 m/s²) and stiffness values are
  round-number assumptions, stated as such in the scripts.
- **Scope:** use this lesson as applied examples of lateral thinking
  in engineering only. It does not teach de Bono's method in depth
  and it does not qualify anyone to design a truss, a girder, or a
  tower.
