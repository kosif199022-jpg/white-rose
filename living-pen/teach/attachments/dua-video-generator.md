# Lesson: dua_video_generator — a small config-driven dua-video renderer

- **Source zip:** `dua_video_generator`
- **Date:** 2026-12-03
- **Track:** Living Pen teaching program, attachments track
- **Licence:** The five bundled fonts are licensed under the SIL Open Font License, Version 1.1 (OFL). The code in the zip (`render.py`, `template.html`, the two JSON configs, `README.txt`) has **no licence file in the zip** — no licence is stated for the code anywhere in the archive, so the code is treated as unlicensed / all-rights-reserved and is studied only; nothing is copied from it.
- **Font binaries:** OFL-licensed, but font binaries are NEVER committed to the public living-pen repo. Record the font names and their licence; do not commit the `.ttf` files.
- **Context:** This is a small standalone dua-video renderer (a Python script plus an HTML template plus a Tuesday config). The Living Pen already has a full dua pipeline at `~/workspace/red-rose-dua/` (compose.py, JOB.json, the V69 gate, library footage, reference audio stream-copied). This lesson states what the small renderer does differently and more simply, what is reusable from it, and what must never be adopted.

## RULES

1. Drive a daily dua video from one small JSON config file, so the date, the caption segments, the watermark and the audio path are data, not code edits.
2. Keep the config flat and readable: a date string, a watermark string, an audio path, and a list of segments, each with a start time, an end time and a text.
3. Treat the last segment's end time as the total duration of the video; never hard-code the duration elsewhere.
4. Make the first segment start at time zero, so no black silence opens the video.
5. Make segments tile the timeline exactly: each segment's start must equal the previous segment's end, with no gap and no overlap.
6. Never let a caption segment carry empty text; an empty segment is a config error, not a silent shot.
7. Validate the config before rendering anything, and refuse to render a broken config instead of producing a wrong video quietly.
8. Derive the frame count from duration times frame rate, rounding once, so the frame loop and the audio length agree.
9. Render in a fixed vertical story frame (720 by 1280) and never let the frame size drift between the template, the screenshots and the encoder.
10. Compute the weekday name and the Hijri date automatically from the config date, using the Umm al-Qura Islamic calendar, instead of typing them by hand.
11. Allow the config to override the computed day label and Hijri day or month, so a human correction is possible without touching the template.
12. Give each typographic role its own font: a display face for the weekday, a classical face for the Hijri number and the Gregorian date, a Ruqaa face for the Hijri month, a heavy sans for the captions, and a Latin face for the watermark.
13. Load fonts with local `@font-face` declarations pointing at files beside the template, so the render does not depend on system-installed fonts or the network.
14. Build the metallic headline look in layers: a dark outline layer, a light offset layer, a gradient-filled layer and a moving shine layer stacked on the same text.
15. Size the weekday headline by shrinking it in a loop until it fits its allotted width, instead of guessing one size that breaks on a long day name.
16. Keep the caption in the lower-middle band of the frame, centred, with generous side padding, so it never collides with the header or the watermark.
17. Fade each caption in over about a third of a second and out over about a quarter of a second, easing its vertical rise and scale at the same time, so text never pops.
18. Hold the last caption through the end of the video instead of fading it out, so the closing words stay on screen.
19. Crossfade scenes for just under half a second at each segment boundary, drawing the outgoing scene under the incoming one, so cuts feel continuous.
20. Give every segment its own scene palette (background gradient, bokeh colour, table colour and a central object), cycling through a fixed palette list.
21. Draw the background procedurally on a canvas — radial gradient, drifting bokeh discs, a table band, a soft arch silhouette, a vignette and a top darkening — instead of depending on a photographic background.
22. Draw the central object procedurally too (an incense burner, a candle or a lantern), with a gold gradient, a glow and rising smoke, so the scene needs no image asset.
23. Drive all motion from the absolute time `t` with deterministic hash-based pseudo-randomness, so the same time always produces the same frame and a still can be re-rendered exactly.
24. Add a slow zoom and a gentle sideways drift to the scene over each segment, so a still procedural drawing still feels like moving video.
25. Animate the shine across the silver headline as a function of time, so the metal appears to catch light while the caption is on screen.
26. Fade the header, watermark and ornament in over the first 0.6 seconds of the video, so the frame settles instead of appearing all at once.
27. Put the watermark in wide-tracked Latin capitals near the bottom, with a small gold ornament divider beneath it, and never let it overlap the caption.
28. Offer a stills mode that renders one mid-segment frame per segment, so a human can review every shot as an image before committing to a full encode.
29. Pipe screenshots into the encoder as a JPEG image stream rather than writing hundreds of frame files to disk.
30. Encode with a quality-first setting (medium preset, constant-rate-factor 18, yuv420p, fast-start flag) and cut the video to the shortest of video and audio when an audio track is present.
31. Keep the audio path as a config value, and know that this renderer's audio is whatever file the config points at — it performs no check that the audio is the approved reference recording.
32. Never let this small renderer replace the Living Pen's V69 gate: no dua reel ships without the gate's shot and font approval, whatever the config says.
33. Never let this renderer replace the library-only footage rule: its procedural canvas scenes are its own look, and they do not authorise using arbitrary downloaded footage in a Pen reel.
34. Never let this renderer replace the reference-audio rule: in the Pen pipeline the audio is always the reference video's own audio, stream-copied, never a regenerated voice and never an arbitrary file from a config.
35. Reuse from this source only its good ideas — config-driven rendering, the segment-tiling discipline, the per-role font assignment, the layered metallic headline, and the stills-review mode — and re-implement them in the Pen's own gated pipeline, never by dropping this script in as-is.
36. Keep this source's fonts out of the public repo and out of any commit: OFL permits use and bundling with software, but the Pen's rule is that font binaries are never committed to the public living-pen repository.

