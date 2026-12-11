# SKILL_ADAPTATION.md — storyboard-shotlist (Superskill 12)

- **Skill:** `storyboard-shotlist` — الستوري بورد وقائمة اللقطات (Storyboard & Shot List)
- **Source repo:** `kosif199022-jpg/100-superskills`, path `skills/storyboard-shotlist/SKILL.md`
- **Source version:** 1.2.0 (superskill 12, part of «100 مهارة خارقة», composed from the KOSIF Atlas)
- **Target repo:** `kosif199022-jpg/living-pen` (القلم الحي / Living Pen)
- **Fetched:** 2026-12-02. GitHub calls used: 3 of 4 allowed (root listing, SKILL.md, `references/sources.md`). No HTTP 429 encountered. Not blocked.
- **Verbatim source:** `SOURCE_SKILL.md` in this directory (byte-identical copy of the fetched SKILL.md).
- **Second file fetched:** `skills/storyboard-shotlist/references/sources.md` (20,838 chars) — reference excerpts from the Atlas skills this skill is composed from (video-content-strategist, creator-script-agent, video-script, etc., MIT/Apache-2.0). Read-only reference; no code from it is executed. Not copied into this staging dir (only SKILL.md is reproduced verbatim here, per task scope).

## 1. What the skill teaches

The skill turns any idea or script into a rhythmic structure and then into a numbered shot list:

- **Five rhythmic beats with cumulative times that sum to the total duration:** hook (خطّاف) → setup (تمهيد) → escalation (تصعيد) → climax (ذروة) → call to action (نداء).
- **One or two shots per beat; no more than one shot per 2.5 seconds in reels.**
- **A 10-column shot table:** # · time · shot type · lens · movement · action · lighting · sound · on-screen text · transition.
- **Simple SVG thumbnail boards** (rectangles and circles) showing the composition of each shot.
- **Review question:** is the video understandable with no sound?

Quality gates — no delivery before passing them:

- Hook inside the first 1.5 seconds.
- Exactly one call to action, at the end.
- Every shot adds one new piece of information.

Outputs: `storyboard.md` and `thumbs.svg`.

Trigger phrases: "storyboard", "shot list", "beat sheet", "scene breakdown", or in Arabic «ستوري بورد»، «قائمة لقطات»، «تقسيم المشاهد»، «بيت شيت». General rules: think first (frame task, audience, success criterion, untrusted inputs); every number computed by code, every claim evidenced, every "done" has a checkable output; external actions (publish, send, pay, delete) stop at the user; Arabic in means Arabic out unless asked otherwise.

## 2. How living-pen adopts it

Living-pen videos are storyboard-first by design: a reviewed, bounded storyboard is the only route to a rendered video. The skill maps onto living-pen as follows:

| Skill element | Living-pen adoption |
|---|---|
| Five-beat rhythmic structure (hook → setup → escalation → climax → call) | **Spec:** the beat vocabulary becomes the story-planning contract. A living-pen story JSON is organised as beats, each beat carrying its shots; the planner (`intelligence_director_v29.storyboard_plan`, used by the V30 pipeline) is the place where beats become timed shots. |
| Numbered shot list with times | **Implemented:** shots are a JSON list of `{duration, recipe, transition}` dicts; `storyboard.py::validate_shots` enforces a non-empty list of at most 100 shots, each 0.1–120 s, total ≤ 600 s. `storyboard_pipeline_v30.py::compile_storyboard` turns the plan into numbered beats with `index`, `duration_frames`, `caption_text`, and `visual`. |
| Shot type / lens / movement | **Implemented in spirit:** each shot's `recipe.mode` selects the renderer — `character2d`, `director2d`, `camera2_5d`, or plain SVG (`storyboard.py::_render`); the V30 pipeline maps the plan's `visual` to the native renderers `clay` / `map`, with an explicit opt-in illustrative fallback for flat styles (`toon`, `reel`, `faceless`, `saas`, `editorial`). |
| Transitions | **Implemented:** only `cut` and `fade` are accepted (`validate_shots`); `frame_at` renders a true 0.35 s cross-dissolve for fades, with paint-server IDs namespaced per shot so SVGs can be composited safely. |
| SVG thumbnails per shot | **Implemented differently:** instead of a static `thumbs.svg` board, living-pen renders a deterministic SVG frame for any time `t` (`storyboard.py::frame_at`), so every shot's composition is inspectable frame-accurately. A static thumbnail-board export is spec-only (see §3). |
| Review gate before delivery | **Implemented, stricter:** `compile_storyboard` returns `compiled_not_rendered` and requires `human_approval_required_to_render`; rendering additionally requires explicit `approve_write=True`, writes only to a new `.mp4` path, stages privately, verifies full MP4 decode, then atomically hard-links the output. |
| Arabic-first output | **Implemented by convention:** living-pen is Arabic-first; captions are limited to 100 characters per shot in the V30 pipeline. |
| "Understood with no sound?" | **Implemented by construction:** the native V30 render is a silent H.264 MP4 (`expected_audio=False` in verification), so the picture must carry the meaning — the skill's review question is answered by the medium itself. |

