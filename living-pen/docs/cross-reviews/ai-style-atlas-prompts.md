# Cross-Review — ai-style-atlas-prompts (القلم الحي / living-pen build)

**Repo:** kosif199022-jpg/ai-style-atlas-prompts
**Date:** 2026-12-02
**Method:** LOCAL-ONLY — zero GitHub calls, zero network calls. Read on disk only.
**Files read in full:**
- `extractor/REPORT.md`
- `porter-1/MANIFEST.md`, `porter-2/MANIFEST.md`, `porter-3/MANIFEST.md`, `porter-4/MANIFEST.md`, `porter-5/MANIFEST.md`
- `review/REVIEW.md` (second-opinion reviewer)
- `docs/USAGE.md` and `docs/smoke_ai_style_atlas_prompts.py` (task path `docs-tests/` does not exist; `docs/` is the actual location)
- `smoke-test/SMOKE_TEST.md` and `smoke-test/test_ported.py`

**Paths named in the task that do not exist on disk:** `docs-tests/`, `reviewer/` (actual: `review/`), `deep-dive-*/DEEP_DIVE.md`, `skill-docs/*/SKILL_ADAPTATION.md`. No deep-dive or skill-docs worker ran for this repo, so there is nothing from those stages to reconcile — not a disagreement, a missing input.

## 1. Extractor verdict vs what was actually ported

**Extractor verdict: INDEX-ONLY.** The repo's entire visible content is a one-line README (`# ai-style-atlas-prompts`, 24 bytes) plus a single opaque zip, `ai-style-atlas-prompts-FULL.zip` (2,432,496 bytes, SHA `5d6c13884cd1977267c311bd28ca9d71ddfc2493`). No source code, docs, or file tree is visible, and no file inside the zip was read, so every capability the extractor lists (style-prompt atlas, prompt templates, style taxonomy, prompt-driven rendering reference) is explicitly labelled as inferred from the repo name only and UNVERIFIED.

**What was actually ported: 0 files.** Verified independently with `find porter-* -type f ! -name MANIFEST.md` → 0 results. Each `porter-1` … `porter-5` directory contains only its own `MANIFEST.md`. The ported count is fully consistent with INDEX-ONLY: nothing was adopted, because nothing verifiable was available to adopt. There is no gap between verdict and porting — the porters did not over- or under-port relative to the verdict.

**Why 0, porter by porter (all five manifests agree on the same root listing):**

| Porter | Owned slots | Outcome |
|---|---|---|
| porter-1 | #1, #6 | #1 `README.md` — fetch returned HTTP 429, BLOCKED, stopped at once, no retry. #6 does not exist. 0 ported, 2 of 4 calls used. |
| porter-2 | #2, #7 | #2 zip — TOO-BIG (2,432,496 bytes > 100 KB) and binary, not fetched. #7 does not exist. 0 ported, 1 of 4 calls used. |
| porter-3 | #3, #8 | Both out-of-range / NOT-EXISTENT. 0 ported, 1 of 4 calls used. |
| porter-4 | #4, #9 | Both out-of-range / NOT-PRESENT. 0 ported, 1 of 4 calls used. |
| porter-5 | #5, #10 | Both out-of-range / do not exist. 0 ported, 1 of 4 calls used. |

All five manifests, the extractor report, `docs/USAGE.md`, and the smoke test agree byte-for-byte on the root listing (2 files, same names, same sizes). That cross-file consistency is the strongest evidence in this stage.

## 2. Conflicts between workers — and which side the evidence supports

**No worker disagrees on the verdict.** Extractor: INDEX-ONLY. `docs/USAGE.md`: INDEX-ONLY. Second-opinion reviewer (`review/REVIEW.md`): INDEX-ONLY, explicitly agreeing with the extractor's reasoning. Porters: no verdict of their own, but porting 0 files is the behaviour INDEX-ONLY prescribes. Smoke test: 0 files tested, 0 passed, 0 failed — vacuous, but not contradictory.

**One apparent conflict, reconciled — the HTTP 429:**

- Extractor REPORT.md states: "No 429 / no BLOCKED status" and "2 of 4 GitHub calls used (README.md, root listing)".
- Porter-1 MANIFEST.md states: fetch of #1 `README.md` returned HTTP 429, BLOCKED, 2 of 4 calls used (root listing + README fetch).
- Smoke test confirms porter-1 as the single BLOCKED slot.

**Reconciliation: both can be true at different times; the evidence supports the 429 having happened.** The extractor quotes the README's content (`# ai-style-atlas-prompts`, 24 bytes), so its README read apparently succeeded in its own window. Porter-1's later fetch hit the rate limit, stopped immediately with no retry (correct behaviour), and the smoke test independently records the same 429. Rate-limit state is time-varying, so the extractor's "no 429" is only true for its own call window and must not be read as "the repo is unblocked". The 429 is the better-supported fact about current fetchability: a README fetch failed with 429 after the extractor's read. Consequence: even the trivial README cannot currently be re-fetched on demand, and any follow-up step must expect rate-limiting and budget its calls accordingly.

