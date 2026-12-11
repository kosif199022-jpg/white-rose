# Lesson: faceless-shorts — script → words → shots → video

- **Source zip:** `faceless-shorts-skill` (extracted at `attachments/498CF5C6-F948-424A-98E6-B6A2B02BA7FA-faceless-shorts-skill/faceless-shorts/`)
- **Date:** 2026-12-03
- **Licence as found:** the vendored three.js library is MIT (verified in `vendor/LICENSE-three.txt`: "Copyright © 2010-2024 three.js authors", MIT text; `three.module.js` header carries the same SPDX identifier). The skill itself declares **no licence file of its own**; its `README.md` "Licenses" section states that the code, stories, drawings and sound are original and free to use in your videos; Inter font: SIL Open Font License 1.1; installed on first use: Kokoro-82M (Apache-2.0) via kokoro-onnx (MIT), faster-whisper + Whisper small.en (MIT), numpy, scipy. Font files inside the examples are binary; only Inter is named with a licence (OFL 1.1) in the README — Caladea-Bold.ttf and FreeMonoBold.ttf carry no licence statement in the files read.
- **Scope:** lessons only. No source code is embedded in this file; the runnable demo lives in its own file (see CODE).

## RULES

1. A short is a pipeline of stages, not one render: script, then voice, then word timings, then shots, then sound mix, then frame capture, then encode. Each stage reads only the files the previous stage wrote.
2. The script file is the single source of truth; every later stage derives from it or from files derived from it, never from a second copy of the words.
3. A script line is a cut, not a sentence; a sentence may span one to three lines, and the line break is where the picture changes.
4. Keep a short near 90–110 words for roughly 35 seconds; a longer story needs more cuts, not longer shots.
5. Write numbers as they are spoken ("seven", "fifty-three cents"), and keep a list of sources for every fact in the script.
6. Line timings live in one file (start and end per line); word timings in another (word, line, start, end); a readable text copy of the words is kept beside them so a human can scan them.
7. A cut lands just before its line starts — 0.06 to 0.10 seconds early — so the picture changes a beat before the voice does.
8. Word lookup must fail loudly when a word cannot be found; silent drift between the script and the voice is forbidden.
9. A shot is a pure function of time: the same time in gives the same frame out, with no memory carried between frames.
10. The player picks the active shot by scanning for the last shot whose start time has passed, then hands it the local time and its length.
11. Every shot moves the camera; a still camera is a defect, not a style choice.
12. Shots last about 1.5–3 seconds; the opening hook shot may run longer because it has more to establish.
13. Captions are planned per line in a caps field, split into chunks by a separator, with exactly one highlighted word per chunk, never more.
14. When no caps are given, chunk automatically: two to three words, longest word highlighted; four words left means two plus two, never three plus one.
15. A caption chunk appears just before its first word (0.03–0.05 s early) and stays until the next chunk, or until line end plus 0.35 s when the next chunk belongs to another line far away.
16. Caption text may differ from the spoken words only when it starts with the same word — for example a digit standing in for a spoken number.
17. Each style owns its caption look — typeface, size, colour, position, and whether the highlight is a colour or nothing at all — while the shared engine only supplies the timing.
18. A style is a written contract (STYLE.md) plus a drawn contract (the style sheet): palette, cast, components, scenes, captions, rules. Every new picture is checked against both.
19. One visual mode per shot: never mix x-ray with normal, or a flat cut-out with a 3D person, inside a single shot.
20. Colour is rationed: one colour means one thing — danger, gold steps, the subject, a route — and is spent nowhere else in the style.
21. Props must travel with the hand that holds them; a prop that appears before its cause is a continuity error, not a shortcut.
22. Faces do the acting: mood, blink and talk change on every beat, and a neutral face during a punchline wastes the shot.
23. Sound effects are cues with a time, a type, a gain and an optional duration — planned inside the shots, rendered later in the mix.
24. Every effect is synthesised from noise, sweeps and envelopes, kept soft and rounded and below about 5 kHz; nothing clicks, ticks or beeps.
25. Music is also synthesised — pad plus arpeggio, low drone plus pulse, or light oom-pah bounce — and ducked under the voice by a smoothed level follower.
26. The voice is normalised to one loudness, the music to a lower one, and the master is soft-clipped with its peak at −1 dBFS.
27. Voice tooling is analysis only in the Pen's world: study how sentences are grouped and cut, never publish with a library voice; the reference's own audio is the publishing path.
28. Sentences are spoken in one synthesis pass each; internal cut points are found by measuring each line spoken alone, then snapping to the nearest real pause in the recording.
29. Word alignment keeps the script's spelling and borrows the heard times; unmatched or misheard words share the time between matched neighbours, split by word length.
30. Before any voice exists, timing can be estimated from word counts and letter lengths at a chosen words-per-second rate — and the real voice overwrites the estimate completely.
31. Capture is a separate, checkable step: a headless browser draws the frames, a contact sheet is read by eye, and only then is the video encoded.
32. Never show a frame you have not looked at: read the whole contact sheet first, then the key frames at full size.
33. 3D worlds are built from code — painted canvas textures, a small set of reusable pieces, and one light rig — not from downloaded models.
34. People in 3D styles are either sculpted from signed-distance shapes or flat cut-outs that face the camera; never build a person the wrong way for the style.
35. A new style starts by copying the simplest existing style's tools and core files, then building only its own kit and shots; the shared scripts stay untouched.
36. Every number in the pipeline is checked: word counts against the script, cue counts against the shot list, estimated duration against the real one.

