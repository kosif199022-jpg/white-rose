# Lesson: film_project — a lyric motion film built from word timings

- **Source zip:** film_project
- **Date:** 2026-12-03
- **Licence:** No licence file exists in the zip. The README notes the fonts are OFL from Google Fonts (Aref Ruqaa, Amiri, El Messiri, Cairo). Lessons only here — no source code is embedded. The fonts are for local use only and must NEVER be committed to the public repo.
- **What it is:** A complete lyric motion film for the song "من قبل ما أقابلك" — 1080×1920 (9:16), 30 fps, 56.92 seconds, H.264 + AAC 48 kHz. The song audio is used untouched; everything visual is drawn in code. There are no external photos or video clips in the project.
- **Pipeline shape:** `analyze.py` (audio → timing data) → `data/words.json` + `data/audio.js` (data) → `film.js` (the film, drawn on canvas) → `render.py` (headless browser → frames → video) → `sheet.py` (contact sheet for review). `index.html` is only a preview player.

## RULES

1. Make every frame a pure function of time: one `seek(t)` call must be able to draw any instant of the film without remembering earlier frames, so any frame can be re-rendered exactly.
2. Split the work into three jobs that never mix: analysis turns sound into timing data, the film engine turns time into pictures, and the renderer turns pictures into a video file.
3. Let a human supply the lyric line windows, then refine only their edges against measured vocal energy inside each window, instead of trusting either the human or the machine alone.
4. Label timing quality honestly in the data itself: line edges measured from vocal energy, word times inside a line estimated from onsets — never present an estimate as a transcription.
5. When estimating word durations inside a line, weight each word by its length and spend only about 90% of the line span, leaving a tail for the held last syllable.
6. Snap each estimated word start to the nearest real vocal onset within a small window, but never let a word start before the previous word ends plus a minimum gap.
7. Analyse the audio once per video frame (one analysis frame per video frame at 30 fps) so every visual decision can index the audio by frame number.
8. Split the audio into bands with separate jobs: overall loudness, low band for kicks, a vocal band for singing, a high band for sparkle, and spectral flux for change.
9. Derive beats from the data, not from a metronome: find kicks as local peaks in low-band rises, and find tempo by autocorrelating the flux and picking the best lag in a sane tempo range.
10. Ship the analysed audio as plain data the film can read directly (per-frame envelopes, beat positions, tempo, duration), so the picture never has to re-analyse the sound.
11. Keep one source of truth for lyrics: the generated lyrics copy inside the audio data file must be produced from the same timing file, and any timing fix must be made in the source and regenerated, never hand-edited in two places.
12. Give every lyric line exactly one keyword, and treat it differently — larger, with its own colour treatment — so the eye lands on the emotional word of each line.
13. Keep per-line presentation (vertical position, size, ink vs. glow mode) in a small style table indexed by line, separate from both the timing data and the drawing code.
14. Lay Arabic lyrics out right-to-left as whole words: measure each word with the real font, wrap lines at a maximum width, and anchor each row from the right edge.
15. Reveal a word with a mask wipe that moves in the reading direction, so the whole word uncovers at once; never split Arabic letters apart or reveal letter by letter.
16. Bring each word in slightly before it is sung and let the line linger briefly after it ends, so the eye is never chasing the voice.
17. Mark the currently sung word with a glow, and give the keyword an animated gold gradient, so the active word is readable even over a busy picture.
18. Declare scene boundaries and transition kinds as data tables, not as code buried inside scenes, so the film's structure can be read and re-cut at a glance.
19. Make each transition a short symmetric window centred on its boundary (about 0.42 s either side here), so the cut point itself stays the middle of the move.
20. Let every scene return its outgoing focus point, and let the compositor zoom into that point; the zoom then feels motivated because it dives into something the outgoing scene was already showing.
21. Keep two transition kinds and choose per cut: a zoom-into-the-light for most cuts, and a warm flash where a zoom would feel wrong.
22. During a transition, draw both scenes into off-screen buffers first and composite them, instead of letting one scene draw over the other.
23. Prerender expensive static art once at startup — the city skylines, the paper texture, the grain frames, the word-filled portrait — and reuse the canvases every frame.
24. Drive all randomness from seeded generators, so a re-render of the same instant produces the identical frame.
25. Let the audio drive secondary motion: background breathing, glow strength, and pulse sizes should follow the loudness envelope and the kick decay, not a fixed loop.
26. Build characters as parametric silhouettes (breath, walk phase, tilt, wind, scarf) rather than fixed drawings, so the same figure can sit, walk, lean, and breathe across scenes.
27. Light silhouettes with a rim light toward a stated light direction instead of drawing faces or detail; the light, not the outline, does the storytelling.
28. Draw a wet-ground reflection by drawing the same figure flipped and faded, then fading it out with a gradient and ripple lines.
29. For a handwriting scene, precompute the ink strokes as point paths, then spend a total stroke-length budget over time so the drawing reveals itself at a steady pace.
30. Make the writing hand follow the lyric frontier — the position of the latest revealed word — so hand, ink, and sung word stay in the same place.
31. Use words as a texture, not only as captions: a profile can be filled with repeated lyric words, larger every seventh word, to make a portrait out of language.
32. Compress passing days into seconds with a keyframed sky palette plus sun and moon arcs, and let the rim light on the figures follow the sun's position.
33. Finish every frame with the same post pass in the same order: bloom, drifting light leak, vignette, seeded film grain, then fade from and to black.
34. Render by loading the film page in a headless browser, calling the time function for each frame, and piping the canvas snapshots straight into the video encoder.
35. Parallelise rendering by splitting the frame range into chunks, encoding each chunk separately, concatenating them, and only then muxing the untouched original song in — never re-encoding the audio.
36. Keep the preview player and the renderer apart: the preview (play, pause, scrub) is for a human watching, the renderer only ever calls the time function, and always render a few test frames and a contact sheet before committing to a full-film render.

