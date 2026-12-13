# Adaptation — Rank 42: flashcards-quiz-exam-prep → Living Pen (القلم الحي)

**Source skill:** `flashcards-quiz-exam-prep` (100-superskills #92, v1.2.0) — Flashcards, Quizzes & Exam Prep / البطاقات والاختبارات والتحضير للامتحان.
**Source file:** `SOURCE_SKILL.md` (verbatim fetch from `kosif199022-jpg/100-superskills`, `skills/flashcards-quiz-exam-prep/SKILL.md`, branch `main`).
**Verdict:** Strong, direct contribution — this skill gives Living Pen a complete learning-loop product shape, not just a drawing trick.

## What the source skill contributes

- **Active recall, one fact per card:** a precise question–answer card from any text, short answer, no "list everything" cards.
- **Multiple-choice quizzes:** plausible distractors drawn from common mistakes, with an explanation for every option.
- **Spaced repetition:** review schedule of 1, 3, 7, 14 days, adjusted to the time available.
- **Mock exams + error analysis:** a practice exam, errors broken down by topic, then re-focus on weak topics.
- **Quality gates:** every card one fact; every question has an explanation; no fact without a source in the material.
- **Outputs:** `flashcards.csv` (Anki-compatible), `quiz.md`, `study-plan.md`.

## How it adapts to Living Pen

Living Pen is a live Arabic-first drawing/animation engine, so the recall loop becomes something the pen *performs*, not a static deck:

1. **Drawn flashcards (بطاقات مرسومة حيّة):** the pen draws the question in elegant Arabic calligraphy/stroke order, pauses for recall, then draws the answer — the reveal itself is a stroke animation. Visual cards work the same way: the pen sketches a diagram/concept, hides the label, and the learner must name it before the label is drawn in.
2. **Animated quizzes:** each MCQ is a short live scene — the question drawn, the four options appearing as drawn choices, the wrong options crossed out in ink with the explanation written beside them in Arabic. Distractors come from the common mistakes the source skill requires, so the animation teaches *why* the wrong answer is tempting.
3. **Spaced-repetition scenes:** the 1/3/7/14-day schedule becomes a review queue of short redrawn scenes — a card the learner missed is redrawn sooner and with more scaffolding (hints drawn first); a mastered card is redrawn faster and sparser.
4. **Mock exam as a performance:** a timed sequence of drawn questions, then an error-analysis closing scene: the pen re-draws only the missed topics, with a per-topic summary written out live — the "study-plan.md" becomes a drawn revision plan.
5. **Anki export preserved:** the drawn deck still exports as `flashcards.csv` (question, answer, source, topic, next-review date), so the live performance and the portable deck stay in sync; the CSV is the checkable artefact, the animation is the experience.

## What does NOT transfer

- Nothing in the skill is drawing-specific, so Living Pen must supply all visual language itself (stroke order, timing, layout, Arabic typography); the skill supplies the pedagogy and the gates, not the art direction.
- The source skill's Atlas references (`references/sources.md`) are read-only background, not to be executed — same rule applies here.

## Quality gates carried over (unchanged)

- One fact per card; every question has an explanation; no fact without a source in the material.
- Arabic input → Arabic output unless asked otherwise; explanations in clear Arabic first.

## Suggested Living Pen outputs for this skill

- `flashcards.csv` (Anki) + `quiz.md` + `study-plan.md` (as in the source skill)
- A drawn flashcard-review scene and a drawn mock-exam + error-analysis scene in 9:16 vertical format.
