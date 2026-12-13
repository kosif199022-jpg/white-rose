# Fares Motion — Pro-Motion Skill and After Effects Panel

- **Source zip:** Fares_Motion
- **Date:** 2026-12-03
- **Licence:** No licence file was found anywhere in the zip. No licence is stated in the README or in the skill files either. Treat this as lessons only: ideas and rules restated in my own words, no source code or prose copied, and nothing from the zip redistributed.
- **What it is:** an After Effects panel (a CEP extension with an ExtendScript host) plus a motion-design skill called pro-motion, built around one creator's way of animating — overlapping camera moves, five speed graphs, word-by-word captions, and a code-generated-video pipeline that renders in the browser with WebCodecs. Three example projects are included: a seven-poster scene merge, and two versions of a community reel.
- **Where it plugs into the Living Pen:** the text-animation rules feed the Pen's typography and caption work; the reference-video analysis method feeds the way the Pen studies a reference reel before rebuilding it (dua and lyric reels included); the overlap rig feeds the Pen's motion planning; the panel itself stays After Effects-only.

## RULES

1. Never move the camera itself. Put every camera move on its own 3D null, parent the camera to a chain of those nulls, and let the camera's screen position be the sum of the nulls' offsets.
2. Give each null exactly one move, on exactly one axis, defined by two keyframes only. Mixing axes or moves in one null hides which move is responsible for what the eye sees.
3. Overlap the moves: start the next null while the previous one is still in its slow tail, after it has covered roughly 83–95% of its distance. The combined camera speed must never reach zero between the first and last frames.
4. Open at full speed and close at full speed. The first move uses a sharp-at-the-start graph from frame zero, and the last move uses a sharp-at-the-end graph whose final key sits on the very last frame of the comp.
5. Use a mid-sharp graph for the handovers between sections: both influences in the low-to-mid seventies to low eighties, so the start and end are soft and the whole move is one quick whip in the middle.
6. Start each section's elements at the peak-speed frame of the camera move that enters that section, so the camera and the elements settle together instead of one waiting for the other.
7. Animate section elements directly on their layers, not through extra nulls: rise upward while rotating back to zero, with a hard sharp-start graph, over roughly 30–58 frames.
8. Build a scene merge by placing every scene side by side in one shared 3D world, pinning each scene's background to a fixed plane in that world, and travelling between scenes with the camera only — never by morphing one element into another, and never with a wipe or a reveal.
9. There are five speed graphs, and they all cover the same distance in the same time; they differ only in where the peak speed sits. Choose by feel, not by habit.
10. A graph is set by two numbers, the out-influence of the first key and the in-influence of the last key. The key next to the peak gets the small influence and the other key gets the large one, which makes the long tail; the closer the small number gets to zero, the higher and sharper the peak.
11. Sharp-at-the-start (hard) launches at maximum speed from the first frame — about ten times the average speed — then slides and slows for the rest of the move. Use it for openings, entrances, and elements popping in.
12. Sharp-at-the-start (medium) launches fast without a shock, peaking at roughly a fifth of the way through at about four times the average speed, then eases for a long tail.
13. Sharp-at-the-end (hard) creeps for most of its duration and then slams into place in the final frames, peaking at about twelve times the average speed. Use it for a button that grows to fill the screen or a move that must land on a cut.
14. Sharp-in-the-middle peaks in the centre at about three to four times the average speed, with very soft starts and ends. Use it for section-to-section camera handovers and for a circular transition between a talking-head frame and an avatar.
15. Sharp-at-the-end (ordinary) starts gently, accelerates, and arrives strongly, peaking at about three quarters of the way through at about four times the average speed, then settles quickly in the last quarter.
16. Convert a graph to code with the mapping cubic-bezier(out, 0, 1 − in, 1), and in a canvas renderer implement the same ease by inverting that curve numerically. Never substitute a generic ease-in-out: it puts the peak in the wrong place and destroys the style.
17. Do not read an influence from the length of the yellow handle in the speed graph. The handle looks like roughly half the true influence, so always read the number from the keyframe-velocity dialog.
18. A caption word enters as a cut, never as a fade: it slides about 127 px with a blur falling from about 37.5 to zero over about 20 frames, on a hard sharp-start graph, and its in-point sits on its first keyframe.
19. Keep the slide and the blur on an effect (Transform followed by Gaussian Blur), not on the layer's own position, so that position and scale stay free for layout. Note that a slide measured in layer space grows with the layer's scale.
20. Give every word its own text layer, put the caption at chest height — about 55–60% down the frame — and when a section ends, cut all its words out together instead of removing them one by one.
21. Build the caption as a visual pyramid: small plain words in a regular weight, one word stretched with kashida for emphasis, and one keyword large, bold, and glowing in bright green. English keywords that matter go in an elegant serif face.
22. A keyword may be revealed letter by letter with a typing animator over about 10 frames while it slides in, or revealed in stepped chunks through masked copies of the same layer (a first fragment, then a longer fragment, then the whole word).
23. Stretch a word with kashida to stress it, and draw a green line under it as it lengthens. The stretch itself is the emphasis; do not also enlarge the word or change its colour.
24. Pace a talking-head video by alternating the speaker with a full 3D graphic scene every 6–10 seconds, each graphic scene lasting 3–5 seconds and making up roughly 40–50% of the video. Keep the average shot around 2.6–3.2 seconds, put the written hook on screen in the first second, and end with a short spoken and written call to action.
25. Keep the talking-head room dark and the graphic scenes light — cream or near-white — so the contrast between the two is itself part of the look. Never run the graphics on a dark background for the whole video.
26. Keep transitions fast, 6–10 frames with strong motion blur, and prefer a transition in which an element of one scene becomes an element of the next: a frame shrinking to an avatar circle, a frame shrinking to a phone, or a card growing to fill the screen. Slow fades are out of style here.
27. To learn a graph from a reference video, first pull a frame every half second and lay them out as a contact sheet to see the whole video at once; then extract every frame of the move you want to measure, dropping exact duplicates.
28. Track the moving element by scanning one row of pixels through its centre in every frame and recording where the bright span starts and ends; normalise the distance by the element's farthest positions, then try every out/in influence pair in half-percent steps and keep the pair whose ease curve best matches the measured motion.
29. Check a fitted graph by its peak speed: the ratio of peak speed to average speed must match the graph's stated ratio, and if the peak is shorter than one frame, take the influence from the peak-speed value instead of from the tracking, because tracking cannot catch it.
30. Generate video by code when the host app is not required: copy the overlap-rig template into a project folder, set the size, frame rate, duration and output name, define the sections and the nulls, serve the folder locally, preview chosen frames as a contact sheet, and only then render to H.264.
31. Render motion blur by drawing each frame several times — five subframes spread across a 180-degree shutter — and averaging them, and keep any array index that depends on the frame number wrapped to a positive modulo, because the first frame's subframes sit before frame zero.
32. In code, project a 3D layer with scale equal to zoom divided by the depth between the layer and the camera, and scale shadows and glows by that same projected scale yourself, because the renderer does not do it for you.
33. Keep important text inside the reel safe area — roughly between y=250 and y=1600 in a 1080×1920 frame — shrink long lines until they fit a maximum width of about 940 px, and set the canvas text direction to right-to-left for Arabic and load the font before drawing.
34. For a card-flip-to-chat scene, hide the back face of the card behind it in depth with a 180-degree orientation, flip the card itself 180 degrees, grow the back plate into the chat interface, and start the plate, the matte, the icon and the camera together when the flip is about 95% done — the same overlap rule as the camera rig.
35. In a flip scene, drive the timing from the spoken script: type the request, press send, pop the user's bubble a few frames later, and pop the reply a few frames after that. A pop's out-speed is roughly eighty times its average speed and its in-speed a small fraction of it, which is what makes it feel like a pop rather than a slide.
36. Judge motion from a contact sheet, never from a single still frame. Render the frames before, during and after every entrance and every transition, and look for stops, empty frames, and elements colliding; only call the motion done after the sheet is clean.

