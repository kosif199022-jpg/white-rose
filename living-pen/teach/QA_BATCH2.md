# QA Batch 2 — Verification Report (Wave 5)

**Date:** 2026-12-02
**QA worker:** disk-only verification (no Scribd, no browser, no book source touched).
**Scope:** 4 just-completed lessons — Sterman, Tran (FP), kosif-tool, kosif-one.
**Method:** counted rule headings (`### القاعدة N`) and numbered exercises in the
Exercises section by grep; ran each companion demo with `python3` and recorded exit
code + full output; grepped for `.png`/figure claims; read each Honesty Notes section
in full; cross-checked counts and byte sizes against PROGRESS.md.

## Results table

| Lesson | Rules counted vs claimed | Exercises counted vs claimed | Code run result | Figures present? | Honesty Notes verdict | Verdict |
|---|---|---|---|---|---|---|
| Sterman — `thinking/system-dynamics-sterman.md` (35,882 B, 398 lines) | **18 / 18** (headings 1–18, sequential, no gaps) | **10 / 10** (items 1–10) | **PASS** — `thinking/sterman_demo.py`, exit 0, `checks passed`. Output matches the lesson's claimed output block exactly (bathtub `[100, 125, 150, 175, 200, 175, 150, 125, 100]`; balancing 99.999; reinforcing 67.3; no-delay max 100.0 / delayed max 160.0; leasing peak 592.0 vs 424.0) | N/A — no `.png`/figure claimed anywhere in the lesson (0 matches). Exhibits discussed from text only, stated as such | **Sound.** States exact read range (lines 0–1838 of 1839, Scribd doc 365993142) with per-section line ranges; states lines 1760–1839 are platform Q&A, not paper text, used only as confirmatory summary; admits exhibit figures (3, 4, 6, 7, 8, 9, 10) arrived as partially garbled extracted text and descriptions come from surrounding prose, not visual reading; admits *Business Dynamics* book not read; numbers attributed to the paper text, not externally verified; demo leasing numbers flagged as illustrative, not calibrated GM data | **VERIFIED** |
| Tran — `code/functional-programming-tran.md` (43,210 B, 519 lines) | **36 / 36** (headings 1–36, sequential) | **10 / 10** (items 1–10) | **PASS** — `code/fp_tran_demo.py`, exit 0, `checks passed`. Output matches the claimed block exactly (fold_right(−)=2, fold_left(−)=−6; fib(60)=1548008755920; sum_tail(1e6)=500000500000; first prime ≥100 = 101; total electronics = 3300.0; area = 59.38). Spot-checked independently: fib(60) and the fold values recompute correctly | N/A — no `.png`/figure claimed (0 matches). ~80 book figures explicitly listed as NOT seen (alt text unavailable in Scribd extraction) | **Sound.** States exact read range (lines 0–9880 of 9880, doc 643150669, 8 chapters with per-chapter line ranges, 26 windows, no 429); admits figures unseen; admits monads are not taught in the book and `bind` in the demo is our extension, flagged both in Honesty Notes and in the code-limits paragraph; admits no OCaml/Haskell code from the book was run — only the Python re-implementation | **VERIFIED** |
| kosif-tool — `repos/kosif-tool.md` (47,466 B, 559 lines) | **22 / 22** (headings 1–22, sequential) | **10 / 10** (items 1–10) | **PASS** — `repos/kosif_tool_demo.py`, exit 0, `checks passed`. Output matches the claimed block exactly (catalog search, seeded wobble reproducible, pour 3 equal parts, words.json valid, gate rejects bad fps/loudness/audio, workflow draft→…→delivered). Two bugs fixed during writing are documented in the lesson (float-epsilon damping bound, 0.55 s → 0.52 s test gap) | N/A — no `.png`/figure claimed (0 matches) | **Sound.** Itemises exactly what was read with line counts (README incl. counts; LICENSE 49 lines; AGENTS.md 99 lines; render-pipeline.md 281 lines; export-standard.md 83 lines; audio-sync.md 203 lines; Negroni BRIEF 135 lines; STYLE.json 124 lines; playbooks/ + tools/ + root listings) and exactly what was NOT read (SKILL.md — 429; styles/ list — API 403; all other playbooks; CAPABILITIES.md/CLAUDE.md/THIRD_PARTY_NOTICES.md; catalog/; tools code; .claude/skills/; starters/templates/projects/fonts/services/web; repo never cloned, no repo code run). Counts (314 styles, 268 refs, 46 base, 311 briefs, 19 guides, 225 creators; 5,800+ capabilities) explicitly flagged as README figures, not independently counted | **VERIFIED** |
| kosif-one — `repos/kosif-one.md` (36,956 B, 420 lines) | **20 / 20** (headings 1–20, sequential) | **10 / 10** (items 1–10) | **PASS** — `repos/kosif_one_demo.py`, exit 0, `checks passed`. Output matches the claimed block exactly (plan `song_reel`, explicit words beat arbiter, stable/tie handling, fallback, combine 3 routes / 13 merged steps / shared `captions`, 5-route merge refused, gate bad → `not ready`, Arabic front-door report, packet safety secret blocked) | N/A — no `.png`/figure claimed (0 matches) | **Sound.** States the live repo was NOT opened in this round (two `browser.open` attempts → HTTP 429, retries barred by run instructions; `browser.search` found nothing); the lesson rests on local staged material read in full (SKILL.md copy, extractor REPORT.md 34 lines, cross-review, VENDOR.md, .gitignore, USAGE.md 26 lines); states README.md text (4,119 B) was never read verbatim and its tool/project descriptions come only via the extractor's paraphrase; the "five projects vs six examples" contradiction is left unresolved and neither number is repeated as fact; tools/projects/vendor contents never listed or read; capabilities labelled unverified; licence absence stated as a fact of the available material, not an inference from absence; demo honestly abbreviated to 6 routes vs 16 in the source (stated in code-limits paragraph) | **VERIFIED** |

