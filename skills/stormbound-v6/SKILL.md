---
name: stormbound-v6
description: Create cinematic 2.5D films from separate image plates with projected relief meshes, articulated action, timed weather, light, sound and QA. Use for Stormbound V6, image-to-film, dragon roar replay, or تحويل الصور إلى فيلم سينمائي بطريقة ستورم باوند.
---

# Stormbound V6

Work from the directory containing this file. Use a fresh writable copy per production. Read GUIDE_AR.md before choosing a route. Keep original textures and movie unchanged. Treat example assets as private. Do not publish them or copy a reference character into unrelated work.

## Choose the deliverable

1. Reference review. Run `python3 scripts/check.py`, then `sh scripts/replay.sh extract` for the silent 92-frame reference. Do not describe extraction as a new render.
2. Rebuild the roar. Run `sh scripts/replay.sh rebuild` in a fresh directory. The original Ruby, Nadesiko and Tonyu2 samples are baked. Name them as precomputed unless actually regenerated. Only the roar has original scene source. Other frames and audio come from the master.
3. Make a new film. Check the brief, approved image references, aspect, duration and permission for assets. Plan shots by frame. Create distinct environment, action, reaction and detail plates. Use the supplied six-shot example as a working implementation. Run `python3 scripts/film.py` to create StarParcel-V3.mp4. This overwrites that example output. Copy and adapt the script and plates to a new project for other stories.

## Owner standard (binding)

Read STANDARD_AR.md before any production. It is the owner's approved delivery standard (Stormbound V6 report, 2026-12-12): eleven stages in order, a fixed report layout, an evidence rule and the split of duties between Golden Dragon, Red Rose, White Rose and Living Pen.

## Studio tools (tested)

- `scripts/plate_motion.py`: renders a whole film from one `spec.json` (plates, soft masks, water/rotate/shift/bend/wave/sway/blink deforms, camera keys or baked curves, glow/motes/drops/spray/birds overlays, cuts and dissolves). Commands: `check`, `preview`, `render`, `contacts`. Example: `examples/fishing-animated/spec.json`.
- `scripts/jp_runtime.py`: `doctor` lists Ruby, Nadesiko, Tonyu2, Pyxel, pMetaPost and upMetaPost with versions; `run LANG SCRIPT OUT` runs a curve script and returns its sha256. It never installs.
- `scripts/scene_ar.py`: parses the Arabic scene language (مشهد، المكان، الوقت، الطقس، الشخصية، الكاميرا، الإضاءة، المدة، الجودة) into a timed plan. It keeps the owner's words and lists blocked actions instead of guessing.
- `scripts/delivery_report.py`: writes the Arabic delivery report from `manifest.json`. A tool counts as used only with a version and a hashed artifact.
- `scripts/package_project.py`: makes the reproducible ZIP with setup.sh, run.sh (TEST, BAKED) and SHA256SUMS, and keeps fonts, secrets and media out by default.
- Tests: `PYTHONPATH=. python tests/test_stormbound_studio_tools.py` from the repository root.

## Production protocol

- Lock screen direction, eye line, lens, subject proportions and key-light direction. Never render a contact sheet or phone interface as a shot.
- Separate depth planes. Use silhouettes for rigid boundaries. Use triangular meshes, pivots and joint constraints for articulated motion. Keep visible geometry inside available texture coverage. Do not claim skeletal motion for a static pose.
- Use seconds for physical motion. Use frame indices for cuts. Align contacts, reflections, spray, emissive light and sound on a shared clock. Review at normal speed and frame by frame.
- Export H.264 yuv420p with AAC and faststart. Check the new example with `python3 scripts/check.py StarParcel-V3.mp4 312 24`. Adjust the expected dimensions in a project copy for other formats.
- Report what was generated, inherited, tested and blocked. Deliver MP4, reproducible inputs and QA. Append results to White Rose MEMORY.md when operating inside that project with write access.

## Operator references

Read TOOLS_AR.md for the production inventory, provenance and runtime profiles. Use `python3 scripts/doctor.py` before rendering. Consult ROADMAP_AR.md for future work and acceptance tests. Never present proposed capabilities as delivered. For more motion than warps can give (casting, walking, turning), say so and offer image-to-video or a skeletal rig; do not stretch a plate to fake it. The Git source snapshot omits private media. The complete owner ZIP provides example/ and references/.
