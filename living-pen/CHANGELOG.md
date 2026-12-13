# Changelog — Living Pen (القلم الحي)

All notable changes to this project are documented here.
Format follows Keep a Changelog. Dates are in YYYY-MM-DD.

## [Unreleased] — 2026-12-06 — Glazes, pressure projection, Igarashi, skinning, curved strokes

### Added

- `engine/living_pen/glaze.py`: Kubelka-Munk (R, T) per layer, exact associative composition (top / bottom
  reflectance kept apart), `Stack` of dried washes; `{"op": "glaze"}` in `pen watercolor` programs.
- `wetflow.FlowState(pressure_iters=N)`: pressure projection on the wet cells (over-relaxed red-black Gauss-Seidel);
  divergence drops ~100x with 40 iterations, mass still conserved. `divergence()` measure.
- `animate.Igarashi`: Igarashi, Moscovich & Hughes 2005 two-step solver (similarity step + scale adjustment),
  pre-factored, no iterations; more rigid than ARAP on the bend test.
- `engine/living_pen/skin.py`: 2D bone-heat weights (Baran & Popovic 2007, without the visibility test), forward
  kinematics, linear blend skinning, optional Igarashi refinement; `rose.py pen skin SPEC --out X.png --approve-write`
  with `examples/skin/`.
- `inverse.paint(curved=True)`: Hertzmann 1998 curved strokes (isophote walk, curvature filter, colour-based stop);
  replay draws polylines.
- `engine/test_living_pen_stage3d.py`: 10 tests, in CI.

### Still prose

- 16 spectral bands (needs measured pigment spectra), visibility in bone heat, temporal line coherence,
  differentiable rasterisation.

## [Unreleased] — 2026-12-06 — Stage 3c: shallow water, capillary layer, blooms

### Added

- `engine/living_pen/wetflow.py`: `FlowState` (extends `media.State`) after Curtis et al. 1997 §4.3–4.6, small form:
  shallow-water momentum (free-surface slope over paper relief and an optional sheet tilt, drag, viscosity, upwind
  self-advection, CFL sub-steps); upwind face fluxes for water and suspended pigment (conserved to rounding; the wet
  mask is a wall); a capillary layer (absorption up to a per-cell capacity, saturation diffusion past `sigma`, wet-area
  growth past `delta`); adsorption / desorption with per-pigment staining; `rewet()` for back-runs, where the capillary
  front carries pigment and drops it when it stalls (pale centre, dark ragged edge). `render_program()` runs a JSON wash.
- `rose.py pen watercolor SPEC --out X.png --approve-write` (non-overwriting, receipt with physics report);
  examples in `examples/watercolor/`.
- `engine/test_living_pen_wetflow.py`: 8 tests (still water stays still, downhill flow on a tilted sheet, conservation,
  wider spread on rice paper, bloom profile vs a control wash, staining ink lifts less, determinism, CLI), in CI.

### Still prose

- Divergence-free pressure projection, glazing layer stack, 16 spectral bands, measured pigment data.

## [Unreleased] — 2026-12-05 — Living Pen Pro

### Added

- `engine/living_pen/pro/`: `brushes.py` (16 pressure brushes: grain, bristles, buildup, erase, smudge),
  `layers.py` (ten blend modes, OpenRaster export and import), `smart.py` (stabilisers, simplify, simulated
  pressure, shape recognition, symmetry, perspective snap), `fill.py` (gap-closing bucket fill, gradients),
  `vector.py` (SVG path / shape / transform import, pressure-width SVG export), `book_tools.py` (hatching, value
  study, gamut mask, perspective, figure scale, screen divisions, copperplate guides; each cites its lesson file
  and rule numbers), `knowledge.py` (search over the `teach/` rules), `document.py` (one JSON document for a
  drawing), `cli.py` (`rose.py pen pro ...`).
