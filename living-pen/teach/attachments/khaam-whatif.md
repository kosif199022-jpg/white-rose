# Lesson: «ماذا لو خام» — the "what if" storytelling / film kit

- **Source zip:** khaam-whatif (khaam-whatif.zip)
- **Date:** 2026-12-03
- **Author of the skill:** راشد الحازمي (Rashid Al-Hazmi), version 1.1 (1 December 2026)
- **Licence (as stated in LICENSE.md):** the skill itself is free — you may use it and publish the videos made from it anywhere, commercially or personally, without crediting the author; you may NOT sell the skill itself or publish it under your own name. The three bundled fonts (Baloo Bhaijaan 2, Kufam, Lalezar) are under the **SIL Open Font License 1.1**. HyperFrames is downloaded from npm at render time and carries its own licence. All drawings (characters, places, props) and sounds are generated in code by the skill, with no third-party images or samples.
- **Track:** attachments (Living Pen teaching program) — plugs into the novels / imagination track and the film / montage work: counterfactual story construction, character / place / prop systems, plan-driven film assembly.
- **Plug-in map:** story.md → narrative rules; people.js / places.js / props.js → world-building (cast, sets, objects); plan-example.json / plan-example-light.json → shot planning; core.js / film.js → the deterministic 2D engine; build.mjs → the render / sound / QA pipeline; voice.mjs / listen.mjs → narration (study-only for the Pen: dua reels always reuse the reference's own audio); fonts → local use only, NEVER committed to the public repo.

## RULES

1. A "what if" film is one rule changing one world: state the rule once, then show what the hero does with it, what it costs, and how it turns — never explain the rule twice.
2. Open on the biggest moment: the hook must land in the first 5 seconds, before any explanation, so the viewer sees the power at its most striking.
3. Follow the beat map in order: hook, rule, first time, climbing tests, price, twist, loop back, question — a beat every 30–45 seconds in a long film, 7–8 beats in a short one.
4. The rule must be in the film by second 30 at the latest, in one line, said and shown once.
5. The climb is three to five tests, each bigger and funnier than the last, with a number counting them on screen.
6. Every power has a price that grows quietly: show the cost as a running number the viewer can watch, not as a speech about it.
7. The twist is the climax: someone else has the power, or the rule turns on the hero — never a bigger test wearing a twist's clothes.
8. End by looping back: return to the first picture, the same place and the same light, now understood, then hand the rule to the viewer with one question.
9. A short film is 220–300 words at about 2.2 words a second (1.5–2.5 minutes); a long film is 1,100–1,500 words (8–12 minutes) with a low point and two or three true, simple facts near the idea.
10. The rule must be one short physical sentence with a clear on and off the camera can show — a clap that stops time and a clap that starts it again, never a rule that lives only in the hero's head.
11. A power works on things, not on minds: no reading thoughts, no controlling anyone, and it must have a way to turn.
12. When a wish cannot be drawn, move it to a drawable moment instead of promising it: lifting a car becomes carrying a whole melon pyramid on one hand; flying over the roofs becomes rising slowly in the air while a brother holds your leg.
13. Keep a fixed list of what the kit can and cannot draw, and check every idea against it before writing: cars that move, giants, shrinking, walking houses, water, fire and animals (except the mosquito) are out.
14. The narrator speaks in the second person, present tense, in short sentences of 4–12 words, one picture per sentence, with the action word placed exactly where it happens on screen.
15. Write numbers as words in the narration text and let the counter show them as digits; keep the dialect light and wide so every Arab viewer follows, and never put harakat or punctuation in on-screen text.
16. Put harakat only in the voice's own text, only on words the voice could misread, and use at most one or two feeling tags in the whole film, on the twist or the last laugh.
17. Time every event to a spoken word: a hit (clap, tap, drop, topple) lands about 70 ms before its word, and no effect ever starts inside a word.
18. With a power over others the hero never touches a stranger, never takes anything, never cheats and never embarrasses anyone — he helps, plays, or fixes what fell.
19. Respect the world of every film: a mother wears an abaya and headscarf, women and girls are dressed modestly, no mosque, flag, verse, religious symbol or animal inside a home, and a frozen person stands or sits, never lies as if fallen.
20. No real people, no brands, no politics, no religion as a subject, no romance, no blood, no weapons — and when a question touches what the world does not show, steer it quietly into a safe world and use the new title without explaining why.
21. The hero is "you": one flat outlined figure in a hoodie, jeans and white shoes, no national dress, so anyone can be him; the cast wears the clothes of the country the dialect belongs to.
22. A plan is data, not prose: title, rule, dialect, length, hero, cast, music, question, thumbnail, and a list of shots — each shot one camera and one or two sentences, with place, time, rain, seed, actors, props, groups and events.
23. A shot without "same" opens a new scene with its own world clock; a shot with "same" is a new camera on the previous scene, so a freeze or a falling thing carries across the cut.
24. Reuse three to five places and the same cast across a film, and reuse the same seed for the same street so the loop back returns to a street the viewer recognises.
25. Give every prop a home: on a hand, at rest, falling with physics, floating, or part of a group — and a caught thing hangs where its fall stopped, so send the catcher there instead of reaching for empty air.
26. Tell every power with time, weight and moves the kit already has: slow motion plus a high throw for lightness, a let-go plus a thud and a shake for heaviness, a long high jump for floating, a dash with speed lines for speed.
27. A freeze drains colour from the clap point outward over about a second and brings it back the same way; the hero and anyone marked "outside" keep their colour and run on film time while the world runs on world time.
28. Choose the camera per shot — follow a walker, slow push for a feeling, pan, or a cut for a new thought — eased, never out and back, never a speed ramp, with every layer covering the frame at any zoom.
29. Captions are 3–5 words a card, each word lighting on its spoken word, inside a box that never covers a face or a thing in flight; a counter that would show a lone zero shows the word for zero instead.
30. Chapters take the viewer's words and the film's dialect, never the recipe's labels and never a name that gives the twist away, and a chapter under 10 seconds joins its neighbour.
31. Make every frame a pure function of time: seeded randomness, fixed-step physics, no wall clock — so the same plan gives the same frames on any computer, in any order, by any worker.
32. Draw flat with one warm outline, one flat shade per colour, gradients only in skies, three or four parallax layers, and a paper grain tile over the frame; let the freeze pass tint every fill cool blue-grey through one colour function.
33. Build characters as a cut-out rig — pelvis, torso, head, two-bone arms and legs — with eased poses, walk / run / dash cycles by distance, blinks, and feelings carried in eyes, brows and mouth, not adjectives.
34. Render the picture and the sound as one pipeline: word timings from the voice's own envelope, gaps inserted only in pauses, effects kept out of the words, music about 15 dB under the voice and muffled in each freeze, mixed to −14 LUFS.
35. Check before delivery: a 1-fps contact sheet, zero blank frames, zero bare edges (the magenta sentinel must never show), loudness near −14 LUFS, and every effect's start checked against the voice's own speech runs.
36. Let the user change the film in words: rain ×0.5 or ×1.6, holds +0.5 for slower, a hoodie colour code for a new colour, captions or music off — and rebuild with the same voice, showing only what changed.

## KNOWLEDGE

The Pen learns a complete counterfactual-story machine from this source. From story.md it learns the nine-beat map and the discipline of one physical, reversible rule with a visible on/off, a climbing test ladder, a quiet price and a twist that turns the rule on its owner — plus the narrator's voice (second person, present tense, 4–12-word sentences, one picture per sentence, dialect word tables for Saudi/Gulf, Egyptian, Levantine, Moroccan and formal Arabic) and the respect rules that bound every world it builds. From kit.md and the two plan examples it learns plan-as-data: shots as camera + sentences, scenes joined by "same", actors with poses and feelings, props with physics, groups (the melon pyramid that topples, hangs and is rebuilt bottom row first), events landing on spoken words with a 70 ms lead, counters, captions and chapters. From core.js / people.js / places.js / props.js it learns how a deterministic 2D world is built in code: seeded randoms, easing, a parallax camera, a flat outlined style with a freeze tint, a cut-out character rig with two-bone IK and gait cycles, thirteen parametric places with skies and times of day, and a fixed-step physics engine (1/240 s, gravity, bounce, friction, rolling, sleeping bodies). From film.js it learns the world clock — piecewise-linear rate, freeze in 0.35 s, release in 0.3 s, slow motion at 0.15 — and the freeze composite (two passes through a growing soft mask with a bright ring at its front), rain as streaks or hanging beads, and captions that move to the top when a face would sit under them. From build.mjs it learns the delivery pipeline: timing words on the voice's envelope, snapping word starts to speech runs, inserting breath pauses before claps, synthesising scene sounds in code, ducking music in freezes, loudness to −14 LUFS, and self-checks (blank frames, bare edges, effects against words). From voice.mjs and listen.mjs it learns the two narration routes — a designed ElevenLabs narrator (voice design, pitch and pace measured, saved and reused) or the user's own recording timed on-device with Whisper — and that keys never go in chat. From SKILL.md it learns the workflow around the machine: install checks, ten ideas on demand, one-message plans, a storyboard the maker looks at with their own eyes before approval, and changes in plain words. The strongest transferable lesson is the architecture itself: story as a validated data plan, rendering as a pure function of time, and quality as automated checks — the same shape the Pen's own film and montage work should take.

## CODE

Original demo: `khaam_whatif_demo.py` — a "what if" story planner. It takes a premise, a one-line rule, a dialect, people, places and props; validates the plan against the kit's story rules (one short rule with a clear on/off, at most five reusable places, only drawable places and props, exactly one hero, no forbidden content); builds the eight-beat short-film map with a four-step climbing ladder; and emits a timed shot plan at ~2.2 words a second, plus a rejection demo for an undrawable plan. Run with `python3 khaam_whatif_demo.py`.

Real output (exit 0):

```
validation problems: none
premise: What if you could stop time by clapping?
rule: clap once and time stops, clap again and it runs  |  dialect: Saudi
beats: 8  shots: 11  words: 272  length: 125.2s (~2.17 wps)
cast: you, mom, brother, grandpa
places: home, kitchen, souq, street
    0.0s  من النهاية    12s  street  open on the biggest moment, hook in the first 5 seconds
   12.0s     القاعدة     8s  home    state the one rule, said and shown once, by second 30
   20.0s  من البداية    25s  souq    the first time it happened, small, at home, by accident
   45.0s      السلّم   8.8s  kitchen catch a falling glass before it breaks
   53.8s      السلّم   8.8s  street  stop the rain mid-air and walk between the drops
   62.6s      السلّم   8.8s  souq    rebuild the toppled melon pyramid while time stands still
   71.4s      السلّم   8.8s  street  save your brother's ball before it rolls into the street
   80.2s       الثمن    12s  home    what it costs, something he did not notice, a number on screen
   92.2s      اللفّة    18s  souq    the twist: someone else has it, or the rule turns on him  TWIST: grandpa claps too: he had the rule all along
  110.2s      الرجعة    10s  street  back to the first picture, now understood, same place and light  TWIST: same street, same rain, now understood
  120.2s       سؤالك     5s  home    one line that hands the rule to the viewer
bad plan problems: ['rule needs a clear on/off the camera can show', "not drawable places: ['sky']"]
{"ok": true, "beats": 8}
```

## EXERCISES

1. Write ten fresh "what if" ideas in the kit's format — question in 4–9 words, one-line rule, one-line biggest moment — mixing moods (funny, wonder, a little sad) and powers (time, weight, speed, size of a moment), and check each against the drawable / not-drawable list.
2. Take the idea "what if everything you touch becomes light as a feather" and write a full eight-beat short-film plan (premise, rule, cast, three reused places, timed shots) that a builder could render without asking you anything.
3. Rewrite a rule that lives only in the head ("what if you could read minds") into a physical, camera-visible rule with a clear on/off, a price and a twist, using only drawable props.
4. Build a climbing ladder of four tests for the power "what if gravity grew lighter for one minute every day", each test bigger and funnier than the last, with the prop and place for each.
5. Write the twist for three different powers so that in each case the rule turns on the hero or someone else is revealed to have it — and explain in one line each why the twist is the climax, not a bigger test.
6. Draft a narrator's text for one beat in two dialects (Saudi and Egyptian) using the dialect word tables, in second person, present tense, 4–12-word sentences, one picture per sentence, numbers as words.
7. Design a cast of five (hero, mother, brother, seller, elder) with kind, colours and scale, and a place list of three reused locations with time of day, rain and seed — then say which shot each place first appears in and why the seed matters for the loop back.
8. Sketch a shot plan for a scene where a melon pyramid topples, time freezes, and the hero rebuilds it: list the events, the word each lands on, and where the 70 ms lead and the 0.6 s of picture before the clap go.
9. Write the validation checklist a planner should run before any render (rule, places, props, hero count, respect rules, hook timing, rule timing, caption and counter rules) and test it against one good plan and one plan that must be rejected.
10. Plan the sound for a two-minute film: where the clap, the rain bed, the thuds and the music sit, how the music is ducked in each freeze, and what the final checks (blank frames, bare edges, −14 LUFS, effects against words) must report before delivery.

## Honesty Note

Files read in full (20 text files, 293,851 bytes of text in total):

- LICENSE.md — 1,505 B
- SKILL.md — 20,105 B
- START-HERE.md — 2,867 B
- reference/kit.md — 13,381 B
- reference/story.md — 9,972 B
- reference/plan-example.json — 20,099 B
- reference/plan-example-light.json — 24,701 B
- kit/core.js — 8,161 B
- kit/film.js — 44,258 B
- kit/index.html — 3,957 B
- kit/people.js — 33,862 B
- kit/places.js — 33,026 B
- kit/props.js — 15,270 B
- scripts/build.mjs — 59,558 B
- scripts/install.mjs — 4,116 B
- scripts/listen.mjs — 4,705 B
- scripts/voice.mjs — 19,162 B
- fonts/OFL-BalooBhaijaan2.txt — 4,380 B
- fonts/OFL-Kufam.txt — 4,383 B
- fonts/OFL-Lalezar.txt — 4,383 B

The three OFL texts are the standard SIL Open Font License 1.1 body, identical to each other except for the copyright line (Baloo 2 Project Authors 2019; Kufam Project Authors 2019; Lalezar Project Authors 2015).

NOT read (binary font files — recorded by name and size only, never opened as text):

- fonts/BalooBhaijaan2.ttf — 285,508 B
- fonts/Kufam.ttf — 428,544 B
- fonts/Lalezar-Regular.ttf — 290,016 B

Nothing else was unread. All rules, knowledge and exercises are in my own words; no source text or code was copied verbatim. The demo is original code written for this lesson. Voice scripts were studied only — dua reels always use the reference's own audio. Fonts are OFL, for local use only, never committed to the public repo. Nothing was pushed to GitHub.