## KNOWLEDGE

- **Word-timing → shot/caption binding:** This is the same binding the Living Pen's lyric-video workflow already uses: on-screen words are bound to word timestamps. Here the binding is explicit and checkable — `words.json` holds 8 lines and 49 words, each word with a start and end, each line with a `given` window (the human-supplied seconds) beside its refined start/end. The demo below re-implements this binding and proves no word is dropped and no shot is empty. Where the Pen binds words to segmented character clips, this source binds words to captioned shots inside one continuous film; the validation idea (every word appears exactly once, every shot has words, times are contiguous) transfers directly.
- **Timing quality is part of the data:** The file carries a `timing_quality` note stating line windows came from the user, edges from vocal energy, and word times are estimated, not automatic speech recognition. The README is equally plain: automatic transcription was unavailable in that environment. The Pen should copy this habit — a timing file that does not state its own accuracy is a trap.
- **Analyze / render / sheet separation:** `analyze.py` only produces data; `render.py` only produces video; `sheet.py` only produces a review contact sheet (4 columns, 360×640 thumbnails with filenames). None of them draws a scene. That separation is what lets the Pen reuse the timing analysis for a different renderer, or reuse the renderer for a different film.
- **`render.py` vs. the Pen's renderers:** The Pen renders with its own Python drawing engine; this project renders by screenshotting a browser canvas. The transferable idea is the interface, not the tool: a pure time function plus a frame loop plus an encoder pipe, with a test-frames mode before the full run, and parallel frame ranges concatenated afterwards.
- **Arabic font roles in `film.js`:** Aref Ruqaa Bold (700) is the lyric face — large, expressive, used for every on-screen word and the closing title. Amiri Bold/Regular is the credit face — the singer's name in the opening and closing cards. El Messiri and Cairo (600/800, woff2) are loaded for the page UI. The engine waits for the fonts to load (`document.fonts.load` + `document.fonts.ready`) before declaring itself ready, so no frame is ever rendered with a fallback font. Fonts are local files under `fonts/`; they are OFL, for local use only, and must never be committed to the public repo.
- **Scene grammar:** Eight scenes, each a named place and feeling (rooftop constellation, rain window, thread between balconies, streetlamp meeting, ink paper, two profiles, days passing, sky answering), each returning a focus point for the outgoing zoom. The film's arc is: he dreams her face in the stars → misses her → a thread joins them → they meet → their story is written → he knows himself through her words → days pass beside her → the sky answers, and the closing card appears.
- **Audio-reactive details worth stealing:** a ring around the moon in the outro whose radius follows the flux envelope; bokeh lights that swell on the keyword; a burst of rings and light petals exactly on the word "تاني"; the constellation drawing itself progressively as the first line is sung.
- **Honest limits recorded in the source:** word timings are estimates, not transcription; the characters, city, and sky are original code drawings with no external footage; the song is re-encoded to AAC only, never cut, stretched, or level-normalised.

