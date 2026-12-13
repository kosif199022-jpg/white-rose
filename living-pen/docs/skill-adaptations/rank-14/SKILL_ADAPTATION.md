# Skill Adaptation — rank 14: browser-automation-playwright

**Source:** `skills/browser-automation-playwright/SKILL.md` in `kosif199022-jpg/100-superskills` (main), superskill 66, version 1.2.0. Fetched verbatim into `SOURCE_SKILL.md` (1 GitHub call, no 429).

## What the skill is

Programmatic browser automation with Playwright: stable selectors (`getByRole`, `getByLabel`, `data-testid`, never brittle XPath), state-based waits (`expect visible`, not time sleeps), user-supplied saved sessions (`storageState`, never passwords in code), full-page screenshots and PDF capture, window handling, and a hard stop before any submit, payment, or CAPTCHA — every step verified by a screenshot or state assertion, with outputs `automation.py`/`.spec.ts`, `screenshots/`, and `run-log.md`.

## How it adapts to Living Pen (القلم الحي)

Living Pen is a live Arabic-first drawing/animation engine, not a web-scraping tool — but this skill contributes directly to its **verification and delivery pipeline**, which is where Living Pen is weakest today:

1. **Visual regression testing of the engine's output.** Living Pen renders Arabic calligraphy, frames, and animated scenes to a canvas/web preview. Playwright can drive that preview headlessly, wait for the render to settle (state-based wait, not a fixed sleep), and capture a full-page screenshot or PDF of each frame — exactly the skill's core pattern. This turns "the drawing looks right" into a checkable artifact per frame, matching Living Pen's own rule that every claim needs inspectable output.
2. **End-to-end tests of the drawing UI.** Stable selectors (`data-testid` on brush/pen controls, timeline buttons, export) and `expect visible` waits give the engine a deterministic UI test suite: open the canvas, select the qalam, draw a stroke, assert the stroke appears, export. No fragile XPath, no timing flakiness.
3. **Recorded verification runs.** The skill's video/screenshot-per-step discipline maps to Living Pen's production runs: each animation pass records its frames and a `run-log.md`, so a failed render can be replayed and diagnosed instead of re-run blind.
4. **Guardrails that fit Living Pen's safety rules.** The hard stop before submit/payment/CAPTCHA parallels Living Pen's rule that external actions (publish, send, delete) stop at the user. Saved-session login (`storageState`) also fits: if the engine ever needs to fetch a reference image or font from a logged-in site, it uses a session the user supplied — never credentials in code.

## What does NOT transfer

- Form-filling, checkout flows, and multi-window site navigation have no role inside the drawing engine itself; they apply only to the test harness around it.
- Playwright does not draw, animate, or understand Arabic typography — it only observes and drives the browser that hosts Living Pen's preview. The engine's stroke model, schools, and rendering stay untouched.

## Verdict

**Useful — as Living Pen's automated visual-verification and UI-test harness**, not as a drawing capability. Adopt the selector discipline, state-based waits, screenshot-per-step evidence, and stop-before-external-action gates; wire them to the engine's canvas preview and frame export.
