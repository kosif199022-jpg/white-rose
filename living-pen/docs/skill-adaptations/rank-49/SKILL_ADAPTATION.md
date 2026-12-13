# SKILL_ADAPTATION.md — Rank 49: google-workspace-automation

- **Skill:** `google-workspace-automation` (superskill 41, v1.2.0) — أتمتة Google Workspace
- **Source:** `kosif199022-jpg/100-superskills`, `skills/google-workspace-automation/SKILL.md` (branch `main`, SHA `41b3ad9e3d1fd4490bfbf3899a40801310ddc93a`)
- **Source file:** `SOURCE_SKILL.md` (verbatim fetch, 3,546 chars)
- **Status:** SUCCESS — fetched 2026-12-02, 2 GitHub calls, no HTTP 429
- **Verdict:** Peripheral / production-ops contribution only. Nothing for the drawing or animation core, but genuinely useful for organising Living Pen production work around the engine.

## What the skill is

Automation of Google Sheets, Docs, Slides, Drive and Gmail: advanced Sheets
formulas (`QUERY`, `ARRAYFORMULA`, `IMPORTRANGE`), Apps Script for repetitive
tasks, Docs templates with `{{field}}` placeholders filled from a sheet,
Drive organisation, and Gmail rules — with least-privilege permissions and a
human confirmation point before any send/share. Its pipeline: use a formula
if it suffices, then Apps Script, then the API; test on a copy of the data;
one function per task, a time trigger, an error log, and no secrets in code.

## How it adapts to Living Pen (live Arabic-first drawing/animation engine)

### 1. Production tracking in Sheets (the strongest fit)
A Living Pen project is a list of scenes, shots, strokes, timings and
render states. That maps directly onto a protected-input Sheets table:
one row per scene/shot (title, Arabic text/lyrics, duration, stroke plan,
status, output file), with `QUERY` to filter/summarise by status and
`ARRAYFORMULA` to derive totals (total duration, frames, remaining shots)
instead of hand-filled cells. The skill's "every number is computed by code,
every claim has evidence" rule fits a render checklist: no scene is marked
done without a verifiable output file.

### 2. Briefs and storyboards from templates
Docs/Slides templates with `{{title}}`, `{{scene}}`, `{{lyrics}}`,
`{{duration}}` placeholders, filled from the tracking sheet by a single
Apps Script function, give a repeatable Arabic brief/storyboard per project
— the same template discipline the skill prescribes, with Arabic in
meaning Arabic out.

### 3. Drive as the project archive
Drive organisation per project / scene / version, with least-privilege
sharing, is the filing layer for rendered frames and final videos: rendered
output lands in a predictable folder, versions are not overwritten, and
sharing a client preview never exposes the working files.

### 4. Small Apps Script automations around the engine
One function per task, time trigger, error log, no keys in code: e.g. file
finished renders into the right Drive folder, build a manifest of outputs
from the tracking sheet, or send a status summary. These are chores around
the engine, not part of it.

### 5. Gmail rules and the confirmation gate
Gmail filters to triage client feedback/requests, and — most importantly —
the skill's quality gate transfers wholesale: **no send, share or publish
without human confirmation**. That is exactly the gate Living Pen needs
before a finished video leaves the workspace.

## What it does NOT contribute

- No strokes, qalam/pen model, calligraphy, motion plans, timing curves,
  typography or rendering — nothing touches the engine core.
- No animation, drawing or video-generation capability of its own.
- Apps Script / Workspace APIs are external services needing the user's
  own authorisation; nothing here should embed credentials, and the engine
  must keep working fully offline without Workspace.

## Recommendation

Adopt as an **optional production-ops layer**, not a core dependency:
use the Sheets tracker + Docs template + Drive layout + confirmation-before-
publish gates for Living Pen projects, especially multi-scene lyric videos
with Arabic text. Skip it entirely for a single quick render — the overhead
is not worth it there.
