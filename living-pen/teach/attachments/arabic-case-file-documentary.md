# Lesson: Arabic Case-File Documentary — evidence-board video by code

- **Source zip:** `arabic-case-file-documentary-v2`
- **Date:** 2026-12-03
- **Licence:** No licence file is present in the zip (no LICENSE, COPYING or licence statement was found in any of the 10 files read). Lessons only — no source code is embedded in this lesson and no source code from the zip may be copied into the Living Pen engine.
- **What it is:** A complete step-by-step skill for producing Arabic documentary videos (1080p, 60 seconds to 20 minutes) in the "evidence board / case file" style, entirely by code: one continuous camera over a large board, pinned cards, maps, red hand-drawn marks, tags typed right-to-left, Arabic stamps, silent-cinema-style 2D cartoon inserts, and generated music and effects.
- **Demo:** `arabic_case_file_documentary_demo.py` (original code, written for this lesson — an Arabic-text timing aligner).

## RULES

1. Build a documentary as one continuous camera move over a single large world surface, never as hard cuts — push in, pull back, pan and tilt gently, and reserve cuts only for planned transitions such as an iris into a vintage insert or a glitch into the closing title.
2. Keep every visual mark on the board tied to the exact spoken word: a circle or underline should be drawn while its word is being said, in roughly 8–15 frames, with a natural hand tremor.
3. Pace the voiceover at about 120 Arabic words per minute when sizing a script: roughly 120 words for 60 seconds, 360 for 3 minutes, 600 for 5 minutes, 1,200 for 10 minutes and 2,400 for 20 minutes.
4. Reserve one accent colour — red — for meaning only: circles, threads, underlines, pins, stamps, important tags and the closing title; never spend it on decoration.
5. Never guess the coordinates of a line, circle, thread or pin by eye: compute every mark from the measured geometry of the card or text it belongs to, so marks land within a few pixels of their target.
6. Anchor threads to card edges or corner pins using normalised card-relative coordinates (fractions of the card body, excluding its shadow), so a thread never crosses a face or a readable line of text.
7. Render ruled paper cards with a recorded bounding box for every line of text, then derive underlines and circles from those boxes — an underline must hug the line's baseline at the card's own rotation, and a circle must frame the line with comfortable padding.
8. Draw Arabic underlines and strike-throughs in reading direction, right to left, and draw a hand circle starting from the upper right, matching how the eye reads the line.
9. Make Arabic text grow from the right during typewriter-style reveals: compute the x-position from the full line's width minus the partial line's width, so the text stays pinned to the right edge as it appears.
10. Write Arabic in its natural logical order in source text and never reverse it by hand; shaping and direction must happen exactly once, in one place, or the text will flip back.
11. Never render Arabic with a tool that cannot shape it — OpenCV's text drawing has no Arabic support at all — and never set a layout engine yourself after a shaping layer has already run.
12. Before any full render, run a small Arabic self-test and visually read the check image: letters must be joined and right-to-left, with no separated letters, no reversed words and no empty boxes in place of glyphs.
13. Validate any new Arabic font before using it: it must contain the full set of Arabic presentation forms and the basic Latin punctuation and digits, or some letters will render as boxes — several popular Arabic fonts fail this check.
14. Use exactly two font families for the whole piece: a serif (Amiri-style) for years, names, the thesis line and stamps, and a Kufi-style bold for tags, handwritten paper and notes; merge a Latin companion into the Kufi font if it lacks Latin punctuation.
15. Default to Western digits (1914) on screen because they read more clearly, and treat Eastern digits (١٩١٤) as an explicit switch, not a default.
16. Keep tags short-lived: let each tag disappear about 7 seconds after it appears, then bring all of them back together in the final network reveal, so the board's full picture lands once.
17. Pair every camera keyframe as a short move followed by a long slow drift, ease the transitions, and interpolate zoom in logarithmic space so the speed of the zoom feels constant.
18. Give cards a slight tilt (±2–8°), a soft shadow and a creamy paper border, and let each card settle with a small overshoot (back-out easing) instead of snapping into place.
19. Build the background as a large world (thousands of units across) with the map tinted from dark to light, a faint grid, feathered map edges and a teal base, so the camera always has somewhere to travel.
20. Check map pins against a numbered coordinate grid drawn over the map image first: read each city's exact (x, y) from the grid, then convert image coordinates to world coordinates with a per-map scale and offset.
21. Keep stamps rare — one or two per video at most — and land each with force: overshoot, a small shake and a colour-channel split, on empty space or a deliberately chosen corner, never over a face or a title.
22. Use the vintage 2D insert only for the dramatic action moment that has no real photograph: a sepia schematic map with a dashed red route and a circled event, then a side-view moving scene, then an intertitle card, framed by iris in and iris out.
23. Animate the vintage insert "on twos" (12 frames per second) with outlines that boil — jittered slightly on every step — and switch to full 30 fps only for the impact instant, with a white flash and a frame jump.
24. Treat vintage film with a fixed recipe: sepia paper and ink colours, grain around σ≈13, ±7% light flicker, 0–2 vertical scratches, dust specks, gate weave, a heavy vignette — and keep red only for the route, the target circle, the character's name and intertitle accents.
25. Keep violence bloodless: flashes, smoke, flat silhouettes and intertitle cards instead of blood or wounds.
26. Never use whoosh or zoom sound effects: every camera move or card entry takes a single soft short pop, typing takes typewriter clicks, stamps take a thud, circles take a pencil scratch, and the climax takes a tension swell.
27. Generate the whole sound bed from code — dark drone, pulse, projector clatter, motor hum — driven by a cues file keyed to each visual event, with no downloaded audio.
28. Duck the background bed under the voiceover with sidechain compression and normalise the final mix to −14 LUFS, so the narration always stays on top.
29. Deliver the master at CRF 18 and the shareable file at CRF 24: the higher CRF keeps grain from inflating the file size (about 90 MB per 90 seconds at CRF 24).
30. Estimate sentence starts from word weights when no word timestamps exist: weight an Arabic word by about half its letter count (its vowels are usually unwritten), weight an English word by its syllable count, add extra weight for digits, share the spoken time by weight, then snap each start to the nearest silence end within 1.2 seconds.
31. Prefer real word timestamps from a speech recogniser when available, and fall back to silence detection (ffmpeg silencedetect) plus the weight estimate above when it is not.
32. Review with a contact sheet before the full render: render a still for every beat, lay them out at high resolution, and check every frame — a mark shifted by more than a few pixels, or any broken Arabic, must be fixed and re-checked before the full render.
33. Split rendering across CPU cores, splice the vintage insert in by frame range (trim the board before and after, concat board + insert + board), and pull QC frames around every splice boundary and every important mark before delivery.
34. Structure every video as a fixed pipeline — banner and topic choice in three sections (recent news, history, mysteries), then duration, then verified story facts plus a clean copy-ready voiceover script with no beats or timings inside it, then render, then a publishing pack — and never write story details before the duration is confirmed.
35. Verify facts by research before writing, keep sensitive religious and political topics neutral and sourced, never insult real people (say "according to investigations" / "accused" until there is a verdict), never pull photos of real people from the internet, and never use immodest images.
36. Ship a publishing pack with the finished video: three honest, attractive title options (no false clickbait, never the word "free" unless it truly is free), a short description with the key sources, and a pinned comment with sources or a discussion question.