- `inverse.paint_curved`: curved strokes along isophotes (Hertzmann 1998); `replay` draws both stroke kinds.
- Studio: live drawing page at `/draw` (`studio_ui/draw.*`), API routes `/api/pro/*`.
- MCP: `living_pen_pro_brushes`, `living_pen_pro_sample`, `living_pen_pro_draw`, `living_pen_pro_recognize`,
  `living_pen_pro_advise`. Server version 1.1.0.
- Shape recognition finds corners from peaks of the turning angle, refits each side by least squares and
  intersects neighbours. Benchmark (50 trials per shape, 2 px jitter): pentagon 38% to 98%, hexagon 6% to 100%,
  all seven shapes 71% to 95%. At 4 px jitter: 60% to 83%.
- `engine/test_living_pen_pro.py`: 26 tests, in CI. `examples/pro_demo.py`, `docs/LIVING_PEN_PRO.md`.

### Changed

- `scripts/install-living-pen.py`: the smoke test checks the tools by name (no longer "exactly three") and
  also renders a Pro drawing.

### Known limits

- Shape recognition: octagons are still often read as circles (66% at 2 px jitter, 6% at 4 px).
- ORA files are checked by reading them back and against the spec layout, not yet opened in Krita or GIMP.

## [Unreleased] — 2026-12-03 — Stages 3–6, real parts

### Added

- `engine/living_pen/paper.py`: procedural paper (height, absorbency, fibres; cold-press, hot-press, rice), lit preview.
- `engine/living_pen/media.py`: wet media after Curtis et al. 1997, simplified: wet-area diffusion, capillary creep,
  rim-weighted evaporation (edge darkening), granulation, drying; Kubelka-Munk layer optics and mixing (RGB, 8 pigments).
- `engine/living_pen/inverse.py`: greedy coarse-to-fine inverse painting (Hertzmann 1998, straight strokes), replay.
- `engine/living_pen/animate.py`: triangle mesh, 2D ARAP (Sorkine & Alexa 2007), per-triangle warp, flicker, optical flow.
- `engine/living_pen/plan.py`: stroke order (kind, pen travel, RTL writing) and timeline.
- `engine/test_living_pen_media.py`: 10 tests, in CI.

### Still prose

- Shallow-water velocity solver, blooms, 16-band spectra, differentiable rasterisation, Igarashi solver, skinning.

## [Unreleased] — 2026-12-03 — Song engine, typesetting, lyric timing, camera measure

### Added

- `engine/living_pen/motion_measure.py`: camera pan / zoom per second (OpenCV ECC, each sample
  starts from the previous one) and a `still_photo` verdict from the aligned residual on the area
  frame 0 also showed. Real reel: 4.98 px/s at 720 wide, residual 1.2/255.
- `engine/living_pen/audio_sync.py` (Stage 7, real part): caption windows (a window ends when text
  leaves, added rows stay in it), stacked-row on/full/out/off, optional faster-whisper word onsets,
  `align_lines`, approved-only caption crops.
- `engine/living_pen/calligraphy.py` (Stage 2, partial): typeset Naskh via PIL + libraqm with an
  `arabic_shape` fallback, kashida slots, right-to-left word sprites, `line_at` reveal, `stack`.
  Honest scope: typesetting, not Ibn Muqla calligraphy. No fonts shipped.
- `engine/living_pen/song/`: the «الراجل والست» lyric-motion engine moved from the owner's private
  repo under MIT (`web/main.js`, `render.mjs`, `make.sh`, `poll.py`), a generic `gen.py` (refs by
  `--ref`, `--dry-run`, no private links) and `remake.py` (still-photo exact remake, audio `-c:a copy`).
  Example song uses placeholder words, not lyrics.
- `engine/living_pen/cast/`: cast registry; `el-ragel-wel-sit` holds prompt words and lessons only.
- `engine/test_living_pen_song.py`: 8 tests, added to CI with ffmpeg, OpenCV and Amiri.

### Changed

- README: the "no motion graphics" directive now applies to dua / dhikr typography; the song engine
  is the owner-approved exception. Status box and `docs/verified-vs-prose.md` updated.

## [Unreleased] — 2026-12-02 — Initial build