## KNOWLEDGE

The Pen learns a complete faceless-video machine, in six flavours, with the same spine underneath:

- **The pipeline.** `script.json` (title, voice, speed, lead, outro, gap, music, sources, lines) → voice synthesis → word timings (`words.py`) → shots drawn in code → procedural sound + music (`tools/mix.py`) → headless-Chrome frame capture (`tools/capture.mjs`) → ffmpeg MP4. No AI images, no AI video, no API keys, no credits. Setup needs Node 22+, ffmpeg, Chrome, Python 3.10+ and about 1 GB of models; `setup.sh` prints "All set" and `selftest.sh` prints "SELFTEST PASSED". Projects live under `~/faceless-shorts/<short-name>/`, and `scripts/new_video.sh <style> <short-name>` copies a style's example as the starting project.
- **The timing model.** `data/lines.json` holds `{duration, voice?, speed?, lines:[{i, text, start, end}]}`; `data/words.json` holds `[{w, line, s, e}]`; `data/words.txt` is the same word data in readable rows. The timing helpers expose a line's start, a line's end, a word's start by prefix match (normalised, and throwing when the word is missing), and the total duration. Cuts sit 0.08 s before the line (0.10 s in night-file, 0.06 s in tall-tale); shot-local time is time minus the shot's start, and shot length is the next shot's start minus this one.
- **The six examples, measured.** deep-dive: "What Happens If You Hold Your Breath?", 37.383 s, 102 words, 11 shots, 28 cues, am_michael, tension. inside-out: "What If You Swallow Gum?", 35.954 s, 110 words, 11 shots, 39 cues, am_michael, bed. night-file: "The Man Who Jumped Out Of A Plane" (D.B. Cooper), 36.23 s, 95 words, 11 shots, 28 cues, am_onyx at 0.95 speed, tension. paper-atlas: "How One Bakery Burned Down London" (1666), 40.924 s, 102 words, 10 shots, 35 cues, bm_george, tension. stick-story: "What If The Power Went Out For 3 Days?", 33.833 s, 110 words, 12 shots, 41 cues, am_puck, bed. tall-tale: "The Girl Who Was Mailed To Grandma" (1914), 51.723 s, 151 words, 21 shots, 56 cues, am_michael at 1.05 speed, bounce — the longest example, and the only one with 21 shots, because its story is told shot per clause.
- **The six style systems.** deep-dive (flagship 3D): three worlds — warm sunlit real world, cyan x-ray body, macro inside-the-body — with shallow focus always and the camera always moving. inside-out (flat 2D): flat shapes only, no gradients or realistic light; a fixed palette (skin, organ pink, danger red, x-ray cyan, highlight yellow, paper background, ink) and a component zoo of hero, organs, props, graphics and backgrounds. night-file (3D): one light per scene, the rest dark; red marks the subject only; no faces, no gore, no weapons shown; typewriter dates and evidence inserts. paper-atlas (2D cut paper): every shape cut from paper with a shadow and a light edge; crimson only for routes, targets, fire and the key word; gold only for dates, crowns and seals; maps first — where, then who, then what. stick-story (2D): black stick people, colour lives in the room; eyes do the acting; gold marks numbered steps; red is danger, green is safe; night versions of rooms for the problem, daylight for the happy ending. tall-tale (3D world + 2D people): people are flat cut-outs with thick ink outlines, big round heads and bean bodies, facing the camera and casting real shadows; never build people in 3D, never draw sets flat; one word at a time for captions, no colour highlight.
- **Captions, per style.** deep-dive: sentence case, Inter Black, white with a dark outline, one yellow word, y 1480. inside-out: Inter Black 150 px, white with ink outline and drop, centred y 1400. night-file: FreeMono typewriter, cream with one red word, typed letter by letter over 0.35 s, y 1560. paper-atlas: Caladea serif on a torn paper strip, one crimson word, y 1640. stick-story: sentence case on a dark rounded bar, one gold word, y 1690. tall-tale: one word at a time (short words pair up when the pair stays short and neither ends a sentence), white Inter Black 88 px with a black edge, centre screen y 1340, no highlight colour at all.
- **Where each part plugs into the Pen.** `words.py` → the Pen's word-timing binding: script spelling kept, heard times borrowed, gaps shared by length. `captions.js` → the Pen's caption timing: chunk, lead-in, hold-until-next, highlight-one-word. The STYLE.md system → the Pen's style-packs discipline: a style is a contract file plus a drawn sheet, and pictures are judged against it. `estimate.py` → the Pen's duration estimation: words-per-second plus letter-length weighting, punctuation pauses, line gaps — always overwritten by real voice. `voice.py` → analysis tooling only (see rule 27): sentence grouping, single-pass synthesis, pause-snapped internal cuts, silence trim, peak normalisation. `tools/mix.py` → the Pen's procedural sound: a cue table of synthesised effects with per-type levels, three synthesised music modes, ducking, soft-clip mastering. `tools/capture.mjs` → the Pen's frame QA: check mode, cues mode, contact-sheet mode, frame mode, video mode, preview server. `board.js` + `sheet.js` → the Pen's style-sheet discipline: six numbered panels (hero frame, palette/cast, components, scenes, captions, rules) drawn by the style's own engine. The kits (`kit.js`, `props.js`, `toon.js`, `world.js`, `sets*.js`, `sdf.js`, `human.js`) → the Pen's component libraries: reusable drawn pieces with a fixed look, so a new video reuses parts instead of redrawing the world.
- **The 3D engine pattern.** three.js with ACES tone mapping, a PMREM room environment, and a composer chain (render → depth of field → bloom → output → grade with vignette, grain and warm tint). Quality comes from URL parameters; a software-GL fallback exists and is slow (about 2 s per frame). People are sculpted from signed-distance primitives (sphere, ellipsoid, capsule, rounded box, torus, with smooth blends and value noise) meshed by naive surface nets, or drawn as 2D cut-outs on textured planes with a blob shadow.
- **The sound table.** Common cue types: inhale, heartbeat, whoosh, slide, pop, plop, gulp, boing, bubbles, sizzle, sparkle, thud, slam, tock, zip, alarm (16). Tall-tale's mixer adds four more — ding, chirp, chug, stamp — and a fourth music mode, bounce (118 BPM oom-pah bass with a staccato plucked melody), plus a per-cue pan. Its file header still says "Inside Out soundtrack", a copy leftover worth noticing: copied files drift, and the drift should be caught by reading, not by trusting the header.
- **QA discipline.** Render a contact sheet (a frame every 0.5 s, time-stamped), read the whole sheet, then key frames full size. Per frame: does it make sense (one visual mode per shot; props move with whatever holds them; nothing appears before its cause); does it match the narration at that moment (picture changes just before its line; reveals land on their word); anything colliding (moving things never cross labels, pills, or the caption zone y 1250–1550, or each other); captions 1–3 words, exactly one highlighted word, spelled right, on the word being said, readable on a phone; palette and mode discipline against the style sheet; sound (voice clear over music, effects soft). Each STYLE.md lists its own pitfalls — a camera inside a light cone washes the frame flat; x-ray must be whole-body; black figures vanish on night walls unless they glow; a cut-out seen from the side becomes a sliver, so the camera stays within about 60° of facing people.
- **Adding a new style.** Create `styles/<new>/` with `style-sheet.png`, a `STYLE.md` in the same sections as Inside Out's, and a complete `example/`; copy Inside Out's `tools/`, `index.html`, `src/main.js` and `src/core/{lib,timing,captions}.js`, then build only the new look's kit and shots; the shared scripts work unchanged; add a table row; run `selftest.sh` until every style passes.

