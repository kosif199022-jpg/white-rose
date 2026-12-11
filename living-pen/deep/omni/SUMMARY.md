# kosif-omni — deep read (Living Pen project)

- **Repo:** kosif199022-jpg/kosif-omni, commit `a5d3c64dd85c60164c436f3ac6248a9cd411cc86`
- **Date read:** 2026-12-02
- **Reader:** deep-read worker (this run)
- **Verdict (unchanged):** INDEX-ONLY — take patterns as reference notes only, no code.

## 1. Baseline count — the "0/46" report was stale in form, right in substance

- Files present before this run: **46** `SKILL_ADAPTATION.md` files under
  `~/workspace/living-pen-build/stage/kosif-omni/skill-docs/skill-01/` … `skill-46/`.
- Files containing an actual skill read: **0 of 46**. Every one is a `BLOCKED-RETRY`
  stub (HTTP 429): no SKILL.md was ever fetched, so no adaptation was ever written.
  A few stubs happened to name the skill (from a partial listing) but none read it.
- Missing from the 46-slot scheme entirely: **2 skills were never assigned a slot** —
  see §2. Nothing was "missing" from disk; the *content* was missing from all 46.

## 2. The 46 figure itself is stale — the repo has 48 skills at this commit

A fresh `skills/` listing (1 GitHub call, no 429) returned **48 directories**, in
alphabetical order. The "46 skills" figure comes from CHANGELOG 11.4.0; two skills
were added between 11.4.0 and the examined commit. The 46-slot scheme covered
alphabetical positions 1–46 exactly (verified: stub names match positions —
skill-03 = atlas-discipline-do-your-research-deep, skill-23 =
kosif-full-pro-execution-engine, skill-27 = kosif-image-studio, skill-33 =
kosif-mouse, skill-36 = kosif-release-bridge, skill-44 = kosif-vision,
skill-46 = kosif-voice), so positions **47 (kosif-web-design)** and
**48 (kosif-whatsapp)** were never assigned to any worker.

## 3. What each of the 48 skills does (one line each, from the SKILL.md files read)

Source for every row: `kosif-omni/skills/<name>/SKILL.md` (frontmatter description
plus body, read 2026-12-02). Numbering is alphabetical position in `skills/`.

