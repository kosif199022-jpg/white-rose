> **تصحيح نقطة التثبيت (2026-12-10 08:07):** نطاق المالك «الـ1,638 كوميت كلهم» نُفذ حتى HEAD **2817cf1** (1,643 كوميت) لأن 0d3041d (1,638) كان مرحليًا أثناء رفع shape morph؛ بوابة morph منقولة (`motion.shape_morph` في `gates_morph.py`). ما بعد 2817cf1 دفعة تالية. القدرات بعد النقل: **142** (91 + 51 جديدة، وتحديث director 114 + promo 26-31).

# تقرير فجوات نقل القلم الحي إلى الوردة البيضاء — 2026-12-10

جرد فقط، لا تنفيذ ولا تعديل كود. نقطة تثبيت القلم: **HEAD 3a9a48c (1,635 كوميت)**؛ النقل السابق ثبّت **c25b0f1** (1,206 كوميت).
أساس هذا التقرير: `docs/LIVING-PEN-FULL-MERGE-INVENTORY.md` و`docs/LIVING-PEN-MERGE-REPORT-2026-12-09.md` محدَّثين بالجديد، مع تحقق فعلي من وحدات `white_rose/` على القرص (91 قدرة مسجلة في `core.HANDLERS` عند الجرد؛ وحدات شرائح A–G بدأت تظهر أثناء الجرد: `gates_media.py`، `gates_motion.py`، `drawing_craft.py` — تُحسب «جارية» لا «موجودة» حتى التسجيل والاختبار).

## ملخص التصنيف (137 وحدة محرك غير test_/demo_)

| التصنيف | العدد |
|---|---|
| موجودة في الوردة (نواة القدرة منقولة ومسجلة) | 34 |
| ناقصة وتُنقل الآن (الشرائح A–G الجارية) | 48 |
| غير قابلة للنقل/مؤجلة بسبب موثق | 55 |
| **المجموع** | **137** |

الزيادة عن جرد c25b0f1 (131 وحدة): **+6 وحدات** `film_evidence_wall`، `film_painting_reveal`، `film_pov_shot`، `film_storyboard`، `film_wireframe_reveal`، `film_word_timeline` — كلها استخراجات إعادة هيكلة من `film_pipeline.py` (2026-12-09/10، يعيد تصديرها) لا قدرات جديدة من العدم؛ ولهذا نقصت دوال `film_pipeline` العامة 67 دالة رغم إضافة 4 قدرات جديدة (§3).

### الشرائح الجارية A–G

| الشريحة | النطاق | وحدات مصدر مصنفة تحتها |
|---|---|---|
| A | gates_delivery | delivery, verify_media, rose_quality, reel_craft_v56, shot_quality_v19, scene_edit_v16 + بوابات التسليم من film_check |
| B | gates_motion | motion_tracks (motion_principles), lip_sync, visemes, tool_motion_styles, shotcraft, toon_timeline, reel_motion_v43, one_motion |
| C | gates_media | audio_descriptors, audio_scene_v17, film_audio (picture_sound_delay), media_analysis_v25 + بوابات الوسائط من film_check |
| D | gates_story | film_pipeline الجديد, storyboard, storyboard_pipeline_v30, intelligence_director_v29, cove, see_review, omni_council, super_mind_v43 + بوابات القصة من film_check |
| E | drawing_craft | anatomy, perspective, painting, colour, palette_lab, character_build, studio_pixel, handwriting_strokes, graphics_v27, manim_style, moon_themes |
| F | director Disney + promo 26–31 | pen_director (PRINCIPLE-01..12)، promo_writing (قواعد 26–31) |
| G | film_scenes | الوحدات الست film_* المستخرجة + director.py + camera.py |

ملاحظة تحقق (F): `white_rose/promo_mj.py` يذكر أصلًا في ترويسته «القواعد 26–31 من المسح الموسّع» وبوابات dm/identity موجودة في كوده؛ فشريحة F للبرومو استكمال/تحقق وتغطية اختبار لا نقل من الصفر. أما Disney ففجوة حقيقية: `white_rose/director.py` ما زال 102 قاعدة، والقلم 114 بعد PRINCIPLE-01..12 (مبادئ ديزني الاثنا عشر، نموذج MIT مدروس 2026-12-09، وصورتها التنفيذية `motion_principles_*` في motion_tracks — شريحة B).

