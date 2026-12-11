# SUMMARY — Deep Read of 100-superskills, ranks 51–114

- **Repo:** `kosif199022-jpg/100-superskills` (branch `main`, `skills/<name>/SKILL.md`)
- **Read:** 2026-12-02, by one worker; GitHub via the connector CLI (`get_file_contents`), small sequential batches.
- **Scope:** ranks 51–114 = 64 skills (ranks are alphabetical positions in `skills/`).

## Counts — and a settled question

| Outcome | Count |
|---|---|
| Deeply read from a freshly fetched `SKILL.md` (full text) | 59 |
| Already covered in wave 9 (adaptation + verbatim source read on disk, not re-fetched) | 4 |
| **Total covered with substance** | **63 / 64** |
| Blocked (HTTP 429, twice — first pass and a single delayed retry) | 1 |

- **Total skill count SETTLED: 114.** A live `skills/` directory listing returned exactly 114 directories, in the same alphabetical order as the rank 1–50 adaptations. The old "110 vs 114" uncertainty is resolved: the README's "110" is wrong (or out of date); the repo holds **114** skills. The full inventory is saved at `skills-inventory.txt` in this directory.
- **Blocked:** rank 101 `technical-docs-readme` only. Ranks 54 (`invoices-quotes-contracts`) and 113 (`word-documents-pro`) were 429-blocked in the first pass and recovered on a single delayed retry; both are now read and written up in their decade files.
- **Already covered (wave 9):** rank 55 `kinetic-typography-arabic`, rank 81 `pro-video-editor-ffmpeg`, rank 95 `storyboard-shotlist`, rank 105 `trend-animation-styles`. Their adaptations were re-read for this summary; nothing was re-fetched.
- **No secrets, no credentials** were fetched, opened or copied. The plugin was never installed; `porter-1/INSTALL.ar.md` was not followed. Nothing was pushed to GitHub; no living-pen code was changed — this is analysis only.

## Full rank list, 51–114

| Rank | Skill | Status |
|---|---|---|
| 51 | ideation-100-ideas | read |
| 52 | image-critique-reverse-prompt | read |
| 53 | image-prompt-forge | read |
| 54 | invoices-quotes-contracts | read (retry after 429) |
| 55 | kinetic-typography-arabic | wave 9 |
| 56 | kosif-mimic | read |
| 57 | kosif-montage-motion | read |
| 58 | kosif-one | read |
| 59 | kosif-social | read |
| 60 | landing-page-premium | read |
| 61 | language-coach-arabic-english | read |
| 62 | legacy-code-migration | read |
| 63 | llm-judge-eval-lab | read |
| 64 | llm-judge-evals | read |
| 65 | market-competitor-research | read |
| 66 | math-science-tutor | read |
| 67 | mobile-app-builder | read |
| 68 | motion-director-pro | read |
| 69 | music-song-brief | read |
| 70 | newsletter-email-marketing | read |
| 71 | notebooks-python-analysis | read |
| 72 | office-prompts-library | read |
| 73 | pdf-forms-reports | read |
| 74 | performance-optimization | read |
| 75 | photo-lighting-plan | read |
| 76 | pitch-deck-investor | read |
| 77 | pixel-art-game-assets | read |
| 78 | pixel-studio-painter | read |
| 79 | podcast-production | read |
| 80 | powerpoint-decks | read |
| 81 | pro-video-editor-ffmpeg | wave 9 |
| 82 | product-photo-mockups | read |
| 83 | prompt-architect-reasoning-models | read |
| 84 | prompt-injection-defense | read |
| 85 | prompt-master-pro | read |
| 86 | python-pro | read |
| 87 | rag-knowledge-base | read |
| 88 | red-team-premortem | read |
| 89 | reels-shorts-factory | read |
| 90 | research-deep-citations | read |
| 91 | security-audit-stride | read |
| 92 | seo-content-architecture | read |
| 93 | software-architecture-adr | read |
| 94 | sql-data-analysis | read |
| 95 | storyboard-shotlist | wave 9 |
| 96 | storytelling-scripts | read |
| 97 | strategy-decision-sensitivity | read |
| 98 | structured-output-json | read |
| 99 | svg-illustration-icons | read |
| 100 | system-prompt-architect | read |
| 101 | technical-docs-readme | **BLOCKED (429)** |
| 102 | testing-suite-complete | read |
| 103 | thumbnail-social-graphics | read |
| 104 | translation-localization-ar | read |
| 105 | trend-animation-styles | wave 9 |
| 106 | typescript-node-pro | read |
| 107 | ui-motion-microinteractions | read |
| 108 | video-editing-captions | read |
| 109 | video-prompt-director | read |
| 110 | voiceover-tts-direction | read |
| 111 | web-scraping-automation | read |
| 112 | website-design-system | read |
| 113 | word-documents-pro | read (retry after 429) |
| 114 | youtube-channel-strategy | read |

