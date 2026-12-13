# Living Pen — Architecture (القلم الحي)

Date: 2026-12-02. Sources: `~/workspace/living-pen-build/engine/` (layout read),
`~/workspace/custom-skills/red-rose/ADOPTION_REPORT.md`,
`~/workspace/living-pen-build/docs/verified-vs-prose.md`.
No GitHub calls were made; everything below is grounded in local files.
Repo: `kosif199022-jpg/living-pen` (private). Nothing here is pushed to GitHub.

## 1. Repository layout

```
living-pen-build/
├── engine/        # the adopted code: Red Rose CLI + Living Pen package
├── docs/          # adoption docs and inventories (see §1.2)
├── examples/      # demo_draw.py + output/
├── requirements.txt
├── scripts/       # run-pen.sh
└── stage/         # staging area: specialists' working outputs (see §1.3)
```

### 1.1 `engine/`

- `rose.py` (354 lines) — the Red Rose CLI entry point. Defines 50 subcommands
  directly, then calls `rose_ext.load(sub)` to load extension modules.
- `rose_ext.py` — extension loader (V29, W01). `EXT_MODULES` lists the modules to
  import; each exposes `register(subparsers)`. A module that fails to import or
  register is recorded in `LAST_LOAD['failed']` and never breaks `rose.py`;
  a failed `register()` is rolled back so argparse stays consistent.
  `living_pen` is one of the listed extension modules.
- `capability_runtime.py` (680 lines) — the capability index: `REGISTRY` plus
  `execute(db, capability, params, approve_write=...)`. See §4.
- `living_pen/` — the Living Pen package: 101 top-level entries (97 files,
  4 dirs), 178 files recursively including `five_books/`, `science/`,
  `workers/`, `runtime_profiles/`. Core modules: `cli.py`, `strokes.py`,
  `render.py`, `scene.py`, `magic_ink.py`, `bootstrap.py`, `academy.py`,
  `book_school.py`, `science_school.py`, `numerics.py`, `global_drawing.py`,
  `global_media.py`, `story_painter.py`, `video_repaint.py`, `fusion_runtime.py`,
  `language_workers.py`, `workforce_director.py`, `workforce_catalog.py`,
  plus school modules (`figure_school.py`, `cartoon_school.py`,
  `animation_academy.py`, `disney_study.py`, `disney_acting.py`,
  `japanese_school.py`, `trace_school.py`, `centerline_school.py`,
  `construction_school.py`, `delta_school.py`, `motion_school.py`,
  `optics_school.py`, `reference_school.py`, `training_school.py`,
  `student_commands.py`, `story_commands.py`) and sample scene JSONs
  (`sample_salam.json`, `sample_rig_scene.json`, `sample_fusion_scene.json`,
  `sample_unified_scene.json`, `sample_global_media.json`,
  `sample_japanese_rosette.json`).
- `magic_pen/` — exactly one file, `SKILL.md`. A production workflow, no code.
- Versioned sibling modules at the engine root (`*_v20.py` … `*_v29.py`,
  `reel_craft_v56.py`, `reel_motion_v43.py`, `intelligence_fusion_v43.py`,
  `super_mind_v43.py`, `storyboard_pipeline_v30.py`, `playbooks_v28.py`,
  `net_v28.py`, `bridges_v28.py`, `fusion_map_v27.py`, `graphics_v27.py`,
  `motion_v27.py`, `typemotion_v27.py`, `studio_v27.py`, `pipeline_v15.py`,
  `scene_edit_v16.py`, `audio_scene_v17.py`, `shot_quality_v19.py`,
  `fusion_studio_v20.py`, `roadmap_1400.py`, `production.py`, `director.py`,
  `rig.py`, `render.py`, `camera.py`, `character.py`, `characters_v23.py`,
  `styles.py`, `styles_v23.py`, `speech.py`, `visemes.py`, `lip_sync.py`,
  `motion_tracks.py`, `verify_media.py`, `qa_trace.py`, `security_v24.py`,
  `release_v26.py`, `appbuilder_v24.py`, `automation_v25.py`, `audio_v25.py`,
  `database_v25.py`, `editing_v25.py`, `knowledge_v25.py`, `media_analysis_v25.py`,
  `code_analysis_v21.py`, `decision_v21.py`, `thinking_v21.py`,
  `accounting_v21.py`, `governance_v22.py`, `architecture_v22.py`,
  `agents_v22.py`, `learning_v22.py`, `compose_v22.py`, `alloy_fusion.py`,
  `rose_agent.py`, `rose_fast_cli.py`, `storyboard.py`, `arabic_shape.py`,
  `identity.py`, `knowledge_router.py`) and the tests
  `test_living_pen_scene.py`, `test_living_pen_v74.py`.
