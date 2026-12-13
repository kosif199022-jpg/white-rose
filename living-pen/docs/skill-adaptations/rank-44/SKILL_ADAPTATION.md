# SKILL_ADAPTATION.md — frontend-react-app (rank 44 / superskill 53)

**Source:** `skills/frontend-react-app/SKILL.md` in `kosif199022-jpg/100-superskills` (main), version 1.2.0 — fetched verbatim into `SOURCE_SKILL.md` (SHA 497b45e17c5bd593e5a7fca1d1d9d1319d8df153). No 429 encountered; 1 GitHub call used.

## What the skill contributes to Living Pen

This skill is directly relevant — it is the playbook for the **user-facing shell** of Living Pen (القلم الحي), the live Arabic-first drawing/animation engine. The engine core (strokes, qalam, motion plans) is not React, but everything the user sees and touches should be built exactly this way:

1. **Folder structure — `features/` + `ui/`.** Living Pen's studio UI maps cleanly onto this: one feature folder per capability — `features/canvas/` (drawing surface, stroke capture), `features/timeline/` (animation playback/scrubbing), `features/brushes/` (qalam styles, ink, paper), `features/export/` (video/render output) — each with its own components and hooks, plus `ui/` for shared controls (buttons, sliders, colour pickers, Arabic-labelled dialogs).
2. **Simple state management.** The drawing state (current stroke list, active brush, playback position) should stay in one simple store with clear actions — no over-engineered state layer. Canvas frames and the timeline are derived from that state, not duplicated in it.
3. **One API layer, with loading / error / empty states for every screen.** The studio's screens (project list, gallery, export progress) each get all three states, in Arabic: a project list that is empty shows an inviting empty state, not a blank page; a failed render shows a clear Arabic error with a retry action.
4. **Schema-validated forms with clear Arabic messages.** Settings forms (canvas size, frame rate, export format, project name) validated with zod, with Arabic error messages — fitting Living Pen's Arabic-first rule ("العربية مدخلاً تعني العربية مخرجاً").
5. **TypeScript discipline — no `any`.** Strict typing across the UI, including stroke/point/animation-frame types, so the compiler catches mismatches between the engine core and the UI instead of the user discovering them at runtime.
6. **Verification before delivery.** `npm run build` with zero errors, component tests for the core UI (toolbar, timeline, canvas controls), and real-browser screenshots of the studio — the same quality gates this skill demands.

## What does NOT transfer

- The skill assumes a conventional data-fetching web app (React/Next.js/Vue + API). Living Pen's hot path is the canvas: real-time stroke rendering and animation playback at 60 fps. That performance-critical core should stay in plain canvas/WebGL code, not be forced into React re-renders — React owns the chrome (panels, timeline, dialogs), the engine owns the pixels.
- Routing matters little for a single-studio app; a lightweight view switch (draw / animate / export) is enough, not a full router.

## Verdict

**High value for the studio UI layer.** Adopt its structure (features/ + ui/), its state discipline, its loading/error/empty rule, zod + Arabic messages for forms, and its build/test/screenshot gates — while keeping the drawing engine itself outside React's render loop.
