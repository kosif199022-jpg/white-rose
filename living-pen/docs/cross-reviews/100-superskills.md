# Cross-Review — 100-superskills (kosif199022-jpg/100-superskills)

- **Repo:** kosif199022-jpg/100-superskills
- **Cross-reviewer:** local-only; ZERO GitHub calls, zero network calls
- **Date:** 2026-12-02
- **Sources read on disk:** `extractor/REPORT.md`; `porter-1..5/MANIFEST.md`;
  `docs/USAGE.md`, `docs/smoke_100_superskills.py`; `smoke-test/SMOKE_TEST.md`,
  `smoke-test/test_ported.py`; `review/REVIEW.md`; `deep-dive-1..5/DEEP_DIVE.md`;
  all 58 `skill-docs/*/SKILL_ADAPTATION.md` and the 8 `SOURCE_SKILL.md` files
  (plus `skill-docs/cinema-director-7layers/SOURCES.md`).

## 1. Extractor's verdict vs what was actually ported

**Extractor's verdict: INDEX-ONLY** — a prompt-playbook library (110 Arabic-first
Claude/ChatGPT "super skills", a Claude plugin marketplace), not executable engine
code; index 6–8 animation/typography/SVG/storyboard skills as references, do not
adopt the whole plugin.

**What the porters actually ported: 1 file** — `porter-1/INSTALL.ar.md` (1,881 B,
SHA 7d50edade5c8c714bb0427698e5c3678f0dba48e). The other 8 top-level files were
never ported: 7 blocked by GitHub HTTP 429 (`.gitignore`, `ADVANCED-INDEX.md`,
`LICENSE`, `README.md`, `DEEP-INDEX.md`, `TESTS.md`, `DEEP-READ.md`) and
`CATALOG.json` (218,953 B) too big for the 100 KB fetch limit. `smoke-test/`
confirms exactly 1 ported file, 1 passed / 0 failed. Porter-5's slot #10 does
not exist — there are only 9 top-level files, not 10.

**What the skill-docs workers actually fetched (a separate, largely successful
track): 8 verbatim `SOURCE_SKILL.md` files + 8 `SKILL_ADAPTATION.md` files**
(72 KB of source, ~61 KB of adaptation). So the real staged value of this repo
is not the 1 porter file but these 8 verified skills:

| Skill | Source size | Status |
|---|---|---|
| kinetic-typography-arabic | 4,753 B | fetched, adapted |
| character-animation-2d | 4,816 B | fetched, adapted |
| claude-animation-studio | 7,142 B | fetched, adapted |
| trend-animation-styles | 5,630 B | fetched, adapted |
| cinema-director-7layers | 4,532 B | fetched, adapted |
| storyboard-shotlist | 4,506 B | fetched, adapted |
| hyperframes-animation-studio (extra-anim-7) | 32,601 B | fetched, adapted |
| pro-video-editor-ffmpeg (extra-anim-8) | 7,973 B | fetched, adapted |

**Reconciliation:** the extractor's INDEX-ONLY verdict is confirmed by everything
ported — nothing fetched is executable engine code living-pen could import; it is
all `SKILL.md` prompt playbooks plus one install doc. But the extractor's verdict
was reached on thin evidence (2 calls: README + root listing, no `SKILL.md` read),
and the later skill-docs work both strengthens and corrects it:

- **Strengthens:** 6 of the extractor's 9 named skills were actually read verbatim
  and adapted, so their capability descriptions are now verified, not name-based
  inferences (see §2, reviewer point 1).
- **Corrects the scope:** the extractor named 9 skills but said "6–8"; the
  extra-anim workers' `skills/` listings show the animation/motion/video cluster
  is 12–14 skills, and they found 2 high-value skills the extractor never named
  (hyperframes-animation-studio, pro-video-editor-ffmpeg). The "6–8" figure is
  wrong in both directions.
- **Corrects the porting picture:** the porter track (1 file) looks like near-total
  failure, but the skill-docs track succeeded for the 8 skills that matter most.
  Any assembly decision must use the skill-docs track, not the porter track.

**One caution on the single ported file:** `INSTALL.ar.md` is a verbatim source
file whose content instructs installing the whole marketplace plugin
(`/plugin marketplace add kosif199022-jpg/100-superskills`). Kept as a record it
is harmless, but living-pen must NOT follow it — doing so would contradict the
INDEX-ONLY verdict. It is the least useful file staged.

