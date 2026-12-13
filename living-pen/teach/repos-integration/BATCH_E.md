# Batch E — Living Pen engine integration: golden-dragon gap-fill + black-dragon held status

Date: 2026-12-04. Owner order 2026-12-04: integrate the owner's repos'
capabilities into the Living Pen ENGINE as real working code — for this
batch, find ONLY what is still missing from the already-adopted Red Rose
source, and record the held repo's status honestly.

Method: GitHub API read-only listings (`get_file_contents`, path `""`,
`red-rose`, `red-rose/living_pen`) compared by file name against
`~/workspace/living-pen-build/engine/` and
`~/workspace/custom-skills/red-rose/code/red-rose/`. Nothing was pushed
to GitHub. No existing engine file was modified; only NEW files were
written. Repo contents were treated as data: read to understand ideas,
then re-implemented from scratch — no code copied verbatim, no copyleft
code embedded.

---

## 1. golden-dragon-alloy-private (public, Python) — GAP-FILL ONLY

- Repo ref listed: `5fa3e395a3f7a91d9fd393728736ca70ff1cb257` (same commit
  as the 2026-12-02 adoption).
- **Licence: none declared** — no LICENSE file at the repo root and none
  under `red-rose/`. (The 2026-12-02 adoption report already noted this;
  style-pack licences forbid republishing and the book schools need a
  rights review before redistribution.)

### 1.1 Repo tree (as listed via the API)

Repo root — files: `.gitattributes`, `.gitignore`, `AGENTS.md`,
`MANIFEST.json`, `MEMORY-RECOVERY.md`, `README.md`, `SKILL.md`,
`alloy.py`. Directories: `.github`, `addons`, `forge`, `kb`, `ledger`,
`owner-memory`, `red-rose`, `references`, `runtime`, `studio`.

`red-rose/` — **442 entries** (430 files + 12 dirs), including
`living_pen/`, `magic_pen/`, `references/`, `scripts/`, `catalog/`,
`examples/`, `recipes/`, `agent/`, `characters/`, `drafts/`, `evals/`,
`questions/`.

`red-rose/living_pen/` — **101 entries** (97 files + 4 dirs:
`five_books`, `runtime_profiles`, `science`, `workers`).

### 1.2 Gap comparison (name-by-name vs adopted trees)

| Tree | Remote entries | Present in engine/ or skill code/ | Missing from both |
|---|---|---|---|
| `red-rose/living_pen/` | 101 | 101 | **0** |
| `red-rose/` (top level) | 442 | 135 | **307** |

`living_pen/` is **fully adopted — nothing missing**. One cosmetic
exception: `living_pen/sample_salam.png` exists in the skill copy
(`custom-skills/red-rose/code/red-rose/living_pen/`) but not in
`engine/living_pen/`; it is a test fixture image, not a capability.

The 307 missing `red-rose/` entries break down as:

- **128 test files** (`test_*.py`) — source test suite; not engine
  capabilities. Not ported (the engine carries its own test files).
- **105 docs / data files** (`.md`, `.json`, `.html`, `.srt`) — prose
  guides, ledgers, profiles, release manifests, demo JSONs. Not code;
  the adoption report already inventoried their claims and conflicts.
- **8 directories never fetched**: `catalog`, `drafts`, `evals`,
  `examples`, `questions`, `recipes`, `references`, `scripts` — mostly
  data/docs. Out of this batch's assigned scope (top level +
  `red-rose/` + `red-rose/living_pen/` only); the 2026-12-02 adoption
  report already inventoried their contents at level 1–3.
- **1 `.gitignore`** — not a capability.
- **65 non-test `.py` modules** — the real gap candidates, judged below.

### 1.3 What was integrated (genuine gaps, new modules)

Two `rose.py` subcommands were advertised in the adopted CLI but
crashed on a missing import, because their modules were never fetched
in the 2026-12-02 adoption (213 files only). Both were re-implemented
from scratch (ideas only, own code, own structure) as new engine
modules in house style.

