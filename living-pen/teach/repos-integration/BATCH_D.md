# Batch D — audit / bridge / misc repos: engine integration

**Date:** 2026-12-04 (evening, +03)
**Worker:** Living Pen engine-integration worker, Batch D
**Owner order:** 2026-12-04 — integrate the owner's repos' capabilities into the
Living Pen ENGINE as real working code (not just lessons), and verify the
blocked/empty ones.
**Method:** lessons in `teach/repos/` read first; repo root listings re-checked
live via the GitHub connector (`get_file_contents`, path `""`) on 2026-12-04;
`app` README read; `new/docs/superpowers` listed. No repo code was run, built,
tested or installed. No code copied verbatim anywhere. Nothing pushed to
GitHub. No existing engine file modified — four NEW modules only.
**Engine dir:** `/home/hatch/workspace/living-pen-build/engine/`
**House style:** follows `engine/film_styles.py` — original from-scratch code,
docstring naming source repo + licence + "written from scratch, no code
copied", deterministic, stdlib (+ numpy/PIL/ffprobe where needed), strict
input validation, functions + demo under `if __name__ == "__main__":`.

## Modules created (4)

| Module | From | Lines | Demo command (from `engine/`) | Result |
|---|---|---|---|---|
| `audit_governance.py` | kosif-audit-pro + kosif-audit-studio | ~470 | `python3 audit_governance.py` | exit 0, "checks passed" |
| `whatsapp_queue.py` | whatsapp-personal-bridge (pattern only) | ~350 | `python3 whatsapp_queue.py` | exit 0, "checks passed" |
| `rose_quality.py` | red-rose-outputs (criteria only) | ~330 | `python3 rose_quality.py` | exit 0, "checks passed" |
| `style_atlas_index.py` | ai-style-atlas-prompts (taxonomy only) | ~300 | `python3 style_atlas_index.py` | exit 0, "checks passed" |

All four: `python3 -m py_compile <module>.py` clean (run 2026-12-04, all OK).
One bug found and fixed during verification: `whatsapp_queue._normalise_target`
collapsed dashes into spaces (`reel-01` → `reel 01`); now collapses whitespace
only. Re-ran after the fix: exit 0.
Demo outputs are written beside the modules only by `rose_quality.py`
(`rose_quality_demo_out/` — test PNGs + a generated test MP4, all synthetic,
no repo media).

---

## 1. kosif-audit-pro (public, TypeScript)

- **Licence:** none declared (no `LICENSE` file in root, no licence text in
  README/docs as read for the lesson). Treated as all-rights-reserved:
  patterns only, no code.
