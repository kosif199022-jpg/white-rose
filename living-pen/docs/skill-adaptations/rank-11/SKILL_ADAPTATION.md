# Skill Adaptation — rank 11: backend-api-design

**Source:** `skills/backend-api-design/SKILL.md` in repo `kosif199022-jpg/100-superskills` (branch `main`), superskill 54, version 1.2.0 — "تصميم الواجهات الخلفية وAPI / Backend & API Design". Fetched verbatim to `SOURCE_SKILL.md` (3,481 chars, SHA eaa4cea0d9e522ee8607829c7075ba2fb66f11f6).

## What the skill contributes

Directly relevant, though not to drawing itself: Living Pen is a live engine, and a live engine needs a disciplined contract between its parts (and between the engine and anything that drives it — the Red Rose CLI, a web UI, a future cloud service). This skill supplies that discipline:

1. **OpenAPI-first, before code.** Living Pen's surfaces should be specified before implemented: stroke/animation job submission, render progress, asset (brush, paper, palette) resources, and export endpoints. An `openapi.yaml` becomes the single contract the Python engine, any Node/Workers front-end, and tests all agree on.
2. **Resource naming & pagination.** Collections that will grow — saved artworks, animation frames, stroke sessions, reference books — get consistent plural resource names, cursor pagination, and uniform filtering, instead of ad-hoc per-feature endpoints.
3. **Uniform errors (`code`, `message`, `details`).** Rendering failures (bad stroke data, missing font, unsupported format) must surface as one predictable error shape, in Arabic-first messages, without leaking internals — exactly the skill's quality gate ("الأخطاء لا تكشف تفاصيل داخلية").
4. **Security per route.** Auth, per-route authorization, rate limits, and schema-validated input matter the moment Living Pen accepts jobs from outside the local machine (e.g. a hosted render service): untrusted stroke/lyric input must be validated against a schema before it reaches the renderer.
5. **Layered implementation + integration tests per route.** Route → service → store layering, with a success and a failure integration test for every route, fits the engine's pipeline (API → job queue → renderer → storage) and gives a checkable "done" per endpoint.
6. **Docs from the spec + curl examples + version changelog.** Auto-generated docs and versioning keep the Arabic-first API usable by others without tribal knowledge.

## What does NOT transfer

- The skill is backend/API-shaped, not drawing-shaped: it says nothing about strokes, qalam physics, calligraphy, animation timing, or Arabic typography. Those come from the drawing/animation skills, not this one.
- GraphQL/REST choice, Lambda/Workers deployment notes, and the specific Atlas sources (GraphQL server builder, FastAPI starter, REST generator) are options, not requirements — Living Pen is primarily a local Python engine, so a full hosted backend is only needed if/when a remote service is built.

## Adaptation for Living Pen

- Treat the engine as a service with a contract even when it runs locally: define the job/session/asset resources and their OpenAPI spec first; the CLI and any UI are just clients of that contract.
- Apply the uniform error shape to render/validation failures, with Arabic messages as the default.
- Keep secrets out of code (env vars) — relevant for any hosted render or storage credentials.
- Gate: no endpoint ships without its OpenAPI entry and its success + failure integration tests.

## Verdict

**Useful — as infrastructure discipline, not as drawing knowledge.** It contributes the API contract, error, security, testing, and documentation habits that make Living Pen's engine safely drivable and extensible, especially toward a hosted/remote rendering service.
