# Montage / Editing / Animation Patterns — deep read

Date: 2026-12-02. Worker: motion/montage + thinking deep-read (Living Pen project,
repo `kosif199022-jpg/living-pen`).
Method: local stage files first (`stage/<repo>/extractor/REPORT.md`, `docs/USAGE.md`,
`deep-dive-*/DEEP_DIVE.md`, `review/REVIEW.md`, `cross-review/REVIEW.md`,
`porter-*/MANIFEST.md`, plus the full staged READMEs for kosif-studio, kosif-tool and
fastify-motion-bro), then live GitHub re-checks on 2026-12-02 (no HTTP 429 encountered
this round; see `../RECHECKS.md`). Everything is paraphrased in my own words; no large
verbatim copies. Paths are given as `repo:path`.

Evidence honesty: only two repos in this set were ever read at code level before today —
fastify-motion-bro (its `web/motion.js`, `scripts/render.py`, `scripts/qa.py` read in full
this round) and kosif-render-lab (its workflow file and `scripts/shard.py` read in full
this round, plus a full `scripts/` listing). Everything else below rests on README-level
descriptions plus verified directory listings, and is marked as such. Nothing here was
adopted as code into living-pen; these are patterns to re-implement.

Engine context (local, `docs/PORT_REPORT.md`, `docs/ARCHITECTURE.md`): living-pen Stage 1
is already a deterministic offline JSON-in → PNG/MP4-out drawing engine (Catmull-Rom
centreline, nib law, minimum-jerk smoothing, SHA-256 determinism in `engine/living_pen/
strokes.py` + `render.py`; five-pass brush painting in `form_painter.py`; Magic Ink
seven-clip JSON motion plans with two-bone IK and damped springs in `magic_ink.py`;
scene → MP4 via ffmpeg in `scene.py` / `unified_scene.py`). Writes are gated
(`--approve-write`, exit 3 without it, exit 1 on overwrite). The patterns below plug
into that engine; they do not replace it.

---

## 1. Parallel frame-range rendering + lossless join + gating
Source: `kosif-render-lab` — README.md (199 bytes), root listing, `.github/workflows/
kosif-render.yml` (3,407 bytes, read in full this round), `scripts/shard.py`
(4,538 bytes, read in full this round), `scripts/` listing (45 files + 3 subdirs,
read this round).

### What it is
One composition is split into N frame ranges; each range is rendered on its own
machine (a GitHub Actions runner in the verified workflow, default 6 shards), and a
final job joins the segments, adds sound, bakes a poster frame and runs a quality
gate before the film is accepted.

### How it works (verified in the workflow + shard script)
- **Plan job:** builds a matrix of shard indices 0..N−1 from the `shards` input
  (default 6; also `blur` default 4, `project` default `night_boat`, optional
  `poster_t`). The shard script's plan step divides the total frame count into
  near-equal contiguous ranges by rounding `n*i/of` boundaries.
- **Shard job:** one runner per shard, `fail-fast: true`. Each runner installs
  ffmpeg, Python 3.12, Playwright + Chromium, NumPy, Pillow and fonttools, then
  renders only its own frame range (`i0..i1`) to its own MP4 segment, using PNG
  capture and libx264 slow preset at CRF 16, with motion-blur sub-frames
  (default 4, shutter 0.5, averaged). Each shard writes a small timing JSON
  (shard number, setup seconds, render seconds, CPU cores). Segments are uploaded
  as artifacts with 3-day retention.
- **Join job:** downloads all segments, concatenates them (the join step is a
  lossless concat — no re-encode of the picture), muxes the audio track from the
  project page, then handles the poster: if the poster moment was already drawn
  as frame 0 it is just extracted as a still; otherwise a moment is picked and
  baked into the film. Finally a QA inspection runs over the finished file
  (ok flag, issues list, loudness in LUFS, true peak, size, fps, seconds) and
  the result is written as a join report; the film, poster, join report and shard
  timings are uploaded with 7-day retention. A step summary table lists every
  shard's setup/render time and the slowest shard.

### What living-pen should take
- The **three-job shape** (plan → parallel shards → join+sound+poster+gate) as
  the reference design for heavy renders; living-pen's own renders are
  single-machine today, so this is a scale-out pattern, not an immediate need.
