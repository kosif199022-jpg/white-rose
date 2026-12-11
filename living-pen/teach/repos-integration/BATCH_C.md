# Batch C — Engine Integration Report: studio / motion / render repos

Owner order 2026-12-04: integrate the owner's repos' capabilities into the
Living Pen ENGINE as real working code — not just lessons.

- Worker: Batch C (studio / motion / render repos)
- Date: 2026-12-04
- Lessons read first: `teach/repos/kosif-studio.md` (20 rules),
  `teach/repos/kosif-one.md` (20 rules), `teach/repos/kosif-tool.md`
  (22 rules), `teach/repos/render-lab.md` (20 rules),
  `teach/repos/fastify-motion-bro.md` (18 rules).
- Licences verified live via the GitHub connector in this session
  (`get_file_contents` on `LICENSE` per repo), matching the lessons.
- House style: `engine/film_styles.py` header pattern — docstring naming
  source repo + licence + "written from scratch, no code copied",
  deterministic, stdlib plus numpy/PIL, strict input validation,
  functions plus a demo under `if __name__ == "__main__":`.
- No repo code was run, built, or tested. No code was copied verbatim
  from any repo (even the MIT ones). No existing engine file was
  modified — new files only. Nothing was pushed to GitHub.
  `CLOUDFLARE_API_TOKEN` / `kosif-atlas-private` were not opened.

## Coverage check (before writing)

Grepped `engine/` for existing coverage:

| Capability | Existing module | Verdict |
|---|---|---|
| Pixel canvas / onion-skin / reveal order | `pixel_fx.py` (whole-image dither/quantise/pixelate only) | **New** — canvas-level ops, not covered |
| Scene→shot→beat planner + speech timing | `speech.py` (SRT parse/captions), `shotcraft.py` (shot recipes), `storyboard.py` (storyboards) | **New** — planner above them, not covered |
| Named motion styles (ease/overshoot/settle) | `motion_tracks.py` (single-track `sample`/`scalar` only) | **New** — style library, not covered |
| Frame-range sharding + lossless join + gate | none | **New** |
| Motion graph / keyframe interpolation planner | `motion_tracks.py` (single track only), `toon_timeline.py` (toon timeline) | **New** — multi-property graph, not covered |

## 1. kosif-studio → `engine/studio_pixel.py`

- **Licence:** none declared. Verified live 2026-12-04: `LICENSE` does not
  exist in the repo (connector: "path does not point to a file"). Lesson
  agrees (no `LICENSE` in root listing, no licence text in README).
  Ideas only, original code.
- **Integrated:** deterministic `PixelCanvas` (set/get pixel, horizontal
  pixel runs, rect fill, transparent start, target resolution, no
  resampling); `reveal_order()` — all 7 painter orders (sweep/grow/rise/
  down/left/right/sparkle, seeded jitter); `palette_quantised_fill()` —
  nearest-palette fill, optional ordered 4×4 Bayer dither mixing the two
  nearest palette colours; `onion_skin_diff()` — changed-pixel count +
  mask + ghost blend of previous frame; `delta_e()` — CIE76 Delta-E in
  Lab (lesson rule 4); `exact_match()` — pixel-for-pixel comparison with
  a target image, reporting differing pixels and max Delta-E.
- **Demo / test:**
  - `python3 -m py_compile engine/studio_pixel.py` → OK, exit 0
  - `python3 engine/studio_pixel.py` → exit 0; output:
    `picture: 96x64, 6144 pixels, opaque 6144`; all 7 reveal orders visit
    every pixel exactly once; `quantised fill: 3840 pixels, dithered`;
    `onion-skin diff: 2929 pixels changed`; `delta_e sky/ground: 58.19`;
    `exact match vs self: True`; wrote `engine/studio_pixel_demo.png`
    (96×64 PNG, 266 bytes); `checks passed`.
- **Skipped:** the AI bridge (CLI → API → none) and edit-pack / recolour
  tooling — external-AI integration, out of scope for a pixel-canvas
  module; the KOSIF Motion HyperFrames composition + `film.py` FFmpeg
  pipeline — covered at planner level by `one_motion.py` /
  `fastify_motion.py` instead; SVG import and vector tracing — separate
  capability, not pixel ops. The lesson's demo also had a `film.py`
  MP4 path; this module renders a PNG only (no FFmpeg dependency).