- `requirements.txt` (build root): tested paths need only stdlib + NumPy
  ≥ 1.26 and Pillow ≥ 10.2 (verified: Python 3.12.3, NumPy 1.26.4,
  Pillow 10.2.0, Linux, offline). Optional for some paths: opencv-python,
  cairosvg, numba, ffmpeg (system), plus node, Ruby, Go, Java for the
  language workers. The source repo has no `requirements.txt`, `setup.py`,
  or `pyproject.toml`; dependencies are only inferable from imports.

### 1.2 `docs/`

- `ADOPTION_REPORT.md` — the adoption record (2026-12-02): what was fetched
  (213 files, 165 Python, 4.2 MB), tests run, known gaps, safety flags.
- `verified-vs-prose.md` — what is code vs. prose-only (source of §5).
- `capability-inventory.md` — every capability found, with its status.
- `api-inventory.md` — per-module API inventory of Living Pen.
- `entry-points.md` — verified CLI entry points.
- `living-pen-skill.md`, `red-rose-skill.md` — the adopted skill texts.

### 1.3 `stage/` and `examples/`, `scripts/`

- `examples/` — `demo_draw.py` and `output/`.
- `scripts/` — `run-pen.sh`, a helper that runs `rose.py pen` with the
  paths set.
- `stage/` — the build staging area, not shipped code. `stage/specialists/`
  holds one directory per specialist (e.g. `architecture/`,
  `capability-index/`, `tests-qa/`, `ci/`, `red-rose-integration/`,
  `arabic-typography/`, `glossary/`, `changelog/`, `migration-guide/`,
  `readme/`, `license/`, `demo-app/`, `examples/`). Other `stage/` entries
  are sibling work areas, not Living Pen code. Specialists write only inside
  their own `stage/specialists/<name>/` directory; nothing in `stage/` is
  pushed to GitHub.

## 2. Living Pen Stage 1 engine and its boundaries

Only Stage 1 is built and tested. It is a deterministic, offline, local-only
drawing engine: JSON in, PNG/MP4 out. No model, no training, no network.

Verified in code:

- **Qalam to PNG** — Catmull-Rom centreline, nib law, minimum-jerk smoothing,
  SHA-256 determinism (`strokes.py`, `render.py`, `compiled_curve.py`).
  The real-nib photo comparison was not tested.
- **Brush painting** — five-pass painting with exact replay from saved
  ordered marks (`form_painter.py`, `story_painter.py`).
- **Magic Ink** — seven-clip motion plans as JSON, with two-bone IK and
  critically damped springs (`magic_ink.py`). It produces JSON pose plans,
  not video. (840 pose frames are claimed tested in docs, not re-run here.)
- **Scene render** — scene to PNG and MP4 through ffmpeg, with ffprobe
  frame-count checks (`scene.py`, `unified_scene.py`, `stage_primitives.py`).
- **Video repaint** — in code with cv2, numba and ffmpeg
  (`video_repaint.py`). Note: `pen.video_repaint` is the one pen capability
  reported not ready (§4).
- **Science library** — curves, integrators, Verlet rope and cloth, IK, gait,
  rain, optics, randomness, ink fluid, 3D space; each module carries a
  `selftest` function; 39 lessons in `LESSONS.json`
  (`science_school.py`, `science/`, `go_physics.py`).
- **Numerics** — 30 functions plus selftest: Hermite, Chebyshev, Newton, CG,
  heat, Poisson, FEM, PSOR, Gauss-Legendre, Nystrom, spherical harmonics
  (`numerics.py`).
- **Book school** — 198 lessons, 30 exercises and a local learning journal,
  in code as data plus generators (`book_school.py`, `book_algorithms.py`,
  `book_deep.py`, `book_exercises.py`, `book_media.py`, `five_books/`).
  Lesson cards carry book page references; the book text was not ingested.
- **Disney 12 principles** — in code as closed-form motion calibrations,
  not as animation (`disney_study.py`, `disney_acting.py`).
- **Anatomy and figure** — parametric rules and rigs, schematic, not fitted
  or validated (`figure_school.py`, `figure_canon.py`).
- **Language workers** — narrow fixed-geometry executors with oracle
  validation (`language_workers.py`, `language_lab.py`, `nadesiko_worker.py`).
- **Schools** — book, cartoon and animation schools and the Disney study are
  candidates: present in code, not fully verified end to end.

Test evidence (2026-12-02, offline, unittest — pytest is not installed):

- `python3 -m py_compile` on every fetched Python file: 165/165 pass.
- `test_living_pen_scene`: 3/3 pass.
- `test_living_pen_v74`: 16/17 pass. The one failure is `test_sample`, a
  golden-file comparison of `render_spec(sample_salam.json)` against the
  committed PNG: 102 of 3,499,200 elements differ (0.00291%), maximum
  absolute difference 28/255. Shape and dark-pixel assertions in the same
  test pass. This is rasterization drift from the Pillow/NumPy versions,
  not a logic failure. The golden file was deliberately left unchanged.
