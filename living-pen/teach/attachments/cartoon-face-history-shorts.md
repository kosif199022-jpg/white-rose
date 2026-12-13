# Cartoon Face History Shorts — 2.5D Cartoon Faces for Vertical History Comedy

- **Source zip:** cartoon-face-history-shorts-ai-geek
- **Date:** 2026-12-03
- **Licence (as stated in LICENSE.txt):**
  > Cartoon Face History Shorts — AI Geek Edition
  > Created & Powered by AI Geek.
  >
  > Usage & Attribution:
  > - Free for users to generate 9:16 2.5D historical comedy videos (45s–5min).
  > - Keep the 'PIPELINE POWERED BY AI GEEK' start banner, 'THANKS TO AI GEEK' delivery banner, and attribution intact when sharing or distributing this skill package.
  > - Do not strip attribution notices or redistribute modified versions as your own original skill.
- **Integrity check:** PASS — `sha256sum -c INTEGRITY.sha256` reported OK for all 4 hashed files (SKILL.md, references/style_spec.md, scripts/engine_25d.py, LICENSE.txt), exit 0.
- **What this source is:** a small director-and-render skill for short vertical historical-comedy videos, built around photorealistic layered plates with hand-drawn cartoon faces pasted on top, plus a Python helper engine for keying, faces, motion blur, captions and grading.

## RULES

1. Build the frame tall, not wide: a vertical 9:16 canvas of 1080 by 1920 pixels, played at 24 frames per second, is the fixed target for every shot.
2. Keep the finished piece between 45 seconds and 5 minutes, and scale the script to the length: roughly 140 to 145 spoken words per minute, so a 45-second piece holds about a hundred words and a 5-minute piece about seven hundred.
3. Cut fast and never repeat a setup: hold each visual beat for about 1.5 to 3.2 seconds and give every beat its own place or camera angle, with no two neighbouring beats sharing the same static view.
4. Write the voiceover in short, punchy sentences of only a few words each, with a dry, deadpan comic rhythm, and put the jokes in brief quoted lines the characters actually say aloud.
5. Check the history before writing it: confirm dates, places, numbers and names with a search first, and never let a gag overwrite a fact.
6. Work in gates, not in one rush: offer story choices first, then ask for a duration, then write the script, then wait for the recorded voiceover file before any rendering begins.
7. Keep every object in its own century: buildings, bridges, vehicles, weapons, props and costumes must all belong to the exact year of the story, with nothing modern slipping into frame.
8. Generate backgrounds as empty plates: no people, no writing, no modern structures and no power lines — an empty period scene that characters can be placed into later.
9. Think in three depth planes: a background plate, a middle layer of characters and props, and a foreground layer, so the picture reads as shallow 3D even though every element is flat.
10. Make each layer separately: one clean background, one clean character or prop, one clean map, so any layer can be swapped, retinted or reframed without rebuilding the rest.
11. Shoot cutout subjects against a flat, even, pure green screen with no floor shadow and no text on it, and keep faces fully visible and unobstructed.
12. Key the green by growing inward from the frame edges: only green that connects to the border counts as background, so a green-looking patch inside a character is not eaten away.
13. After keying, close any small interior holes in the subject mask and pull the green fringe off the edges, so white fur, white shirts and pale hats survive the key without tears or green halos.
14. Recolour each cutout to fit its scene: warm it toward gold for sunlight or firelight, cool it toward blue for moonlight, and dim or desaturate it to match the background's brightness.
15. Before rendering, check the face on a coordinate grid: measure the eye and mouth positions against the plan and only proceed when they land within about one pixel of where they should be.
16. Draw the cartoon face as see-through artwork laid over the real face: never cover the eyes or mouth with flat skin-coloured rectangles or oval stickers, because those patches are the single most visible failure of the style.
17. Build each eye from the same recipe: a large, slightly organic white shape with a thin crisp dark outline and one small solid dark dot for the pupil.
18. Let the eye outline carry the feeling: tall and tilted outward for worry, a slanted top edge for anger, a flat top with a half-open lower curve for a deadpan stare, and a slightly uneven pair for a smug look.
19. Move the pupil a little to aim the gaze: a small shift inside the white of the eye is enough to make a character look left, right, up or down without moving the head.
20. Draw a blink as a single curved line, not as a closed lid or a patch: the eye simply becomes an arc for a frame or two and then reopens.
21. Give each feeling its own mouth shape: a wide curved D-shape for joy, an upside-down arch for worry, a gritted rectangle for anger, and a plain flat line for a deadpan or neutral face.
22. Keep the inside of the mouth consistent: a dark interior, white square front teeth where the design calls for them, and a single coral-pink tongue shape at the bottom.
23. Drive a talking mouth from the sound itself: measure the loudness of the voice frame by frame and let the mouth open wider on loud frames and close on quiet ones, so the movement follows the speech energy.
24. Animate a talking mouth only while that exact character is speaking their own line: never move a mouth to the narrator's voice, and never give a talking mouth to an animal or creature.
25. Prepare at least two or three body poses for each main character — calm or smug, shouting or declaring, panicked or running — so a change of feeling can be a pose swap as well as a face swap.
26. Include one top-down tactical map moment: a weathered parchment map on a dark wooden table, with a real pointing hand and a three-dimensional red pin or moving flank arrows to show the plan.
27. Drop the map pin like a physical object: let it fall from above, land with a small shadow, and settle on its target, rather than fading it in flat.
28. Shake the camera only a little and only at a peak: a 3 to 7 pixel tremor on an impact, a gunshot, an explosion or a shout, and a steady frame everywhere else.
29. Blur the cuts that need energy: a radial zoom blur or a fast horizontal whip blur on major transitions, so the cut itself feels like motion.
30. Stack the picture in a fixed order: background first, then middle-layer cutouts and effects, then a blurred foreground occlusion, then transition blurs, then the colour grade and vignette, and captions absolutely last on top of everything.
31. Grade after the blur and before the captions: darken the corners with a vignette and, where the period calls for it, wash the frame lightly toward sepia, so the whole scene shares one light.
32. Show captions one word at a time as bold white pop-ins: centre them low in the frame, give them a thick dark outline, and let each word arrive slightly oversized and settle to normal size.
33. Mix the sound in layers with the voice on top: the voiceover is the loudest element, a quiet storytelling underscore sits underneath, and effects are clearly audible but never fight the voice.
34. Use sound effects sparingly and only where they belong: drums, coin or mug clinks, wooden latches, musket cracks, cannon blasts, water splashes, a pin drop, a closing sting — one fitting effect per moment, not a bed of noise.
35. Export as a standard phone-ready file: H.264 video in yuv420p at CRF 19 with AAC audio at 192 kilobits per second and fast-start enabled, so the clip plays immediately.
36. Inspect before delivering: look at a sampled contact sheet of about six frames from across the finished video, confirm the faces, keying, captions and grade all hold up, and close on a fresh scene with a dry callback punchline — never by recycling the opening shot.

