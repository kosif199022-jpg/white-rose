# Cross-Review — black-dragon-skill (kosif199022-jpg/black-dragon-skill)

- **Repo:** kosif199022-jpg/black-dragon-skill
- **Cross-reviewer:** local-only; ZERO GitHub calls, no network calls, no pushes.
- **Date:** 2026-12-02
- **Scope note:** The task named `docs-tests/*`, `reviewer/*`, and `skill-docs/*/SKILL_ADAPTATION.md`.
  None of those paths exist on disk. The actual equivalents read were:
  `docs/USAGE.md`, `docs/smoke_black_dragon_skill.py`, `review/REVIEW.md` (singular),
  and `smoke-test/SMOKE_TEST.md` + `smoke-test/test_ported.py`. No `SKILL_ADAPTATION.md`
  exists anywhere in this staging dir.

## 0. Headline — files ported: 0

No file from this repo was ported by any worker. Verified by direct scan:
`find porter-* -type f ! -name MANIFEST.md` returns 0 files, and re-running
`smoke-test/test_ported.py` in this review exits 0 with "Ported files found: 0".

## 1. Extractor verdict vs what was actually ported

| Worker | Status | Verdict / outcome |
|---|---|---|
| extractor/REPORT.md | BLOCKED (HTTP 429 on 2nd call — root listing) | **INDEX-ONLY** (README-only; adopt nothing sight-unseen) |
| porter-1 | BLOCKED (429) | 0 ported — `.blackdragon.json` 429; `MANIFEST_SHA256.json` TOO-BIG (883,192 B) |
| porter-2 | BLOCKED (429) | 0 ported — `.gitattributes`, `README.md` both 429 |
| porter-3 | BLOCKED (429) | 0 ported — `.gitignore` 429; `SHA256SUMS.txt` TOO-BIG (832,894 B) |
| porter-4 | BLOCKED (safety check) | 0 ported — `BOOT.md`, `SKILL.md` fetched but **HELD-PENDING-REVIEW** (see §4) |
| porter-5 | BLOCKED (429 on root listing itself) | 0 ported — owned files #5/#10 never identified |
| deep-dive-1..5 | All BLOCKED (429) | 0 files fetched from any of the 15 top-level directories |
| review/REVIEW.md | (local second opinion) | **INDEX-ONLY** — agrees with extractor |
| docs/USAGE.md | (derived from REPORT.md) | **INDEX-ONLY**, all capabilities flagged UNVERIFIED |
| smoke-test/SMOKE_TEST.md | exit 0, 0/0 files | Vacuous pass; port produced nothing |

**Reconciliation:** The extractor's verdict (INDEX-ONLY) and the port outcome (0 files)
are consistent, not contradictory. INDEX-ONLY was an interim disposition — index the
README-level signal, adopt nothing — and the porters delivered exactly that: nothing
adopted. The extractor's run status (BLOCKED) describes the extraction attempt;
INDEX-ONLY describes what living-pen may do with the repo meanwhile. The
reviewer in `review/REVIEW.md` already resolves this correctly, and I agree.

One extractor claim is now superseded in a narrow, positive way: the extractor
could not obtain the root listing (429) and inferred structure from README links
only. Porters 1–4 and all five deep-dives *did* obtain the root listing, and they
agree exactly on it — 9 top-level files (`.blackdragon.json` 180 B, `.gitattributes`
8 B, `.gitignore` 367 B, `BOOT.md` 12,603 B, `CLAUDE.md` 15,031 B,
`MANIFEST_SHA256.json` 883,192 B, `README.md` 2,519 B, `SHA256SUMS.txt` 832,894 B,
`SKILL.md` 16,853 B) and 15 top-level directories (`.agents`, `.claude`, `.github`,
`agents`, `app_patch`, `apps`, `engine`, `legacy`, `library`, `mind`, `modules`,
`references`, `scripts`, `tests`, `tools`; ref `74312374fa076f4977e21de832cc0b7096e0ded0`
in deep-dives 2–5). So the **top-level file/dir inventory is now corroborated**;
everything below the top level (e.g. `scripts/rd.py`, `engine/skills/`,
`references/APPS_CAPABILITIES.md`, `apps/golden-bird/`, `apps/golden-dragon/`)
remains README-inferred only and unverified.

## 2. Conflicts between workers — and which side the evidence supports

1. **Extractor 429 on root listing vs porters/deep-dives succeeding on it — resolved in
   favour of the later workers.** Not a contradiction: the rate-limit window evidently
   shifted between runs (the extractor used 2 calls, the porters/deep-dives later got
   the listing through). The 9-file/15-dir inventory is corroborated by 9 independent
   listings, so it stands; the extractor's README-only caveat for the *deeper* tree
   still stands.
