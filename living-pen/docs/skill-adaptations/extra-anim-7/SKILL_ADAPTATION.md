# SKILL_ADAPTATION.md — hyperframes-animation-studio (extra-anim-7)

- **Source skill:** `hyperframes-animation-studio`
- **Source repo:** `kosif199022-jpg/100-superskills`, path `skills/hyperframes-animation-studio/SKILL.md`
- **Source skill metadata:** superskill 110, title_ar «استوديو الأنيميشن الاحترافي (HyperFrames + KOSIF Motion)», version 1.2.0
- **Source commit (ref):** `af7a5dc3778c0e68ef935349a5c1650d15688277`
- **Verbatim source:** `SOURCE_SKILL.md` in this directory
- **Status:** ADAPTED (spec) — see "Implemented vs spec-only" below
- **BLOCKED:** No. No HTTP 429 encountered. 3 GitHub calls used (root listing, `skills/` listing, SKILL.md fetch).

## How the 7th skill was selected

Animation/motion/video-related skill directories under `skills/`, sorted
alphabetically, with the six excluded skills removed
(`kinetic-typography-arabic`, `character-animation-2d`,
`claude-animation-studio`, `trend-animation-styles`, `cinema-director-7layers`,
`storyboard-shotlist`):

1. `ad-creative-30s`
2. `audio-reactive-captions-studio`
3. `cinematic-3d-scene`
4. `data-in-motion`
5. `davinci-resolve-pipeline`
6. `explainer-edu-animation`
7. **`hyperframes-animation-studio`** ← selected
8. `kosif-montage-motion`
9. `motion-director-pro`
10. `pro-video-editor-ffmpeg`
11. `reels-shorts-factory`
12. `ui-motion-microinteractions`
13. `video-editing-captions`
14. `video-prompt-director`

Note on method: the repo root contains no skill directories directly; the
skills live under `skills/`, so the root listing was followed by one listing
of `skills/` (2 calls total for discovery, within the 4-call budget).
Selection is semantic (animation/motion/video-related by what the skill
does), not keyword-only — e.g. `davinci-resolve-pipeline` and
`ad-creative-30s` count although their names contain neither "animation",
"motion", nor "video".

## What the skill teaches

HyperFrames Animation Studio is a professional, cinematic, fixed-duration
animation pipeline driven by a single request. In Arabic: «أنيميشن احترافي
سينمائي بمدة محددة من طلب واحد». Its core ideas:

- **One HTML composition** (HyperFrames format:
  `data-composition-id` / `width` / `height` / `duration`, GSAP timelines
  in `window.__timelines` measured in seconds), rendered deterministically
  frame-by-frame to MP4 with HyperFrames (Puppeteer + FFmpeg) or the
  KOSIF Studio renderer (Playwright/Edge).
- **Two render paths:** flat (SVG/GSAP) or realistic 3D (Three.js on the
  device GPU, bundled with esbuild via `motion.py bundle`).
- **KOSIF Motion kit:** Arabic text with word masks, a pen that draws
  paths, seeded-random rain/vapour/sparkle, a single camera moving as one
  block, flash, film grain and vignette; only four easings
  (slam/snap/drive/settle); physics springs instead of ready-made curves
  for spatial motion.
- **Deterministic sound:** ambient/score synthesised with numpy
  (`ambience.py`, `score.py`), mixed to −14 LUFS with peak ≤ −1 dB;
  offline voiceover (`voice.py`, Windows OneCore voices, e.g. Naayf).
- **Quality gates:** the "eight-second gate" (key frames inspected by eye),
  HyperFrames check (lint + headless run + contrast, zero errors),
  motion-energy measurement (`motion.py measure`), the critique loop
  (8 criteria, ≥3 rounds, ending with «ما كنت سأغيّره بعد»), and the
  delivery gate (`motion.py inspect`: yuv420p/H.264, no true black frames,
  no unintended freeze, LUFS within ±1.5).
- **v3 motion system:** measured numbers from top-tier films
  (`references/craft-numbers.md`), beat grid shared by picture and sound,
  real motion blur per page, lint/sheet/speed/study checks, realistic
  water/caustics/living objects.
- **v3.1–v3.4:** audio drives the world (per-frame music channels,
  tape clock that freezes the scene on tape stop, spectrum ground,
  analysis-keyed glitch, mocap from video to particles); beat-synced
  montage of any footage with pulse zoom, grading and Arabic karaoke
  captions; deterministic Veo shot vocabulary (low angle, tracking,
  crane, orbit, dolly-zoom, handheld, 360° plate), Rembrandt/clamshell/
  edge lighting, three-channel aerial perspective, night vision and colour
  masks; long exposure stacking light trails; one unified CLI
  (`kmotion.py`) with Arabic menu, full auto reel, transcription and
  burned-caption removal (`decaption`).
