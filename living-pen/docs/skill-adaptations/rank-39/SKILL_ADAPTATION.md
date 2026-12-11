# SKILL_ADAPTATION.md — rank-39: explainer-edu-animation (100-superskills)

**Status: SUCCESS — fetched 2026-12-02, 1 GitHub call, no 429.**
Source: `kosif199022-jpg/100-superskills`, `skills/explainer-edu-animation/SKILL.md` (main, v1.2.0, superskill 05, «أنيميشن تعليمي توضيحي»). Verbatim copy in `SOURCE_SKILL.md`.

## What the skill contributes

This is a strong, direct fit for Living Pen — not a marginal one. It is a production pipeline for simplified Arabic-first explainer videos (science, history, economics, products): one idea per scene, flat clear style, diagrams that move with the narration, a progress bar, suggested voiceover, and checked scientific accuracy.

## Adaptations for Living Pen (live Arabic-first drawing/animation engine)

1. **One idea per scene, drawn live:** Break a concept into 3–6 causal steps, one sentence each. Living Pen draws each step's diagram stroke-by-stroke in real time instead of cutting to a pre-rendered slide — the drawing itself is the explanation. One moving element per stage; camera mostly static.
2. **Progress bar as a drawing element:** Render the stage bar at the bottom as a Living Pen stroke (e.g. a line that fills / dots that ink in as stages complete), so it belongs to the drawing rather than sitting on top as a UI overlay.
3. **Voiceover pacing → stroke pacing:** 2.5 words/second narration; on-screen text shorter than the spoken text. Time each stroke sequence to that pace, and keep on-screen Arabic text to one line per stage, large (≥40px equivalent), high contrast (4.5:1).
4. **Accuracy gate before drawing:** Every scientific claim is checked against a source or deleted — Living Pen must not draw a wrong diagram beautifully. Emit a short «ملخص الدقة العلمية» (accuracy summary) with each explainer, as the skill requires.
5. **Teach-back test:** After rendering, test on a virtual student: can the idea be re-explained from the video alone? If not, simplify the drawing, not the narration.
6. **Outputs:** `STORYBOARD.md` with voiceover text, plus the rendered video (the skill's `index.html + mp4` becomes Living Pen's animated render). Flat, clear style suits the qalam stroke engine well; keep diagrams schematic, not decorative.
7. **Atlas ingredients to reuse:** diagram skills (3135-diagram, 518-diagram-gen), process-infographic (x4919-visual-gen), teaching blocks (1178-teaching-block-synthesized, 1388-skill-teaching), ELI5 simplification (2437-education) — all listed in the source as the skill's components.

## What does NOT transfer

- The skill's production step names `claude-animation-studio` — Living Pen replaces that tool with its own engine; the pipeline steps, not the tool name, are what carry over.
- No motion-graphics excess: the skill's discipline (one moving element, one text line) already matches Living Pen's typography-first restraint; do not add animated overlays beyond the drawing itself.

## Verdict

High value. Adopt as a core Living Pen explainer mode: «شرح متحرك يُرسم حياً» — a concept decomposed into 3–6 drawn steps, narrated at 2.5 words/second, with a drawn progress bar and a checked accuracy summary.
