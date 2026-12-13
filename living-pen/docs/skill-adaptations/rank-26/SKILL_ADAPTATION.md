# Adaptation: dashboards-dataviz (rank 26) → Living Pen (القلم الحي)

**Source skill:** `dashboards-dataviz` — superskill 44, v1.2.0, «لوحات المعلومات والتصور البياني» (Dashboards & Data Visualization), from repo `kosif199022-jpg/100-superskills`, `skills/dashboards-dataviz/SKILL.md`. Fetched verbatim to `SOURCE_SKILL.md` (3,562 chars) on 2026-12-02; no 429. (Replaces the earlier BLOCKED note from the 429 on the `skills/` listing.)

## What the skill contributes

This skill is directly useful — not for charts as an end product, but for how Living Pen presents *information about a drawing/animation* and for any data-driven visual the engine is asked to draw:

1. **Choose the form from the question.** Trend = line, comparison = bars, distribution = histogram, relationship = scatter; no pie charts for more than 3 categories. Living Pen can apply this rule when a user asks it to draw a chart or visualise data: pick the chart type from the question, don't default to a pie or a decorative 3D form.
2. **Honest, accessible colour.** Colour-blind-checked categorical palette, sequential palette for quantities, AA contrast, and the same system in light and dark mode. This maps straight onto Living Pen's Arabic-first palette discipline: a chart drawn by the pen must stay legible in both modes and for colour-blind viewers, and every number must be computed from the data by code, never hand-written.
3. **Layout discipline.** Most important top-left (top-right in RTL), KPI cards first, then details; bar axes start at zero; no 3D, no fake effects; source and update date visible. For Living Pen this is a layout grammar for dashboard-style scenes and for "progress / status" frames inside an animation (e.g. KPI cards drawn as part of a scene, with RTL-first placement).
4. **Interactivity.** Tooltips and filtering (in HTML/Plotly/Chart.js, Streamlit or Excel). Living Pen's live engine can borrow the interaction model: hover/tooltip equivalents and filterable layers in an animated scene, rather than a static picture of numbers.
5. **General rules worth adopting wholesale.** Think first (task, audience, success criterion, untrusted inputs); every number computed by code, every claim evidenced, every "done" checkable; Arabic in means Arabic out unless asked otherwise. These already match Living Pen's ethos and reinforce it for data visuals.

## What does NOT transfer

- The tooling outputs (`dashboard.html`, `app.py`, `charts.png`, `data-notes.md`, Plotly/Streamlit/Excel) are not Living Pen outputs. Living Pen draws and animates with its own qalam engine; it should *apply the skill's design rules* while rendering in its own medium, not produce a Streamlit app.
- The Atlas source table (`kpi-dashboard-design`, `d3-data-visualization`, etc.) is reference only — do not execute any code from it unread, per the skill's own warning.

## Verdict

**Useful, with a bounded scope.** Adopt as Living Pen's "honest data-visual" ruleset: chart-type-from-question, accessible palettes, RTL-first KPI layout, zero-based bar axes, no 3D/fake effects, numbers computed from data, source + date shown. Apply whenever Living Pen is asked to draw a chart, dashboard, KPI card, or any scene that presents numbers — otherwise it stays dormant and does not change the engine's core drawing/animation behaviour.
