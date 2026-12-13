# claude-animation-studio — Living Pen adaptation (القلم الحي)

- **Source skill:** `claude-animation-studio` (superskill 01, version 1.2.0) from repo `kosif199022-jpg/100-superskills`, path `skills/claude-animation-studio/SKILL.md`
- **Source verbatim:** `SOURCE_SKILL.md` in this directory (5,084 chars, 81 lines, SHA b387849670b34cf0c31afbe68ca270bfe13ee566)
- **Target repo:** `kosif199022-jpg/living-pen` ("القلم الحي" / Living Pen)
- **Date:** 2026-12-02
- **GitHub calls used:** 2 of 4 max (repo-root listing + SKILL.md fetch). No 429 encountered. Not blocked.
- **Status:** Adaptation / specification only at this stage. Nothing was pushed to GitHub.

## What the skill teaches

A complete, editor-free animation-video pipeline inside Claude, in strict order:

1. **Frame the brief** — platform, aspect ratio (9:16 / 16:9 / 1:1), duration, audience, goal, first-second hook, closing call.
2. **Visual identity first (mandatory gate)** — `DESIGN.md` with a 3–5 colour palette with roles, one Arabic + one Latin typeface, motion rules, and a "what we do NOT do" list.
3. **Storyboard** — `STORYBOARD.md`: beat table with start/end times, what appears, movement, suggested voice-over.
4. **Layout before motion** — build each scene's hero frame as static HTML/CSS, then add entrances (`from`) and exits (`to`).
5. **One deterministic timeline** — everything is a function of time, `render(t)`; no element reads the device clock, so video matches preview frame-for-frame.
6. **Capture** — `scripts/capture.py` photographs frames with Playwright (Edge/Chromium) at the required dimensions.
7. **Encode** — `scripts/encode.py` builds MP4 (H.264, yuv420p) with ffmpeg, merges audio if present, and builds a `contact-sheet.png` verification board.
8. **QA** — `scripts/qa.py` detects black/white frames, duplicate consecutive frames (freezing), sharp jumps, and motion distribution; visual review of the contact sheet before delivery.

Quality gates (no delivery before passing): no default colours (`#333`, `#3b82f6`) and no banned fonts (Inter, Roboto, Poppins); varied easing (not every element entering from the same direction at the same speed; slowest scene 3× the fastest); scene structure 30% build / 40% breathe / 30% resolve, exit faster than entrance; text ≥ 40px at 1080p, contrast 4.5:1, reading time shorter than display time.

Outputs: `DESIGN.md`, `STORYBOARD.md`, `index.html` (live scene), `frames/` + `<name>.mp4`, `contact-sheet.png` + `qa.json`. Supports 2D (SVG/Canvas) and 3D (Three.js) plus GSAP. Triggers (AR/EN): انميشن / أنيميشن / فيديو متحرك / موشن / حركة / اعمل فيديو; animation / animated video / motion video / render frames / make an animation.

The skill is composed from KOSIF Atlas skills (open licences): gsap / hyperframes (2702-hyperframes, Apache-2.0), awwwards-motion (95-awwwards-motion, MIT), remotion-maps / remotion-best-practices (2712-remotion, MIT), animate (388-animation-helper, MIT), 9525-animate (2460-pixel-art, MIT), remotion-video-builder (3198-remotion, Apache-2.0). Its `references/sources.md` excerpts are read-only reference, not code to run unread.

## How Living Pen adopts it (animation studio workflow)

Living Pen (القلم الحي) is a qalam/drawing engine with deterministic strokes, painting passes, motion plans and book schools. The studio skill maps onto it as follows:

| Studio step | Living Pen adoption |
|---|---|
| Brief + DESIGN.md gate | Kept as-is. The Living Pen visual identity (palette with roles, Arabic typeface first, "what we do NOT do") is written before any drawing. Arabic input ⇒ Arabic output unless asked otherwise. |
| STORYBOARD.md beats | Kept as-is. Each beat becomes one Living Pen scene / motion plan with explicit start/end times. |
| Layout before motion | Kept as-is. Hero frame first (static composition), then `from`/`to` entrances and exits. |
| Deterministic `render(t)` | **Core fit.** Living Pen motion plans are already deterministic functions of time; no stroke, layer or camera element may read the device clock. This is the shared invariant that makes frame capture reproducible. |
| 2D SVG/Canvas scenes | Native fit: Living Pen strokes render as SVG/Canvas. `templates/scene-2d.html` is the model for a Living Pen scene page. |
| 3D (Three.js) / GSAP | Optional extensions only. Living Pen's primary output is 2D qalam work; 3D and GSAP are adopted only when a scene explicitly needs them, never by default. |
| Capture (Playwright) | Adopted as the frame pipeline: call `window.render(t)` per frame, save PNGs. Living Pen scenes must expose `render(t)` on `window` to be capturable. |
| Encode (ffmpeg → MP4) | Adopted as the assembly step: PNG frames → H.264/yuv420p MP4, audio merged if present, contact sheet built. |
| QA (qa.py + visual review) | Adopted as the delivery gate: black/duplicate/jump checks plus human review of the contact sheet before any video is delivered. |
| Arabic-first typography | Strengthened for Living Pen: lyric/typography work already prioritises beautiful Arabic writing above graphics; the studio's ≥40px / 4.5:1 / reading-time rules apply unchanged. |

Workflow in one line: brief → DESIGN.md → STORYBOARD.md → static hero frame → deterministic `render(t)` motion plan → Playwright frames → ffmpeg MP4 → QA + contact-sheet review → delivery.

## Implemented vs spec-only

**Implemented / already present in Living Pen (prior work, not built by this doc):**
- Deterministic qalam engine: strokes, painting passes, motion plans, book schools (per the Living Pen skill).
- Code-based montage / frame assembly approach already used for lyric-video work (typography-only, 9:16 vertical).

**Spec-only in this adaptation (not implemented by this staging task):**
- The studio scripts themselves — `scripts/capture.py`, `scripts/encode.py`, `scripts/new_scene.py`, `scripts/qa.py` — were **not** fetched (only `SKILL.md` was fetched, per the 2-fetch limit) and are **not** present in this staging directory. They must be ported/adapted into `living-pen` (or vendored under its scripts) before the pipeline can run end-to-end.
- The templates `templates/scene-2d.html` / `templates/scene-3d.html` and reference `references/motion-rules.md` were not fetched; they are spec-only here.
- No `DESIGN.md`, `STORYBOARD.md`, `index.html`, frames, MP4, contact sheet or `qa.json` was produced by this task.
- No Playwright/ffmpeg run was performed in this task; capture/encode/QA behaviour is described from the source SKILL.md, not verified by execution here.
- AI video generation remains blocked on this account by a regional restriction (HTTP 403, re-tested 2026-12-02); the studio pipeline matters precisely because it produces real video from code (frames + ffmpeg) without relying on generative video.

**Next steps for the build:** port `capture.py` / `encode.py` / `qa.py` / `new_scene.py` into living-pen, add a Living Pen `scene-2d.html` template exposing `window.render(t)`, and run one end-to-end 9:16 test scene through capture → encode → QA before claiming the studio workflow is implemented.
