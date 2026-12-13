# Re-checks — pending items from the build, re-run 2026-12-02

Worker: motion/montage + thinking deep-read (Living Pen project, repo
`kosif199022-jpg/living-pen`). All GitHub calls below used the GitHub
connector (`/opt/hatch/bin/github call-read-tool --name get_file_contents`),
sequentially with ~2 s pauses, small batches. **No HTTP 429 was encountered
in this round** — the rate limit that blocked the original extraction had
cleared. GitHub status at the start of the round: connected/authenticated.
No retries were needed; nothing was pushed; no secrets were fetched, opened
or copied. (Note: `black-dragon-skill` was not touched at all, per the hard
rule; neither was `kosif-atlas-private` nor any `CLOUDFLARE_API_TOKEN`.)

Summary: 4 of 4 pending re-checks are now **VERIFIED** (with the
qualifications in each section). Two of them change the earlier record
materially: render-lab is a substantial codebase, not a minimal test bench;
and `new` is a finance/audit platform design, not an empty/unknown repo.
Fastify's ADOPT target is confirmed in structure but downgraded in substance
(the engine file is a 3 KB starter scene).

---

## 1. fastify-motion-bro — engine/pipeline file paths: VERIFIED (structure confirmed, ADOPT verdict corrected)

- **Root listing** — OK, ref `cb7fbd2502e38f0c536c2be2e119e85663ec5995`.
  Top level: dirs `.agents`, `.claude`, `.github`, `assets`, `docs`,
  `examples`, `project`, `projects`, `scripts`, `skills`, `tests`, `web`;
  files `.env.example` (101 bytes), `.gitignore`, `AGENTS.md` (6,004 bytes),
  `CLAUDE.md` (474 bytes), `GEMINI.md` (307 bytes), `LICENSE` (827 bytes),
  `README.md` (12,119 bytes), `package.json`, `requirements-render.txt`.
- **Paths from the README structure table — all confirmed to exist:**
  - `scripts/cli.mjs` (1,522 bytes) ✓, `scripts/planner.mjs` (2,946 bytes) ✓,
    `scripts/render.py` (4,867 bytes, read in full) ✓,
    `scripts/qa.py` (1,328 bytes, read in full) ✓
  - `web/motion.js` (3,256 bytes, read in full) ✓,
    `web/player.js` (2,385 bytes) ✓
  - `docs/` ✓ — `CANVAS-STUDIO.md`, `ENGINE_ROUTER.md`,
    `PRODUCTION-GATES.md`, `PROFILE_CATALOG.md`, `QUESTIONS.md`,
    `REVIEW_CHECKLIST.md`, `ROADMAP.md`, `SOURCE_AUDIT.md`,
    `VIRAL-EDITORIAL-DNA.md`, `WORKFLOW.md`
  - `examples/` ✓ — `demo-9x16.json`, `launch-16x9.json`,
    `whiteboard-ar.json` (all ~200 bytes, briefs not scenes)
- **Extra files not in the README table:** `scripts/profiles-cli.mjs`,
  `scripts/viral-cli.mjs`, `scripts/viral-editorial.mjs` (9,746 bytes),
  `scripts/serve.mjs`, `scripts/profiles/` (dir), `web/editorial.js`
  (9,888 bytes — larger than `motion.js`, not read), `web/index.html`,
  `web/styles.css`, `assets/`, `project/`, `projects/`, `skills/`,
  `tests/`, `.agents/`, `.claude/`.
- **Substance check (changes the verdict):** `web/motion.js` is a single
  `drawFrame(canvas, story, t)` drawing one generic demo scene (gradient,
  particles, orbiting arcs, pulsing disc, sine waves, Arabic text lines) —
  a starter template, not a production motion engine. `scripts/render.py`
  (Playwright Chromium → PNG pipe → ffmpeg libx264, `--smoke` vs
  `--approved` exactly-one, storyboard approval check for Viral Editorial)
  and `scripts/qa.py` (ffprobe h264/even-dimensions/duration check,
  `qa_report.json` with `manual_visual_review: NOT_DONE`) are real and
  match the README. **Corrected ADOPT target: adopt the pipeline
  (intake → storyboard → preview → approval-gated export → QA report),
  not the engine file.** The 7 production profiles remain prompt/plan
  generators only.

## 2. new — docs/ tree: VERIFIED (root known, contents now known; repo is a finance/audit platform design)

