# Adaptation: forecasting-probability → Living Pen (القلم الحي)

**Source skill:** `forecasting-probability` (superskill 48, v1.2.0) — disciplined
estimation of "how likely?": base rates, Bayesian updating, expected value,
confidence intervals, simple time series, sensitivity analysis, every number
computed by code, calibrated confidence.
**Verdict:** useful — not as a drawing technique, but as the production-planning
discipline around a live Arabic-first drawing/animation engine.

## What transfers directly

1. **Base rates before guessing.** Before promising a delivery time or a clip
   length, start from the reference class: past Living Pen renders of the same
   kind (e.g. seconds of 1080×1920 output per stroke/frame budget, typical
   render time per segment). A new estimate is an update on that base rate,
   not a fresh guess.
2. **Bayesian updating during a build.** As a render proceeds, update the
   forecast with the evidence so far (frames completed, strokes drawn, errors
   hit) instead of repeating the original estimate. This is how step-by-step
   progress reports to the user stay honest.
3. **Every number computed by code.** Duration, frame counts, stroke counts,
   render-time and file-size estimates must come from a small model
   (`model.py` in the skill's terms), never from intuition — e.g. clip length
   = frames ÷ fps, render budget = strokes × measured cost per stroke.
   This matches Living Pen's deterministic engine: if it can be counted, it
   must be counted.
4. **80% intervals, not point promises.** Report an estimate as a range with
   its assumptions ("32 s ± 4 s at 24 fps, assuming ≤ N strokes per scene"),
   and say what would change the verdict — the skill's own output format
   (number + interval + assumptions + what-changes-my-mind) fits the user's
   request for step-by-step updates.
5. **Sensitivity analysis for creative decisions.** Ask: which assumption,
   changed by 20%, flips the decision? In Living Pen terms: stroke density,
   frame rate, resolution, or scene count. If dropping one scene or lowering
   fps is what makes a deadline feasible, that is the decision to surface,
   with its cost stated plainly.
6. **Calibrated confidence, no exaggeration.** The skill's quality gates
   (no number without a calculation, calibrated confidence, stated
   assumptions) apply verbatim as Living Pen delivery gates: never claim a
   video "will be ready in X minutes" or "will look like Y" without the
   calculation and the stated assumptions behind it.

## What does NOT transfer

- The Atlas sources it composes (sales forecasting, cash-flow, churn risk,
  legal risk, audit plans) have no drawing/animation content; their methods
  transfer, their domains do not.
- Time-series forecasting is only marginally relevant (e.g. tracking render
  speed across a session); it is not a core Living Pen capability.
- Nothing in this skill draws, animates, or styles anything — it governs
  estimates and decisions around the engine, not the art itself.

## Concrete Living Pen uses

- **Render/delivery forecasting:** expected render time and its 80% interval
  per scene, updated Bayesian-style as frames complete.
- **Fit checking:** probability that a lyric-video segment (given word count
  and reading speed) fits its audio slice; expected-value choice between
  trimming words vs. extending the shot.
- **Scope decisions:** expected value of adding a scene (visual gain) vs. its
  render-time and failure-risk cost, with the sensitivity assumption named.
- **Progress reporting:** every status update to the user states the number,
  the interval, the assumptions, and what would change the estimate.

## Bottom line

A supporting discipline, not a creative engine: adopt its pipeline
(frame the question → base rate → compute by code → sensitivity → report
number + interval + assumptions) as the standard for every estimate Living
Pen gives the user about time, length, size, or likelihood of success.
