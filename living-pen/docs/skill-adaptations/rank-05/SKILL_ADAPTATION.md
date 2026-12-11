# SKILL_ADAPTATION.md — rank 05, repo 100-superskills

Status: **SUCCESS** (retry after earlier 429 block)

- Skill: `agent-tool-instructions` (superskill 28, version 1.2.0)
- Source: `kosif199022-jpg/100-superskills`, branch `main`, path `skills/agent-tool-instructions/SKILL.md`
- Fetched: 1 GitHub call (`get_file_contents`, SHA `eb8e4eb0c8d34859c7e245d3065b1a177a4a0f3a`); no 429 on this retry.
- Verbatim source saved in `SOURCE_SKILL.md` in this directory.

## What the skill is

A meta-skill for writing agent prompts and tool descriptions, plus `SKILL.md` / `CLAUDE.md` / `AGENT.md` files. Its core ideas:

1. **Agent loop, stated up front:** goal, allowed tools, stop condition, budget (max steps and attempts), and human checkpoints (payment, deletion, sending, credentials).
2. **Postcondition:** an observable, checkable proof of "done" — tool success alone is not task success.
3. **Tool descriptions:** for every tool — what it does, when to use it and when not to, every parameter with type, unit, example and side effects, and behaviour on failure.
4. **SKILL.md format:** description starting with "Use when", triggers in Arabic and English, a numbered production pipeline, and quality gates.
5. **Quality gates before delivery:** an explicit stop condition and budget; a human checkpoint for every external action; verify the postcondition.
6. **General rules:** think first (frame task, audience, success criterion, untrusted inputs); every number computed by code; every claim backed by evidence; every "done" has an inspectable output; Arabic in means Arabic out unless asked otherwise.

## How it adapts to Living Pen (القلم الحي)

This skill contributes a lot — not drawing technique, but the discipline that keeps a live Arabic-first drawing/animation engine reliable. Living Pen already runs coordinator/worker agents (drawing, animation, critique, rendering); this skill is the template for instructing them.

- **Agent prompts for Living Pen workers:** every drawing/animation subagent should receive a written prompt with: goal (e.g. "render one 9:16 lyric segment"), allowed tools only (drawing CLI, render, file write — never GitHub push, never external send), a stop condition (e.g. "segment video file exists and passes the visual check"), and a budget (max steps/attempts, so a render loop cannot run away). This directly addresses the build's earlier "1000 agents" sprawl: small, bounded teams with explicit budgets.
- **Tool descriptions for Living Pen tools:** each engine tool needs the skill's full description format — `draw_stroke`, `paint_pass`, `motion_plan`, `render_frame`, `export_video` — with when to use / when not to use, every parameter typed with unit and example (coordinates in px, brush size, colour, duration in seconds, fps), side effects (which files it writes/overwrites), and failure behaviour (e.g. render failure → keep the last good frame, report, do not silently ship a blank frame).
- **Postconditions for art output:** "done" must be observable, not a tool's exit code — e.g. the exported file exists at the expected path, is 1080×1920, has the expected duration, the Arabic lyrics are present and legible, and the audio track is attached. A successful render call that produced a 0-byte or wrong-size file is not done.
- **Human checkpoints:** publishing, sending, deleting, pushing to GitHub, and any payment stay behind a human stop — matching Living Pen's existing rule of never pushing without approval.
- **Living Pen's own SKILL.md / AGENT.md:** should follow this skill's format — a "Use when" description with Arabic and English triggers (e.g. «ارسم»، «حرّك»، "draw", "animate"), a numbered production pipeline (brief → strokes → paint → motion → render → verify), and the same quality gates.
- **Arabic-first:** the rule "Arabic in, Arabic out" reinforces Living Pen's Arabic-first briefs, prompts and typography; tool/parameter names can stay in English, but user-facing output and lyric text stay Arabic.
- **Think-first + evidence:** before executing, frame the scene, audience and success criterion, and treat untrusted inputs (user-supplied clips/links) as untrusted — verify before using them as drawing references.

## What it does NOT contribute

No drawing, calligraphy, colour, motion or typography technique itself; no Living Pen engine code, stroke model, or book-school knowledge. It is a governance/instruction layer around the engine, not a creative one.

## Verdict

**High value as infrastructure.** Adopt its agent-prompt and tool-description templates for every Living Pen agent and tool, and its postcondition/human-checkpoint gates for every delivery. No part of it conflicts with Living Pen's Arabic-first, live-drawing character.
