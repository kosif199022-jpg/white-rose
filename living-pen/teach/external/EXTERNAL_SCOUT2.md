# EXTERNAL repos — Scout batch 2 (wave 5)

- Scout date: 2026-12-02
- Scope: DISCOVERY ONLY. GitHub repo pages via browser.search + browser.open. No Scribd, no archive.org, no lesson files written.
- Previous batch (done, NOT re-listed): Three.js, p5.js, GSAP, D3.js, matplotlib, Lottie.

## Counts

| | n |
|---|---|
| Candidates checked | 8 |
| Readable (repo page + README opened and verified) | 8 |
| Copyleft (GPL/LGPL — learn-only, never embed) | 0 |
| Not found / unreadable | 0 |

All 8 candidates verified live on GitHub on 2026-12-02. Every one is MIT-licensed (see licence notes below for two metadata quirks). No copyleft repo was found in this batch, so the "at most 1 copyleft" allowance was not used.

## Ranked table — best 6 to assign first

| Rank | Repo | Licence | Version | Stars (approx, 2026-12-02) | Teaching notes — what the Pen can learn |
|---|---|---|---|---|---|
| 1 | https://github.com/fabricjs/fabric.js — Fabric.js | MIT (GitHub metadata + LICENSE file) | v6.4.3 (per README CDN example; v6 line) | ~31,600 | Interactive canvas object model: retained scene graph over HTML5 canvas, objects (Rect/Circle/Text/Path/Group) with scale/move/rotate/skew/group + controls; SVG-to-canvas AND canvas-to-SVG parsing; JPG/PNG/JSON/SVG I/O; image filters, gradients, patterns, brushes; JSON scene serialisation (`loadFromJSON`); Node.js rendering path. Most directly relevant to the Pen's own drawing engine. Also ships an agent skill (`.agents/skills/fabricjs-open-pr`). |
| 2 | https://github.com/juliangarnier/anime — anime.js | MIT (GitHub metadata + LICENSE.md) | v5.0.0 (published 2026-12-01; v4.5.0 was stable until then) | ~75,400 | Lightweight animation engine for CSS, SVG, DOM attributes, JS objects, WebGL/WebGPU/Canvas2D. Teachable patterns: one declarative API across target types; timelines + keyframes; `stagger()`; easing library (incl. custom cubic-bezier); playback controls (play/pause/restart/seek); Draggable; Adapter API for custom targets (incl. Three.js adapter); visual editor. Core motion vocabulary for the Pen. NOTE: v5 is days old — workers should pin v5.0.0 and expect most third-party docs to still describe v4. |
| 3 | https://github.com/motiondivision/motion — Motion (formerly Framer Motion) | MIT core (GitHub metadata + LICENSE.md + README "Motion is MIT licensed") | v14.14.0 (13 Nov 2026) | ~36,000 | Animation library for React, JavaScript and Vue from one hybrid engine (JS + native browser APIs, GPU-accelerated, 120fps claim). Teachable patterns: declarative `motion` components + `animate` prop; spring physics; gestures; layout transitions; scroll-linked effects; timelines; `AnimatePresence` enter/exit. Bonus: the repo documents AI-agent use itself — free MIT `/motion` skill via `npx motion-ai`, MCP server, `llms.txt` index. CAUTION: Motion+ is a separate PAID product (extra examples/APIs) — teach the MIT core only, never the paid material. |
| 4 | https://github.com/paperjs/paper.js — Paper.js | MIT per README ("Distributed under the MIT license. See LICENSE") + LICENSE.txt file — BUT GitHub repo metadata reads "Other (NOASSERTION)", so the assigned worker must re-confirm from LICENSE.txt before embedding anything | v0.17.0 (Oct 2026; release list also shows v0.16.0 / v0.14.0) | ~15,200 | "Swiss Army Knife of Vector Graphics Scripting". Teachable patterns: Bézier path math (segments, handles, curves); boolean path operations (faster in 0.14+); PaperScript (scripting dialect compiled to JS); scene/project/view model; SVG import/export; raster + vector interop; hit-testing; symbol/gradient support. Deepest vector-geometry source in this batch — the Pen's curve/bezier rules should come from here. Default branch is `develop` (Git-Flow; `main` only on release). |
| 5 | https://github.com/pixijs/pixijs — PixiJS | MIT (GitHub metadata + LICENSE file + README) | v8.22.0 (v8 line) | ~49,000 | Fastest/most flexible 2D WebGL + WebGPU renderer ("HTML5 Creation Engine"). Teachable patterns: scene graph (Application/Container/Sprite/Graphics/Text); asset loader; smart batching + render textures; masking, filters, blend modes, dynamic textures; ticker (frame-independent delta time); mouse/multi-touch events; accessibility. Bonus: the org ships its own agent skills repo (`pixijs/pixijs-skills`, 26 skills, MIT, version-scoped to v8) — a model for how the Pen should package its own knowledge. Largest codebase in this batch; split by subsystem if needed. |
| 6 | https://github.com/rough-stuff/rough — Rough.js | MIT (GitHub metadata + LICENSE file + README) | v4.6.6 | ~21,500 | Tiny (<9 kB) hand-drawn/sketchy graphics library for Canvas AND SVG. Teachable patterns: generator → Drawable → OpSet → Op pipeline (high-level shape → low-level draw ops); seeded randomness for reproducible sketchiness; `roughness`/`bowing` parameters; 7 fill styles (hachure, solid, zigzag, cross-hatch, dots, dashed, zigzag-line); SVG-path sketching + arc-to-canvas conversion. The Pen's hand-drawn look maps directly onto this — smallest, cleanest codebase in the batch, ideal first assignment for a new worker. CAUTION: maintenance — no push since July 2024 (reported Nov 2026); teach the stable v4.6.6, do not expect upstream fixes. Old npm metadata still points at the former `pshihn/rough` path; canonical repo is now `rough-stuff/rough`. |