Per-decade coverage: 51–60: 9 read + 1 wave 9 + 0 blocked · 61–70: 10 read · 71–80: 10 read · 81–90: 9 read + 1 wave 9 · 91–100: 9 read + 1 wave 9 · 101–114: 12 read + 1 wave 9 + 1 blocked.

## Top 10 most valuable skills for thinking / montage / programming

1. **kosif-montage-motion (57) — montage ★ #1 overall.** A whole Arabic-first motion/montage studio (v6.3, 44 KB): JSON timeline → film, Voice2Motion, `verse` sound→typographic films, beat-cut, karaoke captions, silence cuts, per-platform export, review page, render sharding, and the §5 delivery gate. Take the gate, the Arabic word-mask rule (whole words move, letters stay joined), the 5-second film unit, and the speed rules. Its kinetic parts apply to motion films; lyric videos use only its `verse` structure through restrained-mode typography.
2. **motion-director-pro (68) — montage direction.** The direction doctrine: one carrier body inherited scene-to-scene, the body test per beat (phrase + body + surface), 60/20/20 camera budget, only 4 motion aids (slam/snap/drive/settle), the 8-second gate, and motion measured frame-by-frame against a reference floor (`motion_energy.py`). "A good film has 6 scenes; a slide deck has 10."
3. **pixel-studio-painter (78) — programming + montage.** A sibling engine: painter-order drawing as the film itself, exact redraw verified to zero pixels different, sandboxed execution of pasted/AI code (separate process, 120 s timeout, danger scan + user confirmation), a measured realism judge, and honest vectorisation. The closest existing skill to living-pen's own "living pen" concept.
4. **llm-judge-eval-lab (63) — thinking.** The rigorous eval science: one judge per criterion with quoted evidence, standard + adversarial judge panel with σ-gap arithmetic, position-bias shuffling, multi-vendor judges, executable assertions before any judge, Cohen's κ calibration against humans, pass@k/pass^k, exit-3 regression gate. The judged layer living-pen's gates still lack.
5. **prompt-architect-reasoning-models (83) — thinking.** Model-class-first prompt architecture: no thinking scaffolding on thinking models, 14 reasoning patterns with costs, the 4-grade structured-output enforcement ladder ("validity is not correctness"), the 5-layer injection shield, and the A/B/C efficiency frontier. The prompt doctrine for living-pen's own agents.
6. **kosif-mimic (56) — montage.** The reference-rebuild workflow: analyse a reference video into shot/transition/text spec sheets, match fonts (~80 free Arabic faces, honest substitution), source replacement footage, replay measured transition curves, keep the original audio — "audio and text are copied, footage is new." The most directly usable rebuild workflow after rank 57.
7. **kosif-one (58) — thinking/orchestration.** Single-front-door routing with a route table, combine rules (p_yes ≥ 0.6, max 4 routes, one palette/font set), and the "full power" pre-flight checklist for every video job. Adopt the pattern, not the Jev MCP dependency.
8. **structured-output-json (98) — programming.** The contract layer for every living-pen JSON plan: schema first (including failure shapes), strongest enforcement mechanism, parse → validate → repair (bounded, 3 attempts) → fail closed. Generalises the engine's existing `validate_shots` to all plan JSONs.
9. **system-prompt-architect (100) — thinking.** The template for living-pen's own system prompt: identity, per-section token budget, stable-first ordering for caching, decisive parts at the edges, positive rules then limits-with-alternatives, one full example, lint + 3-case test.
10. **video-editing-captions (108) — montage.** The delivery spec in one place: captions 42 chars/line, 2 lines, 1–7 s, word-start sync; audio −14 LUFS, peak −1 dBTP, music under speech −18 dB; H.264 yuv420p. These numbers recur across ranks 57/79/81/108 — the corpus-wide consensus for delivery. Also closes the last of the 3 extractor-named skills no earlier worker had read (with rank 99, svg-illustration-icons).

Honourable mentions: `pro-video-editor-ffmpeg` (81, wave 9 — EDL → ffmpeg assembly, the finishing stage), `storyboard-shotlist` (95, wave 9 — the planning contract the engine already runs on), `rag-knowledge-base` (87 — the retrieval layer for the books programme, with Arabic FTS5 normalisation), `prompt-master-pro` (85 — the 8-section prompt formula + blind-spot hunting), `testing-suite-complete` (102 — risk-map-first testing), `kosif-mimic`'s partner `video-prompt-director` (109 — the shot formula), `voiceover-tts-direction` (110 — 2.3–2.7 words/second timing for lyric films), `software-architecture-adr` (93 — ADRs + kill criteria for the spec-only stages).

## Cross-cutting patterns (the rebuild, in the corpus's own words)

These ideas recur across dozens of skills and are the real haul — each is stated once here, rebuilt in my own words, and attributed to the ranks where it appears:

- **Locks (53, 82, 109).** Character Lock / Style Lock / Location Lock / Product Lock: fixed text copied verbatim into every prompt/plan so a character, style or product cannot drift. Living-pen's two characters need a character lock as a fixed header on every scene plan.
- **Gates before delivery (everywhere; sharpest in 57, 63, 68, 81, 98).** No delivery before passing: measured numbers, declared criteria, a named gate. The corpus-wide delivery numbers: −14 LUFS video audio (±1.5), peak ≤ −1 dBTP, music under speech −18 dB, H.264 yuv420p, constant frame rate, duration within ±1 frame of the plan; captions 42 chars/line, ≤2 lines, 1–7 s; hook in the first 1.5 s; exactly one CTA.
- **Arabic rules (53, 57, 75, 78, 87, 99, 104, 110).** Whole words move, letters stay joined; text shaped (reshaper + bidi) before drawing; diacritics on ambiguous words; numbers written as pronounced; Arabic FTS5 normalisation (strip tashkeel, unify alif/ya); Arabic plurals (1/2/3–10/11+); glossary-first terminology; RTL native via logical properties, never patched copies.
- **Honesty engineering (57, 63, 78, 84, 90).** Refuse rather than fabricate: no invented word timestamps, no faked mono music separation, no "identical" without a zero-diff assertion, no equivalence claim without measurement, "not in the source" instead of guessing, failed vendors named, what was NOT done reported in the delivery.
- **Fail closed (57, 63, 84, 98).** `proplan` exits 3 when it cannot validate; repair loops bounded (3 attempts) then a defined error; attack suites must pass 100%; human checkpoints for pay/send/delete/publish.
- **Measure, don't feel (57, 63, 68, 74, 78).** Motion energy per frame, loudness by tool, realism as five numbers, performance before/after, eval scores computed by code from score files — never estimated.
- **Plan before build (51, 58, 62, 68, 88, 93, 95, 97).** Scene list before code, storyboard before render, characterisation tests before migration, pre-mortem before launch, ADRs before building, kill criteria per phase.
- **The prompt stack (05, 83, 84, 85, 98, 100).** Agent instructions (05) + reasoning-model architecture (83) + craft (85) + defence (84) + structured output (98) + system prompt (100) = one complete doctrine for living-pen's agents and its own system prompt.
- **The eval stack (01, 63, 64, 88).** A/B discipline (01) + judge panels (63/64) + red-team pre-mortem (88) = decide between options, judge outputs honestly, attack the plan before launch.
- **The video pipeline, end to end (assembled from 51–114).** Ideate (51) → story/conflict (96) → storyboard/shot list (95) → direct (68) → build (57: timeline/verse/Voice2Motion; 78: painter-order drawing; 53/109: locks + shot formula) → assemble (81: EDL → ffmpeg) → caption/grade (108) → gate (57 §5) → cover (103) → post pack + calendar (59) → channel strategy (114). The two characters are the carrier bodies (68) throughout; the lyric-video branch runs the same pipeline in restrained typography-only mode (55).

## What living-pen should NOT take from ranks 51–114

- The whole plugin (never install it); the Jev live arbiter and `~/.claude/skills/...` paths (environment-specific); the Windows/Edge specifics of the studio tools; any `scripts/` code sight unseen (the `SKILL.md` files are playbooks, not vetted code — `references/sources.md` excerpts are read-only reference).
- Business/doc skills' domains (invoices, contracts, pitch decks, newsletters, SEO, market research) — only their shared discipline transfers.
- The motion flourishes for lyric videos: the user's standing rule (typography only, NO motion graphics) still governs lyric videos; the kinetic skills apply to motion films, and to lyrics only via restrained mode (55) and the `verse` structure (57).

## Files written (this task)

- `rank-51-60.md` — decade analysis (9 read + 1 wave 9 + 0 blocked)
- `rank-61-70.md` — decade analysis (10 read)
- `rank-71-80.md` — decade analysis (10 read)
- `rank-81-90.md` — decade analysis (9 read + 1 wave 9)
- `rank-91-100.md` — decade analysis (9 read + 1 wave 9)
- `rank-101-114.md` — decade analysis (12 read + 1 wave 9 + 1 blocked)
- `SUMMARY.md` — this file
- Supporting (not deliverables): `sources/` (59 fetched `SKILL.md` files, verbatim, for audit), `skills-inventory.txt` (the verified 114-skill list), `fetch_skill.py`, `run_batches.sh`, `digest/` (per-decade reading digests)

All under `~/workspace/living-pen-build/deep/100-superskills/`.

## Open item

- **Rank 101 `technical-docs-readme`:** still HTTP 429 after two attempts (first pass + one delayed retry). Re-fetch after the rate-limit resets; expected to be a documentation/README skill of low-to-medium value. Nothing about its contents is claimed here.