## 2. kosif-one → `engine/one_motion.py`

- **Licence:** none declared. Verified live 2026-12-04: no root `LICENSE`
  file (connector resolved only sub-skill `LICENSE` files under
  `tools/kosif-omni/skills/...`, none at root). Lesson agrees (root has
  only `.gitignore`, `README.md`, `VENDOR.md`). Ideas only, original code.
- **Integrated:** `plan_request()` — deterministic keyword plan from a
  plain request (primary route + ranked routes with evidence + add-ons +
  merged production pipeline, shared steps run once, max 4 routes);
  `scene_shot_beat_plan()` — scene → shot → beat plan tiling the whole
  duration with no gaps/overlaps, last scene ending exactly at the
  duration; `validate_plan()` — contiguity/completeness checks;
  `mimic_timing()` — speech/mimic timing plan from a `words.json`-style
  list (motion starts 60 ms before the spoken word; pauses classified
  phrase_break / scene_change ≥ 0.6 s / ambient_motion ≥ 1.5 s);
  `hyperframes_frame_plan()` + `frame_at()` — one deterministic
  composition (id, size, duration, fps) with frame = f(t).
- **Demo / test:**
  - `python3 -m py_compile engine/one_motion.py` → OK, exit 0
  - `python3 engine/one_motion.py` → exit 0; output: request
    `اعمل لي ريل من أغنية بكلمات متحركة 9:16 مع كابشن` → primary route
    `song_reel`, routes `[song_reel, reel_from_web, social_content]`,
    addons `[captions, vertical_9_16]`; 10 merged steps with
    `delivery_gate` once; film plan 3 scenes / 6 shots / 12 beats,
    contiguous; mimic 3 word events, lead-in 0.06 s, pauses
    `[(0.12, phrase_break), (0.8, scene_change)]`; HyperFrames 450 frames
    @ 30 fps, frame at 7.5 s = #225; `checks passed`.
  - Two demo bugs found and fixed during verification: Arabic hamza
    normalisation (أغنية vs اغنية broke route ranking) and the fix is in
    the module (`_norm_ar`).
- **Skipped:** the live Jev arbiter (external service; the module uses a
  deterministic keyword planner + confident fallback, per lesson rules
  4–5); actual tool execution / downloads / publishing (the planner
  plans; execution stays with the caller, and the arbiter never
  authorises external actions — lesson rule 7); the full 16-route table
  (6 routes implemented, same structure, table is extensible).

## 3. kosif-tool → `engine/tool_motion_styles.py`

- **Licence:** MIT. Verified live 2026-12-04: `LICENSE` downloaded
  (SHA `abef75828025a54693cf456880778698b2ac2c30`), "MIT License,
  Copyright (c) 2026 kosif199022-jpg (KOSIF TOOL)". Lesson agrees, and
  notes the exceptions: `mm_transitions.py` LGPL-2.1-or-later and fonts
  under SIL OFL 1.1 — neither was touched. No code copied regardless.
- **Integrated:** 7 easing curves (linear, ease_in_quad, ease_out_cubic,
  ease_in_out_cubic, ease_out_back, ease_out_quint, smoothstep); 7 named
  motion styles as parameter sets — smooth_glide, spring_pop,
  gentle_settle, snappy_cut, cinematic_drift, bounce_in, soft_fade —
  each with ease, overshoot (0..1), settle_ms, duration_scale,
  max_tilt_deg, Arabic+English keywords, and an explicit forbidden list;
  `pick_style()` — deterministic keyword picker with a default;
  `validate_style()` — well-formedness checks (ease known, ranges,
  ease_out_back needs overshoot > 0); `apply_style()` — eased progress
  at normalised time t (overshoot may exceed 1.0 mid-flight, settles to
  1.0); `style_summary()`.
