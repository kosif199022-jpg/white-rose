# Cross-review — kosif-omni (for living-pen / القلم الحي)

- **Repo:** kosif199022-jpg/kosif-omni
- **Commit examined (all workers agree):** `a5d3c64dd85c60164c436f3ac6248a9cd411cc86`
- **Reviewer:** cross-review (local-only; zero GitHub calls, zero network calls)
- **Date:** 2026-12-02
- **Staging dir:** `~/workspace/living-pen-build/stage/kosif-omni/`
- **Files read:** `extractor/REPORT.md`, `porter-1/`–`porter-5/MANIFEST.md` (+ the 3 ported files on disk), `review/REVIEW.md`, `docs/USAGE.md`, `docs/smoke_kosif_omni.py`, `smoke-test/SMOKE_TEST.md` + `test_ported.py`, `deep-dive-1/`–`deep-dive-5/DEEP_DIVE.md`, all 46 `skill-docs/skill-*/SKILL_ADAPTATION.md`.
- **Note on the task brief:** it named `stage/kosif-omni/docs-tests/*` and `stage/kosif-omni/reviewer/*`; those paths do not exist. The actual equivalents are `docs/` + `smoke-test/` and `review/REVIEW.md`. Nothing was missed — the contents match those names.

## Reconciled verdict

**INDEX-ONLY — with two corrections to the extractor's wording.**

Living-pen should take **no code** from kosif-omni. It should take only
reference patterns (skill-pack shape, MCP tool-exposure shape, Atlas
inspect/vendor shape, multi-agent review loop, host-adaptive design rules),
plus one idea worth noting (pixel-proof render verification — see §4).
The extractor's verdict direction is right, but its load-bearing negative
claim — "no drawing, calligraphy, or animation engine of its own" — is
**overstated**, and its "52 deterministic tools" count is **still
unverified** (see §1–§2). Neither correction changes the verdict, for the
reasons in §4.

## 1. Extractor's verdict vs what was actually ported

### What was actually ported: 3 of 12 top-level files

Verified on disk (sizes match the manifests; the manifest SHAs are git
blob hashes — `git hash-object` reproduces all three exactly, so the
"SHA" labels are consistent once understood as blob hashes, not SHA-256):

| File | Porter | Size | Status |
| --- | --- | --- | --- |
| `.app.json` | porter-1 | 7,599 B | Ported verbatim, smoke PASS |
| `CHANGELOG.md` | porter-1 | 34,312 B | Ported verbatim, smoke PASS |
| `mcp.json` | porter-5 | 233 B | Ported verbatim, smoke PASS |

Not ported (9 of 12):

- **Blocked by HTTP 429 (6):** `.gitattributes`, `INSTALL.ar.md` (porter-2);
  `.gitignore`, `README.md` (porter-3); `.mcp.json`, `THIRD_PARTY_NOTICES.md`
  (porter-4). All three porters stopped at once on the first 429, no retries —
  correct per instructions.
- **Too big (1):** `ATLAS_NOTICES.md` (632,173 B > 100 KB limit, porter-5) —
  never fetched, not even summarised.
- **Unassigned (2):** `plugin.json` (2,081 B) and `tmp-test-kosif.txt` (4 B).
  Porter slots 1–5 cover root entries #1–#10 only, so #11–#12 had no owner.
  This is a **coverage gap in the build plan, not a porter failure** — and it
  matters, because `plugin.json` is arguably the single most relevant file
  for living-pen's packaging pattern.

Nothing else was ported: no `skills/`, `mcp-server/`, `agents/`,
`commands/`, `modules/`, `tools/`, `edge/`, `chatgpt/` or `claude/` content
exists anywhere in staging. All 5 deep-dives and all 46 skill-docs workers
are BLOCKED (see §3).

### The ported CHANGELOG is the most important staged file — and the extractor never used it

The extractor states its sources as "README.md + root directory listing
(2 GitHub API calls)". `README.md` itself was **never ported** (porter-3,
blocked by 429), so the extractor's only staged source is not even in the
staging area to check. But porter-1's verbatim `CHANGELOG.md` (releases
11.0.0–11.11.0, 2026-10-02–2026-10-06) is staged, and it independently
corroborates most of the extractor's claims — while contradicting one:

