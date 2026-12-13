# SKILL_ADAPTATION — rank 35: excel-data-cleaning-automation

Source: `SOURCE_SKILL.md` (verbatim fetch from `kosif199022-jpg/100-superskills`, `skills/excel-data-cleaning-automation/SKILL.md`, main). Skill 38 in the 100 Super Skills, v1.2.0 — "تنظيف البيانات وأتمتة إكسل" (Excel Data Cleaning & Automation).

## What the skill is

Turns messy Excel files into clean data: deduplication, unifying names/dates/Arabic–English numerals, merging multiple sheets, Power Query or Python/pandas, and automating periodic reports with one repeatable script. Pipeline: 1) diagnose columns, types, blanks, duplicates, Arabic numerals, mixed dates; 2) write unification rules before executing (full name, phone, ISO date); 3) execute with a log of every change (before/after, row counts); 4) verify (totals before/after, random 20-row sample); 5) a re-runnable script for the next file. Quality gates: no deletion without a log, financial totals identical before/after, script works on a new file unmodified. Outputs: `clean.xlsx`, `cleaning-log.md`, `clean.py`.

## How it adapts to Living Pen (القلم الحي)

Living Pen is a live Arabic-first drawing/animation engine, not a spreadsheet tool — so this skill contributes **pipeline discipline and input hygiene, not drawing itself**. Its transferable ideas:

1. **Clean the data before the pen moves.** Living Pen productions are often driven by tables: lyric sheets with timings, character/asset inventories, scene and shot lists, colour palettes. A messy timing table (mixed Arabic–Indic and Western numerals, inconsistent date/time formats, duplicate lyric lines, variant spellings of a character name) produces wrong frames. Apply the skill's diagnose → written rules → execute-with-log → verify sequence to every such input table before any animation run.
2. **Arabic/English normalisation is directly relevant.** Unifying Arabic–Indic digits (٠١٢٣) with Western digits, normalising Arabic names and dates to one canonical form (ISO dates, one spelling per character/asset), is exactly what Living Pen needs for Arabic-first lyrics, titles and on-screen text — the same class of bug (two spellings of one name = two different assets) in a new domain.
3. **Dedupe and merge assets.** The same dedupe/merge logic applies to Living Pen's asset registries: duplicate strokes, frames, character poses or background layers arriving from several sheets/files should be merged into one canonical library, with duplicates logged rather than silently dropped.
4. **No deletion without a log; verify before delivery.** Adopt the quality gates for production runs: every removed/merged asset or lyric line recorded in a `cleaning-log.md`-style run log (before/after counts); totals (frame counts, lyric-line counts, durations) identical before/after cleaning; a random sample of frames/lines reviewed. A reusable cleaning script (`clean.py` equivalent) that works unchanged on the next episode's tables makes recurring productions (e.g. monthly lyric videos) repeatable.
5. **One repeatable script for periodic reports/runs.** Living Pen's recurring outputs can be driven by the same pattern: one script that ingests the new month's tables, cleans them, and feeds the engine — no hand-editing per run.

## Verdict

Partially useful — **no drawing/animation technique, but real value as input-data hygiene and production discipline** for Living Pen. Adopt its pipeline (diagnose, written rules, logged execution, verification, re-runnable script) for all tabular inputs (lyrics, timings, asset inventories) and its Arabic-numeral/name normalisation for on-screen Arabic text. Do not import its Excel/Power Query tooling as-is; re-implement the rules in Living Pen's own Python pipeline.