**No other conflicts.** In particular:
- Zip size (2,432,496 bytes) and SHA (`5d6c13884cd1977267c311bd28ca9d71ddfc2493`) are quoted identically in the extractor report, all five manifests, USAGE.md, and the reviewer — but all of them ultimately derive from the same root-listing reads, so this is consistency, not independent corroboration (see §3).
- No worker claims any capability as verified. The extractor and USAGE.md both fence every capability as UNVERIFIED / name-inferred; the reviewer correctly notes this careful labelling is a strength, not a defect.
- No secrets: the only `ghp_` / `sk-` / `AKIA` matches on disk are the regex literals inside `docs/smoke_ai_style_atlas_prompts.py` itself (the secret-pattern definitions), not live credentials. No live secret was found in any stage file.

**Scope clarification (not a conflict): the two "PASS" claims prove nothing about the repo.**
- `docs/smoke_ai_style_atlas_prompts.py` carries a comment "Test result: PASS (python3 -m unittest, 2026-12-02)" — it only checks that REPORT.md exists, contains a verdict word, and that no live-secret pattern appears in the stage directory. It does not validate any fact about the repo.
- `smoke-test/test_ported.py` ran with exit code 0, but tested 0 files (tested=0, passed=0, failed=0). A vacuous pass.
- The second-opinion reviewer already flags this correctly. Neither PASS should be cited as evidence about the repo's contents.

## 3. What is BLOCKED / unverified, and what would verify it

**BLOCKED:**
- **README re-fetch — BLOCKED (HTTP 429, porter-1).** A live fetch of the 24-byte README failed with 429. Retry only after the rate limit resets, within a fresh call budget, and only if the content is actually needed (it is already quoted by the extractor).
- **Zip fetch — BLOCKED by policy/size, not by rate limit.** At 2,432,496 bytes the zip exceeds the 100 KB porter fetch limit and is binary; porter-2 correctly skipped it without a fetch call. No porter was authorised or able to open it.

**UNVERIFIED (single-sourced or never inspected):**
1. **Zip contents — the decisive gap.** Nothing inside `ai-style-atlas-prompts-FULL.zip` has been read: no file list, no prompt count, no format (JSON/Markdown/text), no categorisation. Every capability claim about this repo rests on its name alone.
2. **Zip size and SHA.** Quoted identically everywhere, but all quotes trace to the same root-listing reads; there is no independent local copy to check against. Re-confirm against the live repo when the zip is eventually fetched.
3. **README content.** Quoted only by the extractor (one-line title). Porter-1's 429 means no second worker independently fetched it.
4. **Call counts / rate-limit status.** "2 of 4", "1 of 4" per worker and "no 429" (extractor) cannot be verified from local files alone; the porter-1 429 shows the limit was in fact hit during this build.
5. **Licensing / attribution / provenance.** README gives none; nothing inside the zip has been checked. Even good-looking contents cannot be adopted without a usable license.
6. **Repo metadata.** Visibility, default branch, and whether the zip has changed since 2026-12-02 are all unconfirmed locally.

**What would verify each item (all require a future authorised step; none was in scope here):**
1. Download `ai-style-atlas-prompts-FULL.zip` via an authorised fetch (outside the 100 KB porter limit), extract it, and list its contents: file names, prompt format, count, categorisation, and any LICENSE / attribution / provenance note.
2. Re-confirm size and SHA against the live root listing at fetch time.
3. Re-fetch README.md after the rate limit resets and compare with the extractor's quote.
4. If the contents are a usable, licensed prompt collection, re-run the extractor, update `extractor/REPORT.md` (verdict may move to ADOPT for selected files), and only then write the integration note in `docs/USAGE.md` as USAGE.md already prescribes. If the zip is empty, corrupt, unrelated, or unlicensed, the verdict should move to OUT-OF-SCOPE (or SKIP-SECRET if secrets turn up inside it — none are known).

## 4. Assembly recommendation for living-pen

**Take NOTHING from this repo into the living-pen build. Index-only.**

- **Record as a pointer only:** repo `kosif199022-jpg/ai-style-atlas-prompts`; sole payload `ai-style-atlas-prompts-FULL.zip` (2,432,496 bytes, SHA `5d6c13884cd1977267c311bd28ca9d71ddfc2493`); README is the one-line title `# ai-style-atlas-prompts`. No files, prompts, code, or style data are imported.
- **Reasons:** (a) the verdict is unanimous across extractor, docs, and second-opinion reviewer — INDEX-ONLY; (b) 0 files were ported, and the only two top-level entries are a trivial README (currently un-fetchable due to 429) and an uninspected 2.4 MB binary zip that exceeds the fetch limit; (c) every capability is name-inferred and unverified — adopting it would mean shipping content nobody has read, with unknown licensing; (d) there is no deep-dive or skill-docs input to add anything further.
- **Do not treat this as OUT-OF-SCOPE either:** the repo name plausibly describes a style-prompt atlas relevant to Living Pen's drawing/painting schools, so the pointer is worth keeping for the future inspection step in §3. OUT-OF-SCOPE would be premature on current evidence.
- **Future gate (single authorised step):** download, extract, and inspect the zip; check license and format; then re-run the extractor and upgrade the verdict only on evidence. Until then, living-pen must not depend on this repo in any way.

## Cross-review verdict

**INDEX-ONLY — reconciled and unanimous.** No files ported (0), no conflicts on the verdict, one reconciled 429 discrepancy (extractor's window vs porter-1's later fetch), and the only open item is the uninspected zip, which gates any future adoption.
