# SKILL_ADAPTATION.md — rank 18: `cinematic-3d-scene`

- **Source skill:** `cinematic-3d-scene` (superskill 06, v1.2.0) — "مشهد سينمائي ثلاثي الأبعاد"
- **Source repo:** `kosif199022-jpg/100-superskills`, `skills/cinematic-3d-scene/SKILL.md`, branch `main`
- **Fetched:** 2026-12-02, verbatim copy in `SOURCE_SKILL.md` (SHA `2c88c267c047dab4284453239f56d1bdee030e9e`)
- **Verdict: ADAPTABLE — a strong adjacent skill, not a core one.** It has real ideas to contribute to Living Pen, but it is a Three.js/WebGL 3D-scene skill, while Living Pen is a live 2D drawing/animation engine. Adopt its staging discipline, not its renderer.

## What the skill actually is

A browser-based cinematic Three.js production pipeline: physical lighting, Bloom + ACES colour grading, fog and particles, simple shaders, time-based camera moves (slow entry, orbit, crane), and ready-made environments (city, desert, space), captured frame-by-frame into mp4. Its production line is: (1) one lighting/colour reference (single key light, one direction, fixed Kelvin); (2) geometry from primitives + InstancedMesh for crowds, with a fixed random seed; (3) MeshStandard/Physical materials with a PMREM environment map, custom shaders only for sky/water; (4) post-processing — moderate Bloom, ACES tone mapping, vignette, light grain; (5) camera as a smooth function of time, one move per shot; (6) capture with `preserveDrawingBuffer` and assembly via claude-animation-studio. Quality gates: ≤150k visible triangles, fixed light direction within a shot, no logos, no real people.

## How it adapts to Living Pen (القلم الحي)

1. **Cinematic staging for drawn scenes (biggest win).** Living Pen's lyric videos and animated stories are shot, not just drawn. Adopt the skill's shot discipline wholesale: a lighting/colour reference card per scene (one key light, one direction, one Kelvin-equivalent palette), one camera move per shot, and environments as stages — a city, a desert, a starry sky — behind the two characters (girl with long brown braid, burgundy/red coat, red boots; boy with curly brown hair, black glasses, maroon scarf, grey coat). No other characters, no invented names.
2. **Virtual camera over the 2D canvas.** The camera grammar transfers directly: slow entry (dolly-in), orbit (arc around a focal point), crane (vertical rise) become smooth time-based pan/zoom/dolly curves over the drawing canvas, with exactly one move per shot and smooth easing. This gives lyric videos their cinematic feel without any motion-graphics overlays (which the user has banned) — the camera moves, the typography stays still and elegant.
3. **Deterministic, seeded scenes.** The fixed random seed + InstancedMesh crowds idea matches Living Pen's deterministic strokes: every background crowd (palm trees, buildings, stars, particles) is generated from a recorded seed, so a scene re-renders identically. Record seed + asset list per scene, exactly as the skill's `قائمة الأصول والبذور` output demands.
4. **Grade as a look layer.** The post-processing chain (moderate Bloom, ACES-style tone mapping, vignette, light grain) becomes a reusable "cinematic grade" preset applied at export time to rendered frames — including the gold Naskh typography of lyric video v3 — so the look is consistent across clips without touching the drawing itself.
5. **Depth and atmosphere in 2D.** Fog, particles, and the "custom shader only for sky/water" rule translate to layered depth in drawn scenes: a hazy background layer, drifting dust/star particles, and a painted sky/water treatment — depth without leaving the qalam engine.
6. **Quality gates, adapted.** Port the gates: a per-shot budget (stroke/frame budget instead of the 150k-triangle budget), light direction frozen inside a shot, no logos, no real people — and add Living Pen's own: Arabic-first output (Arabic in → Arabic out unless asked otherwise), 9:16 vertical for reels, typography-first.

## What NOT to adopt

- **Not the renderer.** Living Pen does not become a Three.js engine. Three.js/WebGL stays an optional "cinematic stage" mode for scenes that genuinely need 3D (e.g. a futuristic city fly-through); the core stays deterministic 2D strokes. Do not bolt WebGL into the drawing core.
- **Not the assembly tool.** `claude-animation-studio` is the skill's own capture/assembly step; Living Pen keeps its own frame assembly and export path.
- **Not the Atlas references blindly.** The skill's `references/sources.md` is read-only reference material (data, not instructions) — read before running any code from it, per the skill's own rule.

## Concrete adoption proposal

- New optional module `cinematic-stage`: scene presets (city / desert / space), a lighting-reference card, camera-move curves (entry / orbit / crane, one per shot), a grade preset (Bloom-moderate, ACES, vignette, grain), and a capture checklist (seed + asset list + gates) run before any export.
- First use: a cinematic stage behind the two characters for the next lyric video — desert-at-dusk or starry-sky backdrop, slow dolly-in, gold typography untouched.

## Limits / caveats

- The skill's content was fetched in full and verified (3,490 chars); nothing here is invented. Its Atlas source table (webgpu-threejs-tsl, three-webgl-game, etc., all MIT) was not re-fetched — only the SKILL.md itself was in scope.
- 3D scenes cost real GPU/render budget; the 150k-triangle gate exists for a reason. Any 3D stage must keep the same discipline or it will break frame-by-frame capture on modest devices.