| # | Skill | What it does |
|---|---|---|
| 1 | atlas-accessibility-compliance-wcag-audit-patterns | WCAG 2.2 accessibility audits: conformance levels, POUR principles, common violations and remediation guidance. |
| 2 | atlas-ai-tooling-prompt-engineering | Prompt-engineering knowledge base: source-of-truth tiers for model facts, a model-class gate, six on-demand references. |
| 3 | atlas-discipline-do-your-research-deep | Deep-research verification fan-out: a typed full inventory of the session's claims checked against primary sources. |
| 4 | atlas-hledger-hledger | Plain-text double-entry accounting with hledger: journal, balances, reports, CSV import, budgets, multi-currency. |
| 5 | atlas-llm-evaluation-engineering-build-llm-judge | Build a calibrated LLM-as-judge: anchored criteria, structured verdicts, human-agreement calibration, bias audits. |
| 6 | atlas-llm-evaluation-engineering-design-eval-suite | Design an LLM eval suite: task spec, eval-method decision tree, metric, offline/online split, sample size, numeric ship-gate. |
| 7 | atlas-mas-ai-workflows-ai-citation-verification | Verify an AI answer's citations against their sources, with claim-to-source evidence and explicit uncertainty. |
| 8 | atlas-pm-execution-create-prd | Write a PRD from an 8-section template (problem, objectives, segments, value, solution, release planning). |
| 9 | atlas-requirements-elicitation-requirements-elicitation | Elicit missing technical details from product docs: gap analysis, clarifying questions, risk assessment. |
| 10 | atlas-security-scanning-stride-analysis-patterns | STRIDE threat modelling: six threat categories, analysis matrix, templates and worked examples. |
| 11 | kosif-atlas | Search, read, inspect and vendor third-party skills from the embedded 14,708-skill Atlas pack (permissive licences only). |
| 12 | kosif-audio | Measured audio analysis (BS.1770 loudness, true peak, tempo), mixing/mastering chains, Suno/Udio song packages, VO direction, SFX sheets. |
| 13 | kosif-audit-ifrs | IFRS/IAS accounting desk: journal entries, VAT, bank reconciliation, audit procedures, evidence-before-entry controls. |
| 14 | kosif-cinema-director | Cinematic direction: 7-layer prompt anatomy, 360° character/location reference sheets, continuity, per-platform prompts (Veo, Runway, Midjourney, Kling, Sora, Flux). |
| 15 | kosif-code-master | General programming: complete runnable code, debugging, review, audit, deployment; delivery contract with tests and verification. |
| 16 | kosif-cognitive-core | 28-module reasoning graph (v1.8.1): claim lifecycle, causal proof, active evidence, calibration, robustness perturbation, independent verifier gate. |
| 17 | kosif-computer-use | Operate a computer/browser/apps on the user's behalf: observe → ground → gate → act once → verify, with Jev grounding and risk gates. |
| 18 | kosif-council-500 | Canonical Council-500 orchestration: 500 fixed personas, same-input invariant, Jev convergence, Einstein chair, receipt-bound execution. |
| 19 | kosif-einstein-chief-expert | Council-500 chair: seven-stage synthesis (observation, first principles, thought experiments, observer relativity, unification, simplicity critic, revision). |
| 20 | kosif-expert-council | Genius Council roster: 40 elite + 1,000 scholars across 51 domains; deterministic panels, session protocol, 500-profile overlay. |
| 21 | kosif-expert-jev-deliberation | Fast Jev convergence for Council-500: semantic clustering, parallel cluster tournaments, challenger round, scoring, stability. |
| 22 | kosif-full-pro-all-experts | Mandatory Council-500 Full Pro orchestra for every `kosif think 20 s` invocation. |
| 23 | kosif-full-pro-execution-engine | Active Full Pro runner: depth-first queue of real host/model/Jev actions, receipt ingestion, validated expert_cycle events. |
| 24 | kosif-full-pro-execution-gate | Final fail-closed authorization gate: no PASS = no executor; one-time secure ticket bound to request/executor/candidate. |
| 25 | kosif-full-pro-host-entry | Fail-closed host entry guard: freezes request_id, checks live backend version, tri-state connectivity. |
| 26 | kosif-github | Safe GitHub operations: operation classes (read / local-write / remote-write / destructive), gh_preflight, verified workflow. |
| 27 | kosif-image-studio | Image creation/editing: Standard mode (prompt → render → inspect) and Full Pro mode (typed SceneSpec, frozen digest, authorized secure execution). |
| 28 | kosif-jev-browser | Jev-guided browser planning: indexed action space, deterministic local rank first, Jev only for genuine ambiguity. |
| 29 | kosif-jev | Jev closed-set arbitration service: choice / noul / score judgements, asked twice with reversed order, receipts, stability. |
| 30 | kosif-knowledge-atlas | Drive Brain: turns the user's Google Drive books/files into permission-aware, provenance-preserving evidence packs. |
| 31 | kosif-lighting | Lighting direction with computed physics: light_calc (inverse square, EV, ratios, gels, guide numbers), 18 presets, light plans. |
| 32 | kosif-mobile-full-pro-bridge | Full Pro gateway with a mobile-bridge fallback (kosif_mobile_capabilities / kosif_mobile_call). |
| 33 | kosif-mouse | Background-first Windows control with Claude's own synthetic pen pointer: observe/live/find/act, Paint drawing (SVG draw, pixel-exact paint copy). |
| 34 | kosif-omni | Unified front door: classifies tasks into capability families, picks Standard / Council / Full Pro mode, routes to skills and tools, enforces truth rules. |
| 35 | kosif-prompt-master | Prompt writing/fixing/scoring/translating for LLMs and image/video generators, with a lint → test → version pipeline and cross-platform forge. |
| 36 | kosif-release-bridge | Coordinate ChatGPT + GitHub + Cloudflare releases with GitHub as source of truth and live verification. |
| 37 | kosif-runtime-orchestrator | Full Pro state authority: Runtime Controller (immutable accounting/gating) + Runner (leased, resumable jobs, receipts only). |
| 38 | kosif-secure-executor | Execution boundary: one-time request-bound tickets, HMAC hard enforcement vs workflow-binding, bypass detection. |
| 39 | kosif-sheets | Build Excel workbooks and SQLite databases in one call (sheet_build, db, live Excel via COM). |
| 40 | kosif-source-router | ThinkPro routing: 72-app capability mesh, scored tool choice (capability / availability / authority / verification / safety), Jev closed-set choice. |
| 41 | kosif-think-pro | Think Pro 5.3: exhaustive expert/Jev execution, runtime receipts, Einstein synthesis, visual Full Pro, secure execution boundary. |
| 42 | kosif-think | Think-first orchestration: task contracts, live capability inventory, BrowserJev action graphs, evidence-based verification, cost gates. |
| 43 | kosif-video | Video creation/cinematography: story-first pipeline, beat sheets, shot lists, per-shot prompts, keyframe-first continuity, edit plans. |
| 44 | kosif-vision | Measured image analysis: image_analyze.py metrics (EXIF, CCT, palette, sharpness, noise), structured /analyze report, OCR, reverse prompts. |
| 45 | kosif-visual-aesthetics-council | Visual Full Pro department: 12 visual experts (worldbuilder, character, choreography, cinematographer, lighting, colorist, VFX, atmosphere, materials, production design, composition, beauty critic). |
| 46 | kosif-voice | Voice direction: dialect scripts (Egyptian/Gulf/Levantine/Maghrebi), pronunciation memory, performance tags, TTS specs, song briefs. |
| 47 | kosif-web-design | Web design studio: tokens-first, mobile-first, accessible (WCAG), audited pages; design_tokens + web_audit tools. |
| 48 | kosif-whatsapp | Guardrailed WhatsApp sends via the user's own JEV bridge: manual, confirmed, low-volume, idempotent request ids. |

