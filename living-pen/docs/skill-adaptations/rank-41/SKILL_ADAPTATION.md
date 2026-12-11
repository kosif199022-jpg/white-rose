# Adaptation — few-shot-dataset-curation (rank 41) → Living Pen

Source: `SOURCE_SKILL.md` (verbatim fetch of `skills/few-shot-dataset-curation/SKILL.md`,
repo `kosif199022-jpg/100-superskills`, branch `main`).
Skill: Few-Shot & Dataset Curation — تنسيق الأمثلة ومجموعات البيانات (superskill 34, v1.2.0).

## What the skill contributes

This skill is directly useful, not decorative. Living Pen is a live Arabic-first
drawing/animation engine whose quality depends heavily on the examples it is shown:
a prompt, a stroke plan, a style, and a motion plan. Curating those examples well
is what makes output consistent instead of lucky.

## How its ideas adapt to Living Pen

1. **Few-shot exemplars inside the prompt (3–5).** For each drawing/animation task,
   keep a small curated set of input → output pairs in exactly the engine's output
   format (e.g. Arabic brief → stroke sequence / motion plan JSON). Every exemplar
   must match the required output schema exactly, or it teaches the wrong format.
   Examples: a girl character in a new pose, a calligraphy stroke, a walk cycle,
   a scene transition.
2. **Diversity and edge-case coverage.** Each example covers a different case:
   ordinary, critical/edge, empty, long, mixed Arabic–English input. For Living Pen
   that means: simple vs. complex Arabic ligatures, short vs. long scenes, still vs.
   moving subjects, the two fixed characters vs. a new object, right-to-left text
   on the frame.
3. **Dedup and leakage control.** Remove duplicate scenes/strokes and any overlap
   between training examples and evaluation scenes, so a "good" eval score is real
   and not memorisation. Strip personal data (names, phone numbers) from any
   user-supplied reference material before it enters a dataset.
4. **Class balance.** Balance the dataset across Living Pen's categories — characters,
   calligraphy/typography, backgrounds, animation loops, book schools/styles —
   so no one style dominates and the engine does not drift toward it.
5. **JSONL + data card.** Keep curated sets as `train.jsonl` / `eval.jsonl`
   (one record per example: brief, stroke/motion plan, style, expected checks)
   plus a `datacard.md` recording source, licence, distribution and known limits.
   This is the raw material for fine-tuning or for evaluating a prompt router,
   a style classifier, or a stroke-planning model.

## Quality gates (adopted verbatim, applied to Living Pen)

- No example contradicts the engine's constraints (fixed characters only, 9:16
  vertical, Arabic-first output, no invented names).
- No overlap between training and evaluation scenes.
- No personal data without permission.

## Verdict

Contributes: **yes — a core supporting practice.** It does not draw anything itself,
but it is how Living Pen builds reliable few-shot prompts and trustworthy
train/eval sets for every drawing, animation and style task.