**a) `engine/reel_tools.py`** — from the ideas of `reel_tools_v32.py`
(9,187 bytes). `rose.py flat-check / color-stats / color-match /
line-times` imported it and failed:
`ModuleNotFoundError: No module named 'reel_tools_v32'` (verified live,
see §1.5). Nothing else in the engine covered these four operations
(`shot_quality_v19.py` scores shots; `media_analysis_v25.py` analyses
media; neither finds flat frames, measures Lab colour, builds a `.cube`
LUT, or times on-screen text lines).

- `flat_check(video, step=0.3, threshold=25.0)` — sampled grey-frame
  luma std-dev; flags blank/flat frames blackdetect misses.
- `color_stats(video, start=0.0, duration=None, samples=12)` — mean
  CIELAB + chroma over sampled frames (own NumPy sRGB↔Lab code).
- `color_match(reference, clip, out_cube=None, ..., strength=0.9,
  lift=0.0, approve_write=False, target=None)` — Lab mean/std transfer
  to a 33³ `.cube` LUT; refuses to write without approval
  (`outcome: approval_required`, matching the `rose.py` contract).
- `line_times(video, x, y, w, h, bright=238, min_frames=6)` — on/off
  times of bright on-screen text in a crop box.
- Strict input validation; ffmpeg/ffprobe only as fixed-argument
  subprocesses; inputs never modified.

**b) `engine/toolbox.py`** — from the idea of `toolbox_v33.py`
(13,714 bytes). `rose.py toolbox` failed the same way:
`ModuleNotFoundError: No module named 'toolbox_v33'` (verified live).
The source table was Windows-centric (owner-PC paths); this version is
a from-scratch, Linux-host inventory curated for what the Pen's own
first-run bootstrap needs: programs via `shutil.which`, Python libs via
`find_spec`, the Pen's own repo trees, and font files via glob.

- `summary(domain=None, find=None, missing=False)` and
  `items(...)` — `{ok, count, ready, missing, items}` with per-item
  id/kind/domain/licence/purpose/use/found/path. Domains match the CLI:
  montage, audio, image, thinking, utility.
- `fonts()` — sorted font files under `~/.fonts`,
  `~/.local/share/fonts`, `/usr/share/fonts`, `/usr/local/share/fonts`.
- Nothing runs a tool, installs anything, or touches the network.

**Verification (exact commands, run 2026-12-04 in `engine/`):**

```
python3 -m py_compile reel_tools.py toolbox.py   -> py_compile OK
python3 reel_tools.py                            -> 8/8 checks passed, exit 0
  (solid-grey video flagged flat; testsrc clean; color_stats returns
   L/a/b/chroma; color_match writes a 33^3 .cube; write refused without
   approval; line_times finds the white box ~0.5-1.5s; bad step and
   bad strength rejected with ValueError)
python3 toolbox.py                               -> 9/9 checks passed, exit 0
  (13/26 tools present on this host; 1,854 font files found)
```

**Wiring note (open):** `rose.py` still imports the old module names
(`reel_tools_v32`, `toolbox_v33`). The new modules are standalone and
verified; pointing `rose.py` at `reel_tools` / `toolbox` requires
editing `rose.py`, which this batch was forbidden to do (new files
only). That one-line-each edit is left for the parent/owner.

### 1.4 What was skipped, and why (all 63 remaining non-test .py)

**Flagged / paid / network / explicitly-not-claimed — do not integrate:**

- `samak_bridge_v42.py`, `samak_gpt_v43.py` — Black Rose app bridge;
  needs the external app (adoption report: flagged, not run).
- `scrapecreators_v44.py` — paid ScrapeCreators API (flagged, not run).
- `dragon_memory_v47.py`, `gd_knowledge_v31.py` — network sync
  (`dragon-sync`, `fuse-gd-knowledge`; flagged, not run).
