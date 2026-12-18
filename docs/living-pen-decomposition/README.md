# تفكيك القلم الحي — كل الملفات

مولَّد بـ `tools/decompose_living_pen.py` من أرشيف النقل المتحقق ببصماته. تحليل ثابت فقط (AST وتعبيرات منتظمة)، لم يُشغَّل أي كود قديم ولم يُنسخ نص كتاب.
الحكم (covered/partial/gap) تقدير لفظي بالمطابقة مع أسماء وأغراض قدرات الوردة لترتيب العمل، وليس إثباتًا أن السلوك متطابق.

## الأرقام

- files: **5381**
- code_units: **1560**
- functions: **18791**
- classes: **784**
- cli_commands: **191**
- parse_errors: **0**

| الشجرة | ملفات |
|---|---|
| build | 1212 |
| engine | 2408 |
| program | 172 |
| skill | 25 |
| teach | 1564 |

| الدور | ملفات |
|---|---|
| generated_output | 1844 |
| lesson | 1383 |
| doc | 955 |
| engine | 349 |
| tool | 293 |
| demo | 243 |
| test | 194 |
| data | 70 |
| asset | 50 |

| الحكم | ملفات |
|---|---|
| covered | 857 |
| gap | 932 |
| partial | 1504 |
| not_applicable | 2088 |

## المجالات (محرك + أدوات + دروس كود)

| المجال | covered | partial | gap |
|---|---|---|---|
| audio | 14 | 10 | 6 |
| business | 1 | 3 | 0 |
| camera | 5 | 6 | 7 |
| drawing | 191 | 243 | 144 |
| film | 34 | 33 | 20 |
| general | 139 | 330 | 198 |
| look | 54 | 25 | 40 |
| math_physics | 11 | 19 | 22 |
| motion | 27 | 36 | 18 |
| render | 21 | 25 | 8 |
| text | 55 | 56 | 16 |
| thinking | 65 | 68 | 75 |

## مكتبات المحرك الخارجية

`math` (214), `json` (205), `__future__` (151), `hashlib` (121), `PIL` (117), `pathlib` (115), `re` (92), `numpy` (90), `subprocess` (89), `io` (70), `shutil` (68), `os` (67), `sys` (55), `plan_common` (54), `film_gate_common` (53), `csv` (41), `tempfile` (40), `random` (27), `copy` (19), `unicodedata` (18), `datetime` (16), `argparse` (15), `fractions` (14), `importlib` (14), `html` (13), `collections` (12), `xml` (12), `dataclasses` (12), `verify_media` (11), `base64` (10)

## أعلى فجوات المحرك (مرشحة لإعادة التنفيذ)

| الوحدة | سطور | دوال | أوامر | المجال | أقرب قدرة | الحكم |
|---|---|---|---|---|---|---|
| `engine/living_pen/numerics.py` | 435 | 32 | 0 | drawing | direct.storyboard_core (1.479) | gap |
| `engine/living_pen/student_commands.py` | 193 | 2 | 10 | drawing | think.book_rules (1.425) | gap |
| `engine/living_pen/five_books/upgrade_cli.py` | 280 | 3 | 6 | drawing | visual.anatomy (1.377) | gap |
| `engine/living_pen/song/web/main.js` | 173 | 18 | 0 | drawing | film.meshdirector (1.584) | gap |
| `engine/living_pen/animation_academy.py` | 151 | 13 | 1 | motion | film.spookygroup (1.553) | gap |
| `engine/living_pen/disney_acting.py` | 143 | 10 | 1 | motion | direct.shot_plan (1.364) | gap |
| `engine/science_v20.py` | 1210 | 12 | 0 | general | edit.html_report (1.131) | gap |
| `engine/decision_v21.py` | 1199 | 12 | 0 | thinking | film.dua_intake_gate (1.067) | gap |
| `engine/living_pen/workers/dragon_blender.py` | 255 | 12 | 0 | drawing | film.meshdirector (1.371) | gap |
| `engine/modeling3d_v23.py` | 2045 | 11 | 0 | motion | film.meshdirector (1.433) | gap |
| `engine/release_v26.py` | 1322 | 11 | 0 | film | finance.statement_audit_gate (1.496) | gap |
| `engine/vfx_v24.py` | 1197 | 11 | 0 | look | fx.rain_paths (1.559) | gap |
| `engine/living_pen/form_painter.py` | 392 | 11 | 0 | drawing | think.skill_mix (1.334) | gap |
| `engine/living_pen/science/optics.py` | 129 | 10 | 0 | look | visual.notan (0.858) | gap |
| `engine/living_pen/japanese_art.py` | 103 | 7 | 1 | thinking | render.panorama_stitch (1.425) | gap |
| `engine/living_pen/science/integrators.py` | 105 | 9 | 0 | drawing | visual.shot_analysis (1.073) | gap |
| `engine/living_pen/bootstrap.py` | 117 | 5 | 1 | drawing | edit.html_report (1.131) | gap |
| `engine/roadmap_1400.py` | 174 | 7 | 0 | general | motion.track (1.194) | gap |
| `engine/living_pen/nadesiko_worker.py` | 126 | 3 | 1 | look | direct.shot_plan (1.364) | gap |
| `engine/living_pen/device_preflight.py` | 65 | 3 | 1 | drawing | direct.shot_plan (1.364) | gap |
| `engine/anatomy.py` | 180 | 5 | 0 | drawing | visual.anatomy (1.377) | gap |
| `engine/cove.py` | 174 | 5 | 0 | drawing | film.cue_mark_audit (0.885) | gap |
| `engine/living_pen/workforce_catalog.py` | 69 | 2 | 1 | general | render.workforceprobe (1.333) | gap |
| `engine/capability_runtime.py` | 681 | 4 | 0 | thinking | audit.evidence_bundle (1.552) | gap |
| `engine/styles.py` | 36 | 4 | 0 | look | direct.directplan (1.408) | gap |
| `engine/toolbox.py` | 250 | 3 | 0 | drawing | film.beatgrid (0.6) | gap |
| `engine/living_pen/workforce_dec4_vector.py` | 233 | 3 | 0 | math_physics | render.workforceprobe (1.564) | gap |
| `engine/living_pen/media.py` | 222 | 3 | 0 | drawing | visual.procedural_paper_surface (1.377) | gap |
| `engine/living_pen/workforce_b5_interpreters.py` | 195 | 3 | 0 | drawing | render.workforceprobe (1.22) | gap |
| `engine/living_pen/science/randomness.py` | 119 | 3 | 0 | math_physics | visual.procedural_paper_surface (1.377) | gap |
| `engine/living_pen/workers/stroke-frame.cjs` | 66 | 3 | 0 | drawing | visual.stroke_reveal (1.288) | gap |
| `engine/living_pen/workers/creative-rapier.cjs` | 63 | 3 | 0 | general | film.rapier (1.026) | gap |
| `engine/speech.py` | 59 | 3 | 0 | text | edit.timeline (1.36) | gap |
| `engine/living_pen/attached_motion.py` | 57 | 3 | 0 | motion | direct.camera_motion (0.814) | gap |
| `engine/qa_trace.py` | 141 | 2 | 0 | general | audit.provenance (1.318) | gap |
| `engine/living_pen/figure_school.py` | 93 | 2 | 0 | drawing | direct.six_beat (1.425) | gap |
| `engine/portrait_full_pipeline.py` | 76 | 2 | 0 | drawing | film.barcut (0.927) | gap |
| `engine/living_pen/delta_school.py` | 71 | 2 | 0 | drawing | direct.shot_plan (1.364) | gap |
| `engine/living_pen/workforce_b5_logo.py` | 67 | 2 | 0 | math_physics | render.workforceprobe (1.333) | gap |
| `engine/identity.py` | 62 | 2 | 0 | general | film.turnwarp (0.823) | gap |
| `engine/living_pen/song/gen.py` | 61 | 2 | 0 | film | edit.scene_history (1.099) | gap |
| `engine/living_pen/construction_school.py` | 50 | 2 | 0 | thinking | direct.shot_plan (1.364) | gap |
| `engine/living_pen/science/__init__.py` | 33 | 2 | 0 | drawing | physics.collision (1.232) | gap |
| `engine/living_pen/science/verlet_rope.py` | 183 | 1 | 0 | general | film.layerrig (0.434) | gap |
| `engine/living_pen/workforce_dec4_batch7.py` | 152 | 1 | 0 | math_physics | render.workforceprobe (1.22) | gap |
| `engine/living_pen/workforce_b5_osl.py` | 129 | 1 | 0 | look | blender.bpyscene (1.454) | gap |
| `engine/living_pen/workforce_b5_compiler.py` | 125 | 1 | 0 | math_physics | render.workforceprobe (0.667) | gap |
| `engine/living_pen/workforce_b5_geometry.py` | 97 | 1 | 0 | math_physics | render.workforceprobe (1.22) | gap |
| `engine/living_pen/centerline_school.py` | 85 | 1 | 0 | drawing | edit.scene_history (1.367) | gap |
| `engine/living_pen/workforce_numeric_cli.py` | 78 | 1 | 0 | math_physics | render.workforceprobe (1.333) | gap |
| `engine/living_pen/academy_coordinator.py` | 60 | 1 | 0 | general | film.frameeval (0.409) | gap |
| `engine/living_pen/five_books/registry_bridge.py` | 58 | 1 | 0 | thinking | think.book_rules (1.425) | gap |
| `engine/living_pen/academy.py` | 55 | 1 | 0 | thinking | fx.rain_paths (1.021) | gap |
| `engine/verify_media.py` | 48 | 1 | 0 | render | edit.timeline (1.162) | gap |
| `engine/living_pen/song/render.mjs` | 33 | 1 | 0 | render | render.frame_shards (0.831) | gap |
| `engine/living_pen/__init__.py` | 5 | 1 | 0 | drawing | film.font_qa (0.943) | gap |
| `engine/living_pen/song/poll.py` | 36 | 0 | 0 | render | rig.contact_qa (1.225) | gap |
| `engine/living_pen/tools.py` | 30 | 0 | 0 | math_physics | visual.procedural_paper_surface (1.377) | gap |
| `engine/living_pen/five_books/__init__.py` | 14 | 0 | 0 | drawing | film.font_qa (0.943) | gap |
| `engine/living_pen/five_books/cli_metadata.py` | 8 | 0 | 0 | general | think.skillgraph (0.754) | gap |