**Corroborated by CHANGELOG (verbatim staged file, not just the report):**

- **46 built-in skills** — 11.4.0: "Candidates: the 46 built-in skills…".
- **30-specialist Swarm** — 11.5.0 ("30 specialist sub-agents in `agents/`,
  generated… by `tools/gen_swarm_agents.py`") and 11.6.0 (personas in
  `tools/swarm_personas.py`; "All 30 tool sets differ").
- **14,708-skill Atlas pack** — 11.3.0: pack in `mcp-server/kosif_mcp/data/`
  as `atlas_pack.kpack` (43 MB) + `atlas_pack.blocks.kpack` (66 MB),
  "3,635 plugins and 14,708 skills"; 11.3.1: public mirror "14,708 skills
  and 67,023 files". The apparent rival figure **14,793** (11.4.0, edge D1
  "all 14,793 public-mirror skills") is reconciled: 14,708 + 85 copyleft
  skills (11.3.1: "Copyleft: 85 skills…") = 14,793. Not a conflict.
- **Atlas precomputed safety inspection** — 11.2.0: `kosif_atlas_inspect` is
  a static check (MCP servers, hook commands, scripts, binaries, code scan)
  with verdicts READ_ONLY_OK / REVIEW_BEFORE_INSTALL / DO_NOT_INSTALL,
  "It executes nothing"; 11.3.0: the pack carries "inspection reports" and
  `kosif_atlas_inspect` works offline on precomputed reports. The
  extractor's "precomputed safety inspection" is therefore substantially
  corroborated, not merely asserted.
- **Stdlib-only MCP server** — 11.0.0: "MCP server (stdio + HTTP, standard
  library only)… REST + OpenAPI facade, path sandbox". Corroborated.
- **File paths the reviewer questioned** — `tools/swarm_personas.py`,
  `tools/swarm_skillpacks.json`, `tools/gen_swarm_agents.py`,
  `tools/gen_swarm_skillpacks.py`, `kosif_mcp/atlas.py`, `tools/build.py`,
  `mcp-server/kosif_mcp/data/*.kpack` all appear in CHANGELOG entries.
  The reviewer's provenance question (how did a README + root listing yield
  sub-paths?) stands, but the paths themselves check out against this
  second source.
- **Image/cinema/video skills exist** — 11.0.0 names `kosif-cinema-director`;
  11.5.0 lists Swarm specialists "cinema director, image prompt engineer,
  video producer"; 11.1.0 names `kosif_prompt_forge` and
  `kosif_image_prompt_lint`. The overlap with living-pen's media surface is
  real at the skill-name level, though no SKILL.md was ever read (see §3).

**NOT corroborated by CHANGELOG — still unverified:**

- **"52 deterministic tools."** The string "52" appears nowhere in
  CHANGELOG. The only tool count in a verbatim staged file is **44 tools**
  at 11.0.0 (2026-10-02, first unified release). 52 at the examined commit
  is plausible — Mouse (+5 tools, 11.8.0), Sheets, Atlas (+7 tools, 11.2.0)
  and other additions post-date 11.0.0 — but the count was never verified
  against a tool registry, and the staged evidence literally says 44 at an
  earlier release. Do not cite "52" as fact.
- **"Deterministic" as a property of the tools.** CHANGELOG uses
  "deterministic" only for the swarm-skillpack build
  (`tools/gen_swarm_skillpacks.py` builds `swarm_skillpacks.json`
  "(deterministic)"), a Jev fallback ranking, and "one deterministic
  timeline" in a video method. It never calls the MCP tools deterministic
  as a class. Unverified.