- **Demo / test:**
  - `python3 -m py_compile engine/tool_motion_styles.py` → OK, exit 0
  - `python3 engine/tool_motion_styles.py` → exit 0; output: all 7
    styles validate clean; bad records (overshoot 2.0, unknown ease)
    rejected; picker: cinematic brief → `cinematic_drift`, snappy brief
    → `snappy_cut`, no match → `smooth_glide` (default); spring_pop peak
    progress 1.099 (overshoot > 1.0); `checks passed`.
  - Two demo bugs found and fixed during verification: float epsilon in
    `ease_out_back` at t=0 (assert now uses 1e-9 tolerance) and
    `style_summary` missing the `name` key.
- **Skipped:** the 314-style atlas / catalog search (this module is the
  *parameter-set* library, not a catalogue of referenced videos);
  `words.json` validation, pour physics, and the export/delivery gate
  (those belong to `one_motion.py` / `render_lab.py` /
  `fastify_motion.py`); the LGPL transition file and OFL fonts (licence
  exceptions, not embedded).

## 4. kosif-render-lab → `engine/render_lab.py`

- **Licence:** none declared. Verified live 2026-12-04: `LICENSE` does
  not exist in the repo (connector: "path does not point to a file").
  Lesson agrees (no `LICENSE`/`LICENSE.md` in root, no licence line in
  README). Ideas only, original code. The shard-boundary formula
  `round(n*i/of)` is arithmetic, not owned code.
- **Integrated:** `plan_ranges()` — `round(n*i/of)` boundaries, shard
  sizes differ by at most one frame; `validate_ranges()` — contiguity,
  gapless, full coverage, no reversed ranges; `frame_digest()` —
  deterministic frame stand-in (frame = pure function of frame number,
  so any worker renders identical pixels); `render_shard()` /
  `render_all()` — parallel rendering via `ThreadPoolExecutor` with
  fail-fast (first failure cancels the rest, exception propagates, no
  join is attempted) and setup/render timings measured separately;
  `join_segments()` — lossless join (byte concatenation, no re-encode),
  audio muxed late and normalised to −14 LUFS; `pick_poster()` —
  middle-third frame pick; `delivery_gate()` — format / even dimensions
  / fps / loudness −14 ± 1.5 LUFS / true peak ≤ −1 dBTP, with an honest
  `not_checked` list; `slowest_shards()` — names the slowest render and
  slowest setup shard.
- **Demo / test:**
  - `python3 -m py_compile engine/render_lab.py` → OK, exit 0
  - `python3 engine/render_lab.py` → exit 0; output: 180 frames @ 30 fps
    (6.0 s) → 6 shards of 30 frames; deterministic re-render gives the
    same film SHA-256; fail-fast check rejects a bad shard with no join
    attempted; poster frame 90 (t=3.00 s, middle_third); gate ok=True,
    lufs=-14.0, size=11520 bytes; gate correctly rejects a −22 LUFS film
    and odd-width (1081) film; `checks passed`.
  - Edge cases asserted: 1 frame/1 shard, 5 frames/8 shards, 7 frames/3
    shards → `[(0, 2), (2, 5), (5, 7)]`.
- **Skipped:** real FFmpeg concat/mux (frames here are SHA-256 digests,
  not pixels — the join is verified by byte identity, as in the lesson's
  own demo); real LUFS measurement (simulated levels, target enforced);
  motion-blur sub-frame averaging (render-time idea, not a planner
  concern); the montage/beat-cut planner and speed-ramp timeline
  (covered at planner level by `one_motion.py` / `fastify_motion.py`).

## 5. fastify-motion-bro → `engine/fastify_motion.py`

- **Licence:** MIT. Verified live 2026-12-04: `LICENSE` downloaded
  (SHA `8d131ddbf726f85b8c4e223647fafa79c7de426a`), "MIT License,
  Copyright (c) 2026 KOSIF Motion Bro contributors". Lesson agrees
  (GitHub's "Other (NOASSERTION)" tag is a detection miss; the file
  text is MIT). No code copied regardless.
