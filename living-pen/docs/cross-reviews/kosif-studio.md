# kosif-studio — Cross-Review (reconciliation)

**Repo:** kosif199022-jpg/kosif-studio
**Target build:** living-pen (kosif199022-jpg/living-pen, "القلم الحي")
**Date:** 2026-12-02
**Method:** LOCAL-ONLY. Zero GitHub calls, zero network calls. Read on disk:
`extractor/REPORT.md`, `porter-1..5/MANIFEST.md`, `docs/USAGE.md`,
`docs/smoke_kosif_studio.py`, `review/REVIEW.md`, `smoke-test/SMOKE_TEST.md`,
`smoke-test/test_ported.py`, `deep-dive-1..5/DEEP_DIVE.md`, and the two
ported files themselves (`porter-5/README.md`, `porter-5/generate.py`).
Both smoke scripts were re-run locally by this reviewer (see §5).
**Note on paths:** the task named `docs-tests/`, `reviewer/`, and
`skill-docs/*/SKILL_ADAPTATION.md`; those directories do not exist in this
staging tree. Their equivalents are `docs/` (+ `smoke-test/`) and `review/`,
and there is no skill-adaptation document for this repo. Nothing was
inferred from the missing paths.

## 1. Extractor verdict vs what was actually ported

**Extractor verdict: INDEX-ONLY** (status BLOCKED partial — HTTP 429 on the
3rd call; findings from README.md + a partial root listing only).

**What was actually ported: 2 of 23 top-level files (8.7%), both by
porter-5** — `README.md` (21,303 B) and `generate.py` (4,596 B).
Porter-1..4 ported 0 files each (all blocked by HTTP 429). Files #11–#23
(13 files) were never assigned to any porter slot. No directory contents
were ported at all.

**Reconciled verdict: INDEX-ONLY — CONFIRMED, and the evidence base is now
both stronger and narrower than the extractor knew.**

- *Stronger:* the porters obtained a **complete** root listing the extractor
  never had — 23 top-level files and 8 top-level directories at ref
  `c9fce48e666335bf3b290697782db497cf3a9190`, consistent across porter-1..5
  and deep-dives 1, 3, 4. The extractor knew only `README.md`,
  `ai_bridge.py`, `edit_pack.py`, `exact.py`, `film.py`, `generate.py`,
  `code/`, `examples/` and a few small files; it did not know files #11–#23
  existed (notably `studio.py` 82,976 B, `render.py` 38,138 B,
  `runner.py`, `svg_import.py`, `vectorize.py`, `to_python.py`,
  `judge.py`, `main.py`, `html_render.py`) nor six of the eight directories
  (`motion`, `out`, `references`, `scenes`, `sources`, `tests`).
- *Narrower:* of the extractor's six headline capabilities, only **one**
  is now backed by actual ported code — generation (`generate.py`, see
  below). The other five (painter-order replay, multi-source renderer,
  local recolouring, AI bridge, MP4 film export, KOSIF scene lighting)
  remain **README claims only**: `exact.py`, `film.py`, `ai_bridge.py`,
  `edit_pack.py` were never fetched, and the ported README corroborates
  that the README *says* these things (this reviewer grepped the ported
  README: line 5 painter order, line 98 three-stage painting, line 165
  "renders pixel-identically", line 220 `render.py` as vector renderer with
  "the painter's drawing order") — it does not prove they work.
- *`generate.py` verified by reading:* it is real, parseable Python
  (`ast.parse` OK). It fetches a photo from Pollinations
  (`image.pollinations.ai`, online backend) or local SD-turbo via
  `diffusers`/`torch` (~2 GB), needs Pillow, and its `--code` path imports
  `to_python` — file #21, **not ported** — so `generate.py` is not
  standalone-usable as ported. Its docstring confirms the
  "photo-from-prompt then draw pixel-by-pixel" flow, but the pixel-by-pixel
  drawing itself lives in the unported `to_python.py` / `exact.py`.
- The extractor's reason for INDEX-ONLY (unverified inventory) therefore
  still holds, and is now *more* justified: the verified inventory is
  bigger, and ~91% of it is still unseen. **No upgrade to ADOPT is
  warranted on this evidence.**

## 2. Conflicts between workers — and which side the evidence supports

There are no direct contradictions on the verdict: extractor, USAGE.md,
and the independent reviewer all say INDEX-ONLY. The disagreements are
about scope, wording, and one hash mismatch:

| # | Disagreement | Evidence supports |
|---|--------------|-------------------|
| 1 | **Inventory completeness.** Extractor: partial root listing (truncated by 429). Porters + deep-dives 1/3/4: full listing, 23 files + 8 dirs, same ref. | **Porters / deep-dives.** Later, complete, and mutually consistent listings. The extractor's partial inventory is superseded, not wrong — it reported honestly what it saw. |
| 2 | **Directory inventory.** Extractor named only `code/` + `examples/`. Deep-dives 1/3/4 agree on 8 dirs: `code`, `examples`, `motion`, `out`, `references`, `scenes`, `sources`, `tests`. | **Deep-dives.** Three independent successful root listings agree exactly. |
| 3 | **Readiness wording.** Extractor: "directly reusable", "ready-made renderer front-end", "proven pattern". Reviewer: these overstate; USAGE.md softens to "candidate" / "reference design". | **Reviewer + USAGE.md.** No source file behind those claims had been read at extraction time; the only code read since (`generate.py`) does not cover the painter core. "Candidate" is the accurate framing. |
| 4 | **SHA mismatch — porter-5 MANIFEST vs smoke test.** MANIFEST lists README SHA `45ea926c…` and generate.py SHA `ff6bd621…`; smoke test lists `4c43a55f…3f513f` and `9ffcb6aa…e6802`. | **Both hashes are real; the MANIFEST mislabels them.** This reviewer ran `sha256sum`: README `4c43a55f1d4f…3f513f`, generate.py `9ffcb6aa5a3c…e6802` — matching the smoke test. The MANIFEST values are 40 hex chars (SHA-1 / git blob hashes), the smoke-test values 64 hex (SHA-256). Files are **not** corrupted; the MANIFEST should be corrected to label its hashes SHA-1 or replaced with SHA-256. |
| 5 | **Deep-dive slot plan vs reality.** Deep-dive-4: dir #9 does not exist (only 8 dirs). Deep-dive-5's slots #5/#10: #5 `references` exists, #10 does not. Deep-dive-2 and -5 failed at the root listing itself (429) and contributed nothing. | **Deep-dive-4.** Only 8 top-level directories exist, so slots #9–#10 were unassignable by design. Dives 2 and 5 are not dissenting — they are empty (blocked before any observation), a timing artefact of the rate-limit window, same as porter-1..4 vs porter-5. |
| 6 | **Two smoke scripts, two claims.** `docs/smoke_kosif_studio.py` header claims "PASS — 3/3 tests passed"; `smoke-test/test_ported.py` + SMOKE_TEST.md claim 2/2 files pass. The independent reviewer noted it had not run either. | **Both pass — verified by this reviewer.** Re-ran both locally: `test_ported.py` 2 passed / 0 failed (exit 0); `smoke_kosif_studio.py` 3 tests OK (exit 0). They test different things (ported-file integrity vs report-exists + secret-pattern scan); no conflict. Note the secret scan is narrow (patterns `ghp_`, `sk-`, `AKIA` only) and the earlier README line-57 flag was a false positive (bare env-var name, no value) — already fixed in `test_ported.py`. |

No worker claims the repo is out of scope, and none claims ADOPT. The
only substantive tension — extractor optimism vs reviewer caution on
wording — resolves in the reviewer's favour (row 3).

## 3. What is BLOCKED / unverified, and what would verify it

**Blocked (all HTTP 429, all workers stopped without retry, correctly):**
- Porter-1: `ai_bridge.py` (6,173 B); `.env.local.example` skipped as secret file, never fetched.
- Porter-2: `.gitignore`, `edit_pack.py` (18,290 B).
- Porter-3: `HIGGSFIELD_SETUP.md`, `exact.py` (10,771 B) — the painter-order core.
- Porter-4: `KOSIF Motion.bat`, `film.py` (24,124 B).
- Deep-dive-1: `code/`, `scenes/` listings. Deep-dive-2: root listing itself.
  Deep-dive-3: `motion/`, `tests/` listings. Deep-dive-4: `out/` listing.
  Deep-dive-5: root listing itself.

**Unverified (never fetched, listed, or read by anyone):**
- 21 of 23 root files, including the whole core: `exact.py`, `film.py`,
  `render.py`, `studio.py`, `runner.py`, `main.py`, `vectorize.py`,
  `svg_import.py`, `vector_scene.py`, `to_python.py`, `ai_bridge.py`,
  `edit_pack.py`, `judge.py`, `html_render.py`, `jev_client.py`.
- All 8 directories' contents (`code`, `examples`, `motion`, `out`,
  `references`, `scenes`, `sources`, `tests`) — not one listing succeeded.
- **Licence:** no licence file appears in the 23-file root listing, and
  this reviewer found no "licen" match in the ported README. Adoption is
  not justifiable without one.