## CODE

Demo: `faceless_shorts_demo.py` — an original words→shots planner. It takes timed words and a style's caption rules, groups words into captioned shots, validates coverage and duration estimates, and emits a shot plan. It plans the first three lines of the tall-tale example ("The Girl Who Was Mailed To Grandma", 24 words) under two styles — tall-tale (one word at a time) and deep-dive (2–3 word chunks, longest word highlighted) — and compares the estimate.py-style duration estimate against the real timing.

Real output (run with `python3 faceless_shorts_demo.py`, exit 0):

```
words: 24  spoken span: 8.183s  estimate: 10.183s  real (end+outro): 9.683s  delta: +0.500s

== tall-tale (cut 0.06s, lead 0.03s, mode one_word) ==
S01 line 0 at 0.000 dur 5.127s words 12: 0.27 In 1914, | 2.13 a couple | 2.51 in Idaho | 3.27 mailed | 3.67 their | 3.95 five | 4.29 year | 4.49 old | 4.69 daughter
S02 line 1 at 5.127 dur 1.534s words 4: 5.16 to her | 5.45 grandma's | 6.05 house.
S03 line 2 at 6.661 dur 2.122s words 8: 6.73 With | 6.83 the stamps | 7.27 stuck | 7.55 right | 7.87 on her | 8.19 coat.
validation: PASS

== deep-dive (cut 0.08s, lead 0.05s, mode chunks) ==
S01 line 0 at 0.000 dur 5.107s words 12: 0.25 In 1914, a *1914,* | 2.29 couple in Idaho *couple* | 3.25 mailed their five *mailed* | 4.27 year old daughter *daughter*
S02 line 1 at 5.107 dur 1.534s words 4: 5.14 to her *her* | 5.43 grandma's house. *grandma's*
S03 line 2 at 6.641 dur 2.142s words 8: 6.71 With the stamps *stamps* | 7.25 stuck right on *stuck* | 8.03 her coat. *coat.*
validation: PASS

shots per style: 3  total words covered: 24
```