## KNOWLEDGE

- **The overlap rig as a portable idea.** The camera never moves; a chain of one-axis, two-key nulls moves instead, each starting while the previous one is in its slow tail. In code this is a sum: camera position equals a base position plus each null's distance times its eased progress, clamped to zero outside its frame range. The 3D projection is scale equals zoom divided by depth. That much is host-free and the Pen can reuse it in any renderer, including its own canvas and montage work.
- **Five graphs as a vocabulary.** The five graphs are one family, not five unrelated easings: same distance, same time, peak in a different place. Their influences and peak-speed ratios (about 4×, 3.7×, 10×, 4×, 12× the average) are the numbers that make the style recognisable. The conversion to cubic-bezier and the warning about the misleading speed-graph handle are part of the knowledge, not decoration.
- **Captions as a system.** Word-by-word entry with slide plus blur, no fades, chest-height placement, a three-level visual pyramid, kashida stretch with a drawn underline, and stepped masked reveals or typing reveals for keywords. This is the Pen's caption model for dua and lyric reels, with the caveat that the Pen's own rule — beautiful Arabic typography first, no motion graphics — still governs what it actually ships.
- **Reference analysis as a method.** Contact sheet first, then frame-by-frame pixel tracking, then a brute-force fit of out/in influences in half-percent steps, then a peak-speed check. The method is general: it turns any reference video into numbers the Pen can rebuild from, and it is the same discipline the Pen should use when a user sends a reference reel.
- **Code-generated video as a pipeline.** Template plus local server plus contact-sheet review plus WebCodecs H.264 render, with practical rules attached: five subframes for motion blur, positive-modulo frame indices, depth-of-field by blur, safe area, font loading before drawing, and a keyframe every second at a suitable bitrate.
- **The card flip as a construction pattern.** Back face hidden in depth, plate grown into an interface, mattes clipping each layer group, camera pulling back while typing starts, and a strict send → bubble → reply beat. The pattern generalises to any card-to-interface scene.
- **What is portable versus what is After Effects-only.** Portable: the rig, the graphs, the caption system, the analysis method, the code pipeline, the scene-merge layout, the flip construction. After Effects-only: the CEP panel, the ExtendScript host (JSON shim, keyframe-velocity helpers, comp reading, audio-only render, frame snapshots), the panel's local MCP server and its six tools, the Whisper caption listener, and the installers that place the panel and switch on unsigned-panel loading. The panel's safety habits are worth keeping as ideas — one working folder, skills copied rather than edited in place, old versions backed up instead of deleted, and the user's own skills and memory never written to — but they are implemented with host-specific machinery.
- **Where the source disagrees with itself.** The style notes observe morphs, circle wipes, defocus and slide-up transitions in the creator's own videos, while the fixed rules forbid morphs and wipes outright when merging scenes. The rule wins for merges: the observed transitions describe the older videos, the ban describes what the creator now wants. The lesson keeps both, labelled, so the Pen does not mistake an observation for a permission.
- **Honest limits in the source.** Several measurements are flagged as needing the creator's confirmation (element motion inside sections, exact peak influences near 0.5–1.5%), and the reference videos themselves were not in the zip — only the measurements taken from them. The Pen should treat those numbers as measured, not as gospel.