## الجرد الكامل (137)

| الوحدة | سطور (مرآة محلية) | التصنيف | التغطية/الشريحة/السبب |
|---|---|---|---|
| accounting_v21.py | 1253 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| agents_v22.py | 1407 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| alloy_fusion.py | 115 | غير قابلة/مؤجلة موثقة | بيانات مالك/فهارس خارجية — ليست قدرة تنفيذ |
| anatomy.py | 180 | ناقصة — تُنقل الآن | E drawing_craft |
| appbuilder_v24.py | 1726 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| arabic_shape.py | 1012 | موجودة | text.arabic_shaping/arabic_copy/arabic_justify (arabic_copy.py) — HarfBuzz الكامل غير قابل، انظر §4 |
| architecture_v22.py | 1443 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| atlas_router.py | 370 | غير قابلة/مؤجلة موثقة | بيانات مالك/فهارس خارجية — ليست قدرة تنفيذ |
| audio_descriptors.py | 281 | ناقصة — تُنقل الآن | C gates_media |
| audio_scene_v17.py | 127 | ناقصة — تُنقل الآن | C gates_media |
| audio_v25.py | 1177 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| audit_governance.py | 482 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| automation_v25.py | 1101 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| beat_sync.py | 1929 | موجودة | edit.lrc_import (lrc.py) + audio.beat_map (beat_map.py) + audio.wave_align (wave_align.py) |
| blender_bridge.py | 397 | غير قابلة/مؤجلة موثقة | Blender + MCP غير مثبّت — نموذج فقط |
| bridges_v28.py | 1830 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| camera.py | 45 | ناقصة — تُنقل الآن | G film_scenes (parallax 2.5D SVG) |
| capability_runtime.py | 681 | موجودة | core.py HANDLERS/plan/execute + first_run.py |
| character.py | 48 | موجودة | direct.character_camera (character_camera.py) |
| character_build.py | 221 | ناقصة — تُنقل الآن | E drawing_craft |
| characters_v23.py | 1355 | موجودة | character_camera.py + motion.walk_cycle + rig_motion.py |
| code_analysis_v21.py | 1486 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| colour.py | 246 | ناقصة — تُنقل الآن | E drawing_craft |
| compose_v22.py | 1203 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| cove.py | 174 | ناقصة — تُنقل الآن | D gates_story |
| database_v25.py | 1748 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| decision_v21.py | 1264 | موجودة | think.compare_options (advisor.py) |
| delivery.py | 118 | ناقصة — تُنقل الآن | A gates_delivery |
| design_v23.py | 1560 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| deterministic.py | 140 | موجودة | core.py (حتمية التسجيل/الترتيب) + delivery_check.py |
| director.py | 125 | ناقصة — تُنقل الآن | G film_scenes (رندر سينمائي 2.5D) |
| editing_v25.py | 1286 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| fastify_motion.py | 416 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| film_audio.py | 1804 | ناقصة — تُنقل الآن | C gates_media (picture_sound_delay جديد) |
| film_camera.py | 952 | موجودة | direct.camera_motion + character_camera.py + camera_2d.py (وصفات ما قبل c25b0f1) |
| film_character.py | 2496 | موجودة | direct.character_camera + walk_cycle.py + rig_motion.py |
| film_check.py | 18666 | ناقصة — تُنقل الآن | A–D gates_* (النواة edit.film_qa موجودة؛ 26 بوابة جديدة §3) |
| film_composite.py | 1243 | موجودة | look.grade (look_grade.py) + transitions.py + montage.py |
| film_evidence_wall.py | 1582 | ناقصة — تُنقل الآن | G film_scenes |
| film_export.py | 1149 | موجودة | edit.export_hd (export_hd.py) + reencode.py |
| film_lighting.py | 470 | موجودة | look.grade (look_grade.py) + look.py |
| film_painting_reveal.py | 1078 | ناقصة — تُنقل الآن | G film_scenes |
| film_pipeline.py | 35979 | ناقصة — تُنقل الآن | D gates_story (نواة direct.film_plan موجودة؛ 4 قدرات جديدة §3) |
| film_pov_shot.py | 1094 | ناقصة — تُنقل الآن | G film_scenes |
| film_storyboard.py | 151 | ناقصة — تُنقل الآن | G film_scenes |
| film_styles.py | 1852 | موجودة | look.grade/look.palette (look_grade.py, look.py) |
| film_typography.py | 3630 | موجودة | text.lyric_layout (lyric_layout.py) + kinetic_words.py + burn_captions.py (ما قبل الجديد §3) |
| film_wireframe_reveal.py | 442 | ناقصة — تُنقل الآن | G film_scenes |
| film_word_timeline.py | 1022 | ناقصة — تُنقل الآن | G film_scenes |
| fusion_map_v27.py | 211 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| fusion_studio_v20.py | 200 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| geometry_v20.py | 1177 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| gesture.py | 282 | موجودة | motion.craft (motion_craft.py) |
| governance_v22.py | 1260 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| graphics_v27.py | 3667 | ناقصة — تُنقل الآن | E drawing_craft |
| handwriting_strokes.py | 875 | ناقصة — تُنقل الآن | E drawing_craft |
| identity.py | 62 | موجودة | director.py (قواعد هوية الشخصيتين الصلبة) |
| intelligence_director_v29.py | 265 | ناقصة — تُنقل الآن | D gates_story |
| intelligence_fusion_v43.py | 433 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| knowledge_router.py | 38 | موجودة | knowledge.py + think.retrieve_rules |
| knowledge_v25.py | 961 | موجودة | knowledge.py + think.fts_index (fts_index.py) |
| learning_v22.py | 969 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| libraries_v24.py | 1289 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| lip_sync.py | 238 | ناقصة — تُنقل الآن | B gates_motion |
| manim_style.py | 304 | ناقصة — تُنقل الآن | E drawing_craft |
| media_analysis_v25.py | 932 | ناقصة — تُنقل الآن | C gates_media |
| mitch_leeuwe_engine_demo.py | 60 | غير قابلة/مؤجلة موثقة | بنية/أدوات داخلية للقلم (CLI/IO/غلاف) — تُراجَع عند طلب محدد، لا قدرة مستقلة |
| mj_prompt.py | 673 | موجودة | prompt.mj_prompt (promo_mj.py) |
| modeling3d_v23.py | 2105 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| moon_themes.py | 457 | ناقصة — تُنقل الآن | E drawing_craft |
| motion_tracks.py | 2185 | ناقصة — تُنقل الآن | B gates_motion (نواة motion.craft موجودة؛ motion_principles جديد) |
| motion_v27.py | 1583 | موجودة | motion.craft + motion.track (motion_craft.py, visual.py) |
| net_v28.py | 1675 | غير قابلة/مؤجلة موثقة | قدرة شبكية خلف بوابات — خارج النواة المحلية |
| omni_council.py | 462 | ناقصة — تُنقل الآن | D gates_story |
| one_motion.py | 306 | ناقصة — تُنقل الآن | B gates_motion |
| painting.py | 210 | ناقصة — تُنقل الآن | E drawing_craft |
| palette_lab.py | 270 | ناقصة — تُنقل الآن | E drawing_craft |
| pen_director.py | 6060 | ناقصة — تُنقل الآن | F director (102 موجودة في director.py؛ Disney PRINCIPLE-01..12 → 114 ناقصة) |
| perspective.py | 267 | ناقصة — تُنقل الآن | E drawing_craft |
| physics_v20.py | 1015 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| pipeline_v15.py | 115 | غير قابلة/مؤجلة موثقة | بنية/أدوات داخلية للقلم (CLI/IO/غلاف) — تُراجَع عند طلب محدد، لا قدرة مستقلة |
| pixel_fx.py | 832 | موجودة | japan_pixel.py + visual.py + repaint.py |
| plan_common.py | 43 | غير قابلة/مؤجلة موثقة | بنية/أدوات داخلية للقلم (CLI/IO/غلاف) — تُراجَع عند طلب محدد، لا قدرة مستقلة |
| playbooks_v28.py | 969 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| portrait_full_pipeline.py | 57 | غير قابلة/مؤجلة موثقة | بنية/أدوات داخلية للقلم (CLI/IO/غلاف) — تُراجَع عند طلب محدد، لا قدرة مستقلة |
| production.py | 44 | غير قابلة/مؤجلة موثقة | بنية/أدوات داخلية للقلم (CLI/IO/غلاف) — تُراجَع عند طلب محدد، لا قدرة مستقلة |
| promo_writing.py | 512 | ناقصة — تُنقل الآن | F director (prompt.promo_post موجودة؛ قواعد 26–31 تُستكمل/تُتحقق) |
| prompts_v28.py | 1055 | غير قابلة/مؤجلة موثقة | خدمات توليد مدفوعة/خارجية؛ AI video محظور إقليميًا HTTP 403 |
| qa_trace.py | 141 | موجودة | audit.evidence_bundle (evidence_bundle.py) + delivery_check.py |
| rapier_physics.py | 490 | غير قابلة/مؤجلة موثقة | بنية/أدوات داخلية للقلم (CLI/IO/غلاف) — تُراجَع عند طلب محدد، لا قدرة مستقلة |
| reel_craft_v56.py | 484 | ناقصة — تُنقل الآن | A gates_delivery |
| reel_motion_v43.py | 231 | ناقصة — تُنقل الآن | B gates_motion |
| reel_tools.py | 417 | موجودة | edit.film_qa (film_qa.py) + edit.delivery_check |
| release_v26.py | 1359 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| render.py | 56 | غير قابلة/مؤجلة موثقة | بنية/أدوات داخلية للقلم (CLI/IO/غلاف) — تُراجَع عند طلب محدد، لا قدرة مستقلة |
| render_lab.py | 304 | موجودة | render.frame_shards (render_tools.py) + render.job_retry |
| rig.py | 119 | موجودة | rig.two_bone/solve_sequence/contact_qa (rig_motion.py) |
| risk_gate.py | 142 | موجودة | audit.permission_log/approval_board + delivery_check.py |
| roadmap_1400.py | 177 | غير قابلة/مؤجلة موثقة | بيانات مالك/فهارس خارجية — ليست قدرة تنفيذ |
| rose.py | 355 | غير قابلة/مؤجلة موثقة | بنية/أدوات داخلية للقلم (CLI/IO/غلاف) — تُراجَع عند طلب محدد، لا قدرة مستقلة |
| rose_agent.py | 1128 | موجودة | direct.production_brief (production.py) + advisor.py |
| rose_ext.py | 76 | غير قابلة/مؤجلة موثقة | بنية/أدوات داخلية للقلم (CLI/IO/غلاف) — تُراجَع عند طلب محدد، لا قدرة مستقلة |
| rose_fast_cli.py | 56 | غير قابلة/مؤجلة موثقة | بنية/أدوات داخلية للقلم (CLI/IO/غلاف) — تُراجَع عند طلب محدد، لا قدرة مستقلة |
| rose_io.py | 400 | غير قابلة/مؤجلة موثقة | بنية/أدوات داخلية للقلم (CLI/IO/غلاف) — تُراجَع عند طلب محدد، لا قدرة مستقلة |
| rose_pen_math_v75.py | 19 | غير قابلة/مؤجلة موثقة | بنية/أدوات داخلية للقلم (CLI/IO/غلاف) — تُراجَع عند طلب محدد، لا قدرة مستقلة |
| rose_pen_science_v77.py | 40 | غير قابلة/مؤجلة موثقة | بنية/أدوات داخلية للقلم (CLI/IO/غلاف) — تُراجَع عند طلب محدد، لا قدرة مستقلة |
| rose_quality.py | 359 | ناقصة — تُنقل الآن | A gates_delivery |
| rose_run.py | 824 | غير قابلة/مؤجلة موثقة | بنية/أدوات داخلية للقلم (CLI/IO/غلاف) — تُراجَع عند طلب محدد، لا قدرة مستقلة |
| scene_edit_v16.py | 204 | ناقصة — تُنقل الآن | A gates_delivery |
| science_v20.py | 1228 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| security_v24.py | 1546 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| see_review.py | 522 | ناقصة — تُنقل الآن | D gates_story |
| shot_quality_v19.py | 197 | ناقصة — تُنقل الآن | A gates_delivery |
| shotcraft.py | 390 | ناقصة — تُنقل الآن | B gates_motion |
| speech.py | 59 | موجودة | edit.srt (caption_import.py) — TTS بلا محرك، انظر §4 |
| squash_stretch.py | 144 | موجودة | motion.craft (motion_craft.py) |
| storyboard.py | 65 | ناقصة — تُنقل الآن | D gates_story |
| storyboard_pipeline_v30.py | 133 | ناقصة — تُنقل الآن | D gates_story |
| studio_pixel.py | 317 | ناقصة — تُنقل الآن | E drawing_craft |
| studio_v27.py | 1774 | موجودة | production.py + montage.py + local_edit.py (جزئي: خط زمني/مزج/تدرج) |
| style_atlas_index.py | 304 | غير قابلة/مؤجلة موثقة | بيانات مالك/فهارس خارجية — ليست قدرة تنفيذ |
| styles.py | 36 | غير قابلة/مؤجلة موثقة | بنية/أدوات داخلية للقلم (CLI/IO/غلاف) — تُراجَع عند طلب محدد، لا قدرة مستقلة |
| styles_v23.py | 1372 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| super_mind_v43.py | 231 | ناقصة — تُنقل الآن | D gates_story |
| superskills_forge.py | 392 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| think_framework.py | 721 | موجودة | think.retrieve_rules/cap_pack (knowledge.py, cap_pack.py) |
| thinking_v21.py | 985 | موجودة | think.compare_options/retrieve_rules (advisor.py) |
| tool_motion_styles.py | 284 | ناقصة — تُنقل الآن | B gates_motion |
| toolbox.py | 250 | غير قابلة/مؤجلة موثقة | بنية/أدوات داخلية للقلم (CLI/IO/غلاف) — تُراجَع عند طلب محدد، لا قدرة مستقلة |
| toon_timeline.py | 459 | ناقصة — تُنقل الآن | B gates_motion |
| typemotion_v27.py | 1964 | موجودة | text.kinetic_words (kinetic_words.py) + lyric_layout.py |
| verify_media.py | 48 | ناقصة — تُنقل الآن | A gates_delivery |
| vfx_v24.py | 1240 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| visemes.py | 168 | ناقصة — تُنقل الآن | B gates_motion |
| web_offline_v23.py | 1487 | غير قابلة/مؤجلة موثقة | مساعد V20–V28 عام مؤجل عند طلب إنتاجي محدد (copyleft DO-NOT-EMBED حيث ينطبق على مصدره) |
| whatsapp_queue.py | 345 | غير قابلة/مؤجلة موثقة | WhatsApp + تفويض مسبق — خدمة خارجية/شبكة |
| whiteboard_doodle.py | 1243 | موجودة | visual.whiteboard_paint (whiteboard_paint.py) + stroke_schedule.py |