## 4. Tool count corrected — "52 tools" is wrong at this commit

Verified this run against the repo at commit a5d3c64 (not from the README):

- **44 tools at 11.0.0** (2026-10-02) — corroborated by the staged CHANGELOG.md.
- **55 tools in the shipped UI catalog** — `mcp-server/kosif_mcp/ui/catalog.json`
  lists 55 tools across 19 families (reasoning, council, jev, audit, code, web,
  visual, cinema, audio, browser, release, knowledge, evals, research, product,
  atlas, messaging, full_pro, core).
- **48 `@tool(...)` decorator registrations** counted in `mcp-server/kosif_mcp/*.py`
  (tools_core 4, tools_council 7, tools_scripts 11, atlas 7, jev 2, desktop 6,
  office 2, office_live 1, corpus 6, replicate 1, skillengine 1; desktop_native,
  live, cursor_overlay 0). The decorator scan is a lower bound — several catalog
  tools (prompt_forge, light_calc, story_lint, action_gate, ui_ground, …) are
  script-backed and registered with multi-line decorators the scan missed.
- The 48 include 10 desktop-only tools absent from the catalog (6 kosif_mouse_*,
  kosif_excel, kosif_sheet_build, kosif_db, kosif_paint_copy), so the full
  profile is larger than the catalog's 55.
- **"52" matches neither number.** It was presumably the count at an intermediate
  release. Do not cite 52. Cite: "44 at 11.0.0; 55 in the shipped catalog at
  commit a5d3c64".
- Server shape verified from `mcp-server/kosif_mcp/registry.py` and
  `protocol.py`: one `@tool` decorator feeds a single REGISTRY that backs MCP,
  REST and OpenAPI; stdio + HTTP transports share one JSON-RPC dispatcher;
  protocol versions 2025-06-18 / 2025-03-26 / 2024-11-05; minimal JSON-Schema
  validation; resources `kosif://skills/<name>`; 180,000-char result cap.
  `__main__.py` offers `--list-tools`, `--print-openapi`, `--profile
  chatgpt|full`, bearer token via `KOSIF_MCP_TOKEN`.
- **"Deterministic tools" as a class is still unverified** — the word is never
  applied to the tools in the staged CHANGELOG or in the registry code read.
  What is verified is the *discipline*: one tool, one result; receipts;
  validation before execution.

## 5. Drawing — confirmed, and it is Paint automation, not an engine

- `kosif-mouse` SKILL.md documents the drawing surface in detail: SVG-path
  `draw` actions executed with a synthetic pen, shape primitives, bucket-fill
  for solid areas, and `kosif_paint_copy` — redrawing an image in Windows Paint
  pixel by pixel (Pencil 1 px, ~0.6–0.75 s per colour, ~25 min for a 2,650-colour
  85×98 logo; fast palette-reduced mode available).
