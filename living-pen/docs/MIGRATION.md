# Migration guide: golden-dragon-alloy-private → living-pen

**Scope:** how to move from using the Living Pen engine inside the private
repository `kosif199022-jpg/golden-dragon-alloy-private` (branch `main`,
paths `red-rose/` and `red-rose/living_pen/`) to using the standalone
`living-pen` build staged at `~/workspace/living-pen-build/`
(GitHub repo `kosif199022-jpg/living-pen`).

**Sources for this guide (local files only, no GitHub calls):**
`~/workspace/custom-skills/red-rose/ADOPTION_REPORT.md` (adoption 2026-12-02)
and `~/workspace/living-pen-build/docs/entry-points.md` (verified 2026-12-02).
Do not push to GitHub as part of this migration; the adoption deliberately
made no push, and the repo instructions to clone, branch, open pull requests
or merge were read but deliberately not followed.

**One thing that does not change:** Living Pen has no standalone entry point.
It plugs into the parent `rose.py` CLI. In the new layout you still run it
through `rose.py pen …` — only the directory that holds `rose.py` moves.

## 1. What moved where

Paths below are given in three columns where all three are verified:
source in `golden-dragon-alloy-private`, the adopted local copy, and the new
`living-pen-build` location. The GitHub `living-pen` repo itself was created
2026-12-02 with a README only; the build staging area is
`~/workspace/living-pen-build/`.

| What it is | Old — `golden-dragon-alloy-private`, branch `main` | Adopted local copy | New — `living-pen-build` |
|---|---|---|---|
| Engine CLI entry point | `red-rose/rose.py` | `~/workspace/custom-skills/red-rose/code/red-rose/rose.py` | `engine/rose.py` |
| Living Pen package | `red-rose/living_pen/` — 101 top-level entries (97 files, 4 dirs); 178 files fetched recursively, including `five_books`, `science`, `workers`, `runtime_profiles` | `~/workspace/custom-skills/red-rose/code/red-rose/living_pen/` | `engine/living_pen/` |
| Red Rose skill | `red-rose/SKILL.md` (39,201 bytes) | `~/workspace/custom-skills/red-rose/SKILL.md` (+ `skill.yaml`) | `docs/red-rose-skill.md` |
| Living Pen skill | Adopted as its own skill from `red-rose/living_pen` (no separate source `SKILL.md` inside that package is recorded in the adoption report) | `~/workspace/custom-skills/living-pen/SKILL.md` (+ `skill.yaml`) | `docs/living-pen-skill.md` |
| Magic Pen workflow skill | `red-rose/magic_pen/SKILL.md` — exactly 1 file, 2,461 bytes, no code | `~/workspace/custom-skills/red-rose/code/red-rose/magic_pen/SKILL.md` | `engine/magic_pen/SKILL.md` |
| Living Pen tests | `red-rose/test_living_pen_scene.py`, `red-rose/test_living_pen_v74.py` (fetched; the repo root holds 183 test files in total) | `~/workspace/custom-skills/red-rose/code/red-rose/test_living_pen_scene.py`, `test_living_pen_v74.py` | `engine/test_living_pen_scene.py`, `engine/test_living_pen_v74.py` |
| Pen runner script | No source counterpart — created during adoption | `~/workspace/custom-skills/living-pen/code/run-pen.sh` — sets `ROOT` to `../../red-rose/code/red-rose` and runs `python3 rose.py pen "$@"` | `scripts/run-pen.sh` — sets `ROOT` to `../engine` and runs `python3 rose.py pen "$@"` |
| Entry-points reference | `~/workspace/custom-skills/red-rose/references/entry-points.md` | (same file) | `docs/entry-points.md` |
| Adoption report / inventories | `~/workspace/custom-skills/red-rose/ADOPTION_REPORT.md`, `references/capability-inventory.md`, `~/workspace/custom-skills/living-pen/references/api-inventory.md`, `references/verified-vs-prose.md` | (same files) | `docs/ADOPTION_REPORT.md`, `docs/capability-inventory.md`, `docs/api-inventory.md`, `docs/verified-vs-prose.md` |
| Demo | No source counterpart — created for this build | — | `examples/demo_draw.py` (see §3) |

Notes on the table:

- The adopted fetched tree is 213 files / 165 Python files / 4.2 MB
  (`~/workspace/custom-skills/red-rose/code/red-rose/`, file list in
  `code/FETCHED_FILES.txt`). That is the adopted code, not the whole repo:
  the repo root `red-rose/` holds 442 entries (430 files + 12 directories),
  and the inventoried total at levels 1–3 is 693 files / 44 directories.
