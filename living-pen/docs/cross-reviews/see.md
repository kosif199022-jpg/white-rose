# Cross-review — repo `see` (kosif199022-jpg/see)

Cross-reviewer: subagent, LOCAL-ONLY. Zero GitHub calls, zero network calls.
Date: 2026-12-02. Staging dir: `~/workspace/living-pen-build/stage/see/`

## Sources read on disk

- `extractor/REPORT.md` — present
- `porter-1/MANIFEST.md`, `porter-2/MANIFEST.md`, `porter-3/MANIFEST.md`,
  `porter-4/MANIFEST.md`, `porter-5/MANIFEST.md` — all present
- `porter-1/README.md` — the one ported file (3,896 bytes)
- `review/REVIEW.md` (second-opinion reviewer) — present
- `docs/USAGE.md` and `docs/smoke_see.py` — present
- `smoke-test/SMOKE_TEST.md` and `smoke-test/test_ported.py` — present
- **Absent (named in the task, not on disk):** `docs-tests/*`,
  `deep-dive-*/DEEP_DIVE.md`, `skill-docs/*/SKILL_ADAPTATION.md`. No
  deep-dive or skill-adaptation worker output exists for this repo, so there
  is nothing from those workers to reconcile.

## 1. Extractor verdict vs what was actually ported

Extractor verdict: **OUT-OF-SCOPE** — SEE is a traceable, AI-assisted
financial audit operating system (Arabic RTL five-workspace audit UI backed
by a Cloudflare Worker with R2 evidence storage and D1 metadata), with no
drawing, animation, stroke, painting, typography, or media-production
capability for the Living Pen engine.

