# Cross-review — kosif-tool (living-pen build, "القلم الحي")

- Repo: `kosif199022-jpg/kosif-tool`
- Cross-reviewer: cross-review (local-only; zero GitHub calls, zero network calls)
- Date: 2026-12-02
- Sources read on disk: `extractor/REPORT.md`, `porter-1`–`porter-5/MANIFEST.md`,
  `porter-3/.mcp.json`, `porter-5/AGENTS.md`, `porter-5/README.md`,
  `review/REVIEW.md`, `docs/USAGE.md`, `docs/smoke_kosif_tool.py`,
  `smoke-test/SMOKE_TEST.md`, `smoke-test/test_ported.py`,
  `deep-dive-1`–`deep-dive-5/DEEP_DIVE.md`
- Inputs named in the task that do NOT exist on disk: `docs-tests/` (the actual
  docs-tests material lives at `docs/USAGE.md`, `docs/smoke_kosif_tool.py` and
  `smoke-test/` instead) and `skill-docs/*/SKILL_ADAPTATION.md` (no
  `skill-docs/` directory exists; no skill adaptation was produced for this repo).

## 1. Extractor verdict vs what was actually ported

Extractor verdict: **INDEX-ONLY** — index the motion-style atlas, Arabic
typography/caption playbooks and HTML-to-video render/verify pipeline as
reference; do not import the 314-style atlas or the 5,917-capability
superpowers skill wholesale. The extractor marked itself BLOCKED (partial):
README fetched, root listing failed with HTTP 429, structure taken from the
README only.

What was actually ported: **3 of 17 top-level files** (verified by the
porter manifests and the smoke test, which agree):

| File | Porter | Size | Verified |
|---|---|---|---|
| `.mcp.json` | porter-3 | 159 B | JSON valid; registers read-only MCP server `kosif-superpowers` → `python3 .claude/skills/kosif-superpowers/scripts/kosif_mcp.py` |
| `AGENTS.md` | porter-5 | 5,654 B | git blob SHA matches |
| `README.md` | porter-5 | 16,822 B | git blob SHA matches (after a 4-byte re-fetch correction) |

Reconciliation:

- The ported files are **consistent with INDEX-ONLY, and they do not exceed
  it.** They are reference copies in staging, not an adoption. Nothing from
  `styles/`, `playbooks/`, `catalog/`, `tools/`, `starters/` or
  `.claude/skills/` — i.e. none of the material the verdict is actually about
  — was ever fetched by any worker. The verdict therefore rests on exactly
  the same README-level evidence it started with, plus two corroborating
  root files. No worker produced evidence that would upgrade the verdict to
  ADOPT, and nothing contradicts INDEX-ONLY.
- The two substantive ported files **strengthen the extractor's direction
  while weakening its specific claims' certainty** (see §2):
  - `README.md` corroborates, as documented claims, `render_html.cjs`,
    `verify_video.py`, `words_convert.py` (SRT/VTT/Whisper → `words.json`),
    the −14 LUFS talking-head audio level, the `html-canvas` starter with
    `window.__kosif.seek(t)`, and the per-style `STYLE.json` + `SKILL.md` +
    `BRIEF.md` triple. It does not prove any of them work — no source file
    was read and no tool was run.
  - `AGENTS.md` adds two things the extractor did not mention: an
    owner-approved export standard (1080×1920, 30 fps, H.264 High CRF 17,
    BT.709, audio stream-copied, `+faststart`) and the Black Dragon
    real-media note — "a catalog capability without a reviewed executable
    adapter is a **description**, not a broken process." That caution applies
    directly to living-pen: the atlas's capability claims must not be treated
    as proven implementations.
  - `.mcp.json` is nearly content-free on its own: it points at
    `kosif_mcp.py`, a script that was never fetched. It has no standalone
    value for living-pen.
- The extractor's "BLOCKED (partial)" caveat is now **partly overtaken**:
  porter-1–5 and deep-dives 2–5 all obtained the same root listing
  (17 top-level files, identical names/sizes; ref
  `90099c5ec5aa64ca0774a7f0aeea96ff5abeeb98`), so the top-level file list the
  extractor could not confirm is now confirmed by five independent listings.
  The directory tree (23 top-level directories, deep-dives 2–5) is likewise
  confirmed as a listing. What remains unconfirmed is everything *inside*
  those directories and files.

## 2. Conflicts between workers — and which side the evidence supports

1. **Extractor: root listing failed (429) vs porters/deep-dives: root listing
   succeeded.** Not a real contradiction. The 429 is time-varying: the
   extractor ran while the limit was hit; later workers got through. The
   evidence supports the later workers — five manifests plus three deep
   dives reproduce the identical 17-file listing, so the root listing is
   established. The extractor's structural claims that came from the README
   are now listing-confirmed at the top level only.
