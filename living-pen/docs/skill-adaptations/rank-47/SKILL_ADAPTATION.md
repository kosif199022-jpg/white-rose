# Adaptation — genius-council-decision (rank 47, superskill 96) → Living Pen

Source: `SOURCE_SKILL.md`, fetched verbatim from `kosif199022-jpg/100-superskills`, branch `main`, path `skills/genius-council-decision/SKILL.md` (SHA 601258ec3867f6da910850f85b92091f5e60d9d3). Version 1.2.0, «مجلس العباقرة للقرارات».

## What the skill is

A structured decision procedure, not a drawing technique: frame a decidable question with success criteria; pick 5–9 experts chosen for diversity of method (experimental, theoretical, practical, contrarian), not fame; collect simultaneous independent opinions, each with its evidence and its own weak point; a red team attacks the strongest opinions; an investigator classifies the claims; a chair weighs evidence quality — not votes — and issues a verdict together with the strongest dissent, a calibrated confidence percentage, and what would change the verdict. Quality gates: opinions independent before merging, dissent preserved, confidence a calibrated number, not «high». Outputs: `panel.md`, `opinions.md`, `red-team.md`, `verdict.md`.

## How it adapts to Living Pen

Living Pen is a live Arabic-first drawing/animation engine, so this skill contributes a **decision governance layer** for the hard choices where a single taste or a vote would be wrong — it does not add strokes, rendering, or calligraphy itself.

Concrete uses:

1. **Style and typography decisions** — e.g. which Naskh style, stroke weight, gold treatment, or lyric-video layout to commit to. Convene the council as roles, not people: calligrapher, animator, rendering engineer, Arabic reader/audience, and a contrarian. Each gives an independent opinion with evidence (legibility at small size, render cost, cultural fit) and its weak point, before seeing the others.
2. **Architecture trade-offs** — e.g. deterministic strokes vs. raster effects, frame budget vs. visual richness. The red team attacks the favoured option; the investigator checks every claim (a performance number must be computed by code, a legibility claim must be shown on a test frame), echoing the skill's rule that every number is computed and every claim has evidence.
3. **Verdict as a record** — the chair's verdict, preserved dissent, calibrated confidence (e.g. 70%, not «high»), and «what would change this verdict» become a short decision record alongside the artwork/code, so a later change of direction is traceable instead of a silent reversal.
4. **Arabic-first fit** — the skill's own rule «العربية مدخلاً تعني العربية مخرجاً» matches Living Pen directly: council questions, opinions, and verdicts are written in Arabic when the user asks in Arabic.

## What it does NOT contribute

No drawing, animation, painting, motion-planning, or book-school content. Do not use it for routine production steps — convening a council for every frame or every stroke would be waste. Reserve it for decisions that are hard, costly to reverse, or contested.

## Verdict

Useful, as process only: adopt the council pipeline (independent opinions → red team → investigator → evidence-weighted verdict with dissent and calibrated confidence) as Living Pen's method for major creative and technical decisions.