- **Integrated:** `MotionGraph` — keyframe nodes (`t` + `props`) joined
  by eased transitions, `sample(t)` interpolates every shared property
  as a pure function of absolute time (fps-independent, deterministic);
  `beat_count()` — 3 / 5 / one scene per ~6 s, max 12; `make_storyboard()`
  — contiguous time contract (scene end = next start, last ends exactly
  at the duration, bounds rounded to milliseconds);
  `validate_storyboard()`; `scene_at()` / `local_progress()` — scene
  lookup with last-scene fallback, `p = clamp((t-start)/(end-start))`;
  easing library (linear, ease_out_cubic, ease_in_out_cubic,
  ease_out_back, smoothstep); `wrap_arabic_lines()` — Arabic word-
  boundary wrap, RTL, centred, max 4 lines; `line_opacity()` —
  staggered line entry (0.18 progress offset per line);
  `validate_export()` — even height 144–3840, fps 1–60, aspect in
  {9:16, 16:9, 1:1}, duration 0.1–600 s, checked before any render;
  `render()` — export gate (exactly one of smoke/approved; approved
  requires `approval.final_render` recorded in the storyboard; smoke
  caps duration at 2 s) returning frame plan + QA report with honest
  `manual_visual_review: NOT_DONE` and `audio_word_alignment:
  NOT_VERIFIED`.
- **Demo / test:**
  - `python3 -m py_compile engine/fastify_motion.py` → OK, exit 0
  - `python3 engine/fastify_motion.py` → exit 0; output: 30 s → 5
    scenes, contiguous, last ends at 30.0; scene at t=15 is scene-03
    (p=0.5); t=99 falls back to last scene; motion graph x at t=1.0 is
    87.5 (ease-out-cubic, ahead of 50); Arabic wrap 3 lines, staggered
    opacity OK; smoke render 10 frames (2 s cap), approved render 150
    frames; QA honesty fields present; `checks passed`.
- **Skipped:** the native Canvas renderer (`web/motion.js` draws
  gradients/particles/waves — the lesson itself corrects the record:
  the engine is a 3 KB starter, not a production engine; this module
  implements the *pipeline and motion graph*, not the canvas drawing);
  headless-Chromium + FFmpeg export (frames are a time plan, MP4
  encoding is out of scope — noted in the QA codec field); the
  interactive CLI intake (brief is a dict, not a prompt loop); the
  seven production systems (prompt/plan generators only, not connected
  generation services).

## Files created (new files only, no existing file modified)

| Module | Path | Size |
|---|---|---|
| studio_pixel | `engine/studio_pixel.py` | 12,945 bytes |
| one_motion | `engine/one_motion.py` | 13,172 bytes |
| tool_motion_styles | `engine/tool_motion_styles.py` | 10,537 bytes |
| render_lab | `engine/render_lab.py` | 12,559 bytes |
| fastify_motion | `engine/fastify_motion.py` | 16,423 bytes |
| demo output | `engine/studio_pixel_demo.png` | 266 bytes (96×64) |
| this report | `teach/repos-integration/BATCH_C.md` | — |

## Verification summary (all commands run from `living-pen-build/`)

```
python3 -m py_compile engine/studio_pixel.py engine/one_motion.py \
  engine/tool_motion_styles.py engine/render_lab.py engine/fastify_motion.py
# ALL py_compile OK (exit 0)

python3 engine/studio_pixel.py       # exit 0, checks passed
python3 engine/one_motion.py         # exit 0, checks passed
python3 engine/tool_motion_styles.py # exit 0, checks passed
python3 engine/render_lab.py         # exit 0, checks passed
python3 engine/fastify_motion.py     # exit 0, checks passed
```

Three demo bugs were found and fixed during verification (all in the new
modules, none in repo code): Arabic hamza normalisation in route/style
picking, a float epsilon in `ease_out_back` at t=0, and a missing `name`
key in `style_summary`.

## Open items / notes for the parent

- No repo code was copied or run; licences recorded per repo above.
- `render_lab.py` uses frame digests, not real pixels — a real-pixel
  join would need FFmpeg; the join logic (order + byte identity + gate)
  is verified, the codec step is not.
- `fastify_motion.py` returns a frame *plan*, not an MP4 — same honest
  boundary as the lesson's own demo (PNG frames, no bundled ffmpeg).
- Nothing was pushed to GitHub, per the task rules.
