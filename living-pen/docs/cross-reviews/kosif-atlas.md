# Cross-Review — kosif-atlas (القلم الحي / living-pen build)

- **Repo:** `kosif199022-jpg/kosif-atlas`
- **Date:** 2026-12-02
- **Method:** LOCAL-ONLY — zero GitHub calls, zero network calls. Read on disk:
  `extractor/REPORT.md`, `porter-1..5/MANIFEST.md`, `deep-dive-1..5/DEEP_DIVE.md`,
  `docs/USAGE.md`, `docs/smoke_kosif_atlas.py`, `review/REVIEW.md`,
  `smoke-test/SMOKE_TEST.md`, `smoke-test/test_results.json`.
- **Not present (task-named paths absent):** `docs-tests/` and `skill-docs/*/SKILL_ADAPTATION.md`
  do not exist in this staging dir. The nearest equivalents were read instead:
  `docs/` (USAGE.md + smoke test) and `smoke-test/`. No SKILL_ADAPTATION.md exists
  for this repo, so there is no skill-docs worker output to reconcile.
- **Files ported from the upstream repo: 0.**

## 1. Extractor verdict vs what was actually ported

| Item | Extractor | Reality on disk |
|---|---|---|
| Verdict | **INDEX-ONLY** — searchable reference index; cherry-pick individual licence-compatible skills after review; never bulk-embed, never run scripts unreviewed | **Consistent with what happened: 0 files ported.** No skill folder, index file, script, or template was staged by any porter. The staging tree holds only reports, manifests, and local smoke tests. |
| Repo described | Online mirror/index of ~14,793 third-party Claude/ChatGPT plugin skills; permissive vs `x`-prefixed copyleft split; per-plugin `SOURCE.md`, `NOTICES.md`, `EXCLUDED.md`, `index.json`/`index.csv` | Root listing now confirmed (see §2): 9 files + 4 dirs, matching the README-derived list. Everything below the root (`skills/` contents, `SOURCE.md`, licence split, ~14,793 count) is still README-only and unverified. |
| BLOCKED status | Partial: root listing returned HTTP 429; findings rest on README fetch alone | Superseded in part: the root listing later succeeded repeatedly (see §2). The extractor's caution was correct at the time, but the listing is no longer blocked. |

**Reconciled verdict: INDEX-ONLY — CONFIRMED as the right verdict, with the root listing now VERIFIED and the deeper claims still UNVERIFIED.** Nothing in any worker's output argues for ADOPT (bulk embedding is infeasible at this scale and the content is third-party/unreviewed) or for OUT-OF-SCOPE (a searchable skill index is genuinely relevant to living-pen, even though no single living-pen-relevant skill has yet been named). The porters' outcome — 0 files — is exactly what INDEX-ONLY prescribes at this stage: no vendoring before verification.

## 2. Conflicts between workers — and which side the evidence supports

### (a) Root listing: extractor says 429-blocked; porters + deep-divers say it succeeded — EVIDENCE SUPPORTS THE PORTERS/DEEP-DIVERS
- Extractor: its root-listing call returned HTTP 429, so it treated the top-level structure as unconfirmed.
- Porter-1, -2, -3, -4 each report a successful root listing; deep-dive-1..5 likewise (all citing the same ref `99bb108dff169880dd531359f474a01b73c4b233`).
- All successful listings agree exactly: 9 files (`.gitattributes` 93 B, `EXCLUDED-copyleft.md` 1,267 B, `EXCLUDED.md` 5,109 B, `NOTICES.md` 564,888 B, `README.md` 4,449 B, `index-copyleft.csv` 42,453 B, `index-copyleft.json` 95,184 B, `index.csv` 5,428,429 B, `index.json` 11,274,733 B) and 4 directories (`.github`, `reports`, `skills`, `tools`).
- **Resolution:** the 429 was transient (rate-limit window), not a property of the repo. The root listing is now **VERIFIED** by 9 independent successful listings. Porter-5's root listing failing with 429 is consistent with this — it ran while the limit was still in force — not a contradiction.
- **Consequence:** `review/REVIEW.md` §2 item 2 ("top-level structure UNVERIFIED") and `docs/USAGE.md`'s caveat to the same effect are now **outdated on this one point**. They were correct when written (they predate the porter/deep-dive listings) but should be corrected: the root layout is confirmed; only the contents below the root remain unverified.