## الجديد منذ c25b0f1 في film_check / film_pipeline وقائمة تغطيته

### film_check.py — من 3,611 سطرًا/75 دالة إلى ~18,665 سطرًا/390 دالة (+143 دالة عامة جديدة)

**26 بوابة جديدة** (كل واحدة plan/check/report/text/coverage غالبًا)، **لا تغطية لها في الوردة حاليًا** (`film_qa.py` يغطي نواة ما قبل c25b0f1 فقط: film_qa_plan + cinema_house_check الـ10 + critic) — تُنقل ضمن A–D:
`checkin`, `film_publish_gate`, `motif_review`, `ship_gate`, `export_check`, `two_view_agreement`, `style_kit_review`, `determinism`, `segment_sync`, `two_gate_approval`, `seek_t_contract`, `cartoon_timing`, `lip_sync`, `expression_sheet`, `avatar_package`, `viseme_track`, `project_bible`, `audio_health`, `word_alignment`, `loudnorm_job`, `tiled_upscale`, `palette`, `stitch`, `svg_export`, `texture_atlas`, `arap`.
توزيع مقترح: A ‏(film_publish_gate, ship_gate, export_check, determinism, two_gate_approval, seek_t_contract, stitch, svg_export, texture_atlas, tiled_upscale)، B ‏(cartoon_timing, lip_sync, expression_sheet, avatar_package, viseme_track, arap)، C ‏(audio_health, loudnorm_job, word_alignment, segment_sync, palette)، D ‏(checkin, motif_review, two_view_agreement, style_kit_review, project_bible).

