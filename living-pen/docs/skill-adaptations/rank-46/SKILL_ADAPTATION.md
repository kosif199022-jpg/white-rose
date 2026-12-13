# Adaptation: game-dev-web (rank 46) → Living Pen «القلم الحي»

**Source skill:** `game-dev-web` — Web Game Development / تطوير الألعاب للويب (superskill 75, v1.2.0), fetched verbatim into `SOURCE_SKILL.md` from `kosif199022-jpg/100-superskills`, `skills/game-dev-web/SKILL.md`, branch `main`.

## Verdict: useful — the game loop is a drawing/animation loop

Living Pen is a live Arabic-first drawing/animation engine, not a game studio, but this skill's core discipline transfers almost one-to-one: a real-time loop, separated update/render, serialisable state, input handling, and a single-file HTML deliverable. The game-specific parts (win/lose conditions, physics, pixel-art assets) do not transfer; the engine parts do.

## What adapts directly

- **Game loop → animation loop.** The skill's `update(dt)` / `render` split is exactly how Living Pen should drive a living drawing: strokes, ink flow, and character motion advance in `update(dt)`; the canvas paints in `render`. Keeping them separate is what makes playback deterministic and re-renderable.
- **Prototype with simple shapes first, assets later.** For a new scene or character motion, Living Pen should first block the motion with simple shapes (circles, strokes, guides) and only then swap in finished artwork — the same "prototype first" rule.
- **State that saves and restores.** The skill's quality gate "state is saved and restored" maps to Living Pen sessions: a drawing/animation session (strokes, timeline, layers) must be serialisable and resumable, e.g. via localStorage for browser sessions.
- **Input: keyboard + touch.** Living Pen is touch-first on mobile; the skill's insistence on both touch and keyboard input is a ready-made checklist for pen/stylus, finger, and keyboard shortcuts.
- **60 fps on an average phone.** The skill's performance gate is a good Living Pen gate too: smooth ink and animation on a mid-range mobile, with a frame budget that forces cheap per-frame work.
- **Single-file HTML deliverable.** The skill ships `game.html` as one self-contained file; Living Pen's animated outputs (reels, lyric videos, living drawings) benefit from the same packaging discipline — one HTML file that plays anywhere.
- **Think first, Arabic in → Arabic out.** The skill's general rules (frame the task, audience, success criterion, and untrusted inputs before executing; Arabic input means Arabic output) match Living Pen's Arabic-first brief exactly.

## What does not transfer

- Win/lose conditions, scoring, and "what the player does every 10 seconds" — Living Pen has viewers and a timeline, not players.
- Simple physics and pixel-art game assets (`pixel-art-game-assets`, Phaser/Three.js game scaffolding) — Living Pen's assets are hand-drawn characters, calligraphy, and ink, not game sprites.
- The Atlas sub-skills (Phaser 2D, Godot GDScript, Unity ECS, Rust bracket game loop) are game-engine patterns; only the loop/state ideas survive, not the engines themselves.

## Concrete takeaways for Living Pen

1. Adopt the `update(dt)` / `render` split as a hard architectural rule in the animation engine.
2. Make every animation session saveable/restorable (serialised timeline + strokes).
3. Keep the 60 fps on mid-range mobile gate as a release check for animated deliverables.
4. Keep the single-file HTML packaging habit for shareable animated output.
5. Keep the touch + keyboard input checklist for the drawing surface.

## Note on the fetch

Fetched successfully on the first GitHub call (no 429). The previous BLOCKED note in this directory is replaced by this file.
