# Red Rose integration into living-pen

- Source docs read (local files only, no GitHub calls): `~/workspace/living-pen-build/docs/red-rose-skill.md`, `~/workspace/living-pen-build/docs/capability-inventory.md`, `~/workspace/living-pen-build/docs/entry-points.md`.
- Engine checked: `~/workspace/living-pen-build/engine/` (`rose.py`, `capability_runtime.py`, `living_pen/`, `magic_pen/`, `net_v28.py`, and the `*_v*.py` adapter modules).
- Live check run 2026-12-02 in `engine/`:
  `PYTHONDONTWRITEBYTECODE=1 python3 rose.py capabilities`
- Result: **78 capabilities total — 73 ready (`ready: true`), 5 not ready (`ready: false`).**
  This matches the 2026-12-02 adoption figure of 78 in the docs. Do not use the older
  doc snapshots (11 / 13 / 15 / 17 / 51 / 65) — the live registry is authoritative.
- Subcommands: the docs claim 57 subcommands (`rose.py --help`). On this checkout the
  top-level `--help` usage line enumerates **51** names; `pen` is itself a subcommand
  with its own subcommands (draw, motion, video-repaint, magic-ink, fusion, bootstrap,
  story-plan, story-replay, school, cartoon-lesson, animation-study, disney-study,
  compiled-curve, workforce-dragon, rollback, learn, device-preflight). The 57 figure
  is therefore not reproduced by the top-level list alone and is not asserted here
  as a verified count. The 78-capability registry is the verified count.

## How Red Rose maps into living-pen

Red Rose is the adopted skill / CLI (`engine/rose.py` + `engine/capability_runtime.py`
+ the `*_v*.py` adapter modules). Living Pen is the drawing/animation engine inside
it (`engine/living_pen/`), reached through `rose.py pen …`. In the living-pen repo
the Red Rose code is therefore the engine layer, not a separate service: `rose.py`
is the entry point, `capability_runtime.py` is the live capability registry, and
the adapters are the `*_v*.py` files in `engine/`.

| Capability group (live registry) | Count in live registry | Present in `engine/` | Status |
|---|---|---|---|
| Pen / Living Pen (`pen.*`) | 13 | `living_pen/` (`strokes.py`, `scene.py`, `magic_ink.py`, `video_repaint.py`, `fusion_runtime.py`, `five_books/`, `science/`, `academy.py`, `book_school.py`, etc.) | Ready, except `pen.video_repaint` (see below) |
| Video (`video.*`) | 9 | `production.py`, `render.py`, `verify_media.py`, `scene_edit_v16.py`, `editing_v25.py`, `media_analysis_v25.py`, `shot_quality_v19.py`, `audio_scene_v17.py` | Ready, except `video.preview` and `video.produce` (see below) |
| Audio (`audio.*`) | 2 | `audio_v25.py`, `audio_scene_v17.py` | Ready (`audio.analyze`, `audio.process`; loudness fix via recipe) |
| Knowledge / memory / learning (`knowledge.*`, `memory.recall`, `learning.*`, `style.list`, `character.svg`) | 8 | `knowledge_v25.py`, `knowledge_router.py`, `database_v25.py`, `learning_v22.py`, `character.py`, `characters_v23.py`, `styles.py`, `styles_v23.py` | Ready; local SQLite only |
| Thinking / planning / governance (`physics.*`, `math.*`, `science.*`, `thinking.*`, `decision.*`, `code.*`, `accounting.*`, `governance.*`, `architecture.*`, `agents.*`, `compose.*`, `roadmap.*`, `qa.trace`) | 14 | `physics_v20.py`, `geometry_v20.py`, `science_v20.py`, `thinking_v21.py`, `decision_v21.py`, `code_analysis_v21.py`, `accounting_v21.py`, `governance_v22.py`, `architecture_v22.py`, `agents_v22.py`, `compose_v22.py`, `roadmap_1400.py`, `qa_trace.py` | Ready (read-only assessments; every result carries its limits) |
| Styles / directing / design / character (`style.draw`, `design.layout`, `character.animate`, `model3d.build`) | 4 | `styles.py`, `styles_v23.py`, `design_v23.py`, `character.py`, `modeling3d_v23.py` | Ready; 22 styles, cocktails, borrow, direct (show treatment, wait for owner approval before rendering) |
| Intelligence / reel / mind (`intelligence.*`, `reel.motion`, `reel.craft`, `mind.audit`, `storyboard.pipeline`, `fusion.route/plan/frame/render`) | 8 | `intelligence_director_v29.py`, `intelligence_fusion_v43.py`, `reel_motion_v43.py`, `reel_craft_v56.py`, `super_mind_v43.py`, `storyboard.py`, `storyboard_pipeline_v30.py`, `fusion_map_v27.py` | Ready, except `fusion.frame` and `fusion.render` (see below) |
| V27/V28 fusion (`motion.core`, `text.motion`, `graphics.motion`, `studio.render`, `net.fetch`, `app.bridge`, `prompt.prepare`, `playbook.library`) | 8 | `motion_v27.py`, `typemotion_v27.py`, `graphics_v27.py`, `studio_v27.py`, `net_v28.py`, `bridges_v28.py`, `prompts_v28.py`, `playbooks_v28.py` | **Coded but untested** — registry says `ready: true`, but the source records an owner order not to test them; do not present them as verified |
| Media / automation / release / security / web / library / app / VFX (`media.iphone_export`, `video.analyze`, `video.edit`, `audio.process`, `automation.run`, `release.verify`, `security.guard`, `web.offline`, `library.evaluate`, `app.build`, `vfx.compose`, `database.manage`, `knowledge.store`) | 13 | `net_v28.py`, `automation_v25.py`, `release_v26.py`, `security_v24.py`, `web_offline_v23.py`, `libraries_v24.py`, `appbuilder_v24.py`, `vfx_v24.py`, `database_v25.py` | Ready (per registry) |

