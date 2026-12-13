# Skill Adaptation — Rank 29: davinci-resolve-pipeline

**Source:** `kosif199022-jpg/100-superskills`, `skills/davinci-resolve-pipeline/SKILL.md` (branch main, superskill 102, v1.2.0) — fetched successfully, 1 GitHub call, no 429.
**Verdict:** Strongly relevant — but as a *finishing/export pipeline*, not as a drawing engine. Living Pen draws and animates live; this skill governs what happens after the frames exist.

## What transfers directly

1. **Timeline discipline (A → B).** Living Pen's live drawing session is the "timeline A" that must never be mutated after capture: keep the original stroke/motion plan immutable, and do all cutting, colour work and assembly on a dated working copy (B). This matches Living Pen's deterministic, replayable design.
2. **Named tracks by role.** The OVERLAY / GFX / SUBTITLE / AMBIENCE / SFX / MUSIC track scheme maps cleanly onto Living Pen's layered output: drawn strokes (GFX), Arabic typography/lyrics (SUBTITLE), ambient music and sound effects (AMBIENCE/SFX/MUSIC). Adopt the same naming so exported projects stay readable in any editor.
3. **Colour-node order EXPOSURE → WB → CST → CONTRAST → SAT → LOOK.** Living Pen renders flat vector-style frames; a fixed grading order gives its exported reels a consistent, warm, filmic look (especially the gold Arabic typography) instead of ad-hoc per-clip tweaks. The LOOK node stays separate and optional.
4. **Quality gates.** Dry-run before any batch operation; no "OK" verdict without measurement (Scopes / face detection → in Living Pen terms: frame inspection + ffprobe verification); delete/rewrite/upload only with explicit user approval. These gates should wrap Living Pen's render step verbatim.
5. **Render verification with ffprobe.** After assembling a final video (e.g. a lyric video), verify resolution, frame rate and duration against the timeline before delivery — exactly the check Living Pen's final-video step needs.
6. **Work log (`edit-log_<date>.md`) and marker registry.** Living Pen already keeps step-by-step progress notes for the user; this skill's Markdown work log and colour-coded marker registry (CUT_REVIEW, CHAPTER) give that habit a fixed format, including chapter markers at scene changes (first at frame 0).
7. **Audio standards.** −14 LUFS, −1 dBTP peak, ≤ 6 dB between adjacent scenes — directly applicable to Living Pen's song/lyric videos, where a downloaded Instagram audio track must sit evenly under the animation.
8. **Graceful degradation.** When the Resolve Scripting API is absent, the skill falls back to a manual guide. Living Pen should do the same: when a tool (ffmpeg, a codec, an API) is missing, produce a clear manual checklist instead of failing silently.

## What does NOT transfer

- The DaVinci Resolve Scripting API itself (`DaVinciResolveScript`, Studio-only external scripting, `AddRenderJob`) is not part of Living Pen and must not become a dependency; Living Pen renders with its own Python/ffmpeg pipeline. Only the *workflow shape* (doctor check → timeline → working copy → grade → mix → render → verify) is borrowed.
- Fusion nodes, Log/LUT camera workflows and the 16-colour Resolve marker palette are Resolve-specific; Living Pen keeps its own colour system and marker vocabulary.
- The `scripts/resolve_pipeline.py` tool is not copied; if a Resolve export path is ever wanted, it belongs in an optional exporter module, not in the core engine.

## Adaptation plan for Living Pen

- Add an **export/finishing stage** to Living Pen's pipeline that mirrors this skill's 8 steps: doctor check (ffmpeg present?) → immutable source timeline → dated working copy → bad-segment review marks → fixed grading order → subtitle track in the safe area with chapter marks → audio normalisation (−14 LUFS / −1 dBTP) → render + ffprobe verification → Markdown edit log.
- Reuse the track-role names (OVERLAY, GFX, SUBTITLE, AMBIENCE, SFX, MUSIC) in Living Pen's compositor so projects open cleanly in Resolve if the user ever finishes there.
- Keep the quality gates as hard rules in the render step: no delivery without ffprobe verification, no destructive action without explicit approval.

## Contribution rating

**High (finishing/export discipline).** It does not teach Living Pen how to draw, but it teaches it how to finish, verify and deliver professional video — the exact gap between a good animation and a shippable reel.