What the output shows the Pen: the same 24 words produce different caption plans under different styles while the timing stays fixed; the estimate runs 0.5 s long on three lines, which is why real voice always overwrites the estimate; and the validation (every word covered exactly once, no caption before its shot, shot lengths in band) passes for both styles.

## EXERCISES

1. Take the tall-tale example's 20 lines and plan all 21 shots with the demo planner: extend it to read `data/lines.json` and `data/words.json` directly, and report which shots fall outside the 1.5–3 s band and why.
2. Add a third style to the demo — night-file captions (2–5 words per chunk, typewriter reveal over 0.35 s) — and show how its chunk boundaries differ from deep-dive's on the same words.
3. Rebuild the estimate check for all six examples: run the estimate formula on each `script.json` and compare against each `data/lines.json` duration; find which style's voice runs furthest from the 2.8 wps assumption and explain why.
4. Write a caption validator: given a `script.json` and its `data/words.json`, check every line's `caps` — chunks start with the same word as the spoken line, exactly one `*` highlight per chunk, 1–3 words per chunk (or the style's own range) — and list every violation with line number.
5. Design a new style pack in the STYLE.md pattern (palette with one rationed colour, cast, components, scenes, caption rules, QA pitfalls) for a topic the Pen already teaches, and draw its six-panel style sheet as a sketch with named panels.
6. Convert one of the six examples' shot lists into a Pen shot plan: for each shot, write its start, its duration, its one visual mode, its camera move, and the word its key reveal lands on.
7. Build a cue audit: from a `data/cues.json`, count cue types, find any cue whose time falls outside every shot's span, and find any shot with no cue at all; decide for each whether it is a real gap or an intentional silence.
8. Implement the tall-tale short-word pairing rule as a standalone function and test it on edge cases: a short word at a line end, a short word before a sentence-ending word, a pair whose combined length is exactly 11, and a pair of 12.
9. Take the stick-story kit idea and design a Pen component library for one recurring subject: list the components, their parameters, and the one rule each component must never break (for example, a prop must always be drawn at the hand that holds it).
10. Run the QA checklist from rule 32 on three frames you describe from any of the six examples: for each frame, state the time, what is on screen, whether the picture matches the word being said at that moment, and one thing that would fail the check if it were changed.