## 2. Conflicts between workers — and which side the evidence supports

### (a) Reviewer vs skill-docs: the animated-typography / no-motion-graphics tension
- **Reviewer** (`review/REVIEW.md` §2): flagged that kinetic-typography-arabic
  being "directly relevant" is a judgement from the skill's title, and that
  living-pen's standing direction (typography-only, NO motion graphics for lyric
  videos) may conflict with a skill about *animated* word videos — a tension
  "not noted anywhere".
- **Skill-docs worker** (`skill-docs/kinetic-typography-arabic/SKILL_ADAPTATION.md`
  §2): explicitly resolves it — the skill is applied in **"restrained mode"**:
  static elegant type (large gold Naskh, double gold base) with only minimal
  word-appearance timing, no kinetic flourishes; keyword-entry and mask rules
  still apply. It cites the already-delivered lyric video v3 (1080×1920, 32 s,
  typography-only) as the working precedent.
- **Evidence supports the skill-docs worker.** The resolution is concrete, cites
  delivered work, and matches standing memory. The reviewer's concern was valid
  at the time it was written (before/parallel to the adaptation) but is now
  answered. The other 7 adaptations do not repeat this check; only the kinetic
  one addresses the user constraint, so the constraint should be re-asserted
  when the other motion-heavy skills (hyperframes, trend styles) are used.

### (b) extra-anim-7 vs extra-anim-8: how many animation-related skills exist
- **extra-anim-7** lists **14** animation/motion/video skills (semantic
  selection, includes `ad-creative-30s` and `audio-reactive-captions-studio`).
- **extra-anim-8** lists **12** (keyword selection on name, omits those two).
- **Evidence supports extra-anim-7's broader list as the safer working set.**
  Both workers listed the same `skills/` directory; the difference is method,
  not contradictory data. `ad-creative-30s` (30-second ad creative) and
  `audio-reactive-captions-studio` (audio-reactive captions) are plainly
  animation/video-adjacent by what they do, so the keyword filter undercounts.
  Neither worker read those two skills' contents, so the 14-item list is a
  directory-name enumeration, not a verified catalogue. Treat "14 animation
  skills" as the working hypothesis, "12" as the conservative floor.

### (c) Extractor "110 skills" vs repo name "100-superskills"
- **Extractor** claims 110 (from the README). **Reviewer** flagged it as
  unverified, not independently counted.
- **New evidence supports 110:** `INSTALL.ar.md` refers to skill 109
  ("لاستوديو الرسم (109)"); extra-anim-7 reports hyperframes as "superskill
  110"; extra-anim-8 reports pro-video-editor-ffmpeg as "superskill 101".
  Numbering reaching 110 corroborates the README's count, though a full count
  of `skills/` or `CATALOG.json` was still never done. The "100" in the repo
  name is branding, not a count.

### (d) Slot-numbering errors — shared planning mistake, not a disagreement
- Porter-5 slot #10 has no file (only 9 top-level files); deep-dive slots #6–#10
  have no directory (only 5 top-level directories: `.claude-plugin`, `dist`,
  `examples`, `skills`, `tools`). All workers report this consistently. The
  assignment over-counted slots; nothing is lost, but the slots should be
  dropped or reassigned on retry.

### (e) No other material disagreements
- All five porters and all five deep-dives agree the HTTP 429 rate limit hit
  mid-task and that no retries were made. The smoke tests (docs: 3/3 PASS;
  smoke-test: 1 passed / 0 failed) agree with the porter manifests on the
  1-file count. `docs/USAGE.md` faithfully restates the extractor report
  (including its "6–8" error, which it inherits rather than introduces).

## 3. What is BLOCKED / unverified, and what would verify it