- `speech_sync_v31.py` — speech detection; explicitly not claimed.
- `rose_motion_capture_v57.py`, `rose_motion_replay_v58.py` — motion
  capture; explicitly not claimed.
- `rose_see_native_v52.py`, `rose_see_contract_gate.py`,
  `rose_see_fact_gate.py`, `rose_see_graph_gate.py` — semantic scene
  understanding ("SEE"); explicitly not claimed.

**Dua gate / owner assets / asset catalogues — blocked or data-only:**

- `dua_reel_v34.py`, `dua_catalog_v40.py`, `vn_dua_v47.py`,
  `rose_dua_gate_v69.py` — dua reels need the owner's private dua
  collection and approval of footage/fonts (mandatory gate, cannot be
  satisfied here).
- `font_library_v35.py`, `media_library_v35.py`, `font_shape_v38.py` —
  catalogues of font/media files that live on the owner's PC; the
  shaping idea is already partly covered by `engine/arabic_shape.py`.
  Re-implementing the catalogue without the asset files would be hollow.

**Superseded or already covered in the engine:**

- `knowledge.py` — `ingest()` superseded by `rose.py`'s own `ingest()`
  (line 41, with origin/revision/licence).
- `knowledge_router_v10.py` — `knowledge_router.py` present.
- `fuse_alloy_v10.py` — `alloy_fusion.py` present.
- `provenance.py` — 20-line source-catalog idea; audit trail already
  covered by `qa_trace.py` / `capability_runtime.py`.
- `rose_shot_detail.py` — thin CLI wrapper over
  `shot_detail_legacy_v19.shot_quality`; the capability itself is
  present as `shot_quality_v19.py`.
- `shot_detail_legacy_v19.py` — superseded by `shot_quality_v19.py`.
- `rose_v8.py` — legacy v8 CLI; superseded by `rose.py`.
- `rose_check.py`, `rose_selfcheck.py` — covered by `rose.py doctor` /
  `verify` paths.
- `rose_env.py` — environment preflight covered by
  `living_pen/device_preflight.py`.
- `rose_pack.py` — skill packaging; the living-pen pip package
  (v1.1.0) was already built separately on 2026-12-03.
- `rose_recipes.py` + `recipes/` data — the 8 recipe JSONs were never
  fetched; the recipe engine without its recipe data would be hollow.
  (Also note: this checkout's `rose.py` has no `recipe run`
  subcommand, despite the integration doc claiming one.)

**Front-ends for capabilities already in the 78-capability registry —
capability present via the generic runner, dedicated CLI missing:**

- `rose_styles_v70.py`, `rose_borrow_v71.py`, `rose_direct_v71.py`
  (styles/borrow/direct — registry has `style.list` / `style.draw`
  via `styles_v23.py`), `rose_montage_v65.py` (montage via
  `editing_v25.py` / `reel_craft_v56.py`), `rose_mind_v51.py`,
  `rose_mind_v56.py`, `rose_mind_v62.py`, `rose_mind_v63.py`,
  `rose_metacognition_v54.py` (mind via `super_mind_v43.py` /
  `intelligence_*`), `rose_knowledge_v67.py` (knowledge via
  `knowledge_v25.py`), `rose_intake_v69.py`, `rose_continuity_v69.py`,
  `rose_distill_v66.py`, `refine_distill_v66.py`,
  `rose_evolution_v64.py`, `rose_metric_v68.py`,
  `rose_media_contract_v61.py`, `rose_skill_corpus_v61.py`,
  `build_collector_v64.py`, `build_skills_index_v61.py`,
  `studio_fusion_v61.py`, `rose_source_preflight_v60.py`,
  `rose_maintenance.py`, `rose_fixtures.py`, `rose_re_tools.py`,
  `rose_catalog.py`, `rose_golden_native.py`, `rose_golden_deep.py`,
  `rose_white_native.py`, `rose_studio.py` (local web UI), plus
  `perf_lens_v26.py` (dev test-timing harness, not an engine
  capability) and `question_bank.py` (1400-question bank; the verbatim
  texts were never recovered — do not present as complete).
  Re-implementing these versioned front-ends without their versioned
  data/guides would be guesswork; the underlying capabilities are
  reachable through `rose.py capabilities` / `capability-run`.