## CODE

Original demo: `film_project_demo.py` (same folder as this lesson). It loads timed words, binds them into captioned shots, validates that no word is dropped, no shot is empty, and word times are contiguous, then emits a shot plan with frame numbers at 30 fps. Run with `python3 film_project_demo.py` (built-in sample) or `python3 film_project_demo.py --words <path/to/words.json>`.

Real output — built-in sample run (exit 0):

```
using built-in sample: 2 lines
validation OK: 5 words bound into 2 shots, none dropped, none empty
fps: 30
shot 1: frames 60-181 (2.000s-6.033s) | one two three
    one          frames 60-90
    two          frames 90-135
    three        frames 135-181
shot 2: frames 210-389 (7.000s-12.967s) | four five
    four         frames 210-285
    five         frames 285-389
done: 2 shots, 5 words
```

Real output — run against the source's real `data/words.json` (exit 0):

```
loaded 8 lines from /home/hatch/workspace/living-pen-build/attachments/film_project/film/data/words.json
validation OK: 49 words bound into 8 shots, none dropped, none empty
fps: 30
shot 1: frames 60-181 (2.000s-6.033s) | من قبل ما أقابلك على فكرة
    من           frames 60-74
    قبل         frames 74-89
    ما           frames 89-100
    أقابلك      frames 100-133
    على         frames 133-155
    فكرة        frames 155-181
shot 2: frames 210-389 (7.000s-12.967s) | من قبل ما أشوفك واحشاني
    من           frames 210-227
    قبل         frames 227-252
    ما           frames 252-269
    أشوفك       frames 269-312
    واحشاني     frames 312-389
shot 3: frames 420-599 (14.000s-19.967s) | أنا كنت بحبك من الأول
    أنا         frames 420-454
    كنت         frames 454-482
    بحبك       frames 482-522
    من          frames 522-538
    الأول       frames 538-599
shot 4: frames 630-779 (21.000s-25.967s) | وقابلتك حبيتك تاني
    وقابلتك     frames 630-689
    حبيتك      frames 689-733
    تاني        frames 733-779
shot 5: frames 790-959 (26.333s-31.967s) | أنا قصة اتكتبت على إيدك من أول سطر
    أنا         frames 790-801
    قصة         frames 801-818
    اتكتبت     frames 818-852
    على         frames 852-869
    إيدك       frames 869-892
    من          frames 892-904
    أول         frames 904-916
    سطر         frames 916-959
shot 6: frames 990-1162 (33.000s-38.733s) | مش عارف عني غير اللي إنتي عني عرفتيه
    مش          frames 990-1001
    عارف        frames 1001-1021
    عني         frames 1021-1037
    غير         frames 1037-1051
    اللي        frames 1051-1077
    إنتي       frames 1077-1098
    عني         frames 1098-1114
    عرفتيه     frames 1114-1162
shot 7: frames 1200-1379 (40.000s-45.967s) | بدأت وأنا جنبك أيامي يحلو في العمر
    بدأت       frames 1200-1223
    وأنا       frames 1223-1249
    جنبك       frames 1249-1275
    أيامي      frames 1275-1300
    يحلو       frames 1300-1324
    في          frames 1324-1332
    العمر       frames 1332-1379
shot 8: frames 1380-1559 (46.000s-51.967s) | ما حلمتش بيكي لكن هحلم بعديكي بمين
    ما          frames 1380-1392
    حلمتش      frames 1392-1420
    بيكي       frames 1420-1437
    لكن        frames 1437-1460
    هحلم       frames 1460-1487
    بعديكي     frames 1487-1516
    بمين       frames 1516-1559
done: 8 shots, 49 words
```

