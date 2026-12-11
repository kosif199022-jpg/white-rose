# Living Pen core port — PORT_REPORT

- **Repo:** `kosif199022-jpg/living-pen` ("القلم الحي")
- **Date verified:** 2026-12-02
- **Source:** private repo `kosif199022-jpg/golden-dragon-alloy-private`, `red-rose/` tree, adopted 2026-12-02 (Red Rose + Living Pen adoption; see `~/workspace/custom-skills/red-rose/ADOPTION_REPORT.md`).
- **Port destination (local only):** `~/workspace/living-pen-build/engine/`
- **Scope of this report:** local-files verification only. No GitHub calls were made, nothing was pushed.

## What was ported

The full Red Rose engine tree plus the Living Pen package, as staged in `engine/`:

| Location | Files |
|---|---|
| `engine/` top level (all `.py`) | 74 |
| `engine/living_pen/` | 137 |
| `engine/magic_pen/` (`SKILL.md` only) | 1 |
| **Total `engine/`** | **212** |

Arithmetic checks out: 74 + 137 + 1 = 212 (`find engine -type f | wc -l` → `212`).

`engine/` top level is the Red Rose engine: `rose.py` (CLI entry), `rose_agent.py`, `rose_ext.py`, `rose_fast_cli.py`, the `*_vNN.py` capability modules (e.g. `graphics_v27.py`, `reel_craft_v56.py`, `net_v28.py`, `typemotion_v27.py`), plus `character.py`, `director.py`, `render.py`, `production.py`, `storyboard.py`, `qa_trace.py`, `verify_media.py`, `arabic_shape.py`, and the two Living Pen tests `test_living_pen_scene.py` / `test_living_pen_v74.py`.

### `living_pen/` package — breakdown

- Top level: **96 files** = 64 `.py` + 25 `.md` + 7 `.json`
- Nested: **41 files** across 4 first-level subdirs:
  - `five_books/` — 21 files (incl. `docs/` ×3 `.md`, `samples/sample_five_books_scene.json`)
  - `science/` — 13 files (`__init__.py`, `curves.py`, `gait.py`, `ik.py`, `ink_fluid.py`, `integrators.py`, `optics.py`, `rain.py`, `randomness.py`, `space3d.py`, `verlet_rope.py`, `demo_paris_rain.py`, `LESSONS.json`)
  - `workers/` — 3 files (`dragon_blender.py`, `physics.go`, `spiral.nako3`)
  - `runtime_profiles/` — 4 files (`setup_workforce_cloud.sh`, `nadesiko/package.json`, `nadesiko/package-lock.json`)
- 96 + 41 = 137. ✓

### `living_pen/` top-level modules (64 `.py`)

`__init__.py`, `academy.py`, `academy_coordinator.py`, `animation_academy.py`, `attached_motion.py`, `book_algorithms.py`, `book_deep.py`, `book_exercises.py`, `book_media.py`, `book_school.py`, `bootstrap.py`, `cartoon_devices.py`, `cartoon_school.py`, `centerline_school.py`, `character_sheet.py`, `cli.py`, `compiled_curve.py`, `construction_school.py`, `continuous_learning.py`, `delta_school.py`, `description_plan.py`, `description_training.py`, `device_preflight.py`, `disney_acting.py`, `disney_study.py`, `figure_canon.py`, `figure_school.py`, `form_painter.py`, `fusion_runtime.py`, `global_drawing.py`, `global_media.py`, `go_physics.py`, `japanese_art.py`, `japanese_school.py`, `language_lab.py`, `language_workers.py`, `learning_library.py`, `learning_units.py`, `magic_ink.py`, `motion_school.py`, `nadesiko_worker.py`, `numerics.py`, `optics_school.py`, `reference_reconstruction_v3.py`, `reference_school.py`, `render.py`, `scene.py`, `science_school.py`, `stage_primitives.py`, `story_commands.py`, `story_painter.py`, `story_workflow.py`, `strokes.py`, `student_commands.py`, `tonyu_motion_probe.py`, `tools.py`, `toon_ink.py`, `trace_school.py`, `training_school.py`, `unified_scene.py`, `vector_preview.py`, `video_repaint.py`, `workforce_catalog.py`, `workforce_director.py`

Top-level docs (25 `.md`) include `README.md`, `AGENTS.md`, `BOOTSTRAP.md`, `PRIMARY_DRAWING_METHOD.md`, `STUDENT_SCHOOL.md`, `MAGIC_INK.md`, `FUSION_RUNTIME.md`, `SCIENCE_LIBRARY.md`, and the school/academy references. Top-level data (7 `.json`): `language_curriculum_107.json`, `sample_fusion_scene.json`, `sample_global_media.json`, `sample_japanese_rosette.json`, `sample_rig_scene.json`, `sample_salam.json`, `sample_unified_scene.json`.

