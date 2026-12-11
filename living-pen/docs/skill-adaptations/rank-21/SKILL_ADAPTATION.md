# Skill Adaptation — rank 21: `code-review-refactor`

- **Source:** `skills/code-review-refactor/SKILL.md` in `kosif199022-jpg/100-superskills` (branch `main`), superskill 61, version 1.2.0 — "مراجعة الكود وإعادة الهيكلة" (Code Review & Refactoring).
- **Status:** fetched successfully (no 429). Verbatim source saved in `SOURCE_SKILL.md` (4,777 bytes, SHA `292fe6d57b7cdaf99ea190ed60e1ba44dbf11e6e`).

## What the skill contributes

This skill is directly useful to Living Pen — not as a drawing feature, but as the
quality discipline for the engine's own codebase. Its core rule is "correctness
first": error paths, empty values, concurrency, boundaries and security before
any simplification, with every finding tied to a concrete failure scenario and
ranked by severity (critical / important / improvement), and refactoring done in
small steps with tests passing after each step.

## Adaptation to Living Pen (live Arabic-first drawing/animation engine)

1. **Review pipeline, applied to engine code:** understand the change's goal first;
   then audit correctness in the places that matter most to a live drawing engine:
   stroke-rendering error paths, empty/null stroke or frame inputs, concurrency
   between the animation loop and user input, canvas/frame boundaries, and unsafe
   handling of untrusted input (e.g. pasted text, imported files).
2. **Test-coverage gate:** before any refactor, ask what the change touches that no
   test covers — for Living Pen that means stroke math, Arabic text shaping /
   calligraphy layout, frame timing and animation interpolation. No refactor
   without tests protecting it.
3. **Severity-ranked findings with failure scenarios:** e.g. "critical — a
   division by zero on a zero-length stroke crashes the render loop mid-animation",
   not vague "clean this up". Every note must name what breaks for the user.
4. **Small-step refactoring:** simplify duplicated stroke/path helpers, long
   render functions and unclear names one step at a time, running the test suite
   after each step — never a big-bang rewrite of the renderer.
5. **Outputs to adopt:** `review.md` (severity-ranked findings) and
   `refactor-plan.md` (step-by-step plan) as standard artefacts for any Living Pen
   code change or pull request.
6. **Arabic-first reporting:** the skill's rule "Arabic in, Arabic out" matches
   Living Pen's Arabic-first stance — review reports for this project should be
   written in Arabic unless the user asks otherwise.

## Verdict

High value as a process skill for the Living Pen build itself: it governs how the
engine's code is reviewed and safely refactored. It contributes no drawing,
calligraphy or animation capability on its own.