- **Frame-range arithmetic**: contiguous ranges from rounded `n*i/of`
  boundaries, so ranges never overlap and never gap — copy the arithmetic,
  not the script.
- **Lossless join + late audio mux + poster bake + gate as one join step**:
  the join is where quality is decided, not in the shards. Living-pen's
  existing scene→MP4 path (`scene.py`) should gain a post-render gate of the
  same shape (file ok / issues / loudness / fps / seconds) before a render is
  accepted.
- **Per-shard timing telemetry** (setup vs render seconds, cores) surfaced in
  a summary table — cheap to add, and it is what makes a slow render
  diagnosable.
- **Do not take**: the workflow is tied to GitHub Actions runners and to the
  render-lab's own HTML-page motion engine (`scripts/motion.py`, `film.py`
  — see §2). Living-pen should not import the workflow or the engine.

### Correction to the earlier record
The stage extractor described render-lab as a "minimal, single-purpose test
bench" with "no engine code of its own" and only README + root listing as
evidence. The re-check overturns the "minimal" part: `scripts/` holds ~45
Python files (see §2) — a substantial motion/montage codebase, not just a
workflow wrapper. The workflow/gate pattern above is confirmed; the rest of
`scripts/` is now *listed* but still *unread*, so no adoption claim follows
from it yet.

## 2. The render-lab script library — what the listing shows (listed, NOT read)
Source: `kosif-render-lab:scripts/` listing, 2026-12-02 (names + sizes only;
subdirs `kit/`, `omni/`, `projects/` not yet listed).

File names that matter for living-pen, with sizes as listed: `motion.py`
(38,599 bytes — the page-motion engine that `shard.py` imports), `timeline.py`
(45,629 bytes — largest file in the tree), `qa.py` (39,708 bytes — the gate
inspector `shard.py` calls), `render.py` (38,138 bytes), `montage.py`
(25,684 bytes), `film.py` (24,271 bytes — the chunk renderer `shard.py`
calls), `kmotion.py` (21,716 bytes), `analyze.py` (25,244 bytes), `review.py`
(23,395 bytes), `direct.py` (19,526 bytes), `launch.py` (19,530 bytes),
`audio2motion.py` (16,462 bytes), `score.py` (17,615 bytes), `verse.py`
(28,474 bytes), `tools.py` (27,575 bytes), `structural_twin.py`
(14,320 bytes), `twin_dashboard.py`, `scenes.py`, `poster.py`, `mtemplates.py`,
`omniprompt.py`, `proplan.py`, `aiprompts.py`, `ambience.py`, `audiolab.py`,
`decaption.py`, `faces.py`, `fetch.py`, `ffprobe_shim.py`, `env_check.py`,
`privacy.py`, `platforms.py`, `reel.py`, `transcribe.py`, `voice.py`,
`workbench_cli.py`, `render_client.py`, `studio_import.py`, `cloud_setup.py`,
`build_package.py`, plus one test file `test_audio2motion.py`.

What living-pen should take: **nothing yet**. The names suggest a full
HTML-page motion + montage + audio + QA stack, but names are not evidence of
quality or reusability. Recommended next step (for the orchestrator, not done
here): read `motion.py`, `timeline.py`, `montage.py` and `qa.py` in that order
— those four are the ones that could change living-pen's renderer; the rest
(audio/voice/transcribe/faces/platforms) are peripheral.

## 3. Motion style atlas — a taxonomy, not a library
Source: `kosif-tool` — README.md (16,822 bytes, staged in full at
`stage/kosif-tool/porter-5/README.md`), extractor report, deep-dives 2 and 4
(root listing verified: 23 top-level directories, ref
`90099c5ec5aa64ca0774a7f0aeea96ff5abeeb98`; `STYLE_INDEX.md` 248,305 bytes and
`CAPABILITIES.md` 41,929 bytes seen in the listing but not read).

### What it is
A Claude-readable atlas of motion-graphics styles: 314 styles (289 in one
counting — the two numbers disagree in the staged material, so treat the
count as approximate), 268 PromptsMotion references, 46 KOSIF base styles,
311 original briefs, 19 playbooks, 225 credited creators. Each style is a
triple: structured metadata (`styles/<id>/STYLE.json`), an execution guide
(`SKILL.md`) and a creative brief (`BRIEF.md`). A catalog (`catalog/
styles.json`, `briefs.json`, `playbooks.json`, `categories.json`, `meta.json`)
indexes them.