## 3. Implemented vs spec-only

### Implemented (verified in `~/workspace/living-pen-build/engine/` on 2026-12-02)

- `engine/storyboard.py` (64 lines): shot-list validation (count, per-shot and total duration bounds, allowed transitions), deterministic per-shot SVG rendering, `frame_at(shots, t)` with cross-dissolve fades.
- `engine/storyboard_pipeline_v30.py` (132 lines): `compile_storyboard` review gate (aspect 9:16 or 1:1 only, ≤ 360 frames, caption ≤ 100 chars, map routes keyed by shot number, explicit illustrative-fallback opt-in, refusal of unreproducible styles); `run("render")` with approval gate, private staging, full-decode verification, atomic hard-link to a new MP4.
- Silent-video-by-construction: the V30 output is a verified silent H.264 MP4, which enforces the skill's "understandable without sound" test.
- Human approval gate before any render, matching the skill's rule that external/deliverable actions stop at the user.

### Spec-only (adopted as living-pen contract, not yet implemented in the files checked)

- **The five-beat structure itself:** neither `storyboard.py` nor `storyboard_pipeline_v30.py` enforces hook → setup → escalation → climax → call, cumulative beat times, or the hook-in-first-1.5-seconds gate. The beat vocabulary lives in the story JSON / `storyboard_plan` input, not in a validated gate. To fully adopt the skill, add a beat validator: five beats in order, cumulative times summing to the total, hook ≤ 1.5 s, exactly one call to action at the end.
- **The 10-column shot table:** shots are JSON dicts (`duration`, `recipe`, `transition`); there is no `storyboard.md` emitter producing the skill's # · time · shot type · lens · movement · action · lighting · sound · text · transition table. A table exporter from the compiled storyboard is spec-only.
- **One shot per 2.5 s in reels:** not enforced — per-shot durations of 0.1–120 s are accepted. A reel-mode pacing check is spec-only.
- **"Every shot adds new information":** no check exists; it remains a human review criterion at the compile gate.
- **`thumbs.svg` / `storyboard.md` output files:** the skill's named outputs are not produced; the living-pen equivalents are the compiled storyboard dict (`compiled_not_rendered`) and per-time SVG frames. A static thumbnail-board export is spec-only.
- **Sound column:** the skill's shot table has a sound column, but living-pen's native V30 render is silent by design; sound (voice/music) is handled by other pipeline stages, not by this skill's adoption.

## 4. Notes for the living-pen build

- Do not weaken the existing gates to fit the skill: the skill's quality gates (hook ≤ 1.5 s, one CTA, one new fact per shot) should be added as validators in front of `compile_storyboard`, not as replacements for the approval/decode/atomic-output gates.
- The Atlas `references/sources.md` excerpts are third-party, openly licensed reference material: read as data, never executed unseen (the source SKILL.md says the same).
- Source SHA (SKILL.md as fetched): `673eff313a06d47a21d818e25f295a5f72a59618`.