### (b) `review/REVIEW.md` says the staging tree holds "only 4 files totalling 16 KB" — STALE, not wrong when written
- That count predates the porter manifests, deep-dives, and smoke-test files. The staging tree now holds 18 files across 13 worker dirs (see file inventory in §5). The review's substantive point — "no bulk copy took place" — remains true and is strengthened: still zero upstream files staged.

### (c) Deep-dive-5 says "Files at root (10 files)" but lists 9 — EVIDENCE SUPPORTS 9
- Deep-dive-5's own enumeration lists 9 files, identical to every other listing. The "10" is a counting slip. All other workers (porter-1..4, deep-dive-1..4) agree on 9. **Count: 9 files.**

### (d) Assignment mismatch — ALL DEEP-DIVERS AGREE, no conflict
- All five deep-dives agree: only 4 top-level directories exist, so assigned slots #5–#10 (deep-dive-1 #6, deep-dive-2 #7, deep-dive-3 #8, deep-dive-4 #9, deep-dive-5 #5/#10) do not exist. Porter-5's slot #10 is likewise out of range (only 9 files). This is an orchestrator partitioning error (assumed a much wider root), not a repo finding. Deep-dive-3's suggestion stands: partition inside `skills/` by alphabetical range instead.

### (e) Porter outcomes — CONSISTENT, no conflict
- Porter-1: #1 `.gitattributes`, #6 `index-copyleft.csv` — both 429.
- Porter-2: #2 `EXCLUDED-copyleft.md`, #7 `index-copyleft.json` — both 429.
- Porter-3: #3 `EXCLUDED.md` 429; #8 `index.csv` TOO-BIG (5,428,429 B > 100 KB).
- Porter-4: #4 `NOTICES.md`, #9 `index.json` — both TOO-BIG (564,888 B; 11,274,733 B). No 429.
- Porter-5: root listing 429; nothing assignable.
- Smoke test independently confirms: every `porter-*/` dir contains only its `MANIFEST.md`; 0 ported, 0 tested, exit 0 (`test_results.json`: tested 0, passed 0, failed 0). No worker contradicts another on any owned file.

### (f) The extractor's `kosif_atlas_search` / `kosif_atlas_read` + `online_url` claim — REVIEWER'S OBJECTION STANDS, unrebutted
- `review/REVIEW.md` §2 item 3 flags these tool names and the `online_url` field as the weakest claim: no local file evidences such tools exist. No porter, deep-diver, or the smoke test mentions or verifies them. **The objection stands.** Do not cite these tool names or `online_url` as fact until demonstrated in a real tool listing or call.

### (g) No other worker disputes the extractor on substance
- `docs/USAGE.md` faithfully restates INDEX-ONLY and the same guardrails; it adds no new verified facts (it says so itself). No worker proposes ADOPT or OUT-OF-SCOPE. The only disagreements are the transient-429 timing issue (a) and the stale/unverified labels (b), both resolved above.

## 3. What is BLOCKED / unverified, and what would verify it

### BLOCKED (rate limit, transient)
- **File fetches for 5 small root files** — `.gitattributes`, `index-copyleft.csv`, `EXCLUDED-copyleft.md`, `index-copyleft.json`, `EXCLUDED.md`: all fetch attempts returned HTTP 429. **To verify:** re-fetch each once after the rate-limit window clears (single calls, no retry loop). All are under the 100 KB limit, so they should then stage cleanly.
- **Deep-dive listings** — `.github`, `reports`, `skills`, `tools`: each listing attempt returned HTTP 429 (deep-dive-1..4). **To verify:** re-list each directory once after the limit clears, then fetch at most 2 small descriptive files per directory.