What was actually ported: **1 file of 2 top-level files** — `README.md`
(3,896 bytes, porter-1). `package.json` (588 bytes, porter-2's slot) was
**not** ported (see §3). The five porters only owned top-level FILE entries;
the directories `.github/`, `apps/`, `docs/`, `packages/`, `tests/` were
owned by no porter and **no code from them was staged at all**.

Reconciliation:

- The verdict and the porting are consistent in outcome but the porting
  does **not** independently prove the verdict: the only staged file is the
  README, and the verdict's capability claims about `apps/` and `packages/`
  rest entirely on the extractor's own GitHub reads.
- Partial local corroboration exists from the ported README itself, checked
  by this reviewer: it states "Phase A — unified governed pilot", that the
  Phase A Council "does **not** call an external model provider" and cannot
  approve materiality / post entries / issue an audit opinion / lock the
  archive, and "Current Worker target:
  `https://see-audit.kosif199022.workers.dev`". These match the extractor's
  report and support its description. The README's principles ("Evidence
  before conclusion", "No silent mutation of approved records", "Full
  provenance and version tracking") also match the governance/provenance
  bullet.
- The git blob SHA in porter-1's manifest (`b17724853afcac7303fc44355d83cb37ec5e72a0`)
  was re-verified locally (`git hash-object` on the staged file returns the
  same value), so the ported README is verbatim. The smoke test's "1 passed,
  0 failed" is therefore sound as far as it goes.
- No staged file contradicts the OUT-OF-SCOPE verdict, and nothing staged
  suggests any drawing/animation capability exists in this repo.

## 2. Conflicts between workers — and which side the evidence supports

There is **no substantive disagreement on the verdict**: extractor
(OUT-OF-SCOPE), second-opinion reviewer (agrees, OUT-OF-SCOPE), and
`docs/USAGE.md` (OUT-OF-SCOPE, "do not import, vendor, or depend on `see`")
all agree. Two lesser points need reconciling:

### (a) Rate-limit status: extractor says no 429; porter-2 and porter-5 say 429

- Extractor: "GitHub calls used: 2 of 4 allowed; no HTTP 429 encountered
  (not BLOCKED)."
- Porter-2: root listing OK, then fetch of `package.json` returned HTTP 429.
- Porter-5: its very first call (root listing) returned HTTP 429.
- Porter-1, porter-3, porter-4: no 429 encountered.

**Evidence supports both, at different times.** The 429s are
time-windowed/intermittent, not a contradiction: the extractor ran before
the limit was hit, porter-1/3/4 slipped through, and porter-2/5 hit it.
The consequence is real, not the disagreement: `package.json` is the one
top-level file still missing from staging (see §3).

### (b) Root listing agreement

All five porters and the extractor agree the repo root has exactly 2
top-level files (`README.md` 3,896 bytes, `package.json` 588 bytes) plus
directories `.github`, `apps`, `docs`, `packages`, `tests`. Porter-5 could
not list the root itself (429 on its first call) but its manifest's
inference that slots #5/#10 are out of range is consistent with the other
four listings. No conflict.

### (c) USAGE.md is not independent corroboration

The second-opinion reviewer correctly notes that `docs/USAGE.md` states its
source is the extractor REPORT.md, so its agreement with the extractor is
one observation repeated, not two. This reviewer concurs. The genuinely
independent checks are: the ported README text (corroborates Phase A, the
AI Council limits, and the Worker URL) and the smoke test (verifies the
staged file's integrity, not the repo).

## 3. What is BLOCKED / unverified, and what would verify it

**BLOCKED:**

- `package.json` — not ported. Porter-2's fetch returned HTTP 429 and it
  stopped with no retry, per instructions. One retry after the rate limit
  clears (a single `get_file_contents` for `package.json`) would close this.
  Low value: it is almost certainly just the npm workspace root manifest,
  but it is the only missing top-level file.

**Unverified (not disproven):**

- Everything about the repo below the top level: the extractor's claims
  about `apps/@see/cloudflare`, `packages/`, `.github/` workflows, `docs/`,
  and `tests/` have **no file/line citations, no commit SHA, no tree
  snapshot** in staging, and no code from those directories was ported.
  The reviewer's §3 gap list stands: a later reader cannot trace any
  capability bullet to code without re-reading the repo.
- The extractor's "2 of 4 calls, no 429" has no call log in staging.
- The smoke tests (`smoke_see.py`, `test_ported.py`) only check staging
  files, not the GitHub repo itself.
- No secrets check of the repo itself was done locally (only of staging
  files); the extractor reports none were fetched/copied.

**What would verify it (after the rate limit resets):**

1. Re-fetch `package.json` (porter-2 retry) to complete the top-level set.
2. Confirm repo exists at `kosif199022-jpg/see`, default branch, current
   commit SHA; list `apps/`, `packages/`, `.github/` to confirm the
   reported structure.
3. Skim `apps/` and `packages/` for any hidden drawing/animation/media code
   (canvas/SVG/typography/rendering) that would change the verdict — the
   current verdict assumes none exists, but no file listing was supplied.
4. Record file/line citations for the capability bullets (or at least the
   key files behind them) so OUT-OF-SCOPE is traceable.
5. Confirm no secrets/credentials in the repo itself.

Note: even if all of the above were confirmed as stated, the verdict would
still be OUT-OF-SCOPE — the repo as described is an audit platform, and
none of its capabilities is a Living Pen capability. Verification is a
traceability matter, not a verdict-changer.

## 4. Assembly recommendation: INDEX-ONLY, take nothing

**Recommendation: index-only. Living-pen should take no files, no code,
no assets, and no dependency from `see`.**

Reasons:

- Unanimous verdict across extractor, second-opinion reviewer, and usage
  doc: OUT-OF-SCOPE. No drawing, animation, stroke, painting, typography,
  or media-production capability is claimed by any worker, and the one
  ported file (README) corroborates the audit-platform description.
- The only reusable items anyone identified are **non-code precedents**:
  the append-only audit-event / provenance pattern (recorded revisions,
  guarded transitions, no silent mutation of approved records) and the
  Arabic RTL five-workspace layout as a UI reference. Both are to be
  re-implemented in living-pen's own terms if ever needed, never copied as
  code — so there is nothing to vendor or import.
- The staged material is thin (1 of 2 top-level files; no code staged),
  so there is not even a complete file set to take; and the missing
  `package.json` is a workspace manifest of an audit platform, not a
  living-pen input.
- Assembly action: record an index entry for `kosif199022-jpg/see` with
  verdict OUT-OF-SCOPE, the one-line description, the deployed Worker
  target (for reference only, not a dependency), and a pointer to
  `stage/see/extractor/REPORT.md` plus this REVIEW.md. If a future
  living-pen feature needs audit-style provenance for generated artwork,
  revisit the extractor report first; otherwise leave this repo indexed
  only.

## Files ported (count)

**1 file ported in total** (excluding MANIFEST.md files): `README.md`
(3,896 bytes, porter-1). `package.json` outstanding (BLOCKED, HTTP 429).
No other files were ported by any worker; directories were out of scope
for all five porters.