2. **Style count: "314" vs "289" (extractor hedged "289–314"; reviewer
   flagged it as unexplained).** Resolved in favour of *both workers being
   faithful to a self-contradictory source*: the ported `README.md` itself
   contains both numbers — the stats banner says **314 styles**, the atlas
   table row says **289 styles** (and "5,917 capabilities" in the table vs
   "5,800+" in the body). The extractor did not invent the range; the README
   is internally inconsistent. Which number is correct is still unresolved.
   A plausible hypothesis (314 total entries vs 289 with the full
   SKILL/STYLE/BRIEF triple) is only a hypothesis — it needs a count of
   `styles/` and `catalog/styles.json` to settle.
3. **Reviewer: "proven render path / proven format" is overstated (USAGE.md
   and REPORT.md) vs extractor/USAGE.md wording.** The reviewer is right.
   The ported README and AGENTS.md document the commands
   (`render_html.cjs --in/--out/--preview/--audio`, `verify_video.py
   --aspect/--fps/--duration/--audio`) but contain no run, test result, or
   sample output. "Described", not "proven". Nothing any worker fetched
   executes or tests the pipeline.
4. **Deep-dive-1: root listing failed vs deep-dives 2–5: root listing
   succeeded.** Same timing effect as (1); no contradiction. Deep-dive-1
   fetched nothing and identified no directories; deep-dives 2–5 enumerated
   the same 23 directories.
5. **Smoke-test counts vs porter manifests.** No conflict: smoke test
   (3 files, 3/3 PASS) matches porter-3 (1) + porter-5 (2) exactly, and its
   blocked/unassigned accounting matches the manifests. But the smoke test
   validates only existence, UTF-8/JSON validity and absence of live-secret
   patterns — as the reviewer notes, it validates none of the factual claims.
   Its "PASS" must not be read as endorsement of any capability claim.
6. **USAGE.md vs REPORT.md.** No conflict; USAGE.md is explicitly derived
   only from REPORT.md and carries an honest source note repeating the
   BLOCKED caveat. It adds no independently verified fact. Its "How to use"
   steps (copy a rule into living-pen's own style table, mirror the pipeline
   shape, do not vendor `styles/`) are sound *as a plan*, but they
   presuppose the unverified file/format claims.
7. **Porter-1's manifest vs porter-2/4's.** Porter-1 lists its blocked files
   as "not fetched" with "files skipped: none recorded"; porter-2/4 list the
   same situation under "skipped — BLOCKED". Cosmetic wording only; all
   agree 0 files ported and 429 was the cause.

No worker disagreed with the INDEX-ONLY verdict itself. The reviewer
(`review/REVIEW.md`) agrees with it provisionally, with the same reasoning
(wholesale import disproportionate; evidence README-only). This cross-review
concurs.

## 3. What is BLOCKED / unverified, and what would verify it

### BLOCKED — HTTP 429 (7 owned files never fetched)

| File | Porter | Size (from listing) |
|---|---|---|
| `.gitattributes` | porter-1 | 77 B |
| `CAPABILITIES.md` | porter-1 | 41,929 B |
| `.gitignore` | porter-2 | 424 B |
| `CLAUDE.md` | porter-2 | 28,693 B |
| `KOSIF_SUPERPOWERS_ENVIRONMENT_REPORT.md` | porter-3 | 15,621 B |
| `.nojekyll` | porter-4 | 0 B |
| `LICENSE` | porter-4 | 1,409 B |

`LICENSE` matters most: reuse terms for the atlas are unverified until it is
read. `CAPABILITIES.md` and `CLAUDE.md` matter next (they are the
self-model the README tells agents to read first).

### Never assigned — 7 top-level files owned by no porter slot

`STYLE_INDEX.md` (248,305 B — over the 100 KB fetch limit, needs a partial /
range read, not a whole fetch), `THIRD_PARTY_NOTICES.md` (10,901 B),
`index.html`, `llms.txt`, `package.json`, `robots.txt`, `sitemap.xml`.

### Deep dives — all 5 BLOCKED, 0 files fetched

