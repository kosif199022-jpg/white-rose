# Skill Adaptation — rank 34: `excel-automation-power`

- **Source:** `skills/excel-automation-power/SKILL.md` in repo `kosif199022-jpg/100-superskills` (branch `main`, superskill 108, version 1.2.0) — fetched successfully, no 429. Verbatim copy: `SOURCE_SKILL.md`.
- **What it is:** Advanced Excel automation — Power Query (M recipes), a named LAMBDA function library injected into the workbook with a documentation sheet, dynamic arrays (FILTER/UNIQUE/SORT/MAP/REDUCE/SCAN/BYROW), DAX time-intelligence measures, Office Scripts/VBA only when needed, Python in Excel, formula translation between Excel / Google Sheets / Lark, DMAIC statistics (incl. the warning that STDEV gives Ppk, not true Cpk), and a recalculation gate with PDF visual inspection.

## What transfers to Living Pen (live Arabic-first drawing/animation engine)

This skill is about spreadsheets, not drawing — but its *discipline* transfers almost wholesale:

1. **Named, documented function library (LAMBDA catalog).** Living Pen should have the same: a library of named, reusable primitives (stroke styles, brush passes, easing/motion functions, Arabic-text helpers such as digit shaping and Hijri text) with a documentation sheet/page per function — name, parameters, example — exactly as `lambda_library.py` injects a Docs sheet. Users compose from named primitives instead of re-deriving raw strokes.
2. **Layered pipeline, cheapest layer first.** The skill's order — formula → named LAMBDA → Power Query → DAX → script only when needed — maps to Living Pen: simple stroke → named primitive → parameterized transform chain → scene model/measure → custom script only when no primitive suffices. Its quality gate "no VBA where a formula suffices" becomes "no custom code where a named primitive suffices."
3. **Named steps + parameters outside the code.** Power Query steps named in Arabic, parameters in a `Parameters` table: Living Pen drawing/animation steps should likewise be named in Arabic, with parameters (speed, pressure, colour, timing) kept outside the motion plan so a scene can be re-run with different values without editing the plan.
4. **Row-wise transforms (MAP/REDUCE/SCAN/BYROW).** The same idea applies per-stroke / per-frame: map a transform over a stroke list, scan/accumulate a path, reduce a frame sequence into a scene — deterministic, composable, testable.
5. **Triple verification.** The skill verifies a translated formula three ways (Excel semantics = Python calculation = platform value on 3–5 representative rows). Living Pen should verify a scene three ways too: engine render = reference calculation = exported frame/video on representative frames, before delivery.
6. **Recalculation gate + visual inspection.** `xlsx_recalc.py` re-computes, scans for error cells, and exports a PDF for visual checking — or states plainly that recalculation did not happen. Living Pen needs the same gate: deterministic re-render, scan for broken frames/strokes, export a preview for visual inspection, and never claim a render succeeded when it was not actually re-run.
7. **Arabic-first naming and output.** Arabic input means Arabic output; named steps and function docs in Arabic — already Living Pen's core stance, reinforced here.
8. **Honest statistics.** The Cpk/Ppk warning is a general lesson: do not trust a single convenient metric (e.g. one frame-rate or smoothness number) as proof of quality; measure what the metric actually measures and say so.

## What does NOT transfer

- Power Query M, DAX, VBA/Office Scripts, Excel↔Sheets/Lark formula translation, and spreadsheet-specific error codes have no direct Living Pen equivalent and should not be ported literally. The skill contributes *method* (named libraries, layered pipelines, parameter tables, triple checks, visual gates), not drawing mechanics.
- No new drawing, animation, or rendering capability comes from this skill on its own.

## Verdict

Useful as a methodology import, not as a feature source: adopt its named-library + parameters-table + triple-verification + visual-gate pattern into Living Pen's engine and workflow. Nothing in it contradicts Living Pen's Arabic-first, deterministic-stroke design.