### How it works (as described in the README)
- **Style triple**: metadata carries source, creator, attribution, date,
  techniques and popularity rank; the guide carries motion rules with numbers
  (durations, easings, transitions); the brief carries the idea, suggested
  scenes, technique, duration and difficulty.
- **Playbooks** (`playbooks/`): production guides per category, plus Arabic
  typography, audio sync and render-pipeline playbooks.
- **Render/verify tools** (`tools/`): a CLI (`kosif.py`), an HTML→video
  renderer (Playwright + ffmpeg, preview frames, audio muxing), a word-timing
  converter (SRT/VTT/Whisper → `words.json`), a delivery gate
  (`verify_video.py`: aspect, fps, duration, audio loudness at −14 LUFS),
  plus catalog sync/import, validation and originality-check scripts.
- **Starters** (`starters/`): a dependency-free HTML-Canvas timeline film
  (Canvas + SVG + word-synced Arabic captions, with a `seek(t)` hook for
  scrubbing to any time) and a Remotion v4 starter.
- **Skills** (`.claude/skills/`): a general "superpowers" skill (catalog of
  5,917 capabilities in 10 domains, 90+ runnable tools, a `hub.py find`
  lookup and a read-only MCP server) plus specialist skills — editorial film
  edit, talking-head reels (9:16, Python + ffmpeg, pause-cutting, B-roll,
  split screen, single EDL, word-by-word Arabic), multi-agent arena
  (same task to 16 agents with different thinking cards, then critique and a
  judge), SaaS animation, stickman studio, cartoon audio shorts.
- **Fonts**: `fonts/kosif-jumuah/` — an OFL Arabic type family.

### What living-pen should take
- **The style-triple shape** (metadata JSON + execution guide + brief) as
  living-pen's own style-table format: one row per motion style, with numeric
  motion rules, not prose. Do not vendor the 314 styles wholesale.
- **The `words.json` word-timing format** for Arabic lyric/caption timing,
  and the Arabic typography playbook — directly relevant to living-pen's
  Arabic-first lyric-video work.
- **The verify gate shape** (aspect / fps / duration / −14 LUFS) — the same
  gate recommended in §1; kosif-tool and render-lab converge on it
  independently, which strengthens it.
- **The deterministic HTML/Canvas→video render shape** (Playwright +
  ffmpeg, preview frames, audio mux) as a reference for living-pen's own
  renderer — and the `seek(t)` timeline-scrub idea for previews.
- **Do not take**: the 5,917-capability superpowers skill and its MCP
  server (far larger than living-pen needs), the Remotion starter, or the
  arena/stickman/cartoon skills (different products).

## 4. Studio drawing pipeline — painter-order replay
Source: `kosif-studio` — README.md (21,303 bytes, staged in full at
`stage/kosif-studio/porter-5/README.md`), extractor report, deep-dives 1–4
(root listing verified, ref `c9fce48e666335bf3b290697782db497cf3a9190`;
top-level dirs `code`, `examples`, `motion`, `out`, `references`, `scenes`,
`sources`, `tests`; root files include `studio.py` 82,976 bytes, `render.py`
38,138 bytes, `vectorize.py` 13,547 bytes, `exact.py`, `film.py`,
`generate.py`, `edit_pack.py`, `ai_bridge.py`, `judge.py`, `svg_import.py`,
`vector_scene.py`, `to_python.py`, `main.py`, `runner.py`, `html_render.py`).

### What it is
An Arabic-first desktop drawing program. Give it an image, AI-written code,
a description, or an edit to a picture it already drew, and it repaints the
picture in front of you pixel by pixel, in painter's order, ending
pixel-identical to the original. Exports PNG, high-res (3840×2560),
standalone Python code that regenerates the image, and an MP4 film of the
drawing process.

### How it works (as described in the README; code not read)
- **Painter order**: sky brush strokes first, then shapes growing outward
  from their centre, then figures rising from their feet, sparks last.
  The end state is verified pixel-identical ("exact-match check" with a
  pixel count in the status line).
- **Multi-source input**: hand-written KOSIF scenes (`build()`/`Step` API
  with glow, rim light, soft gradients), SVG, PIL Python, matplotlib/turtle
  code, and HTML/Three.js (headless Edge render). Every drawing command is
  recorded and consecutive strokes grouped.