- `mcp-server/kosif_mcp/replicate.py` (53,609 B) implements the paint-copy tool.
- No vector stroke model, no calligraphy engine, no Arabic-script shaping
  anywhere in the 48 SKILL.md files. The qualified cross-review wording stands:
  "its drawing is Windows Paint automation (pen taps), not a stroke/calligraphy
  engine — no engine code to adopt."

## 6. What was deeply read vs indexed vs blocked

- **Deeply read (SKILL.md read in full):** kosif-omni, kosif-cinema-director,
  kosif-image-studio, kosif-video, kosif-vision, kosif-prompt-master, kosif-mouse,
  kosif-atlas, kosif-cognitive-core, kosif-source-router, kosif-think-pro,
  kosif-expert-council, kosif-council-500, kosif-expert-jev-deliberation,
  kosif-einstein-chief-expert, kosif-runtime-orchestrator, kosif-secure-executor,
  kosif-full-pro-execution-engine, kosif-think, kosif-jev, kosif-visual-aesthetics-council,
  kosif-knowledge-atlas (22 files read in full via the read tool), plus substantial
  body excerpts of the other 16 kosif-* skills and 8 of the 10 atlas-* skills.
  (All 38 kosif-* SKILL.md files were read in full or in substantial part; the
  two longest atlas skills — hledger, requirements-elicitation — were read at
  frontmatter + headings + opening sections, which is enough for their
  one-liners and pattern notes.)
- **Indexed only (not read):** the 30-specialist swarm in `agents/` (known only
  from CHANGELOG 11.5.0/11.6.0 and the skill references to it); `commands/`,
  `edge/`, `tools/`, `chatgpt/`, `claude/`; the Atlas pack contents
  (`atlas_pack.kpack` 43 MB + `atlas_pack.blocks.kpack` 66 MB — listed, never
  opened); `ATLAS_NOTICES.md` (632 KB, never fetched).
- **Blocked:** nothing in this run. Zero HTTP 429s across ~65 GitHub calls
  (1 skills listing, 48 SKILL.md fetches, 3 mcp-server listings, 1 registry,
  3 tool-module scans, 9 more tool-module scans, 3 subdir listings + __main__,
  2 catalog.json fetches, 1 protocol.py fetch). The rate limit has cleared.
- **Not verified:** whether the live Jev service, the hosted MCP endpoint, or
  the WhatsApp bridge actually run (skills describe them; no live call was made).

## 7. Corrected one-line entry for the repo (replaces CAPABILITY_INDEX row 13)

> One Claude/ChatGPT plugin bundling **48 skills** (46 claimed in CHANGELOG
> 11.4.0; two added since) and a stdlib-only MCP server (**44 tools at 11.0.0;
> 55 in the shipped catalog at commit a5d3c64** — "52" is not the count at this
> commit), a 30-specialist swarm, a 500-expert council with Jev arbitration,
> and a 14,708-skill Atlas pack. Its drawing is Windows Paint automation (pen
> taps), not a stroke/calligraphy engine — no engine code to adopt.
> Verdict: INDEX-ONLY (patterns as reference notes only).

## 8. Files written by this run

- `~/workspace/living-pen-build/deep/omni/SUMMARY.md` (this file)
- `~/workspace/living-pen-build/deep/omni/skills-01-10.md`
- `~/workspace/living-pen-build/deep/omni/skills-11-20.md`
- `~/workspace/living-pen-build/deep/omni/skills-21-30.md`
- `~/workspace/living-pen-build/deep/omni/skills-31-40.md`
- `~/workspace/living-pen-build/deep/omni/skills-41-48.md`
- `~/workspace/living-pen-build/deep/omni/PATTERNS.md`
- `~/workspace/living-pen-build/deep/omni/raw/*.SKILL.md` — the 48 fetched
  SKILL.md files (working copies, not deliverables; 210 KB total)
- `~/workspace/living-pen-build/deep/omni/raw/_fetch.log` — fetch record
  (48/48 OK, 0 failures)

No secrets or credentials were copied. No files were pushed to GitHub. Nothing
was written outside `~/workspace/living-pen-build/deep/omni/` (plus the
ephemeral fetch script in /tmp, now finished).
