# Lesson: cartoon-short-kit — a small JS cartoon-short engine

- **Source zip:** cartoon-short-kit
- **Date:** 2026-12-03
- **Licence:** No licence file is present in the zip. The README notes the kit is built on github.com/mromidev/claude-animated-shorts (MIT) — that licence covers the base pen library it fetches, not necessarily this kit itself. Lessons only; no source code is embedded in this lesson.

## What it is

A compact pipeline that turns a voiceover into a finished vertical cartoon short: a 3D world rendered in headless Chromium with flat painted character cards inside it, a procedural paint library for textures, a motion helper library, a worked example ("The Soldier Who Never Left", 19.72 s, 592 frames at 30 fps), and tools for word timing, frame rendering, contact sheets and final encoding with QA.

## RULES

### Pipeline and architecture

1. Drive the whole short from one voice track: story, shots, music and effects all hang off the narration timeline, so audio in and finished video out is a single chain.
2. Keep the engine separate from the story: renderer, motion helpers, painters and cast live in the engine, while one story file per short holds its shots, cameras, lights, actors and effects.
3. Render in a headless browser at the final frame size (1080×1920, 30 fps) so the preview is exactly what ships, with no second renderer to drift from it.
4. Put flat painted character cards inside a real 3D world: the cards stay cheap and readable while the world supplies depth, shadows and camera parallax for free.
5. Make every frame a pure function of the frame number — shot, light, camera, world state, actors and effects each computed from the frame — so rendering is deterministic and can resume at any frame.
6. Bootstrap each new short from a setup script that fetches the 3D library and the base pen library, so every project starts from the same known-good tree.

### Motion

7. Smooth every move with a smootherstep curve so starts and landings are soft; a straight linear interpolation reads as mechanical.
8. Give every move an ease that matches its meaning: ease-out for fast bursts, ease-in for weight, overshoot for pops and arrivals, a wind-up before a big action, and a spring for a settling wobble.
9. Never let a held shot freeze: add a slow constant push-in during holds so the frame always breathes, even when nothing else moves.
10. Route multi-key camera moves through a spline so the path curves smoothly instead of cornering at each keyframe.
11. Add short impact shakes at stamps, collapses and reveals: a few frames of alternating offset that decays to zero, not a random jitter.
12. Give every on-screen character idle life — a slow breathing bob, a small sway and a head tilt — each seeded differently per character so no two move in sync.
13. Blink on a seeded irregular cycle, roughly every half-second to two seconds with a few frames of lid, so each character has its own blink rhythm.
14. Drive walks by phase and distance: step phase comes from speed and stride length, and feet are planted by travelled distance, not by clock time.

### Paint and look

15. Paint every texture procedurally on a canvas with a seeded random generator, so the same seed always gives the same wood, stone, grass or plaster.
16. Build each material in layers — flat base colour, grain strokes along the material's direction, speckle, then edge darkening and highlights — never a single flat fill.
17. Let age live inside the texture: moss gathers low near water, rot holes crack outward, rust spots cluster — decay is painted, not bolted on as a separate object.
18. Shade the 3D world with flat toon materials and a two-step gradient map, so light lands in readable bands instead of smooth gradients.
19. Draw ink as a separate normal-plus-depth pass and derive outlines from depth jumps and surface creases, so edges follow the geometry instead of being hand-drawn.
20. Keep character cards out of the world-ink pass: their outlines come from the painted card itself, and the world must never outline them.

### Character and cast

21. Define the cast as data: one outfit table per character (tunic, skin, helmet, props, build) so a new character is a row in a table, not new drawing code.
22. Draw a character back-to-front in layers — cape, legs, back arm, torso, front arm, props, head, face — so overlap order is always correct.
23. Give arms a small vocabulary of named poses (hang, point, wave, hip, reach, shield, cross, cheek, thumb) built from three-point curves, and choose poses by story beat, not by frame.
24. Encode expressions as face data (eye shapes, brow offsets, mouth shape) in a table, so changing an expression is one word and the same face works on every character.
25. Age a character by changing its outfit data — paler palette, worn metal, beard, old helmet — rather than redrawing the figure.

### Story to shot

26. Plan the short as a shot list with frame ranges and a light per shot; the shot is the unit of story, camera, light and world state.
27. Time shots to the voice: each phrase of narration owns a shot, and shot boundaries sit in the gaps between phrases.
28. Change the light with the story beat — warm low sun for collapse and memory, bright day for the present — and widen the shadow reach as a shot opens up.
29. Use depth of field as a story tool: rack focus from the distant subject to the hero when attention must move, and widen the blur when a reveal needs isolation.
30. Mark story events with effects tied to shots — leaves for passing years, dust for a collapse, floating Z-letters for sleep, drips for rot — rather than generic decoration.

### Timing and audio

31. Get word timings first: transcribe with word timestamps when possible, otherwise detect speech segments by silence and align script phrases to them by syllable count.
32. Spread words inside a phrase by syllables, not evenly by word count, because long words take longer to say.
33. Build the music bed from a chord loop with simple synthesized instruments, stop it on the line that matters most, duck it under the voice with an envelope follower so words stay clear, and place each sound effect on its frame cue.

### Render and QA

34. Render frames through a headless browser driving the same page, saving one JPEG per frame, with resume support so a crashed render continues instead of restarting.
35. Encode with loudness normalization and a fixed frame rate, then run automatic QA: detect frozen spans, black spans, and measure loudness.
36. Make a contact sheet of stills at the end — a grid of small frames is the fastest way to eyeball the whole short's pacing and look at once.

## KNOWLEDGE

