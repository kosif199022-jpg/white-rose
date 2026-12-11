# SKILL_ADAPTATION.md — cinema-director-7layers → Living Pen (القلم الحي)

- **Skill:** `cinema-director-7layers` (100 Super Skills #11, v1.2.0)
- **Source repo:** `kosif199022-jpg/100-superskills`, path `skills/cinema-director-7layers/`
- **Target repo:** `kosif199022-jpg/living-pen`
- **Fetched:** 2026-12-02 — `SKILL.md` (SHA d3559f20e372acf0bb532d029a66fa0c9613da76) and `references/sources.md` (SHA 87612e30a322fd5a2c76e87a3755715baef9ef31)
- **GitHub calls used:** 3 of 4 allowed. No 429 encountered. Not blocked.

## 1. What the skill teaches

Cinema Director designs a visual scene in **seven layers, written before any prompt is generated**:

1. **الهوية (Identity)** — who is in the scene; the characters' fixed traits.
2. **العالم (World)** — the place, era, and setting rules.
3. **الفعل والفيزياء (Action & physics)** — what happens, how bodies and objects move.
4. **الكاميرا والعدسة (Camera & lens)** — framing, focal length, camera movement.
5. **الإضاءة (Lighting)** — light direction, source type, ratios, colour temperature (Kelvin).
6. **المواد والجو (Materials & atmosphere)** — surfaces, textures, weather, haze, dust.
7. **اللون والقصة (Colour & story)** — palette, colour meaning, the story beat the shot serves.

On top of the layers it requires:

- **360° character reference sheets** (front, side, back, expressions) and **place sheets from four angles**.
- **A lighting plan** with ratios, source type, and Kelvin values.
- **A shot list** (`shotlist.md`) giving lens, movement, and transition per shot.
- **Quality gates before delivery:** constant light direction inside a scene; costumes and props identical between shots; no contradiction between the stated lens and the stated distance.
- **Outputs:** `scene-spec.json`, `reference-sheets.md`, `shotlist.md`.
- **Prompt handoff:** the layered spec is converted to prompts via `image-prompt-forge` and `video-prompt-director` (sibling superskills, not part of this skill).
- **Composition:** the skill is a composite of 8 MIT-licensed Atlas skills (see `references/sources.md`): `audit-agency-continuity` (continuity audit), `brand-film` + `narrated-product-film` (story beats, word–picture pairing), `creator-visual-director` (visual production briefs, brand palette discipline), `frontend-design-director` (design argument / routing before designing), `revision-continuity` + `series-continuity` (revision passes, cross-shot consistency), `klingai-camera-control` (camera control).
- **General rules:** think first (frame task, audience, success criterion, untrusted inputs); every number computed by code, every claim evidenced, every "done" has a checkable output; external actions (publish/send/pay/delete) stop at the user; Arabic in → Arabic out unless asked otherwise.

## 2. How Living Pen adopts it — 7-layer cinema direction for Living Pen scenes

Living Pen is a qalam (pen) engine: deterministic strokes, painting passes, motion plans, and the book schools. Cinema Director becomes its **scene-direction layer** — the plan that a Living Pen scene is drawn and animated from, before any stroke is computed.

| Cinema layer | Living Pen mapping |
|---|---|
| 1. Identity | The two fixed characters only (girl: long brown braid, burgundy/red coat, red boots; boy: curly brown hair, black glasses, maroon scarf, grey coat). No other characters, no invented names. Identity is a pinned reference, not re-described per shot. |
| 2. World | The scene's place/era as a Living Pen "book school" setting: paper, palette, and architectural vocabulary chosen once per scene and frozen. |
| 3. Action & physics | The motion plan: stroke order, gesture arcs, and timing. Physics is expressed as pen behaviour (stroke speed, pressure, follow-through) rather than simulated rigid bodies. |
| 4. Camera & lens | Virtual camera over the drawn frame: framing, pan/zoom/dolly expressed as transforms on the scene canvas, with a recorded focal-length equivalent so the lens/distance gate can be checked. |
| 5. Lighting | A lighting plan (direction, source type, ratio, Kelvin) translated into Living Pen shading passes: wash, shadow, and highlight layers with fixed direction per scene. |
| 6. Materials & atmosphere | Ink/paper/material choices and atmosphere (haze, dust, rain) as painting passes applied after the line work. |
| 7. Colour & story | The scene palette and the story beat the shot serves; colour is chosen per beat, not per frame, so the film reads as one world. |

**Pipeline order (adapted):**

1. Write the seven layers for each scene (`scene-spec.json`) before any drawing.
2. Build the 360° character sheets and four-angle place sheets as Living Pen reference drawings — the single source of truth for every later shot.
3. Write the lighting plan; derive the shading-pass order from it.
4. Write the shot list (lens, camera move, transition) as motion-plan entries.
5. Generate: strokes → painting passes → camera transforms → final frames. Prompt conversion via `image-prompt-forge` / `video-prompt-director` stays outside Living Pen (those skills are not in this repo); Living Pen consumes the finished `scene-spec.json` instead of prompts.

**Quality gates (adapted, enforced before delivery):**

- Light direction constant inside a scene (check the shading-pass parameters, not just the picture).
- Costumes/props identical between shots (checked against the reference sheets).
- No lens/distance contradiction in the shot list (focal length vs. stated camera distance, computed — the skill's "every number by code" rule).
- Arabic-first output: scene specs and shot lists in Arabic unless the user asks otherwise.

## 3. Implemented vs spec-only

Checked against the local Living Pen skill tree (`~/workspace/custom-skills/living-pen/`: `SKILL.md`, `code/run-pen.sh`, `references/api-inventory.md`, `references/verified-vs-prose.md`).

| Item | Status |
|---|---|
| Deterministic strokes, painting passes, motion plans (qalam engine) | **Implemented** — the substrate the direction layer maps onto. |
| `scene-spec.json` seven-layer scene spec | **Spec-only** — format defined here; no generator/validator exists in Living Pen yet. |
| 360° character sheets / four-angle place sheets as Living Pen drawings | **Spec-only** — the two characters are pinned by description in memory; no reference-sheet files exist yet. |
| Lighting plan → shading-pass derivation (direction, ratio, Kelvin) | **Spec-only** — no lighting-plan module in the Living Pen skill tree. |
| Shot list with lens / movement / transition as motion-plan entries | **Spec-only** — motion plans exist, but no shot-list schema or lens/distance checker. |
| Quality gates (light direction, costume continuity, lens/distance) | **Spec-only** — to be implemented as checks over `scene-spec.json` + reference sheets. |
| Prompt handoff via `image-prompt-forge` / `video-prompt-director` | **Out of scope** — sibling superskills, not adopted into Living Pen; Living Pen consumes the spec, not prompts. |
| Continuity-audit ideas from `audit-agency-continuity` / `revision-continuity` | **Spec-only** — the revision-pass ladder (structure → character → theme → continuity → pacing → line → copyedit → proof) is a usable model for Living Pen scene revision, not yet implemented. |

**Honest scope note:** this document is an adaptation design, not an implementation. Nothing in this staging directory changes Living Pen code. The next step is a builder task: implement `scene-spec.json` schema + validator and the reference-sheet generator, then wire the three quality gates as checks.

## 4. Sources fetched

- `SOURCE_SKILL.md` — verbatim `skills/cinema-director-7layers/SKILL.md`.
- `SOURCES.md` — verbatim `skills/cinema-director-7layers/references/sources.md` as returned by the GitHub API. Note: the fetched text ends abruptly mid-section (the `revision-continuity` excerpt cuts off inside a code block); the remaining Atlas excerpts (`series-continuity`, `klingai-camera-control`) were not present in the returned payload. Re-fetch that file if the full excerpt list is needed.
