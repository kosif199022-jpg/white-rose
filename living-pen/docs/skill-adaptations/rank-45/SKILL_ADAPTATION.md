# Adaptation — fullstack-saas-starter (rank 45 of 114)

**Source skill:** `fullstack-saas-starter` — "منصة SaaS كاملة" (Full-Stack SaaS Starter), superskill 56, v1.2.0, from `kosif199022-jpg/100-superskills`, `skills/fullstack-saas-starter/SKILL.md`.
**Fetched:** 2026-12-02, verbatim in `SOURCE_SKILL.md` (3,316 chars). No 429.

## What the skill is

A starter kit for building a complete SaaS web app from scratch: authentication, multi-tenancy (`tenant_id` in every table and query, with a tenant-isolation test), admin dashboard, billing in test mode only (no live keys in the repo), email, logs, deploy config for Cloudflare or Vercel, plus a launch checklist and a security checklist. Pipeline: minimal launchable scope (3 core features) → frontend + API + database → auth/tenants → test-mode billing → deploy. Quality gates: tenant-isolation test passes, no live secret in code or history, launch checklist complete. Outputs: `monorepo/`, `DEPLOY.md`, `LAUNCH-CHECKLIST.md`. Composed from KOSIF Atlas skills (Supabase auth/storage/realtime, Supabase deploy, Stripe developer, saas-scaffolder).

## How it adapts to Living Pen (القلم الحي)

Living Pen is a live Arabic-first drawing/animation engine, not a SaaS product — so most of this skill does not apply to the engine itself. What does transfer is the **product shell around the engine**, if Living Pen ever ships as a hosted service:

- **Multi-tenancy / isolation:** the `tenant_id`-everywhere discipline maps directly to per-user / per-workspace isolation for saved drawings, animations and projects — one user's strokes and assets must never leak into another's. The tenant-isolation test is a good model for a "workspace isolation test" in Living Pen's storage layer.
- **Minimal launchable scope:** the "3 core features only" rule is good advice for Living Pen's first public release (e.g. draw → animate → export), instead of shipping every engine capability at once.
- **Auth + dashboard:** if Living Pen gets accounts, the Supabase auth/storage/realtime stack named here is a natural fit — realtime sync of strokes across collaborators is exactly what Supabase Realtime is for.
- **Billing in test mode only / no live keys:** directly relevant — any future subscription or paid export feature must keep live keys out of the repo, same gate as here.
- **Deploy + launch checklist:** the deploy discipline (env vars, logs, status page, backup, limits, privacy policy) applies to any hosted Living Pen demo or service; `DEPLOY.md` / `LAUNCH-CHECKLIST.md` are reusable templates.
- **General rules:** "think first, frame the task/audience/success criterion", "every number computed by code, every claim with evidence", "external actions stop at the user", and "Arabic in means Arabic out" all match Living Pen's Arabic-first stance.

## What does NOT transfer

- The skill is a web-app scaffold, not a drawing/animation technique: it contributes nothing to strokes, brushes, motion plans, Arabic calligraphy, or rendering — the core of Living Pen.
- Its frontend/API/database monorepo shape should not be imposed on the engine's own architecture; take the shell, not the structure.
- Stripe billing specifics are irrelevant until Living Pen actually charges anyone.

## Verdict

**Peripheral but useful.** Nothing for the drawing engine itself; a solid, borrowable template for the hosted product shell (accounts, per-user isolation, deploy/launch discipline) if and when Living Pen becomes a service.