## KNOWLEDGE

- **The core idea the Pen learns:** a documentary is a timed machine, not a pile of clips — one world, one camera, and every mark bound to a spoken word by measured geometry. That discipline (world coordinates + camera keys + word timestamps) transfers directly to the Pen's montage and delivery modules: a shot plan is a list of (time, camera, subject, mark) and every entry must be computed, never eyeballed.
- **Arabic text handling (prior art, not to be copied):** the skill's central insight is that Pillow alone draws Arabic as separated, reversed letters on many machines because its shaping stack is incomplete; the fix is a single shaping layer applied once, before any drawing call, that patches the drawing functions so ordinary code produces correct Arabic. The Pen's Stage 2 calligraphy work is still spec-only — this is the reference approach to distil: shape once, in one place; validate fonts for presentation forms; test with a visible check image before rendering.
- **Timing alignment:** two routes exist — exact word timestamps from a recogniser, or silence detection plus a weight estimate (Arabic word ≈ letters/2, digits spoken longer, snap to silence ends). The Pen can reuse the weight model wherever it must schedule visuals against narration without a recogniser.
- **Precision geometry:** the transferable pattern is "render text, record its bounding box, derive marks from the box" — underlines from baselines, circles from padded boxes, threads from normalised card anchors. This is the same pattern the Pen needs for annotating its own drawn figures.
- **Vintage look:** a reproducible film recipe (sepia palette, grain σ≈13, flicker, scratches, dust, gate weave, vignette, iris transitions, animation on twos with boiling lines) gives the Pen a second, fully code-drawn visual register for historical scenes — no generated footage needed.
- **Sound as code:** a cues file (pop/type/thud/shot/scratch/tension/film/engine) plus synthesised drone and pulse shows the Pen how to score a video deterministically, with ducking and −14 LUFS normalisation as the delivery contract.
- **Style system:** six named surfaces (map board, press paper, scrapbook dossier, chalk board, digital coda, papyrus archive) show how one engine can change era and mood by swapping a surface definition while keeping the same beats, camera grammar and red accent.
- **Workflow discipline:** facts first, duration before script, Arabic check before render, contact sheet before full render, QC frames before delivery — a staged gate system the Pen should adopt for any long video job.