### UNVERIFIED (never observed, README-only) — in priority order
1. **Skill count ~14,793** — README claim only. **Verify:** fetch `index.json` (11.3 MB) or `index.csv` (5.4 MB) — both exceed the 100 KB porter limit, so this needs an out-of-band fetch/count (e.g. raw-URL download + count, or a paged API read), not a porter fetch.
2. **`skills/` contents and layout** — no skill folder was listed or fetched. **Verify:** list `skills/` (note: ~14k entries may truncate at the GitHub contents API's 1,000-entry limit — prefer the index files per deep-dive-3's suggestion), then sample 2–3 `skills/<pid>-<plugin>/` dirs to confirm `SOURCE.md` / `LICENSE` / nested skill folder structure.
3. **Licence segregation (`x`-prefix copyleft vs permissive)** — README assertion only. **Verify:** sample `SOURCE.md`/`LICENSE` files on both sides; confirm copyleft material is genuinely segregated.
4. **Security-inspection verdicts in `SOURCE.md`** — methodology/coverage unknown; no `SOURCE.md` was read. **Verify:** read 1–2 sample `SOURCE.md` files. Even if present, treat as one signal, not a safety guarantee — per-skill review still required.
5. **`EXCLUDED.md` completeness** — withholding of secrets/over-long paths is a builder-process claim. **Verify:** read `EXCLUDED.md` (5,109 B, fetchable once the limit clears). Absence from it is not proof a skill is clean.
6. **`kosif_atlas_search` / `kosif_atlas_read` tools and `online_url`** — no evidence they exist. **Verify:** demonstrate in a real tool listing/call, or correct REPORT.md/USAGE.md to remove the claim.
7. **Raw `index.json` URL + `main` branch** (`https://raw.githubusercontent.com/kosif199022-jpg/kosif-atlas/main/index.json`) — never fetched. **Verify:** fetch it once; confirm branch, path, and availability.
8. **Any concrete living-pen-relevant skill** — no drawing/animation/writing skill has been identified by name. **Verify:** locate at least one by name in the index, with licence and path — the first real test of the INDEX-ONLY workflow.
9. **Out-of-range slots** — deep-dive slots #5–#10 and porter-5 slot #10 do not exist. **Verify/fix:** re-derive assignments from the confirmed 4-directory / 9-file root (e.g. alphabetical slices inside `skills/`).

### NOT blocked, but limited by design
- **3 root files are TOO-BIG for porter rules** (`index.csv` 5.4 MB, `NOTICES.md` 565 KB, `index.json` 11.3 MB) — correctly skipped, not failures. They need a different retrieval path (see §4), not a porter retry.

## 4. Assembly recommendation for living-pen

**Take nothing vendored from this repo now. Adopt INDEX-ONLY as a reference pointer, not as content.**

Concretely, living-pen should take:

1. **A reference entry only** — the repo URL (`kosif199022-jpg/kosif-atlas`), the (to-be-verified) raw `index.json` URL, and the INDEX-ONLY usage guidance as written in `docs/USAGE.md` (search the index → vet `SOURCE.md` → confirm permissive licence → adopt one skill at a time → never bulk-clone or run unreviewed scripts). No file from kosif-atlas is staged, so there is nothing to assemble, merge, or push.
2. **Nothing else at this stage** — no `skills/` content, no index file, no `tools/`, no `reports/`. Reasons:
   - **0 files were ported** (rate limit + size limits), so there is literally no verified content to take.
   - **Scale rules out bulk adoption** (~14,793 third-party skills, unreviewed line-by-line per the README).
   - **Licence and safety gates are unverified** (segregation, `SOURCE.md` inspection verdicts, `EXCLUDED.md` completeness) — adopting before those checks would import unknown-licence, unvetted third-party code.
   - **No living-pen-relevant skill has been identified yet** — relevance is plausible but undemonstrated; the first adoption must start from a named skill found in the index, not from the corpus as a whole.

