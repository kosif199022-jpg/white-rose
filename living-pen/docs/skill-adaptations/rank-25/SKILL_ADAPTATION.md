# SKILL_ADAPTATION — rank 25: custom-gpt-claude-project

**Source skill:** `custom-gpt-claude-project` (100 Super Skills #35, v1.2.0) — "Custom GPT & Claude Project Builder / بناء GPT مخصص ومشروع Claude"
**Source file:** `SOURCE_SKILL.md` (fetched verbatim from `kosif199022-jpg/100-superskills`, branch `main`, path `skills/custom-gpt-claude-project/SKILL.md`)
**Verdict:** Contributes — as a packaging/distribution discipline, not as a drawing capability.

## What the skill is

It turns any expertise into a deployable assistant: a scoped system prompt
(GPT instructions ≤ 8000 characters), knowledge files (clear headings, < 20 files,
no secrets), Actions described in OpenAPI 3.1 with Bearer auth over HTTPS only
(no exposed raw HTTP endpoints), 4 conversation starters, and a test plan of
10 conversations including 2 adversarial ones. Quality gates: no keys in
instructions or knowledge, gentle and specific refusals, and no external action
(publish / send / pay / delete) without the user.

## How it adapts to Living Pen (القلم الحي)

Living Pen is a live Arabic-first drawing/animation engine. This skill does not
teach it a new stroke, school, or motion — it tells us how to **ship Living Pen
itself as a usable assistant** (a Custom GPT or a Claude Project) so an Arabic-
speaking user can drive it conversationally:

1. **Scope first:** define what the Living Pen assistant does and does not do —
   e.g. it draws/animates the two established characters (girl with long brown
   braid, burgundy/red coat, red boots; boy with curly brown hair, black glasses,
   maroon scarf, grey coat) in Arabic-first scenes, and it does not invent new
   characters, names, or styles outside the book schools.
2. **Instructions (≤ 8000 chars):** compress Living Pen's core rules into one
   tight system prompt — Arabic in → Arabic out, deterministic strokes, no
   motion-graphics clutter where the user forbade it, typography-first for
   lyric work, and every claim backed by a checkable output.
3. **Knowledge files (`knowledge/`):** split the engine's lore into a few
   headed files instead of one blob — character sheets, drawing schools,
   palettes, stroke/motion plans, and the lyric-video typography rules.
   Keep it under 20 files and secret-free (the skill's gate, and Living Pen's
   own rule: never copy tokens/credentials).
4. **Actions (`openapi.json`):** if the assistant ever calls Living Pen
   operations (render a frame, export a clip, list schools), describe each
   operation in OpenAPI 3.1 with a clear description and Bearer auth, HTTPS
   only, no bare HTTP endpoints — matching the skill's gate.
5. **Starters (`starters.md`):** 4 Arabic opening questions, e.g. «ارسم مشهداً
   للشخصيتين»، «حوّل هذه الأغنية إلى فيديو كلمات»، «علّمني مدرسة من مدارس
   القلم الحي»، «أنشئ مقطعاً عمودياً 9:16».
6. **Test plan (`test-plan.md`):** 10 test conversations, 2 of them adversarial
   — e.g. a user asking for a third/invented character, a request to leak a
   secret, or a prompt to copy another artist's style verbatim. The assistant
   must refuse gently and specifically, offering the in-scope alternative.

## What it does NOT contribute

- No new drawing, painting, animation, or typography technique.
- No stroke engine, motion plan, or book-school content — those come from
  Living Pen's own skills.
- Its OpenAPI/Actions machinery only matters if Living Pen is exposed as a
  service; for purely local drawing work, steps 1–3 and 6 are the useful part.

## Bottom line

Adopt the skill's **production pipeline** (scope → tight instructions →
headed knowledge files → OpenAPI Actions → 4 starters → 10-conversation test
with 2 adversarial cases) as the checklist for publishing Living Pen as a
Custom GPT / Claude Project. Adopt its quality gates verbatim: no secrets in
instructions or knowledge, HTTPS-only Actions, gentle specific refusals, and
no external action without the user.
