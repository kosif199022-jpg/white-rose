# Lesson: «ستايلات خام» — the reels / video styles skill (looks, beats, captions, voice)

- **Source zip:** khaam-styles (khaam-styles.zip)
- **Date:** 2026-12-03
- **Author of the skill:** راشد الحازمي (Rashid Al-Hazmi), version 1.0 (2026-12-03)
- **Licence (as stated in LICENSE.md):** the skill itself is free — you may use it and publish the films made from it anywhere, commercially or personally, without crediting the author; you may NOT sell the skill itself or publish it under your own name. Third-party parts: three.js r187 under the **MIT licence** (© 2010–2026 the three.js authors); the two bundled fonts, Baloo Bhaijaan 2 and Lalezar, under the **SIL Open Font License 1.1**; HyperFrames is fetched from npm at render time and carries its own licence. All drawings, 3D worlds and sounds are made in code by the skill — no third-party images or samples.
- **Track:** attachments (Living Pen teaching program) — plugs into the reels + montage + Arabic typography work (dua reels, lyric videos, couple-motion).
- **Plug-in map:** looks (flat / paper3d / world3d) → the Pen's style system; beats + the nine-beat method → shot planning; captions.js → Arabic caption timing; cues.js / cues.mjs → sound placement; voice.mjs / listen.mjs → narration tooling (study-only for the Pen: dua reels always reuse the reference video's own audio, and the 2,126-voice library is study-only, never for publishing); w3d-core / w3d-engine / w3d-fareej → deterministic 3D world-building; fonts → local use only, NEVER committed to the public repo.
- **The sample story:** «ليش البرجيل يبرّد البيت بدون كهرباء؟» — 116 words, 44.4 s, 9 lines, one boy (Salem, 10) and his grandfather, in an old Gulf quarter by the sea. The skill's own cast is Salem and his grandfather; the Pen's own two characters are a different pair and are never mixed into this skill's cast.

## RULES