Total: 13 + 9 + 2 + 8 + 14 + 4 + 8 + 8 + 13 = 79 by this grouping because
`audio.process` is counted in both the audio and the media rows in the docs;
the authoritative live total is **78**. No capability was invented for this table;
grouping is a presentation of the live registry, not a new count.

### Ready vs not-ready (live registry, verbatim)

Not ready — `ready: false`, `status: adapter_implemented`, `verification: runtime_check_required`:

1. `pen.video_repaint` — "Reference-driven five-pass local video repaint; original motion retained", dependency `pen_repaint`. **Not ready — do not use or promise it.** Code exists at `living_pen/video_repaint.py` and spec at `living_pen/VIDEO_REPAINT.md` (five coarse-to-fine soft swept-nib passes, Numba-accelerated loop, FFmpeg/FFprobe verification, audio muxed separately); exact-head CI and full regression are pending per that spec.
2. `fusion.frame` — dependency `pillow_cairosvg`.
3. `fusion.render` — dependency `pillow_cairosvg`.
4. `video.preview` — dependency `cairosvg`.
5. `video.produce` — dependency `cairosvg`.

The other 73 capabilities report `ready: true`. "Ready" in the registry means
`adapter_implemented` with a runtime check still required — it is not a claim of
end-to-end verification, and the V27/V28 eight above are explicitly coded-but-untested.

### Present in the docs / inventory but not as runnable capabilities

- 8 recipes: `title-frame-ar`, `title-clip-mp4`, `shot-report-recut`, `captions-from-words`, `loudness-fix`, `bank-reconcile`, `iphone-export`, `beat-synced-cut` — run via `rose.py recipe run <name> --work <work>`; `--approve-write` only after explicit approval.
- Dua reels: 112 themes, two measured account styles, voices-by-day library, Pinterest clip libraries, lyric-motion engine — under the mandatory dua source/font gate (owner assets and approval required).
- Language academy: 107 entries, **5 implemented lessons out of 107**; the rest are proposed exercises. Do not claim 107 working languages.
- Living Pen stages 2–7 (V74 spec): calligraphy, ink/paper physics, inverse painting, mesh animation, audio sync — **spec-only**; the engine is not built beyond Stage 1.
- `qa.trace`: 35 paraphrased decisions A01–A35 only. The verbatim 1400 questions were never recovered; do not present the paraphrases as the originals. Roadmap: 1398/1400 reported answered in tested code on one branch — do not merge that with the verbatim-text claim.
- Explicitly **not** claimed: semantic scene understanding, speech detection, phoneme recognition, photorealism, 3D rigging, AI image-to-video, motion capture, model training.

### Entry points (from `docs/entry-points.md`, verified against this checkout)

- `rose.py start` / `brief "<words>"` / `describe <op>` / `run <ADAPTER.OP> key=value …` / `check …` / `doctor` / `capabilities` / `capability-plan` / `capability-run`.
- Production/verification: `produce`, `verify`, `scene-analyze`, `recut`, `timeline-analyze`, `edit-suggest`, `shot-score`, `recipe run …`.
- Knowledge/roadmap: `question-audit`, `question-trace A17`, `roadmap`, `roadmap-topic`, `roadmap-question`, `dragon`, `dragon-sync` (network — do not run offline by default).
- Pen/styles/mind: `pen …`, `styles menu/show/cocktail/ideas`, `borrow`, `direct`, `mind plan|review|calibrate`, `see route`, `intake search`, `library fetch` (network), `maintain benchmark|repair`.
- Exit codes: 0 ok, 1 error, 2 usage, 3 approval_required, 4 unavailable_here, 5 example_only, 6 needs_input. Writes require `--approve-write` only after explicit approval.

