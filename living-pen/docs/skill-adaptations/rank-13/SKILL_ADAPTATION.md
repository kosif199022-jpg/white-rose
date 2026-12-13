# SKILL_ADAPTATION — rank 13 · brand-identity-logo (الهوية البصرية والشعار)

Source: `skills/brand-identity-logo/SKILL.md`, repo `kosif199022-jpg/100-superskills`, branch `main` (v1.2.0). Fetched successfully via the GitHub connector; verbatim copy in `SOURCE_SKILL.md`.

## Verdict: directly useful — Living Pen needs a brand identity of its own, and its drawings must carry it

This skill is not about drawing technique; it is about giving a project a coherent visual identity. Living Pen (القلم الحي) is itself a product that will be seen, shared, and recognised — it needs exactly what this skill produces: a logo, a colour palette with checked contrast, harmonised Arabic/Latin type, a voice, and reusable templates. The adaptation is therefore twofold: (1) build Living Pen's own brand kit, and (2) let Living Pen's drawing engine *produce* brand assets for the user.

## What transfers, adapted

1. **The questionnaire first (الاستبيان).** Before any logo work, Living Pen should ask the three values, the audience, the competitors, and what the brand must *not* resemble. In the engine this becomes a short Arabic-first intake step (a few questions, defaults offered) that feeds every later choice — palette, stroke character, type. The skill's rule "think first: frame the task, audience, success criterion" fits Living Pen's own workflow: no drawing before framing.
2. **Three radically different logo directions as SVG, then refine one.** Living Pen's deterministic stroke engine is ideal for this: generate three distinct directions (e.g. a qalam-nib mark, a flowing ink-stroke mark, a geometric mark) as vector strokes, let the user pick one, then refine it with the engine's painting passes. The "three directions, then refine" discipline prevents the common trap of polishing the first idea.
3. **Colour palette with roles and code-checked WCAG AA contrast.** Living Pen drawings are often shown over paper textures, video frames, and social templates. Adopt the skill's role system (primary, secondary, accent, background, text) as a `tokens.json` the engine reads, and check every colour pair by code before use — never by eye. This matters doubly for Arabic calligraphic work, where thin gold strokes on light paper can fail contrast while looking fine at full size.
4. **Arabic + Latin type in the same mood.** Living Pen is Arabic-first, but its output (watermarks, titles, social templates) often mixes Arabic and Latin. The skill's rule — one mood, both scripts, explicit sizes — becomes a typography token set (e.g. Naskh-style Arabic paired with a matching Latin serif/sans, with a size scale) that the engine applies consistently instead of picking fonts per scene.
5. **Three logo variants: primary, icon, monochrome.** The engine should output each Living Pen logo (and any user brand it creates) in these three forms: full lockup, small icon (legible at 24px — the skill's quality gate), and a single-colour version with **no gradients**. The monochrome rule is a real constraint for the engine: ink-stroke logos must survive as pure black-on-white, which is also how they will be stamped, watermarked, or cut.
6. **Outputs: `logo.svg ×3`, `brand.md`, `tokens.json`, `templates/`.** Adopt this exact output bundle as Living Pen's brand-kit export: a one-page `brand.md` usage guide, machine-readable tokens, and templates (cover, square post, story, card) that the engine can render with the user's own drawings inside them.
7. **Brand voice (نبرة الصوت).** The skill includes voice/messaging: Living Pen's captions, titles, and UI copy should speak in one consistent Arabic voice (the engine's existing warm, literary register), defined once in the brand kit rather than improvised per video.

## What does NOT transfer

- The skill is a *production pipeline for a brand*, not a drawing method: it contributes nothing to stroke generation, animation timing, or motion planning. It should sit **around** the engine (intake → identity → templates) rather than inside the drawing core.
- Its Atlas source skills (`generate-logo`, `brand-book-assembly`, etc.) are references only; Living Pen implements the pipeline with its own engine, it does not execute their code.

## Quality gates to keep (verbatim spirit)

- Logo legible at 24px.
- No gradients in the monochrome variant.
- Every colour has a measured contrast against its background.
- Every number computed by code, every claim evidenced, every "done" backed by a checkable output.
- Arabic in → Arabic out unless the user asks otherwise.

## Suggested Living Pen integration

- New command/flow: `brand-kit` — intake questionnaire → 3 SVG logo directions → palette + type tokens (contrast-checked) → `brand.md` + `tokens.json` + templates.
- The engine's existing gold-Naskh lyric-video typography becomes one entry in the token set, not a one-off choice.
- Living Pen's own identity (logo, palette, voice) should be built with this pipeline first, as the reference example.