## Honesty Note

Read in full: **124 text files** (97 unique contents — identical copies were verified by md5 and read once in full).

- **Root + scripts (9):** `README.md`, `SKILL.md`, `scripts/estimate.py`, `scripts/new_video.sh`, `scripts/py`, `scripts/selftest.sh`, `scripts/setup.sh`, `scripts/voice.py`, `scripts/words.py`.
- **Style contracts (6):** `styles/deep-dive/STYLE.md`, `styles/inside-out/STYLE.md`, `styles/night-file/STYLE.md`, `styles/paper-atlas/STYLE.md`, `styles/stick-story/STYLE.md`, `styles/tall-tale/STYLE.md`.
- **deep-dive example (21):** `data/cues.json`, `data/lines.json`, `data/words.json`, `data/words.txt`, `index.html`, `script.json`, `sheet.html`, `src/core/board.js`, `src/core/captions.js`, `src/core/engine.js`, `src/core/human.js`, `src/core/lib.js`, `src/core/look2d.js`, `src/core/sdf.js`, `src/core/sets.js`, `src/core/timing.js`, `src/main.js`, `src/sheet.js`, `src/shots.js`, `tools/capture.mjs`, `tools/mix.py`.
- **inside-out example (13):** `data/cues.json`, `data/lines.json`, `data/words.json`, `index.html`, `script.json`, `src/core/captions.js`, `src/core/kit.js`, `src/core/lib.js`, `src/core/timing.js`, `src/main.js`, `src/shots.js`, `tools/capture.mjs`, `tools/mix.py`. (No `words.txt`, no `sheet.html`, no `board.js`, `engine.js`, `human.js`, `sdf.js`, `sets.js`, `look2d.js`, no `sheet.js`, no vendor.)
- **night-file example (21):** `data/cues.json`, `data/lines.json`, `data/words.json`, `data/words.txt`, `index.html`, `script.json`, `sheet.html`, `src/core/board.js`, `src/core/captions.js`, `src/core/engine.js`, `src/core/human.js`, `src/core/kit.js`, `src/core/lib.js`, `src/core/sdf.js`, `src/core/sets3d.js`, `src/core/timing.js`, `src/main.js`, `src/sheet.js`, `src/shots.js`, `tools/capture.mjs`, `tools/mix.py`.
- **paper-atlas example (17):** `data/cues.json`, `data/lines.json`, `data/words.json`, `data/words.txt`, `index.html`, `script.json`, `sheet.html`, `src/core/board.js`, `src/core/captions.js`, `src/core/kit.js`, `src/core/lib.js`, `src/core/timing.js`, `src/main.js`, `src/sheet.js`, `src/shots.js`, `tools/capture.mjs`, `tools/mix.py`. (No vendor.)
- **stick-story example (17):** `data/cues.json`, `data/lines.json`, `data/words.json`, `data/words.txt`, `index.html`, `script.json`, `sheet.html`, `src/core/board.js`, `src/core/captions.js`, `src/core/kit.js`, `src/core/lib.js`, `src/core/timing.js`, `src/main.js`, `src/sheet.js`, `src/shots.js`, `tools/capture.mjs`, `tools/mix.py`. (No vendor.)
- **tall-tale example (20):** `data/cues.json`, `data/lines.json`, `data/words.json`, `data/words.txt`, `index.html`, `script.json`, `sheet.html`, `src/core/board.js`, `src/core/captions.js`, `src/core/engine.js`, `src/core/lib.js`, `src/core/props.js`, `src/core/timing.js`, `src/core/toon.js`, `src/core/world.js`, `src/main.js`, `src/sheet.js`, `src/shots.js`, `tools/capture.mjs`, `tools/mix.py` (this `mix.py` differs from the common copy — read separately, in full).