| Item | Status | Needed to verify |
|---|---|---|
| 8 of 9 top-level files (README, CATALOG.json, ADVANCED-INDEX.md, DEEP-INDEX.md, DEEP-READ.md, LICENSE, TESTS.md, .gitignore) | BLOCKED (429) / too-big (CATALOG.json) | Re-fetch after rate-limit reset; CATALOG.json needs a large-file route (>100 KB) |
| `skills/` full listing and total skill count (110 vs 100) | Partially verified (numbering reaches 110; extra-anim workers listed the animation subset) but never fully counted | One `skills/` listing + count, or read CATALOG.json |
| 3 of the extractor's 9 named skills: `svg-illustration-icons`, `video-editing-captions`, `reels-shorts-factory` | NEVER FETCHED by any worker | Fetch each `skills/<name>/SKILL.md` (1 call each) + write adaptation |
| rank-01..rank-50 (50 adaptation stubs) | ALL BLOCKED — no skill identified, no content | Re-run after reset: list `skills/`, pick Nth alphabetically, fetch SKILL.md |
| Deep dives: `.claude-plugin`, `dist`, `examples`, `tools` | ALL BLOCKED — zero file contents fetched; `skills/` (#4) never dived (deep-dive-4 blocked on the root listing) | Re-run deep-dives after reset; `skills/` content is partly covered by skill-docs instead |
| KOSIF Atlas provenance ("distilled from 15,122 skills") | UNVERIFIED — repeated from README by extractor, docs, and adaptations | Check Atlas source if attribution matters; otherwise drop from living-pen docs |
| `dist/` packaged build contents, `examples/`, `tools/` | UNVERIFIED — only root-listing names known | List each directory after reset |
| Any living-pen implementation of these skills | SPEC-ONLY — all 8 adaptations state no living-pen code was written; only kinetic-typography cites prior delivered work (lyric video v3) | Implementation work in the living-pen repo (outside this staging) |

## 4. Assembly recommendation for living-pen

**Verdict: INDEX-ONLY, refined to SELECTED FILES — take the 8 verified skill
adaptations, take nothing else from this repo.**

**Take (as reference docs, not code, not a dependency):**
1. `skill-docs/*/SKILL_ADAPTATION.md` + `SOURCE_SKILL.md` for the 8 verified
   skills. Highest value first:
   - `kinetic-typography-arabic` — lyric-video typography module, **in restrained
     mode only** (no motion graphics, per the user constraint; see §2a).
   - `hyperframes-animation-studio` — composition contract (one HTML composition,
     `window.__timelines`, deterministic frame-by-frame render) and determinism
     rules (seeded randomness, same time ⇒ same frame, word masks for Arabic);
     maps directly onto living-pen's qalam/motion-plan engine.
   - `pro-video-editor-ffmpeg` — JSON edit-decision-list → ffmpeg assembly,
     loudnorm −14 LUFS, verification gates; the practical assembly layer for
     final videos.
   - `claude-animation-studio` — idea → DESIGN.md → STORYBOARD.md → HTML-scene
     pipeline pattern and QA gates (contact sheet, black/duplicate-frame checks).
   - `character-animation-2d` — SVG rig + phase functions (`walk/idle/talk`) for
     the two characters (girl with braid/red coat; boy with glasses/maroon scarf).
   - `cinema-director-7layers`, `storyboard-shotlist`, `trend-animation-styles`
     — planning/style references only.
2. Nothing else. Do not install the plugin, do not treat any `SKILL.md` as
   executable code, do not copy `dist/`, `examples/`, or `tools/` sight unseen.

**Do NOT take:**
- `porter-1/INSTALL.ar.md` as guidance — it instructs installing the whole
  110-skill plugin, which contradicts INDEX-ONLY. Keep it only as a staging
  record, or drop it from the assembly.
- The 50 `rank-*` stubs — empty BLOCKED placeholders with no content.
- The 3 unfetched named skills (`svg-illustration-icons`,
  `video-editing-captions`, `reels-shorts-factory`) — do not index them until
  their `SKILL.md` files are actually read; the extractor's descriptions of
  them remain name-based inferences.

**Deferred (after the GitHub rate limit resets):** fetch the 3 missing skills;
count `skills/` to settle 110; re-fetch the 8 blocked top-level files
(`CATALOG.json` via a large-file route); re-run the deep dives for `dist/`,
`examples/`, `tools/`, `.claude-plugin`. Re-run the 50 rank stubs only if a
full-skills index is wanted — they are low priority next to the 8 verified
skills, which already cover living-pen's animation needs.

**Counts for the coordinator:** porter track ported **1** file; skill-docs track
fetched **8** verbatim sources + **8** adaptations; **50** rank stubs are empty
BLOCKED placeholders; **0** files were pushed to GitHub; **0** living-pen code
changes were made in this staging.