- **Local colour edits**: "change gold to blue" (Arabic or English, including
  feminine forms and tanween) runs locally with no AI — the nearest colour
  layer is recoloured while folds, shadows and highlights are preserved.
  Edit-program tools: recolor (keeps shading), adjust (brightness/contrast/
  saturation/sharpness), tint, paint, write, erase, flip, draw.
- **AI bridge with offline fallback**: tries Claude Code CLI, then the
  Anthropic API, then none — with no AI, the edit package (instructions +
  picture description + request + program) is copied to the clipboard for
  pasting into any AI, and the reply is pasted back. The original image is
  never embedded in the program (a key placeholder is used instead; original
  bytes stay in `code/originals/`).
- **Film export**: the stroke-by-stroke painting is recorded as MP4.

### What living-pen should take
- **Painter order as the motion model**: living-pen already has strokes and
  scenes; kosif-studio's ordering rule (background strokes → centre-out
  shapes → feet-up figures → sparks last) is the most directly reusable
  idea in this whole set, and it maps onto living-pen's `strokes.py` /
  `story_painter.py` ordering.
- **Pixel-identical end state + a visible exact-match check**: living-pen's
  determinism (SHA-256) is the same instinct; surface the check to the user
  the way the studio does.
- **Local-first edits with an AI fallback chain**: colour edits that need no
  model, an AI bridge that degrades gracefully to clipboard copy-paste, and
  never embedding the original image in a prompt package. This is the right
  shape for living-pen's future edit features.
- **Export-as-code**: a standalone program that regenerates the image is a
  stronger deliverable than a PNG alone; living-pen's scene JSONs are
  already close to this.
- **Do not take**: the desktop GUI, the Higgsfield setup, or any code — the
  root `.py` files were listed but never read, and `code/`/`motion/`/
  `scenes/` are still unlisted (see RECHECKS.md).

### Re-check finding (this round, changes the picture)
`code/` contains **only** `originals/` — five base64 files (three large,
~510–777 KB; two tiny, ~460–556 bytes). `examples/` contains just four tiny
demo files (a PIL house, a matplotlib flower, an SVG rocket, a broken-code
example). So the studio's real implementation lives at the **root**
(`studio.py`, `render.py`, `vectorize.py`, `exact.py`, `film.py`, …), not
under `code/` as the name suggests. Any future adoption read should start
at the root files, not `code/`.

## 5. Fastify pipeline — intake → storyboard → Canvas → preview → gated export
Source: `fastify-motion-bro` — README.md (12,119 bytes, staged in full at
`stage/fastify-motion-bro/porter-2/README.md`), extractor report, and this
round's live verification: root listing (ref
`cb7fbd2502e38f0c536c2be2e119e85663ec5995`), `scripts/`, `web/`, `docs/`,
`examples/` listings, plus `web/motion.js`, `scripts/render.py` and
`scripts/qa.py` read in full.

### What it is
An Arabic-first motion-graphics studio (v0.3). One round of intake questions,
an editable storyboard/plan, code-driven animated scenes on Native Canvas,
browser preview, and H.264/MP4 export via Chromium + FFmpeg only after
explicit user approval.

### How it works (verified paths)
- **Intake → plan**: `scripts/cli.mjs` (1,522 bytes) asks the questions once
  and stores answers as JSON (`project/brief.json`); `scripts/planner.mjs`
  (2,946 bytes) produces the plan, the time-connected storyboard
  (`project/storyboard.json`) and `PLAN.md`/`STYLE.md`. Extra CLIs exist
  that the README does not foreground: `profiles-cli.mjs`,
  `viral-cli.mjs`, `viral-editorial.mjs`, `serve.mjs`, and a `scripts/
  profiles/` directory.
- **Canvas engine**: `web/motion.js` (3,256 bytes, read in full) exports a
  single `drawFrame(canvas, story, t)` — it picks the scene containing time
  `t`, computes a 0–1 progress value, and draws a time-based scene: gradient
  background, drifting particles, orbiting arcs, a pulsing centre disc,
  three animated sine waves, and Arabic text split into lines (RTL, centred,
  fading/sliding in per line) plus a progress bar. Motion is a function of
  absolute time `t`, so it is frame-rate independent. `web/player.js`
  (2,385 bytes) provides Play/Pause, timeline scrubbing and scene jumping;
  `web/editorial.js` (9,888 bytes) is the larger, unreviewed companion.