The real timing file validated cleanly: all 49 words bound, all 8 shots non-empty, every word's end matching the next word's start inside each line.

## EXERCISES

1. Take a new 4-line lyric and its human-supplied line windows, estimate word times by length weighting with a 10% held tail, and run the demo's validation on the result — fix any gap or overlap it reports.
2. Extend the demo binder so each shot also reports its keyword (one per line, chosen by hand) and the keyword's frame range, then check the keyword never falls outside its shot.
3. Rebuild the scene-boundary table for a 45-second film of your own: pick 6 scene cuts, write the boundary seconds and a transition kind per cut, and justify each zoom's focus point.
4. Write a pure `seek(t)`-style function for a single 5-second scene in Python or JavaScript: given only `t`, it must draw the same picture every time it is called with the same `t`.
5. Given a per-frame loudness array, write a function that returns a glow strength per frame smoothed over neighbouring frames, and a kick-decay value like the one this film uses — then plot both against time.
6. Lay out one Arabic line in code: measure the words with a real font, wrap at a maximum width, anchor from the right, and print each word's x position — then verify no word overflows the frame.
7. Implement a mask-wipe reveal for one Arabic word that uncovers it right-to-left as a whole word, and explain in a comment why the reveal must not split the word into letters.
8. Design a portrait-filled-with-words texture: choose 8 words, a row spacing, and a rule for which words are large, and render it as an image with a real font.
9. Write a contact-sheet script of your own (like `sheet.py`): take a list of frame images, lay them in 4 columns with filename labels, and save one review image.
10. Audit a timing file the way this lesson does: count lines and words, check every word is covered exactly once, check contiguity inside each line, and write a one-paragraph honesty note stating what the timings are (measured, human-given, or estimated) and what is not known.

## Honesty Note

Files read in full (text files read line by line; `data/audio.js` parsed in full programmatically — both of its globals decoded as JSON, its lyric copy compared field-by-field with `words.json` and found identical):

- `README_AR.md` — 5,500 B
- `analyze.py` — 4,270 B
- `render.py` — 3,055 B
- `sheet.py` — 451 B
- `index.html` — 1,871 B
- `film.js` — 62,430 B (837 lines)
- `data/words.json` — 5,217 B (8 lines, 49 words)
- `data/audio.js` — 62,664 B (2 lines: `window.AUDIO` — fps 30, duration 56.9208 s, bpm 69.23, 1,708 frames each of rms/low/voc/high/flux, 31 kicks — plus `window.LYRICS`, identical to the lines in `words.json`)

Not read as text, and why:

- `data/song.mp3` — 911,033 B, audio, not text. Measured with ffprobe instead: MP3, stereo, 44,100 Hz, duration 56.920813 s — matching the film's stated 56.92 s.
- Font binaries (name and size only, never opened as text): `Amiri-Bold.ttf` 413,480 B; `Amiri-Regular.ttf` 431,116 B; `ArefRuqaa-Bold.ttf` 123,852 B; `ElMessiri.ttf` 138,664 B; `cairo-arabic-600-normal.woff2` 13,828 B; `cairo-arabic-800-normal.woff2` 13,880 B. OFL per the README; local use only, never committed to the public repo.
- `__pycache__/render.cpython-313.pyc` — 6,721 B, compiled artifact, skipped.
- No licence file exists anywhere in the zip; the licence is therefore stated as "none found" above, not assumed.