### film_pipeline.py — من 40,062 سطرًا/586 دالة إلى ~35,978 سطرًا/542 دالة

- **4 قدرات جديدة** (+17 دالة عامة)، لا تغطية في `film_plan.py` (يغطي 9 مراحل + brief manifest فقط): `six_beat_*` (قالب ست ضربات)، `project_truth_*`، `surface_detail_bible_*`، `effort_budget_*` — شريحة D.
- **67 دالة منقولة** إلى الوحدات الست film_* المستخرجة — شريحة G (مشاهد: evidence wall، painting reveal، POV shot، wireframe reveal، word timeline، storyboard core/animatic).

### جديد آخر منذ c25b0f1 (خارج film_check/pipeline)

- `pen_director.py`: +12 قاعدة Disney (102 ← 114) — F. `motion_tracks.py`: `motion_principles_*` — B.
- `film_typography.py`: +41 دالة (arabic_kinetic, lyric_align, lyric_story, rtl_caption, tashkeel) — فجوة فوق `lyric_layout.py`؛ تُلحق بـ C/D أو دفعة تالية.
- `film_camera.py`: `camera_moves_*` (pan/tilt/zoom/dolly + parallax + handheld) فوق `camera_2d/character_camera` — G/B.
- `film_character.py`: `gait_solver_*` — B/E. `film_audio.py`: `picture_sound_delay_*` — C.
- `film_styles.py`: `style_crosswalk_*`؛ `film_export.py`: `rtl_drawtext_filter` — C/A.