- **Preview**: local server on port 4173 (`npm run preview`).
- **Export**: `scripts/render.py` (4,867 bytes, read in full) requires
  exactly one of `--smoke` / `--approved`; validates height (even, 144–3840),
  fps (1–60), aspect (9:16 / 16:9 / 1:1) and duration (0.1–600 s); refuses
  a final Viral Editorial render unless approval is recorded in the
  storyboard JSON; then drives headless Chromium via Playwright, captures
  PNG frames through a pipe into ffmpeg (libx264, yuv420p, veryfast, CRF 19,
  faststart), optionally muxing user-provided audio as AAC 192k.
- **QA**: `scripts/qa.py` (1,328 bytes, read in full) runs ffprobe, checks
  the file is h264 with even dimensions and positive duration, and writes
  `output/qa_report.json` — explicitly marking manual visual review as
  NOT_DONE and audio word alignment as NOT_VERIFIED.
- **Governance docs**: `docs/` holds `PRODUCTION-GATES.md`,
  `SOURCE_AUDIT.md` (present / available / deferred), `ENGINE_ROUTER.md`,
  `PROFILE_CATALOG.md`, `VIRAL-EDITORIAL-DNA.md`, `REVIEW_CHECKLIST.md`,
  `WORKFLOW.md`, `QUESTIONS.md`, `ROADMAP.md`, `CANVAS-STUDIO.md`.
  The README is explicit that external engines (Remotion / HyperFrames /
  KOSIF) and word-level voice alignment are documented recommendations, not
  working integrations in this version.
- **Profiles**: 7 production-profile prompt systems (stickman,
  character-romance, fitness, car-exploded, vox-history, food-flow,
  kinetic-flow) plus a Viral Editorial 3D mode (5 scenes × 6 s, 9:16,
  kinetic typography, halftone, 2.5D). These generate prompts/JSON, not media.

### What living-pen should take
- **The pipeline shape, not the engine**: intake-once → `brief.json` →
  editable storyboard → preview → approval-gated export → QA report. This
  is the cleanest end-to-end production discipline in the set, and it fits
  living-pen's existing `--approve-write` gate.
- **The render/QA contract**: exactly-one-of smoke/approved, validated
  dimensions/fps/duration, ffmpeg pipe from PNG frames, and a QA report
  that honestly records what was *not* checked (visual review, word
  alignment). Living-pen's scene→MP4 path should adopt the same honesty.
- **Frame-rate-independent motion**: motion as a pure function of time `t`
  (as in `drawFrame`), so the same scene renders identically at any fps.
- **Do not take**: the Canvas engine itself as an "adopt" — it is a 3 KB
  generic demo scene (particles/orbits/waves), not a production motion
  engine. The earlier ADOPT verdict for this repo was overstated: the
  *pipeline* is adoptable, the *engine file* is a starter template. The
  profile systems are planning templates only.

## 6. kosif-one toolset map (README-level only)
Source: `kosif-one` — README.md (4,119 bytes) + `VENDOR.md` (1,048 bytes);
root listing verified by deep-dive-4 this build (ref
`2529473ff7770ca33eebc4010dff605d7e4619d4`): only 3 top-level directories —
`projects/`, `tools/`, `vendor/` — plus `.gitignore`, `README.md`, `VENDOR.md`.
No code was ever read from this repo.

As described in its README, the repo aggregates: `tools/kosif-omni`
(unified library: skills, MCP server, council, corpus), `tools/kosif-one`
(unified interface: request planning and routing to the right skill),
`tools/kosif-montage-motion` (montage and motion graphics — audio,
subtitles, colouring, reels), `tools/kosif-mimic` (video mimicry: rebuild a
reference video with new shots), `tools/kosif-social` (social content),
`tools/kosif-studio` (pixel drawing studio + KOSIF Motion),
`tools/kosif-web` (web interface), `tools/kosif-think-live` (live thinking
layer), `tools/kosif-edge-build` (edge build), `projects/` (animation
projects, scripts and sources only — e.g. Friday simulation, exile hymns,
WhatsApp motion, Egypt 2120, Thursday supplication, water cycle), and
`vendor/` (brag, scroll-world, ai-design-skills, mcp-higgsfield-landing,
hyperframes).