2. **Porter-4 fetched BOOT.md/SKILL.md with no 429 while every other porter hit 429 —
   resolved as timing, not error.** Porter-4 used 3 calls (1 listing + 2 fetches) with
   no 429; porters 1–3 and 5 hit 429. Nothing in the manifests suggests porter-4
   misreported; the rate limit is per-window, and porter-4 evidently ran in a clearer
   window. Its safety hold is therefore the only fetch-based evidence in the whole
   staging dir — but see §4: it is uncorroborated and undetailed.
3. **"BLOCKED" vs "INDEX-ONLY" — resolved, no conflict.** As §1: run status vs
   disposition. The reviewer, USAGE.md, and this cross-review all agree.
4. **Counts "45 engine skills / 589-skill library" — the reviewer is right, the
   repetition is not corroboration.** The extractor reports these from the README;
   deep-dives 1, 4, 5 repeat "~589 skills (per the build brief)" — that is the brief,
   not a count. No worker counted any directory. Treat all counts as README
   assertions until a re-run counts files.
5. **"One of the 27 KOSIF repos" (USAGE.md) — the reviewer is right to flag it.**
   The count appears in neither REPORT.md nor any porter/deep-dive manifest; within
   this staging dir it is unsourced. Do not rely on it here.
6. **Deep-dive-1's "don't issue listings in parallel" advice — plausible but
   unproven.** Both of its parallel listings 429'd together, but the limit may have
   been global regardless of parallelism. Treat as a reasonable re-run tactic, not
   an established cause.
