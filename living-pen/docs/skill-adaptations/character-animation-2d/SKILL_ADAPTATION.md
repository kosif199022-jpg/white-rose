# SKILL_ADAPTATION — character-animation-2d (Superskill 04) → Living Pen / القلم الحي

- **Source skill:** `character-animation-2d`, superskill 04, version 1.2.0, from repo
  `kosif199022-jpg/100-superskills`, path `skills/character-animation-2d/SKILL.md`
  (commit `af7a5dc3778c0e68ef935349a5c1650d15688277`, SHA
  `4f19d43c47fc0ece4d9dd827cd411eeb55399d78`). Verbatim copy: `SOURCE_SKILL.md`.
- **Target repo:** `kosif199022-jpg/living-pen` (القلم الحي).
- **Status:** Not blocked. 3 GitHub calls used (root listing, `SKILL.md`, skill-dir
  listing). No push made. Nothing written outside this staging dir.

## 1. What the skill teaches

2D character animation in the browser, in Arabic-first wording:

1. **Character sheet first** — base shapes from circles/rectangles, proportions,
   palette, and three expressions.
2. **SVG rig** — one `<g>` group per body part with correct pivots
   (shoulder, hip, neck).
3. **Phase functions for motion cycles** — `walk(phase)`, `idle(phase)`,
   `talk(phase)`, driving limb angles and body height.
4. **The 12 principles of animation** — anticipation before a move, squash on
   landing, follow-through for hair and clothes, arcs for every path.
5. **Mouth shapes for speech** — 6 shapes (closed, A, O, E, M, F) picked from
   audio energy or from the spoken text (approximate lip sync).
6. **Production** — render via `claude-animation-studio` with a simple living
   background.
7. **Quality gates (no delivery before passing)** — constant volumes across
   frames (no growing head); contact pose vs. passing pose distinct in the
   walk; limbs visually separated from the torso by line or colour.
8. **Outputs** — `character.svg`, `rig.js`, `index.html` + mp4.

Trigger phrases: "character animation", "cartoon character", "walk cycle",
"lip sync", "rig" / «شخصية كرتونية»، «كرتون متحرك»، «تحريك شخصية»، «كارتون».

The skill is itself composed from KOSIF Atlas skills (MIT): pixel-art
animation/sprite work, a sprite pipeline, cartoon drawing, an animation
helper, image-to-video, shared UI, and a Bevy asset pipeline. Its
`references/sources.md` is reading-only reference, not runnable code.

## 2. How Living Pen adopts it

Living Pen's only characters are the two from the user's character sheets —
no other characters, no invented names:

- **The girl:** long brown braid, burgundy/red coat, red boots.
- **The boy:** curly brown hair, black glasses, maroon scarf, grey coat.

Adoption mapping (skill step → Living Pen equivalent):

| Skill step | Living Pen adoption |
|---|---|
| Character sheet (shapes, proportions, palette, 3 expressions) | One character sheet per character, built from the two sheets above; braid (girl) and scarf + glasses (boy) are the follow-through parts. Same palette and proportions in every frame. |
| SVG rig (`<g>` per part, pivots at shoulder/hip/neck) | SVG part-groups with the same pivots; the braid is a chained part-group off the head, the scarf a chained part-group off the neck. |
| `walk(phase)` / `idle(phase)` / `talk(phase)` | Phase functions driving limb angles and body height; walk reuses Living Pen's gait model (stance ~60%, swing ~40%). |
| 12 principles (anticipation, squash, follow-through, arcs) | Disney-study calibrations: anticipation before moves, squash on landing, follow-through on braid/scarf/coat, arced paths for hands and feet. |
| 6 mouth shapes, approximate lip sync | 6 mouth shapes (closed, A, O, E, M, F) selected from audio energy or spoken text; approximate only — see §3. |
| Quality gates | Same three gates apply verbatim: constant volumes, distinct contact/passing poses, limbs separated from torso. |
| Outputs | `character.svg`, `rig.js`, `index.html` + mp4 per character; vertical 9:16 for reels/lyric videos. |

Living Pen's drawing-first identity stays: the rig is driven by the qalam
(deterministic strokes / painting passes / motion plans), not by importing
an external animation tool. `claude-animation-studio` in the source skill is
treated as a production hint, not a dependency — Living Pen renders its own
frames.

## 3. Implemented vs spec-only

Grounded in the adopted Living Pen skill (`~/workspace/custom-skills/living-pen/`,
its `SKILL.md`, `references/api-inventory.md`, `references/verified-vs-prose.md`).
"Implemented" means code exists in the adopted Living Pen skill; "spec-only"
means the idea is specified here but has no verified implementation yet.
Nothing in this staging dir is itself an implementation.

### Implemented (code exists in the Living Pen skill)

- **Walk-cycle model** — `science/gait.py`: `WalkCycle`, stance ~60% / swing ~40%.
- **Inverse kinematics for limbs** — `science/ik.py`: two-bone + FABRIK.
- **Figure rigs (parametric)** — `five_books/life_anatomy_school.py` (Bammes
  canons, contrapposto rig, locomotion) and
  `five_books/manga_planning_school.py` (circle-and-X head, figure rig,
  fabric, cel shade).
- **Lip-sync primitives** — `book_deep.py`: lip-sync, stagger, growth, contact
  shadows, eye pair.
- **12-principles calibrations** — `disney_study.py` (12 Disney lessons as
  closed-form motion calibrations) and `disney_acting.py` (gaze, attitude,
  beat frames, retargeting, staging). No Disney art, frames, or characters
  are included.
- **1D animation channels** — `language_lab.py` (blink, gust, splash, camera
  as single-channel lessons) — usable for idle/talk micro-motion.

### Spec-only (specified here, not verified as implemented)

- **The two characters' SVG rigs** — no fitted rig for the girl (braid/coat/
  boots) or the boy (glasses/scarf/coat) has been verified; figure rigs above
  are parametric/schematic, not fitted or validated for these characters.
- **`character.svg` / `rig.js` / `index.html` + mp4 outputs** for these two
  characters — no such deliverables verified in the Living Pen repo (created
  2026-12-02 with README only; build in progress).
- **Audio-driven lip sync** — the Living Pen skill marks audio sync
  (`audio_sync.py`, whisperx) as prose-only: the module does not exist. Mouth
  shapes must therefore be driven from text/phase timing, not from real audio
  energy, until a real audio-sync implementation lands.
- **Mesh animation / ARAP / optical flow** — prose-only in the Living Pen
  skill; squash-and-stretch must be done with the rig/phase functions, not
  mesh deformation.
- **`references/sources.md`** (Atlas excerpts) — not fetched here; the skill
  dir contains only `SKILL.md` and a `references/` directory. Treat Atlas
  excerpts as read-only reference if fetched later; do not run code from them
  unread.
- **Production via `claude-animation-studio`** — not a Living Pen dependency;
  Living Pen renders its own frames.

### Character-scope rule (binding)

Only the two characters above are ever animated under this adaptation. No
third character, no invented names, no borrowed characters (including no
Disney characters — the Disney modules are motion calibrations only).

## 4. Sources

- `SOURCE_SKILL.md` — verbatim `skills/character-animation-2d/SKILL.md`
  (4,816 bytes, SHA `4f19d43c47fc0ece4d9dd827cd411eeb55399d78`).
- Skill directory listing confirmed the dir holds `SKILL.md` plus a
  `references/` directory; no other top-level file was fetched.
- Living Pen grounding: `~/workspace/custom-skills/living-pen/SKILL.md`,
  `references/api-inventory.md`, `references/verified-vs-prose.md`.
