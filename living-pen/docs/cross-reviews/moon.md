# Cross-review — repo moon (kosif199022-jpg/moon)

**Date:** 2026-12-02. **Method:** LOCAL-ONLY — zero GitHub calls, zero network calls.
**Files read on disk** (all under `~/workspace/living-pen-build/stage/moon/`):
- `extractor/REPORT.md`
- `porter-1/` … `porter-5/MANIFEST.md`, plus the two ported files themselves (`porter-3/package.json`, `porter-4/INSTALL.md`)
- `review/REVIEW.md` (reviewer second opinion)
- `docs/USAGE.md`, `docs/smoke_moon.py`
- `smoke-test/SMOKE_TEST.md`, `smoke-test/test_ported.py` (re-run: 2 tested, 2 passed, 0 failed)

**Not present on disk, so nothing to reconcile from them:** no `deep-dive-*/DEEP_DIVE.md`
and no `skill-docs/*/SKILL_ADAPTATION.md` exist for moon; the task's named paths
`docs-tests/*` and `reviewer/*` correspond to the actual `docs/` and `review/` dirs.

## 1. Extractor verdict vs what was actually ported

**Extractor verdict: OUT-OF-SCOPE** — Moon is an Arabic AI Audit Operating System
(trial balance, materiality, ISA 240 journal-entry indicators, reproducible sampling,
evidence linking, ISA 705 opinion path); no drawing, animation, typography, video,
or pen-engine capability for living-pen.

**Actually ported: 2 of 10 top-level files** — `package.json` (porter-3, 892 B) and
`INSTALL.md` (porter-4, 822 B). The other 8 were not ported: 7 blocked by GitHub
HTTP 429 (`.npmrc`, `SECURITY.md`, `.gitignore`, `docker-compose.yml`,
`pnpm-workspace.yaml`, plus porter-5's #5/#10) and 1 skipped as a secret file
(`.env.example`, porter-1 SKIP-SECRET).

**Reconciliation: no contradiction in substance.** The porters' job was mechanical
top-level porting, not adoption, and neither ported file is adoptable code:

- `package.json` describes Moon itself: `"Arabic-first audit operating system
  with deterministic financial engines and human approval gates"`, scripts
  `dev`, `dev:api`, `db:migrate`, `db:seed`, `check` — audit tooling, not a pen engine.
- `INSTALL.md` is Moon's own setup (Node 20, `pnpm dev` on `127.0.0.1:4173`,
  optional `docker compose up -d postgres redis`, `pnpm db:migrate` / `db:seed`,
  health check on `:3001`) — install docs for Moon, not reusable by living-pen.

Both files **corroborate** the out-of-scope verdict rather than challenging it.
The porting effort was therefore wasted work in adoption terms (expected: the
porters ran regardless of the verdict), but harmless — the files are evidence,
not dependencies.

## 2. Conflicts between workers — and which side the evidence supports

### (a) Reviewer "stack details unverified" — now partly superseded by the ported files (evidence supports the extractor)

`review/REVIEW.md` §2 flags the extractor's stack/command details as unverified
because no source file had been read — but the reviewer only read the extractor
report, `USAGE.md`, and `smoke_moon.py`; it never read the porter output. The two
ported files, read in this cross-review, now corroborate the extractor on:

- **Port 4173:** confirmed — `INSTALL.md`: "The local server binds to
  `127.0.0.1:4173` by default."
- **Postgres + Redis via docker compose:** confirmed — `INSTALL.md`:
  `docker compose up -d postgres redis`, plus `db:migrate` / `db:seed`.
- **`pnpm check` composition:** substantially confirmed — `package.json`:
  `"check": "pnpm type-check && pnpm test && pnpm build"`, and
  `"test": "node scripts/validate-static.mjs && pnpm --filter @moon/domain test:unit"`.
  This matches the extractor's outline (TypeScript, unit tests, package builds);
  the "HTML/JS sanity, no secret files" half rests on the unported
  `scripts/validate-static.mjs` and remains unconfirmed.
- **Audit scope:** confirmed — `package.json` description (quoted above).

**Still unverified** (reviewer is right here): the nested structure tree
(`packages/domain` submodules Money/Provenance/Engagement/Evidence/Risk,
`database` migrations/seed, `scripts`, `.github/workflows`, `docs/` contents),
the "complete Arabic RTL browser application" wording ("complete" remains an
overstatement), and whether the code actually implements the claimed engines
vs. describing intent.

### (b) `docs/smoke_moon.py` claims PASS 3/3 — stale; it FAILS on re-run (evidence: the failure is a false positive, but the claim is wrong)