- **Lesson:** `teach/repos/kosif-audit-pro.md` (19 rules).
- **Integrated into:** `engine/audit_governance.py` (shared with #2 below).
- **Functions:** `Gate` (fail-closed, self-explaining: status/reason/missing/
  human_only), `admission_gate(conditions)`, `Round` + `default_round_program()`
  (A01–A10), `propagate_blocked(rounds)` (failure spreads transitively),
  `EvidenceRegister` + `EvidenceItem` + `fingerprint()` (SHA-256; upload alone
  is never sufficient — human sufficiency judgement required), `Thresholds`
  (generic three-tier overall/performance/trivial as caller parameters only),
  `append_event()` / `verify_event_chain()` (hash-chained log, tamper located
  by event number), `record_advisory()` (suggestions logged, numbers never
  changed), `SignOff` (human sign-off invalidated by any later material change).
- **Deliberately NOT integrated:** trial-balance logic, audit materiality /
  sampling / opinion-derivation computation, any financial judgement. The
  lesson's INDEX-ONLY verdict for audit computation stands; only the
  governance patterns entered the engine.
- **Demo result:** `python3 audit_governance.py` → exit 0. Verified: unbalanced
  admission gate fails listing `['balanced']`; A03 failure blocks
  A03–A10; evidence unusable until human judgement; thresholds
  overall=8500.0 / performance=5950.0 / trivial=425.0; tampered event chain
  detected at event 1; advisory rejection logged; sign-off invalidated.

## 2. kosif-audit-studio (public, JavaScript, `"private": true`)

- **Licence:** none declared (no `LICENSE` file, no `license` field in
  `package.json`, `"private": true`). Treated as all-rights-reserved:
  patterns only, no code.
- **Lesson:** `teach/repos/kosif-audit-studio.md` (21 rules). The lesson was
  built from the local copy `~/workspace/books/zips-extracted/kosif-audit-studio-v3.2`
  (read-only); this batch relied on the lesson's documented read and did not
  re-read the local copy.
- **Integrated into:** `engine/audit_governance.py` (shared with #1).
- **Functions (from this repo's patterns):** `Thresholds` (three tiers with
  risk factor 1.00/0.85/0.65 as parameters + `classify()`), `EvidenceItem`
  quality gaps via `EvidenceRegister.gaps()` (no linked risk / no human
  judgement named as gaps), `append_event()` / `verify_event_chain()`
  (hash-chained log), `SignOff` (authority boundary: machine recommends,
  human alone approves; material change voids approval).
- **Deliberately NOT integrated:** money-as-minor-units parsing, Arabic
  normalisation, trial-balance / classification / risk-engine / Benford /
  sampling / ISA-450 / opinion-tree computation, the nine-seat council, the
  voice assistant. Those are audit-domain logic, not engine governance.
- **Demo result:** same run as #1 — `python3 audit_governance.py` → exit 0.

## 3. whatsapp-personal-bridge (public, JavaScript)

- **Licence:** none declared (no `LICENSE` file, no licence field in
  `package.json`, `"private": true`). Treated as all-rights-reserved:
  pattern only, no code.
- **Lesson:** `teach/repos/whatsapp-personal-bridge.md` (16 rules).
- **Integrated into:** `engine/whatsapp_queue.py` — the token-gated job
  queue + pre-authorisation + kill-switch PATTERN as a generic queue.
- **Functions:** `GatedJobQueue(token, authorisation_ttl_seconds=None)` with
  `authorize()` (gate 2), `stop()` (kill-switch: revoke + clear atomically),
  `submit()` (401/403/400 via `QueueError`; validates + normalises at the
  gate), `claim_next()` (FIFO, claiming removes the job — no double
  execution), `pending()` (ids only), `set_executor()` / `status()` (three
  facts only: authorised, queued, executor), `audit_trail()` (control events;
  token never recorded). Token compared in constant time
  (`hmac.compare_digest` on a SHA-256 digest); missing and wrong tokens get
  the identical 401.
- **Deliberately NOT integrated:** the WhatsApp executor itself. This module
  has no network and no WhatsApp code; it only decides whether a job may be
  queued and claimed. Any executor is a separate component.
- **Additions over the source pattern (documented in the module docstring):**
  constant-time token comparison, a claiming executor, optional
  authorisation TTL.
- **Demo result:** `python3 whatsapp_queue.py` → exit 0. Verified: fresh queue
  default-deny; missing/wrong token → identical 401; submit before authorise
  → 403, queue empty; submit after authorise → queued `job-000001`, target
  normalised; bad input → 400, queue unchanged; FIFO claim removes the job;
  stop clears 2 jobs and revokes; submit after stop → 403; audit trail 12
  events, token never recorded; re-authorise works, cleared jobs stay cleared.

## 4. red-rose-outputs (private, Python)

- **Licence:** none declared (no `LICENSE` seen; the lesson notes licence
  presence was never actually verified — 429/404 blocked fetching). Treated
  as all-rights-reserved: criteria only, no media, no code.
- **Lesson:** `teach/repos/red-rose-outputs.md` (20 rules). No output file
  from this repo was ever verified to exist; the lesson's registry is empty.
- **Integrated into:** `engine/rose_quality.py` — render quality-gate
  criteria, measured on files the caller supplies.
- **Functions:** `gate_video()` (frame count via ffprobe `-count_frames`,
  exact resolution, even dimensions, aspect ratio, fps, audio-stream
  presence, first-frame-not-black via ffmpeg + PIL mean luma),
  `gate_image()` (size, even dimensions, not-black via PIL),
  `gate_piece()` (dispatch by extension), `GateReport`
  (`ok` / `issues` / `warns` / `not_checked` / `details`). When ffprobe/
  ffmpeg is absent, video checks are reported in `not_checked`, never
  passed silently. `ok=True` means "passed everything checked", not "perfect".
- **Relation to existing engine code:** `engine/verify_media.py` already does
  low-level ffprobe verification that raises on mismatch. `rose_quality.py`
  is distinct: a report-style gate (issue list + honest `not_checked`) plus
  the first-frame-black check and still-image gating, following the lesson's
  gate pattern. It does not modify `verify_media.py`.
- **Deliberately NOT integrated:** no media copied; no reference registry
  entries (none verified — the registry stays empty by design, per lesson
  rule 4); no visual/manual checks (reported in `not_checked` by design).
- **Demo result:** `python3 rose_quality.py` → exit 0. Verified: good image
  1080×1920 passes (mean luma 32.98); bad image (1081×1920, black) fails
  with 3 issues; generated test video (640×360, 24 fps, 48 frames, no audio)
  passes with first-frame luma 127.1; wrong expectations fail with exactly
  the 2 expected issues (frame count + missing audio). ffprobe 8.1.2 and
  ffmpeg present on this machine.

## 5. ai-style-atlas-prompts (private)

- **Licence:** the source file declares no licence and no copyright notice
  (header: title + entry count + Futurepedia URL only). Nothing in the file
  grants reuse rights.
- **Lesson note:** `teach/attachments/ai-style-atlas-prompts.md` — 86 entries
  verified in the attachments track (file `ai-style-atlas-prompts-FULL.txt`,
  7,744,177 bytes, 104,032 lines, 86 entries, segments read in full,
  lines 95–104032, no gaps). The repo itself is INDEX-ONLY: one-line README
  + opaque 2.4 MB zip (`ai-style-atlas-prompts-FULL.zip`, SHA
  `5d6c13884cd1977267c311bd28ca9d71ddfc2493`), never extracted or inspected.
  The zip was NOT extracted or inspected in this batch either.
- **Integrated into:** `engine/style_atlas_index.py` — taxonomy index only.
- **Functions:** `list_categories()` (14 families + counts, largest first),
  `category_count()` / `entries_in_category()` (case-insensitive),
  `total_entries()` (86), `entry_by_number(1..86)`, `search(query,
  category=None)` (entry names only), `suggest_families_for_topic(topic)`
  (from the lesson's own topic→family guidance, rules 2/31–35),
  `describe_entry()`. Import-time assertions enforce 86 entries, 14
  families, numbers 1–86 exactly once. Largest family Retro Digital (8);
  smallest Cosmic & Psychedelic (2).
- **Deliberately NOT reproduced:** no prompt text verbatim anywhere in the
  module — entry names are titles, not prompts. No atlas code embedded.
  Style *rendering* stays in the Pen's own style modules.
- **Demo result:** `python3 style_atlas_index.py` → exit 0. Verified:
  86 entries / 14 families; search "paper" → 3 hits (Papercraft Models,
  Cut-Paper Diorama, Ebru Paper Marbling); topic "ocean biology" →
  Light & Imaging; invalid number/category rejected.

## 6. app (private, JavaScript) — REACHABLE NOW (was BLOCKED/404 in Dec 2026)

- **Licence:** none declared (no `LICENSE` file in the root listing).
- **Live check 2026-12-04:** root listing returned 17 entries at ref
  `4fa8a7c2a6a81a7c901d79465b12b6cd761ec24b`: `.env.example`, `.github/`,
  `.gitignore`, `README.md` (2,424 bytes), `app/`, `basma_media.py`
  (13,715 bytes), `docs/`, `index.html` (267,143 bytes), `index.tsx`,
  `metadata.json`, `package.json`, `public/`, `scripts/`, `src/`,
  `tests/`, `tsconfig.json`, `vite.config.ts` (24,270 bytes).
- **What it is (from README.md, read 2026-12-04):** "Basma Studio — بصمة
  ستوديو": Arabic-first AI video editing and motion graphics. The current
  editor is implemented primarily in `index.html` (over 1 MB); the small
  React component in `src/App.tsx` is not the current editor. Node 22+,
  Vite; server-side Gemini/Claude proxies in `vite.config.ts`; local media
  extraction via `basma_media.py` on port 8771.
- **Module created:** NONE. Reasons: (a) no licence declared — nothing may
  be copied; (b) it is a web app + AI-API-proxy UI, not an engine capability
  the Pen lacks (the Pen already has its own render/montage pipeline);
  (c) only the README was read — no pattern was verified from code.
- **Security flag (from the README itself, NOT acted on):** the README warns
  that prior commits include a tracked `.env.local` whose API credentials
  must be rotated by their account owner and purged from Git history.
  I did not open, fetch or inspect that file. Owner action needed:
  rotate the credentials and purge the file from history.
- **Skipped:** patterns only; no code.

## 7. new (public) — docs only

- **Licence:** none seen (no `LICENSE` in the listing; the repo contains
  only a docs tree).
- **Live check 2026-12-04:** root listing returned a single directory,
  `docs/`, at ref `e0a0cc351f6620416a649f62b05d00c83bed5848`.
  `docs/` contains one directory, `docs/superpowers/`, which contains two
  directories: `plans/` and `specs/`. No code files, no README, no licence.
- **Module created:** NONE. A docs-only repo (plans/specs) holds no
  integratable, licence-clean engine capability; nothing to re-implement
  as working code from a bare directory listing.
- **Skipped:** record only.

## 8. mafateeh-al-tharwa (public, HTML per Dec 2026 record) — CORRECTION

- **Licence:** none declared (no `LICENSE` file in the root listing).
- **Live check 2026-12-04:** the Dec 2026 record ("2 tiny files only,
  BLOCKED") is OUT OF DATE. Root listing at ref
  `a182735f5523f0b99a046c96416416e6d7760e41` returned 24 entries: trigger
  marker files (`.audio-generation-trigger`, `.deploy-v36-audiobook-trigger`,
  `.gemini-probe-trigger`, `.gemini-tts-diagnose-trigger`), `.github/`,
  `.openai/`, `.v31-patch/`, `DEPLOY_TRIGGER.md`, `FEATURES-MASTER.md`
  (4,953 bytes), `GEMINI_TTS_DIAGNOSTIC.md`, `GEMINI_TTS_PROBE.md`,
  `app/`, `build/`, `db/`, `drizzle.config.ts`, `drizzle/`,
  `eslint.config.mjs`, `next.config.ts`, `package-lock.json` (380,145 bytes),
  `package.json` (1,569 bytes), `postcss.config.mjs`, `public/`,
  `scripts/`, `tests/`, `tsconfig.json`, `vite.config.ts`, `worker/`.
  This is a substantial Next.js/Drizzle app (v36 audiobook/Gemini-TTS
  triggers suggest an audiobook feature), not 2 tiny files.
- **Module created:** NONE. Reasons: (a) no licence declared; (b) only the
  root listing was read — no code was read, so no specific engine-relevant
  pattern was verified; (c) it is a web app, not an engine component.
- **Skipped:** record only; needs a pattern-study pass + owner decision
  before any integration.

## 9. mafateeh-al-tharwa2 (public, HTML per Dec 2026 record) — CORRECTION

- **Licence:** none declared (no `LICENSE` file in the root listing).
- **Live check 2026-12-04:** the Dec 2026 record ("zero files") is OUT OF
  DATE. Root listing at ref `fc8518662be5511cc7b09d5317875a7677a343b1`
  returned 18 entries, mirroring #8: `CLOUDFLARE-UPLOAD-NOTES.txt`,
  `UPLOAD-NOTES.txt`, `app/`, `build/`, `db/`, `drizzle.config.ts`,
  `drizzle/`, `eslint.config.mjs`, `next.config.ts`, `package-lock.json`
  (380,145 bytes — identical size/SHA to #8's), `package.json`,
  `postcss.config.mjs`, `public/`, `scripts/`, `tsconfig.json`,
  `vite.config.ts` (303 bytes — differs from #8's 1,816 bytes), `worker/`,
  `wrangler.json`. Same app lineage as #8 (shared `build/` and `db/`
  tree SHAs), with its own upload notes and a Cloudflare wrangler config.
- **Module created:** NONE. Same reasons as #8: no licence, no code read,
  web app, no verified engine-relevant pattern.
- **Skipped:** record only.

## 10. dash (`-`, public) — OUT-OF-SCOPE, confirmed not found

- **Live check 2026-12-04:** `get_file_contents` for repo `dash` returned
  an error: `GET https://api.github.com/repos/kosif199022-jpg/dash:
  404 Not Found`.
- **Module created:** NONE (as instructed — out of scope).
- **Skipped:** record only; repo does not exist / is not accessible under
  that name.

## 11. kosif-wow (public) — EMPTY, confirmed

- **Licence:** n/a (no files).
- **Live check 2026-12-04:** `get_file_contents` returned an error:
  `failed to get default branch reference: GET
  https://api.github.com/repos/kosif199022-jpg/kosif-wow/git/ref/heads/main:
  409 Git Repository is empty.`
- **Module created:** NONE (as instructed — do not create a module for it).
- **Skipped:** record only; repo is empty.

---

## Verification summary (exact commands, from `engine/`)

```text
$ python3 -m py_compile audit_governance.py whatsapp_queue.py rose_quality.py style_atlas_index.py
(all OK, no output)

$ python3 audit_governance.py        # exit 0 — "checks passed"
$ python3 whatsapp_queue.py          # exit 0 — "checks passed: token-gated queue + pre-authorisation + kill-switch"
$ python3 rose_quality.py            # exit 0 — "checks passed"
$ python3 style_atlas_index.py       # exit 0 — "checks passed"
```

## Open items for the parent / owner

1. **`app` security flag:** README warns a tracked `.env.local` with live API
   credentials sits in prior commits — owner must rotate the credentials and
   purge the file from Git history. Not opened or inspected by this worker.
2. **mafateeh-al-tharwa / mafateeh-al-tharwa2 are real apps now** (Next.js +
   Drizzle, v36 audiobook/Gemini-TTS work) — the Dec 2026 "tiny/empty"
   records are stale. No licence declared; any future integration needs a
   pattern-study pass and an owner decision.
3. **`new` is docs-only** (`docs/superpowers/plans|specs`) — nothing to
   integrate unless the owner wants its plans/specs distilled as lessons.
4. **No engine file was modified and nothing was pushed.** The four new
   modules are standalone; the 10-minute merge cron (standing rule) will
   pick them up for main.