- Sibling modules that `rose.py` imports (for example `audio_scene_v17`,
  `arabic_shape`, `fusion_map_v27`) moved with it into `engine/`; the
  adoption fetched 65 extra sibling modules to close the dependency gap.
  No repo code was modified during adoption.
- `docs/living-pen-skill.md` still says, in its source-and-version section,
  to run the adopted code from `../red-rose/code/red-rose`. That line
  describes the adopted skill location, not the new `living-pen-build`
  layout — in the new layout run from `engine/` (see §3). Do not edit the
  skill text on the strength of this guide alone; treat it as a known
  stale pointer to fix when the skill is next revised.

## 2. What did NOT move

Do not look for these in `living-pen-build/engine/`. They were not fetched,
not adopted as code, and are not part of the `living-pen` build.

- `red-rose/questions/` — 31 entries, G01–G30 JSON plus an `owner_1400`
  directory. Not fetched. The 1400 questions are unresolved in two
  directions at once in the source: the verbatim texts were never recovered,
  and a separate owner ZIP claims 1398 of 1400 answered as a new redrafting,
  not verbatim texts. **Do not present the 1400 as complete.**
- `red-rose/evals/` — not fetched.
- `red-rose/drafts/` — not fetched.
- `owner-memory`, `ledger`, `kb`, `forge` — named in the build brief as not
  moved. No path for any of these four was verified in
  `ADOPTION_REPORT.md` or `entry-points.md`, so no source path is given
  here. Do not assume a location for them; if they are needed, ask where
  they live before fetching anything.
- Also not fetched: `QUESTIONS_1500_AGENT_DRAFT.md` and
  `ROADMAP_1400_STATUS.json` (skipped by size), and most root JSON profiles.
  `RELEASE_MANIFEST.json` is stale (version 11 only) and
  `RELEASE_MANIFEST_V19.json` is referenced but does not exist at the repo
  root. There is no `requirements.txt`, `setup.py`, `pyproject.toml`, or
  `.txt` file in `red-rose/`; dependencies are only inferable from imports
  (stdlib + NumPy + Pillow for the tested paths, plus optional cv2,
  cairosvg, numba, bpy, node, Ruby, Go, Java and ffmpeg for other paths).
  There is no LICENSE file at the repo root.

### The five unlisted nested directories

Six nested directories were never listed because the GitHub tool returned
HTTP 429 during the nested pass (a hard stop, no retry). One of the six,
`living_pen/science`, was later listed by the Living Pen worker and the
fetch worker, so it **did** move (it is in `engine/living_pen/science/`).
The remaining five are still unlisted and therefore **not** in this build:

1. `red-rose/evals/decoder`
2. `red-rose/evals/journey`
3. `red-rose/evals/routing`
4. `red-rose/questions/owner_1400`
5. `red-rose/characters/el-ragel-wel-sit`

A later run after the rate limit resets can list just those five paths and
add the counts to the adoption report. Level 4 and deeper directories were
not listed at all (including `agent` subdirectories and
`living_pen/five_books/docs` and samples beyond their top listing).

## 3. How to run the engine in the new layout

Prerequisites (the environment the 2026-12-02 verification used):
Python 3.12.3, NumPy 1.26.4, Pillow 10.2.0, Linux, with `ffmpeg` and
`ffprobe` on PATH. `pytest` is not installed; tests run through `unittest`.
All verification runs were offline and no videos were made for testing.

All commands below run from the build root, `~/workspace/living-pen-build/`,
unless stated otherwise.

### Pen subcommands via the runner script

```sh
sh scripts/run-pen.sh <pen-subcommand>
sh scripts/run-pen.sh stroke --help
```

`scripts/run-pen.sh` changes into `engine/` and runs
`python3 rose.py pen "$@"`. This replaces the old adopted invocation
`sh ~/workspace/custom-skills/living-pen/code/run-pen.sh <pen-subcommand>`,
which changed into `~/workspace/custom-skills/red-rose/code/red-rose/`.

### Demo (proves the engine runs end to end)

```sh
python3 examples/demo_draw.py
```

`examples/demo_draw.py` renders two frames of the bundled rig scene
(`engine/living_pen/sample_rig_scene.json`) through the `LivingPen` API,
draws a stroke PNG through `rose.py pen stroke` with `--approve-write`
using `engine/living_pen/sample_salam.json`, and prints shapes, SHA-256
prefixes and the CLI exit code. Output:
`examples/output/demo_frame_0.png`, `examples/output/demo_frame_12.png`,
`examples/output/demo_stroke.png`. Requires NumPy and Pillow
(see `requirements.txt` in the build root).

### Direct CLI (from inside `engine/`)