## CODE

Demo: `arabic_case_file_documentary_demo.py` — an original, stdlib-only Arabic-text timing aligner. It takes word-level timestamps plus script lines, binds each line to its words' timestamps, validates full coverage (no skipped or leftover words), suggests a documentary beat per line from its content, and falls back to a weight-based estimator (snapped to silence ends) when no word timestamps exist. No source code from the zip is copied.

Real output (`python3 arabic_case_file_documentary_demo.py`, exit 0):

```
== Arabic timing aligner: shot plan ==
line 1: [ 0.40 -  1.60] (1.20s, 4 words) beat=YEAR_CARD :: في صيف عام 1914
line 2: [ 2.10 -  3.70] (1.60s, 4 words) beat=CONNECT :: وصل الموكب إلى سراييفو
line 3: [ 4.40 -  5.60] (1.20s, 3 words) beat=STAMP :: الوثيقة سري للغاية
coverage: 3/3 lines bound, 11/11 words used
validation: OK — no skipped words, no leftover words
estimated starts without word timestamps: [0.0, 1.6, 3.7]
{"starts": [0.0, 1.6, 3.7], "beats": ["YEAR_CARD", "CONNECT", "STAMP"]}
```

## EXERCISES

1. Extend the demo aligner so a line whose words appear out of order is reported with the exact word index where the order breaks, instead of only "not found in order".
2. Add a silence-gap validator to the demo: flag any gap between consecutive bound lines longer than 2.0 seconds as a dead-air warning in the shot plan.
3. Re-implement the weight estimator for a mixed Arabic/English line and check that an English word with three syllables and an Arabic word with six letters receive comparable weights.
4. Write a function that, given a card's centre, rotation and pixel size, returns the world point of an anchor at normalised (u, v) = (0.48, 0.0) — the right-edge pin — and test it on a card rotated −5°.
5. Design a "paper tracked" renderer of your own: render three Arabic lines, record each line's bounding box, and draw an underline hugging the second line's baseline from right to left.
6. Build a shot-plan generator for a 60-second script (about 120 words): emit one beat per line from the set YEAR_CARD, REVEAL_PHOTO, NAME_TAG, DOC_FOCUS, CONNECT, STAMP, HIGHLIGHT_LINE, THESIS, NETWORK_REVEAL, TITLE_GLITCH, with no STAMP used more than twice.
7. Implement the vintage film treatment as a pure function on a small image: sepia toning, grain, flicker and a vignette — then verify the red pixels of a test mark survive the sepia pass unchanged.
8. Write a cues-file builder: given the demo's shot plan, emit pop cues at every beat start, type cues for NAME_TAG lines (one click per character at 22 chars/second), and a thud cue for every STAMP.
9. Create a contact-sheet checker: given a list of still-image paths, lay them into a grid, and write the rule that rejects the sheet if any still's Arabic region fails a connected-letters check (describe the check; do not claim an OCR result you did not run).
10. Adapt the six surfaces (map board, press paper, scrapbook, chalk board, digital coda, papyrus) into a Pen surface table: for each, list background, paper colour, accent use and the story era it fits, then pick the right surface for a documentary about an ancient Egyptian event and justify the choice in two sentences.

## Honesty Note

Files read in full (10 files, all of the zip's content as extracted):

- `SKILL.md` — 17,949 B
- `references/engine-guide.md` — 6,056 B
- `references/style-guide.md` — 7,285 B
- `scripts/align_timing.py` — 2,036 B
- `scripts/arabic_text.py` — 9,530 B
- `scripts/board_engine.py` — 21,299 B
- `scripts/mix_and_mux.sh` — 583 B
- `scripts/sound_bed.py` — 3,153 B
- `scripts/splice.sh` — 445 B
- `scripts/vintage_engine.py` — 13,130 B

Nothing in the extracted folder was left unread. No licence file exists in the zip, so no licence could be recorded — lessons only, no code embedded. The demo script is original code written for this lesson; it implements the timing-alignment idea in its own way and does not copy any source script. The Sarajevo 1914 example in the source is a worked example inside the skill; the demo's short Arabic sample lines are my own phrasing for the aligner test. No video was rendered and no audio was generated for this lesson — the demo validates the timing logic only.