### Added

- Living Pen Stage 1 engine in `engine/` — 212 files verified by local `find`
  (165 Python files), comprising:
  - `rose.py` CLI (57 subcommands; `rose.py --help` exits 0;
    `rose.py capabilities` exits 0 with 78 capabilities in valid JSON,
    per the adoption report re-verification on 2026-12-02).
  - The `living_pen` package (Stage 1 qalam path, five book schools,
    science library, numerics library, Magic Ink, and related schools
    and workers), plus sibling engine modules.
  - Tests: `test_living_pen_scene.py` (3 of 3 pass) and
    `test_living_pen_v74.py` (16 of 17 pass — see Known issues);
    `python3 -m py_compile` on every fetched Python file: 165 of 165 pass
    (environment: Python 3.12.3, NumPy 1.26.4, Pillow 10.2.0, Linux,
    offline, via unittest — pytest was not installed).
  - `rose.py pen stroke` verified: without `--approve-write` exits 3 with
    no PNG and an approval error; with `--approve-write` exits 0, writes
    a 340-byte 128x96 PNG whose printed SHA-256 matches the file; a repeat
    run exits 1 and refuses to overwrite.
- `docs/` — skill and inventory documentation adopted 2026-12-02 from
  `kosif199022-jpg/golden-dragon-alloy-private` (branch `main`, path
  `red-rose` / `red-rose/living_pen`): Living Pen and Red Rose skill docs,
  `ADOPTION_REPORT.md`, capability inventory, API inventory, entry points,
  and verified-vs-prose notes.
- `docs/CAPABILITY_INDEX.md` — capability index for all 27 source repos,
  final-review reconciled verdicts (ADOPT 1 · INDEX-ONLY 17 ·
  OUT-OF-SCOPE 6 · BLOCKED 2 · SKIP-SECRET 1), with the 27 cross-reviews
  under `docs/cross-reviews/` as the evidence base.
- `docs/skill-adaptations/` — reference adaptations of 100-superskills
  skills: the 8 verified wave-9 skills plus ranks 1–50 (46 fresh docs +
  4 ALREADY-COVERED pointers to the wave-9 dirs). Ranks 51–114 are NOT
  covered.
- `examples/demo_draw.py` — verified working; sample output frames
  (`demo_frame_0.png`, `demo_frame_12.png`, `demo_stroke.png`) are local
  only, in `examples/output/`, and are NOT part of this snapshot.
- `examples/demo_scene.py`, `examples/draw_rose.py` — second and third
  demos (rig scene frames 0/6/12; rose frame 0 + Magic Ink motion plan),
  both verified exit 0 with differing frames (real animation).
- `scripts/run-pen.sh` — helper that runs `rose.py pen` with the paths set
  (`sh scripts/run-pen.sh stroke --help` exits 0 and prints pen stroke usage).
- `requirements.txt` — stdlib plus NumPy >= 1.26 and Pillow >= 10.2 for the
  tested paths; opencv-python, cairosvg, numba and ffmpeg (system) listed
  as optional, only for some paths.
- `.github/workflows/ci.yml` — CI (Python 3.12, py_compile on `engine/`,
  unit tests, demo run) on push/PR to main; see `docs/CI.md`.
- `.gitignore` — excludes `__pycache__/`, `*.pyc`, `*.pyo`, `.DS_Store`,
  `.venv/`, `venv/`, `*.mp4`.

### Changed

- Repository created 2026-12-02 as `kosif199022-jpg/living-pen`, private,
  `main` branch (README only at creation). The engine snapshot (222 files:
  engine 212 + docs 7 + demo + run-pen + requirements) was pushed to it
  and verified on the remote (root listing shows `engine/`, `docs/`,
  `examples/`, `scripts/`, `requirements.txt`, `.gitignore`, `README.md`).
  This changelog stages the documentation snapshot (README, capability
  index, specialist docs, skill adaptations, cross-reviews) on top of it;
  the docs snapshot itself is staged locally and NOT yet pushed — the
  final review withheld push sign-off pending the owner's answers (see
  README "Open questions for the owner").