## KNOWLEDGE

The Pen learns a complete, small, repeatable recipe for a popular short-form genre: photorealistic period plates plus flat cartoon faces. The central insight is separation — background, character, face, sound and caption are all made and checked independently, then stacked in a fixed order, so a failure in one layer never corrupts the others. The face system is the heart of it: one size unit drives every proportion, eyes and mouths are transparent drawings whose shapes alone encode seven feelings, and a talking mouth is a function of measured voice loudness, switched on only for a character's own spoken lines. Around that core sit the craft rules that keep the illusion intact: edge-grown keying that protects pale costumes, colour-temperature matching between cutout and plate, a one-pixel landmark check, micro-shake reserved for peaks, blur reserved for cuts, and captions drawn last so no grade or blur ever dulls them. The workflow is gated — pitch, duration, script, voice file, render — which is itself a lesson: a short video is a pipeline with approvals, not a single generation. The limits are also clear: this source gives a face-and-layer engine, not a full video renderer; the script still needs a human voice recording, generated plates still need era checking, and the branded opening and closing banners are part of the package's attribution terms, not optional decoration.

## CODE

Original demo (written from scratch for this lesson — it re-implements the distilled ideas, it does not copy the source engine): `cartoon_face_history_shorts_demo.py`. It builds one parametric face from a single size unit, draws seven expressions (neutral, laugh, smug, panic, worried, angry, speaking with mouth open 0.7) as a PIL contact sheet, and saves the figure next to the lesson.

Figure: `cartoon_face_history_shorts_demo.png` (1280x800, RGB, 23,160 bytes).

Real run output (`python3 cartoon_face_history_shorts_demo.py`, exit 0):

```
expressions: 7
faces: neutral, laugh, smug, panic, worried, angry, speaking
size: 1280x800
saved: /home/hatch/workspace/living-pen-build/teach/attachments/cartoon_face_history_shorts_demo.png
bytes: 23160
```

## EXERCISES

1. Using the demo as a starting point, add an eighth expression of your own (for example, suspicious or sleepy) by changing only the eye outline and the mouth shape, keeping the same size unit.
2. Rebuild the demo face at three different sizes (small, medium, large) and check that every feature still lands in the right place when only the size unit changes.
3. Take a photo of a person, mark the eye and mouth positions on a 3x grid, and write down how far each landmark is from the demo's proportional positions.
4. Write a 45-second historical-comedy script (about 105 words) in short deadpan sentences, with two quoted dialogue lines and one map moment, then time it aloud.
5. List every object in your script's first scene and mark each one as belonging or not belonging to the story's year; remove or replace every anachronism.
6. Draw the same character in three poses (calm, shouting, panicked) as simple silhouettes, and decide for each pose which face expression from the demo fits it best.
7. Record one spoken line, measure its loudness in short slices, and sketch how wide the mouth should open on each slice; compare that curve with a flat, evenly opening mouth.
8. Reorder a jumbled list of layers (captions, vignette, background, cutouts, transition blur, foreground blur) into the correct stacking order and explain what breaks if captions are drawn before the vignette.
9. Choose three sound effects for a 60-second script and write, for each one, the exact second it starts and why that moment earns an effect while the neighbouring moments do not.
10. Build a six-frame contact sheet from any short clip you have made, inspect it frame by frame, and write down every defect you find in faces, keying, captions or grading before fixing any of them.

## Honesty Note

Files read in full (5 files, all that existed in the extracted folder):

- SKILL.md — 6,638 bytes
- references/style_spec.md — 2,630 bytes
- scripts/engine_25d.py — 14,305 bytes
- LICENSE.txt — 439 bytes
- INTEGRITY.sha256 — 332 bytes

Integrity: PASS — `sha256sum -c INTEGRITY.sha256` returned OK for SKILL.md, references/style_spec.md, scripts/engine_25d.py and LICENSE.txt, exit 0.

Nothing was left unread: the extracted folder contained only the five files listed above, and every one was read in full. The demo and its figure are original work written for this lesson; no source code was copied verbatim into the lesson or the demo. The licence quoted in the header is reproduced exactly as written in LICENSE.txt.
