# Adaptation — git-github-workflow (rank 48 of 114)

**Source:** `skills/git-github-workflow/SKILL.md` in `kosif199022-jpg/100-superskills` (branch `main`, superskill 64, v1.2.0) — fetched verbatim to `SOURCE_SKILL.md`.
**Verdict:** Directly useful — not for drawing itself, but for how Living Pen is built, versioned, and shipped. It is a process skill, and Living Pen is a living codebase.

## What the skill contributes

- **Status first, always:** `git status` / `log` / `diff` before any change. For Living Pen this means checking the working tree before touching the qalam engine, stroke tables, or Arabic typography assets — no blind edits to a live engine.
- **One branch per task, conventional commits (`feat`/`fix`/`docs`) stating the *reason*, not just the description.** Maps cleanly onto Living Pen work: e.g. `feat(qalam): add Naskh stroke smoothing because…`, `fix(arabic): correct lam-alef joining…`. Keeps the engine's history readable in Arabic and English.
- **PR discipline:** title, reason, what changed, how it was tested, screenshots, self-review of the diff. For Living Pen, "screenshots" become rendered frames / short animation previews — the visual proof that a stroke or motion change actually looks right.
- **Conflict resolution by meaning, then re-run tests.** Relevant when two contributors touch the same stroke library, motion plan, or book-school rules: merge the intent, not just the lines, and re-run the drawing tests.
- **Releases:** semantic tags + CHANGELOG; **no push or release without explicit approval, no force-push on shared branches.** This is the skill's hard gate, and it fits Living Pen exactly — the engine must never be force-pushed or published on an agent's initiative.
- **Branch protection, CODEOWNERS, and safe recovery (`rebase`/`reset`/`reflog`).** Adopt CODEOWNERS for the core engine vs. assets vs. docs, so a typography or animation change gets the right reviewer; use `reflog` before any destructive recovery.

## Adaptation to Living Pen (Arabic-first drawing/animation engine)

1. **Workflow:** every feature (new stroke, school, motion plan, Arabic letterform fix) gets its own branch; commit messages in Arabic when the work is Arabic-facing, with the conventional prefix kept in English (`feat`/`fix`/`docs`).
2. **PR template for Living Pen:** add a "visual check" section — before/after rendered frame(s) and, for animation, a short clip or frame sequence — alongside the skill's test evidence.
3. **Quality gates (from the skill, adopted verbatim):** tests pass before the PR; no force-push on shared branches; no push/release without the user's explicit approval.
4. **Recovery:** teach the engine's contributors the safe `rebase`/`reset`/`reflog` sequence from this skill so a bad merge never loses stroke data.
5. **What it does NOT contribute:** no drawing, painting, animation, typography, or Arabic calligraphy technique. It governs the repository around the engine, not the art inside it.

## Bottom line

Adopt the skill as Living Pen's repository discipline: status-first, branch-per-task, reason-first conventional commits, PRs with visual proof, tests before merge, semantic releases — and never push, force-push, or release without explicit user approval.