Re-running `python3 docs/smoke_moon.py` now gives `FAILED (failures=1)`:
`test_no_live_secrets` flags `review/REVIEW.md: ghp_` — the reviewer merely
**names** the pattern `ghp_` in prose (§2, discussing the smoke test itself).
That is not a live secret; the scan is naive string matching with no
placeholder/prose distinction. So: no secret exists, but the smoke script's
header comment ("PASS — 3/3 tests passed") is no longer true, and the script
cannot pass as long as any worker file legitimately mentions a pattern string.
The reviewer's own §2 point stands: this smoke test validates no factual claim
about the Moon repo. (The separate `smoke-test/test_ported.py` still passes
2/2 on re-run.)

### (c) Porter-5 "owned files could not be determined" — determinable from the other porters (evidence supports porter-2/porter-3)

Porter-5's root listing returned 429, so it could not name its files (#5, #10).
But porter-2 and porter-3 both list the same 10 top-level files, from which
#5 = `README.md` and #10 = `tsconfig.json`. Not a contradiction — porter-5
correctly reported only what it could see — but the orchestrator does not need
a re-listing to know what porter-5 owned.

### (d) Everything else agrees

- All five porter manifests agree on the same 10 top-level files and on the
  429 sequence (early calls succeeded; later calls failed — the rate limit
  worsened over time; porter-5's root listing itself hit 429).
- `smoke-test/SMOKE_TEST.md` (2 ported, 8 not, reasons per porter) matches all
  five manifests exactly. I verified the ported files independently: sizes
  892 B / 822 B match, and the manifest SHAs match the GitHub blob SHAs
  (blob `blob <len>\0` + content), so the files are verbatim as fetched.
- `docs/USAGE.md` agrees with the extractor's verdict and capabilities — but,
  as the reviewer noted, it is a restatement citing only `REPORT.md`, not an
  independent check. Its "do not import/copy/depend; index-only" guidance is
  correct, but adds no evidence.
- Porter-1's `.env.example` SKIP-SECRET matches the extractor's "never fetched"
  treatment; no secret content was ported or exposed.

## 3. BLOCKED / unverified — and what would verify it

**Blocked (rate limit, HTTP 429, no retries per instructions):** 7 of 10
top-level files unported — `.npmrc`, `SECURITY.md`, `.gitignore`,
`docker-compose.yml`, `pnpm-workspace.yaml`, `README.md`, `tsconfig.json`.
`.env.example` was deliberately skipped (secret file; should be inspected for
secret *patterns* only, never adopted).

**Unverified (no worker established it):**
1. Nested structure and submodule names in the extractor's tree (`public/`,
   `apps/api`, `packages/domain`, `database`, `scripts`, `.github/workflows`,
   `docs/`) — no recursive listing was ever done.
2. Contents/behaviour of `scripts/validate-static.mjs` (the "HTML/JS sanity,
   no secret files" half of the quality gate).
3. Whether any drawing/animation/typography/video/pen-engine code exists
   anywhere in the repo — no keyword search (canvas, SVG drawing, animation,
   font/typography engines) was ever run; the out-of-scope finding rests on
   README-level scope only.
4. Licence, default branch, other branches, and any non-root content that
   could change the assessment.

**What would verify it (after the rate limit resets):** re-attempt the 7
blocked top-level fetches; read full `README.md`; recursive tree listings for
the directories in (1); read `validate-static.mjs` and `docker-compose.yml`;
run the keyword search in (3); confirm licence/branches. None of this is
expected to change the scope verdict — it would close the finding rigorously
and correct/confirm the detail claims in §2(a).

## 4. Assembly recommendation: INDEX-ONLY — living-pen takes nothing

**Take nothing from moon into living-pen.** Reasons:

1. **Unanimous verdict:** extractor, reviewer, and USAGE.md all say
   OUT-OF-SCOPE, and the two ported files corroborate the audit-system scope.
   No drawing, animation, typography, video, or pen-engine code was found or
   ported.
2. **The ported files are not reusable:** `package.json` and `INSTALL.md` are
   Moon's own build/install metadata (its package name, scripts, ports,
   Docker services). Copying either into living-pen would import Moon's
   identity and config, not a capability.
3. **Patterns are not code:** the only legitimately interesting items —
   deterministic client-side computation, Arabic RTL UI layout, provenance
   tracking, a combined `pnpm check`-style quality gate — are design patterns
   to re-implement for pen strokes/media if ever wanted, never to copy from
   audit code. No file needs to move.
4. **Index-only retention is the correct bookkeeping:** keep this staging dir
   (`stage/moon/`) and this REVIEW.md as the record, so the 27-repo audit
   does not re-review moon from scratch. No import, copy, or dependency in
   living-pen.

**Follow-ups for the orchestrator (not blockers for assembly):** the
verification reads in §3, if the detail claims ever matter; and fixing or
retiring `docs/smoke_moon.py`'s naive secret scan (§2b), since it now fails on
its own sibling review file.