1. One story, one script, one voice take, three looks: the same words, the same seconds, only the picture changes — a short film runs about 45 s, a long one about 75 s, in 9:16.
2. Follow the nine beats in order: hook, who, felt, part, step 1, step 2, loop, extra, payoff — never reorder them, never skip one.
3. A short film is 9 lines and 100–125 words; a long film is 12 lines and 165–195 words (about 65–75 s).
4. Every line names a person, a part or a place — nothing is said that the picture cannot hold.
5. The hook is a contradiction that becomes a question, and it carries the film's only number, if the film has one at all.
6. One key word per line; the board still for that line is taken just after it.
7. Words must not need one look's picture: never say «look at the arrow» or «here», because the other two looks have no arrow and no «here».
8. Keep one dialect across the title, the lines, the captions, the cover, the description and the question — never mix dialects.
9. Write the voice text in short sentences of 5–9 words; put harakat only on words the voice could misread; never write «…».
10. Use at most one or two numbers, all true, each with a named source, each shown by something on screen — a thermometer, a counter — never a number that only floats in the voice.
11. Respect the world of every film: nothing religious, military or political; no brand or logo; men in a thobe and a plain ghutra without an igal, or plain clothes; women in an abaya and a headscarf; children plain; nothing that harms a person or an animal on screen.
12. Test an idea five ways before writing it: the thing test, the turn test («everyone thinks …, but the truth is …»), the picture test, the two-sentence test, and the three-looks test.
13. One clock for three looks: every event is keyed to a measured word or line, never to a fixed second, so a new voice take moves every move and every sound with its word.
14. The film ends 0.9 s after the last word; 30 fps; 1080×1920.
15. Measure words from the take's own voice envelope (10 ms windows, pauses of 0.10 s or more are word boundaries); the voice API's times only name words — they run up to about 0.3 s late after a pause.
16. Keep the pace at or under 2.7 words a second, silence at or under 8% of the take, and no pause over 0.30 s except one beat of up to 0.6 s; shorten pauses only inside silence, never by stretching the voice.
17. Captions are 3–5 words per card (1–2 only at a sentence end or on a key word), never across a story line, at most two rows, the widest card at most 62% of the frame width, 0.8–2.2 s on screen.
18. Each word lights on its spoken word; the line's key word sits on a red box; no harakat on screen, no punctuation except a real question's «؟»; digits written in Arabic (٤٩).
19. The first card is shown whole at frame 0, with no entrance; every card appears 0.06 s before its first word.
20. The caption band is low by default (y 0.575–0.695) and moves high (y 0.175–0.295) for a whole card when the picture's subject sits under it.
21. A cue onset sits in a voice gap or on a word's edge (the first or last 20 ms of a run), never inside a word's core (start +30 ms to end −30 ms).
22. Family leads: a hit lands about 70 ms before its event; a pop or tick up to 100 ms before or 70 ms after; a whoosh up to 250 ms ahead with its peak on the event; a bed within ±300 ms.
23. A cue is never dropped: if the voice runs on through the event, move the picture event up to 5 frames, or move the sound to the nearest pause — and the finish step forces it to the nearest legal place and reports it.
24. At least 30 cues per film, zero onsets inside a word, no stretch longer than 8 s without a cue.
25. Cue families and their sounds: hit (thud, knock, stone, clank, cloth), pop (pop, drop, bloop, chime, sparkle), tick (tick, click), whoosh (whoosh, swish, gust, rise), bed (swell, shimmer).
26. The finish mix is −14 LUFS ±0.25 with a true peak under −1 dBTP, music 15 dB under the voice and effects about 5 dB under; never a noise bed — every sound is synthesized in code, seeded and deterministic.
27. Every frame is a pure function of time: no wall clock, no unseeded random, no CSS animation, no video or audio inside the frame — the same inputs give the same pixels.
28. Flat look: cut the thing open — the mechanism in section, parts landing on words, arrows, a gauge, cards; one framing per line, with a move into it.
29. Paper3d look: 2D drawn characters lit inside a 3D world; a new shot about every second (about two per line); faces carry the line, so a face must be about 250 px wide where its expression matters.
30. World3d look: one place, one continuous camera on Hermite keys (8–12 m/s in the air, 2–4 m/s landing, under 1 m/s on close detail); the camera never passes through a surface.
31. Check the camera before rendering: a probe walks the film frame by frame and flags through (crossing a surface), touch (closer than 0.15 m), fill (a wall filling most of the frame closer than 1 m), and person (standing inside a person's box); solids are checked with a 0.15 m pad, and the tower is never entered — look down into it from at least 2 m above its walls.
32. Build the world in code, deterministically: seeded noise and procedural textures (plaster, coral stone, teak, mangrove poles, palm mats, sand, clay, sadu weave) — no image files; big flat surfaces as graded grids, never one huge quad, which would flicker in depth.
33. Light like a photographer: one sun with texel-snapped soft shadows fitted to each shot, a procedural sky dome that is also the scene's environment light, zones that dim the sky light indoors, and lamps that switch on at dusk and night.
34. Make the air visible: cool ribbons from the sea into the windward opening and down the shaft, warm ribbons out of the leeward shafts, dust motes in the door's sunbeam, a wet cloth that flutters and drips — all pure functions of frame time.
35. Build in order — time, board, stills, film, side, cover — and deliver into a folder with the cover, title, description, pinned question, a 1-fps sheet and a report with SHA-256; the board is read right-to-left, line 1 on the right.
36. Voice tooling is study-only for the Pen: dua reels always reuse the reference video's own audio, and the 2,126-voice library is study-only, never for publishing; a voice key is never printed or said in chat, and every paid request is logged with its counter before and after.

## KNOWLEDGE

**What the Pen learns from this source.** A complete, working system for turning one short Arabic story into a finished vertical film in three different animation styles from a single voice take — not three separate films, but one plan (story + measured words + cards + cues) rendered three ways. The core insight is the *shared clock*: the staged story package (lines with slots, measured words, gaps, caption cards, cast, place, mechanism) is the single source of truth, and every look, every caption and every sound reads it. That is directly reusable in the Pen's reels: a dua reel or a lyric video can be planned once (beats, words, cards, cues) and rendered in several looks without re-timing anything.

**Story craft.** The nine-beat method is a tight machine for explaining how a thing works: hook (contradiction → question), who, felt (a feeling plus a question in the head), part (named, with its shape, the name as the key word), step 1 (outside → inside), step 2 (inside build), loop (why it keeps working), extra (an improvement trick), payoff + a question answerable in one word or one choice. The idea tests (thing / turn / picture / two-sentence / three-looks) are a pre-writing filter the Pen can run on any film idea before a single line is written.

**Measured numbers (the skill's own build PC, 2026-12-02/03, one render worker).** The sample film is 44.4 s (planned 45.6 s at 2.6 words/s). Flat rendered in 1 min 55 s with 40 cues, 0 inside a word, longest gap without a cue 2.6 s, board of 9 stills in 16 s. Paper3d rendered in 2 min 54 s (1,334 frames), 34 cues, 22 shots, board in 34 s. World3d rendered in 3 min 14 s (1,334 frames, about 0.14 s/frame), sound + checks 22 s, board in 35 s. Credits on the sample: voice take 636 chars = 308 credits, music 47 s = 712 credits, voice design 198 chars = 198 credits — so a film's cost can be estimated before it is made (take ≈ 0.5 credit/char, design ≈ 1 credit/preview char, music ≈ 15/s).

**Determinism as a discipline.** Nothing in any look reads the wall clock; randomness is seeded (a named generator per stream, so adding a new stream never reshapes the old ones); the frame is a pure function of `t`. That is what makes the board, the stills, the film and the side-by-side all agree, and what lets a new voice take move everything without re-drawing anything. The Pen's own engines should be held to the same rule: a plan that cannot be re-rendered byte-identically is a plan that cannot be checked.

**The three looks, and when each earns its place.** Flat is the teacher: it cuts the thing open and shows the mechanism, so it carries steps 1, 2 and the loop best. Paper3d is the feeler: drawn faces lit in a real 3D world, a new shot about every second, so it carries the hook, the felt beat and the payoff. World3d is the place: one continuous camera through a real quarter, so it carries the who beat and the wide payoff, and it is the most expensive — it needs a GPU, a camera probe, and a solids table for every place. The Pen should choose the look per beat, not per film, when it can.

**The 3D world layer.** A whole old Gulf quarter — hero house, barjeel with four shafts, majlis, lane, neighbours, beach, sea, boats, palms — built from numbers in code: procedural textures with albedo + normal + roughness (plaster with coral stone showing through, rising damp, rain streaks), a material patch for world-space weathering and indoor sky-light zones, box-projected UVs in metres, merged geometry per material. The renderer is a full post chain (HDR target, half-res AO, ray-marched sun shafts with dust, height haze, depth of field, bloom, ACES, grade, vignette, seeded grain) with five times of day (noon, golden, late, dusk, night) and three quality levels. The camera discipline is the transferable part: named spots and anchors, a solids table with a pad, a probe that walks every frame, and the rule that a camera never enters a tower — it looks down from above.

**Captions as a system, not a style.** Cards are built once per story from measured words by a small dynamic programme (3–5 words, breaks preferred at sentence ends and commas), each word lights on its spoken word, the key word gets a red box, the band moves up when the subject is underneath, the first card is shown whole at frame 0. For the Pen's lyric videos — where beautiful Arabic typography is the top priority — this is the timing half of the craft: the lettering is the Pen's, the timing rules are these.

**Sound as a system.** Cues are events with reasons (what moves, what to notice, why sound helps), placed by one shared rule, checked by the finish step (0 onsets in words, longest cue-free stretch, frozen-frame detection, blank-span detection), mixed to broadcast loudness. The sound families and their named sounds are a vocabulary the Pen can reuse for any reel.

**Voice, with a boundary.** The skill's voice pipeline (ElevenLabs Voice Design + v4 takes with character timestamps, tightening inside silence only, evening levels, credit logging, recovery before re-paying, own-voice capture via Whisper on-device) is studied, not adopted: for the Pen, dua reels always reuse the reference video's own audio and the 2,126-voice library is study-only. The transferable parts are the *timing* discipline (measure from the take's own envelope; API times only name words) and the *accounting* discipline (log every paid request with counters).

**What does not transfer.** The skill's cast (Salem and his grandfather) and its place (the Gulf quarter) are its own; the Pen's two characters stay the Pen's. The skill's respect rules (dress, no religious/military/political content, no brands) are compatible with the Pen's and are adopted as stated.

## CODE

Demo: `khaam_styles_demo.py` — an original Python look / beat / caption planner. It takes a nine-beat plan (lines with words and one key word each) plus cue events, assigns measured-style word timings, packs caption cards, places every cue onset in a voice gap by the shared rule, validates the plan against the CONTRACT rules (beat order, 100–125 words, one key word per line, pace ≤ 2.7 words/s, card size and duration, no cue inside a word core, no cue-free stretch over 8 s), and emits a timed caption / shot plan for all three looks. It runs two cases: a good wind-tower plan (PASS) and a deliberately broken plan (FAIL, showing the validator catching each violation). It copies no source script.

Run: `python3 khaam_styles_demo.py` — exit 0. Real output:

```
====================================================================
CASE A — the wind-tower plan (9 lines, one key word each)
====================================================================
lines: 9  words: 101  film_s: 41.18 s  pace: 2.51 words/s
caption cards: 25  cues: 10 (CONTRACT wants >= 30 in a full film; this demo plan is scaled down)
VERDICT: PASS — plan satisfies the CONTRACT rules

-- timed caption cards --
  c1  L1  -0.06- 1.86 s  (5 words)  في صيف بلغت فيه الحرارة
  c2  L1   1.84- 3.76 s  (5 words)  خمسين درجة وقف سالم أمام
  c3  L1   3.74- 4.90 s  (3 words)  بيت قديم بارد
  c4  L2   5.13- 7.05 s  (5 words)  سالم طفل في العاشرة يهرب
  c5  L2   7.03- 8.19 s  (3 words)  من الشمس ويدخل
  c6  L2   8.17- 9.33 s  (3 words)  بيت جده القديم
  c7  L3   9.56-11.48 s  (5 words)  دخل سالم الغرفة فأحس بهواء
  c8  L3  11.46-12.62 s  (3 words)  بارد ينزل على
  c9  L3  12.60-13.76 s  (3 words)  رأسه من فوق
  c10  L4  13.99-15.91 s  (5 words)  فوق السطح برج مربع مفتوح
  c11  L4  15.89-17.81 s  (5 words)  من أربع جهات اسمه البرجيل
  c12  L5  18.04-19.58 s  (4 words)  الريح تجيء من البحر
  c13  L5  19.56-21.48 s  (5 words)  فتضرب في الفتحة ولا تجد
  c14  L5  21.46-22.62 s  (3 words)  طريقا غير تحت
  c15  L6  22.85-24.77 s  (5 words)  داخل البرج جداران يقسمانه إلى
  c16  L6  24.75-26.29 s  (4 words)  أربع ممرات ينزل الهواء
  c17  L6  26.27-27.43 s  (3 words)  في ممر منها
  c18  L7  27.66-29.58 s  (5 words)  والممرات الثانية يطلع منها الهواء
  c19  L7  29.56-31.48 s  (5 words)  الحار لأن الريح تسحبه وراءها
  c20  L8  31.71-33.25 s  (4 words)  وبعض الجيران يعلق قماشا
  c21  L8  33.23-34.39 s  (3 words)  مبلولا في الفتحة
  c22  L8  34.37-35.53 s  (3 words)  فالهواء يبرد أكثر
  c23  L9  35.76-37.68 s  (5 words)  يعني بيت أجدادنا يبرد بالريح
  c24  L9  37.66-39.20 s  (4 words)  بلا كهرباء فهل تنام
  c25  L9  39.18-40.34 s  (3 words)  الليلة على السطح؟

-- cues (onset placed in a voice gap) --
    0.33 s  bed     swell    the film opens high over the hot quarter
    6.66 s  hit     stone    his foot on the door's stone sill
   11.85 s  bed     shimmer  the cool room: the heat falls away
   17.04 s  hit     stone    the tower's name lands on the tower seen whole
   21.47 s  whoosh  gust     the camera swings out over the sea
   25.90 s  tick    click    over the open top: the two walls cross in an X
   30.33 s  whoosh  rise     the camera climbs back up over the top
   35.14 s  pop     drop     a drop falls from the cloth's hem
   38.43 s  bed     swell    dusk settles over the quarter and the sea
   40.34 s  pop     chime    the last word is said; a soft chime closes the film

-- shots: flat (one framing per line; the thing cut open, parts landing on words) --
  L1: one framing, high over the quarter, the sea behind in haze
  L2: one framing, behind Salem at walking distance, to the threshold
  L3: one framing, high three-quarter in front of him as he sits
  L4: one framing, up the front between the two palms, the tower whole
  L5: one framing, a loop out over the sea, then in with the wind
  L6: one framing, straight down over the open top: the X, the four shafts
  L7: one framing, back up: the warm air rising in the other three shafts
  L8: one framing, on with the wind to the neighbour's wet cloth
  L9: one framing, back and up over the quarter into dusk, the wide

-- shots: paper3d (about two shots per line; faces and reactions carry the line) --
  L1: shot A (high over the quarter, the sea behind in haze) / shot B (reaction on 'خمسين')
  L2: shot A (behind Salem at walking distance, to the threshold) / shot B (reaction on 'سالم')
  L3: shot A (high three-quarter in front of him as he sits) / shot B (reaction on 'بارد')
  L4: shot A (up the front between the two palms, the tower whole) / shot B (reaction on 'البرجيل')
  L5: shot A (a loop out over the sea, then in with the wind) / shot B (reaction on 'البحر')
  L6: shot A (straight down over the open top: the X, the four shafts) / shot B (reaction on 'ممرات')
  L7: shot A (back up: the warm air rising in the other three shafts) / shot B (reaction on 'الحار')
  L8: shot A (on with the wind to the neighbour's wet cloth) / shot B (reaction on 'قماشا')
  L9: shot A (back and up over the quarter into dusk, the wide) / shot B (reaction on 'السطح؟')

-- shots: world3d (one continuous camera; the place carries the line) --
  L1: camera key at 0.00 s, high over the quarter, the sea behind in haze
  L2: camera key at 5.19 s, behind Salem at walking distance, to the threshold
  L3: camera key at 9.62 s, high three-quarter in front of him as he sits
  L4: camera key at 14.05 s, up the front between the two palms, the tower whole
  L5: camera key at 18.10 s, a loop out over the sea, then in with the wind
  L6: camera key at 22.91 s, straight down over the open top: the X, the four shafts
  L7: camera key at 27.72 s, back up: the warm air rising in the other three shafts
  L8: camera key at 31.77 s, on with the wind to the neighbour's wet cloth
  L9: camera key at 35.82 s, back and up over the quarter into dusk, the wide

{"look": "flat", "film_s": 41.18, "words": 101, "cards": 25, "cues": 10}
====================================================================
CASE B — a broken plan (missing key word, wrong beat, cue in a word, too many words)
====================================================================
lines: 9  words: 126  film_s: 50.68 s  pace: 2.53 words/s
VERDICT: FAIL (5 violations)
  - line 6: beat should be step2, got step1
  - short film needs 100-125 words, got 126
  - line 4: key word 'البرجيل' must appear exactly once, appears 0
  - cue thud at 1.240 s falls inside the word 'فيه' (1.140-1.420)
  - no cue for 49.4 s at the end of the film
```

Notes on the output: card c1 starts at −0.06 s because the rule puts a card 0.06 s before its first word and the first word is at 0.00 s — in a real renderer the first card is clamped to frame 0 and shown whole, which is exactly the skill's rule. The demo's 10 cues are a scaled-down plan; a full film needs at least 30 cues by the CONTRACT, and the demo says so in its output.

## EXERCISES

1. Take the demo's sample plan and re-write it for a different mechanism (for example a clay water jar that cools by evaporation, or a well with a rope and bucket): keep 9 beats in order, 100–125 words, one key word per line — then run the planner and get a PASS.
2. Break the sample plan in three separate ways (wrong beat order; two key words in one line; a cue onset inside a word's core) and confirm the validator lists each violation by name.
3. Re-time the plan for a slower voice: change the word timing so the pace drops to about 2.0 words/s, then check that the pace, the card durations (0.8–2.2 s) and the film length still pass — and say what breaks first if you slow it further.
4. By hand, pack one 13-word line into caption cards using the 3–5 word rule with an early break on the key word, then check your cards against the demo's `cardify` output for the same line.
5. Design a flat-look shot list for one line of your new mechanism story: one framing, one cut-open mechanism, one part landing on a word, one gauge or card — write it as a shot dict the planner can print.
6. Design a paper3d shot list for the same line: two shots, one every ~2 s, with the face carrying the key word — state the face size in pixels and which expression the face wears on the key word.
7. Design a world3d camera path for the same line: three Hermite keys with speeds, then check them by the probe rules by hand (no key inside a solid, at least 0.15 m from every surface, never inside the tower).
8. Place five cues for one line using the shared rule: for each cue give its family, its sound, its anchor word and its onset, and prove that no onset falls inside any word's core (start +30 ms to end −30 ms).
9. Write a mix-check function: given a finished film's measured loudness, true peak, music level under the voice and effects level under the voice, decide pass/fail against −14 LUFS ±0.25, peak under −1 dBTP, music 15 dB under, effects about 5 dB under — and test it on one passing and one failing set of numbers.
10. Plug-in exercise: take one reel the Pen already makes (a dua reel or a lyric video) and map each of its parts onto the khaam-styles pipeline — which part becomes a look, which becomes beats, which becomes caption cards, which becomes cues — and write down what changes and what stays the same. The voice stays the reference's own audio; nothing from the 2,126-voice library is used for publishing.

## Honesty Note

All 62 files of the zip were accounted for. 59 text files were read in full; 2 font binaries were recorded by name and size only (binary); 1 minified vendored library was read by header + licence only (see below).

Files read in full (size in bytes):

- `LICENSE.md` (1562), `SKILL.md` (37992), `START-HERE.md` (4039)
- `reference/method.md` (6495), `reference/ideas.md` (7315), `reference/looks.md` (6434), `reference/looks.json` (5600), `reference/beats.json` (5442), `reference/plan-example.json` (8651)
- `scripts/install.mjs` (5385), `scripts/build.mjs` (32892), `scripts/voice.mjs` (39658), `scripts/beats.mjs` (16661), `scripts/listen.mjs` (5112), `scripts/finish.mjs` (24670)
- `kit/CONTRACT.md` (9604)
- `kit/flat/README.md` (8339), `kit/flat/core.js` (12181), `kit/flat/index.html` (3246), `kit/flat/make.mjs` (7204), `kit/flat/people.js` (36794), `kit/flat/sample/film.js` (23988), `kit/flat/sample/set.js` (58408), `kit/flat/template/film.js` (9977), `kit/flat/template/set.js` (13695)
- `kit/paper3d/README.md` (10560), `kit/paper3d/cast.js` (37819), `kit/paper3d/cues2.mjs` (5738), `kit/paper3d/figure.js` (8696), `kit/paper3d/film2.js` (27451), `kit/paper3d/look.json` (116), `kit/paper3d/look2-world.js` (14264), `kit/paper3d/make.mjs` (8434), `kit/paper3d/story2.js` (9324)
- `kit/shared/captions.js` (14134), `kit/shared/cues.js` (5830), `kit/shared/cues.mjs` (768), `kit/shared/stage.mjs` (10117)
- `kit/shared/fonts/OFL-BalooBhaijaan2.txt` (4380), `kit/shared/fonts/OFL-Lalezar.txt` (4383)
- `kit/world3d/README.md` (29587), `kit/world3d/LICENSE-three.txt` (1081), `kit/world3d/cues3.mjs` (5883), `kit/world3d/film3.js` (29829), `kit/world3d/lab.html` (2699), `kit/world3d/look.json` (116), `kit/world3d/make.mjs` (7407), `kit/world3d/story3.js` (9899), `kit/world3d/tools/camprobe.js` (13310), `kit/world3d/tools/shoot-page.mjs` (5878), `kit/world3d/tools/shoot.mjs` (5540), `kit/world3d/w3d-cards.js` (8624), `kit/world3d/w3d-core.js` (49622), `kit/world3d/w3d-engine.js` (37262), `kit/world3d/w3d-fareej.js` (85639), `kit/world3d/w3d-fx.js` (27126), `kit/world3d/w3d-look3.js` (9732), `kit/world3d/w3d-people.js` (18365), `kit/world3d/w3d-world.js` (4867)

Not read line by line, and why:

- `kit/shared/fonts/BalooBhaijaan2.ttf` (285508) and `kit/shared/fonts/Lalezar-Regular.ttf` (290016) — binary font files; recorded by name and size only. Their licences were read in full in the two OFL text files above.
- `kit/world3d/three.min.js` (749242) — minified vendored third-party library (three.js r187); only its header was read (it confirms the three.js export table) plus `LICENSE-three.txt` (1081) in full. It is not the skill's own code.

Nothing was pushed to GitHub. No files outside the lesson and its demo were edited.