## CODE

Demo: `fares_motion_demo.py` (original code, written for this lesson). It plans a caption line word by word under one easing preset, finds each move's peak frame, and validates the plan and a four-null overlap rig against the timing rules.

Real output from running `python3 fares_motion_demo.py` (exit 0):

```
Fares Motion demo — caption planner
line: تعلم التحريك خطوة بخطوة | preset: sharp_start_hard | fps: 30 | comp: 112 frames
entrance: 20 frames, slide 127px, blur 37.5 -> 0
  f  0-f20  peak f0   mid-blur 4.1   word: تعلم
  f 12-f32  peak f12  mid-blur 4.1   word: التحريك
  f 24-f44  peak f24  mid-blur 4.1   word: خطوة
  f 36-f56  peak f36  mid-blur 4.1   word: بخطوة
caption validation: PASS
overlap-rig validation (reference 4-null rig):
  overlap OK: Null 3 starts at 89.0% of Null 1
  overlap OK: Null 4 starts at 95.0% of Null 3
overlap validation: ['Null 8 starts when Null 4 is only 79.5% done']
peak of a sharp-start-hard move f0-40: f0
peak of a sharp-mid move f20-73: f45
peak of a sharp-end-hard move f89-119: f119
```

Note on that output: the first two handovers match the stated 83–95% overlap rule, but the last handover measures 79.5% under a pure cubic-bezier model, against the 83% stated in the source. The demo reports this honestly instead of forcing a pass — the gap is small and may come from the source's measurement being taken from the real After Effects graph rather than from the idealised curve, but the Pen should not claim the rule is met where its own model says it is not.