## غير قابل للنقل — الأسباب الموثقة

- **AI video**: توليد الفيديو محظور إقليميًا (HTTP 403 «Video generation isn't available in your country or region»، أُعيد اختباره 2026-12-02)؛ والمخرج في القلم يكتب برومبتات وينقد فقط ولا يولّد. لا يُنقل كادعاء قدرة.
- **TTS بلا محرك**: لا محرك نطق محلي معتمد في النواة؛ `speech.py` المنقول منه استيراد ترجمة فقط.
- **Blender/MCP**: `blender_bridge.py` يحتاج Blender + MCP غير المثبّت — نموذج فقط.
- **HarfBuzz كامل**: GPOS/GSUB ومطابقة التشكيل الكاملة غير قابلة بـ stdlib؛ المنقول نموذج تخطيط (arabic_shaping/justify/lyric_layout) والعرض الحقيقي للعارض المشكَّل.
- **copyleft DO-NOT-EMBED**: أي كود مصدره copyleft لا يُضمَّن؛ يُدرس كنموذج ويُعاد تنفيذه بأسلوب الوردة (قاعدة الوردة: لا استيراد من المستودعات القديمة أصلًا).
- **دروس كتب محمية**: 615 درسًا أساسيًا (629 مع المرفقات) لا تُنسخ نصوصها إلى الوردة؛ المنقول قواعد/قدرات معاد تنفيذها فقط، ومراجعة حقوق قبل أي نشر.
- **بيانات مالك**: alloy_fusion/atlas_router/style_atlas_index/roadmap_1400 وفهارس وبيانات الأعمال — ليست قدرات.
- **خدمات مدفوعة/شبكة**: prompts_v28، net_v28، whatsapp_queue.
- **وحدات V20–V28 العامة المؤجلة عند الطلب**: محاسبة/تطبيقات/معمارية/قواعد بيانات/أمن… (31 وحدة من الـ55) — تُنقل عند طلب إنتاجي محدد لا دفعة واحدة؛ جزء المحاسبة/التدقيق منها موجود أصلًا في الوردة (audit.* في audit.py/audit_controls.py وملحقاتها).

## ما بعد نقطة التثبيت — الدفعة التالية

- **morph gate المحلي**: `morph_resample/morph_shapes/morph_plan/check/report/text/coverage` موجودة في `film_check.py` بالمرآة المحلية لكنها **بعد نقطة التثبيت 3a9a48c**؛ لم تُحسب في الـ26 بوابة أعلاه، وتدخل الدفعة التالية (مع B gates_motion غالبًا) بعد تثبيت HEAD جديد.
- معها: فجوات film_typography الجديدة وcamera_moves وgait_solver إن لم تلحقها شرائح A–G الجارية.

## ملاحظات أمانة على التدقيق المرافق

`docs/LIVING-PEN-COMPONENT-AUDIT.json` أُعيد توليده 2026-12-10 من المرآة المحلية `~/workspace/living-pen-build/` بنفس بنية الملف السابق، مع تحديث HEAD إلى 3a9a48c (البصمة الكاملة غير موجودة في المرآة؛ السابق c25b0f1 محفوظ في `previous_audit_commit`). النطاق: مجلدات بنية المستودع فقط (deep/docs/engine/examples/film_demo/scripts/teach/.github + الجذر)؛ استُبعدت المجلدات المحلية stage/attachments/teach-archive/.git-mirror و__pycache__/venvs. لذلك الأعداد أعداد **شجرة عمل المرآة** لا `git ls-tree` للمسارات المتتبعة (المرآة جزئية: لا program/skill/references، وteach المحلية أكبر من المتتبع)، ودوال morph ما بعد التثبيت ظاهرة في قائمة film_check. الأعداد: انظر حقلي tracked_paths/python_modules في الملف نفسه.


## دلتا ما بعد 2817cf1 حتى 0395864 (2026-12-10، موافقة مزامنة دائمة 08:56)

- نقطة التثبيت: Pen HEAD `0395864` (1,659 كوميت). أساس ريموت الوردة قبل النقل: `d9b9a27` (زامنت المحلي معه، 9 ملفات نصية بتحقق blob SHA؛ 3 ثنائيات ريموت فقط موثقة غير منزلة).
- منقولة الآن (142 ← 146 قدرة): `film.cue_mark_audit` و`film.cinema_shot` في `gates_cue_cinema.py` (21 اختبارًا)، و`film.shot_sheet` و`film.sprite_manifest` في `gates_sheet_sprite.py` (22 اختبارًا) — إعادة تنفيذ مستقلة stdlib، أمثلة demo بهاشات متحقق منها، تسجيل في core وملفي capabilities.
- ملاحظة: cue_mark/cinema_shot كانتا موجودتين في القلم عند 2817cf1 لكن بلا تغطية في الوردة؛ أُغلقت فجوتهما مع هذه الدلتا. الجديد فعليًا بعد 2817cf1 هو shot_sheet وsprite_manifest.
- `font_qa` كانت محلية في القلم وقت التثبيت ولم تهبط على main، فلم تُنقل؛ تدخل الدلتا التالية إن هبطت.

## دلتا ما بعد 0395864 حتى b228ccc (2026-12-10، موافقة مزامنة دائمة 08:56)

- نقطة التثبيت: Pen HEAD `b228ccc` (1,667 كوميت؛ 8 كوميتات «arabic font qa gate» بعد `0395864`). أساس ريموت الوردة قبل النقل: `7449528` (244 كوميت، تحققت منه بـ list_commits قبل التعديل).
- منقولة الآن (146 ← 147 قدرة): `film.font_qa` في `white_rose/font_qa.py` (23 اختبارًا) — إعادة تنفيذ مستقلة stdlib: `font_qa_probe` يقرأ ملف الخط الحقيقي (sfnt/ttc، cmap 4/12، head/maxp/hhea، name، وسوم GSUB/GPOS) ويقيس تغطية النصوص الدقيقة، وبوابة ست ضمانات (إعلان، تغطية، تشكيل init/medi/fina ورفض أشكال العرض، mark/mkmk عند التشكيل، مقاييس، تطابق عائلة واكتمال) بأكواد `font-qa-*` وإعفاءات accepted بكود+سبب. demo بقياس Amiri-Bold الحقيقي (تغطية 20/20، 6551 رسمًا، cmap 1548) بهاش متحقق منه في pending_registration.
- لا فجوة متبقية من هذه الدلتا؛ ما يهبط في القلم بعد `b228ccc` يدخل الدفعة التالية.

## دلتا ما بعد b228ccc حتى 022c294 (2026-12-10، موافقة مزامنة دائمة 08:56)

- نقطة التثبيت: Pen HEAD `022c294` (1,675 كوميت؛ 8 كوميتات «caption QA» بعد `b228ccc`/1,667). أساس ريموت الوردة: `8994ff9` عند بدء العمل، تحرك إلى `4454c0d` أثناءه فزومِن المحلي معه قبل الرفع (README مدمج).
- منقولة الآن (147 ← 148 قدرة): `film.caption_qa` في `white_rose/caption_qa.py` (24 اختبارًا) — إعادة تنفيذ مستقلة stdlib: `caption_qa_parse` يقرأ SRT/WebVTT الحقيقي إلى إشارات مقاسة وأخطاء قراءة مسجلة، وبوابة ست ضمانات (إعلان، توقيت مرتب غير متداخل داخل الفيلم، قراءة إنسانية cps 17/20 ومدد 0.6–10ث، تخطيط سطران/42 حرفًا ورفض أشكال العرض، حرفية مقابل المنطوق، اكتمال قراءة) بأكواد `caption-qa-*` وإعفاءات accepted بكود+سبب. demo بهاش متحقق منه في pending_registration (نجاح عربي جاهز max_cps 8.4؛ فشل 10 أخطاء؛ تحذيران).
- لا فجوة متبقية من هذه الدلتا؛ ما يهبط في القلم بعد `022c294` يدخل الدفعة التالية.

## دلتا ما بعد 022c294 حتى 7ba084c (2026-12-10، موافقة مزامنة دائمة 08:56)

- نقطة التثبيت: Pen HEAD `7ba084c` (دلتا «arabic spelling» بعد `022c294`/1,675). أساس ريموت الوردة قبل النقل: `aab52e7`.
- منقولة الآن (148 ← 149 قدرة): `film.arabic_spell` في `white_rose/arabic_spelling.py` (26 اختبارًا) — إعادة تنفيذ مستقلة stdlib: `arabic_spell_fix` يصحح النص فعلًا مقابل قاموس مُعلن بمسافة تحرير موزونة واعية بالعربية (متشابهات رسم 0.3، قلب 0.6)، ولا يبدّل إلا داخل ميزانية تكلفة 1.2 وبهامش مرشحين 0.25، والمحمي (عامية/أسماء) لا يُمس والمشكوك فيه يبقى حرفيًا ويُبلَّغ؛ وبوابة ست ضمانات (إعلان، هامش، حماية، ميزانية تغيير 10%/25%، أمانة لا تغيير غير مدرج، اكتمال) بأكواد `arabic-spell-*` وإعفاءات accepted بكود+سبب. demo بهاش متحقق منه في pending_registration (نجاح دعاء عربي جاهز: 22 كلمة، تبديلان، كده محمية؛ فشل 8 أخطاء؛ تحذير مشكوك فيه).
- حد صريح: لا قاموس فصحى كامل مضمّن — القاموس بيانات يعلنها المالك/المستدعي.
- ملاحظة: المرآة المحلية للقلم تحمل أيضًا `grade_lut_*` بعد arabic_spell في film_check.py؛ إن هبطت على main بعد `7ba084c` تدخل الدفعة التالية.
