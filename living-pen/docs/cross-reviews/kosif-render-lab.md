# kosif-render-lab — Cross-Review (reconciliation)

**Repo:** kosif199022-jpg/kosif-render-lab
**Target build:** kosif199022-jpg/living-pen ("القلم الحي")
**Cross-reviewer:** local-only, ZERO GitHub calls, no network calls
**Date:** 2026-12-02
**Sources read on disk (all under `stage/kosif-render-lab/`):**
`extractor/REPORT.md`; `porter-1/MANIFEST.md` + `porter-1/README.md`;
`porter-2/`, `porter-3/`, `porter-4/`, `porter-5/MANIFEST.md`;
`docs/USAGE.md`, `docs/smoke_kosif_render_lab.py`;
`review/REVIEW.md`; `deep-dive-1/` … `deep-dive-5/DEEP_DIVE.md`;
`smoke-test/SMOKE_TEST.md`, `smoke-test/test_ported.py`.
**Paths named in the task that do not exist:** `docs-tests/` and
`skill-docs/*/SKILL_ADAPTATION.md` — no such directories/files are staged.
Their functional equivalents are `docs/` (usage doc + smoke script) and
`review/REVIEW.md` (second-opinion review). No skill-adaptation document
exists for this repo.

## 1. Extractor verdict vs what was actually ported

**Extractor verdict: INDEX-ONLY.** A render-infrastructure test bench
(parallel frame-range rendering on GitHub Actions runners, lossless join,
gated result, manually triggered `kosif-render` workflow) — a pipeline
pattern worth indexing, not a library to adopt. No drawing/animation
engine of its own.

**Actually ported: 1 file total** (excluding MANIFESTs):

| File | Size | Source SHA (git blob) | Porter |
| --- | --- | --- | --- |
| `porter-1/README.md` | 199 bytes | `dc7d11121d009fdbeacb655c78016ccd6237155b` | porter-1 |

