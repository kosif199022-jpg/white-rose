# Batch A — Skill Atlases: engine integration report

Owner order 2026-12-04: integrate the owner's repos' capabilities into
the Living Pen ENGINE as real working code — not just lessons.
Batch A covers the three skill-atlas repos: `100-superskills`,
`kosif-omni`, `kosif-atlas` (all owned by kosif199022-jpg on GitHub).

**Method (all three repos):** read-only via the GitHub connector
(root listings, `search_code` snippets, and the existing lesson files
in `teach/repos/`). No repo code was run, built, tested or installed;
no plugin was installed; nothing was pushed to GitHub; no existing
engine file was modified. All three deliverables are NEW files under
`engine/`, written from scratch in the house style of
`engine/film_styles.py` (docstring naming source repo + licence +
"written from scratch, no code copied", deterministic, stdlib-only,
strict input validation, functions + a demo under
`if __name__ == "__main__":`).

**Pre-check for duplicates:** `grep -ri` over `engine/` found no
existing module covering these capabilities (`superskills_forge`,
`omni_council`, `atlas_router` did not exist). `knowledge_router.py`
is different work — SQLite retrieval over fused knowledge descriptions,
not a skill-catalogue search adapter with a licence filter — so there
is no overlap.

**Verification (all three, run 2026-12-04 ~22:05 +03):**

```bash
cd ~/workspace/living-pen-build/engine
python3 -m py_compile superskills_forge.py omni_council.py atlas_router.py
# py_compile: exit 0
PYTHONPATH=. python3 superskills_forge.py   # RESULT: 8/8 checks passed, exit 0
PYTHONPATH=. python3 omni_council.py        # RESULT: 14/14 checks passed, exit 0
PYTHONPATH=. python3 atlas_router.py        # RESULT: 9/9 checks passed, exit 0
```

Two demo bugs were found and fixed during verification (both in the
new code, not in any source repo): `omni_council.py` — the abstain
stance lacked a `concerns` key (KeyError in the red-team round); the
regression-gate demo used a 0.01 drop that is correctly classified as
noise, so the demo now uses a 0.03 drop (0.77 vs 0.80 baseline) for
the exit-3 case.

---

## 1. 100-superskills (public, Python)

- **Licence:** MIT — `LICENSE` file at the repo root ("MIT License",
  copyright (c) 2026 Kosif), confirmed by the existing lesson
  `teach/repos/100-superskills-animation-direction.md`. Note from that
  lesson: excerpts in each skill's `references/sources.md` keep their
  own owners' licences (some Apache-2.0, e.g. `remotion-video-builder`,
  `gsap`; one WTFPL component) — none of that code is copied here.
- **What was read:** the animation-direction lesson (5 SKILL.md files
  read in full by the lesson author + 4 written references), the
  verification-eval lesson, the repo root listing, and `search_code`
  snippets for `storyboard-shotlist` / `video-prompt-director`.
- **Integrated — `engine/superskills_forge.py`** (original planning /
  checking code distilled from the 8 verified adaptations):
  - `kinetic_typography_plan(text, ...)` — kinetic-typography-arabic:
    word timings at 2.5 words/second, words grouped into frames of at
    most 8, each word entering from a partial state and settling at
    60% of its move.
  - `seven_layer_plan(scene)` — cinema-director-7layers: validates all
    7 scene layers (identity, world, action/physics, camera/lens,
    lighting, materials/atmosphere, colour/story) and names the
    missing ones.
  - `body_test(beat)` + `storyboard_shotlist(scenes)` —
    storyboard-shotlist / motion-director-pro: the body test (a word
    is not a body) and a shotlist builder with the 4–7-scene film
    gate (10 scenes = slides).
  - `dur_for(distance_px)`, `camera_budget_check(...)`,
    `spring_settle_time(...)` — hyperframes-animation-studio /
    character-animation-2d / claude-animation-studio /
    trend-animation-styles: duration grows with distance
    (0.35s + 1.35ms/px), the 60/20/20 camera budget, and a
    critically-damped-ish spring settle time with overshoot.
  - `ffmpeg_edit_plan_check(plan)` — pro-video-editor-ffmpeg: the
    delivery gate (H.264 / yuv420p, −14 LUFS ± 1.5, true peak ≤ −1 dB,
    zero black/frozen frames). Checks the plan only; never runs ffmpeg.
  - **Demo result:** `PYTHONPATH=. python3 superskills_forge.py` →
    `RESULT: 8/8 checks passed`, exit 0.
- **Skipped + reason:**
  - `scripts/` in the source skills (e.g. `motion_energy.py`,
    `motion.py`, `kmotion.py`) — never read, never run, never copied;
    their ideas were re-implemented from the lesson rules (hard rule).
  - The `hyperframes` / Puppeteer / Edge runtime and the Windows/Edge
    paths of the source environment — the method was taken, not the
    tooling (same exclusion as the lesson).
  - KOSIF Motion effect presets (rain, steam, sparkle) as ready-made
    effects — only the seeded-randomness idea is used; no presets.
  - Lyric-video work — out of scope for this batch; the user's
    standing rule (typography only, no motion graphics) still governs
    that track.

## 2. kosif-omni (private, Python)

- **Licence:** none declared at the repo root — no `LICENSE` file at
  the root (the connector's lookup resolved only per-skill `LICENSE`
  files under `skills/`). Recorded as "none declared (root);
  per-skill licences only". All code here is original, so no licence
  is being relied on for copying.
