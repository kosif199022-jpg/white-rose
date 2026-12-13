# Skill Adaptation — rank 27: data-in-motion (بيانات متحركة)

Source: `SOURCE_SKILL.md` (verbatim fetch from `kosif199022-jpg/100-superskills`, `skills/data-in-motion/SKILL.md`, branch `main`, v1.2.0). Fetched 2026-12-02, 2 GitHub calls, no 429.

## What the skill contributes

This skill is directly useful to Living Pen — it is one of the clearest fits so far. It is not about decoration; it is a production pipeline for animated charts in video: growing bars, self-drawing lines, counting numbers, lighting maps, with rules for clarity, statistical honesty, and colourblind-accessible design.

## How its ideas adapt to Living Pen

- **Charts as live pen strokes, not pre-rendered graphics.** Living Pen's core motion — a line drawing itself — is exactly what this skill asks for: a trend line that the qalam draws stroke by stroke, bars that grow as vertical pen strokes, a counter that ticks up as the stroke completes. The chart *is* the drawing performance.
- **Data-first pipeline, adapted:** CSV table first → values computed in code, never typed into the artwork → Living Pen stroke plan (axes and grid drawn first as fixed scaffolding, data strokes second, in order of importance) → motion plan → render. The fixed, non-moving axis is a Living Pen rule: draw the frame once, animate only the data.
- **Chart-type rules carry over unchanged:** comparison = bars, trend = line, proportion = stacked bar (never an animated pie), maps light up region by region. These map cleanly onto stroke primitives Living Pen already has.
- **Arabic-first presentation:** numbers and labels in elegant Arabic typography (the project's top priority), numerals consistent per audience, source of the data written small in a corner in Arabic — e.g. «المصدر: …» — as the skill requires every on-screen number to have a written source.
- **Honesty gates become Living Pen quality gates:** bar axes start at zero; no 3D effects on charts; one accent colour only, on a colourblind-readable categorical palette; every number traceable to its CSV row. A chart that fails these is not delivered, however beautiful the strokes are.
- **Use cases in Living Pen's world:** animated statistics inside educational / lyric videos, infographic reels (9:16 vertical), and explainer scenes where the two characters present a number that counts up as the pen draws it.

## What does NOT transfer

- The skill names `claude-animation-studio` as its renderer — Living Pen replaces that step entirely with its own qalam/motion engine; the pipeline and gates are adopted, the tool is not.
- The Atlas source table (`references/sources.md`, D3/dashboard skills) is reference reading only; no code from it is run unreviewed, per the skill's own rule.

## Verdict

**Strong contribution.** Adopt the pipeline (data → chart type → fixed axis → accessible palette → stroke animation → sourced output) and the three quality gates as a Living Pen sub-pipeline for animated data/infographic scenes.