## كل وحدات المحرك

| الوحدة | الدور | المجال | الأجزاء | أقرب قدرة | الحكم |
|---|---|---|---|---|---|
| `engine/accounting_v21.py` | engine | business | 11f/0c/0cli | audit.trial_balance | partial |
| `engine/agents_v22.py` | engine | thinking | 11f/0c/0cli | edit.delivery_check | partial |
| `engine/alloy_fusion.py` | engine | general | 4f/0c/0cli | edit.lrc_import | partial |
| `engine/anatomy.py` | engine | drawing | 5f/0c/0cli | visual.anatomy | gap |
| `engine/appbuilder_v24.py` | engine | text | 11f/0c/0cli | think.request_router_gate | partial |
| `engine/arabic_shape.py` | engine | text | 10f/1c/0cli | text.arabic_shaping | covered |
| `engine/architecture_v22.py` | engine | general | 24f/1c/0cli | edit.delivery_check | partial |
| `engine/atlas_router.py` | engine | general | 6f/0c/0cli | reader.search | partial |
| `engine/audio_descriptors.py` | engine | audio | 15f/0c/0cli | audio.waveform | covered |
| `engine/audio_scene_v17.py` | engine | film | 3f/0c/0cli | edit.timeline | covered |
| `engine/audio_v25.py` | engine | audio | 10f/0c/0cli | audio.mix_wav | covered |
| `engine/audit_governance.py` | engine | drawing | 7f/6c/0cli | audit.permission_log | covered |
| `engine/automation_v25.py` | engine | render | 10f/0c/0cli | render.job_retry | partial |
| `engine/beat_sync.py` | engine | audio | 49f/0c/0cli | audio.beat_map | covered |
| `engine/blender_bridge.py` | engine | render | 6f/2c/0cli | film.blendermcp | covered |
| `engine/bridges_v28.py` | engine | render | 8f/0c/0cli | blender.bpyscene | partial |
| `engine/camera.py` | engine | camera | 1f/0c/0cli | direct.camera_motion | partial |
| `engine/capability_runtime.py` | engine | thinking | 4f/0c/0cli | audit.evidence_bundle | gap |
| `engine/character.py` | engine | general | 1f/0c/0cli | direct.character_camera | covered |
| `engine/character_build.py` | engine | render | 7f/0c/0cli | direct.character_build | covered |
| `engine/characters_v23.py` | engine | motion | 11f/0c/0cli | motion.walk_cycle | covered |
| `engine/code_analysis_v21.py` | engine | general | 12f/0c/0cli | visual.shot_analysis | partial |
| `engine/colour.py` | engine | look | 11f/0c/0cli | look.colour_scheme | covered |
| `engine/compose_v22.py` | engine | film | 11f/0c/0cli | think.retrieve_rules | partial |
| `engine/cove.py` | engine | drawing | 5f/2c/0cli | film.cue_mark_audit | gap |
| `engine/database_v25.py` | engine | thinking | 12f/0c/0cli | media.basma_stamp | partial |
| `engine/decision_v21.py` | engine | thinking | 12f/0c/0cli | film.dua_intake_gate | gap |
| `engine/delivery.py` | engine | drawing | 4f/0c/0cli | edit.delivery_check | covered |
| `engine/demo_film_audio.py` | demo | audio | 1f/0c/0cli | audio.mix_wav | covered |
| `engine/demo_film_camera.py` | demo | camera | 2f/0c/0cli | direct.camera_motion | partial |
| `engine/demo_film_character.py` | demo | motion | 3f/0c/0cli | direct.character_camera | partial |
| `engine/demo_film_check.py` | demo | text | 653f/0c/0cli | text.lyric_align | covered |
| `engine/demo_film_composite.py` | demo | film | 1f/0c/0cli | audit.tbtrend | gap |
| `engine/demo_film_export.py` | demo | render | 1f/0c/0cli | edit.export_hd | partial |
| `engine/demo_film_gap_treatment.py` | demo | film | 2f/0c/0cli | text.lyric_layout | partial |
| `engine/demo_film_lighting.py` | demo | look | 3f/0c/0cli | film.scriptbreak | gap |
| `engine/demo_film_pipeline.py` | demo | film | 1f/0c/0cli | direct.storyboard_core | gap |
| `engine/demo_film_typography.py` | demo | motion | 2f/0c/0cli | text.live_lyrics | covered |
| `engine/demo_graphics_v27.py` | demo | render | 1f/0c/0cli | render.frame_shards | gap |
| `engine/demo_handwriting.py` | demo | drawing | 1f/0c/0cli | visual.handwriting | partial |
| `engine/demo_mj_prompt.py` | demo | render | 4f/0c/0cli | prompt.mj_prompt | covered |
| `engine/demo_palette_lab.py` | demo | look | 1f/0c/0cli | look.palette_lab | covered |
| `engine/demo_pen_director.py` | demo | film | 1f/0c/0cli | direct.director_rules | partial |
| `engine/demo_pixel_stack.py` | demo | look | 2f/0c/0cli | film.pixstack | gap |
| `engine/demo_promo_writing.py` | demo | render | 4f/0c/0cli | prompt.promo_post | covered |
| `engine/demo_row_extract.py` | demo | drawing | 2f/0c/0cli | film.rowsheet | partial |
| `engine/demo_tagged_gif.py` | demo | render | 1f/0c/0cli | film.taggif | partial |
| `engine/design_v23.py` | engine | text | 11f/0c/0cli | text.lyric_layout | covered |
| `engine/deterministic.py` | engine | drawing | 8f/0c/0cli | audio.loudnorm_job | partial |
| `engine/director.py` | engine | film | 1f/0c/0cli | direct.director_rules | partial |
| `engine/editing_v25.py` | engine | film | 9f/0c/0cli | direct.six_beat | covered |
| `engine/fastify_motion.py` | engine | motion | 15f/1c/0cli | direct.camera_motion | partial |
| `engine/film_atlaspack.py` | engine | text | 20f/0c/0cli | film.atlaspack | covered |
| `engine/film_audio.py` | engine | audio | 45f/0c/0cli | audio.mix_wav | covered |
| `engine/film_barcut.py` | engine | text | 14f/0c/0cli | film.barcut | covered |
| `engine/film_camera.py` | engine | camera | 27f/0c/0cli | direct.camera_moves | covered |
| `engine/film_capsuleclaim.py` | engine | text | 20f/0c/0cli | film.capsuleclaim | covered |
| `engine/film_character.py` | engine | thinking | 60f/0c/0cli | text.live_lyrics | covered |
| `engine/film_check.py` | engine | text | 1354f/2c/0cli | audio.loudnorm_job | covered |
| `engine/film_clayscript.py` | engine | film | 21f/0c/0cli | film.clayscript | covered |
| `engine/film_clayset.py` | engine | text | 17f/0c/0cli | film.clayset | covered |
| `engine/film_clipchat.py` | engine | text | 14f/0c/0cli | film.clipchat | covered |
| `engine/film_clipgrid.py` | engine | text | 13f/0c/0cli | text.lyric_layout | covered |
| `engine/film_comicdrama.py` | engine | text | 19f/0c/0cli | film.comicdrama | covered |
| `engine/film_composite.py` | engine | thinking | 35f/0c/0cli | edit.frame_clock | covered |
| `engine/film_conformrig.py` | engine | text | 16f/0c/0cli | film.conformrig | partial |
| `engine/film_evidence_wall.py` | engine | drawing | 4f/0c/0cli | visual.evidence_wall | covered |
| `engine/film_export.py` | engine | render | 23f/0c/0cli | audio.loudnorm_job | covered |
| `engine/film_flipbook.py` | engine | text | 16f/0c/0cli | film.flipbook | covered |
| `engine/film_frameclock.py` | engine | text | 15f/0c/0cli | film.frameclock | covered |
| `engine/film_gate_common.py` | engine | look | 404f/0c/0cli | film.claudepxl | covered |
| `engine/film_glyphflip.py` | engine | text | 19f/0c/0cli | text.lyric_layout | covered |
| `engine/film_gridpix.py` | engine | text | 20f/0c/0cli | text.lyric_layout | covered |
| `engine/film_gxinspect.py` | engine | text | 18f/0c/0cli | edit.scene_history | covered |
| `engine/film_hubboard.py` | engine | text | 15f/0c/0cli | film.hubboard | covered |
| `engine/film_lanequeue.py` | engine | text | 12f/0c/0cli | film.lanequeue | covered |
| `engine/film_layerrig.py` | engine | text | 15f/0c/0cli | edit.export_check | partial |
| `engine/film_layoutaudit.py` | engine | text | 16f/0c/0cli | text.lyric_layout | covered |
| `engine/film_lighting.py` | engine | look | 14f/0c/0cli | direct.shot_plan | covered |
| `engine/film_meshdirector.py` | engine | film | 23f/0c/0cli | film.meshdirector | covered |
| `engine/film_motionstack.py` | engine | text | 15f/0c/0cli | film.motionstack | partial |
| `engine/film_normlit.py` | engine | text | 17f/0c/0cli | film.normlit | partial |
| `engine/film_noteforge.py` | engine | drawing | 16f/0c/0cli | text.font_rewrite_gate | covered |
| `engine/film_onepage.py` | engine | text | 17f/0c/0cli | text.lyric_layout | covered |
| `engine/film_packcheck.py` | engine | text | 14f/0c/0cli | film.packcheck | covered |
| `engine/film_painting_reveal.py` | engine | drawing | 4f/0c/0cli | visual.painting_reveal | covered |
| `engine/film_partpose.py` | engine | text | 15f/0c/0cli | text.word_alignment | partial |
| `engine/film_patchsmith.py` | engine | text | 14f/0c/0cli | text.word_alignment | partial |
| `engine/film_pipeline.py` | engine | thinking | 384f/0c/0cli | film.truedoc | covered |
| `engine/film_pixforge.py` | engine | render | 16f/0c/0cli | film.pixforge | covered |
| `engine/film_poselib.py` | engine | text | 19f/0c/0cli | film.poselib | covered |
| `engine/film_pov_shot.py` | engine | film | 5f/0c/0cli | direct.pov_shot | covered |
| `engine/film_scenetype.py` | engine | text | 15f/0c/0cli | film.scenetype | covered |
| `engine/film_seamstack.py` | engine | text | 13f/0c/0cli | text.lyric_layout | covered |
| `engine/film_semapix.py` | engine | text | 15f/0c/0cli | text.word_alignment | partial |
| `engine/film_sheetstage.py` | engine | text | 18f/0c/0cli | text.word_alignment | partial |
| `engine/film_shipflow.py` | engine | text | 13f/0c/0cli | edit.export_check | covered |
| `engine/film_shortpack.py` | engine | text | 17f/0c/0cli | film.shortpack | covered |
| `engine/film_shotstack.py` | engine | text | 15f/0c/0cli | film.shotstack | covered |
| `engine/film_silkmesh.py` | engine | text | 16f/0c/0cli | film.silkmesh | covered |
| `engine/film_sketchloop.py` | engine | text | 18f/0c/0cli | text.lyric_layout | covered |
| `engine/film_skillroute.py` | engine | text | 14f/0c/0cli | film.skillroute | covered |
| `engine/film_snapforge.py` | engine | text | 14f/0c/0cli | text.word_alignment | partial |
| `engine/film_sourcecarry.py` | engine | text | 14f/0c/0cli | edit.export_check | partial |
| `engine/film_sourcefreeze.py` | engine | text | 14f/0c/0cli | film.sourcefreeze | covered |
| `engine/film_stagegate.py` | engine | text | 13f/0c/0cli | edit.export_check | partial |
| `engine/film_storyboard.py` | engine | film | 5f/2c/0cli | direct.shot_plan | covered |
| `engine/film_stylecut.py` | engine | text | 14f/0c/0cli | edit.export_check | partial |
| `engine/film_styles.py` | engine | look | 34f/0c/0cli | look.style_crosswalk | covered |
| `engine/film_subloom.py` | engine | text | 15f/0c/0cli | film.subloom | covered |
| `engine/film_tile47.py` | engine | text | 21f/0c/0cli | look.rank_masks | covered |
| `engine/film_tiltstage.py` | engine | text | 14f/0c/0cli | text.word_alignment | partial |
| `engine/film_toonpose.py` | engine | text | 16f/0c/0cli | film.toonpose | covered |
| `engine/film_turnwarp.py` | engine | text | 18f/0c/0cli | film.turnwarp | covered |
| `engine/film_tweenflow.py` | engine | render | 17f/0c/0cli | film.tweenflow | covered |
| `engine/film_twocut.py` | engine | text | 13f/0c/0cli | film.twocut | covered |
| `engine/film_twogate.py` | engine | text | 17f/0c/0cli | edit.export_check | partial |
| `engine/film_typography.py` | engine | text | 65f/0c/0cli | text.live_lyrics | covered |
| `engine/film_weftcut.py` | engine | text | 20f/0c/0cli | film.weftcut | covered |
| `engine/film_wireframe_reveal.py` | engine | drawing | 5f/0c/0cli | visual.wireframe_reveal | covered |
| `engine/film_word_timeline.py` | engine | text | 6f/0c/0cli | edit.word_timeline | covered |
| `engine/film_wordsect.py` | engine | text | 15f/0c/0cli | text.word_alignment | covered |
| `engine/fusion_map_v27.py` | engine | general | 2f/0c/0cli | audio.beat_map | partial |
| `engine/fusion_studio_v20.py` | engine | render | 6f/0c/0cli | direct.shot_plan | partial |
| `engine/geometry_v20.py` | engine | math_physics | 19f/0c/0cli | rig.two_bone | partial |
| `engine/gesture.py` | engine | drawing | 8f/0c/0cli | visual.action_line | covered |
| `engine/governance_v22.py` | engine | math_physics | 12f/0c/0cli | finance.statement_audit_gate | partial |
| `engine/graphics_v27.py` | engine | drawing | 19f/0c/0cli | motion.shape_morph | partial |
| `engine/handwriting_strokes.py` | engine | drawing | 14f/0c/0cli | visual.handwriting | covered |
| `engine/identity.py` | engine | general | 2f/0c/0cli | film.turnwarp | gap |
| `engine/intelligence_director_v29.py` | engine | film | 4f/0c/0cli | direct.directplan | partial |
| `engine/intelligence_fusion_v43.py` | engine | motion | 8f/0c/0cli | direct.reel_assemble | covered |
| `engine/knowledge_router.py` | engine | general | 1f/0c/0cli | think.retrieve_rules | partial |
| `engine/knowledge_v25.py` | engine | thinking | 12f/0c/0cli | think.retrieve_rules | covered |
| `engine/learning_v22.py` | engine | thinking | 13f/0c/0cli | think.request_router_gate | partial |
| `engine/libraries_v24.py` | engine | drawing | 11f/0c/0cli | jp.creativesketch | partial |
| `engine/lip_sync.py` | engine | audio | 8f/0c/0cli | motion.lip_sync | covered |
| `engine/living_pen/__init__.py` | engine | drawing | 1f/0c/0cli | film.font_qa | gap |
| `engine/living_pen/academy.py` | engine | thinking | 1f/0c/0cli | fx.rain_paths | gap |
| `engine/living_pen/academy_coordinator.py` | engine | general | 1f/0c/0cli | film.frameeval | gap |
| `engine/living_pen/animate.py` | engine | motion | 4f/1c/0cli | motion.arap_deform | partial |
| `engine/living_pen/animation_academy.py` | engine | motion | 13f/0c/1cli | film.spookygroup | gap |
| `engine/living_pen/attached_motion.py` | engine | motion | 3f/0c/0cli | direct.camera_motion | gap |
| `engine/living_pen/audio_sync.py` | engine | text | 7f/0c/0cli | text.lyric_align | partial |
| `engine/living_pen/book_algorithms.py` | engine | drawing | 15f/0c/0cli | visual.action_line | covered |
| `engine/living_pen/book_deep.py` | engine | audio | 11f/0c/0cli | motion.lip_sync | covered |
| `engine/living_pen/book_exercises.py` | engine | drawing | 42f/0c/0cli | motion.expression_sheet | covered |
| `engine/living_pen/book_media.py` | engine | drawing | 12f/1c/0cli | edit.timeline | partial |
| `engine/living_pen/book_school.py` | engine | thinking | 5f/0c/0cli | think.book_rules | partial |
| `engine/living_pen/bootstrap.py` | engine | drawing | 5f/0c/1cli | edit.html_report | gap |
| `engine/living_pen/calligraphy.py` | engine | text | 7f/0c/0cli | visual.action_line | partial |
| `engine/living_pen/cartoon_devices.py` | engine | general | 7f/0c/0cli | motion.cartoon_timing | partial |
| `engine/living_pen/cartoon_school.py` | engine | drawing | 13f/0c/1cli | motion.cartoon_timing | partial |
| `engine/living_pen/cast/__init__.py` | engine | general | 3f/0c/0cli | prompt.stages | partial |
| `engine/living_pen/centerline_school.py` | engine | drawing | 1f/0c/0cli | edit.scene_history | gap |
| `engine/living_pen/character_sheet.py` | engine | look | 7f/0c/0cli | direct.character_camera | partial |
| `engine/living_pen/cli.py` | engine | drawing | 2f/0c/12cli | visual.svg_export | partial |
| `engine/living_pen/compiled_curve.py` | engine | drawing | 4f/0c/1cli | render.workforceprobe | partial |
| `engine/living_pen/construction_school.py` | engine | thinking | 2f/0c/0cli | direct.shot_plan | gap |
| `engine/living_pen/continuous_learning.py` | engine | drawing | 12f/0c/0cli | audit.journal_flags | covered |
| `engine/living_pen/creative_audio.py` | engine | audio | 6f/0c/1cli | audio.beat_map | covered |
| `engine/living_pen/creative_blender.py` | engine | render | 3f/0c/1cli | film.blendermcp | partial |
| `engine/living_pen/creative_manim.py` | engine | render | 3f/0c/1cli | film.manimscene | partial |
| `engine/living_pen/creative_pixelfx.py` | engine | drawing | 3f/0c/1cli | render.stroke_png | partial |
| `engine/living_pen/creative_rapier.py` | engine | drawing | 7f/0c/1cli | film.rapier | covered |
| `engine/living_pen/creative_recipes.py` | engine | drawing | 9f/0c/1cli | prompt.template_catalog | partial |
| `engine/living_pen/creative_tools.py` | engine | motion | 1f/0c/1cli | render.frame_shards | covered |
| `engine/living_pen/delta_school.py` | engine | drawing | 2f/0c/0cli | direct.shot_plan | gap |
| `engine/living_pen/description_plan.py` | engine | thinking | 1f/0c/0cli | direct.shot_plan | partial |
| `engine/living_pen/description_training.py` | engine | render | 4f/0c/0cli | direct.studio_review | partial |
| `engine/living_pen/device_preflight.py` | engine | drawing | 3f/0c/1cli | direct.shot_plan | gap |
| `engine/living_pen/disney_acting.py` | engine | motion | 10f/0c/1cli | direct.shot_plan | gap |
| `engine/living_pen/disney_study.py` | engine | thinking | 7f/1c/1cli | film.movelib | partial |
| `engine/living_pen/figure_canon.py` | engine | drawing | 9f/0c/0cli | visual.action_line | covered |
| `engine/living_pen/figure_school.py` | engine | drawing | 2f/0c/0cli | direct.six_beat | gap |
| `engine/living_pen/five_books/__init__.py` | engine | drawing | 0f/0c/0cli | film.font_qa | gap |
| `engine/living_pen/five_books/cartoon_cinematography_school.py` | engine | thinking | 6f/1c/0cli | motion.cartoon_timing | covered |
| `engine/living_pen/five_books/cli_metadata.py` | engine | general | 0f/0c/0cli | think.skillgraph | gap |
| `engine/living_pen/five_books/core_compat.py` | engine | drawing | 9f/1c/0cli | direct.storyboard_core | partial |
| `engine/living_pen/five_books/daily_practice_curriculum.py` | engine | look | 9f/1c/0cli | direct.shot_plan | partial |
| `engine/living_pen/five_books/enhanced_magic_ink.py` | engine | motion | 4f/0c/0cli | edit.scene_history | partial |
| `engine/living_pen/five_books/life_anatomy_school.py` | engine | drawing | 8f/0c/0cli | visual.anatomy | partial |
| `engine/living_pen/five_books/manga_planning_school.py` | engine | drawing | 9f/0c/0cli | visual.perspective | partial |
| `engine/living_pen/five_books/master_pipeline.py` | engine | general | 0f/1c/0cli | film.slatelog | partial |
| `engine/living_pen/five_books/motion_bridge.py` | engine | motion | 3f/0c/0cli | direct.camera_motion | covered |
| `engine/living_pen/five_books/native_bridge.py` | engine | drawing | 2f/0c/0cli | film.flabridge | partial |
| `engine/living_pen/five_books/registry_bridge.py` | engine | thinking | 1f/0c/0cli | think.book_rules | gap |
| `engine/living_pen/five_books/shading_media_school.py` | engine | thinking | 4f/4c/0cli | direct.shot_plan | covered |
| `engine/living_pen/five_books/upgrade_cli.py` | engine | drawing | 3f/0c/6cli | visual.anatomy | gap |
| `engine/living_pen/form_painter.py` | engine | drawing | 11f/1c/0cli | think.skill_mix | gap |
| `engine/living_pen/frame_exchange.py` | engine | drawing | 7f/0c/1cli | render.frame_shards | covered |
| `engine/living_pen/fusion_runtime.py` | engine | film | 4f/0c/1cli | edit.scene_history | partial |
| `engine/living_pen/global_drawing.py` | engine | drawing | 4f/0c/1cli | render.workforceprobe | partial |
| `engine/living_pen/global_media.py` | engine | render | 4f/0c/0cli | render.tiled_upscale | covered |
| `engine/living_pen/go_physics.py` | engine | math_physics | 4f/0c/0cli | physics.collision | partial |
| `engine/living_pen/inverse.py` | engine | drawing | 2f/0c/0cli | visual.painting_reveal | partial |
| `engine/living_pen/japanese_art.py` | engine | thinking | 7f/0c/1cli | render.panorama_stitch | gap |
| `engine/living_pen/japanese_school.py` | engine | drawing | 2f/0c/0cli | jp.rubytext | covered |
| `engine/living_pen/kosif_fusion_bridge.py` | engine | thinking | 8f/0c/1cli | audit.rollforward | partial |
| `engine/living_pen/language_lab.py` | engine | thinking | 6f/0c/1cli | render.language_layers | covered |
| `engine/living_pen/language_workers.py` | engine | drawing | 4f/0c/1cli | render.language_layers | covered |
| `engine/living_pen/learning_library.py` | engine | thinking | 6f/0c/3cli | film.style_library | covered |
| `engine/living_pen/learning_units.py` | engine | drawing | 8f/0c/2cli | audit.riskmodel | partial |
| `engine/living_pen/magic_ink.py` | engine | drawing | 6f/0c/1cli | visual.ink_sim | partial |
| `engine/living_pen/media.py` | engine | drawing | 3f/1c/0cli | visual.procedural_paper_surface | gap |
| `engine/living_pen/motion_measure.py` | engine | camera | 2f/0c/0cli | direct.camera_motion | partial |
| `engine/living_pen/motion_school.py` | engine | motion | 1f/0c/0cli | direct.camera_motion | partial |
| `engine/living_pen/nadesiko_worker.py` | engine | look | 3f/0c/1cli | direct.shot_plan | gap |
| `engine/living_pen/native_wave2.py` | engine | film | 4f/0c/1cli | render.workforceprobe | partial |
| `engine/living_pen/numerics.py` | engine | drawing | 32f/0c/0cli | direct.storyboard_core | gap |
| `engine/living_pen/optics_school.py` | engine | thinking | 5f/0c/0cli | visual.perspective | partial |
| `engine/living_pen/paper.py` | engine | math_physics | 3f/0c/0cli | visual.procedural_paper_surface | covered |
| `engine/living_pen/paper_surface.py` | engine | drawing | 2f/2c/0cli | visual.procedural_paper_surface | covered |
| `engine/living_pen/plan.py` | engine | thinking | 3f/0c/0cli | direct.shot_plan | partial |
| `engine/living_pen/reference_reconstruction_v3.py` | engine | drawing | 8f/0c/0cli | look.colour_scheme | partial |
| `engine/living_pen/reference_school.py` | engine | look | 2f/0c/0cli | look.palette | partial |
| `engine/living_pen/render.py` | engine | render | 4f/0c/0cli | render.png_integrity | partial |
| `engine/living_pen/scene.py` | engine | film | 4f/1c/1cli | edit.scene_history | covered |
| `engine/living_pen/science/__init__.py` | engine | drawing | 2f/0c/0cli | physics.collision | gap |
| `engine/living_pen/science/curves.py` | engine | drawing | 10f/0c/0cli | visual.bezier | partial |
| `engine/living_pen/science/demo_paris_rain.py` | demo | drawing | 3f/1c/0cli | fx.rain_paths | covered |
| `engine/living_pen/science/gait.py` | engine | motion | 3f/1c/0cli | motion.walk_cycle | covered |
| `engine/living_pen/science/ik.py` | engine | general | 4f/0c/0cli | rig.two_bone | covered |
| `engine/living_pen/science/ink_fluid.py` | engine | drawing | 5f/1c/0cli | visual.ink_sim | partial |
| `engine/living_pen/science/integrators.py` | engine | drawing | 9f/0c/0cli | visual.shot_analysis | gap |
| `engine/living_pen/science/optics.py` | engine | look | 10f/0c/0cli | visual.notan | gap |
| `engine/living_pen/science/rain.py` | engine | general | 7f/1c/0cli | fx.rain_paths | covered |
| `engine/living_pen/science/randomness.py` | engine | math_physics | 3f/1c/0cli | visual.procedural_paper_surface | gap |
| `engine/living_pen/science/space3d.py` | engine | drawing | 8f/0c/0cli | look.palette | partial |
| `engine/living_pen/science/verlet_rope.py` | engine | general | 1f/2c/0cli | film.layerrig | gap |
| `engine/living_pen/science_school.py` | engine | drawing | 6f/0c/0cli | rig.two_bone | partial |
| `engine/living_pen/song/__init__.py` | engine | general | 0f/0c/0cli | film.font_qa | gap |
| `engine/living_pen/song/gen.py` | engine | film | 2f/0c/0cli | edit.scene_history | gap |
| `engine/living_pen/song/poll.py` | engine | render | 0f/0c/0cli | rig.contact_qa | gap |
| `engine/living_pen/song/remake.py` | engine | camera | 4f/0c/0cli | render.frame_shards | partial |
| `engine/living_pen/stage_primitives.py` | engine | motion | 3f/0c/0cli | prompt.stages | partial |
| `engine/living_pen/story_commands.py` | engine | film | 3f/0c/0cli | direct.critic | partial |
| `engine/living_pen/story_painter.py` | engine | drawing | 4f/0c/0cli | visual.painting_reveal | partial |
| `engine/living_pen/story_workflow.py` | engine | thinking | 6f/0c/0cli | direct.shot_plan | covered |
| `engine/living_pen/strokes.py` | engine | drawing | 2f/2c/0cli | visual.stroke_reveal | partial |
| `engine/living_pen/student_commands.py` | engine | drawing | 2f/0c/10cli | think.book_rules | gap |
| `engine/living_pen/studio.py` | engine | drawing | 5f/2c/0cli | direct.studio_review | partial |
| `engine/living_pen/tonyu_motion_probe.py` | engine | motion | 2f/0c/0cli | direct.camera_motion | partial |
| `engine/living_pen/tools.py` | engine | math_physics | 0f/1c/0cli | visual.procedural_paper_surface | gap |
| `engine/living_pen/toon_ink.py` | engine | drawing | 7f/0c/0cli | text.font_rewrite_gate | partial |
| `engine/living_pen/trace_school.py` | engine | thinking | 5f/0c/0cli | direct.shot_plan | partial |
| `engine/living_pen/training_school.py` | engine | thinking | 4f/0c/0cli | direct.shot_plan | partial |
| `engine/living_pen/unified_scene.py` | engine | film | 11f/1c/1cli | edit.scene_history | covered |
| `engine/living_pen/vector_preview.py` | engine | drawing | 1f/0c/0cli | film.vecavatar | partial |
| `engine/living_pen/video_repaint.py` | engine | render | 3f/1c/1cli | video.temporal_review | partial |
| `engine/living_pen/workers/dragon_blender.py` | engine | drawing | 12f/0c/0cli | film.meshdirector | gap |
| `engine/living_pen/workers/stroke-frame-blender.py` | engine | drawing | 5f/0c/0cli | visual.stroke_reveal | partial |
| `engine/living_pen/workers/stroke-frame-grease-pencil.py` | engine | drawing | 3f/0c/0cli | render.workforceprobe | partial |
| `engine/living_pen/workforce_asymptote.py` | engine | render | 2f/0c/0cli | render.frame_shards | partial |
| `engine/living_pen/workforce_atrament.py` | engine | drawing | 1f/0c/0cli | render.frame_shards | partial |
| `engine/living_pen/workforce_b5_art.py` | engine | drawing | 7f/0c/0cli | audit.sample | partial |
| `engine/living_pen/workforce_b5_compiler.py` | engine | math_physics | 1f/0c/0cli | render.workforceprobe | gap |
| `engine/living_pen/workforce_b5_geometry.py` | engine | math_physics | 1f/0c/0cli | render.workforceprobe | gap |
| `engine/living_pen/workforce_b5_interpreters.py` | engine | drawing | 3f/0c/0cli | render.workforceprobe | gap |
| `engine/living_pen/workforce_b5_logo.py` | engine | math_physics | 2f/0c/0cli | render.workforceprobe | gap |
| `engine/living_pen/workforce_b5_numeric.py` | engine | math_physics | 3f/0c/0cli | render.workforceprobe | partial |
| `engine/living_pen/workforce_b5_osl.py` | engine | look | 1f/0c/0cli | blender.bpyscene | gap |
| `engine/living_pen/workforce_b5_shader.py` | engine | look | 1f/0c/0cli | render.workforceprobe | partial |
| `engine/living_pen/workforce_batch3.py` | engine | math_physics | 5f/0c/0cli | render.workforceprobe | partial |
| `engine/living_pen/workforce_catalog.py` | engine | general | 2f/0c/1cli | render.workforceprobe | gap |
| `engine/living_pen/workforce_compiler_native.py` | engine | math_physics | 3f/0c/0cli | render.workforceprobe | partial |
| `engine/living_pen/workforce_dec09_nodebox.py` | engine | math_physics | 3f/0c/0cli | render.workforceprobe | covered |
| `engine/living_pen/workforce_dec11_libfive.py` | engine | drawing | 2f/0c/0cli | render.workforceprobe | covered |
| `engine/living_pen/workforce_dec11_physx.py` | engine | math_physics | 2f/0c/0cli | render.workforceprobe | covered |
| `engine/living_pen/workforce_dec4_art.py` | engine | drawing | 2f/0c/0cli | render.stroke_png | partial |
| `engine/living_pen/workforce_dec4_batch6.py` | engine | drawing | 8f/0c/0cli | edit.scene_history | partial |
| `engine/living_pen/workforce_dec4_batch7.py` | engine | math_physics | 1f/0c/0cli | render.workforceprobe | gap |
| `engine/living_pen/workforce_dec4_lang.py` | engine | math_physics | 3f/0c/0cli | render.workforceprobe | partial |
| `engine/living_pen/workforce_dec4_regional.py` | engine | math_physics | 2f/0c/0cli | render.workforceprobe | partial |
| `engine/living_pen/workforce_dec4_vector.py` | engine | math_physics | 3f/0c/0cli | render.workforceprobe | gap |
| `engine/living_pen/workforce_dec8_cindy.py` | engine | math_physics | 2f/0c/0cli | render.workforceprobe | covered |
| `engine/living_pen/workforce_dec8_dxopal.py` | engine | drawing | 2f/0c/0cli | render.workforceprobe | covered |
| `engine/living_pen/workforce_dec8_pencil.py` | engine | math_physics | 2f/0c/0cli | render.workforceprobe | covered |
| `engine/living_pen/workforce_director.py` | engine | film | 4f/0c/1cli | render.workforceprobe | covered |
| `engine/living_pen/workforce_extras.py` | engine | drawing | 13f/0c/0cli | render.workforceprobe | partial |
| `engine/living_pen/workforce_numeric_cli.py` | engine | math_physics | 1f/0c/0cli | render.workforceprobe | gap |
| `engine/living_pen/workforce_numeric_native.py` | engine | math_physics | 1f/0c/0cli | render.workforceprobe | partial |
| `engine/living_pen/workforce_proof.py` | engine | render | 14f/0c/1cli | direct.shot_plan | partial |
| `engine/living_pen/workforce_shader_native.py` | engine | look | 2f/0c/0cli | render.workforceprobe | partial |
| `engine/living_pen/workforce_three_native.py` | engine | math_physics | 6f/0c/0cli | render.workforceprobe | covered |
| `engine/living_pen/workforce_typeset.py` | engine | drawing | 6f/0c/0cli | render.frame_shards | partial |
| `engine/living_pen/workforce_visual_web.py` | engine | drawing | 2f/0c/0cli | render.frame_shards | partial |
| `engine/living_pen/workforce_wake_cgal.py` | engine | drawing | 2f/0c/0cli | render.workforceprobe | partial |
| `engine/living_pen/workforce_wake_mypaint.py` | engine | drawing | 1f/0c/0cli | render.frame_shards | partial |
| `engine/manim_style.py` | engine | motion | 7f/7c/0cli | edit.scene_history | partial |
| `engine/media_analysis_v25.py` | engine | motion | 9f/0c/0cli | visual.video_analysis | partial |
| `engine/mitch_leeuwe_engine_demo.py` | demo | render | 2f/0c/0cli | audio.wave_align | gap |
| `engine/mj_prompt.py` | engine | drawing | 4f/0c/0cli | prompt.mj_prompt | covered |
| `engine/modeling3d_v23.py` | engine | motion | 11f/0c/0cli | film.meshdirector | gap |
| `engine/moon_themes.py` | engine | business | 6f/2c/0cli | film.showreel | partial |
| `engine/motion_tracks.py` | engine | motion | 52f/0c/0cli | motion.procedural | covered |
| `engine/motion_v27.py` | engine | motion | 10f/0c/0cli | direct.camera_motion | covered |
| `engine/net_v28.py` | engine | thinking | 9f/0c/0cli | direct.shot_plan | partial |
| `engine/omni_council.py` | engine | thinking | 7f/1c/0cli | look.palette_gate | partial |
| `engine/one_motion.py` | engine | film | 6f/0c/0cli | direct.shot_plan | covered |
| `engine/painting.py` | engine | look | 8f/0c/0cli | visual.value_sphere | covered |
| `engine/palette_lab.py` | engine | look | 9f/0c/0cli | look.palette | covered |
| `engine/pen_director.py` | engine | drawing | 65f/0c/0cli | prompt.mj_prompt | covered |
| `engine/perspective.py` | engine | drawing | 12f/0c/0cli | visual.perspective | covered |
| `engine/physics_v20.py` | engine | motion | 11f/0c/0cli | physics.collision | partial |
| `engine/pipeline_v15.py` | engine | render | 3f/0c/0cli | direct.project_truth | partial |
| `engine/pixel_fx.py` | engine | thinking | 36f/0c/0cli | render.texture_atlas | covered |
| `engine/plan_common.py` | engine | thinking | 0f/0c/0cli | direct.shot_plan | partial |
| `engine/playbooks_v28.py` | engine | thinking | 6f/0c/0cli | film.skillroute | partial |
| `engine/portrait_full_pipeline.py` | engine | drawing | 2f/0c/0cli | film.barcut | gap |
| `engine/production.py` | engine | camera | 1f/0c/0cli | audio.waveform | covered |
| `engine/promo_writing.py` | engine | drawing | 4f/0c/0cli | prompt.promo_post | covered |
| `engine/prompts_v28.py` | engine | audio | 8f/0c/0cli | prompt.stages | covered |
| `engine/qa_trace.py` | engine | general | 2f/0c/0cli | audit.provenance | gap |
| `engine/rapier_physics.py` | engine | math_physics | 2f/4c/0cli | physics.collision | partial |
| `engine/reel_craft_v56.py` | engine | film | 8f/0c/0cli | direct.reel_assemble | covered |
| `engine/reel_motion_v43.py` | engine | drawing | 4f/0c/0cli | direct.reel_assemble | partial |
| `engine/reel_tools.py` | engine | drawing | 4f/0c/0cli | look.color_transfer | covered |
| `engine/release_v26.py` | engine | film | 11f/0c/0cli | finance.statement_audit_gate | gap |
| `engine/render.py` | engine | render | 2f/0c/0cli | render.film_render | partial |
| `engine/render_lab.py` | engine | render | 9f/0c/0cli | render.frame_shards | covered |
| `engine/rig.py` | engine | motion | 2f/0c/0cli | rig.two_bone | covered |
| `engine/risk_gate.py` | engine | drawing | 4f/2c/0cli | think.request_router_gate | covered |
| `engine/roadmap_1400.py` | engine | general | 7f/0c/0cli | motion.track | gap |
| `engine/rose.py` | engine | look | 3f/0c/50cli | direct.shot_plan | covered |
| `engine/rose_agent.py` | engine | render | 6f/0c/2cli | direct.directplan | covered |
| `engine/rose_direct_v71.py` | engine | drawing | 1f/0c/1cli | direct.directplan | covered |
| `engine/rose_ext.py` | engine | general | 2f/0c/0cli | think.request_router_gate | partial |
| `engine/rose_fast_cli.py` | engine | general | 1f/0c/0cli | think.request_router_gate | partial |
| `engine/rose_io.py` | engine | text | 15f/1c/0cli | think.request_router_gate | partial |
| `engine/rose_pen_math_v75.py` | engine | drawing | 2f/0c/1cli | film.mathtrack | partial |
| `engine/rose_pen_science_v77.py` | engine | drawing | 2f/0c/1cli | think.request_router_gate | partial |
| `engine/rose_quality.py` | engine | render | 3f/1c/0cli | think.request_router_gate | covered |
| `engine/rose_run.py` | engine | drawing | 18f/1c/1cli | think.request_router_gate | partial |
| `engine/scene_edit_v16.py` | engine | film | 4f/0c/0cli | edit.edl | partial |
| `engine/science_v20.py` | engine | general | 12f/1c/0cli | edit.html_report | gap |
| `engine/security_v24.py` | engine | thinking | 16f/0c/0cli | edit.film_publish_gate | partial |
| `engine/see_review.py` | engine | thinking | 1f/5c/0cli | visual.evidence_wall | partial |
| `engine/shot_quality_v19.py` | engine | camera | 1f/0c/0cli | direct.shot_plan | partial |
| `engine/shotcraft.py` | engine | camera | 12f/0c/0cli | direct.shot_plan | covered |
| `engine/speech.py` | engine | text | 3f/0c/0cli | edit.timeline | gap |
| `engine/squash_stretch.py` | engine | motion | 7f/0c/0cli | motion.area_preserving_squash | covered |
| `engine/storyboard.py` | engine | film | 2f/0c/0cli | film.gitboard | partial |
| `engine/storyboard_pipeline_v30.py` | engine | film | 2f/0c/0cli | direct.storyboard_core | partial |
| `engine/studio_pixel.py` | engine | look | 6f/1c/0cli | film.claudepxl | covered |
| `engine/studio_v27.py` | engine | look | 13f/0c/0cli | edit.timeline | covered |
| `engine/style_atlas_index.py` | engine | look | 8f/0c/0cli | think.fts_index | partial |
| `engine/styles.py` | engine | look | 4f/0c/0cli | direct.directplan | gap |
| `engine/styles_v23.py` | engine | look | 11f/0c/0cli | look.style_crosswalk | covered |
| `engine/super_mind_v43.py` | engine | business | 4f/0c/0cli | think.compare_options | partial |
| `engine/superskills_forge.py` | engine | thinking | 8f/0c/0cli | direct.shot_plan | covered |
| `engine/test_animation_academy.py` | test | motion | 0f/1c/0cli | direct.camera_motion | not_applicable |
| `engine/test_beat_sync_v2.py` | test | text | 61f/0c/0cli | audio.beat_map | not_applicable |
| `engine/test_blender_bridge.py` | test | render | 10f/0c/0cli | film.blender_connect | not_applicable |
| `engine/test_cartoon_school.py` | test | general | 0f/1c/0cli | motion.cartoon_timing | not_applicable |
| `engine/test_colour_v2.py` | test | look | 3f/0c/0cli | look.colour_scheme | not_applicable |
| `engine/test_creative_rapier.py` | test | motion | 1f/1c/0cli | film.rapier | not_applicable |
| `engine/test_deterministic_v2.py` | test | thinking | 3f/0c/0cli | direct.shot_plan | not_applicable |
| `engine/test_disney_acting.py` | test | general | 0f/1c/0cli | — | not_applicable |
| `engine/test_disney_study.py` | test | general | 0f/1c/0cli | film.movelib | not_applicable |
| `engine/test_film_atlaspack.py` | test | film | 0f/1c/0cli | film.atlaspack | not_applicable |
| `engine/test_film_audio.py` | test | audio | 10f/0c/0cli | audio.mix_wav | not_applicable |
| `engine/test_film_audio_v2.py` | test | audio | 52f/0c/0cli | audio.loudnorm_job | not_applicable |
| `engine/test_film_camera.py` | test | camera | 12f/0c/0cli | direct.camera_moves | not_applicable |
| `engine/test_film_camera_v2.py` | test | camera | 38f/0c/0cli | direct.camera_moves | not_applicable |
| `engine/test_film_capsuleclaim.py` | test | film | 0f/1c/0cli | film.capsuleclaim | not_applicable |
| `engine/test_film_character.py` | test | motion | 21f/0c/0cli | rig.solve_sequence | not_applicable |
| `engine/test_film_character_v2.py` | test | thinking | 70f/0c/0cli | direct.shot_plan | not_applicable |
| `engine/test_film_check.py` | test | film | 12f/0c/0cli | edit.delivery_check | not_applicable |
| `engine/test_film_check_v2.py` | test | text | 3277f/0c/0cli | film.codeframe | not_applicable |
| `engine/test_film_clayscript.py` | test | film | 0f/1c/0cli | film.clayscript | not_applicable |
| `engine/test_film_clayset.py` | test | film | 0f/1c/0cli | film.clayset | not_applicable |
| `engine/test_film_comicdrama.py` | test | film | 0f/1c/0cli | film.comicdrama | not_applicable |
| `engine/test_film_composite.py` | test | film | 11f/0c/0cli | film.beatgrid | not_applicable |
| `engine/test_film_composite_v2.py` | test | thinking | 45f/0c/0cli | direct.shot_plan | not_applicable |
| `engine/test_film_export.py` | test | render | 8f/0c/0cli | render.film_render | not_applicable |
| `engine/test_film_export_v2.py` | test | render | 52f/0c/0cli | audio.loudnorm_job | not_applicable |
| `engine/test_film_exports.py` | test | film | 2f/0c/0cli | edit.export_hd | not_applicable |
| `engine/test_film_frameclock.py` | test | film | 0f/1c/0cli | film.frameclock | not_applicable |
| `engine/test_film_gate_common.py` | test | render | 58f/0c/0cli | look.palette_gate | not_applicable |
| `engine/test_film_glyphflip.py` | test | film | 0f/1c/0cli | film.glyphflip | not_applicable |
| `engine/test_film_gridpix.py` | test | film | 0f/1c/0cli | film.gridpix | not_applicable |
| `engine/test_film_hubboard.py` | test | film | 0f/1c/0cli | film.hubboard | not_applicable |
| `engine/test_film_layoutaudit.py` | test | film | 0f/1c/0cli | film.layoutaudit | not_applicable |
| `engine/test_film_lighting.py` | test | look | 11f/0c/0cli | look.grade | not_applicable |
| `engine/test_film_lighting_v2.py` | test | look | 20f/0c/0cli | look.grade | not_applicable |
| `engine/test_film_meshdirector.py` | test | film | 0f/1c/0cli | film.meshdirector | not_applicable |
| `engine/test_film_normlit.py` | test | film | 0f/1c/0cli | film.normlit | not_applicable |
| `engine/test_film_noteforge.py` | test | film | 0f/1c/0cli | film.noteforge | not_applicable |
| `engine/test_film_onepage.py` | test | film | 0f/1c/0cli | film.onepage | not_applicable |
| `engine/test_film_packcheck.py` | test | film | 0f/1c/0cli | film.packcheck | not_applicable |
| `engine/test_film_partpose.py` | test | film | 0f/1c/0cli | film.partpose | not_applicable |
| `engine/test_film_patchsmith.py` | test | film | 0f/1c/0cli | film.patchsmith | not_applicable |
| `engine/test_film_pipeline.py` | test | film | 8f/0c/0cli | direct.shot_plan | not_applicable |
| `engine/test_film_pipeline_v2.py` | test | thinking | 520f/0c/0cli | film.showreel | not_applicable |
| `engine/test_film_pixforge.py` | test | film | 0f/1c/0cli | film.pixforge | not_applicable |
| `engine/test_film_poselib.py` | test | film | 0f/1c/0cli | film.poselib | not_applicable |
| `engine/test_film_scenetype.py` | test | film | 0f/1c/0cli | film.scenetype | not_applicable |
| `engine/test_film_semapix.py` | test | film | 0f/1c/0cli | film.semapix | not_applicable |
| `engine/test_film_sheetstage.py` | test | film | 0f/1c/0cli | film.sheetstage | not_applicable |
| `engine/test_film_sketchloop.py` | test | film | 0f/1c/0cli | film.sketchloop | not_applicable |
| `engine/test_film_snapforge.py` | test | film | 0f/1c/0cli | film.snapforge | not_applicable |
| `engine/test_film_sourcefreeze.py` | test | film | 0f/1c/0cli | film.sourcefreeze | not_applicable |
| `engine/test_film_styles_v2.py` | test | look | 43f/0c/0cli | look.style_crosswalk | not_applicable |
| `engine/test_film_tile47.py` | test | film | 0f/1c/0cli | film.tile47 | not_applicable |
| `engine/test_film_tiltstage.py` | test | film | 0f/1c/0cli | film.tiltstage | not_applicable |
| `engine/test_film_turnwarp.py` | test | film | 0f/1c/0cli | film.turnwarp | not_applicable |
| `engine/test_film_tweenflow.py` | test | film | 0f/1c/0cli | film.tweenflow | not_applicable |
| `engine/test_film_typography.py` | test | text | 129f/0c/0cli | text.live_lyrics | not_applicable |
| `engine/test_film_weftcut.py` | test | film | 0f/1c/0cli | film.weftcut | not_applicable |
| `engine/test_film_wordsect.py` | test | film | 0f/1c/0cli | film.wordsect | not_applicable |
| `engine/test_five_books_integration.py` | test | drawing | 0f/1c/0cli | direct.camera_motion | not_applicable |
| `engine/test_five_books_registry.py` | test | general | 0f/1c/0cli | text.font_pack_registry | not_applicable |
| `engine/test_five_books_upgrade.py` | test | drawing | 0f/6c/0cli | look.palette_gate | not_applicable |
| `engine/test_five_books_v76_integration.py` | test | general | 0f/1c/0cli | — | not_applicable |
| `engine/test_five_books_v76_source.py` | test | drawing | 0f/6c/0cli | look.palette_gate | not_applicable |
| `engine/test_graphics_v27.py` | test | render | 31f/0c/0cli | motion.shape_morph | not_applicable |
| `engine/test_handwriting_strokes.py` | test | text | 18f/0c/0cli | text.arabic_copy | not_applicable |
| `engine/test_japanese_art.py` | test | general | 0f/1c/0cli | jp.rubytext | not_applicable |
| `engine/test_kosif_fusion_bridge.py` | test | general | 0f/1c/0cli | audit.msgqueue | not_applicable |
| `engine/test_language_lab.py` | test | general | 0f/1c/0cli | look.palette_lab | not_applicable |
| `engine/test_lip_sync_v2.py` | test | thinking | 5f/0c/0cli | motion.lip_sync | not_applicable |
| `engine/test_living_pen_b5_logo.py` | test | drawing | 0f/1c/0cli | render.workforceprobe | not_applicable |
| `engine/test_living_pen_b5_numeric.py` | test | drawing | 0f/1c/0cli | visual.exact_redraw | not_applicable |
| `engine/test_living_pen_b5_osl.py` | test | drawing | 0f/1c/0cli | film.flabridge | not_applicable |
| `engine/test_living_pen_b5_shader.py` | test | drawing | 0f/1c/0cli | render.workforceprobe | not_applicable |
| `engine/test_living_pen_compiler_native.py` | test | drawing | 0f/1c/0cli | render.workforceprobe | not_applicable |
| `engine/test_living_pen_creative_audio.py` | test | film | 2f/1c/0cli | audio.beat_map | not_applicable |
| `engine/test_living_pen_creative_blender.py` | test | render | 0f/1c/0cli | jp.creativesketch | not_applicable |
| `engine/test_living_pen_creative_manim.py` | test | render | 0f/1c/0cli | film.manimscene | not_applicable |
| `engine/test_living_pen_creative_pixelfx.py` | test | drawing | 1f/1c/0cli | edit.scene_history | not_applicable |
| `engine/test_living_pen_creative_recipes.py` | test | drawing | 1f/1c/0cli | jp.creativesketch | not_applicable |
| `engine/test_living_pen_exchange.py` | test | drawing | 0f/1c/0cli | — | not_applicable |
| `engine/test_living_pen_integration.py` | test | drawing | 0f/6c/0cli | edit.ship_gate | not_applicable |
| `engine/test_living_pen_materials.py` | test | drawing | 0f/1c/0cli | visual.painting_reveal | not_applicable |
| `engine/test_living_pen_media.py` | test | drawing | 0f/6c/0cli | direct.shot_plan | not_applicable |
| `engine/test_living_pen_scene.py` | test | film | 0f/1c/0cli | edit.scene_history | not_applicable |
| `engine/test_living_pen_shader_native.py` | test | look | 0f/1c/0cli | render.workforceprobe | not_applicable |
| `engine/test_living_pen_song.py` | test | text | 0f/6c/0cli | motion.cartoon_timing | not_applicable |
| `engine/test_living_pen_studio.py` | test | drawing | 0f/1c/0cli | direct.studio_review | not_applicable |
| `engine/test_living_pen_v74.py` | test | drawing | 0f/1c/0cli | — | not_applicable |
| `engine/test_living_pen_workforce_b5_art.py` | test | drawing | 0f/1c/0cli | visual.svg | not_applicable |
| `engine/test_living_pen_workforce_b5_compiler.py` | test | drawing | 0f/1c/0cli | render.workforceprobe | not_applicable |
| `engine/test_living_pen_workforce_b5_geometry.py` | test | math_physics | 0f/1c/0cli | render.workforceprobe | not_applicable |
| `engine/test_living_pen_workforce_b5_interpreters.py` | test | drawing | 0f/1c/0cli | render.workforceprobe | not_applicable |
| `engine/test_living_pen_workforce_batch6.py` | test | drawing | 1f/1c/0cli | render.workforceprobe | not_applicable |
| `engine/test_living_pen_workforce_batch7.py` | test | drawing | 1f/1c/0cli | render.workforceprobe | not_applicable |
| `engine/test_living_pen_workforce_dec4_art.py` | test | drawing | 0f/2c/0cli | render.workforceprobe | not_applicable |
| `engine/test_living_pen_workforce_dec4_lang.py` | test | drawing | 0f/2c/0cli | render.workforceprobe | not_applicable |
| `engine/test_living_pen_workforce_dec4_regional.py` | test | drawing | 0f/1c/0cli | render.workforceprobe | not_applicable |
| `engine/test_living_pen_workforce_dec4_vector.py` | test | drawing | 0f/1c/0cli | render.workforceprobe | not_applicable |
| `engine/test_living_pen_workforce_extras.py` | test | drawing | 0f/1c/0cli | render.workforceprobe | not_applicable |
| `engine/test_living_pen_workforce_numeric_cli.py` | test | drawing | 0f/1c/0cli | render.workforceprobe | not_applicable |
| `engine/test_living_pen_workforce_numeric_native.py` | test | drawing | 0f/1c/0cli | render.workforceprobe | not_applicable |
| `engine/test_living_pen_workforce_proof.py` | test | drawing | 0f/1c/0cli | render.workforceprobe | not_applicable |
| `engine/test_living_pen_workforce_three.py` | test | drawing | 0f/1c/0cli | render.workforceprobe | not_applicable |
| `engine/test_living_pen_workforce_typeset.py` | test | drawing | 0f/1c/0cli | render.workforceprobe | not_applicable |
| `engine/test_living_pen_workforce_visual_web.py` | test | drawing | 0f/1c/0cli | visual.svg | not_applicable |
| `engine/test_living_pen_workforce_wake_cgal.py` | test | drawing | 0f/1c/0cli | render.workforceprobe | not_applicable |
| `engine/test_living_pen_workforce_wake_mypaint.py` | test | drawing | 0f/1c/0cli | visual.whiteboard_paint | not_applicable |
| `engine/test_magic_ink.py` | test | drawing | 0f/1c/0cli | visual.ink_sim | not_applicable |
| `engine/test_mitch_leeuwe.py` | test | motion | 0f/6c/0cli | direct.character_build | not_applicable |
| `engine/test_mj_prompt.py` | test | text | 33f/0c/0cli | prompt.template_catalog | not_applicable |
| `engine/test_motion_tracks_v2.py` | test | motion | 84f/0c/0cli | film.toontime | not_applicable |
| `engine/test_native_wave2.py` | test | general | 0f/1c/0cli | render.workforceprobe | not_applicable |
| `engine/test_painting_v2.py` | test | thinking | 3f/0c/0cli | visual.painting_reveal | not_applicable |
| `engine/test_palette_lab.py` | test | look | 0f/7c/0cli | look.palette_lab | not_applicable |
| `engine/test_pen_academy_coordinator.py` | test | drawing | 0f/1c/0cli | — | not_applicable |
| `engine/test_pen_academy_eye.py` | test | drawing | 0f/1c/0cli | film.cinedeck | not_applicable |
| `engine/test_pen_attached_motion.py` | test | motion | 0f/1c/0cli | direct.camera_motion | not_applicable |
| `engine/test_pen_book_school.py` | test | thinking | 0f/12c/0cli | think.book_rules | not_applicable |
| `engine/test_pen_bootstrap.py` | test | drawing | 0f/1c/1cli | film.rigbridge | not_applicable |
| `engine/test_pen_centerline_vector.py` | test | drawing | 0f/1c/0cli | film.vecavatar | not_applicable |
| `engine/test_pen_compiled_curve.py` | test | drawing | 0f/1c/0cli | — | not_applicable |
| `engine/test_pen_continuous_learning.py` | test | drawing | 0f/3c/0cli | audit.journal_flags | not_applicable |
| `engine/test_pen_delta_school.py` | test | drawing | 0f/1c/0cli | — | not_applicable |
| `engine/test_pen_description_plan.py` | test | thinking | 0f/1c/0cli | direct.shot_plan | not_applicable |
| `engine/test_pen_description_training.py` | test | drawing | 0f/1c/0cli | — | not_applicable |
| `engine/test_pen_device_preflight.py` | test | drawing | 0f/1c/0cli | film.liveface | not_applicable |
| `engine/test_pen_director.py` | test | film | 68f/0c/0cli | prompt.mj_prompt | not_applicable |
| `engine/test_pen_director_v2.py` | test | film | 19f/0c/0cli | direct.director_rules | not_applicable |
| `engine/test_pen_figure_school.py` | test | drawing | 0f/1c/0cli | film.glyphflip | not_applicable |
| `engine/test_pen_fusion_runtime.py` | test | drawing | 0f/1c/0cli | — | not_applicable |
| `engine/test_pen_global_drawing.py` | test | drawing | 0f/1c/0cli | fx.rain_paths | not_applicable |
| `engine/test_pen_global_media.py` | test | drawing | 0f/1c/0cli | edit.timeline | not_applicable |
| `engine/test_pen_go_physics.py` | test | math_physics | 0f/1c/0cli | physics.collision | not_applicable |
| `engine/test_pen_japanese_school.py` | test | drawing | 0f/1c/0cli | jp.rubytext | not_applicable |
| `engine/test_pen_language_workers.py` | test | drawing | 0f/1c/0cli | render.language_layers | not_applicable |
| `engine/test_pen_learning_library.py` | test | drawing | 0f/1c/0cli | film.style_library | not_applicable |
| `engine/test_pen_learning_units.py` | test | drawing | 0f/1c/0cli | film.stepbill | not_applicable |
| `engine/test_pen_motion_school.py` | test | motion | 0f/1c/0cli | direct.camera_motion | not_applicable |
| `engine/test_pen_nadesiko_worker.py` | test | drawing | 0f/1c/0cli | film.narrsync | not_applicable |
| `engine/test_pen_numerics_v75.py` | test | drawing | 0f/1c/0cli | — | not_applicable |
| `engine/test_pen_optics_school.py` | test | drawing | 0f/1c/0cli | — | not_applicable |
| `engine/test_pen_reference_school.py` | test | drawing | 0f/1c/0cli | visual.exact_redraw | not_applicable |
| `engine/test_pen_registry_integration.py` | test | drawing | 0f/1c/0cli | text.font_pack_registry | not_applicable |
| `engine/test_pen_schools.py` | test | drawing | 0f/1c/0cli | — | not_applicable |
| `engine/test_pen_science_school.py` | test | drawing | 0f/1c/0cli | — | not_applicable |
| `engine/test_pen_science_v77.py` | test | drawing | 0f/11c/0cli | fx.rain_paths | not_applicable |
| `engine/test_pen_stage_primitives.py` | test | drawing | 0f/1c/0cli | film.stepbill | not_applicable |
| `engine/test_pen_tonyu_probe.py` | test | drawing | 0f/1c/0cli | direct.camera_motion | not_applicable |
| `engine/test_pen_toon_integration.py` | test | drawing | 0f/1c/0cli | — | not_applicable |
| `engine/test_pen_training_school.py` | test | drawing | 0f/1c/0cli | — | not_applicable |
| `engine/test_pen_workforce_director.py` | test | drawing | 1f/1c/0cli | render.workforceprobe | not_applicable |
| `engine/test_perspective_v2.py` | test | drawing | 3f/0c/0cli | visual.perspective | not_applicable |
| `engine/test_pixel_fx_v2.py` | test | render | 43f/0c/0cli | render.texture_atlas | not_applicable |
| `engine/test_plan_common.py` | test | thinking | 47f/0c/0cli | audit.evidence_bundle | not_applicable |
| `engine/test_portrait_full_pipeline.py` | test | general | 0f/1c/0cli | film.barcut | not_applicable |
| `engine/test_promo_writing.py` | test | thinking | 33f/0c/0cli | edit.two_gate_approval | not_applicable |
| `engine/test_reference_reconstruction_v3.py` | test | general | 0f/1c/0cli | visual.exact_redraw | not_applicable |
| `engine/test_story_commands.py` | test | film | 0f/1c/0cli | direct.critic | not_applicable |
| `engine/test_story_painter.py` | test | film | 0f/1c/0cli | direct.critic | not_applicable |
| `engine/test_story_workflow.py` | test | film | 0f/1c/0cli | direct.critic | not_applicable |
| `engine/test_toon_timeline.py` | test | motion | 0f/3c/0cli | edit.timeline | not_applicable |
| `engine/test_unified_scene.py` | test | film | 1f/1c/0cli | edit.scene_history | not_applicable |
| `engine/test_video_repaint.py` | test | render | 0f/1c/0cli | video.temporal_review | not_applicable |
| `engine/test_what_if_v2.py` | test | thinking | 25f/0c/0cli | direct.word_shots | not_applicable |
| `engine/test_whiteboard_doodle.py` | test | drawing | 30f/0c/0cli | visual.whiteboard_doodle | not_applicable |
| `engine/think_framework.py` | engine | thinking | 12f/4c/0cli | think.retrieve_rules | partial |
| `engine/thinking_v21.py` | engine | thinking | 13f/0c/0cli | think.request_router_gate | partial |
| `engine/tool_motion_styles.py` | engine | motion | 13f/0c/0cli | look.style_kit_review | covered |
| `engine/toolbox.py` | engine | drawing | 3f/0c/0cli | film.beatgrid | gap |
| `engine/toon_timeline.py` | engine | motion | 2f/5c/0cli | edit.timeline | covered |
| `engine/typemotion_v27.py` | engine | text | 14f/0c/0cli | text.kinetic_words | covered |
| `engine/verify_media.py` | engine | render | 1f/0c/0cli | edit.timeline | gap |
| `engine/vfx_v24.py` | engine | look | 11f/0c/0cli | fx.rain_paths | gap |
| `engine/visemes.py` | engine | text | 5f/0c/0cli | text.kinetic_words | covered |
| `engine/web_offline_v23.py` | engine | text | 11f/0c/0cli | think.external_skill_intake | partial |
| `engine/whatsapp_queue.py` | engine | general | 0f/3c/0cli | audio.loudnorm_job | covered |
| `engine/whiteboard_doodle.py` | engine | drawing | 16f/0c/0cli | visual.whiteboard_doodle | covered |
