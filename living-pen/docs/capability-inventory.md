# Red Rose capability inventory (adopted 2026-12-02)

Source: kosif199022-jpg/golden-dragon-alloy-private, branch main, path red-rose.
Live registry checked 2026-12-02 with `python3 code/red-rose/rose.py capabilities`: 78 capabilities.
Docs disagree on counts across snapshots (11, 13, 15, 17, 51, 65, 78). The live output is the working registry.
Full evidence: `.scratch/core-docs-summary.md`, `.scratch/inventory.md`, `.scratch/living-pen-summary.md`, `.scratch/test-results.md`, and `ADOPTION_REPORT.md`.

## Verified in code and runnable here

- Knowledge and memory: knowledge.search, knowledge.route, knowledge.stats, memory.recall, learning.record, style.list, character.svg. Local SQLite only.
- Video: video.verify (FFmpeg), video.produce (CairoSVG), video.preview, video.scene_analyze (FFprobe frame-change cuts), video.recut (FFmpeg trim and concat, audio preserved), video.timeline_analyze, video.edit_suggest (bounded explainable EDL), video.shot_score (per-shot luma, detail, motion, audio on a 64x36 proxy).
- Audio: audio.analyze, loudness fix. Audio activity is not speech detection.
- Drawing and motion: Living Pen qalam stroke path, five book schools, science library, numerics library. See the Living Pen skill.
- Thinking and planning: physics.simulate, math.geometry, science.compute, thinking.reason, decision.make, code.analyze, accounting.check (no professional opinion), governance.audit, architecture.check, agents.coordinate, learning.evolve, compose.pipeline, roadmap.status. Every result carries its limits.
- Styles and directing: 22 styles, style cocktails, borrow, direct (show treatment, wait for owner approval before rendering).
- Intelligence: intelligence.director, intelligence.fusion, reel.motion, mind.audit as read-only assessment, never neural training or a full reel.
- Traceability: qa.trace for paraphrased decisions A01 to A35. Not the original 1400 questions.
- Recipes (8): title-frame-ar, title-clip-mp4, shot-report-recut, captions-from-words, loudness-fix, bank-reconcile, iphone-export, beat-synced-cut.
- Dua reels: 112 themes, two measured account styles, voices-by-day library, Pinterest clip libraries, lyric-motion engine. Under the mandatory dua source and font gate, which needs owner assets and approval.

## Coded but untested, or candidate only

- V27 and V28 fusion adapters (8): motion.core, text.motion, graphics.motion, studio.render, net.fetch, app.bridge, prompt.prepare, playbook.library. Owner ordered do not test.
- 107 language academy: 5 implemented lessons out of 107. See the Living Pen skill.
- Book school, cartoon school, animation academy, Disney study: parametric lessons and calibrations, not validated artistry. See the Living Pen skill.
- Global drawing workers (wenyan, lua, hsp, paper): one fixed 17-point curve each, geometry verified on the owner PC, render and CI pending.
- Roadmap 1400: 1398 of 1400 reported answered in tested code on one branch, while the verbatim 1400 texts were never recovered. Do not present both claims as one fact.

## Spec-only (V74 stages 2 to 7)

- Calligraphy (naskh, thuluth, diwani, ruqah, kufi, Ibn Muqla dot proportions).
- Ink and paper physics (Kubelka-Munk 16 plus bands, Fick diffusion, Lucas-Washburn, Cosserat bristles).
- Inverse painting (differentiable rasterisation, Adam and L-BFGS).
- Mesh animation (ARAP, optical flow, Lagrangian advection, flicker metric).
- Audio sync (whisperx onsets).

## Explicitly not claimed

- Semantic scene understanding, speech detection, phoneme recognition, focus and composition judgement, photorealism, 3D rigging, AI image to video, motion capture.
- Full fusion of all 25675 or 26214 or 35303 imported units. Imported rows are descriptions, not executables.
- The 1400 verbatim questions. Only 35 paraphrased decisions exist in QUESTIONS_AND_ANSWERS.md.
- Model training, continuous autonomous learning, account-wide chat sync, model weight transfer.