## Reserves (verified, assign next — not in this batch of 6)

| Repo | Licence | Version | Stars (approx) | Why held back |
|---|---|---|---|---|
| https://github.com/konvajs/konva — Konva | MIT per README ("Konva is MIT licensed and does not require a license key") + LICENSE file — BUT GitHub repo metadata reads "Other (NOASSERTION)"; worker must re-confirm from LICENSE before embedding | v10.3.0 (per Aug 2026 docs index; one audit listed v9.3.18) | ~15,100 | Excellent (Stage/Layer/Group/Shape scene graph, per-shape events, drag/transform, caching, filters, Node.js + Web Worker rendering, React/Vue/Svelte/Angular bindings, official MCP server). Held back only because it overlaps heavily with Fabric.js (#1) — assign after Fabric, or to compare the two scene-graph designs. |
| https://github.com/jonobr1/two.js — Two.js | MIT (GitHub metadata + LICENSE file) | v0.8.24 (28 Aug 2026) | ~8,800 | Renderer-agnostic 2D drawing API: same scene code renders to SVG, Canvas2D or WebGL; shapes, paths, text, gradients; headless/Node rendering; ES6 modules. Smallest star count in the batch and the thinnest docs of the eight; still a clean, focused teaching source — first reserve if a 7th worker frees up. Default branch is `dev`. |

## Per-candidate verification log (all opened 2026-12-02)

| Candidate | Repo page opened? | README readable? | Licence source | Notes |
|---|---|---|---|---|
| Fabric.js | Yes — fabricjs/fabric.js, 31,574 stars, LICENSE file present | Yes, full README | GitHub metadata: MIT | 185 releases; active (commit days before check). |
| Paper.js | Yes — paperjs/paper.js, 15,230 stars, LICENSE.txt present | Yes, full README (709 lines) | README: MIT; GitHub metadata: NOASSERTION — flag for worker | 35 releases; default branch `develop`. |
| anime.js | Yes — juliangarnier/anime, 75,400 stars, LICENSE.md present | Yes, full README | GitHub metadata: MIT; README footer "© Julian Garnier \| MIT License" | 38 releases; v5 migration guide in README. |
| Motion (Framer Motion) | Yes — motiondivision/motion, 35,994 stars, LICENSE.md present | Yes, full README | GitHub metadata: MIT; README: "Motion is MIT licensed" | 0 GitHub Releases listed (tags: 1,372); version from npm/tags — v14.14.0, 13 Nov 2026. Former name Framer Motion; import from `motion/react`, not `framer-motion`. |
| Rough.js | Yes — rough-stuff/rough, 21,546 stars, LICENSE file present | Yes, full README | GitHub metadata: MIT; README: "MIT License" | 15 releases; last push July 2024 (maintenance caveat). |
| Two.js | Yes — jonobr1/two.js, 8,833 stars, LICENSE file present | Yes, full README | GitHub metadata: MIT | 39 releases; default branch `dev`; in operation since 2012. |
| Konva | Yes — konvajs/konva, 15,085 stars, LICENSE file present | Yes, full README | README: MIT; GitHub metadata: NOASSERTION — flag for worker | 63 releases; fork of KineticJS. |
| PixiJS | Yes — pixijs/pixijs, 48,980 stars, LICENSE file present | Yes, full README | GitHub metadata: MIT; README: "released under the MIT License" | 313 releases; default branch `dev`. |

## Gaps — repos wanted but NOT verified

- None of the 8 candidates failed verification: 0 not found, 0 unreadable.
- Partial-verification notes (not blockers, but the assigned workers must close them):
  - Fabric.js: exact latest release tag was not shown on the repo page during this check; version v6.4.3 is taken from the README's CDN example. Worker should confirm the latest tag from the Releases page before writing the lesson.
  - Paper.js and Konva: GitHub's licence metadata reads "Other (NOASSERTION)" for both, although each repo's README states MIT and each has a LICENSE file. Workers must read the LICENSE file itself and record the exact licence text before any embedding decision.
  - Motion: no GitHub Releases listed (versioned via npm/tags); v14.14.0 taken from a 27 Nov 2026 third-party check. Worker should confirm the tag.
  - anime.js v5.0.0 was published 2026-12-01 — one day before this scout. Workers should treat v5 as the target and note where v4 docs differ.
  - Rough.js: no push since July 2024 — not a verification failure, but workers should not assume upstream activity.
- No copyleft repo was included in this batch. If the coordinator wants the allowed 1 copyleft (learn-only) slot filled, a future scout should check a GPL/LGPL graphics tool (e.g. a GPL-licensed vector editor library) deliberately — none was sought here.

## Assignment recommendation

Assign in rank order, one worker per repo: Fabric.js → anime.js → Motion → Paper.js → PixiJS → Rough.js. Konva and Two.js are verified reserves for the next batch. All six are MIT, so patterns/rules may be rebuilt in the Pen's own words and (where the licence allows) code patterns adapted; no copyleft material is in this batch, so nothing here is learn-only.