7. **Smoke-test PASS claims — the reviewer and SMOKE_TEST.md are right; the docs
   smoke header overstates.** `docs/smoke_black_dragon_skill.py` headers a "PASS
   (python3 -m unittest, 2026-12-02)" with no run output in the file, so the claim
   is not self-evidencing (and the test only checks the report exists, a verdict
   word is present, and no live-secret patterns appear in staging files — it verifies
   nothing about the repo's contents). `smoke-test/test_ported.py` is honest: exit 0
   on 0 files, explicitly labelled a vacuous pass in SMOKE_TEST.md. I re-ran
   `test_ported.py` during this review: exit 0, 0 files, BOOT.md/SKILL.md absent — OK.
8. **Porter-5 slot #10 — the smoke test is right: out of range.** Only 9 top-level
   files exist, so owned slot #10 does not exist. Porter-5's owned #5 is `CLAUDE.md`
   (per the corroborated listing), but porter-5 never got the listing, so `CLAUDE.md`
   was never fetched by anyone. It is **unported, not held** — a gap, not a safety
   decision (see §3).

No worker disagrees with any other worker on the substantive verdict: every worker
that reached a verdict says INDEX-ONLY / adopt nothing yet.

## 3. What is BLOCKED / unverified, and what would verify it

| Item | State | Needed to verify |
|---|---|---|
| Root listing | ✅ Now verified (9 files, 15 dirs, corroborated) | — (done) |
| `BOOT.md`, `SKILL.md` contents | ⛔ HELD-PENDING-REVIEW (porter-4 safety check; see §4) | Human review of the fetched content; porter-4's manifest gives no excerpt or trigger detail, so the check cannot be re-audited from staging alone |
| `CLAUDE.md` (#5) | ⛔ Never fetched (porter-5 429'd on listing) | Re-run fetch after rate-limit reset |
| `.blackdragon.json`, `.gitattributes`, `README.md`, `.gitignore` | ⛔ Never fetched (429) | Re-run fetch after reset |
| `MANIFEST_SHA256.json`, `SHA256SUMS.txt` | ⏭️ Skipped TOO-BIG (>800 KB each) | Do not fetch wholesale; fetch a targeted slice / single-file checksum if integrity data is ever needed |
| All 15 top-level directories' contents | ⛔ Unknown — every deep-dive listing 429'd | Re-run deep-dives after reset, listing one dir per spaced call |
| 5 directories never assigned to any deep-dive | ⛔ Uncovered: `modules`, `references`, `scripts`, `tests`, `tools` (deep-dives covered only 10 of 15: `.agents`, `apps`, `.claude`, `engine`, `.github`, `legacy`, `agents`, `library`, `app_patch`, `mind`) | Assign these 5 dirs in the re-run |
| `scripts/rd.py` (`fuse`/`check`/`gold`), fusion mind L0–L3, 3 thinking tools | ⛔ README-only | Fetch + read `rd.py`; run `fuse`/`check` if feasible; check dependencies |
| Counts: 45 engine skills, 589-skill library, 154 motion libraries, 10 programs | ⛔ README assertions, never counted | Count files in `engine/skills/`, `library/`, Golden Bird catalogue |
| Versions: Golden Dragon v3.5.4, Black Dragon engine v1990.10, fusion mind v3.4 | ⛔ Unconfirmed vs any file/tag/changelog | Read `RD_CHANGELOG.md`, `MERGE_V271.md`, version markers |
| `references/` (`APPS_CAPABILITIES.md`, `RD_MAP.md`, etc.), `apps/golden-bird/`, `apps/golden-dragon/` | ⛔ Never read | Fetch + inspect code, size, dependencies |
| "Licensed" motion libraries | ⛔ Legal claim, licences never inspected | Inspect actual licences before any reuse |
| Secrets sweep of the full tree | ⛔ Only README-level/staging text checked | Sweep once files are fetched |
| Smoke-test PASS (docs) | ⛔ Claimed without run output | Re-run `docs/smoke_black_dragon_skill.py` and record output |

## 4. HELD-PENDING-REVIEW — BOOT.md and SKILL.md

- **`BOOT.md` (12,603 B, SHA `a2fad652da99e15b8416b8cb4c7c38a37288ecd1`) — HELD-PENDING-REVIEW.**
  Porter-4 fetched it; the fetched content failed prompt-injection / execution-risk
  checks, so it was NOT ported and NOT copied. Verified absent from all `porter-*/`
  dirs (smoke test + this review's scan).
- **`SKILL.md` (16,853 B, SHA `54c3a11cf9417b2030ac6254516e67c9c95b5a95`) — HELD-PENDING-REVIEW.**
  Same reason, same status, verified absent.
- **Do NOT recommend verbatim porting of either file without human review.** Porter-4's
  manifest states no excerpt, no triggering passage, and no detail beyond "processing/
  copying its content can run code", so the hold cannot be second-guessed from staging
  alone — a human must read the actual fetched content and decide. Note also that no
  other worker fetched these files, so the safety judgement is single-sourced. If human
  review clears them, they are the repo's entry points and would be the first candidates
  for (adapted, not verbatim) adoption; if it does not, they stay out.

## 5. Assembly recommendation for living-pen

**Take nothing. Index-only.**

- **Adopt 0 files from this repo in this build.** The port produced 0 files, every
  substantive claim is README-only, the two entry-point files are safety-held, and
  the most relevant directories (`engine`, `mind`, `library`, `agents`, `apps`) were
  never even listed. There is nothing verified enough to copy.
- **Index (do not copy) the README-level capabilities, plus the now-corroborated
  top-level inventory** (9 files, 15 dirs, ref `74312374fa076f4977e21de832cc0b7096e0ded0`):
  fusion mind (`rd.py fuse`/`check`, L0–L3, alternatives, failure anatomy, 3 thinking
  tools), Black Dragon engine v1990.10 + 45 engine skills + 589-skill library (all
  counts unverified), Golden Bird motion-library catalogue (154 libraries, 10 programs,
  licences unvetted), Golden Dragon app thinking-reviewer agent, and the apps
  capability map — each explicitly marked UNVERIFIED, as USAGE.md already does.
- **On re-run (after the GitHub rate limit resets), in this order:** (1) human safety
  review of `BOOT.md`/`SKILL.md`; (2) fetch `CLAUDE.md`, `README.md`, `.blackdragon.json`,
  `.gitignore`, `.gitattributes`; (3) list the 5 uncovered dirs (`modules`, `references`,
  `scripts`, `tests`, `tools`) plus re-list `engine`, `mind`, `library`, `agents`,
  `apps`; (4) fetch `scripts/rd.py` and `references/APPS_CAPABILITIES.md`, count the
  skill/library inventories, and inspect motion-library licences; (5) re-run both
  smoke tests with recorded output. Revisit the verdict only after that evidence exists.
- **Do not bulk-copy this repo under any outcome so far indicated** — even on a clean
  re-run, the repo is a meta-mind (hundreds of skills); living-pen should take selected
  pieces (fusion-mind reasoning/review, Golden Bird motion catalogue if licensed) rather
  than the whole tree.

## Sources read (local only, no GitHub/network calls)

`extractor/REPORT.md`; `porter-1..5/MANIFEST.md`; `deep-dive-1..5/DEEP_DIVE.md`;
`review/REVIEW.md`; `docs/USAGE.md`; `docs/smoke_black_dragon_skill.py`;
`smoke-test/SMOKE_TEST.md`; `smoke-test/test_ported.py` (re-run during this review:
exit 0, 0 files, BOOT.md/SKILL.md absent). No `skill-docs/`, `docs-tests/`, or
`reviewer/` directories exist in this staging dir. No push to GitHub; no writes
outside this staging directory.