## Cross-checks

- **PROGRESS.md agreement:** all four counts match PROGRESS.md exactly
  (Sterman 18/10, Tran 36/10, kosif-tool 22/10, kosif-one 20/10) and byte sizes
  match (35,882 / 43,210 / 47,466 / 36,956). PROGRESS.md lines 602, 613–615.
- **py_compile:** all four demo files compile cleanly.
- **Invented/unverified claims found:** none. No count, quote, or TOC-only
  material presented as read content was found in any of the four lessons.
  Every number that could not be verified from the read material is either
  attributed to its source document or explicitly flagged as unverified/illustrative.

## Observation (not a defect)

- kosif-tool Rule 18 / Knowledge cites a frame-coverage check run on
  "48 samples" of styles. No local copy of `render-pipeline.md` exists on disk
  to re-verify the number, but the lesson attributes it to that playbook, which
  Honesty Notes record as read in full (281 lines). No action required; noted
  only because it is the single figure in the batch not re-checkable from disk.

## Summary

- **VERIFIED: 4 / 4**
- **RETURNED: 0 / 4**
- **Defects found: none.**

### Fully-read vs partial classification

| Lesson | Classification | Basis |
|---|---|---|
| Sterman | **Fully read (text)** | Paper text + references read in full (lines 0–1760 of the paper; 1760–1839 is platform Q&A, not paper text). Limitation: exhibit diagrams arrived as garbled extracted text — descriptions rest on surrounding prose, not visual reading of the diagrams. |
| Tran (FP) | **Fully read (text)** | Whole book text read (lines 0–9880 of 9880, all 8 chapters). Limitation: ~80 figures not seen (no alt text in the Scribd extraction). |
| kosif-tool | **Partial (by design — repo track, INDEX-ONLY)** | Selected files read in full (README, LICENSE, AGENTS.md, 3 playbooks, 1 BRIEF + 1 STYLE.json, file listings); the bulk of the repo (other playbooks, styles, catalog, tools code, skills) not read. Scope is fully disclosed in Honesty Notes. |
| kosif-one | **Partial (by design — repo track, INDEX-ONLY)** | Based on local staged material read in full; live repo never opened (429); README text never read verbatim; tools/projects/vendor contents never read. Scope is fully disclosed in Honesty Notes. |

**Totals for the batch:** 96 rules (18 + 36 + 22 + 20), 40 exercises (10 × 4),
4/4 demos passing with exit 0 and output matching the claimed blocks.