Deduplication verified by md5: identical in all 6 styles — `src/core/lib.js`, `src/core/timing.js`, `tools/capture.mjs`; identical in 5 styles (all except inside-out, which has none) — `src/core/board.js`; identical in 5 styles (all except tall-tale) — `tools/mix.py`; identical deep-dive = night-file — `src/core/engine.js`, `src/core/human.js`, `src/core/sdf.js`; identical deep-dive = tall-tale — `src/main.js`.

Cross-checks done while reading: each style's `words.json` was verified entry-by-entry against its `words.txt` (deep-dive 102, night-file 95, paper-atlas 102, stick-story 110, tall-tale 151 entries, 0 mismatches; inside-out has no `words.txt`). Cue counts counted from `data/cues.json`: deep-dive 28, inside-out 39, night-file 28, paper-atlas 35, stick-story 41, tall-tale 56.

**Vendored three.js — header/licence only, NOT read line by line (45 files, 15 per 3D style: deep-dive, night-file, tall-tale; byte-identical across the three styles):** per style — `vendor/LICENSE-three.txt` (1,081 B, read in full), `vendor/three.module.js` (691,648 B, header comment read only), `vendor/addons/environments/RoomEnvironment.js` (3,606 B), `vendor/addons/postprocessing/BokehPass.js` (3,394 B), `EffectComposer.js` (4,651 B), `MaskPass.js` (2,231 B), `OutputPass.js` (2,524 B), `Pass.js` (1,706 B), `RenderPass.js` (1,941 B), `ShaderPass.js` (1,576 B), `UnrealBloomPass.js` (12,410 B), `vendor/addons/shaders/BokehShader.js` (5,769 B), `CopyShader.js` (571 B), `LuminosityHighPassShader.js` (1,147 B), `OutputShader.js` (1,490 B). Total 735,745 B per style.

**Fonts — binary, name/size only, NOT read as text (12 files):** `Inter-Black.otf` 619,772 B (all 6 styles); `Inter-ExtraBold.otf` 627,736 B (deep-dive, stick-story, tall-tale); `FreeMonoBold.ttf` 462,256 B (night-file); `Caladea-Bold.ttf` 84,492 B (paper-atlas, tall-tale).

**Images — binary, NOT viewed (6 files):** `style-sheet.png` per style — deep-dive 1,769,522 B; inside-out 1,653,296 B; night-file 1,492,062 B; paper-atlas 1,072,577 B; stick-story 318,302 B; tall-tale 1,265,459 B.

**Nothing else was left unread.** All 187 files on disk are accounted for: 124 read in full + 45 vendored (header/licence only) + 12 fonts (binary) + 6 PNGs (binary) = 187.
