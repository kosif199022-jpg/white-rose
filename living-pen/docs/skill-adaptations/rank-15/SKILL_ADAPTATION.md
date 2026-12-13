# SKILL_ADAPTATION.md — rank 15: business-plan-prd (خطة العمل ووثيقة المنتج)

**Source:** `kosif199022-jpg/100-superskills`, `skills/business-plan-prd/SKILL.md`, branch `main`
(superskill 87, v1.2.0). Fetched 2026-12-02, 1 GitHub call, no 429. Verbatim copy in `SOURCE_SKILL.md`.

## What the skill is

A product-planning skill: turn an idea into an executable document — frame the problem,
the segments, the value proposition, competitors, revenue model, and a PRD in eight
sections (problem, goals, users, solutions, requirements, measurement, risks, launch),
plus gap questions. Outputs: `business-plan.md`, `prd.md`, `open-questions.md`.
Quality gates: every requirement has an acceptance criterion, out-of-scope is written
explicitly, numbers carry sources or are marked as estimates.

## Adaptation to Living Pen (القلم الحي)

This skill contributes **process and documentation discipline, not drawing/animation
capability**. It does not teach the engine anything about strokes, painting, or motion.
Its value is in how the Living Pen build itself is specified and run:

- **PRD template for engine features.** Each Living Pen capability (stroke engine,
  painting passes, motion plans, book schools, Arabic-first typography) can be written
  as one of the skill's eight-section PRDs: problem → goals → users → solutions →
  requirements with acceptance criteria → measurement → risks → launch. This gives
  the build a consistent, checkable spec format instead of ad-hoc descriptions.
- **Acceptance criteria per requirement.** The skill's gate "every requirement has an
  acceptance criterion" maps directly onto engine work: e.g. a stroke must render
  deterministically, a motion plan must complete in N frames, Arabic text must shape
  correctly — each stated as a verifiable check, not a vague goal.
- **Explicit out-of-scope.** Living Pen work constantly risks scope creep (new schools,
  new effects, new formats). Writing "خارج النطاق" explicitly per feature keeps the
  engine focused and makes dropped work a decision, not an accident.
- **Segments and value in one sentence.** The engine's audience (Arabic-first creators,
  illustrators, animators) and its value ("live Arabic-first drawing/animation") can be
  framed in the skill's one-sentence form, which helps prioritise features by who they
  serve.
- **Open questions list.** The skill's `open-questions.md` output is a natural home for
  the build's unresolved items (e.g. which book schools first, which export formats),
  kept separate from decided requirements.
- **Arabic-first output rule.** "العربية مدخلاً تعني العربية مخرجاً" already matches
  Living Pen's Arabic-first stance; PRDs and plans for the engine should be written in
  Arabic by default.

## What does NOT transfer

- No drawing, animation, typography, or rendering technique.
- No market data or competitor analysis specific to drawing/animation tools — the
  skill gives the framework, not the content; any competitor or sizing claims would
  still need real sources.
- The revenue-model and go-to-market parts apply to the product around Living Pen,
  not to the engine internals.

## Verdict

Useful as a **specification and planning scaffold** for the Living Pen build: adopt its
eight-section PRD format, acceptance-criteria gate, explicit out-of-scope, and open
questions list for every engine feature. Do not treat it as a creative or technical
source for drawing/animation itself.