### Not included

- `sample_salam.png` golden fixture — binary; not carried into this build.
- `__pycache__` directories and compiled bytecode (excluded by `.gitignore`).
- `examples/output/` PNGs and specialist demo outputs — generated artifacts,
  not source.
- `questions/`, `evals/`, `drafts/`, owner-memory, ledger, kb, and forge
  material from the source repo.
- The 5 unlisted nested directories from the source repo
  (`evals/decoder`, `evals/journey`, `evals/routing`,
  `questions/owner_1400`, `characters/el-ragel-wel-sit`) — never listed:
  the GitHub tool returned HTTP 429 during the nested pass and that is a
  hard stop with no retry.
- `kosif-atlas` bulk skills.
- Anything from `CLOUDFLARE_API_TOKEN` or `kosif-atlas-private`.
- `black-dragon-skill` `BOOT.md` / `SKILL.md` (HELD-PENDING-REVIEW) — no
  excerpt, paraphrase, or re-implementation.
- Not fetched from the source repo during adoption: the large
  `QUESTIONS_1500_AGENT_DRAFT.md` and `ROADMAP_1400_STATUS.json`
  (skipped by size), the `questions` directory, `evals`, `drafts`, and
  most root JSON profiles. No `LICENSE` file exists at the source repo root,
  and none is added here — see README "Open questions", item 1.

### Known issues

- `test_sample` is an **expected error in this tree, not a drift failure**:
  `sample_salam.png` is absent (deliberately excluded as a binary), so the
  test errors with `FileNotFoundError` before any comparison runs. At
  adoption time (2026-12-02), with the fixture present, the same test
  failed on golden-PNG drift: 102 of 3,499,200 elements differ (0.00291%),
  maximum absolute difference 28 of 255; shape and dark-pixel assertions
  passed. That drift was rasterization drift from the Pillow and NumPy
  versions, not a logic failure. No fix was applied; re-generating the
  golden file would change a committed fixture. The owner must choose:
  restore the fixture (expected outcome: return to the 0.00291% drift
  failure), regenerate it (test should pass, fixture changes), or leave it
  out with the test documented as expected-error.
- `pen.video_repaint` not ready: pen capabilities are 13 total, 12 ready;
  `pen.video_repaint` is the one not ready.
- Living Pen Stages 2–7 are spec-only (calligraphy, ink and paper physics,
  inverse painting, mesh animation, audio sync). The files `media.py`,
  `paper.py`, `calligraphy.py`, `plan.py`, `inverse.py`, `animate.py` and
  `audio_sync.py` do not exist in the source repo. Only Stage 1 is treated
  as built; the V74 spec is headed "not built yet".
- GitHub rate limit blocked part of the 27-repo inventory: the first bulk
  fetch hit HTTP 429 nine times (succeeded on retry after 20-second
  sleeps); a second bulk fetch hit 429 once (succeeded on retry); the
  nested pass then hit 429 and stopped, leaving the 5 directories above
  unlisted. Level 4 and deeper directories were not listed.
- Source docs conflict on counts (adapter counts, test counts, fused-unit
  counts appear differently at different snapshots); the live
  `capabilities` output (78) is the only count verified here.
- `RELEASE_MANIFEST.json` is stale (version 11 only, 35 early files,
  58 tests) and does not describe the current tree;
  `RELEASE_MANIFEST_V19.json` is referenced but does not exist at the
  source repo root.
- The 1400 questions are not presented as complete: the verbatim texts
  were never recovered, and the reported 1398-of-1400 figure comes from an
  owner ZIP described as a new redrafting, not verbatim texts.
- Smoke tests: 73 ran, 70 pass, 3 report FAIL on a manifests-only staging
  criterion (kosif-wow, kosif-atlas-private, CLOUDFLARE_API_TOKEN) — all
  three are extra local working files (USAGE.md, smoke script, extractor/
  review reports), not ported code and not secrets.
