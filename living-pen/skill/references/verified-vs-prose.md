# Living Pen verified versus prose-only (adopted 2026-12-02)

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

- Living Pen Pro (2026-12-05), `engine/living_pen/pro/`, 26 tests in `test_living_pen_pro.py`: pressure brushes, layers with blend modes and OpenRaster, smart ink, gap-closing fill, SVG import and export, book tools tied to lesson rules, book adviser, one JSON document, curved inverse strokes, Studio `/draw`, five MCP tools. Limits in `docs/LIVING_PEN_PRO.md`.

## Partial

- Mixed-media presets: six approximate presets in global_media.py. Not calibrated material simulations. Full capillary and Kubelka-Munk solver not implemented.
- Mesh animation: prototype only in attached_motion.py as a bilinear cage.
- Five books: lesson cards with page references, not ingested book text. Rights review required before redistributing or claiming the books were ingested.

## Prose-only

- Calligraphy in Arabic scripts with Ibn Muqla dot proportions. No calligraphy.py exists. Only a six-stroke sample_salam.json exists.
- Ink and paper physics: wicking, drying, Kubelka-Munk with 16 plus bands, Cosserat bristles. No media.py or paper.py exists.
- Inverse painting and differentiable rasterisation. No inverse.py exists.
- Full mesh animation with ARAP, optical flow and flicker metric. No animate.py exists.
- Audio sync with whisperx onsets. No audio_sync.py exists.
- Teacher, student and examiner multi-agent system. Checklists and deterministic roles only.
- Continuous and autonomous learning and model training. Explicitly not in code.
- magic_pen as an engine. One SKILL.md file only, a production workflow.
- The 107 language academy as 107 working languages. Five lessons exist, 102 entries are proposed exercises.
- Full V74 stages 2 to 8, the V78 fusion release and a main release. Blocked by a failed regression and a Stroke type incompatibility, with exact-head CI and owner sample review pending.