- **Root (re-confirmed from prior porters):** single entry `docs/`, no
  top-level files, no README at root. (Four concordant porter listings
  from the original build; not re-listed this round — the `docs/` listing
  below presupposes it and is consistent with it.)
- **`docs/` listing** — OK: single dir `superpowers/`.
- **`docs/superpowers/` listing** — OK: two dirs, `plans/` and `specs/`.
- **`docs/superpowers/specs/`** — 1 file:
  `2026-09-04-new-full-platform-design.md` (19,923 bytes, head read).
- **`docs/superpowers/plans/`** — 9 files (all dated 2026-09-04, 9,446–
  21,570 bytes): `new-master-implementation-plan.md`,
  `new-foundation-plan.md` (head read), `new-finance-plan.md`,
  `new-audit-evidence-plan.md`, `new-advanced-finance-audit-plan.md`,
  `new-council-voice-plan.md`, `new-enterprise-experience-plan.md`,
  `new-integrations-hardening-plan.md`, `new-workflow-ai-knowledge-plan.md`.
- **What it is (from the spec head):** a design specification for a new
  Arabic-first financial, accounting, audit, evidence, AI, voice, workflow,
  knowledge and enterprise-integration platform — a TypeScript monorepo
  (React/Vite web, Fastify API, PostgreSQL, queues, MCP server), with
  explicit principles: new codebase, not a merge; deterministic finance
  first (AI may explain/propose but never silently change authoritative
  records); explicit human authority for postings, reversals, audit
  opinions and sign-offs; Arabic-first/RTL; evidence and traceability by
  default; enterprise isolation; provider independence. The foundation
  plan's constraints echo this (tenant ID mandatory, no financial authority
  in UI code, no secret exposed to the browser, new code only, no bulk-copy
  from reference repos).
- **Verdict change:** the extractor's OUT-OF-SCOPE label was wrong in
  reasoning (it had assessed nothing) and the cross-review's UNVERIFIED
  (root known, contents unknown) is now superseded. The contents are known
  and the repo is **OUT-OF-SCOPE on real evidence**: a finance/audit
  platform design with no drawing, animation or montage capability.
  Nothing for living-pen — except, at most, the governance principles
  (deterministic domain code, explicit human approval, traceability) as
  design inspiration, which living-pen already embodies in its
  `--approve-write` gate. Take nothing; no index entry as a capability
  source. The 9 plan files' bodies were not read beyond the foundation
  plan's head, so no claim is made about their quality.

## 3. kosif-studio — code/ and examples/ trees: VERIFIED (both listed; contents are small)

- **Root listing (from prior divers, ref
  `c9fce48e666335bf3b290697782db497cf3a9190`, not re-listed this round):**
  8 top-level dirs (`code`, `examples`, `motion`, `out`, `references`,
  `scenes`, `sources`, `tests`) and root files including `studio.py`
  (82,976 bytes), `render.py` (38,138 bytes), `vectorize.py`
  (13,547 bytes), `exact.py`, `film.py`, `generate.py`, `edit_pack.py`,
  `ai_bridge.py`, `judge.py`, `svg_import.py`, `vector_scene.py`,
  `to_python.py`, `main.py`, `runner.py`, `html_render.py`,
  `jev_client.py`, `test_higgsfield.py`, `README.md` (21,303 bytes).
- **`code/` listing** — OK: contains **only** `originals/` (one dir, no
  files at `code/` level).
- **`code/originals/` listing** — OK: 5 base64 files —
  `190937c14237e4d4.b64` (776,816 bytes), `548cd843db6fc5e7.b64`
  (625,304 bytes), `31ad1a261fc34480.b64` (509,560 bytes),
  `3959fe56579cce17.b64` (556 bytes), `799fffce999d033b.b64` (460 bytes).
  Contents not fetched (binary-ish blobs; the two tiny ones are likely
  placeholders/keys). These are stored original images for the edit
  program's placeholder mechanism (per the README), not source code.