- **What was read:** the repo root listing, the `mcp-server/kosif_mcp`
  directory listing (`tools_core.py`, `tools_council.py`,
  `tools_scripts.py`, `registry.py`, `skillindex.py`, `atlas.py`, …),
  and `search_code` snippets for the Genius Council
  (`tools_council.py`: "40 elite + 1,000 scholars, deterministic
  panel selection, session protocol"; `roster.py`: elite + scholars;
  `02-genius-council.md`: "independent opinion → red team → verifier
  → revision → verdict", 51 domains, fixed 500-profile overlay).
  No kosif-omni lesson existed in `teach/repos/` — this integration
  is new ground, not a lesson repeat.
- **Integrated — `engine/omni_council.py`** (pure stdlib planning /
  assessment code):
  - `select_panel(question, size=5)` — deterministic panel selection
    from an original 8-role roster (director, animator, editor,
    writer, physicist, critic, verifier, sound designer) ranked by
    domain-keyword overlap with a stable hash tiebreak. The roster is
    our own generic roles, not the source's 40 elite / 1,000 scholars.
  - `deliberate(question, evidence, ...)` — the full session protocol
    (independent opinion → red team → verifier → revision → verdict)
    over caller-supplied evidence lines; verdict passes only when
    every panellist supports and consensus ≥ 0.8. Opinions are
    deterministic scores from the supplied evidence, never invented
    facts.
  - `pass_at_k` / `pass_pow_k` / `held_out_eval` — paired held-out
    evaluation (capability vs reliability) with an overfit-gap flag.
  - `regression_gate(baseline, current)` — declared-before-run gate:
    a drop beyond the 0.02 noise tolerance is a hard fail with exit
    code 3.
  - `readiness_gate(checks)` — all checks must pass; every failing
    check is named.
  - `ToolRegistry` — deterministic MCP-tool registry in the shape of
    the source's stdlib server: tools declared with a schema
    (type / required / enum), validated before dispatch, handlers are
    plain local callables. No network, no subprocess, no shell.
  - **Demo result:** `PYTHONPATH=. python3 omni_council.py` →
    `RESULT: 14/14 checks passed`, exit 0.
- **Skipped + reason:**
  - The 52-tool MCP server itself (network/stdio server, live tools)
    — not ported; only the registry *pattern* (spec + validation +
    dispatch) was re-implemented. A live MCP server is a separate
    build decision.
  - The 30-specialist swarm and the 1,000-scholar roster — not
    embedded; the 8-role roster is a deliberation scaffold, and the
    swarm's skill-pack generation tools were not read in full.
  - The built-in KOSIF Atlas (14,708 skills) — not embedded; see
    `atlas_router.py` for the curated search adapter instead.
  - The `chatgpt/custom-gpt` knowledge files — read only as snippets
    for the protocol shape; not copied or embedded.

## 3. kosif-atlas (public, Python)

- **Licence:** MIT per skill, as recorded in each skill's own
  `SOURCE.md` / `LICENSE` (confirmed by the existing lesson
  `teach/repos/kosif-atlas-verification-evaluation.md` for the 16-skill
  verification cluster; no root `LICENSE` file — the lookup resolved
  only per-skill `LICENSE` files). The copyleft section (85 skills /
  56 plugins, listed in the repo's `index-copyleft.json` /
  `EXCLUDED-copyleft.md`) is DO-NOT-EMBED.
- **What was read:** the repo root listing (including
  `EXCLUDED-copyleft.md`, `EXCLUDED.md`, `NOTICES.md`), the first
  1,000 entries of the `skills/` listing (numeric-prefixed plugin
  folders), and the verification-evaluation lesson (16 skills with
  exact paths).
- **Integrated — `engine/atlas_router.py`** (search/index adapter, NOT
  a bulk copy — 40 curated entries out of 14,793):
  - `INDEX` — 40 curated entries: the 16-skill verification cluster
    (exact repo paths from the lesson) + 24 entries observed in the
    `skills/` listing across animation-video (3), agents (6),
    development (10), data (2), security (2), ai-tooling (1).
  - `search(query, limit, engine_safe_only, category)` — token-scored
    search (name ×4, category ×2, keyword ×1); copyleft excluded by
    default.
  - `route(task, limit)` — best engine-safe matches plus a
    `blocked_note` when the best overall match is copyleft
    (lesson-only).
  - `is_copyleft(entry)` / `engine_safe_entries(...)` / `add_entry(...)`
    / `licence_report(...)` — the licence guard: copyleft licences
    (GPL/AGPL/LGPL family) and the atlas's `x-` copyleft folder
    prefix are never engine-usable; `add_entry` refuses unrecognised
    licence values.
  - **Demo result:** `PYTHONPATH=. python3 atlas_router.py` →
    `RESULT: 9/9 checks passed`, exit 0 (includes the copyleft-guard
    test with a synthetic `x-` entry, which is dropped from engine use).
- **Skipped + reason:**
  - Bulk embedding of the 14,793-skill atlas — explicitly forbidden
    by the task; the curated index is a signpost, not a copy.
  - The entire copyleft section (85 skills / 56 plugins) — lesson-only
    by licence; no copyleft entry is in the index and the guard blocks
    any that is added later.
  - Per-skill `SKILL.md` contents beyond the verification cluster —
    not read; the index records names/categories/paths only, so the
    router can point at a skill for later lesson work without
    claiming its content.
  - `NOTICES.md` (564 KB) — not read; licence attribution for the
    indexed skills is recorded per skill in the source repo.

---

## Summary

| Module | Source repo | Checks | Exit |
|---|---|---|---|
| `engine/superskills_forge.py` | 100-superskills (MIT) | 8/8 | 0 |
| `engine/omni_council.py` | kosif-omni (no root licence) | 14/14 | 0 |
| `engine/atlas_router.py` | kosif-atlas (MIT per skill) | 9/9 | 0 |

Total: 3 new modules, 31/31 demo checks passing, `py_compile` clean.
Nothing pushed, nothing installed, no existing engine file touched,
no repo code run or copied, no copyleft code embedded.
