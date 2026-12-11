# Cross-review — golden-dragon-alloy-private (living-pen build)

- Repo: kosif199022-jpg/golden-dragon-alloy-private
- Reviewed: 2026-12-02
- Scope: staging outputs only, LOCAL-ONLY (zero GitHub calls, zero network calls
  by this review). The Living Pen engine itself is already in `engine/` and is
  out of scope — this review reconciles the staging workers, it does not
  re-copy engine files.
- Files read on disk:
  - `extractor/REPORT.md`
  - `porter-1/` … `porter-5/` `MANIFEST.md` (all five)
  - `docs/USAGE.md`, `docs/smoke_golden_dragon_alloy_private.py`
  - `review/REVIEW.md` (the second-opinion review)
  - `deep-dive-1/` … `deep-dive-5/` `DEEP_DIVE.md` (all five)
  - `smoke-test/SMOKE_TEST.md`, `smoke-test/test_ported.py`
  - `~/workspace/custom-skills/red-rose/ADOPTION_REPORT.md` (read only, to
    check the adoption figures the verdicts rest on)
- Absent (named in the task brief, not present on disk): `docs-tests/`,
  `reviewer/`, `skill-docs/*/SKILL_ADAPTATION.md`. The actual directories are
  `docs/`, `review/`, and `smoke-test/`; no skill-adaptation worker produced
  output for this repo. Nothing is inferred from the missing paths.

## 1. Extractor verdict vs what was actually ported

Extractor verdict: **ADOPT**.

What this staging round actually ported: **2 of 8 top-level files** — both by
porter-2 only:

| File | Size | Status |
|---|---|---|
| `porter-2/.gitignore` | 82 bytes | Ported verbatim (CRLF preserved), smoke PASS |
| `porter-2/SKILL.md` | 19,091 bytes | Ported verbatim (byte-exact vs repo), smoke PASS |
| `.gitattributes` (#1) | 9 bytes | NOT ported — porter-1, HTTP 429 |
| `README.md` (#6) | 2,003 bytes | NOT ported — porter-1, HTTP 429 |
| `AGENTS.md` (#3) | 1,200 bytes | NOT ported — porter-3, HTTP 429 |
| `alloy.py` (#8) | 25,729 bytes | NOT ported — porter-3, HTTP 429 |
| `MANIFEST.json` (#4) | 146,187 bytes | NOT ported — porter-4, TOO-BIG (> 100 KB limit) |
| `MEMORY-RECOVERY.md` (#5) | 2,697 bytes | NOT ported — porter-5 blocked at root listing |

Files ported: **2**. Files unported: **6 of 8**. No directory contents were
ported at all (see §3).

Does the thin porting contradict ADOPT? **No — but it does not support it
either.** The extractor's ADOPT does not rest on this round's porting; it
rests on the *prior* local adoption (2026-12-02, `red-rose/` and
`red-rose/living_pen/`), and it explicitly says "do not re-fetch wholesale."
That posture is correct, and this review independently re-checked the
adoption figures it cites against `ADOPTION_REPORT.md` — all match:

- 213 files fetched, 165 Python, 4.2 MB (report lines 11, 41)
- `py_compile` 165/165 pass (line 63)
- `test_living_pen_scene` 3/3 pass (line 64)
- `test_living_pen_v74` 16/17 pass; the one failure is golden-PNG drift,
  102 of 3,499,200 elements differ, max diff 28/255 (line 65)
- `rose.py --help` lists 57 subcommands; `capabilities` returns 78;
  pen capabilities 12 of 13 ready (lines 66–67)

So the reconciled position is: **ADOPT stands, on the strength of the prior
adoption record, not on this round's porting.** This round's porting
contributes only two verified files (`.gitignore`, `SKILL.md`) and otherwise
documents what is still missing. Anyone reading ADOPT as "the repo was
ported" would be misled — the honest reading is "the repo was already
adopted; this round ported almost nothing new."

## 2. Conflicts between workers — and which side the evidence supports

There are **no direct factual contradictions** between workers. The root
listings agree exactly wherever more than one worker obtained one
(porter-1, porter-2, porter-3, porter-4, deep-dive-2, deep-dive-5): the
same 8 top-level files with the same sizes, and the same 10 top-level
directories (`.github`, `addons`, `forge`, `kb`, `ledger`, `owner-memory`,
`red-rose`, `references`, `runtime`, `studio`). The apparent disagreements
below are all resolvable, and the evidence sides as noted:

### a. Porter-5 "owned files undetermined" vs the sibling listings — resolved in favour of the siblings
Porter-5's root listing 429'd, so it could not determine its owned files
(#5, #10). The other four porters' listings settle it: **#5 is
`MEMORY-RECOVERY.md` (2,697 bytes)** and **#10 does not exist** (only 8
top-level files) — the same out-of-range situation as porter-4's #9.
Porter-5's "undetermined" is accurate about its own run, but the assembly
should treat #5 as identified-and-unported and #10 as non-existent, not
as unknown.

### b. Porter-4 "Not blocked" vs porter-1/3/5 "BLOCKED (HTTP 429)" — not a conflict
Different calls at different times. Porter-4's single call (root listing)
succeeded; the others hit the rate limit on later calls. Consistent with a
limit that tightened over the course of the run. No worker is wrong.

### c. Deep-dives 1/3/4 failed at the root listing while porter-1/3 and deep-dives 2/5 got it — not a conflict
Same explanation: the 429 is timing-dependent. Deep-dive-2 and deep-dive-5
got the root listing and then 429'd on the directory listings; deep-dives
1, 3, 4 429'd one step earlier. All five deep dives agree on the outcome:
**zero directory contents observed**.

### d. Extractor's repo-scale numbers (255 MB, 7,387 files, 26,363 units, 163 memory units) vs the adoption report — reviewer is right, figures are unverified, not disproven
I grepped the adoption report for these figures: they do not appear there.
The adoption report inventoried only `red-rose/` (and notes what it did
*not* fetch: `QUESTIONS_1500_AGENT_DRAFT.md`, `ROADMAP_1400_STATUS.json`,
the questions directory, evals, drafts, most root JSON profiles). No worker
contradicts the extractor's numbers, but no worker other than the extractor
(reading the README) supports them either. **Keep them attributed to the
README, never stated as independently verified.** The second-opinion
reviewer (`review/REVIEW.md` §2a) reached the same conclusion; this review
confirms it by direct grep.

### e. `alloy.py` behaviour (`memory sync --push` refuses unless remote is PRIVATE, etc.) — reviewer is right, README-sourced only
`alloy.py` itself was **not ported** (porter-3, 429), and the adoption
report records no `alloy.py` runs — its verified commands are the `rose.py`
CLI and the Living Pen unittests. USAGE.md correctly phrases this as
"documented in the repo README." The behaviour must not be upgraded to
"verified." Reviewer and extractor agree once the attribution is kept.

### f. USAGE.md "preserved and verified" wording — mostly sound, one soft spot (reviewer is right)
The book-schools / styles / recipes / roadmap-adapter claims match the
adoption report verbatim in substance. The soft spot is USAGE.md step 5,
"none were found in the adopted files" (secrets): the adoption report's
grep covered only the 91 Living Pen Python files, and the full-repo code
scan was explicitly not completed. The phrasing is accurate only in its
narrow scope — it is **not** a whole-repo clean bill of health.

### g. USAGE.md step 4 smoke test — reviewer declined to vouch for it; this review closes that gap, partially
`review/REVIEW.md` verified the docs smoke script exists but did not vouch
for its contents. I read both smoke scripts and **re-ran both locally**:
`smoke-test/test_ported.py` → 2 passed, 0 failed, exit 0; 
...[truncated 4057 chars]