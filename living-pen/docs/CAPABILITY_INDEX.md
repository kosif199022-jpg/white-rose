# Living Pen — Capability Index

- **Build:** living-pen (kosif199022-jpg/living-pen, "القلم الحي")
- **Date:** 2026-12-02 (final review 2026-12-02)
- **Method:** cross-review reconciled verdicts govern. This index supersedes the earlier extractor-only draft (which counted ADOPT 2 · INDEX-ONLY 14 · OUT-OF-SCOPE 5 · BLOCKED 5 · SKIP-SECRET 1). Evidence base: the 27 `docs/cross-reviews/<repo>.md` files, the extractor reports, the specialist drafts, and the wave-9 + wave-13 skill docs. No GitHub calls were made for this index.
- **Coverage:** 27 source repos, one row each.
- **Definitive counts: ADOPT 1 · INDEX-ONLY 17 · OUT-OF-SCOPE 6 · BLOCKED 2 · SKIP-SECRET 1 = 27.**
- **Verdict rule:** "INDEX-ONLY" always means index entry / reference docs only, take no code verbatim. "Provisional" means the underlying evidence was 429-blocked and must be re-checked before any code adoption.

## Verdict table

| # | repo | verdict | what living-pen takes from it |
|---|---|---|---|
| 1 | 100-superskills | INDEX-ONLY (selected files) | The 8 verified wave-9 skill adaptations as reference docs only (kinetic-typography-arabic in restrained mode, character-animation-2d, claude-animation-studio, trend-animation-styles, cinema-director-7layers, storyboard-shotlist, hyperframes-animation-studio, pro-video-editor-ffmpeg) + the rank 1–50 adaptations as reference (46 fresh docs + 4 ALREADY-COVERED pointers to the wave-9 dirs). Ranks 51–114 of 114 are NOT covered — no dirs exist for them. Do NOT install the plugin. Do NOT follow porter-1/INSTALL.ar.md. Total skill count itself is UNVERIFIED (110 vs 114 in different sources) — no total is stated. |
| 2 | CLOUDFLARE_API_TOKEN | SKIP-SECRET | Nothing. Never opened, fetched or copied. |
| 3 | ai-style-atlas-prompts | INDEX-ONLY | Index entry only (one-line README + 2.4 MB opaque zip, never extracted/inspected). Take nothing. |
| 4 | app | BLOCKED — provisional INDEX-ONLY (patterns only, no code) | Nothing as code. The inventory's "ADOPT selective" is unsupported by any disk evidence; patterns only, pending re-check. |
| 5 | black-dragon-skill | INDEX-ONLY | Index only (README-level). BOOT.md / SKILL.md are HELD-PENDING-REVIEW (prompt-injection / execution-risk check) — neither file, nor any excerpt, paraphrase, or re-implementation of their contents, goes into living-pen. CLAUDE.md was never fetched — a gap, not a safety finding. |
| 6 | dash (`-`) | OUT-OF-SCOPE — NOTHING, no index entry | Nothing, not even an index entry. |
| 7 | fastify-motion-bro | INDEX-ONLY (ADOPT-leaning, UNVERIFIED) | Nothing vendored yet. The ADOPT target was never fetched or read (root listing 429; structure from README only). Index the described engine/pipeline as a future adoption candidate; verify file paths before copying any code. |
| 8 | golden-dragon-alloy-private | ADOPT — already adopted, no new code | Nothing new. The ADOPT rests on the prior local adoption (2026-12-02: 213 files, py_compile 165/165, tests per ADOPTION_REPORT.md), not on this round's porting (only 2 of 8 top-level files ported: `.gitignore`, `SKILL.md`). Do not re-fetch wholesale; do not push to it. Quoting rules: nothing beyond what is already in `engine/` and `docs/ADOPTION_REPORT.md`. Repo-scale figures are UNVERIFIED. Visibility question stays UNRESOLVED (README says PRIVATE; a report that search metadata said public could not be verified from disk). |
| 9 | kosif-atlas | INDEX-ONLY | Searchable index/catalogue reference only; cherry-pick individual licence-compatible skills after review; never bulk-embed. |
| 10 | kosif-atlas-private | OUT-OF-SCOPE — EXCLUDE ENTIRELY | Nothing — not included, imported, adapted, paraphrased or re-implemented. Restricted licences / do-not-redistribute, DO_NOT_INSTALL packages, executables. |
| 11 | kosif-audit-pro | BLOCKED — provisional INDEX-ONLY (patterns only, nothing yet) | Nothing yet until the re-check clears BLOCKED; on re-check, patterns/governance only, no code. |
| 12 | kosif-audit-studio | INDEX-ONLY (provisional) | Index entry only; no files as code. |
| 13 | kosif-omni | INDEX-ONLY (with corrections) | Index + corrected reference notes only; no files verbatim. One-line entry: "One Claude/ChatGPT plugin bundling 46 skills and a stdlib-only MCP server (44 tools at 11.0.0; 52 claimed at a later commit, unverified), a 30-specialist swarm and a 14,708-skill Atlas pack. Its drawing is Windows Paint automation (pen taps), not a stroke/calligraphy engine — no engine code to adopt." |
| 14 | kosif-one | INDEX-ONLY | Index entry + VENDOR.md pointer only; no code. |
| 15 | kosif-render-lab | INDEX-ONLY (provisional on implementation details) | Pattern only (parallel frame-range Actions rendering + lossless join + gating); adopt no code; the 1 staged file is reference only. |
| 16 | kosif-studio | INDEX-ONLY | Index only; the 2 already-staged files stay as reference; port nothing yet. |
| 17 | kosif-tool | INDEX-ONLY (provisional) | Index as reference; take nothing verbatim. |
| 18 | kosif-wow | OUT-OF-SCOPE — EMPTY repo | Nothing. Repo is empty (GitHub 409, no content); no files to carry over; no further porting. |
| 19 | mafateeh-al-tharwa | BLOCKED — take NOTHING | Nothing; do not adopt, do not index as a capability source (2 tiny files — a dated trigger stub and a generic ORM config — are not an assessment). |
| 20 | mafateeh-al-tharwa2 | INDEX-ONLY (take zero files) | Record in the index only; copy nothing. |
| 21 | moon | OUT-OF-SCOPE (index record only, take nothing) | Nothing. |
| 22 | new | UNVERIFIED / BLOCKED — take NOTHING, no capability index entry | Nothing, and no index entry as a capability source. Root structure is now known (single entry `docs/`, no top-level README) but contents are unknown. |
| 23 | red-rose-outputs | INDEX-ONLY | Index only; rendered outputs as visual/quality references; port nothing. |
| 24 | see | OUT-OF-SCOPE (index record only, take nothing) | Nothing. |
| 25 | smart-trial-balance-review | OUT-OF-SCOPE (index record only, take nothing) | Nothing. |
| 26 | think | INDEX-ONLY (provisional) | Index documentation only; no code. |
| 27 | whatsapp-personal-bridge | INDEX-ONLY (provisional) | Pattern only (token-gated queue + pre-authorisation + kill-switch); adopt nothing as code; the 2 staged config files are reference only. |