- `rose.py pen stroke` in a temporary directory: without `--approve-write`
  exits 3 with no PNG and an approval error; with `--approve-write` exits 0,
  writes a 340-byte 128×96 PNG whose printed SHA-256 matches the file;
  a repeat run exits 1 and refuses to overwrite.

Boundaries of Stage 1:

- Writes are gated: pen commands require `--approve-write`; without it they
  refuse (exit 3), and they refuse to overwrite an existing file (exit 1).
- A grep over all 91 Living Pen Python files for `password`, `api-key`,
  `token`, `secret`, `credential`, `exfil`, `upload`, `requests`, `urllib`,
  `socket`, `getpass` found zero hits. No network, credential, or
  exfiltration code in the Living Pen package.
- Living Pen, Magic Ink, and `magic_pen` are distinct: Living Pen is the
  whole `living_pen` package and engine; Magic Ink is a style/workflow
  inside Living Pen producing JSON pose plans; `magic_pen` is a production
  workflow skill with one `SKILL.md` and no code.

## 3. The Red Rose CLI — `rose.py`, 57 subcommands

`python3 rose.py --help` exits 0 and lists **57 subcommands** (verified
2026-12-02). 50 are defined directly in `rose.py`; the rest come from
extension modules loaded by `rose_ext.load(sub)`.

Directly defined in `rose.py` (50): `doctor`, `remember`, `recall`, `ingest`,
`search`, `plan`, `style-save`, `style-show`, `style-list`, `render`,
`produce`, `sources`, `verify`, `fuse-alloy`, `fuse-search`, `fuse-stats`,
`dragon-sync`, `dragon`, `fuse-gd-knowledge`, `speech-sync`, `flat-check`,
`color-stats`, `color-match`, `line-times`, `toolbox`, `dua-reel`, `fonts`,
`library`, `social`, `gpt`, `samak`, `duas`, `route`, `scene-analyze`,
`timeline-analyze`, `edit-suggest`, `shot-score`, `recut`, `roadmap`,
`roadmap-topic`, `roadmap-question`, `question-audit`, `question-trace`,
`fusion-plan`, `fusion-render`, `iphone-export`, `capabilities`,
`capability-audit`, `capability-plan`, `capability-run`.

Extension modules (`rose_ext.EXT_MODULES`, loaded after the built-ins)
include `living_pen`, which registers the `pen` command via
`living_pen/cli.py:register()`. `pen` actions defined directly in that
function: `media`, `stroke`, `lesson`, `trace`, `teacher`, `exercise`,
`science`, `motion`, `delta`, `japan`, `story` (all write actions take
`--out` and `--approve-write`). Further pen actions are registered by
`register_*` hooks called from the same function: `video_repaint`,
`fusion_runtime`, `language_workers`, `nadesiko_worker`,
`workforce_director`, `workforce_catalog`, `five_books` upgrade CLI,
`compiled_curve`, `global_drawing`, `bootstrap`, `device_preflight`,
`language_lab`, `cartoon_school`, `animation_academy`, `disney_study`,
`disney_acting`.

Notes on the CLI surface:

- `rose.py ingest` refuses sensitive material, skipping `.env` files,
  private keys and `api_key` patterns, before writing its SQLite database.
- `social` (paid ScrapeCreators), `gpt` and `samak` (Black Rose app bridge),
  `library fetch` (private GitHub release), `dragon-sync` and
  `fuse-gd-knowledge` need network or external setup; they were not run
  during offline adoption and are out of scope for the offline architecture.
- `net_v28.py` imports `urllib` and `socket` as a stdlib fetch adapter at the
  Red Rose root. It was never executed during adoption. `subprocess` appears
  in 20 fetched files for local tool calls; the only subprocess run during
  adoption was the repo's own `rose.py pen` CLI in a temporary directory.
- Source docs conflict on counts (adapters appear as 11, 13, 15, 17, 21, 35,
  51, 65, 68, 78; test counts as 43 … 2110). The live `capabilities` output
  (78, §4) is the only count verified here; do not advertise the others.

## 4. How new capabilities plug in

There are three plug-in points, all following the same pattern: an explicit
registration, no implicit discovery, no arbitrary dispatch.

1. **New top-level CLI command** — write a module exposing
   `register(subparsers)`, add its name to `rose_ext.EXT_MODULES`, and give
   every parser it adds `set_defaults(ext_func=handler)` where
   `handler(args) -> int` prints exactly one JSON document (or text with
   `--text`) and returns the exit code. A module that fails to import or
   register is recorded in `LAST_LOAD['failed']` (shown by `rose.py start`)
   and the other commands keep working; a failed `register()` rolls back
   the commands it added.