- Porter-1: slot #1 ported (README.md, verbatim); slot #6 out of range.
- Porter-2 (#2, #7), porter-3 (#3, #8), porter-4 (#4, #9): 0 files —
  only 1 top-level file exists in the repo root, so all owned slots are
  out of range. All three agree on the root listing
  (`.github/`, `README.md` 199 bytes, `scripts/`).
- Porter-5 (#5, #10): 0 files — BLOCKED, root listing returned HTTP 429.

**Reconciliation: the ported evidence is consistent with INDEX-ONLY and
narrower than the extractor's claim set.** The single ported file is the
whole adoptable surface at the repo root, and it is documentation only —
there is no code file at the top level to adopt, so ADOPT was never on
the table. Nothing ported contradicts the verdict; nothing ported
supports going beyond it.

**New check by this cross-review (resolves the reviewer's main worry):**
`review/REVIEW.md` §2 complained the extractor never quoted the 199-byte
README, so its four capability claims could not be checked from the
staged files. That gap is now closed by reading the ported file itself.
The verbatim README reads:

> `# kosif-render-lab`
> `Private test bench: one KOSIF composition rendered across several
> GitHub Actions runners (frame ranges), joined losslessly, gated.`
> `Run: Actions → kosif-render → Run workflow.`

All four extractor claims (one KOSIF composition; several Actions
runners split by frame ranges; joined losslessly; gated) **and** the
workflow name (`kosif-render`) and manual trigger (`Run workflow`) are
stated in the README itself. The claims are therefore verified against
the source, not merely plausible. The extractor's failure was
presentation (not quoting the source in REPORT.md), not substance.
I also verified the ported file's git blob SHA
(`git hash-object` = `dc7d1112…`, matching porter-1's MANIFEST), so the
ported copy is byte-identical to what the porter fetched.

**What the ported file does NOT verify:** the *mechanism* behind the
claims — the workflow file, the join command, and the gate criteria all
live in the unread `.github/` and `scripts/` directories. "Losslessly"
and "gated" remain README assertions, not inspected implementations.

## 2. Conflicts between workers — and which side the evidence supports

There is **no disagreement on the verdict**: extractor, `docs/USAGE.md`,
and `review/REVIEW.md` all say INDEX-ONLY. Porters state no verdict.
Deep-dives state no competing verdict (their conclusions are "unknown"
or "nothing assessed"). The conflicts are narrower, and all resolve in
favour of the same picture:

1. **HTTP 429: intermittent, not universal (timing, not contradiction).**
   Porter-5, deep-dives 1–3, deep-dive-5 (calls 2–3) and the extractor
   (follow-up calls) hit HTTP 429; porters 1–4 and deep-dive-4 did not,
   and deep-dive-5's own first call succeeded. Evidence supports a
   transient, time-varying rate limit: the same root-listing call
   succeeds or fails depending on when it runs. No worker is wrong;
   the 429s are real but not a property of the repo.
2. **Deep-dive-5 vs porter-1 on the README.** Deep-dive-5 says "the root
   README.md (199 bytes) was not fetched … its content is unknown."
   That was true for deep-dive-5's own run, but as a repo-level claim it
   is superseded: porter-1 **did** fetch it, and this cross-review
   verified its contents and SHA above. Porter-1's side is supported.
   The same applies to deep-dives 1–3 ("contents unknown") — true for
   their runs, now partially superseded for the README only.
3. **"No engine code of its own" (extractor) vs "unknown" (deep-dives).**
   The reviewer already flagged this: the extractor's claim is inferred
   from the root listing alone, since `scripts/` was never read. The
   deep-dives' "unknown" is the accurate position for `scripts/`;
   the extractor's phrasing is overstated. Correct statement: "no engine
   code visible at the repo root; `scripts/` contents unknown."
   Evidence supports the reviewer/deep-dives here.
4. **Hedging drift between REPORT.md and USAGE.md (reviewer §2).**
   Confirmed: REPORT.md hedges ("suggest[s] a tested concat/assembly
   step", `.github/` "presumably" holds the workflow); USAGE.md restates
   the same points as flat capabilities while only labelling the section
   "UNVERIFIED". The reviewer is right; the drift is real but does not
   change the verdict. (Note: the README verbatim text above now grounds
   the *claims*, but the *implementation* hedges — join command, gate
   criteria — still apply.)
5. **Trigger type.** "Manually triggered via Actions → Run workflow"
   is now confirmed as a README statement, but the workflow trigger
   (`workflow_dispatch` vs other) is still unverified because the
   workflow file was never read. Reviewer's caution stands.
6. **Smoke-test claims.** `docs/smoke_kosif_render_lab.py` header
   claimed "PASS (run 2026-12-02, 3 tests, OK)"; the reviewer explicitly
   did not re-run it. This cross-review re-ran both smoke tests locally
   (no network): `docs/smoke_kosif_render_lab.py` → **3 tests, OK,
   exit 0**; `smoke-test/test_ported.py` → **1 file, PASS, exit 0**.
   Both recorded results are now independently confirmed. No conflict
   remains on this point.

## 3. What is BLOCKED / unverified, and what would verify it

**BLOCKED (rate limit, transient):**
- Extractor follow-ups: listing `.github/` and `scripts/` → HTTP 429.
- Porter-5: root listing → HTTP 429 (slots #5/#10 never identified).
- Deep-dives 1, 2, 3: root listing → HTTP 429 (no directories covered).
- Deep-dive-5: listing `.github/` and `scripts/` → HTTP 429.
- Deep-dive-4 was **not** blocked; it confirmed the root listing and
  that owned dirs #4/#9 do not exist (only 2 top-level dirs:
  `.github`, `scripts` — commit
  `1e0b9d9a692da26aadadfcbc843043459d67e498`).

**UNVERIFIED (never read by any worker):**
- `.github/` contents — the `kosif-render` workflow file itself:
  workflow name, trigger type, matrix/strategy for frame ranges,
  runner OS, gate step. (Assumed path
  `.github/workflows/kosif-render.yml` — unconfirmed.)
- `scripts/` contents — the join command (ffmpeg concat vs re-encode;
  "lossless" hinges on this), the gate criteria (what is checked, what
  fails the run), and whether any reusable engine/drawing code hides
  there. This is the one item that could change the verdict.
- The KOSIF composition itself: embedded in the repo, fetched from
  elsewhere, or parameterized? Decides whether the pattern is portable
  or hard-wired to one composition.

**What would verify it (after the GitHub rate limit clears, re-run
with fresh calls — no retries were permitted during the 429s):**
1. List `.github/` and read the workflow file; record trigger,
   frame-range matrix, runners, join and gate steps verbatim.
2. List `scripts/` and read the scripts; record the join command and
   gate criteria verbatim; check for any engine/drawing code.
3. Re-run porter-5 (slots #5/#10) and deep-dives 1–3, 5 from a fresh
   root listing — their owned slots are empty at the top level, so
   re-assignment to `.github`/`scripts` (as deep-dive-4 suggests) would
   be more useful than re-running empty slots.
4. Quote the README verbatim in REPORT.md (done here in §1, but the
   report itself should carry it) and re-run both smoke tests, recording
   the fresh result.
5. If step 2 finds reusable engine code, revisit the verdict; if it
   confirms a test-bench-only layout, the verdict stands as final.

## 4. Assembly recommendation for living-pen

**Take: INDEX-ONLY — the pattern, not the files. Port the 1 file as a
reference, adopt no code.**

- **Index** the pipeline pattern for living-pen's heavy-animation render
  pipeline: split a composition into frame ranges, render ranges in
  parallel on multiple runners/jobs, join losslessly (no re-encode),
  gate the result before accepting it. This is the repo's entire
  verified value, and it is a design reference, not a dependency.
- **Keep the single ported file** (`porter-1/README.md`, 199 bytes,
  SHA-verified) in the living-pen build as the source record — it is
  the evidence the pattern claims rest on, and it is the only file
  the repo's root offers.
- **Do not copy, vendor, or depend on any code** from this repo: no
  code was ported (none exists at the top level), and the contents of
  `.github/` and `scripts/` are unverified, so there is nothing
  adoptable on current evidence.
- **Do not build living-pen's pipeline on the unverified details.**
  Treat the join command and gate criteria as unknown until the
  re-check in §3 is done; implement the pattern from living-pen's own
  tooling (e.g. its own ffmpeg concat / validation gate) rather than
  assuming kosif-render-lab's exact steps.
- **Do not re-run the empty porter/deep-dive slots as-is** (slots
  #2–#10 at top level, dirs #3–#10): the repo has 1 top-level file and
  2 top-level directories, so those slots are structurally empty.
  Any follow-up work should target `.github/` and `scripts/` directly.

**Reconciled verdict: INDEX-ONLY (provisional on implementation details,
confirmed on the pattern claims).**
