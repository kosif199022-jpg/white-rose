# Cinema skill — merged into the Living Pen (2026-12-08)

Source: the owner's `cinema-skill.zip` (12 Markdown files, 2,310 lines,
no code). The files here are verbatim copies of that skill, kept with
the creator's attribution and method intact. The skill itself is
Blender + Higgsfield (GPT Image 2.6 reference frames, Cycles 4K
renders) — neither runs on this VM, so the Living Pen ports only the
portable core into code (see below). Nothing here adds a Blender or
Higgsfield dependency to the engine.

## What was ported into code (executable, tested)

`film_check.py` — cinema house rules as machine checks, and the
shot-brief builder, all code-only and deterministic:

- `cinema_shot_plan(...)` — validated shot brief in the cinema skill's
  Step-3 layout (Shot / Design / Animation / Lighting / Finish /
  Assets / Output). Adapted: 1080×1920 (9:16) or 1920×1080 (16:9),
  30 fps, local demo scale 540×960; durations follow the skill —
  widget 3 s, cinematic 4–6 s, slow reveal 8 s.
- `cinema_brief_text(plan)` — the brief rendered in the Step-3 layout.
- `cinema_house_check(plan, layers=())` — findings in the same
  `Finding` shape as the rest of `film_check.py`:
  `cinema_camera_move` (camera must move; orbit 10–40°),
  `cinema_parallax` (≥2 depth layers moving at different rates),
  `cinema_text_in_frame` (on-screen text fully inside the frame at
  start / middle / end — the orbit-drift bug the skill learned),
  `cinema_one_idea` (elements revealed one after another, never all
  at once), `cinema_light` (key light present; rim or fill),
  `cinema_light_haze` (haze/mist so the subject sits in something),
  `cinema_grain` (grain ≤ 0.05 — "very little grain"),
  `cinema_bloom` (thin bright edge, never a flat uniform glow),
  `cinema_label_square` (callout labels square to the camera),
  `cinema_duration` (duration fits the shot kind).
- `cinema_check_report(plan, layers=())` — pass/fail + counts dict.
- Wired into the main QA path: `check_storyboard` / `check_report`
  accept `cinema_plans={shot_id: plan}` and run the house checks
  alongside the existing rules.
- Demo: `demo_film_check.py` — a good case-file shot (0 findings)
  vs a deliberately bad one (every rule fires), plus a rendered
  start/middle/end test-frame contact sheet + MP4 in `film_demo_out/`.

The cinema skill's shots are silent; the local pipeline keeps its
audio handling untouched (audio is checked, never stripped).

## Recipe → Living Pen mapping

| Cinema recipe | Closest Living Pen capability now | Status |
|---|---|---|
| Documentary: labelled hero objects (Station Nine) | `cinema_house_check` callout rules; `film_check` label geometry | Ported (checks) |
| Documentary: see-through anatomy (Shark X-Ray) | `film_pipeline.anatomy_figure_plan` | Exists |
| Documentary: globe highlight | — | Queued |
| Case File: desk + page reveal | `film_pipeline.evidence_wall_plan` | Exists |
| Case File: Detective HUD (floating displays) | — | Queued |
| Case File: Maze Searchers (huge set, tiny figures) | — | Queued |
| Case File: Statue Price Band | — | Queued |
| Case File: Pulp Magazines | — | Queued |
| Case File: Light Table (layered evidence) | `film_pipeline.evidence_wall_plan` | Exists (partial) |
| Case File: Shattered Glass title card | — | Queued |
| Astronaut: figure adrift + menu | — | Queued |
| Astronaut: collectible card reveal | — | Queued |
| Puppet Master: hand, strings, callout card | — | Queued |
| UI widgets: fingerprint / map scan / code entry | — | Queued |
| Maps & data: route trace, bar/line charts, timeline, crowd stat, versus | `film_pipeline.graph_countup_plan` (counts only) | Queued (per-recipe plans) |
| Product: turntable, exploded view, logo reveal, kinetic quote, lower third, phone screen | `film_pipeline.lower_third_plan` (lower third only) | Queued (rest) |
| Archive: photo parallax, newspaper, retro TV, war-room table, terrain flyover | `film_composite.terrain_height_plan` (terrain only) | Queued (rest) |
| Worlds: city at night, neural net, DNA, domino chain, money stacks, miniature room, abstract loop | `film_check.loop_plan` (loop only) | Queued (rest) |
| Blender playbook / craft & techniques | Not portable (Blender-only); read as method reference | Docs only |
| Rescue guide (fix-first table, 7 questions) | Mirrored by `cinema_house_check` hints | Ported (as hints) |

Honesty note from the source, kept: the last four recipe files
(maps-and-data, product-and-brand, archive-and-history,
worlds-and-metaphors) are an **extended library of untested prompts**
— written to the same method, not yet rendered. Treat them as models
to port, not as proven shots; the port above does not claim them
rendered.

## What is docs-only (not ported, and why)

- `blender-playbook.md` — Blender scene setup, Cycles settings,
  version notes. No Blender on this VM; read it when a shot moves
  to a real Blender machine.
- The reference-frame step (Higgsfield GPT Image 2.6, 4K) — paid,
  no key connected. The local equivalent is the Living Pen's own
  test-frame rule: build to an approved still, prove it with one
  frame, then render (cinema Step 5, now enforced by
  `cinema_house_check` on the plan before any render).
- The 4K / under-3-hours render budget — the local pipeline renders
  540×960 demos and 1080×1920 delivery on 4 CPU / no GPU; the
  budget is adapted, not copied.

## Queued for later dev-10min runs

Per-recipe plan ports, in priority order: documentary callout card
plan → map route trace plan → product turntable plan → archive photo
parallax plan → miniature room plan → domino chain plan. Each one is
a separate slice: plan builder + render + test + proof artifact,
same quality gate as this merge.