## Verification (real output, run 2026-12-02)

### 1. `rose.py --help` — PASS (exit 0)

Command: `cd engine && PYTHONDONTWRITEBYTECODE=1 python3 rose.py --help`

```
usage: rose.py [-h] [--db DB]
               {doctor,remember,recall,ingest,search,plan,style-save,style-show,style-list,render,produce,sources,verify,fuse-alloy,fuse-search,fuse-stats,dragon-sync,dragon,fuse-gd-knowledge,speech-sync,flat-check,color-stats,color-match,line-times,toolbox,dua-reel,fonts,library,social,gpt,samak,duas,route,scene-analyze,timeline-analyze,edit-suggest,shot-score,recut,roadmap,roadmap-topic,roadmap-question,question-audit,question-trace,fusion-plan,fusion-render,iphone-export,capabilities,capability-audit,capability-plan,capability-run,pen}
               ...
    pen                 Living Pen: native drawing, academy and story painting
```

Exit code `0`. The `pen` subcommand is registered.

### 2. Demo — PASS with one explained caveat (exit 0)

Command: `PYTHONDONTWRITEBYTECODE=1 python3 examples/demo_draw.py`

```
frame 0 : shape=(128, 96, 3) sha=efd75553ee9c8435
frame 12: shape=(128, 96, 3) sha=569b8c7bb6585da4
frames differ (animation is real): True
pen stroke exit code: 1
{"ok": false, "error": "/home/hatch/workspace/living-pen-build/examples/output/demo_stroke.png"}
stroke png: 15328 bytes
Demo OK — engine runs.
EXIT:0
```

- Frames render through the `LivingPen` API from `living_pen/sample_rig_scene.json`; frames 0 and 12 differ, so animation is real.
- **Caveat — `pen stroke` exit 1 on re-run:** `living_pen/cli.py:16-17` raises `FileExistsError` if the output file already exists (non-overwriting export by design). `examples/output/demo_stroke.png` already existed from the earlier 07:29 run, so the stroke step refused to overwrite it. This is pre-existing guard behaviour, not a port defect.
- **Confirmed working:** the same stroke to a fresh path succeeds (exit 0):
  `{"ok": true, "output": ".../examples/output/demo_stroke_fresh.png", "width": 1080, "height": 1080, "sha256": "49b45b540cdd92211b2ec4a1000e76b66f8d445875c38886479ccedc91fbd51a"}`
  (fresh-path file removed afterwards; the pre-existing `demo_stroke.png` is byte-identical in size, 15,328 bytes.)
- The demo script does not propagate the stroke exit code; it prints it and returns 0. Demo outputs were **not committed** — there is no git repo inside `living-pen-build` (`git status` → `fatal: not a git repository`), and nothing was pushed.

## Deliberately left out

- **`sample_salam.png` (golden fixture) — binary, not pushed.** Absent from `engine/` (`find engine -name 'sample_salam.png'` → no result; no `.png` at all in `engine/`). It exists only in the local adopted source copy at `~/workspace/custom-skills/red-rose/code/red-rose/living_pen/sample_salam.png` (14,652 bytes). Its JSON spec counterpart `living_pen/sample_salam.json` (3,298 bytes) **was** ported and is what the demo stroke uses.
- **`__pycache__` / `*.pyc` — excluded.** Verification runs regenerated them (110 entries); they were deleted after verification and the count is back to **0**. `.gitignore` already lists `__pycache__/`, `*.pyc`, `*.pyo`.
- **The 5 unlisted nested dirs — not ported.** None of them appear in `engine/`; the only nested dirs present under `living_pen/` are the four listed above (`five_books`, `science`, `workers`, `runtime_profiles`) plus their three second-level dirs (`five_books/docs`, `five_books/samples`, `runtime_profiles/nadesiko`). (Count of "5" is per the build spec; it was not independently countable from local files without GitHub access, which was out of scope for this check.)
- **`questions/` / `evals/` / `drafts/` — not ported.** No such directories exist anywhere under `engine/` or in the local adopted source copy.

## Notes / follow-ups for the orchestrator

- The demo's stroke step fails on any re-run while `examples/output/demo_stroke.png` exists. If a clean re-run is wanted, delete that file first (or have the demo use a fresh filename); the engine itself is fine.
- `engine/living_pen/AGENTS.md` (Japanese Language Workforce Constitution + Student Constitution) was read during this check. It governs drawing jobs and worker qualification; this port-verification task performed no drawing job, install, or network fetch, so its learn-brief/record and install gates did not apply here.