**Next steps (in order, after the rate limit clears):**
1. Re-fetch the 5 small 429-blocked root files and re-list `.github`, `reports`, `skills`, `tools` (single calls each).
2. Count the skills from `index.json`/`index.csv` via an out-of-band fetch (they exceed porter size limits).
3. Locate one named drawing/animation/writing skill in the index with its licence and path; vet its `SOURCE.md` and scripts; only then adopt that single skill folder.
4. Correct two stale statements in the existing docs: `review/REVIEW.md` §2 item 2 and `docs/USAGE.md`'s caveat should record that the **root listing is now VERIFIED** (9 files, 4 dirs, ref `99bb108…`); and REPORT.md/USAGE.md should drop or flag the unverified `kosif_atlas_search`/`kosif_atlas_read` + `online_url` claim until demonstrated.
5. Fix the orchestrator partitioning: re-derive deep-dive/porter slots from the confirmed 4-directory root (alphabetical slices inside `skills/`).

**What living-pen must NOT do:** bulk-clone or bulk-embed kosif-atlas; copy any `skills/` content without per-skill review; run any script from it unreviewed; cite the ~14,793 count, the licence split, the security-inspection verdicts, or the `kosif_atlas_search`/`kosif_atlas_read` tool names as established facts.

## 5. Evidence base (local files read)

- `extractor/REPORT.md` — verdict INDEX-ONLY; README-based; root listing 429-blocked at the time.
- `porter-1/MANIFEST.md` — 0 ported; #1, #6 both 429; 3 GitHub calls.
- `porter-2/MANIFEST.md` — 0 ported; #2, #7 both 429.
- `porter-3/MANIFEST.md` — 0 ported; #3 429; #8 `index.csv` TOO-BIG.
- `porter-4/MANIFEST.md` — 0 ported; #4, #9 both TOO-BIG; no 429; 1 call (root listing only).
- `porter-5/MANIFEST.md` — 0 ported; root listing itself 429; #10 out of range.
- `deep-dive-1/DEEP_DIVE.md` — `.github` listing 429; #6 does not exist.
- `deep-dive-2/DEEP_DIVE.md` — `reports` listing 429; #7 does not exist.
- `deep-dive-3/DEEP_DIVE.md` — `skills` listing 429; #8 does not exist; recommends using the index files instead of paging `skills/`.
- `deep-dive-4/DEEP_DIVE.md` — `tools` listing 429; #9 does not exist.
- `deep-dive-5/DEEP_DIVE.md` — no 429; #5/#10 do not exist; contains a "10 files" counting slip vs the 9 actually listed.
- `docs/USAGE.md` — restates INDEX-ONLY + guardrails; adds no new verified facts; caveat about unverified structure now partly outdated (see §2a).
- `review/REVIEW.md` — second-opinion INDEX-ONLY; §2 unverified-claims list largely still valid except the structure item (§2a); its "4 files / 16 KB" staging count is stale.
- `smoke-test/SMOKE_TEST.md` + `test_results.json` — 0 ported, 0 tested, 0 failed, exit 0; confirms porter dirs contain only MANIFEST.md.
- `docs/smoke_kosif_atlas.py` — local staging-hygiene test (report exists, verdict word present, no secret patterns); verifies nothing about the upstream repo.
- Absent: `docs-tests/` and `skill-docs/*/SKILL_ADAPTATION.md` — no such outputs exist for this repo.

No GitHub calls and no network calls were made for this cross-review. Nothing was pushed to GitHub. Nothing was written outside `~/workspace/living-pen-build/stage/kosif-atlas/cross-review/`.