- **Dependencies / platform:** `requirements-higgsfield.txt` (32 B)
  unported; Pillow / ffmpeg / headless-Edge / Windows-only assumptions
  (`KOSIF Motion.bat`) unexamined; `generate.py`'s Pillow + network +
  `to_python` dependencies confirmed by reading, but not run.
- **Behavioural claims:** pixel-identical output, painter-order correctness,
  recolouring preserving folds/shadows, AI fallback chain, MP4 export —
  all README assertions, zero runs.
- **Secrets/config:** `.env.local.example` and `settings.json` (README
  reference only; existence unconfirmed) never inspected for live values.
- The extractor's 429 account itself has no attached call log/timestamps
  (reviewer noted); plausible and consistently corroborated by 9 other
  workers hitting 429, but the evidence trail is the workers' word.

**What would verify it (in order):**
1. Wait for the GitHub rate limit to clear; re-run the extractor for a
   full tree listing (especially `code/`, `examples/`, `motion`,
   `scenes/`, `tests/`) and confirm/refute `judge.py`, `settings.json`,
   `code/originals/`.
2. Re-run porter-1..4 for their 8 blocked files, plus assign porter slots
   for files #11–#23 (13 files, currently ownerless) — notably `exact.py`,
   `film.py`, `ai_bridge.py`, `edit_pack.py`, `render.py`, `studio.py`,
   `vectorize.py`, `to_python.py`.
3. Read the fetched `exact.py` + `render.py` + `film.py` and check the
   painter-order model, dependencies, and licence; confirm or correct the
   README claims (pixel-identical, multi-source support).
4. Run `generate.py`'s default (online) path once and the `--code` path
   once `to_python.py` is ported; run both smoke scripts again over the
   enlarged staging tree.
5. Fix porter-5 MANIFEST.md hashes (label SHA-1 or replace with SHA-256).

## 4. Assembly recommendation for living-pen

**Take: INDEX-ONLY — index the capabilities, port nothing into
living-pen yet, except keeping the two already-staged files as reference.
Do NOT take `generate.py` as a living-pen dependency.**

Reasons:
- **Relevance is real and specific.** Painter-order stroke replay is the
  closest match yet to living-pen's "living drawing" motion model, and the
  ported README corroborates the claim in the repo's own words. Index it
  as a capability candidate with priority: (a) painter-order model
  (`exact.py` / `render.py`), (b) multi-source renderer front-end,
  (c) `film.py` MP4 export, (d) local recolouring tools, (e) AI-bridge
  fallback pattern as reference design only.
- **But adoption now would be adopting a README, not code.** Only 2/23
  files are in hand; the core files that would actually be adopted
  (`exact.py`, `render.py`, `studio.py`, `film.py`, `to_python.py`,
  `vectorize.py`) are all unported, unread, and unlicensed. No licence is
  known; no dependency or platform audit exists; nothing has been run.
- **`generate.py` specifically is not takeable as-is:** its `--code` path
  depends on unported `to_python.py`; its default path needs network
  access to Pollinations plus Pillow; its local path needs ~2 GB of
  torch/diffusers weights. Keep the staged copy as a *reference
  implementation* of the prompt→photo→repaint-program flow, not as
  living-pen code. Revisit after `to_python.py` is ported and the script
  has been run once.
- **Do not copy** `.env.local.example` / `settings.json` (if it exists)
  or any config — secret risk, no value to living-pen.
- **Next step:** re-extract + re-port after the rate limit clears
  (checklist in §3). Only upgrade to selective ADOPT when `exact.py` /
  `render.py` have been read, a compatible licence confirmed, and a local
  smoke run passes. If re-extraction shows the core is Windows/Edge-bound
  or unlicensed, the recommendation becomes index-only permanently for the
  code, keeping only the painter-order *design* (stroke order, three-stage
  painting, sparks-last) as a documented pattern.

## 5. Verification performed by this cross-reviewer (local only)

- Re-ran `smoke-test/test_ported.py`: 2 tested, 2 passed, 0 failed, exit 0.
- Re-ran `docs/smoke_kosif_studio.py`: 3 tests OK, exit 0.
- `sha256sum` of ported files matches the smoke test, not porter-5's
  MANIFEST (MANIFEST values are 40-hex SHA-1, see §2 row 4).
- `ast.parse` of `porter-5/generate.py`: OK; read in full (Pollinations
  online backend, SD-turbo local backend, `import to_python` in `--code`).
- Grepped ported README for painter-order / pixel-identical / Pollinations
  / licence: painter-order and pixel-identical claims present (lines 5,
  98, 165, 220); no licence mention found.
- No GitHub calls, no network calls, no push. Nothing written outside
  this `cross-review/` directory.
