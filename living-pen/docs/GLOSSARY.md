# مسرد القلم الحي — Living Pen Glossary

Arabic-first / English glossary for the living-pen build (GitHub repo `kosif199022-jpg/living-pen`, "القلم الحي").

Sources only: `~/workspace/living-pen-build/docs/living-pen-skill.md` and `~/workspace/living-pen-build/docs/verified-vs-prose.md` (both adopted 2026-12-02). No GitHub calls were made. Nothing is invented: any term not defined in those two sources is marked **UNVERIFIED** and given no definition.

Status key: **implemented** = present/verified in code per the sources; **spec-only** = design/prose only, no code; **workflow-only** = a production workflow, not an engine; **partial** = partly implemented, see the entry.

| # | Arabic term | English term | Definition (one line) | Status |
|---|---|---|---|---|
| 1 | القلم الحي | Living Pen | Deterministic drawing engine that compiles a bounded validated JSON plan to qalam strokes and rasterizes them to PNG on CPU with NumPy and Pillow only. | implemented (Stage 1); later stages spec-only |
| 2 | الوردة الحمراء | Red Rose | The parent engine/CLI (`rose.py`) that Living Pen plugs into; Living Pen has no standalone entry point. | implemented |
| 3 | الحبر السحري | Magic Ink | A style and workflow inside Living Pen: paint a storybook scene with the five-pass method, move it with one of seven articulated clips, and export a JSON pose plan. | implemented (pose plans only — never a finished video) |
| 4 | magic_pen | magic_pen | A production workflow skill (a single `SKILL.md`, no code) that rebuilds a supplied video and audio into a reel, with a storyboard approval gate and a verified H.264 MP4 output. | workflow-only |
| 5 | قلم | qalam | The stroke-drawing instrument of Living Pen: a stroke is a centreline with pressure, tilt and nib law. | implemented (Stage 1) |
| 6 | قانون الريشة / قانون السنّ | nib law | The rule in `tools.py` (Qalam ideal reed nib) that turns pressure/tilt along a stroke into nib width/shape. | implemented (Stage 1) |
| 7 | الخط المركزي | centreline | The central path of a stroke, along which pressure, tilt and nib law are applied. | implemented (Stage 1) |
| 8 | كاتمول–روم | Catmull-Rom | The curve type used for a stroke's centreline in `strokes.py`. | implemented (Stage 1) |
| 9 | الحد الأدنى للارتجاج / حركة بأقل نترة | minimum-jerk | The smoothing applied to stroke motion, so the centreline motion is minimum-jerk. | implemented (Stage 1) |
| 10 | الفرشاة الخماسية / الطريقة الخماسية | five-pass brush (five-pass method) | The primary painting method: five passes from coarse to fine with soft brushes, saving the ordered marks so the same painting replays exactly. | implemented (verified: exact replay) |
| 11 | حركية عكسية بعظمتين | two-bone IK (two-bone inverse kinematics) | Inverse kinematics in `magic_ink.py` that preserves bone lengths when posing a two-bone chain. | implemented |
| 12 | نوابض مخمّدة حرجيًا | critically damped springs | Springs in `magic_ink.py` used in the seven-clip motion plans, damped at the critical rate. | implemented |
| 13 | مشهد التجهيز / مشهد الدمية | rig scene | UNVERIFIED — the term is not defined in the two source documents; no definition is given here. (Related only: figure/anatomy rigs in code are parametric rules, schematic and not fitted or validated.) | UNVERIFIED |
| 14 | مواصفة العرض | render_spec | UNVERIFIED — the term is not defined in the two source documents; no definition is given here. (Related only: `pen scene` takes a spec file and an output PNG/MP4; whether that file is `render_spec` is not established.) | UNVERIFIED |
| 15 | المرحلة الأولى | Stage 1 | Qalam-to-PNG: Catmull-Rom centreline, nib law, minimum-jerk smoothing, SHA-256 determinism. | implemented / verified in code |
| 16 | المراحل 2–7 | Stages 2–7 | The later V74 stages after Stage 1; the sources describe the full V74 stages 2–8 (and the V78 fusion release and a main release) as not built, blocked by a failed regression and a Stroke type incompatibility, with exact-head CI and owner sample review pending. | spec-only / prose-only |
| 17 | مدرسة التظليل | Book school: shading | One of the five book schools (`pen shade`): shading lessons in the `five_books` package. | partial — lesson cards with page references, not ingested book text |
| 18 | مدرسة المانغا | Book school: manga | One of the five book schools (`pen manga`): manga planning lessons in the `five_books` package. | partial — lesson cards with page references, not ingested book text |
| 19 | مدرسة التشريح الحي | Book school: life anatomy | One of the five book schools (`pen anatomy`): life-anatomy lessons in the `five_books` package. | partial — lesson cards with page references, not ingested book text |
| 20 | مدرسة الكرتون والسينماتوغرافيا | Book school: cartoon cinematography | One of the five book schools (`pen cartoon`): cartoon cinematography lessons in the `five_books` package. | partial — lesson cards with page references, not ingested book text |
| 21 | منهج الممارسة 365 يومًا | Book school: 365-day practice curriculum | One of the five book schools (`pen practice`): the 365-day practice curriculum in the `five_books` package. | partial — lesson cards with page references, not ingested book text |
| 22 | أكاديمية اللغات الـ107 | 107-language academy | A language curriculum data file (`language_curriculum_107.json`): 5 implemented lessons and 102 proposed exercises; its own note calls it an owner-machine qualification snapshot, not current execution proof. | partial — 5 lessons implemented, 102 proposed |
| 23 | بوابة الدعاء | dua gate | UNVERIFIED — the term is not defined in the two source documents; no definition is given here. | UNVERIFIED |
| 24 | فحص ما قبل التشغيل على حاسوب المالك | owner-PC preflight | The `pen device-preflight` check of the device setup before drawing, animation or video work. | implemented (command listed in the skill doc; not separately verified in verified-vs-prose.md) |

## Notes

- The five implemented language lessons are: cast (JavaScript), blink (Ruby), gust (Go), splash (Java) and camera (Python); each is one 1D animation channel, not a language course.
- The seven Magic Ink clips are: idle, sway, side-step, arm-flow, stretch, squat and side-bend; output is a JSON pose plan, never a finished video.
- The book school as a whole holds 198 lessons across 10 books, 18 kits and 13 tracks, plus 30 exercises (`book_school.py`, `book_exercises.py`); the lessons are cards with page references, not ingested book text.
- Prose-only items explicitly excluded from Living Pen claims: Arabic calligraphy with Ibn Muqla dot proportions, ink/paper physics, inverse painting, full mesh animation (ARAP/optical flow), whisperx audio sync, a multi-agent teacher/student/examiner system, and continuous/autonomous learning or model training.
- No definitions were invented for entries 13, 14 and 23; they are marked UNVERIFIED pending a source that defines them.
