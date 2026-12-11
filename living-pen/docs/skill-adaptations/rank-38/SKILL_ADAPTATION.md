# SKILL_ADAPTATION.md — rank 38: excel-power-formulas

- **Source:** `kosif199022-jpg/100-superskills`, `skills/excel-power-formulas/SKILL.md` (branch `main`, superskill 36, v1.2.0), fetched 2026-12-02 via the GitHub connector (1 call, no 429). Verbatim copy: `SOURCE_SKILL.md`.
- **What the skill is:** solving Excel problems with modern formulas (XLOOKUP, FILTER, LET, LAMBDA, SUMIFS), structured tables, conditional formatting, data validation, error repair (#N/A, #REF), Arabic and Hijri-date support, delivering a checked `.xlsx` (openpyxl) plus an Arabic "how it works" sheet.

## Verdict: mostly tangential to Living Pen — but three ideas transfer

Living Pen is a live Arabic-first drawing/animation engine, not a spreadsheet tool, so the formula catalogue itself (XLOOKUP, SUMIFS, pivots, DCF models) has **nothing to contribute** to drawing, strokes, or motion. Do not import it as a drawing capability. What transfers is its *discipline*:

1. **Formulas, not hard-coded values → parametric animation.** The skill's core rule — "no hand-typed number where a formula works" — maps directly onto Living Pen motion plans: timings, positions, easing and stroke parameters should be computed from named parameters (scene duration, character scale, beat positions) rather than baked-in constants, so one change re-flows the whole scene. Likewise `LET`/`LAMBDA` (name an intermediate, reuse it) is the same instinct as naming a stroke group, a layer, or a reusable motion primitive once and referencing it everywhere.
2. **Structured tables with meaningful names → structured scene data.** Structured Excel tables become Living Pen's asset/shot registries: a shot list, a stroke inventory, or a caption/lyrics table with named columns (start, end, text, style) that the engine reads instead of scattering literals through code. Conditional formatting / data validation become the engine's pre-flight checks: missing timings, empty lyric lines, out-of-range coordinates flagged before render.
3. **A deterministic checker + an Arabic "how it works" sheet → verify and explain.** `scripts/xlsx_check.py` (broken formulas, circular refs, numbers stored as text, stray constants) is the model for a Living Pen verification pass over a finished render plan: broken references, circular motion dependencies, empty frames, hard-coded values inside parametric columns. And the delivered Arabic explanation sheet is the model for shipping every render with a short Arabic note of how it was built — consistent with Living Pen's Arabic-first output. The skill's Arabic + Hijri-date support also reinforces: dates/captions in Arabic output should render Hijri correctly, not as Latin digits by default.

## Concrete, bounded uses

- Export production bookkeeping (shot lists, lyric timing tables, asset inventories) as a real `.xlsx` with live formulas (durations summed by formula, not typed totals) via openpyxl, checked by a small `xlsx_check`-style script — a reporting side-channel, never part of the drawing pipeline.
- Adopt the "every formula readable in one sentence" quality gate for motion parameters: every computed value in a scene plan must be explainable in one Arabic sentence.

## What NOT to take

- No Excel formula engine, no `.xlsx` rendering, no pivot/DCF machinery inside Living Pen. If a user asks for spreadsheet help, this skill answers that request on its own terms; it does not change how Living Pen draws or animates.
