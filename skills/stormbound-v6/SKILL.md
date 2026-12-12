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

## Production protocol

- Lock screen direction, eye line, lens, subject proportions and key-light direction. Never render a contact sheet or phone interface as a shot.
- Separate depth planes. Use silhouettes for rigid boundaries. Use triangular meshes, pivots and joint constraints for articulated motion. Keep visible geometry inside available texture coverage. Do not claim skeletal motion for a static pose.
- Use seconds for physical motion. Use frame indices for cuts. Align contacts, reflections, spray, emissive light and sound on a shared clock. Review at normal speed and frame by frame.
- Export H.264 yuv420p with AAC and faststart. Check the new example with `python3 scripts/check.py StarParcel-V3.mp4 312 24`. Adjust the expected dimensions in a project copy for other formats.
- Report what was generated, inherited, tested and blocked. Deliver MP4, reproducible inputs and QA. Append results to White Rose MEMORY.md when operating inside that project with write access.

## Operator references

Read TOOLS_AR.md for the production inventory, provenance and runtime profiles. Use `python3 scripts/doctor.py` before rendering. Consult ROADMAP_AR.md for future work and acceptance tests. Never present proposed capabilities as delivered. The Git source snapshot omits private media. The complete owner ZIP provides example/ and references/.