- **`examples/` listing** — OK: 4 small files — `pil_house.py`
  (1,082 bytes, read in full: a plain PIL script drawing a house at
  sunset — sky gradient, sun, house, tree — i.e. a sample of "what a
  typical AI writes", not studio code), `matplotlib_flower.py`
  (310 bytes), `broken_code.py` (210 bytes), `svg_rocket.svg`
  (1,238 bytes, read: a small Arabic-titled rocket SVG with gradients).
- **Implication:** the studio's implementation lives at the **repo root**,
  not under `code/`. `code/` is just an originals store and `examples/`
  is four tiny demos. Any future adoption read must start at root
  `studio.py` / `render.py` / `vectorize.py` / `exact.py` / `film.py`.
- **Still blocked / unverified:** `motion/`, `scenes/`, `out/`,
  `references/`, `sources/`, `tests/` were never listed (all prior
  attempts 429-blocked, and not re-attempted this round — the task scoped
  this re-check to `code/` and `examples/`). No engine `.py` file was
  read. Verdict stays **INDEX-ONLY**.

## 4. kosif-render-lab — workflows and scripts: VERIFIED (workflow + shard script read; scripts/ fully listed)

- **Root listing** — OK: `.github/`, `README.md` (199 bytes), `scripts/`.
- **`.github/` listing** — OK: `workflows/` only.
- **`.github/workflows/` listing** — OK: `kosif-render.yml` only
  (3,407 bytes, read in full — see MONTAGE_PATTERNS.md §1 for the
  analysis: plan → 6-shard matrix → join + sound + poster + gate).
- **`scripts/` listing** — OK: 45 files + 3 subdirs (`kit/`, `omni/`,
  `projects/` — subdirs not listed). Largest: `timeline.py`
  (45,629 bytes), `qa.py` (39,708 bytes), `motion.py` (38,599 bytes),
  `render.py` (38,138 bytes), `verse.py` (28,474 bytes), `tools.py`
  (27,575 bytes), `montage.py` (25,684 bytes), `analyze.py`
  (25,244 bytes), `film.py` (24,271 bytes), `review.py` (23,395 bytes),
  `kmotion.py` (21,716 bytes), `direct.py` (19,526 bytes), `launch.py`
  (19,530 bytes); plus `shard.py` (4,540 bytes, read in full),
  `audio2motion.py`, `score.py`, `structural_twin.py`, `poster.py`,
  `mtemplates.py`, `omniprompt.py`, `proplan.py`, `aiprompts.py`,
  `ambience.py`, `audiolab.py`, `decaption.py`, `faces.py`, `fetch.py`,
  `ffprobe_shim.py`, `env_check.py`, `privacy.py`, `platforms.py`,
  `reel.py`, `transcribe.py`, `voice.py`, `workbench_cli.py`,
  `render_client.py`, `studio_import.py`, `cloud_setup.py`,
  `build_package.py`, `scenes.py`, `twin_dashboard.py`, `site_bridge.py`,
  `package.json`, and one test `test_audio2motion.py`.
- **Correction to the earlier record:** the extractor's "minimal,
  single-purpose test bench … no engine code of its own" is wrong.
  Render-lab is a substantial motion/montage/audio/QA codebase behind
  the workflow. The **pipeline pattern is confirmed** (parallel
  frame-range rendering + lossless join + gating, exactly as the README
  described). The rest of `scripts/` is **listed but unread** — no
  adoption claim follows until `motion.py`, `timeline.py`,
  `montage.py` and `qa.py` are read. Verdict stays **INDEX-ONLY**,
  now on a stronger footing, with a named next read.

## 5. think — framework core files: VERIFIED (in code)

- **`src/` listing** — OK: single dir `kosif_think/`.
- **`src/kosif_think/` listing** — OK: `__init__.py`, `__main__.py`,
  `cli.py` (44,967 bytes), `config.py`, `model_gateway_router.py`
  (4,332 bytes), dirs `connectors/`, `core/`, `lanes/`, `server/`.
- **`src/kosif_think/lanes/` listing** — OK: 12 lane dirs confirmed —
  `browser`, `coding`, `computer`, `graphics`, `ios`, `mobile`,
  `office`, `reasoning`, `research`, `telephony`, `voice`, `whatsapp`
  — matching the README's 12-lane claim.
- **`src/kosif_think/lanes/reasoning/` listing** — OK: 22 files,
  including `strategies.py` (15,982 bytes, read in full),
  `thought_map.py` (15,045 bytes, read in full), `engine.py`
  (15,111 bytes), `deep_think.py`, `cove.py`, `reflexion.py`,
  `self_consistency.py`, `tree_of_thoughts.py`,
  `graph_of_thoughts.py`, `mcts.py`, `tournament_verifier.py`,
  `symbolic_verifier.py`, `multi_agent_graph.py`, `council.py`,
  `coala_memory.py`, `dspy_optimizer.py`, `rlvr_reasoner.py`,
  `rag_engine.py`, `react_engine.py`, `repo_intelligence.py`,
  `code_agent.py`.
- **`src/kosif_think/core/` listing** — OK: `planner.py`
  (18,395 bytes), `dag_engine.py`, `executor.py`, `router.py`,
  `verifier.py`, `guardrails.py`, `risk_gate.py` (3,174 bytes, read
  in full), `audit.py`, `cancellation.py`, `preflight.py`,
  `recovery.py`, `memory.py`, `knowledge_graph.py`.
- **Findings:** the reasoning strategies are real, paper-cited code
  (self-consistency, CoVe, self-refine, Reflexion, Tree-of-Thoughts,
  debate, least-to-most) with a full call trace; the thought map is
  real Bayesian-belief node code; the risk gate is real checkpoint
  code. Full analysis in `thinking/THINK_FRAMEWORK.md`. Verdict stays
  **INDEX-ONLY** (patterns only, no framework adoption). Still
  README-only: the 104-test claim (`tests/` never listed), the
  `simulated: true` flag (model-connector module not read), the
  multi-agent graph's behaviour (file listed, not read), graphics-lane
  and office-lane contents.

## 6. kosif-one root — corroboration (no new call needed)

Deep-dive-4 from the original build already verified the root listing
(ref `2529473ff7770ca33eebc4010dff605d7e4619d4`): 3 top-level dirs
(`projects/`, `tools/`, `vendor/`) + `.gitignore`, `README.md`
(4,119 bytes), `VENDOR.md` (1,048 bytes). No re-check call was made
this round; the toolset map in MONTAGE_PATTERNS.md §6 rests on that
listing + the README. No code from kosif-one was read.

## 7. Still blocked / not re-checked

| Item | Status | Why it stays open |
|---|---|---|
| kosif-studio `motion/`, `scenes/`, `out/`, `references/`, `sources/`, `tests/` | Unlisted, unread | Out of this round's scoped re-check (`code/` + `examples/` only); prior attempts 429-blocked |
| kosif-studio root `.py` files (`studio.py`, `render.py`, `vectorize.py`, `exact.py`, `film.py`, …) | Listed, unread | Never fetched by any worker; the highest-value next read for the studio |
| kosif-render-lab `scripts/kit/`, `scripts/omni/`, `scripts/projects/` | Unlisted | Subdirs of the verified `scripts/` listing; contents unknown |
| kosif-render-lab `motion.py`, `timeline.py`, `montage.py`, `qa.py` | Listed, unread | Named next read (§4) |
| kosif-tool `styles/`, `tools/`, `catalog/`, `playbooks/`, `fonts/` | Listed (root only), unread | README-level only; no style or tool file ever read |
| think `tests/`, `connectors/models`, `lanes/graphics/`, `lanes/office/`, `core/` except `risk_gate.py` | Listed or unlisted, unread | Claims resting on them stay README-only |
| app (whole tree) | Unverified | Root listing never obtained (429 at extraction); not re-attempted this round — README-level patterns only |
| red-rose-outputs (whole tree) | Unverified | Root listing never obtained; not re-attempted this round — README one-liner only |
| fastify `planner.mjs`, `cli.mjs`, `editorial.js`, `profiles/`, `skills/`, `tests/` | Listed, unread | Structure verified; behaviour of the planner and the larger `editorial.js` unconfirmed |
| `new` plan-file bodies (8 of 9) | Listed, head of 1 read | Only the spec head + foundation-plan head were read; verdict (OUT-OF-SCOPE on evidence) does not depend on the rest |

## 8. Call log (this round, 2026-12-02)

Sequential GitHub `get_file_contents` calls, ~2 s apart; zero 429s,
zero failures except one transient JSON-parse error on a first attempt
at a file fetch (retried successfully with the corrected parser — file
fetches return the text in a `resource` field, listings in a JSON array):
fastify root, scripts, web, docs, examples; new `docs`,
`docs/superpowers`, `docs/superpowers/plans`, `docs/superpowers/specs`,
spec head, foundation-plan head; kosif-studio `code`,
`code/originals`, `examples`, `pil_house.py`, `svg_rocket.svg`;
render-lab root, `.github`, `.github/workflows`, `scripts`,
workflow file, `shard.py`; think `src`, `src/kosif_think`,
`lanes`, `lanes/reasoning`, `core`, `strategies.py`,
`thought_map.py`, `risk_gate.py`. Total: 33 calls.
