# Skill Adaptation — fact-checker-verifier (rank 40 of 114)

**Source skill:** `fact-checker-verifier` (100 Super Skills #98, v1.2.0) — مدقّق الحقائق والمُحقِّق
**Source file:** `SOURCE_SKILL.md` (verbatim fetch from `kosif199022-jpg/100-superskills`, branch `main`, path `skills/fact-checker-verifier/SKILL.md`)
**Target:** Living Pen (القلم الحي) — a live Arabic-first drawing/animation engine

## What the source skill contributes

This skill is directly useful — it is a verification discipline, not a drawing technique, and Living Pen needs one badly because it renders words, numbers, dates and quotations on screen where an error becomes a published falsehood:

- **Claims ledger before publication:** extract every verifiable claim (in lyrics, narration, on-screen text, captions, storyboards, educational scenes) into a table and classify each as supported / contradicted (with the contradicting source) / unverifiable.
- **Primary sources only:** no claim is marked "supported" without a primary source, its date, and a short quotation. Secondary summaries do not count.
- **Citation checking:** every cited paper/link must actually exist and actually say what is attributed to it — this catches hallucinated citations, a classic failure mode when a script or narration is drafted by an LLM.
- **Confidence calibration:** confidence must be calibrated, not asserted; the summary reports the supported percentage, the most dangerous claim, and the missing truth that would change the verdict.
- **Outputs:** `claims-ledger.md` and `verdict.md` — both map cleanly onto Living Pen's production pipeline as pre-render gates.

## How it adapts to Living Pen

1. **Pre-render verification gate:** before any scene is rendered, run the skill's production line over all on-screen Arabic text — lyrics, quotes, historical dates, statistics, names. A scene does not render until its claims ledger is complete. This is the "no delivery before passing the quality gates" rule applied to animation.
2. **Lyrics and quotations:** song lyrics and quoted lines are claims too — verify wording against the primary source (the published lyric sheet / original text), so the elegant typography Living Pen is prized for does not beautifully display a wrong word.
3. **Numbers by code, not by hand:** the skill's general rule — every number is computed by code, every claim has evidence, every "done" has a checkable output — becomes a Living Pen build rule: durations, frame counts, timings and any on-screen figure are computed, never typed from memory.
4. **Hallucination checks for generated content:** the composed Atlas skills (`hallucination-checks`, `zero-hallucination-coder`, `verify-release`) adapt into a release checklist for each video/scene: verify the release, verify the code that generated it, and check for invented details in backgrounds, props and captions.
5. **Arabic-first output:** the skill's rule "Arabic in means Arabic out unless asked otherwise" already matches Living Pen's Arabic-first stance — the ledger and verdict should be written in Arabic for Arabic productions.
6. **External actions stop at the user:** publishing, sending or posting a verified video still requires the user's go-ahead; verification never auto-publishes.

## What does NOT transfer

- Nothing in the skill is drawing- or animation-specific, so it contributes no strokes, motion plans, typography or rendering technique. It is a quality gate around the engine, not part of the engine itself.
- It does not verify visual truth (e.g. whether a drawn scene is historically accurate in costume or setting) — that needs a separate visual-reference check; the ledger can record such claims as "unverifiable" rather than pretending they were checked.

## Verdict

**Useful — adopt as Living Pen's pre-render / pre-publish verification gate.** Keep the claims ledger and verdict as mandatory artefacts for any scene containing factual text, numbers, dates or quotations.
