# SKILL_ADAPTATION.md — pro-video-editor-ffmpeg

- **Source repo:** `kosif199022-jpg/100-superskills`
- **Source path:** `skills/pro-video-editor-ffmpeg/SKILL.md`
- **Source commit (ref):** `af7a5dc3778c0e68ef935349a5c1650d15688277`
- **Skill name:** `pro-video-editor-ffmpeg`
- **Arabic title:** المونتير المحترف بالكود (ffmpeg) — Pro Code-Driven Video Editor
- **Version:** 1.2.0 (superskill 101 in the source)
- **Target project:** living-pen (القلم الحي), repo `kosif199022-jpg/living-pen`
- **Status:** FOUND — adapted as specification below. No GitHub calls were rate-limited (no HTTP 429).

## How this skill was selected

The repo root contains a `skills/` directory (no skill folders at the root), so the
`skills/` listing was fetched as well. Animation/motion/video-related skill directories
were identified by name keyword (`animation`, `motion`, `video`, `cinema`/`cinematic`,
`reels`, `montage`, `davinci`), then the six excluded skills were removed
(`kinetic-typography-arabic`, `character-animation-2d`, `claude-animation-studio`,
`trend-animation-styles`, `cinema-director-7layers`, `storyboard-shotlist`).
The remaining list, sorted alphabetically:

1. `cinematic-3d-scene`
2. `data-in-motion`
3. `davinci-resolve-pipeline`
4. `explainer-edu-animation`
5. `hyperframes-animation-studio`
6. `kosif-montage-motion`
7. `motion-director-pro`
8. **`pro-video-editor-ffmpeg`** ← selected (8th)
9. `reels-shorts-factory`
10. `ui-motion-microinteractions`
11. `video-editing-captions`
12. `video-prompt-director`

GitHub calls used: 3 of 4 allowed (repo root, `skills/` listing, `SKILL.md` fetch).
No second file inside the skill directory was fetched.

## What the skill teaches

A complete professional video edit with no editing program — a JSON edit-decision
list (EDL) that becomes the final film through ffmpeg:

- **Probe first:** `scripts/probe.py` reads every source (codec, resolution, constant vs
  variable frame rate, audio, keyframe positions) with ffprobe.
- **Cut plan:** cut points from silence (`scripts/silence_cut.py`), from the beat
  (`scripts/beat_cuts.py`, audio energy/onsets/approximate BPM), or from a script —
  written into `edl.json` in seconds.
- **Cut decision:** stream copy (`-c copy`) on keyframes for fast lossless cuts, or
  re-encode for frame accuracy and transitions.
- **Assembly:** `scripts/edl_render.py` builds one ffmpeg `filter_complex` (trim, setpts,
  xfade, acrossfade, J/L cuts, speed, LUT, captions) and runs it.
- **Audio:** two-pass loudnorm to −14 LUFS, music under speech at −18 dB, peak ≤ −1 dBTP.
- **Export:** H.264 yuv420p +faststart for web, HEVC when needed, 16:9 / 9:16 / 1:1
  versions with smart crop.
- **Verification:** ffprobe on the output (duration within ±1 frame, streams, constant
  frame rate), a verification board, and black-frame checks.
- **Quality gates (no delivery before passing):** no `-c copy` cut outside a keyframe;
  output duration matches the EDL within one frame; audio level measured by tool, not
  estimated, peak ≤ −1 dBTP; constant frame rate in the output (VFR sources converted
  with `fps=`); every transition meaningful, at most two transition types.
- **Outputs:** `edl.json`, `final.mp4` (+ aspect-ratio copies), `probe.json` /
  `loudness.json`, `contact-sheet.png`.
- **Scripts/templates:** `scripts/beat_cuts.py`, `scripts/edl_render.py`,
  `scripts/probe.py`, `scripts/silence_cut.py`, `templates/edl.example.json`,
  reference `references/ffmpeg-recipes.md` (Python 3.10+, standard library unless stated).
