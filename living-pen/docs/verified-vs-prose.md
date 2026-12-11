# Living Pen verified versus prose-only (adopted 2026-12-02)

Corrections 2026-12-07: several "does not exist" bullets below are stale — the files now exist under `living_pen/`; each corrected bullet says what the file actually does and what is still missing.

## Verified in code

- Stage 1 qalam to PNG: Catmull-Rom centreline, nib law, minimum-jerk smoothing, SHA-256 determinism. The real-nib photo comparison was not tested.
- Five-pass brush painting with exact replay from saved ordered marks.
- Magic Ink seven-clip motion plans as JSON, with two-bone IK and critically damped springs. 840 pose frames claimed tested in docs, not re-run here.
- Scene render to PNG and MP4 through ffmpeg, with ffprobe frame-count checks.
- Video repaint in code with cv2, numba and ffmpeg.
- Science library: curves, integrators, Verlet rope and cloth, IK, gait, rain, optics, randomness, ink fluid, 3D space. Each module carries a selftest function. 39 lessons in LESSONS.json.
- Numerics: 30 functions plus selftest, covering Hermite, Chebyshev, Newton, CG, heat, Poisson, FEM, PSOR, Gauss-Legendre, Nystrom and spherical harmonics.
- Book school: 198 lessons, 30 exercises and a local learning journal in code as data plus generators.
- Disney 12 principles in code as closed-form motion calibrations, not as animation.
- Anatomy and figure in code as parametric rules and rigs, schematic and not fitted or validated.
- Language workers as narrow fixed-geometry executors with oracle validation.
- No network, credential or exfiltration code in the 91 Python files scanned. No requests, urllib or socket imports in Living Pen code.

## Partial

- Mixed-media presets: six approximate presets in global_media.py. Not calibrated material simulations. Full capillary and Kubelka-Munk solver not implemented.
- Mesh animation: prototype only in attached_motion.py as a bilinear cage.
- Five books: lesson cards with page references, not ingested book text. Rights review required before redistributing or claiming the books were ingested.

## Prose-only

- Calligraphy in Arabic scripts with Ibn Muqla dot proportions. Correction 2026-12-07: `living_pen/calligraphy.py` now exists — but it is Arabic typesetting for lyric motion (real Naskh font through PIL + libraqm, kashida stretching, word-by-word right-to-left layout), not hand calligraphy; Ibn Muqla proportions and hand-drawn strokes are still not in code. Only a six-stroke sample_salam.json exists as a sample.
- Ink and paper physics: wicking, drying, Kubelka-Munk with 16 plus bands, Cosserat bristles. Correction 2026-12-07: `living_pen/media.py` + `living_pen/paper.py` now exist — a small honest wet-media simulation (capillary flow, edge darkening, granulation, Kubelka-Munk colour; procedural paper maps for height/absorb/fibre) after Curtis et al. 1997; wicking/drying with 16+ bands and Cosserat bristles are still not in code.
- Inverse painting and differentiable rasterisation. Correction 2026-12-07: `living_pen/inverse.py` now exists (greedy stroke placement after Hertzmann 1998, coarse-to-fine, straight strokes); differentiable rasterisation is still not in code.
- Full mesh animation with ARAP, optical flow and flicker metric. Correction 2026-12-07: `living_pen/animate.py` now exists (ARAP deformation, per-triangle warp, flicker metric, Farneback flow with cv2); automatic skinning from a skeleton and temporal coherence of re-drawn lines are still not done.
- Audio sync with whisperx onsets. Correction 2026-12-07: `living_pen/audio_sync.py` now exists (word timing from the reel's own caption bands plus optional faster-whisper word timestamps); whisperx itself is still not used.
- Teacher, student and examiner multi-agent system. Checklists and deterministic roles only.
- Continuous and autonomous learning and model training. Explicitly not in code.
- magic_pen as an engine. One SKILL.md file only, a production workflow.
- The 107 language academy as 107 working languages. Five lessons exist, 102 entries are proposed exercises.
- Full V74 stages 2 to 8, the V78 fusion release and a main release. Blocked by a failed regression and a Stroke type incompatibility, with exact-head CI and owner sample review pending.