## EXERCISES

1. Take a four-word Arabic caption line, plan it under the sharp-start-hard preset with a 12-frame stagger, and check by hand that every entrance ends inside a 112-frame comp.
2. Recompute the overlap check for the four-null rig with the sharp-mid nulls replaced by sharp-start-soft, and say which handovers still satisfy the 83–95% rule and which do not.
3. Given a move of 960 px in 2 seconds, work out the average speed, then the peak speed for each of the five graphs from their stated ratios, and name which graph you would pick for a section entrance and why.
4. Write a caption plan for a two-level hook (one small line, one glowing keyword) and mark where the keyword's typing reveal starts relative to its slide.
5. Design a 15-second, seven-scene merge on paper: place the scenes on X, Y and Z in one world, assign one null per handover, and state each null's axis, frames and graph.
6. Analyse a reference clip you can watch: pull a frame every half second, lay them out as a contact sheet, and estimate the shot length, the graphic-scene share, and the transition length in frames.
7. Convert the five graphs to cubic-bezier form, then implement the ease in your own code and verify that the sharp-start-hard curve is already past 90% of its distance halfway through its time.
8. Plan a card-flip-to-chat scene in beats: list the flip, the plate growth, the camera pull-back, the typing, the send press, the bubble pop and the reply pop, with a frame number for each.
9. Take one of the source's project pages and list, without copying its code, every place where a shadow or glow would need to be scaled by the projected scale, and explain what would look wrong if it were not.
10. Review a caption you have made before against rules 18–23 and rewrite its entrance, placement and keyword treatment to match, noting every change and why.

## Honesty Note

Files read in full (23 text files; sizes in bytes as found on disk):

- Install - Mac.command — 4138
- Install - Windows.bat — 128
- README.txt — 1883
- files/install-windows.ps1 — 4796
- files/panel/CSXS/manifest.xml — 1557
- files/panel/host/host.jsx — 20057
- files/panel/index.html — 19865
- files/panel/lib/skillpack.js — 7741
- files/panel/main.js — 87255
- files/projects/Design Scenes Merge/index.html — 39910
- files/projects/Fares Toson Community Reel/index.html — 17284
- files/projects/Fares Toson Community Reel/scripts/server.ps1 — 1706
- files/projects/Fares Toson Community Reel v2/index.html — 27039
- files/skills/pro-motion/SKILL.md — 20284
- files/skills/pro-motion/reference/after-effects.md — 6600
- files/skills/pro-motion/reference/analyze-reference-video.md — 2115
- files/skills/pro-motion/reference/card-flip-to-chat.md — 12338
- files/skills/pro-motion/reference/fares-video-style.md — 7993
- files/skills/pro-motion/reference/generate-video.md — 6061
- files/skills/pro-motion/reference/text-animations.md — 6640
- files/skills/pro-motion/scripts/serve.py — 1450
- files/skills/pro-motion/scripts/server.ps1 — 2204
- files/skills/pro-motion/templates/overlap-rig.html — 9329

Not read: the two image files, both named `footage/fares.jpg` (52,977 bytes each, one under `files/projects/Fares Toson Community Reel/footage/` and one under `files/projects/Fares Toson Community Reel v2/footage/`) — recorded only by name and size, as instructed, because they are images, not text. No licence file exists in the zip; that was checked by searching for licence-named files and by reading the README and skill files, none of which states a licence. No source code or prose was copied into this lesson or the demo; all rules are restated in my own words and the demo is original code.
