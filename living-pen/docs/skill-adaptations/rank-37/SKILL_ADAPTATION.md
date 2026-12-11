# SKILL_ADAPTATION.md — excel-model-architect (rank 37 of 114)

Source: `SOURCE_SKILL.md` (fetched verbatim from `kosif199022-jpg/100-superskills`,
`skills/excel-model-architect/SKILL.md`, branch `main`).
Skill in one line: Excel Financial Model Architect — driver-based financial models
that survive board review (driver trees, separated inputs/mechanics/outputs,
three-statement integration with zero check rows, single-switch scenarios,
two-way sensitivity tables, variance cycle, IB colour conventions, automated
builder + auditor with a recalculation gate).

## Verdict

Indirect but real contribution. Nothing in the skill's *financial* content
(DCF, LBO, balance sheet / cash flow, WACC) transfers to Living Pen. What
transfers is its **structural discipline for a model that must stay
internally consistent under change** — exactly the problem of a live
drawing/animation engine where one changed lyric timing, stroke count or
frame rate must ripple correctly through the whole scene. Adopt the
architecture, not the finance.

## Adaptations for Living Pen (live Arabic-first drawing/animation engine)

1. **Driver trees, not flat percentages.** The skill forbids "grows 5%" and
   demands a driver tree (volume × price × mix). Living Pen equivalent: never
   hard-code "scene lasts 32s" or "render is slower"; model every output from
   drivers — e.g. scene duration = Σ segment durations; segment cost =
   strokes × stroke complexity × frames; render time = frames × strokes-per-
   frame × cost-per-stroke. Each driver has a natural owner (lyrics timing,
   character sheet, style preset), and two drivers that must not be mixed
   (e.g. lyric-driven timing vs. music-beat timing) stay separate.
2. **Separate inputs / mechanics / outputs.** Inputs (script/lyrics, character
   sheets, style and timing assumptions) live in one place; mechanics (stroke
   engine, motion plans, easing, renderer) in another; outputs (frames,
   video, timing sheets) in a third. No number buried inside drawing code —
   the skill's audit rule "no constant inside a formula" becomes "no magic
   number inside a stroke/motion function"; every constant is a named
   parameter in a single assumptions registry, with source and date.
3. **Check rows that must equal zero.** The skill's BS_check/CF_check = 0 in
   every period becomes explicit invariant checks run on every build, e.g.
   lyric-timing check (Σ segment durations − total duration = 0), frame
   check (frames rendered − frames expected = 0), stroke-bounds check
   (strokes outside canvas = 0), audio-sync check (audio length − video
   length = 0). No "plug" — a failing check blocks delivery, it is never
   patched by nudging a total.
4. **Scenarios as driver overrides on one switch.** One key (e.g.
   `quality = draft | standard | cinematic`) selects a column of drivers
   (resolution, frame rate, stroke density, easing quality) — never separate
   projects per quality level, and never "cinematic = standard × 1.5". Each
   scenario names the 2–3 drivers that actually moved.
5. **Two-way sensitivity tables on the riskiest outputs.** Put the two most
   consequential drivers (e.g. stroke density × frame rate, or duration ×
   resolution) in a table against render time / file size / cost, in its own
   sheet/report, so the user sees the trade-off before choosing a preset.
6. **Variance cycle.** Track actual vs. latest forecast vs. frozen prior
   forecast for render time, cost and timing drift — the same discipline the
   skill applies to actuals vs. budget — so regressions are visible instead
   of silently absorbed.
7. **Conventions and audit tooling.** Adapt the IB colour convention as a
   labelling convention for code/config (inputs / computed / linked /
   critical assumptions visually distinct); adapt `model_builder.py` into a
   deterministic scene/project builder that generates the standard structure
   from a JSON spec, and `model_audit.py` into an auditor that catches buried
   numbers, broken references, missing check rows and volatile/non-
   deterministic functions. The recalculation gate becomes a re-render /
   regression gate: no delivery without a clean rebuild and zero error cells
   (the skill's #REF!/#DIV/0!/#VALUE! checklist becomes a render-error
   checklist).
8. **Documentation sheet.** Every build ships a docs record: assumptions
   register, update date, owner, and what changed since the last version —
   the skill's "no delivery without a docs sheet" rule.

## What does NOT transfer

- DCF/LBO valuation, three-statement accounting, working capital, capex/
  depreciation schedules, WACC — no Living Pen analogue; do not import them.
- Excel/openpyxl/LibreOffice specifics — the tooling pattern transfers
  (builder + auditor + gate), the spreadsheet implementation does not.

## Bottom line

Borrow excel-model-architect as Living Pen's **consistency architecture**:
driver-based scenes, separated layers, zero-check invariants, one-switch
quality scenarios, sensitivity tables, and a builder/auditor/gate pipeline.
It contributes engineering discipline, not drawing or animation craft.