What living-pen should take: the **routing idea** — one unified interface
that plans a request and dispatches it to the right skill — as the pattern
for living-pen's coordinator; and the **mimicry workflow** (rebuild a
reference video with new shots) as a reference-video workflow. Everything
else is an index pointer to repos covered separately in this document
(kosif-studio §4, think in `../thinking/THINK_FRAMEWORK.md`). No code from
kosif-one itself was verified, so nothing is adopted from it.

## 7. red-rose-outputs — reference renders only
Source: `red-rose-outputs` — README.md only (SHA
`f984f6a8344019a1ea53347a2f493950a4afa648`); root listing was 429-blocked at
extraction and was not re-checked this round (out of the re-check scope;
no code was ever claimed from it).

A private archive of rendered Red Rose outputs and review trials, explicitly
separate from raw sources. Value to living-pen: visual/quality references
and trial renders as test/comparison cases for living-pen's own renders.
Port nothing; the repo contains no engine code by its own description.

## 8. Cross-cutting montage patterns (synthesis)

| Pattern | Sources | Living-pen action |
|---|---|---|
| Split render into frame ranges, join losslessly | render-lab workflow + `shard.py` | Reference design for heavy renders; copy the range arithmetic |
| Gate every render before acceptance | render-lab `qa.inspect` gate; kosif-tool `verify_video.py` (−14 LUFS); fastify `qa.py` + `qa_report.json` | Add a post-render gate to `scene.py` output: ok/issues/loudness/fps/seconds |
| Approval before final export | fastify `--approved` + storyboard approval flag; living-pen `--approve-write` | Already aligned; keep the two gates consistent |
| Motion as a pure function of time `t` | fastify `web/motion.js` `drawFrame` | Adopt for any Canvas/preview renderer so fps changes cannot change motion |
| Painter-order stroke replay | kosif-studio README | Adopt as living-pen's drawing motion model (background → centre-out → feet-up → sparks) |
| Word-level Arabic caption timing (`words.json`) | kosif-tool `words_convert.py` | Adopt the format for lyric/caption work |
| Style as structured triple (metadata + guide + brief) | kosif-tool `styles/<id>/` | Adopt as living-pen's style-table format; do not vendor 314 styles |
| Local-first edit, AI as fallback chain | kosif-studio `ai_bridge.py` + `edit_pack.py` | Design pattern for future living-pen editing |
| Honest QA report (state what was NOT checked) | fastify `qa.py` (`manual_visual_review: NOT_DONE`) | Adopt the honesty convention in all living-pen QA output |
| Poster / keyframe bake | render-lab join step | Bake a poster still from the finished film, no re-encode when drawn as frame 0 |

## 9. Per-repo deep-read status (motion set)

| Repo | Status this round | Evidence level |
|---|---|---|
| kosif-render-lab | Deep-read (partial) — workflow + `shard.py` read in full; `scripts/` fully listed | Code-read for the pipeline; `motion.py`/`timeline.py`/`montage.py`/`qa.py` listed, not read |
| fastify-motion-bro | Deep-read (partial) — root + 4 dirs listed; `motion.js`, `render.py`, `qa.py` read in full | Code-read for the engine/export/QA core; `planner.mjs`, `editorial.js`, profiles not read |
| kosif-studio | Indexed + re-checked — root listing confirmed by prior divers; `code/` + `examples/` listed this round; one example file read | README-level + listings; no engine `.py` file read |
| kosif-tool | Indexed — README read in full; root listing confirmed by prior divers (23 dirs) | README-level + listing; no style/tool file read |
| kosif-one | Indexed — README-level; root listing confirmed by prior diver (3 dirs) | README-level only; no code read |
| red-rose-outputs | Indexed — README one-liner only | README-level only; root listing never obtained |
| new | Re-checked — `docs/` tree fully listed; spec + plan heads read (see RECHECKS.md) | Docs-level; finance/audit platform, no montage value — see RECHECKS.md |
| think | Deep-read — see `../thinking/THINK_FRAMEWORK.md` | Code-read for reasoning lane + core |
| app | Indexed (patterns only) — README-level; see THINK_FRAMEWORK.md §7 for the governance correction | README-level only; no code read |
