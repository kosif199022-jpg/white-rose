# Adaptation: ab-testing-experiments → Living Pen (القلم الحي)

**Source skill:** `ab-testing-experiments` (superskill 49, v1.2.0) — A/B Testing & Experiments / اختبارات A/B والتجارب.
**Fetched:** 2026-12-02 from `kosif199022-jpg/100-superskills`, `skills/ab-testing-experiments/SKILL.md` (main), verbatim copy in `SOURCE_SKILL.md`.

## Verdict

This skill **does contribute** to Living Pen — not to drawing itself, but to how Living Pen decides between competing designs, defaults, and renderings. It is a decision-making discipline for the engine, not a drawing technique.

## What transfers directly

- **Hypothesis-first changes.** Every tunable choice in Living Pen becomes a testable hypothesis: "if we change X, metric Y improves by Z%". Examples: stroke-smoothing strength, default brush size, calligraphy (Naskh) layout spacing, animation easing, lyric-typography size/placement on 9:16 video.
- **One primary metric + guardrails.** For a rendering change, the primary metric might be render time, perceived smoothness, or user preference in a blind comparison; guardrail metrics (must not degrade) might be frame rate, file size, or Arabic glyph legibility.
- **Sample size before starting.** The skill's rule — compute sample size from the minimum detectable effect, 80% power, 5% alpha — applies whenever Living Pen compares two outputs with real viewers (e.g. which lyric-video typography style users prefer, which stroke style reads as more "alive").
- **No peeking, no early stopping without correction.** A temptation in creative work is to stop a comparison as soon as one variant "looks better"; the skill forbids that without a pre-registered correction, which protects Living Pen from shipping a style chosen on a fluke.
- **Pre-declared decision rule.** The decision follows the primary metric, decided before the test — not after seeing which variant the team likes.

## What adapts (needs translation)

- **Metrics are perceptual, not conversions.** Living Pen has no checkout funnel; its "conversion" is aesthetic judgement, watch-through, or preference votes. The skill's conversion-test framing must be re-expressed as preference/quality metrics (e.g. blind A/B preference rate, legibility score, render-time budget).
- **Small audiences, small samples.** A personal drawing engine rarely has thousands of viewers, so most tests will be underpowered for small effects; the practical adaptation is to test only large, obvious differences, or to use repeated within-subject comparisons (same viewer rates both variants) to gain power.
- **Duration rule.** "A full week minimum" is about weekly seasonality in product traffic; for Living Pen it translates to "enough render/view sessions to cover the natural variation in content" rather than a literal week.

## What does not transfer

- Nothing in the skill touches strokes, ink, animation curves, or Arabic calligraphy directly. It is purely an evaluation layer. It should never override artistic judgement on its own — it arbitrates between options the artist/engine already produced.

## Suggested Living Pen usage

- When Living Pen must pick between two stroke styles, two typography treatments, or two animation timings, run a small pre-registered A/B: one primary metric (blind preference or render quality), guardrails (frame rate, legibility), sample size computed in code, and a decision rule written before the test.
- Keep the outputs the skill names — `experiment-plan.md`, `sample_size.py`, `analysis.md` — as the record of each such decision, so style choices in the engine stay auditable instead of anecdotal.