## KNOWLEDGE

The Pen learns that a whole daily dua video can be described as data, not as code: one JSON object holding a date, a watermark, an audio path and a list of timed caption segments is enough to drive an entire render, and the discipline that makes it work is tiling — segments that meet end to start with no gaps, the first starting at zero and the last defining the duration. It learns the value of deriving what can be derived: the weekday and the Hijri date come from the date itself through the Umm al-Qura calendar, and the frame count comes from duration times frame rate, so a human only types what only a human can know. It learns a typographic system rather than a single font choice: each role on the frame (weekday, Hijri number, Hijri month, Gregorian date, caption, watermark) gets its own face, and the metallic headline is not a font effect but four stacked layers — dark outline, light offset, gradient fill, moving shine — with the size fitted by shrinking until it fits. It learns that procedural scenes can carry a reel without any photo: a radial-gradient background, deterministic drifting bokeh, a table band, an arch silhouette, a vignette, and a drawn incense burner, candle or lantern with glow and smoke are enough, provided every motion is a pure function of absolute time so any frame is reproducible. It learns the review habit of a stills mode — one mid-segment frame per shot checked as an image before the full encode — and the encode habit of piping JPEG frames straight into the encoder. And it learns the boundary that matters most: the reusable parts are the config shape, the tiling discipline, the font-role assignment, the layered headline and the stills review; the parts that must never cross over are the absence of any gate, the absence of any footage rule, and the absence of any audio provenance check, because the Pen's dua pipeline keeps its V69 gate, its library-only footage and its stream-copied reference audio no matter how convenient a simpler script looks.

## CODE

Original demo (not a copy of `render.py`): a config-driven dua-video plan builder that validates a config, derives per-word timings inside each segment, and emits a JOB-like plan. Saved at `teach/attachments/dua_video_generator_demo.py`. Run with `python3 dua_video_generator_demo.py`; it exits 0.

Real output:

