# SKILL_ADAPTATION.md — trend-animation-styles → Living Pen (القلم الحي)

- **Source skill:** `trend-animation-styles` (superskill 02, v1.2.0), repo `kosif199022-jpg/100-superskills`, path `skills/trend-animation-styles/SKILL.md`
- **Source verbatim:** `SOURCE_SKILL.md` (same directory)
- **Target repo:** `kosif199022-jpg/living-pen`
- **Date:** 2026-12-02
- **GitHub calls used:** 3 of 4 (root listing, SKILL.md fetch, skill-dir listing). No 429 encountered. Not blocked.

## 1. What the skill teaches

A ready-to-execute library of nine trending animation styles, each defined by a
colour palette, typeface, motion rules, and a code snippet:

1. **Kinetic typography** (كينتك تايبوغرافي) — moving type as the main actor.
2. **Glassmorphism UI motion** (موشن الواجهات الزجاجية) — frosted-glass panels in motion.
3. **Lo-fi** — grainy, low-fidelity, nostalgic texture.
4. **Paper cut-out** — layered paper shapes with paper shadows.
5. **Isometric** — 3D-looking scenes on a 2D isometric grid.
6. **Self-drawing line art** — lines that draw themselves.
7. **Data-in-motion** — charts and numbers animated as story.
8. **Glitch / Neon** — digital glitch and neon-on-black.
9. **Documentary explainer style** (أسلوب الوثائقيات التوضيحية).

Production pipeline (in order): pick goal + platform → choose ONE style from the
table (or two harmonious ones) and justify the choice → open the style sheet
(colours, fonts, speeds, allowed easings, prohibitions) → generate `DESIGN.md`
from the sheet → hand off to `claude-animation-studio` for execution → add a
style touch to every scene (grain, glow, guide lines, paper shadows) as a living
background layer → review against the "automated-design tells" checklist and
remove them.

Quality gates (no delivery before passing): one dominant style, no mixing three
styles; every scene has at least three layers (living background, content,
touches); no purple-blue gradients and no neon-on-black unless the style itself
demands them.

Outputs: the chosen style sheet, `DESIGN.md`, CSS/GSAP snippets for the style.
Deterministic Python 3.10+ scripts/templates are referenced (in `scripts/` and
`templates/`); written references live in `references/styles.md`, with Atlas
source excerpts in `references/sources.md` (read-only reference, MIT/Apache-2.0,
composed from the KOSIF Atlas: 100-ui-motion, 95-awwwards-motion, 3438-ux-design,
2690-build-web-data-visualization, 1394-stark).

Trigger phrases (EN/AR): "trending animation style", "kinetic typography",
"cut-out animation", "isometric animation", "line art animation", "glitch" /
«ستايل انميشن»، «أسلوب ترند»، «انميشن زي»، «كينتك»، «تايبوغرافي متحركة».

## 2. How Living Pen adopts it

Living Pen (القلم الحي) is a deterministic qalam (pen) drawing/animation engine:
strokes, painting passes, motion plans, and book schools. The skill's style
library becomes Living Pen's **style layer** — a named style preset applied on
top of stroke plans, not a replacement for them:

| Source style | Living Pen adoption |
|---|---|
| Kinetic typography | Arabic calligraphy strokes animated word-by-word / letter-by-letter; the pen itself is the kinetic actor. Fits the lyric-video work (gold Naskh, 9:16) already in the project. |
| Self-drawing line art | Native fit: the qalam stroke engine already draws lines progressively — stroke-dash / stroke-reveal is the engine's core motion. |
| Paper cut-out | Layered flat shapes with offset paper shadows, rendered as deterministic fill passes with hard edges (no gradients). |
| Isometric | Isometric grid guides as a background layer; strokes snapped to 30° axes. |
| Lo-fi | Grain pass (deterministic noise texture) over the living background layer; muted palette. |
| Glassmorphism UI motion | Frosted panels behind overlay UI (titles, captions) — used sparingly, only for interface chrome, never for the artwork itself. |
| Data-in-motion | Numbers/charts drawn by the pen as story beats (count-ups traced as strokes, bars growing). |
| Glitch / Neon | Restricted use: only when the style explicitly demands it (per the skill's own gate — no neon-on-black by default). Implemented as slice-offset passes. |
| Documentary explainer | Calm pacing, guide lines, annotated diagrams — the default "book school" register. |

Adoption rules carried over unchanged from the skill:

- One dominant style per piece (max two harmonious); never three.
- Every scene keeps three layers: living background, content, style touches.
- Style choice is recorded in a `DESIGN.md` generated from the style sheet
  before any frames are rendered.
- Style touches (grain, glow, guide lines, paper shadows) are a background
  layer, never pasted over the artwork.
- Arabic in → Arabic out unless asked otherwise; the skill's checklists
  (quality gates, "automated-design tells") are run before delivery.

## 3. Implemented vs spec-only

**This staging task is documentation only — no Living Pen code was written or
changed here, and nothing was pushed to GitHub.**

- **Spec-only (defined here, to be implemented in the build):** the style-preset
  mapping table above; the `DESIGN.md`-first workflow; the three-layer scene
  rule; the quality gates. These are adaptation decisions recorded for the
  build, not running code.
- **Already implemented in Living Pen (pre-existing engine capability, not
  built by this task):** deterministic stroke drawing (self-drawing line art),
  painting passes, motion plans — the engine primitives the styles sit on.
- **Not fetched / not verified:** `references/styles.md` and
  `references/sources.md` inside the skill dir were not retrieved (call budget
  kept at 3 of 4; the `references/` listing was not expanded). Their per-style
  palettes, fonts, speeds, and code snippets are therefore NOT included here —
  the build must fetch them (or the skill's `scripts/`/`templates/`) before
  implementing exact palettes and easings. Do not invent palette hex values or
  easing curves from memory.
- **Not applicable as-is:** the skill's `claude-animation-studio` handoff and
  its CSS/GSAP snippets target web animation; Living Pen renders with its own
  pen engine, so snippets must be translated to stroke/motion plans rather
  than copied verbatim.

## 4. Sources

- `SOURCE_SKILL.md` — verbatim `skills/trend-animation-styles/SKILL.md`
  (SHA d8ecc77fd59c8302091340ba23c8da039d05af9b), fetched 2026-12-02.
- Skill dir listing: `SKILL.md` (5,630 bytes) + `references/` directory.
- Upstream Atlas skills cited by the source (not fetched): 100-ui-motion,
  95-awwwards-motion, 3438-ux-design, 2690-build-web-data-visualization,
  1394-stark (MIT / Apache-2.0).