The Pen learns a complete, small, reproducible recipe for a cartoon short: voice-first planning, a shot list as the single source of truth, deterministic per-frame rendering, and a strict split between engine (reusable) and story (per-short). From motion.js it takes an ease vocabulary — smootherstep, ease-out, overshoot, anticipation, spring — plus the rules that holds must creep, paths must spline, impacts get decaying kicks, and every character gets seeded idle life and blinks. From paint.js it takes seeded procedural textures built in layers, age painted into the material, flat toon shading, and ink derived from a normal-plus-depth pass with cards excluded. From roman.js it takes the cast-as-data pattern, back-to-front layered drawing, a named arm-pose vocabulary, and expressions as a face table. From story.js it takes shot planning timed to narration phrases, light and focus as story tools, and effects tied to beats. From timing.py it takes the two-tier timing strategy (word-timestamp transcription first, silence-based syllable alignment as fallback). From audio.py it takes synthesized beds, ducking, and frame-cued effects. From the render tools it takes headless frame rendering with resume, loudness-normalized encoding, freeze/black QA, and contact-sheet review.

Plug-in points for the Pen: motion.js maps to the Pen's motion plans (eases, splines, kicks, idle, blink, walk); paint.js maps to its painting passes (seeded textures, layered materials, ink pass); timing.py maps to shot timing (phrase-to-frame alignment); story.js maps to its shot-plan structure; audio.py maps to its sound-bed and cue system.

## CODE

Demo: `cartoon_short_kit_demo.py` — an original Python cartoon-shot timing tool. It takes a beat list and a words-per-second rate, computes each shot's duration and frame range, validates the sheet against pacing rules (minimum and maximum shot length, minimum gap, maximum narration rate, hook length, total length), and prints a timed shot sheet. It was run with `python3 cartoon_short_kit_demo.py` (exit 0). Real output:

```
Cartoon-shot timing sheet  |  30 fps  |  2.80 words/s  |  gap 0.35s
------------------------------------------------------------------------------------------------
shot       words    start     end    dur       frames  line
------------------------------------------------------------------------------------------------
hook          11    0.00s   3.93s  3.93s   f   0-118   A Roman soldier stood guard at a bridge for 30 years,
refuse         5    4.28s   6.06s  1.79s   f 128-182   refusing to leave his post.
collapse       7    6.41s   8.91s  2.50s   f 192-267   Even when the empire collapsed, he stayed.
crazy          4    9.26s  10.69s  1.43s   f 278-321   People called him crazy.
workers        7   11.04s  13.54s  2.50s   f 331-406   But when workers finally removed his helmet,
inside         6   13.89s  16.04s  2.14s   f 417-481   they discovered a message carved inside:
shock          5   16.39s  18.17s  1.79s   f 492-545   The bridge is not safe.
under-a        2   18.52s  19.24s  0.71s   f 556-577   Beneath it,
under-b        9   19.59s  22.80s  3.21s   f 588-684   the wooden supports had been slowly rotting for centuries.
------------------------------------------------------------------------------------------------
TOTAL: 9 shots, 56 words, 22.80s, 684 frames

PACING WARNINGS:
  ! shot 'under-a' is only 0.71s (2 words) — below the 0.8s minimum; add a held beat or merge it
```

A second run at 4.50 words/s also passed (exit 0) and correctly flagged the rate as too fast plus the same short 'under-a' shot — the validator catches both problems.

## EXERCISES

1. Take a 30-second narration script of your own, split it into phrases, and build a shot list where every shot boundary falls in a gap between phrases.
2. Implement the five eases from the motion vocabulary (smootherstep, ease-out, overshoot, anticipation, spring) and plot their curves over 0–1 to compare their shapes.
3. Add a slow push-in creep to a static camera hold and measure how much the field of view changes over 3 seconds; decide the largest creep that still feels still.
4. Write a seeded procedural texture painter for wood planks (base colour, grain strokes, knots, edge darkening) and show that the same seed reproduces the same texture.
5. Paint the same stone wall twice — once new, once aged — by adding moss low, cracks and darkening, and list exactly which layers changed.
6. Define a cast of three characters as outfit data only (colours, props, build) and describe how each would change when aged 30 years, without redrawing anything.
7. Build a named arm-pose vocabulary of six poses from three-point curves and assign each pose to a story beat in a short dialogue scene.
8. Time a 20-second voiceover two ways — by word count and by syllables — and report how far apart the two word-timing tables land.
9. Design a music bed that stops on the single most important line of a short, and write the cue list (frame, sound, gain) for every effect in that short.
10. Render a 5-second test, build its contact sheet, and run freeze/black detection on it; fix whatever the QA flags before calling the test done.

## Honesty Note

Files read in full (sizes verified with `find`):

- README.md — 956 B
- engine/index.html — 361 B
- engine/main.js — 31,418 B
- engine/motion.js — 3,826 B
- engine/paint.js — 11,477 B
- engine/roman.js — 18,980 B
- example/soldier/audio.py — 9,194 B
- example/soldier/story.js — 14,033 B
- tools/finish.sh — 888 B
- tools/render.mjs — 2,163 B
- tools/setup.sh — 2,085 B
- tools/sheet.py — 516 B
- tools/timing.py — 5,983 B

Not read: example/soldier/stills.jpg — 406,429 B. It is a stills image asset, not text, and the task instructed not to read it as text; it is recorded here as an image asset only. No licence file exists in the zip; the kit's own licence status is unstated (the README credits the MIT-licensed base library it builds on). No source code is copied into this lesson; all rules are restated in the Pen's own words, and the demo is original code.
