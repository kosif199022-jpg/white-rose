# SKILL_ADAPTATION — cloudflare-edge-deploy (rank 20 of 114)

**Source:** `skills/cloudflare-edge-deploy/SKILL.md` in `kosif199022-jpg/100-superskills` (branch `main`, superskill 58, version 1.2.0) — fetched successfully, saved verbatim in `SOURCE_SKILL.md` (SHA `2f86830870baa50c3d575c636c6687f58974c043`).
**Verdict:** Directly useful — this is Living Pen's deployment playbook, not a drawing skill.

## What the skill contributes

The skill is a disciplined Cloudflare deployment pipeline: choose the right service (Pages for static sites, Workers for APIs, D1 for relational data, KV for fast reads, R2 for files, Queues for async work), configure it in `wrangler.toml` with separate preview/production environments, keep secrets in `wrangler secret` (never in the file or code), handle errors / limited CORS / limits / explicit `cache-control`, test locally with `wrangler dev`, deploy to preview and verify with a real request, and ship to production only after explicit user approval, logging the deployment. Its quality gates — no secret in config or code, preview checked before production, production needs explicit approval — map one-to-one onto Living Pen's safety rules for external actions.

## Adaptation to Living Pen (live Arabic-first drawing/animation engine)

- **Pages — the public face:** host the Living Pen web viewer / demo gallery (Arabic-first UI, 9:16 lyric-video and drawing showcases) as a static site on Cloudflare Pages. Preview deployments let the user review a new gallery or typography change before it goes live.
- **Workers — the live API:** a Worker fronts the engine's API — accepting a drawing/animation job, validating inputs, returning job status — with limited CORS (only Living Pen's own origins), explicit error handling, and rate limits so a runaway render cannot exhaust the account.
- **Queues — async rendering:** drawing/animation renders are long-running; enqueue them instead of blocking the request. The Worker accepts, the Queue drains, and the client polls for completion — the same pattern Living Pen already needs for segmented lyric-video clips.
- **R2 — the artwork store:** finished frames, video segments, and exported artwork live in R2 (no egress surprises for large video files), with `cache-control` set explicitly per asset type.
- **D1 / KV — project state:** D1 for relational project metadata (projects, scenes, lyric lines, render history); KV for fast-read session/config data such as the active typography preset or per-project render settings.
- **Environments and secrets:** `wrangler.toml` carries preview vs. production bindings and domains; API keys / tokens go through `wrangler secret` only. Nothing secret is committed to the `living-pen` repo.
- **Dry-run before any deploy:** `wrangler dev` locally, then a preview deployment verified with a real request, then production only with the user's explicit approval — and a `DEPLOY.md` log entry for every production deploy, matching Living Pen's "tell the user step by step" preference.

## What does NOT transfer

- The skill says nothing about strokes, calligraphy, motion plans, or Arabic typography — it is infrastructure only. It must never influence how a drawing is made, only where the finished work is hosted and served.
- Its Atlas source table (`references/sources.md`) is read-only reference; no code from it is run without reading it first.

## Recommendation

Adopt as Living Pen's standard deployment skill: Pages + Workers + Queues + R2 (+ D1/KV as needed), `wrangler.toml` + `src/worker.ts` + `DEPLOY.md` as the standard outputs, with the three quality gates (no secrets in code/config, preview verified first, production only on explicit approval) enforced on every deploy.
