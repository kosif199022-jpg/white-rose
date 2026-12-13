# Cross-review — fastify-motion-bro (kosif199022-jpg/fastify-motion-bro)

**Repo:** kosif199022-jpg/fastify-motion-bro
**Date:** 2026-12-02
**Method:** LOCAL-ONLY. Zero GitHub calls, zero network calls. Read on disk only:
`extractor/REPORT.md`, `porter-1..5/MANIFEST.md`, `docs/USAGE.md`,
`docs/smoke_fastify_motion_bro.py`, `review/REVIEW.md`,
`smoke-test/SMOKE_TEST.md` + `test_ported.py`, `deep-dive-1..5/DEEP_DIVE.md`,
and the ported files themselves (sizes / `git hash-object` re-checked).
No push to GitHub. Nothing written outside this staging dir.

**Path-note:** the task named `docs-tests/*`, `reviewer/*`, and
`skill-docs/*/SKILL_ADAPTATION.md`. None of those paths exist on disk.
The actual equivalents are `docs/`, `review/REVIEW.md`, and `smoke-test/`;
there are **no skill-adaptation files at all** for this repo. This review
covers what actually exists.

## 1. Extractor verdict vs what was actually ported

| Claim | Evidence on disk | Finding |
|---|---|---|
| Extractor verdict: **ADOPT** — adopt Native Canvas engine (`web/motion.js`), intake→storyboard pipeline (`scripts/cli.mjs`, `scripts/planner.mjs`), browser preview (`web/player.js`), Chromium+FFmpeg export/QA (`scripts/render.py`, `scripts/qa.py`); index 7 production profiles + Viral Editorial 3D as prompt templates only | Extractor header itself says **BLOCKED (partial)**: README fetched, root listing returned HTTP 429, so structure came from the README's structure table only. No source file was ever fetched or read. | **Verdict overstated. The ADOPT target was never ported or verified.** |
| Top-level root: 9 files | All five porter manifests agree exactly: `.env.example` (101 B), `.gitignore` (296 B), `AGENTS.md` (6004 B), `CLAUDE.md` (474 B), `GEMINI.md` (307 B), `LICENSE` (827 B), `README.md` (12119 B), `package.json` (369 B), `requirements-render.txt` (20 B); ref `cb7fbd2502e38f0c536c2be2e119e85663ec5995`. Deep-dives 1, 4, 5 confirm the same root listing; 12 top-level directories (`.agents`, `.claude`, `.github`, `assets`, `docs`, `examples`, `project`, `projects`, `scripts`, `skills`, `tests`, `web`). | Root inventory is consistent and trustworthy. |
| Files actually ported: **5 of 9** | Verified on disk (size + `git hash-object` match the manifests exactly): porter-2 `.gitignore` (296 B, `d0303b21…`), `README.md` (12119 B, `6883f445…`); porter-4 `CLAUDE.md` (474 B, `7fe44b3b…`), `requirements-render.txt` (20 B, `46799977…`); porter-5 `GEMINI.md` (307 B, `161977bc…`). Smoke test (`smoke-test/`, 5 pass / 0 fail) independently confirms the same discovered set, no missing files, no extras. | **5 ported, all verified verbatim. None of them is engine code.** |
| Files not ported: 4 of 9 | `.env.example` — SKIP-SECRET (correctly not ported; porter-1). `LICENSE`, `AGENTS.md`, `package.json` — all BLOCKED by HTTP 429 (porter-1, porter-3). | The single most important missing file is `AGENTS.md` (6004 B): both ported entry points (`CLAUDE.md`, `GEMINI.md`) say "Read `AGENTS.md`…" first, so they are dangling pointers without it. `LICENSE` is also unported, so licence terms are unverified. |
| Engine / skill / profile code ported | **Zero.** Porters owned top-level files only. Every substantive file the extractor's ADOPT rests on lives in subdirectories (`web/`, `scripts/`, `skills/`, `.agents/`, `docs/`, `examples/`) — and every deep dive covering those directories was blocked (see §3). | The gap between verdict and evidence is total for the adopted items: ADOPT names 6+ files, 0 were fetched. |

