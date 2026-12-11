# Adaptation — ai-art-style-library (rank 06) → Living Pen

- **Source:** `skills/ai-art-style-library/SKILL.md`, repo `kosif199022-jpg/100-superskills`, branch `main`, superskill 20, version 1.2.0. Fetched successfully on retry (1 GitHub call, no 429). Verbatim copy: `SOURCE_SKILL.md` (SHA reported by GitHub: `f7178310b25fbe6886483e0944ef5ccc0bed6cf8`).
- **Verdict: directly useful.** This is a style dictionary, and Living Pen needs exactly that — a named, reusable style system — but translated from *prompt keywords* into *drawing parameters*.

## What transfers

- **Style Lock → Living Pen style preset.** The skill's core idea is to lock a style in exact words before generating anything. In Living Pen that lock becomes a deterministic preset, not a prompt: palette, line weight and character, fill/texture, shading and light direction, edge treatment, and motion character. Once locked, the same preset must drive every frame/scene of a piece.
- **The style catalogue maps to stroke/painting choices:**
  - سينمائي واقعي (cinematic realistic): muted graded palette, soft directional light, fine detail strokes, restrained line.
  - أنمي (anime): clean bold outlines, flat colour blocks, cel shading, large expressive eyes/faces where characters apply.
  - كلاي (clay): thick soft forms, rounded edges, matte texture, visible hand-made unevenness.
  - أكواريل (watercolour): translucent washes, bleeding edges, light paper texture, low outline weight.
  - خط حبر (ink line): black ink stroke dominant, hatching for shade, minimal colour.
  - إيزومتريك (isometric): fixed-angle geometry, clean vector-like edges, flat shading.
  - سايبر (cyber): neon accents on dark ground, glow, sharp geometric lines.
  - فيلم 35mm قديم (vintage 35mm film): warm faded palette, grain, soft contrast.
  - رسم أطفال (children's drawing): simple shapes, bright flat colours, wobbly uneven lines.
- **Match light/lens to style, in drawing terms.** The skill warns anime needs no `f/1.4` — i.e. don't import another style's settings. In Living Pen: don't apply realistic soft-shading or film grain to an anime or children's-drawing preset; each preset owns its light, texture and line rules.
- **Consistency gate.** Test the locked style on two different subjects before committing to a full piece — in Living Pen, two different scenes/characters — and require the style to read as the same hand across both.
- **Legal guardrail, kept as-is.** Describe style properties; never use studio or artist names as parameters. This matters for Living Pen presets too: name presets by their visual properties, not by a studio/artist.
- **Arabic-first naming.** The skill already triggers on Arabic («ستايل صورة»، «اسلوب فني»، «انمي»، «واقعي سينمائي»، «اكواريل») and requires Arabic-in → Arabic-out. Living Pen style presets should carry Arabic names and descriptions first, with English as a secondary label.

## What does NOT transfer

- **Step 4 of its pipeline (go to `image-prompt-forge` with the lock) does not apply.** Living Pen is the generator: it draws and animates with its own qalam engine. There is no prompt-forge step; the Style Lock feeds the engine's stroke/painting/motion parameters directly.
- **Prompt keywords, lens settings and per-style negatives are not in this file.** The fetched SKILL.md is an index/orientation document: it names the styles and the workflow but contains no actual per-style keyword blocks, lighting/lens values, or negative lists. Those details (if they exist) live in its `references/sources.md` / Atlas sources, which were out of scope for this fetch. Living Pen must therefore *derive* each preset's concrete stroke parameters itself and validate them visually — it cannot import ready-made prompt text from this file.
- **Its outputs (`style-lock.txt`, `style-sheet.md`) become Living Pen artefacts:** a machine-readable style preset (parameters) plus a human-readable style sheet showing the same style on sample subjects, in Arabic.

## Suggested Living Pen use

1. User picks a mood/audience, then a style from the catalogue (Arabic name first).
2. Living Pen loads/creates the matching style preset (Style Lock) and shows a two-subject style sheet for approval.
3. The preset is frozen for the whole piece; any change creates a new named preset, never a silent drift.
4. Quality gates before delivery: style consistent across frames, no studio/artist names in any preset, negatives expressed as drawing rules (e.g. "no photorealistic shading in anime preset").

## Limits / notes

- No secrets, tokens or credentials were involved or copied.
- Nothing was pushed to GitHub; files are staging-only under `~/workspace/living-pen-build/stage/100-superskills/skill-docs/rank-06/`.
