# SKILL_ADAPTATION.md — context-window-budget (rank 23 of 114)

- **Source skill:** `context-window-budget` — ميزانية نافذة السياق (superskill 33, v1.2.0), from `kosif199022-jpg/100-superskills`, `skills/context-window-budget/SKILL.md`.
- **Source status:** fetched successfully, verbatim copy in `SOURCE_SKILL.md` (SHA d3e526406f10a4e3f57bf02b9fea85f259f88153).
- **Verdict:** highly relevant — it contributes a working discipline, not drawing technique, but one Living Pen needs badly.

## What the skill is

A context-engineering discipline: classify every candidate input as fixed (always in), retrieved on demand, conversation history (recent verbatim, old summarised), or dropped; assign a numeric token budget per section with room left for the reply; order content so cacheable constants come first and decisive material sits at the two ends (guarding against "lost in the middle"); define an eviction rule (oldest history → least-relevant retrieval → long examples); and measure cost, time and quality before/after on 10 cases. Quality gates: the budget must be written in numbers, no context growth without evidence of improvement, and compression must never lose user decisions.

## How it adapts to Living Pen

Living Pen is a live Arabic-first drawing/animation engine: long sessions accumulate stroke plans, painting passes, motion plans, character sheets, style decisions, and repeated user corrections. Without a budget, the prompt swells with every frame and the engine forgets the user's latest correction (the classic "lost in the middle" failure — exactly what this skill guards against).

Concrete adaptations:

1. **Classify Living Pen's context the same way:**
   - *Fixed (always in):* the two character sheets (girl with long brown braid, burgundy coat, red boots; boy with curly brown hair, black glasses, maroon scarf, grey coat), the Arabic-first typography rules, the 9:16 vertical format, and the "no motion graphics, typography only" rule.
   - *Retrieved on demand:* Red Rose / Living Pen capability registry entries, book-school references, and past lyric-video decisions — fetched only when the current frame needs them.
   - *History:* the last few user corrections verbatim; older session turns compressed into a running summary that must preserve every user decision (e.g. "NO motion graphics", "gold Naskh script").
   - *Dropped:* superseded drafts, failed render attempts, and long example outputs once their lesson is summarised.
2. **Numeric budget per section:** e.g. character sheets X tokens, current scene/frame plan Y, recent corrections Z, retrieved references W, with a reserved reply allowance — written down in a `context-budget.md` for the engine, not left implicit.
3. **Ordering for cache and recall:** fixed character/style material first (cacheable across frames), the current frame's decisive instruction at the end (nearest the generation call), so the engine never buries the user's latest correction in the middle of a long prompt.
4. **Eviction rule for long sessions:** oldest summarised history first, then least-relevant retrieved references, then long example frames — never the fixed character sheets and never a recorded user decision.
5. **Before/after measurement:** on 10 representative lyric-video / drawing tasks, record token cost, time, and output quality before and after applying the budget; only keep budget changes that improve (or hold) quality while cutting cost.

## Suggested Living Pen outputs (mirroring the skill's)

- `context-budget.md` — numeric token budget per section for a drawing/animation session.
- `eviction-policy.md` — what gets dropped first as a session grows.
- `before-after.md` — cost/time/quality measurements on 10 cases.

## Limits

The skill gives no drawing, animation, or Arabic-calligraphy technique; its contribution is purely prompt/context hygiene. Its Atlas sources (token-optimizer, memory engines) are references only — do not run their code without reading it first, per the source's own rule.
