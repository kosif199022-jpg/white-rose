# Cross-review — red-rose-outputs (living-pen build)

- Repo: kosif199022-jpg/red-rose-outputs
- Date: 2026-12-02
- Method: LOCAL-ONLY. Zero GitHub calls, zero network calls. Read on disk only:
  `extractor/REPORT.md`, `porter-1`–`porter-5/MANIFEST.md`, `docs/USAGE.md`,
  `docs/smoke_red_rose_outputs.py`, `review/REVIEW.md`, `smoke-test/SMOKE_TEST.md`,
  `smoke-test/test_ported.py`.
- Not present in this staging dir (named in the task but absent on disk):
  `docs-tests/*`, `reviewer/*`, `deep-dive-*/DEEP_DIVE.md`,
  `skill-docs/*/SKILL_ADAPTATION.md`. Nothing could be reconciled from them;
  the equivalent material present is `docs/`, `review/`, and `smoke-test/`
  (listed above), which is what this review uses instead.

## 1. Extractor verdict vs what was actually ported

- Extractor verdict: **INDEX-ONLY**, status **BLOCKED** (HTTP 429 on the root-listing
  call; only README.md read, SHA f984f6a8344019a1ea53347a2f493950a4afa648;
  top-level structure "unknown"; one-line description: "Private Red Rose
  rendered outputs and review trials, separate from raw sources").
- Actually ported: **0 files.** Every `porter-*/` directory contains only its
  `MANIFEST.md`; `smoke-test/SMOKE_TEST.md` and `smoke-test/test_ported.py`
  (0 ported files found) confirm this independently.
- The porting outcome is therefore **consistent with the extractor's verdict in
  effect** (nothing adoptable was produced), but **not for the reason the
  extractor gives**, and the extractor's factual premise is contradicted by the
  porters (see §2). INDEX-ONLY remains the right verdict, but its evidence base
  needs correcting: the repo is not "structure unknown" — see below.

## 2. Conflicts between workers — and which side the evidence supports

### Conflict A: did the root listing succeed? (extractor + porter-5 vs porters 1–4)

- **Extractor** and **porter-5** say the root listing (`path: ""`) failed with
  HTTP 429.
- **Porters 1, 2, 3, and 4** each report a **successful** root listing with an
  identical result: exactly 2 top-level files, `.gitignore` (146 bytes) and
  `README.md` (98 bytes), sorted alphabetically, plus 3 root directories
  (`.arena`, `.github`, `draw-with-code`) that were excluded as not owned.
  Porter-4 additionally records the ref seen: `2bd9b6d0d7090c601418784a46fc3f4101a5df7a`.
- **Evidence supports porters 1–4.** Four independent workers returning the
  same file names, byte sizes, ordering, and directory names is far stronger
  than a single 429 report, and the byte sizes (146 / 98) are specific,
  mutually consistent details that could not be guessed from the extractor's
  report. The most plausible explanation is temporal, not factual: the rate
  limit bit at different moments — it cleared long enough for the porters'
  listings, then re-hit for the extractor/porter-5 and for the file fetches.
  The extractor's "top-level structure unknown" is therefore **outdated/wrong
  as a statement about the repo**; the correct statement is: *root listing
  succeeded at least once and showed 2 files + 3 directories; the listing
  itself was never re-verified after the 429s resumed.*

### Conflict B: was README.md actually read? (extractor vs porter-2)

- **Extractor** claims README.md was successfully read (quotes its description
  line, gives SHA f984f6a8344019a1ea53347a2f493950a4afa648).
- **Porter-2** (owner of README.md, slot #2) says its fetch of README.md
  failed with HTTP 429 and the content was **not retrieved**.
- **Evidence is mixed; neither side can be dismissed outright.** The extractor's
  SHA is a specific, checkable datum that suggests a real read happened at
  extractor time (before the limit tightened). But porter-2's failed fetch
  means the README content was never independently re-confirmed, and no staged
  copy of README.md exists to check the SHA against. Treat the one-line
  description as **provisionally verified (single-source, SHA-recorded)**,
  not as doubly confirmed. The `docs/USAGE.md` and `review/REVIEW.md` both
  repeat the extractor's line without adding a second read, so they do not
  resolve this.

### Conflict C: what the repo contains (outputs archive vs 2 files + 3 dirs)

- The extractor/USAGE/review chain describes the repo as a rendered-outputs /
  review-trials archive — an inference from the README sentence alone.
- The porters' listing shows the root holds only `.gitignore` and `README.md`;
  any actual outputs/trials, if they exist, must live inside the un-inventoried
  directories (`.arena`, `.github`, `draw-with-code`) — most plausibly
  `draw-with-code`. No worker ever listed a subdirectory, so **no output or
  trial file has ever been confirmed to exist**.
- **Evidence supports the porters' structural fact and the extractor's
  caution simultaneously:** the "outputs archive" label is an unverified
  description-word, and the concrete inventory is 2 root files + 3 unknown
  directories. The earlier review (`review/REVIEW.md`) already flagged this
  correctly ("INDEX-ONLY … should not be read as 'contents confirmed to be
  only outputs/trials'") and this cross-review endorses that qualification.

### Points of agreement (no conflict)

- All workers agree **0 files were ported**; porter-1 (`.gitignore`) and
  porter-2 (`README.md`) were both BLOCKED by HTTP 429 on fetch; porter-3
  and porter-4 slots were out of range (only 2 top-level files); porter-5
  was BLOCKED on the root listing itself.
- `review/REVIEW.md` agrees with INDEX-ONLY (with the same qualification as
  §2-C) and correctly notes the "one of the 27 KOSIF repos" count in USAGE.md
  and the smoke-test header is **not evidenced in this repo's files**.
- `smoke-test/SMOKE_TEST.md` is explicit that its 0-file result is "an empty
  result, not a passing file set" — correct, and consistent with
  `test_ported.py` (exit 0 with 0 files tested). The `docs/` smoke test's
  claimed 3/3 PASS (2026-12-02) was **not re-run** by the reviewer and was
  not re-run here either (local-only cross-review; re-running it would only
  re-check staging files, not repo content). It is a claim about staging
  hygiene (REPORT exists, verdict word present, no secret patterns), not
  about the repo.
- No worker invented a file list, directory tree, or engine capability, and no
  live-secret pattern was reported in any staged file. No SKIP-SECRET concern.

## 3. What is BLOCKED / unverified, and what would verify it

BLOCKED / unverified:

1. **Content of both owned root files** — `.gitignore` (porter-1) and
   `README.md` (porter-2) fetches both failed with HTTP 429. Nothing from the
   repo itself is staged. The README description line rests on the extractor's
   single read (SHA recorded, §2-B).
2. **Root listing** — succeeded once (porters 1–4) but contradicted by two 429
   reports; needs one clean re-run to settle it.
3. **Contents of the 3 root directories** (`.arena`, `.github`,
   `draw-with-code`) — never listed; the entire "rendered outputs / review
   trials" claim lives or dies here. `draw-with-code` is the most likely place
   for substantive content and the biggest unknown.
4. **Any rendered output or trial file** — zero confirmed (no names, formats,
   counts, or sizes). The "visual/quality reference" and "test/comparison
   case" uses are hypotheses, not capabilities.
5. **No engine/code capability evidenced** — nothing importable has been shown;
   the README line itself says the repo is outputs, separate from raw sources.
6. **"27 KOSIF repos" count** — asserted in `docs/` material, unevidenced in
   this repo's files.
7. **Smoke-test 3/3 PASS claim** — asserted in a file header, not independently
   re-run by reviewer or cross-reviewer.

What would verify each (after the GitHub rate limit clears):

1. Re-run the root listing once (`path: ""`) and confirm the 2-file + 3-dir
   inventory against porters 1–4 (names, sizes, ref `2bd9b6d0…`).
2. Fetch `.gitignore` and `README.md`; check README content/SHA against
   f984f6a8344019a1ea53347a2f493950a4afa648.
3. List each of `.arena`, `.github`, `draw-with-code` (recursively if needed)
   and record names, types, and sizes of any outputs/trials.
4. Spot-check at least one output/trial file to confirm it is a render (image/
   video), not source, script, or placeholder.
5. Re-run both smoke tests (`docs/smoke_red_rose_outputs.py -v` and
   `smoke-test/test_ported.py`) after any re-check updates the staged docs.
6. Confirm the "27 repos" count from the build's repo list only if a downstream
   doc depends on it.

## 4. Assembly recommendation for living-pen

**Take: index-only — nothing else. Port nothing from this repo into living-pen
at this time.**

Reasons:

- **Nothing was ported (0 files)** and both fetchable root files are blocked;
  there is literally no verified file to take.
- The only verified fact is the README description line (single-source, §2-B):
  a private archive of rendered outputs and review trials, separate from raw
  sources. That justifies an **index entry** (name, one-line description, repo
  link, verdict INDEX-ONLY, status: re-check pending) and nothing more.
- Even if the re-check confirms outputs/trials, they would be **reference
  material only** (visual comparison for living-pen renders; trial renders as
  test/comparison cases) — never engine code, imports, or dependencies. The
  repo's own description says it is separate from raw sources.
- The largest unknown, `draw-with-code/`, must be inventoried before any
  selected-file adoption could even be considered; do not pre-commit to
  taking files from it.
- **Do not** mark this repo ADOPT, do not wire it into any build step, and do
  not treat the smoke-test exit-0 (0 files) as a pass of any repo content.

Next action for the parent: schedule a single re-check run after the 429
clears (root listing + 2 file fetches + 3 directory listings, §3), then
re-run the porters and smoke tests; only then revisit whether any selected
reference files are worth taking.