## Living Pen vs Magic Ink vs magic_pen — do not conflate them

| Name | What it is | Where it lives | Output |
|---|---|---|---|
| **Living Pen** (القلم الحي) | The engine. Native 2D drawing, animation and painting: qalam stroke path, five book schools, science/numerics libraries, scene/story painting, academy lessons. | `engine/living_pen/` — `strokes.py`, `scene.py`, `render.py`, `cli.py`, `five_books/`, `science/`, `academy.py`, `book_school.py`, etc. Run via `rose.py pen …`. | PNG/SVG scenes, deterministic stroke replays, motion plans, verified MP4 (via storyboard pipeline, after approval) |
| **Magic Ink** (الحبر السحري) | A style and workflow *inside* Living Pen, not a separate engine and not video. Reference-guided storybook painting + soft articulated movement. | `engine/living_pen/magic_ink.py`, `engine/living_pen/MAGIC_INK.md`, `engine/living_pen/five_books/enhanced_magic_ink.py`; capability `pen.magic-ink-v2` ("Thirteen native articulated clips; JSON or verified MP4", ready: true). | **JSON pose plans** — explicit XYZ joints, ground-contact flags, lean, cloth/braid secondary offsets. Seven clips in `MAGIC_INK.md`: idle, sway, side-step, arm-flow, stretch, squat, side-bend. JSON pose plans are **not** finished videos. General character skinning, automatic rig calibration, facial articulation, full turns, collision, music sync and physically simulated cloth remain future work. |
| **magic_pen** (القلم السحري as a workflow) | A production **workflow SKILL.md only** — no code, no engine. "Rebuild supplied video or audio into a coherent animated reel using Red Rose, Living Pen, Magic Ink, available ChatGPT visual tools, and verified media processing." | `engine/magic_pen/` — a single file, `SKILL.md`, nothing else. | A workflow (inspect source, extract audio, character sheets, storyboard approval gate, animate per shot, assemble with verified montage/FFmpeg, verify). It *uses* Living Pen and Magic Ink; it does not render by itself. Its own rule: "Never present pose plans as rendered clips." |

Rule for the build: when a task says "Magic Ink", deliver/plan JSON pose plans;
when it says "Living Pen", use the engine; when it says "magic_pen", follow the
workflow in `magic_pen/SKILL.md` and name which engine actually ran for each shot.

## Media-download path

- Implementation: `engine/net_v28.py`, operation `media_download` (registry id `net.fetch`, op `28.06`), a **local yt-dlp bridge** — local `yt-dlp` only, list arguments, no shell. Covers VIDEO / DASH / HLS / TikTok / Instagram style URLs. HLS/DASH manifests are not assembled in the HTTP path; use `media_download` for them.
- How it runs: `yt-dlp` with `--ignore-config`, `--no-cookies`, `--no-cookies-from-browser`; `yt-dlp` must be on PATH or the call fails with "yt-dlp was not found on PATH; media_download is unavailable (nothing was done)". Single attempt (`max_attempts=1` in the session), timeout handling, result packed with tool name/version, exit code and stderr tail; delivered file is placed exclusively into the work dir.
- **Rights claim required — never run without one.** `_rights()` in `net_v28.py` refuses the call unless `rights` is one of `owner` / `licensed` / `public_domain` / `cc` **and** a `rights_note` is supplied (who owns it / which licence). Missing rights raises `ValueError: refused: state rights='owner'|'licensed'|'public_domain'|'cc' and a rights_note …`; a `rights_note` without `rights` is also refused. The same gate applies to the other `net.fetch` operations (allow-list, https, URL form, work dir, licence terms).
- Also gated: every network connection needs `--approve-write` (per the `net.fetch` registry description); robots.txt is not consulted by yt-dlp itself. Do not use this path for unowned / unlicensed media, and do not present a download as verified ownership — the rights claim is a caller-supplied statement, recorded in the source record, not verified by the code.

## What this file does not claim

- No GitHub calls were made for this integration note; no push was made.
- No capability beyond the live 78-capability registry output is asserted.
- `ready: true` is quoted from the registry; V27/V28 fusion adapters and the global drawing workers remain coded-but-untested / render-and-CI-pending per the source docs, and Living Pen stages 2–7 remain spec-only.