Owned directories never listed: `.github`, `fonts` (DD2); `apps`, `history`
(DD3); `catalog`, `jobs` (DD4); `daily-report`, `playbooks` (DD5); DD1 never
got the root listing so its directories (#1, #6) were never even identified.
The 23 top-level directories are confirmed to *exist*; their contents are
entirely unknown. In particular `playbooks/` (the Arabic typography / audio
sync / render-pipeline playbooks the verdict wants to index) and `styles/`,
`tools/`, `catalog/`, `starters/`, `fonts/` were never entered.

### Unverified claims (what would verify each)

1. **Counts** (314 vs 289 styles; 268 PromptsMotion refs; 46 base styles;
   311 briefs; 19 playbooks; 225 creators; 5,917 capabilities; 90+ tools) —
   count `styles/` entries and records in `catalog/*.json`; read
   `catalog/SCHEMA.md`. Resolves the 314/289 split.
2. **Per-style triple** (`STYLE.json` + `SKILL.md` + `BRIEF.md` for every
   style) — sample ≥3 styles end-to-end; a universal claim over ~300 items
   cannot rest on a README.
3. **Tool sources** — read `tools/render_html.cjs`,
   `tools/words_convert.py`, `tools/verify_video.py` (confirm −14 LUFS gate,
   `words.json` schema, Playwright/ffmpeg use), `tools/kosif.py`,
   `validate.py`, `check_originality.py`. Then, ideally, run
   `words_convert.py` on a sample SRT and `verify_video.py` on a sample MP4.
4. **Licences / provenance** — read repo `LICENSE`, `fonts/kosif-jumuah/`
   OFL text, `THIRD_PARTY_NOTICES.md`, and the status of the 268
   PromptsMotion references (derivative vs original, reuse terms). Until
   then, "reusable with credit" is unverified.
5. **Starters and skills** — confirm `starters/html-canvas/` (incl.
   `window.__kosif.seek(t)`), `starters/remotion/`, and the
   `.claude/skills/` set (superpowers, talking-head-reels, editorial-film-edit).
6. **Repo health/size** — size, last activity, CI status, any passing tests
   or sample outputs for the render pipeline.

To verify: one retry round after the rate limit clears — sequential calls
with delays (parallel calls coincided with the 429s), re-fetch the 7 blocked
files, assign slots for files #11–#17 (partial read for `STYLE_INDEX.md`),
re-run the 5 deep dives, then sample-read the §3 items above. Re-run
`smoke-test/test_ported.py` after any retry.

## 4. Assembly recommendation for living-pen

**Reconciled verdict: INDEX-ONLY (provisional). Take nothing verbatim into
living-pen yet; index it as reference.**

Concretely, living-pen should take from this repo:

1. **Index entries (pointers, not files)** for the three patterns the
   evidence actually supports as *documented* (not proven):
   - Word-level Arabic caption timing via a `words.json` format
     (`words_convert.py`, SRT/VTT/Whisper → `words.json`) and the Arabic
     typography playbook — the closest match to living-pen's Arabic-first
     lyric work.
   - Deterministic HTML/Canvas-to-video render shape (`render_html.cjs`,
     Playwright + ffmpeg, preview frames, audio mux) and the delivery gate
     (`verify_video.py`: aspect / fps / duration / −14 LUFS) — adopt the
     *shape* in living-pen's own renderer/QA, not the tooling.
   - The motion-style taxonomy (`STYLE.json` metadata + `SKILL.md` rules +
     `BRIEF.md`) as a lookup reference for durations/easings/transitions;
     copy individual rules with credit into living-pen's own style table.
   - The export standard from `AGENTS.md` (1080×1920, 30 fps, H.264 High
     CRF 17, BT.709, `+faststart`) as a candidate delivery baseline, to be
     confirmed against living-pen's own needs.
2. **The two ported root files as staging reference only** (`porter-5/
   README.md`, `porter-5/AGENTS.md`): they are the verified-on-disk source
   for the index entries above. Do not copy them into living-pen; link to
   the staging copies until the retry round lands.
3. **Nothing else.** Do NOT take `.mcp.json` (points at an unfetched
   script), the `kosif-superpowers` skill / MCP server (5,917 capabilities
   is an order of magnitude beyond living-pen's scope and unverified), the
   `styles/` atlas, the Remotion starter, or any `tools/` code — none of it
   was read, and wholesale import would bloat living-pen and couple it to
   an unverified snapshot of another repo's Playwright/ffmpeg/Remotion
   stack. Do NOT treat any count, file, or capability as confirmed until
   the §3 retry round completes; if that round contradicts the README
   (missing tools, different counts, restrictive licence), revisit this
   verdict — OUT-OF-SCOPE for the PromptsMotion-derived material would
   become possible if its reuse terms forbid it.

## 5. Notes for the orchestrator

- Cross-review found no fabrication, but one genuine source defect: the
  README contradicts itself (314 vs 289 styles; 5,917 vs 5,800+
  capabilities). The extractor faithfully reproduced it; the reviewer
  correctly flagged it; it is now traced to the source file.
- The 429 rate limit is the single cause of nearly all gaps: 7 files
  blocked, 5 deep dives blocked, 7 files never assigned. A spaced,
  sequential retry round is the highest-value next step for this repo.
- No `skill-docs/` adaptation exists for kosif-tool; if the build expects
  one per repo, it needs to be commissioned (or explicitly waived — the
  INDEX-ONLY verdict does not require one).