- **WhatsApp bridge "guarded", Genius Council "working" loop, "proven
  pattern".** No staged file demonstrates these behaviours; CHANGELOG
  11.0.0 does confirm the WhatsApp bridge was merged in ("the JEV WhatsApp
  bridge") and Genius Council tooling exists, but "guarded"/"working"/
  "proven" remain evaluative claims without a run or code excerpt.

**Contradicted by CHANGELOG:**

- **"No drawing, calligraphy, or animation engine of its own."** CHANGELOG
  11.11.0 documents **`kosif_paint_copy`** (`kosif_mcp/replicate.py`):
  redrawing an image in Windows Paint "by hand, pixel-exact, with proof" —
  Pencil 1 px, one pen tap per pixel, pixel-by-pixel canvas check with
  repair passes until nothing differs, claimed 100% match (8,330/8,330
  pixels on an 85×98 logo with 2,650 colours). 11.8.0/11.10.0 document
  KOSIF Mouse `draw` (SVG path data, shapes, polylines, "Drawing planned
  locally"). 11.4.1 documents a **`kosif-video` pipeline** (frame, beat
  sheet, shot list, VO script) that produced a 10 s Arabic educational
  animation (water cycle, 1920×1080, 30 fps) using Atlas animation skills
  (`hyperframes`, `remotion-*`, `gsap`) as reference. This is drawing and
  animation capability in the repo's own release notes. The extractor's
  blanket negative claim is therefore **wrong as stated**.
  - *Qualification that saves the verdict:* what CHANGELOG shows is
    **Windows desktop automation that drives Paint with pen taps** (slow:
    ~0.60 s per colour change, ~27 minutes for 2,650 colours; Windows-only,
    UIA-dependent), plus a video *planning/routing* pipeline that leans on
    third-party Atlas skills — not a vector stroke model, not a calligraphy
    engine, and no Arabic-script calligraphy anywhere in the staged
    material. It is adjacent to living-pen's interests, not a substitute
    for its qalam engine. INDEX-ONLY still holds; the reason is now
    "its drawing is Paint automation, not a stroke/calligraphy engine",
    not "it has no drawing".

### What the 3 ported files are actually worth to living-pen

- **`CHANGELOG.md`** — the only ported file with real assembly value, as
  *evidence/reference* (staged copy): it is the source for the
  corroborations and the Paint/video findings above. Keep staged; do not
  copy into living-pen as a file.
- **`.app.json`** — a host manifest of 70+ third-party app/connector IDs
  (github, google-drive, figma, canva, adobe, runway, openart, …) under
  kosif's IDs. No living-pen value as-is; copying it would wire living-pen
  to kosif's connector registrations. Index-only.
- **`mcp.json`** — points at a *remote hosted* endpoint
  (`https://kosif-think-mcp.kosif199022.workers.dev/mcp/v0.22.3`). Not the
  local stdlib server the extractor describes; a remote dependency.
  Do not take as-is. At most, note the versioned-endpoint pattern
  (11.1.1: endpoint moved `/mcp/v0.18.8` → `/mcp/v0.22.3`).

## 2. Conflicts between workers

| # | Disagreement | Evidence supports |
| --- | --- | --- |
| 1 | **Extractor (confident, counts as fact) vs reviewer (counts unverified).** Extractor presents 46 / 52 / 30 / 14,708, stdlib-only, deterministic, Atlas safety inspection as established fact from "README + root listing". Reviewer says the stated sources cannot establish them and no quotations are given. | **Reviewer on provenance; extractor mostly right on substance.** The reviewer's provenance objection is valid — the report gives no citations and its stated sources are thin. But the staged CHANGELOG (which the reviewer never saw) independently corroborates 46, 30, 14,708, stdlib-only, Atlas inspection, and the file paths. So the reviewer's blanket "unverified" is now partly outdated — *except* for "52 tools" and "deterministic tools", where the reviewer remains right (see §1: staged evidence says 44 at 11.0.0, and "deterministic" is never applied to the tools). |
| 2 | **Reviewer: "nothing describes a drawing/calligraphy engine" vs CHANGELOG.** Reviewer §1: "Nothing in REPORT.md or USAGE.md describes a drawing/calligraphy engine, stroke model, or animation pipeline." | **CHANGELOG, against the reviewer — within limits.** The reviewer is correct about the two files it reviewed, but its scope was only REPORT.md + USAGE.md (+ the docs smoke script). Across the staged corpus, CHANGELOG 11.11.0/11.8.0/11.4.1 *does* describe pen-drawing in Paint and a video pipeline. The reviewer's conclusion ("no drawing engine") is therefore an artefact of its narrow scope, not a finding about the repo. The qualification in §1 still stands: Paint automation ≠ calligraphy/stroke engine. |
| 3 | **Extractor "no drawing engine" vs porter-1's CHANGELOG.** Same point from the other side: the extractor's verdict rests on a negative claim that a file ported by its own build contradicts. | **CHANGELOG.** The extractor either did not read CHANGELOG (its sources say README + root listing only) or read past 11.11.0. Either way, the negative claim must be corrected to the qualified form in §1. |
| 4 | **"52 tools" (extractor, deep-dive headers, USAGE.md) vs "44 tools" (CHANGELOG 11.0.0).** | **Neither, as a statement about the examined commit.** 44 is a dated fact (11.0.0, 2026-10-02); 52 is a claim about a later commit with no staged registry to count. Both can be true at different times. The honest statement is: "44 at 11.0.0; 52 claimed at commit a5d3c64, unverified — needs a registry count." |
| 5 | **14,708 vs 14,793 Atlas skills (CHANGELOG 11.3.1/11.3.0 vs 11.4.0).** | **Both — reconciled.** 14,708 embedded + 85 copyleft = 14,793 total in the edge D1. No worker flagged this; it is not a conflict once the copyleft line is read. |
| 6 | **Smoke-test: "All 5 porter slots in range" vs "2 files unassigned".** SMOKE_TEST.md says all slots were in range, then notes `plugin.json` and `tmp-test-kosif.txt` are "owned by no porter slot". | **Both true; the tension is a plan gap.** Slots 1–5 cover entries #1–#10 correctly, but the 12-entry listing needs 6 slots. The smoke test reports this accurately — it is not a porter error, but assembly must not assume "3 of 12 ported, rest blocked": 2 of the 9 unported were never attempted. |
| 7 | **Root listings: porters vs deep-dives.** All 5 porter manifests list the same 12 top-level files with identical sizes; deep-dive-1 and deep-dive-5 list the same 11 top-level directories in the same order. | **Agreement — no conflict.** The root listing is the one fact every worker that got one agrees on. It is the most reliable staged evidence. |
| 8 | **Deep-dive headers repeat "46 skills, 52-tool MCP" as fact.** All five DEEP_DIVE.md files carry these numbers in their headers. | **Not independent evidence.** They repeat the task brief, not a finding — all five dives were blocked before reading any skill or tool. They must not be cited as corroboration of the counts. |
| 9 | **Manifest SHAs vs on-disk files.** Manifests list SHAs (e.g. `b02c493b…` for `.app.json`) that do not match SHA-256 of the staged files. | **No conflict — different hash.** All three match `git hash-object` (blob SHA-1) exactly. The manifests simply never say which hash they use. Verified, not a fidelity problem. |

No worker disagrees with any other on the **verdict direction**: extractor
INDEX-ONLY, reviewer INDEX-ONLY, USAGE.md INDEX-ONLY, deep-dives (where
they venture a view) pattern-only, skill-docs (no view — all blocked).
The disagreements are about *evidence and wording*, not about the outcome.

## 3. What is BLOCKED / unverified, and what would verify it

### Blocked work (all HTTP 429, no retries — correctly stopped)

- **Porters (6 files):** `.gitattributes`, `INSTALL.ar.md`, `.gitignore`,
  `README.md`, `.mcp.json`, `THIRD_PARTY_NOTICES.md`. Most consequential:
  **`README.md`** (the extractor's own cited source — never staged, so its
  claims cannot be checked) and **`THIRD_PARTY_NOTICES.md`** (attribution
  for the 10 curated third-party skills; needed if living-pen borrows the
  Atlas vendoring pattern).
- **Deep-dives (5/5):** deep-dive-2/3/4 failed at the root listing itself
  (owned dirs never identified in their own runs); deep-dive-1 got the root
  listing but its `.claude-plugin` and `commands` listings 429'd;
  deep-dive-5 got the root listing but its `claude` and `skills` listings
  429'd. From the two successful root listings the owned dirs can be
  inferred (DD2: `.codex-plugin`, `edge`; DD3: `agents`, `mcp-server`;
  DD4: `chatgpt`, `modules`), but **no directory below root was ever
  listed**. The most important directories for living-pen — `skills/` and
  `mcp-server/` — were never entered.
- **Skill-docs (46/46):** every `SKILL_ADAPTATION.md` is BLOCKED; **zero
  skill names identified, zero SKILL.md files fetched, zero adaptations
  written**. Two failure modes: root listing succeeded then `skills/`
  listing 429'd, or the root listing itself 429'd. Net result is identical:
  no per-skill evidence exists for any of the 46 skills, including the
  image/prompt and cinema skills the extractor cites as relevant.
- **Too big, never attempted:** `ATLAS_NOTICES.md` (632,173 B). Needs a
  summary/index approach, not a verbatim fetch.
- **Never assigned:** `plugin.json`, `tmp-test-kosif.txt` (see §1).

### Unverified claims (even after this cross-review)

1. **52 tools** — needs a count from the `mcp-server/` tool registry at
   commit a5d3c64 (and reconciliation with 44 at 11.0.0).
2. **"Deterministic" tools** — needs reading tool implementations/registry.
3. **"No calligraphy engine"** (the qualified remainder of the negative
   claim) — needs a search of `skills/`, `mcp-server/`, `modules/` and
   `tools/` for Arabic-script / calligraphy / stroke-model code. The
   Paint/video findings narrow this to "no calligraphy engine *found in
   staged material*", not a proven absence.
4. **Image/prompt and cinema skill contents** — needs `skills/` listing +
   reading the actual SKILL.md files (names unknown until the listing
   succeeds).
5. **WhatsApp bridge "guarded", council/verifier/red-team as a working
   loop, "proven pattern"** — needs code reads and/or a run.
6. **Extractor's source statement** — needs reconciliation: did the
   extractor read more than "README + root listing"? The detail in REPORT.md
   (sub-paths, counts) plus CHANGELOG's corroboration suggests either a
   fuller read or a very detailed README; either way the report should have
   cited its sources.
7. **Commit currency** — no staged worker records the retrieval date of
   commit a5d3c64 against the repo's head; CHANGELOG's latest entry is
   11.11.0 (2026-10-06).

### What verification needs (re-run after the rate limit resets)

A fresh quota window, then in order: (a) root listing to confirm the
commit is still head; (b) `skills/` listing — enumerate all 46 names,
then read the image/prompt, cinema and video SKILL.md files;
(c) `mcp-server/` listing + tool-registry count (44 vs 52) + import scan
for stdlib-only; (d) fetch `README.md`, `plugin.json`, `.mcp.json`,
`THIRD_PARTY_NOTICES.md`, `INSTALL.ar.md`; (e) read
`kosif_mcp/replicate.py` and the Mouse `draw` implementation to scope the
Paint/video capability precisely; (f) summarise (do not verbatim-fetch)
`ATLAS_NOTICES.md`; (g) search for calligraphy/Arabic-script code.
The smoke tests as written (`docs/smoke_kosif_omni.py`, 3/3 PASS;
`smoke-test/test_ported.py`, 3/3 PASS) check only file existence,
UTF-8/JSON validity and secret patterns — they verify **no factual claim**
about kosif-omni and must not be cited as evidence for counts or
capabilities. (The docs smoke test's own header says 3/3 PASS 2026-12-02;
that is accurate for what it checks.)

## 4. Assembly recommendation — what living-pen should take

**Take: index-only + corrected reference notes. Take no files verbatim
into living-pen's code.**

| Take? | Item | Reason |
| --- | --- | --- |
| **NO** | Any kosif-omni code (`mcp-server/`, `skills/`, `tools/`, `agents/`, Paint/Mouse automation) | Out of scope as a dependency; its drawing is Windows Paint automation (slow, UIA-brittle, ~0.6 s/colour), not a stroke/calligraphy engine; its video is a planning/routing pipeline over third-party Atlas skills, not a renderer. |
| **NO, as-is** | Ported `.app.json` | Kosif's own connector/app IDs (70+ third-party apps). Copying it would wire living-pen to kosif's registrations. |
| **NO, as-is** | Ported `mcp.json` | Points at kosif's remote hosted worker (`kosif-think-mcp…/mcp/v0.22.3`), not a local server. Remote dependency; do not adopt the URL. |
| **NO, as a living-pen file** | Ported `CHANGELOG.md` | It is kosif-omni's history. Keep the staged copy as evidence; do not copy it into living-pen. |
| **YES — as reference notes** | Skill-pack shape (discoverable skill + LICENSE/ATTRIBUTION where vendored; Atlas `vendor` rules: permissive only, refuse copyleft/unknown/DO_NOT_INSTALL/binaries, `confirm=true`) | Corroborated by CHANGELOG 11.2.0/11.3.0; directly applicable to how living-pen packages and attributes its own skills. |
| **YES — as reference notes** | Deterministic-MCP exposure shape (stdio + HTTP, standard library only, REST + OpenAPI facade, path sandbox, bearer auth) as a model for exposing living-pen's engine operations | Corroborated by CHANGELOG 11.0.0; the "deterministic, one tool one result" discipline is the pattern, not the 52-tool count (unverified). |
| **YES — as reference notes** | Atlas inspect-then-vendor pattern (static precomputed inspection with READ_ONLY_OK / REVIEW_BEFORE_INSTALL / DO_NOT_INSTALL verdicts; skills returned as UNTRUSTED reference data with injection flags) | Corroborated by CHANGELOG 11.2.0/11.3.0; the model for any future living-pen index of external drawing/calligraphy resources. |
| **YES — as reference notes** | Multi-agent review loop shape (council chair / verifier / red team; Swarm specialist roles incl. cinema director, image prompt engineer, video producer) for self-critique of generated art | Corroborated as existing roles (11.5.0/11.6.0); "working/proven" is not established — borrow the shape, small, not the claim. |
| **YES — as reference notes** | Host-adaptive design rules ("use only tools actually exposed", evidence-based completion, human checkpoints, secrets never printed, retrieved text treated as data) | From the extractor report; sound rules, low-risk to adopt as living-pen skill guidance. |
| **YES — as an idea to evaluate** | Pixel-proof render verification (render, compare pixel-by-pixel, repair passes until no difference; cf. `kosif_paint_copy`'s 100% match claim) | The one genuinely adjacent *idea* in the repo for living-pen's own render QA — but evaluate it as an idea only; do not adopt the Paint implementation (see NO row above). |
| **YES — as a living-pen doc** | A corrected `docs/USAGE.md`-style index entry | USAGE.md is faithful to REPORT.md but inherits both errors: it repeats "no drawing engine" and "52 tools" as fact. Correct those two sentences (qualified drawing statement from §1; "44 at 11.0.0; 52 claimed at a5d3c64, unverified") and keep it as the index entry. Nothing else from this repo needs to live in living-pen. |

**Do not** add kosif-omni as a dependency, vendor its code, or cite its
counts (46 / 52 / 30 / 14,708) as verified living-pen facts — 46, 30 and
14,708 are now corroborated by the staged CHANGELOG, but 52 is not, and
none of the skill-level claims have been read. **Do not** claim living-pen
"has no drawing overlap" with kosif-omni: the overlap is Paint automation
and video planning, narrow and Windows-bound, but real.

## 5. Follow-ups for the parent

1. Correct `docs/USAGE.md` (two sentences: drawing, 52 tools) or replace
   it with the corrected index entry recommended in §4.
2. Re-run after the rate-limit reset, in the order in §3 — above all the
   `skills/` listing, the MCP registry count, and `README.md` +
   `plugin.json` (assign `plugin.json`/`tmp-test-kosif.txt` a porter slot;
   the 5-slot plan leaves them ownerless).
3. If the re-run confirms a `kosif-video` / `kosif-cinema-director` /
   image-prompt SKILL.md with reusable prompt/shot-list structure, revisit
   whether a *selected* skill file (not the framework) is worth indexing —
   that is the only plausible upgrade from INDEX-ONLY, and it needs the
   skill read first.
4. Nothing was pushed to GitHub; nothing was written outside
   `stage/kosif-omni/cross-review/`.