```
dua plan: 2026-12-03  720x1280  30 fps
duration: 20.73s  frames: 622  watermark: elkosif
audio: ref_audio.m4a (reference audio, stream-copied, never regenerated)
shot 1: 0-3.3s (3.3s, 5 words, first word 'اللهم' 0.0-0.75s, last word 'الأربعاء' 2.1-3.3s)
shot 2: 3.3-7.2s (3.9s, 6 words, first word 'افتح' 3.3-3.878s, last word 'رزقك' 6.622-7.2s)
shot 3: 7.2-9.2s (2.0s, 3 words, first word 'واشرح' 7.2-7.825s, last word 'بنورك' 8.575-9.2s)
shot 4: 9.2-13.3s (4.1s, 4 words, first word 'ويسّر' 9.2-10.339s, last word 'كلها' 12.389-13.3s)
shot 5: 13.3-15.9s (2.6s, 5 words, first word 'واكتب' 13.3-13.984s, last word 'كان' 15.489-15.9s)
shot 6: 15.9-18.2s (2.3s, 6 words, first word 'وارضَ' 15.9-16.448s, last word 'بعده' 17.762-18.2s)
shot 7: 18.2-20.73s (2.53s, 3 words, first word 'يا' 18.2-18.561s, last word 'الراحمين' 19.284-20.73s)
shot 1 plan (JSON):
{
  "shot": 1,
  "start": 0,
  "end": 3.3,
  "duration": 3.3,
  "caption": "اللهم في صباح يوم الأربعاء",
  "fade_in": 0.35,
  "fade_out": 0.25,
  "crossfade_from_previous": 0.0,
  "words": [
    {
      "word": "اللهم",
      "start": 0.0,
      "end": 0.75
    },
    {
      "word": "في",
      "start": 0.75,
      "end": 1.05
    },
    {
      "word": "صباح",
      "start": 1.05,
      "end": 1.65
    },
    {
      "word": "يوم",
      "start": 1.65,
      "end": 2.1
    },
    {
      "word": "الأربعاء",
      "start": 2.1,
      "end": 3.3
    }
  ]
}
broken config errors: ['segment 0: need 0 <= start < end', 'segment 0 must start at 0', 'segment 0: text is empty']
```

## EXERCISES

1. Write a config for a Thursday morning dua with five segments, then run the demo's validator on it and fix every error it reports.
2. Change the demo's word-timing rule so each word gets time proportional to its spoken length rather than its letter count, and show how shot 2's timings change.
3. Add a `dayLabel` override to the demo config and make the plan header carry it through to the emitted plan.
4. Extend the validator to reject a caption longer than two lines or wider than the frame, and test it with an over-long caption.
5. Build a stills-review list from the demo plan: for each shot, output its midpoint time and the caption that should appear there.
6. Write a function that, given a plan, returns the frame number at which each segment's caption finishes fading in at 30 fps.
7. Compare the font-role assignment in this source with the Pen's own dua typography: list which roles match and which role the Pen should change, with a reason for each change.
8. Design a gate checklist for a config-driven renderer: write five checks a config must pass before the V69 gate even looks at it.
9. Take the seven-segment demo config and re-time it to a 15-second reference audio: scale every segment boundary proportionally and prove the segments still tile with no gaps.
10. Write a short decision note: for a new Wednesday reel, which three ideas from this source would you adopt into the Pen pipeline, and which three things would you explicitly refuse — with one sentence of justification for each.

## Honesty Note

Files read in full (own words used throughout; no source text copied verbatim):

- `README.txt` — 602 bytes
- `render.py` — 1697 bytes
- `config_example.json` — 669 bytes
- `tuesday.json` — 669 bytes (byte-identical to `config_example.json`, verified by diff)
- `template.html` — 15905 bytes
- `fonts/OFL-almarai.txt` — 4391 bytes (SIL OFL 1.1; copyright 2019 The Almarai Project Authors)
- `fonts/OFL-amiri.txt` — 4389 bytes (SIL OFL 1.1; copyright 2010-2022 The Amiri Project Authors; verified by diff to be the same licence text as the Almarai file apart from the copyright header and formatting)
- `fonts/OFL-arefruqaa.txt` — 4464 bytes (SIL OFL 1.1; copyright 2015-2020 The Aref Ruqaa Project Authors, Reserved Font Name EURM10; same licence text, verified by diff)
- `fonts/OFL-gulzar.txt` — 4386 bytes (SIL OFL 1.1; copyright 2021 The Gulzar Project Authors; same licence text, verified by diff)
- `fonts/OFL-nunito.txt` — 4385 bytes (SIL OFL 1.1; copyright 2014 The Nunito Project Authors; same licence text, verified by diff)

Not read as text (binary font files — recorded by name, size and file type only, never opened as text):

- `fonts/Almarai-ExtraBold.ttf` — 168292 bytes (TrueType)
- `fonts/Amiri-Bold.ttf` — 413480 bytes (TrueType)
- `fonts/ArefRuqaa-Bold.ttf` — 123852 bytes (TrueType)
- `fonts/Gulzar-Regular.ttf` — 963496 bytes (TrueType)
- `fonts/Nunito[wght].ttf` — 276932 bytes (TrueType)

Nothing else in the zip was unread: the archive contained exactly the 15 files listed above. The demo (`dua_video_generator_demo.py`) is original code written for this lesson; it was run with `python3` and exited 0, and its output above is the real output. No files were pushed to GitHub and nothing outside the lesson file and the demo file was edited.