## 2. Conflicts between workers — and which side the evidence supports

1. **Extractor ADOPT vs reviewer UNVERIFIED (`review/REVIEW.md`). — Evidence supports the reviewer.**
   The reviewer agrees with the extractor's *direction* (repo looks in-scope on README evidence; scoping discipline is good — profiles are prompt/JSON generators only, remotion/hyperframes/kosif and word-level voice alignment are documented recommendations, not working integrations) but downgrades ADOPT to **UNVERIFIED (ADOPT-leaning, pending verification)** because no code was read. That is correct: "directly reusable" / "a proven export/QA pattern" cannot be asserted from a README alone. The extractor's own header ("BLOCKED (partial)") concedes the basis for the downgrade.
2. **`docs/USAGE.md` repeats ADOPT but marks every path UNVERIFIED. — Internally inconsistent; reviewer is right to flag it.**
   USAGE.md is the most honest about uncertainty per-path (step 1 is "confirm the structure first"), yet it keeps the unqualified ADOPT verdict and "How to use" steps 2–5 tell living-pen to port/vendor `web/motion.js`, `render.py` + `qa.py`, etc. Those steps must not be acted on until step 1 is done. Treat USAGE.md as a *plan pending verification*, not an adoption record.
3. **Rate-limit timing: porter-2/4/5 succeeded, porter-1/3 and all deep dives hit HTTP 429. — Not a real disagreement.**
   Porter-2, -4, -5 report no 429 (3, 3, and 2 calls respectively); porter-1 (LICENSE fetch) and porter-3 (AGENTS.md, package.json fetches) hit 429; deep-dive-2 and -3 hit 429 on the root listing itself, deep-dive-1/4/5 got the root listing then hit 429 on subdirectory listings. This is consistent with a rate limit that bit mid-run, not with contradictory claims. All workers correctly stopped at once with no retries.
4. **Porter-5 "file #10 does not exist." — Correct, no conflict.**
   Only 9 top-level files exist; the 10th slot is out of range. Agreed by all manifests.
5. **Smoke tests vs manifests. — No conflict.**
   `smoke-test/` (5 files, 5 pass) and `docs/smoke_fastify_motion_bro.py` (3 tests, PASS per its header: report exists, verdict word present, no live-secret patterns) agree with the manifests exactly. Both test only the local staging files; neither verifies any GitHub content, and the reviewer correctly notes that limit.
6. **Deep dives on what the subdirectories contain. — No conflict, uniformly blocked.**
   Deep-dive-1 (`.agents`, `examples`), -4 (`assets`, `scripts`), -5 (`docs`, `skills`) each got the root listing but 429 on both owned listings; -2 and -3 never got the root listing. All five explicitly refuse to infer contents from directory names. Deep-dive-5's "provisional" guesses are labelled unverified guesswork, not findings — correctly so.

No worker contradicts another on any verifiable fact. The only substantive disagreement is verdict strength (ADOPT vs UNVERIFIED), resolved in favour of UNVERIFIED.

## 3. What is BLOCKED / unverified, and what would verify it

**Blocked by HTTP 429 (needs a re-run after the rate limit clears):**
- Top-level files: `LICENSE`, `AGENTS.md`, `package.json` (porter-1, porter-3).
- All 12 top-level directories, unlisted and unfetched: `.agents` (incl. `.agents/skills/fastify-motion-bro/SKILL.md`, the core production protocol), `.claude`, `.github`, `assets`, `docs` (incl. `PROFILE_CATALOG.md`, `SOURCE_AUDIT.md`, `VIRAL-EDITORIAL-DNA.md`, `ENGINE_ROUTER.md`), `examples`, `project`, `projects`, `scripts` (`cli.mjs`, `planner.mjs`, `render.py`, `qa.py`), `skills` (7 production profiles + viral-editorial), `tests`, `web` (`motion.js`, `player.js`).