- **Hard rules:** no unseeded randomness, no device clock (same time ⇒
  same frame), Arabic text in connected words (word masks, not letters),
  contrast ≥ 3:1, no CDN assets at render time (GSAP/kit copied locally
  into `assets/`), `dir=rtl` only on text elements (never on `<html>` —
  it produces silent black video), no linear easing on spatial motion,
  no cross-fades between scenes.

Trigger phrases include «اعمل أنيميشن», «أنيميشن احترافي», «فيديو موشن»,
"make an animation", "professional animation", "motion graphics video",
"hyperframes", "html to video", "render mp4 from html".

## How living-pen (القلم الحي) adopts it

Living Pen is a deterministic drawing/animation engine (qalam strokes,
painting passes, motion plans, book schools). This skill is adopted as
living-pen's **composition → deterministic render → quality-gate** layer:

- **Composition contract:** a living-pen scene is expressed as one HTML
  composition in HyperFrames format (`data-composition-id/width/height/
  duration` + `window.__timelines` in seconds), exactly as the skill
  specifies, so any HyperFrames-compatible renderer can turn it into MP4
  frame-by-frame.
- **Motion vocabulary:** living-pen motion plans reuse the skill's rules —
  physics springs (not canned easings) for spatial motion, the four
  easings (slam/snap/drive/settle), one shared beat grid for picture and
  sound, a single camera moving as one block, and the "always something
  moving" energy floor (visible change every ~0.7 s, one intended hold
  ≤ 1.6 s, biggest energy peak at ~80% of duration).
- **Pen as first-class tool:** the skill's "pen draws the paths"
  (`drawPath`, with an arrowhead that lands on arrival) maps directly
  onto living-pen's qalam strokes — the pen is the brush that reveals
  paths, Arabic calligraphy and illustrations over time.
- **Arabic-first text:** word masks for Arabic text (connected words,
  never per-letter), contrast ≥ 3:1, `direction: rtl` on text elements
  only — identical to living-pen's typography rules.
- **Determinism:** seeded randomness and time-driven frames only
  (same time ⇒ same frame); no `Math.random`, `setTimeout` or
  `requestAnimationFrame` for state — the living-pen engine's core
  guarantee.
- **Quality gates:** the eight-second gate (key frames inspected by eye),
  HyperFrames check (zero errors), motion-energy measurement and the
  delivery gate (`inspect`) are adopted as living-pen's pre-delivery
  checklist; the critique loop (8 criteria, ≥3 rounds) is the review
  loop for living-pen films.
- **Sound:** numpy-synthesised ambience/score on the beat grid, −14 LUFS
  / −1 dB peak, with optional offline voiceover; music ducking under
  voice (sidechain).

## Implemented vs spec-only

This staging document is a **spec/adaptation only**. No living-pen code
was written, modified, or tested in this task, and no renderer was run.

- **Spec-only (adopted as living-pen rules, not yet implemented here):**
  everything above — the HyperFrames composition contract, the KOSIF
  Motion kit behaviours (springs, word masks, drawPath, rain/vapour/
  sparkle, single-block camera, grain/vignette), the renderers
  (HyperFrames/Puppeteer+FFmpeg, KOSIF Studio/Playwright), the scripts
  (`motion.py`, `kmotion.py`, `ambience.py`, `score.py`, `voice.py`,
  `montage.py`, `reel.py`, `transcribe.py`, `decaption.py`, `qa.py`),
  the 3D kit (Three.js, water/caustics/koi, spectrum ground, glitch
  pass), the v3.1–v3.4 features (per-frame audio channels, tape clock,
  mocap-to-particles, auto reel, decaption), and all quality gates.
- **Implemented:** nothing in this task. The fetched source SKILL.md is
  preserved verbatim as `SOURCE_SKILL.md`; this file records the
  adaptation mapping for the living-pen build.
- **Dependency note:** the skill's tooling (`scripts/`, `templates/`,
  `references/`, `examples/`) lives in the source skill's own repository
  layout, not in `100-superskills/skills/hyperframes-animation-studio/`
  as fetched here (only `SKILL.md` was fetched, per the 2-fetch limit).
  Porting the scripts is future work for the build, not part of this doc.

## Fidelity notes on the fetched source

- The fetched `SKILL.md` is reproduced verbatim in `SOURCE_SKILL.md`
  (22,475 characters), including two quirks present in the source itself:
  the first pipeline step contains a garbled character («ا��إخراج قبل
  المؤثر»), and the `scripts/ambience.py` bullet ends mid-sentence
  («a soft») before the `scripts/decaption.py` bullet.
- Source SHA reported by the fetch: `2b789a39229f7baf4c1a144aaa0cffc83680f9fd`.