```sh
cd engine
python3 rose.py --help        # exits 0, lists 57 subcommands
python3 rose.py capabilities  # exits 0, valid JSON, 78 capabilities (2026-12-02);
                              # pen: 13 total, 12 ready, pen.video_repaint not ready
python3 rose.py pen stroke --help
```

Other verified `pen` subcommands are listed in `docs/entry-points.md`
(`pen draw`, `pen learn`, `pen story-plan`, `pen motion`, `pen magic-ink`,
`pen fusion`, `pen bootstrap`, `pen school`, and others). Stages 2–7 of
Living Pen (calligraphy, ink and paper physics, inverse painting, mesh
animation, audio sync) are spec-only: the files `media.py`, `paper.py`,
`calligraphy.py`, `plan.py`, `inverse.py`, `animate.py` and `audio_sync.py`
do not exist in the repo. Only Stage 1 (the qalam path) is treated as built.

### Exit codes and the write-approval rule

`0` ok, `1` error, `2` usage, `3` approval_required, `4` unavailable_here,
`5` example_only, `6` needs_input. Verified 2026-12-02 for `pen stroke`:
without `--approve-write` it exits 3 with no PNG and an approval error;
with `--approve-write` it exits 0, writes a 340-byte 128×96 PNG, and the
printed SHA-256 matches the file; a repeat run exits 1 and refuses to
overwrite. Add `--approve-write` only after explicit approval.

### Tests in the new layout

```sh
cd engine
python3 -m py_compile rose.py living_pen/*.py   # adoption result: 165 of 165 pass
python3 -m unittest test_living_pen_scene       # 3 of 3 pass
python3 -m unittest test_living_pen_v74         # 16 of 17 pass (see known failure)
```

Known failure, left unfixed on purpose: `test_sample` in
`test_living_pen_v74` is a golden-file comparison of
`render_spec(sample_salam.json)` against the committed PNG — 102 of
3,499,200 elements differ (0.00291%), maximum absolute difference 28 of
255. Shape and dark-pixel assertions in the same test pass. This is
rasterization drift from the Pillow/NumPy versions, not a logic failure.
Re-generating the golden file on this machine would fix the test but would
change a committed fixture, so it was left as is. Decide explicitly whether
to regenerate it or keep recording the drift; do not silently regenerate it.

## 4. Dua gate and owner-PC preflight — questions to ask, not facts to assume

Both are mandatory in the source but **cannot be satisfied as written in
Muse**. In the adopted skills they are translated as questions to ask the
user, not as facts to assume. Do not record either as passed, connected,
or approved without the user's answer.

- **Dua gate.** The source needs the owner's private dua-telegram
  collection and owner approval of footage and fonts. Neither is connected
  here. Ask the user: how should the dua gate work in Muse — where is the
  collection, and who approves footage and fonts, and how is that approval
  given?
- **Owner-PC preflight.** The source needs the owner to confirm they are
  connected to their computer with the files. That computer is not
  connected here. Ask the user: are you connected to your computer with
  the files, and how should that confirmation be given?
- **The preflight command itself** (from `docs/entry-points.md`) is:
  `python3 rose.py pen device-preflight --task drawing|animation|video --connection yes --verified-owner-host`
  — or, in the new layout, `sh scripts/run-pen.sh device-preflight --task …`.
  The flags `--connection yes` and `--verified-owner-host` are claims to be
  confirmed with the user, not values to fill in by default. Do not run
  the full unittest suite on the owner PC, run continuous learning that
  writes `DISCOVERIES.md` / `NEXT_AGENT_HANDOFF.md`, or publish reels —
  each was read in the source but deliberately left out of scope for this
  adoption.

## 5. What not to claim after migrating

- Do not advertise a single adapter/test/fused-unit count: source docs
  conflict (adapter counts appear as 11, 13, 15, 17, 21, 35, 51, 65, 68
  and 78; test counts as 43–2110). The live `capabilities` output (78)
  is the only count verified here. Ask the user which adapter count and
  target version to advertise (V69 metadata vs. the V70–V78 body).
- Do not claim stages 2–7, the 107 language academy beyond its 5 implemented
  lessons, the book/cartoon/animation schools or the Disney study as built —
  they are candidates or spec-only in the adoption report.
- Do not claim semantic scene understanding, speech detection, phoneme
  recognition, photorealism, 3D rigging, AI image-to-video, motion capture,
  model training, continuous autonomous learning, or completion of the
  1400 questions — the source explicitly does not claim them.
- The V78 fusion release is blocked by a failed regression and a Stroke
  type incompatibility, with exact-head CI and owner sample review pending.
  V19 exists twice as competing tracks (PR 16 vs. PR 17); V44 is stacked on
  unmerged V43 PR 38; the roadmap branch is local and unpushed; PR 77 is a
  draft. No single agreed current branch exists.