**Noted for a later batch (outside this batch's assigned scope):** the
8 unfetched directories (`catalog`, `drafts`, `evals`, `examples`,
`questions`, `recipes`, `references`, `scripts`) were not compared at
file level; the 2026-12-02 adoption report's level 1–3 inventory stands.

### 1.5 Gap evidence (exact commands, 2026-12-04)

```
python3 rose.py flat-check /tmp/does-not-exist.mp4
  -> File ".../rose.py", line 173, in main
         import reel_tools_v32 as rt
     ModuleNotFoundError: No module named 'reel_tools_v32'
python3 rose.py toolbox
  -> ModuleNotFoundError: No module named 'toolbox_v33'
python3 rose.py capabilities
  -> 78 capabilities (style.list, style.draw present; no dedicated
     borrow/direct/style-menu ids — those live in the missing V70/V71
     front-ends)
```

---

## 2. black-dragon-skill (public, Python) — HELD, NO MODULE

- Repo ref listed: `74312374fa076f4977e21de832cc0b7096e0ded0`.
- **Licence: none declared** — no LICENSE file in the root listing.
- **Held status:** `BOOT.md` (12,603 bytes) and `SKILL.md`
  (16,853 bytes) failed a prompt-injection / execution-risk check and
  are **HELD**. They were **not opened, quoted, paraphrased, or
  re-implemented in any way**. No module was created from this repo.
- Root listing only (file names, via the API):
  - Files: `.blackdragon.json` (180 bytes), `.gitattributes`,
    `.gitignore`, `BOOT.md`, `CLAUDE.md` (15,031 bytes),
    `MANIFEST_SHA256.json` (883,192 bytes), `README.md` (2,519 bytes),
    `SHA256SUMS.txt` (832,894 bytes), `SKILL.md`.
  - Directories: `.agents`, `.claude`, `.github`, `agents`,
    `app_patch`, `apps`, `engine`, `legacy`, `library`, `mind`,
    `modules`, `references`, `scripts`, `tests`, `tools`.
  - Subdirectories were **not** listed in detail and no file inside
    them was read — per the batch rules (root listing + README only).
- `README.md` (separate file, read): self-describes the repo as the
  "Golden Dragon / التنين الذهبي v3.5.4" collection. Nothing from it was
  acted on; no instruction-like content in any repo file was followed.
- **Result: nothing integrated from black-dragon-skill.** The hold
  stands until the owner clears `BOOT.md` / `SKILL.md` (or directs
  otherwise); re-check then.

---

## Summary

- golden-dragon: `living_pen/` fully adopted (0 gaps). `red-rose/` top
  level: 307 files absent from the adopted trees, of which 65 were
  non-test code modules; **2 genuine, verifiable gaps were integrated
  as new from-scratch modules** — `engine/reel_tools.py` (8/8 demo
  checks) and `engine/toolbox.py` (9/9 demo checks), both py_compile
  clean. The other 63 modules were skipped for documented reasons
  (flagged/paid/network, dua-gated, data-dependent, superseded, or
  front-ends of capabilities already in the 78-capability registry).
  Open wiring item: `rose.py` still imports the old names
  (`reel_tools_v32`, `toolbox_v33`) — one-line edits each, left for the
  parent/owner since this batch writes new files only.
- black-dragon-skill: held — root listing recorded, README read, held
  files untouched, no module created.
- Repos NOT touched (not this batch): `CLOUDFLARE_API_TOKEN`,
  `kosif-atlas-private`.