2. **New Living Pen action** — add a `register(actions)` function in a
   `living_pen` submodule and call it from `living_pen/cli.py:register()`,
   following the existing `register_video_repaint` / `register_fusion` /
   `register_language_workers` pattern. Write actions must take `--out` and
   `--approve-write` and refuse to write without approval.
3. **New capability in the capability index** — add an entry to
   `capability_runtime.REGISTRY` with a description and an effect label
   (`read` or `write`), and run it only through `capability-run` /
   `run_capability` with explicit parameters. `execute()` rejects unknown
   capabilities, requires approval for write effects, and records every
   execution in the `capability_execution_audit` SQLite table
   (`time_utc`, `capability`, `params_sha256`, `outcome`,
   `evidence_sha256`). There is no arbitrary shell/agent dispatch.
   `rose.py capabilities` prints the index as JSON: **78 capabilities**
   (verified, exit 0). Pen capabilities: 13 total, 12 ready,
   `pen.video_repaint` not ready. `capability-plan` plans a task against the
   index; `capability-audit` audits it.

Contributions flow through `stage/` (see §1.3): specialists write under
`stage/specialists/<name>/`; engine changes are staged and reviewed from
there. Nothing is pushed to GitHub from this build.

## 5. What is explicitly NOT in the architecture

- **Living Pen Stages 2–7 are spec-only.** Calligraphy, ink and paper
  physics, inverse painting, mesh animation, and audio sync exist as prose.
  The files `media.py`, `paper.py`, `calligraphy.py`, `plan.py`,
  `inverse.py`, `animate.py`, `audio_sync.py` do not exist in the repo.
  Concretely: no calligraphy in Arabic scripts with Ibn Muqla dot
  proportions (only a six-stroke `sample_salam.json`); no ink/paper physics
  (wicking, drying, Kubelka-Munk with 16+ bands, Cosserat bristles);
  no inverse painting / differentiable rasterisation; no full mesh animation
  with ARAP, optical flow and flicker metric (prototype only: a bilinear
  cage in `attached_motion.py`); no audio sync with whisperx onsets.
  Mixed-media presets are six approximate presets in `global_media.py`,
  not calibrated material simulations; the full capillary and
  Kubelka-Munk solver is not implemented.
- **No V74 stages 2–8, no V78 fusion release, no main release.** The V78
  fusion release is blocked by a failed regression and a `Stroke` type
  incompatibility, with exact-head CI and owner sample review pending.
  The V74 spec is headed "not built yet"; only Stage 1 is treated as built.
- **No network.** No network, credential, or exfiltration code in the
  91 scanned Living Pen Python files (§2). Network-dependent commands
  (`social`, `gpt`, `samak`, `library fetch`, `dragon-sync`,
  `fuse-gd-knowledge`, `net_v28.py`) are outside the offline architecture
  and were not executed.
- **No secrets.** No secrets or tokens were copied during adoption. One fake
  demo fixture exists in `code_analysis_v21.py` at line 727 (a
  secret-scanning lesson with a fake key variable and a fake demo password);
  it is not a real credential.
- **No model training, continuous/autonomous learning, or multi-agent
  teacher/student/examiner system.** Checklists and deterministic roles only.
- **No semantic scene understanding, speech detection, phoneme recognition,
  photorealism, 3D rigging, AI image-to-video, or motion capture.**
- **The 1400 questions are not complete.** The source records the verbatim
  texts were never recovered, and also reports 1398/1400 answered in tested
  code on one branch from an owner ZIP described as a new redrafting, not
  verbatim texts. Do not present the 1400 as complete.
- **The 107 language academy is not 107 working languages.** Five lessons
  exist (cast, blink, gust, splash, camera); 102 entries are proposed
  exercises.
- **No licence, no release manifest for the current tree.** No `LICENSE`
  file at the repo root; style-pack licences forbid republishing, and the
  five book schools embed book page references, so rights review is
  required before redistributing that material or claiming the books were
  ingested. `RELEASE_MANIFEST.json` is stale (version 11 only, 35 early
  files, 58 tests); `RELEASE_MANIFEST_V19.json` is referenced by
  `CAPABILITY_LEDGER_V19.md` and does not exist at the repo root.
- **Version/branch ambiguity is unresolved.** V19 exists twice as competing
  tracks (PR 16 `video.shot_quality` vs PR 17 `video.shot_score`); V44 is
  stacked on unmerged V43 PR 38; the roadmap branch is local and unpushed;
  PR 77 is a draft. No single agreed current branch exists.
- **The dua gate and the owner-PC preflight are mandatory in the source
  but cannot be satisfied as written in Muse.** The dua gate needs the
  owner-private dua-telegram collection and owner approval of footage and
  fonts; the PC preflight needs the owner to confirm they are connected to
  their computer with the files. In the adopted skills both are questions
  to ask the user, not facts to assume.