- **Composed from KOSIF Atlas skills** (MIT, excerpts in `references/sources.md`,
  read-only reference): ffmpeg / losslesscut (235-mas-video-lab),
  low-latency-live-streaming + streaming-architecture-and-protocol-selection
  (2387-streaming-media-engineering), joined-audio-transcript-drift
  (3323-joined-audio-transcript-drift), demo-video (166-demo-video),
  video-pipeline-and-edge-deployment (2259-computer-vision-engineering).
- **General rules:** think first (task, audience, success criterion, untrusted inputs);
  every number computed by code, every claim evidenced, every "done" has a checkable
  output; external actions (publish, send, pay, delete) stop at the user; Arabic in
  means Arabic out unless otherwise requested.

## How living-pen (القلم الحي) adopts it

Living-pen draws and animates with the qalam engine and assembles lyric videos and
reels. This skill supplies the **final assembly / finishing stage** of that pipeline —
the deterministic, code-driven editor that turns drawn/animated segments into a
deliverable video:

1. **EDL as the contract between drawing and editing.** Living-pen's animation plan
   (segment order, timings, lyric lines) is expressed as an `edl.json` edit-decision
   list — the same JSON shape this skill defines — so the render step is a pure
   function of the plan, reproducible and reviewable before any ffmpeg run.
2. **Beat-cut lyric videos.** `beat_cuts.py`-style audio-energy/onset analysis gives
   cut points on the beat of the song, so lyric-segment changes land on the music
   instead of on arbitrary timestamps.
3. **Silence trimming.** `silence_cut.py`-style silence detection trims dead air from
   voiceover/recitation sources before assembly, with a margin, recorded in the EDL.
4. **Keyframe-aware smart cuts.** Stream-copy cuts only on keyframes; anything needing
   frame accuracy or a transition goes through re-encode — this keeps living-pen
   renders fast without frozen frames.
5. **Transitions with meaning, at most two types.** Hard cut for a change, fade for
   continuity (xfade/acrossfade, J/L audio cuts) — matching living-pen's rule of no
   gratuitous motion-graphics effects; the typography stays the focus.
6. **Vertical-first export.** 9:16 (1080×1920) as the primary living-pen output, plus
   16:9 / 1:1 smart-crop copies from the same EDL.
7. **Audio finishing.** Two-pass loudnorm to −14 LUFS with peak ≤ −1 dBTP, so reels
   are loudness-consistent across platforms.
8. **Verification before delivery.** ffprobe checks (duration within ±1 frame of the
   EDL, CFR, streams) plus black-frame checks and a contact sheet — no video is
   delivered unviewed/unverified.
9. **Arabic-first.** Arabic input means Arabic output (lyrics, captions burned in
   with the same refined typography rules living-pen already uses).

## Implemented vs spec-only

This task was a **skill-docs staging task only** — it fetched and adapted the source
skill; it did not inspect the living-pen codebase or implement code. Status:

- **Implemented (in this staging task):** this adaptation document and the verbatim
  source copy (`SOURCE_SKILL.md`). Nothing else.
- **Spec-only (to be implemented in living-pen):** the ffmpeg EDL pipeline itself —
  `probe.py`, `silence_cut.py`, `beat_cuts.py`, `edl_render.py`, the `edl.json`
  schema/contract, `templates/edl.example.json`, loudnorm audio finishing, multi-aspect
  export, and the ffprobe verification step. None of these were written, tested, or
  verified against the living-pen repo in this task; the living-pen build must
  implement them (or adapt equivalents) and pass the skill's quality gates before
  claiming the skill as implemented.
- **Dependency note:** the pipeline needs `ffmpeg`/`ffprobe` and Python 3.10+
  available in the living-pen runtime; that availability was not checked here.

## Files in this staging directory

- `SKILL_ADAPTATION.md` — this file.
- `SOURCE_SKILL.md` — the fetched `SKILL.md` verbatim.