**Unverified (README-derived only, never read as code):**
- Everything the ADOPT verdict rests on: Native Canvas engine behaviour (time-based drawing, Arabic/RTL shaping, frame-rate independence), intake/planning logic, preview controls, Chromium+FFmpeg export invocation and dependencies, QA report contents, v0.3 version claim, preview URL `http://127.0.0.1:4173`, 5 scenes × 6 s / 9:16 Viral Editorial 3D, the 7-profile list and their prompt-only nature, and the negative claims (no working remotion/hyperframes/kosif integration, no automatic word-level voice alignment).
- Licence terms (LICENSE unfetched) and runtime requirements (`package.json` unfetched; only `requirements-render.txt` — one line, `playwright>=1.48,<2` — was ported).

**What would verify it (in order):**
1. Wait for the GitHub/MCP rate limit to reset, then re-run the root listing to confirm the tree.
2. Re-fetch the 3 blocked top-level files (`AGENTS.md` first — it is the entry point everything else references — then `LICENSE`, `package.json`).
3. List the owned subdirectories and fetch the code the verdict depends on, smallest first: `web/motion.js`, `web/player.js`, `scripts/render.py`, `scripts/qa.py`, `scripts/cli.mjs`, `scripts/planner.mjs`, `.agents/skills/fastify-motion-bro/SKILL.md`.
4. Confirm the profile systems are prompt/JSON-only (`skills/` + `docs/PROFILE_CATALOG.md`) and check `docs/SOURCE_AUDIT.md` for the present/available/deferred split and licence status.
5. Re-run both smoke tests after re-extraction so the UNVERIFIED marks can be lifted or corrected.
6. If 429 persists, consider the alternative deep-dive-1 suggested — a shallow `git clone`, if permitted — rather than more MCP calls in a retry loop.

**Secrets check:** no secrets, tokens, `.env` contents, keys, or credentials were fetched, opened, or copied by any worker; `.env.example` was correctly skipped as SKIP-SECRET. No push was made by any worker.

## 4. Assembly recommendation for living-pen

**Reconciled verdict: INDEX-ONLY (ADOPT-leaning, UNVERIFIED) — do not vendor engine code from this repo yet.**

- **Take now (index-only):** the 5 ported root files as documentation/reference — principally `README.md` (the full Arabic-first studio description, structure table, profile catalog summary, and the explicit "recommendations, not integrations" disclaimers) plus `CLAUDE.md` / `GEMINI.md` as entry-point pointers (dangling until `AGENTS.md` arrives), `.gitignore` as a trivial ignore-list reference, and `requirements-render.txt` as a single dependency hint (`playwright>=1.48,<2`). Record the *pattern* in the living-pen index — one-round intake → editable storyboard/plan → browser preview → export only after explicit approval → QA report; Native Canvas time-based rendering; Chromium + FFmpeg H.264/MP4 export — as a design reference drawn from the README, explicitly marked UNVERIFIED.
- **Do NOT take now:** no engine, script, skill, or profile code — none was ported, so there is nothing to take, and the README alone does not justify vendoring `web/motion.js`, `scripts/*`, `skills/*`, or `.agents/skills/*`. Do not wire the 7 production profiles or Viral Editorial 3D to any generation service on this repo's authority; they are prompt/plan generators per the README, and that too is unverified.
- **Why index-only and not nothing:** the README evidence is internally consistent, topically in-scope for living-pen (Arabic-first, code-driven motion, approval-gated export), and the extractor's scoping discipline was sound. There is genuine signal worth keeping as an index entry. But "nothing" would also be defensible; index-only is chosen because the cost of keeping a README-derived index entry is nil and the pattern is directly relevant to living-pen's motion/rendering work.
- **Why not ADOPT / selected files:** ADOPT requires code-verified reusability, which does not exist — 0 of the 6+ named engine files were fetched, `AGENTS.md` (the file every entry point defers to) is missing, and the licence is unverified. "Selected files" would mean only the 5 trivial root files, which contain no reusable engine; calling that an adoption would mislead the assembler.
- **Next step for assembly:** after the §3 verification re-run, upgrade this to ADOPT (selected files: `web/motion.js`, `web/player.js`, `scripts/render.py`, `scripts/qa.py`, intake/planning scripts, and the skill/protocol docs) only if the code matches the README claims and the licence permits it; otherwise downgrade to NOTHING or keep INDEX-ONLY.