## What the engine already contains

`engine/` (212 files) is the Living Pen Stage 1 engine + Red Rose CLI, adopted 2026-12-02 from `golden-dragon-alloy-private` (`red-rose/`, `red-rose/living_pen/`), verified: `py_compile` 165/165, `test_living_pen_scene` 3/3, `test_living_pen_v74` 16/17 with 1 expected error (`test_sample`: golden fixture `sample_salam.png` deliberately absent from this tree — see README status box). `rose.py --help` lists 57 subcommands; `rose.py capabilities` reports 78 capabilities, 73 ready, 5 not ready (`pen.video_repaint`, `fusion.frame`, `fusion.render`, `video.preview`, `video.produce`). Stages 2–7 are spec-only. See `docs/PORT_REPORT.md`, `docs/QA_REPORT.md`, `docs/RED_ROSE_INTEGRATION.md`, `docs/ARCHITECTURE.md`.

## Deliberately left out

- **All financial/audit repos** (`-`, `see`, `moon`, `smart-trial-balance-review`, and the audit patterns in `kosif-audit-pro` / `kosif-audit-studio` beyond design references): no audit code, trial-balance logic, materiality, sampling or opinion-derivation code is taken into living-pen.
- **kosif-atlas-private:** nothing taken — restricted licences (no/unidentified licence, non-commercial, proprietary), do-not-redistribute, plus DO_NOT_INSTALL security-blocked packages and executables that must never be run or copied.
- **CLOUDFLARE_API_TOKEN:** nothing taken — secret-named repo, deliberately untouched (no calls, no fetch, no copy).
- **BLOCKED repos** (`mafateeh-al-tharwa`, `new`): nothing taken — take nothing, no capability index entry. (`kosif-audit-pro` is BLOCKED-provisional-INDEX-ONLY: patterns only, nothing yet. `app` is BLOCKED-provisional-INDEX-ONLY: patterns only, no code.)
- **Bulk libraries, not cherry-picked:** the whole 100-superskills plugin (ranks 51–114 unresolved), the whole `kosif-atlas` (~14,793 skills) and its copyleft section, the whole `kosif-omni` plugin, the whole `kosif-one` toolset, the whole `think` framework, the whole motion-style atlas in `kosif-tool`, and the whole `black-dragon-skill` library are indexed only — no bulk import, no unreviewed scripts.
- **Opaque / unverified payloads:** the `ai-style-atlas-prompts` zip was not extracted or inspected; the `code/` and `examples/` trees of `kosif-studio`, the workflow/scripts of `kosif-render-lab`, and the file trees of the partial-429 repos were not verified — nothing from them is adopted until re-checked.
- **Rendered outputs only:** `red-rose-outputs` is an outputs/trials archive, not source code — referenced for quality comparison only, no code taken.
- **Peripheral / non-engine capabilities:** WhatsApp automation, mobile/iOS/telephone control and desktop automation in `think`, and the WhatsApp bridge executor itself are out of the pen engine; only the queue/authorisation/kill-switch pattern is indexed.
- **Held for safety review:** `black-dragon-skill` `BOOT.md` / `SKILL.md` (HELD-PENDING-REVIEW) — no excerpt, paraphrase, or re-implementation.
- **Secrets and credentials:** no tokens, `.env` files, keys or credentials were fetched, opened or copied from any repo (including the `.env.local` history note in `app`); nothing secret is taken into living-pen.
- **Golden fixture:** `sample_salam.png` stays out unless the owner rules otherwise (see README status box).
