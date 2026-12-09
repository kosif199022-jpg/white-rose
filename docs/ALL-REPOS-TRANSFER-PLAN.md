# خطة نقل كل قدرات كل مستودعات المالك إلى الوردة البيضاء

أمر المالك 2026-12-09 04:59: كمّل نقل كل قدرات كل مستودعاتي للوردة البيضاء، وكل 10 دقايق تابع العمل واكمّله.
الأساس: الوردة 61 قدرة بعد دمج القلم الحي كاملًا (12 شريحة، تقريرها `docs/LIVING-PEN-MERGE-REPORT-2026-12-09.md`).
المصدر الأساسي للقايمة: `docs/CAPABILITY-SOURCE-MAP.json` — 32 مصدرًا عبر حسابين.
القاعدة: تنفيذ حقيقي شريحة شريحة، مش دروس ولا فهرس. دستور `AGENTS.md` ساري: إعادة تنفيذ مستقلة،
لا استيراد من أي ريبو قديم، لا نسخ حرفي، لا copyleft، مواد تركيبية فقط، تسجيل + اختبارات تمر + إثبات demo JSON بهاش.
لا رفع إلى GitHub إلا بقرار المالك في كل مرة. لا تعديل في living-pen-build أو مهارة القلم أو أي ريبو مصدر.

## حالة البداية (2026-12-09 05:00)

- `doctor`: 61 قدرة مسجلة. `test_*.py`: 351/351. smoke_v061*: 19 (1 متخطَّى).
- رفع الدمج الكامل (57 ملفًا، 5 كوميتات) على main شغال في مهمة متصفح — لذلك لا يُمسّ
  `white_rose/core.py` ولا `docs/capabilities.v0.6.10.json` ولا `docs/capabilities.v0.6.11.json`
  ولا `docs/CAPABILITY-SOURCE-MAP.json` حتى تأكيد وصول الرفع. الشرائح الجديدة ملفات جديدة فقط،
  والتسجيل المركزي يتم بعدها.
- متاح محليًا: PIL 10.2.0، sqlite3 مع FTS5، ffmpeg/ffprobe. غير متاح: espeak/piper (لا TTS محلي)،
  Blender غير مثبّت، لا GPU، توليد فيديو بالذكاء الاصطناعي محظور إقليميًا (HTTP 403).

## جرد الـ 32 مصدرًا

| # | المصدر | الحالة في الوردة | الفجوة (still_not_transferred) | الشريحة / الحكم |
|---|---|---|---|---|
| 1 | kosif199022-jpg/mafateeh-al-tharwa | جزئي (reader, audio mix/waveform) | قارئ PDF + محاذاة صوت حقيقية + TTS | S10 قارئ PDF نصي stdlib؛ S11 محاذاة موجة ±6ث؛ TTS غير قابل للنقل (لا محرك محلي) |
| 2 | kosif199022-jpg/mafateeh-al-tharwa2 | جزئي | جرد اختلافات النسخة الثانية وواجهات القارئ | يغطيها S10 (قارئ PDF عام)؛ اختلافات الواجهة تُسجل بعد فحص — دفعة 2 |
| 3 | kosif199022-jpg/- (audit) | جزئي (trial_balance, reconcile, rollforward) | محاسبة أعمال كاملة وشجرة وقفل فترات | S15 أهمية نسبية ومخاطر؛ S16 خريطة دليل حسابات؛ S17 قفل فترات — دفعة 2 |
| 4 | (CLOUDFLARE_API_TOKEN) | مستبعد أمنيًا | — | لا يُفتح أبدًا — غير قابل للنقل |
| 5 | kosif199022-jpg/moon | جزئي (audit) | ملف مراجعة مهني وأهمية نسبية ومخاطر | S15 — دفعة 2 |
| 6 | kosif199022-jpg/kosif-audit-studio | جزئي (audit) | المعايير المهنية والأهمية النسبية | S15 — دفعة 2 |
| 7 | kosif199022-jpg/smart-trial-balance-review | جزئي (audit) | تعيين دليل الحسابات والتحليل المركب | S16 — دفعة 2 |
| 8 | kosif199022-jpg/kosif-audit-pro | جزئي (audit) | مجلس مراجعة واعتماد وتفويض | سجل اعتماد بلا تنفيذ إرسال — دفعة 2 (نموذج فقط) |
| 9 | kosif199022-jpg/new | مستندات فقط — استُكشف 2026-12-09 05:03: 10 ملفات Markdown (مواصفة + 9 خطط لمنصة محاسبية/تدقيق عربية)، بلا كود ولا نقاط دخول ولا README | لا شيء قابل للنقل — تخطيط فقط | — |
| 10 | kosif199022-jpg/see | جزئي (provenance) | مسارات مجلس التدقيق ورفع أدلة ضمن الإذن فقط | S20 حزمة أدلة — دفعة 2 |
| 11 | kosif199022-jpg/whatsapp-personal-bridge | لا شيء | مرجع لطابور وتفويض؛ لا تمكين إرسال | غير قابل للنقل (إرسال/تحكم عن بُعد يحتاج تكليفًا ومراجعة) |
| 12 | kosif199022-jpg/think | جزئي (retrieve_rules, compare_options, skill_mix) | مزودو الاستدلال والبحث وصحة الأدلة | S8 فهرس FTS محلي؛ مزودو الاستدلال الخارجيون غير قابلين للنقل |
| 13 | kosif199022-jpg/kosif-omni | جزئي (retrieve_rules, skill_mix) | فهرس FTS والخدمات المتخصصة؛ النواة MCP محلي فقط | S8 فهرس FTS — دفعة 1 |
| 14 | kosif199022-jpg/kosif-atlas-private | لا شيء (مقيّد) | لا نقل لأطلس مقيد | غير قابل للنقل (مقيّد) |
| 15 | kosif199022-jpg/kosif-atlas | جزئي (skill_mix) | الأطلس نفسه لم يُنقل | يغطيه S8+S9 جزئيًا؛ الأطلس الكامل غير قابل للنقل كوحدة واحدة |
| 16 | kosif199022-jpg/100-superskills | جزئي (prompt.stages, frame_shards, skill_mix) | بناء الحزم وتكافؤ قدرات المستودع | S9 باني حزم قدرات — دفعة 1 |
| 17 | kosif199022-jpg/kosif-studio | جزئي (svg, stroke, palette, mask, ora, reveal, pressure, bezier) | إعادة الرسم من الصور طبق الأصل، التعديل الجزئي وإلغاء التعديلات | S4 تاريخ تعديلات المشهد + تراجع — دفعة 1 |
| 18 | kosif199022-jpg/kosif-render-lab | جزئي (frame_shards, reveal, rain, track) | العمال الموزعون وإعادة المحاولة | S12 إعادة محاولة مهام التصيير — دفعة 1؛ العمال الموزعون غير قابلين للنقل محليًا |
| 19 | kosif199022-jpg/kosif-one | جزئي (edl, color_transfer, rank_masks, brief, camera_motion) | تحليل الصور والفيديو التلقائي، مرجع الخطوط، النشر الاختياري | S5 تحليل اللقطة — دفعة 1؛ S26 تحليل فيديو — دفعة 3؛ S33 مطابقة خط مرجعي — دفعة 4؛ النشر الاختياري غير قابل للنقل دون إذن |
| 20 | kosif199022-jpg/kosif-earth-ci-fork | جزئي (audit) | دفاتر وقيود عكس واعتماد وإقفال وضرائب ومخزون ورواتب | S15/S16/S17 تغطي النواة؛ الباقي تطبيق محاسبة كامل خارج نواة الوردة الإبداعية — يُسجل كغير قابل للنقل في النواة |
| 21 | kosif199022-jpg/kosif-wow | فارغ | — | لا شيء يُنقل |
| 22 | kosif199022-jpg/fastify-motion-bro | جزئي (shot_plan, timeline, edl, brief, camera_motion) | استوديو وبورد وتصيير توليدي | S13 لوحة لقطات — دفعة 2؛ التصيير التوليدي غير قابل للنقل (AI فيديو محظور) |
| 23 | kosif199022-jpg/app (Basma Studio) | جزئي (edl, srt, word_shots, brief) | واجهة الموشن وتوليد فيديو عربي | توليد الفيديو غير قابل للنقل (محظور)؛ واجهة الموشن يغطيها motion.craft جزئيًا |
| 24 | kosif199022-jpg/kosif-tool | جزئي (frame_shards, png_integrity, frame_clock, mix_wav) | تصيير HTML وإعادة ترميز متقدمة وفحص وسائط نسخ الإنتاج | S6 بيان وسائط الإنتاج؛ S7 تقرير HTML — دفعة 1؛ X2 إعادة ترميز — دفعة 3؛ تصيير HTML غير قابل للنقل (يحتاج Chromium/Playwright، غير متاح محليًا) — دفعة 4 |
| 25 | kosif199022-jpg/ai-style-atlas-prompts | لا شيء | جرد القوالب حسب ترخيصها | S18 كتالوج قوالب برومبت — دفعة 2 (بعد استكشاف بنية الريبو) |
| 26 | kosif199022-jpg/black-dragon-skill | جزئي (shot_plan, edl, prompt.stages, brief) | توليد خارجي وتصنيع فيديو من الأوامر والمواد | غير قابل للنقل (توليد خارجي)؛ ملفا BOOT.md/SKILL.md محجوبان — لا اقتباس ولا إعادة تنفيذ منهما |
| 27 | kosif199022-jpg/golden-dragon-alloy-private | جزئي (15 بدائية: prompt, srt, timeline, palette, masks, word_shots, pressure, rig, rain, track...) | توليد ريل كامل وتتبع النص وتدوير الخلفيات والصوت الأصلي | S1 تتبع كلمات؛ S2 تدوير خلفيات؛ S3 تجميع ريل — دفعة 1 |
| 28 | kosif199022-jpg/register | لا شيء | مرجع DNS وليس اعتمادًا أو قدرة تشغيل | غير قابل للنقل (ليست قدرة) |
| 29 | kosif199022-jpg/red-rose-outputs | لا شيء | لا ترحيل للمخرجات والمواد أو بيانات المهام | غير قابل للنقل (بيانات مهام — لا تُرحَّل) |
| 30 | kosif199022-jpg/living-pen | مكتمل (36 قدرة منقولة) | HarfBuzz الكامل، justify_arabic_line، قياس عرض الخط، اختيار خط النظام؛ مشي تلقائي وموازنة جسد وتصادم ومحاكاة حبر | S11 محاذاة موجة ±6ث (مؤجلة من الدمج) — دفعة 1؛ S22 رندر الفيلم الفعلي — دفعة 2؛ HarfBuzz الكامل غير قابل للنقل بـ stdlib — بقي وحده بعد دفعة 4 (S31 تصادم + S32 محاكاة حبر نُقلا) |
| 31 | elkosif0-cmd/cloude | جزئي (trial_balance) | سجل صلاحيات ومراجعة وتكامل تقارير | S20 حزمة أدلة تغطيه جزئيًا — دفعة 2 |
| 32 | elkosif0-cmd/moon | فارغ | — | لا شيء يُنقل |

## الشرائح — دفعة 1 (مكتملة ومسجلة — 61 ← 73 قدرة، 2026-12-09 05:07)

| الشريحة | القدرة | الوحدة | المصدر | الحالة |
|---|---|---|---|---|
| S1 | text.word_track — تتبع مواضع الكلمات فوق اللقطة | white_rose/word_track.py | golden-dragon | مكتمل ومسجل — 21/21، demo 479a72ac… |
| S2 | direct.bg_rotation — تدوير خلفيات بلا إعادة استخدام | white_rose/bg_rotation.py | golden-dragon | مكتمل ومسجل — 22/22، demo 1c799c31… |
| S3 | direct.reel_assemble — تجميع ريل كامل (لقطات+صوت+نص+خلفية+خاتمة) | white_rose/reel_assemble.py | golden-dragon | مكتمل ومسجل — 26/26، demo 7b44a870… |
| S4 | edit.scene_history — عمليات تعديل مشهد + تراجع/إعادة | white_rose/scene_history.py | kosif-studio | مكتمل ومسجل — 31/31، demo 05b58a77… |
| S5 | visual.shot_analysis — تحليل لقطة (سطوع/تباين/تكوين) من PNG | white_rose/shot_analysis.py | kosif-one | مكتمل ومسجل — 28/28، demo eacc14b7… |
| S6 | edit.media_manifest — بيان وسائط إنتاج بهاش sha256 وتحقق | white_rose/media_manifest.py | kosif-tool | مكتمل ومسجل — 20/20، demo 452a6d5d… |
| S7 | edit.html_report — تقرير إنتاج HTML مستقل | white_rose/html_report.py | kosif-tool | مكتمل ومسجل — 21/21، demo 69761865… |
| S8 | think.fts_index — فهرس بحث نصي FTS5 فوق قواعد/قدرات الوردة | white_rose/fts_index.py | kosif-omni/think | مكتمل ومسجل — 27/27، demo a2e851ca… |
| S9 | think.cap_pack — بناء حزمة قدرات موقوتة بإصدار + تحقق | white_rose/cap_pack.py | 100-superskills | مكتمل ومسجل — 20/20، demo e591b43d… |
| S10 | reader.pdf_text — استخراج نص PDF بـ stdlib (zlib + Tj/TJ) | white_rose/pdf_text.py | mafateeh-al-tharwa | مكتمل ومسجل — 19/19، demo aa618412… |
| S11 | audio.wave_align — محاذاة موجة ±6 ث بارتباط مغلّف (بايثون خالص) | white_rose/wave_align.py | mafateeh + living-pen (مؤجلة) | مكتمل ومسجل — 14/14، demo dbc661a2… |
| S12 | render.job_retry — تشغيل مهام تصيير مع إعادة محاولة ونقاط استئناف | white_rose/job_retry.py | kosif-render-lab | مكتمل ومسجل — 19/19، demo eebf1517… |

## مزامنة الريموت PR #4 و PR #5 (2026-12-09 05:06)

الرفع الكامل وصل main HEAD cf37bde. بين كوميتات الرفع دمجت جلسة تانية:
- PR #4 (f37868b / de633e9): عمّال Bash و AWK — boardwalk.sh + neon_arc.awk. عامل PowerShell مذكور في العنوان لكن لا يوجد ملف .ps1 في white_rose/ على الريموت.
- PR #5 (ff79dcd / e26abc9): LanternBridge.java + lantern_ripples.py + lantern_fireflies.jq + تعديل white_rose/language_layers.py (توصيل اللغات الخمس) + tests/test_native_lantern_layers.py.
- زُامن المحلي مع الريموت ببصمة git blob: الملفات الـ 7 مطابقة. core.py على الريموت مطابق للمحلي بايتًا، وملف القدرات 61 — لا تعارض مع التسجيل المركزي.
- **لا تداخل مع خطة النقل:** العمّال الأصليون طبقات رسم صغيرة (339–806 بايت) لا يكررون أي شريحة من S1–S12 ولا من دفعة 2. S22 يبني على أدوات الرسم البايثون ولا يمس العمّال الأصليين. هذه الإضافات ليست من الـ 32 مصدرًا، فلا تُحسب نقلًا.

## الشرائح — دفعة 2 (مكتملة ومسجلة — 73 ← 81 قدرة، 2026-12-09 05:17)

| الشريحة | القدرة | الوحدة | المصدر | الحالة |
|---|---|---|---|---|
| S13 | direct.shot_board — لوحة لقطات (بطاقات + حالة + ترتيب + اعتماديات) | white_rose/shot_board.py | fastify-motion-bro | مكتمل ومسجل — 37/37، demo a34d8169… |
| S15 | audit.materiality — أهمية نسبية + درجة مخاطر من ميزان المراجعة | white_rose/materiality.py | mafateeh/moon/audit-studio | مكتمل ومسجل — 18/18، demo 5d132523… |
| S16 | audit.coa_map — تعيين أسماء حسابات لدليل قياسي + تحقق | white_rose/coa_map.py | smart-trial-balance-review | مكتمل ومسجل — 23/23، demo 29d0de56… |
| S17 | audit.period_close — قائمة قفل فترة مع تحققات (توازن، لا بنود مفتوحة) | white_rose/period_close.py | "-" / earth-ci-fork | مكتمل ومسجل — 17/17، demo ef5c7123… |
| S18 | prompt.template_catalog — كتالوج قوالب برومبت بالفئة والرخصة والخانات | white_rose/template_catalog.py | ai-style-atlas-prompts | مكتمل ومسجل — 38/38، demo e26ceb0e… |
| S20 | audit.evidence_bundle — حزمة أدلة (بيان + هاش + مصدر + نطاق إذن) | white_rose/evidence_bundle.py | see / cloude | مكتمل ومسجل — 28/28، demo 03d163f8… |
| S22 | render.film_render — رندر لقطات خطة فيلم إلى إطارات PNG + تجميع MP4 بأدوات الوردة نفسها | white_rose/film_render.py | living-pen (مؤجلة من الدمج) | مكتمل ومسجل — 21/21، demo 9f7d3558… (هاش بيانات رندر) |
| S14 | audit.approval_board — سجل اعتماد وتفويض (نموذج فقط، بلا تنفيذ إرسال) | white_rose/approval_board.py | kosif-audit-pro | مكتمل ومسجل — 35/35، demo 812b2957… |

## الشرائح — دفعة 3 (مكتملة ومسجلة — 81 ← 86 قدرة، 2026-12-09 05:40)

| الشريحة | القدرة | الوحدة | المصدر | الحالة |
|---|---|---|---|---|
| S23 | text.arabic_justify — ضبط سطور عربية بالكشيدة حتى عرض هدف | white_rose/arabic_justify.py | living-pen | مكتمل ومسجل — 28/28، demo 6d945bcb… (هاش cases القانوني) |
| S24 | text.font_metrics — قياس نص بخط حقيقي + اختيار خط النظام | white_rose/font_metrics.py | living-pen | مكتمل ومسجل — 24/24، demo ef3792a7…؛ خط عربي محلي موجود (Noto Naskh Arabic) |
| S25 | render.reel_render — رندر ريل كامل + صوت stream-copy | white_rose/reel_render.py | golden-dragon-alloy-private | مكتمل ومسجل — 25/25، demo ed49cefc… (هاش بيانات رندر)؛ probe: h264 240×426 5fps 10 إطارات + pcm_s16le |
| S26 | visual.video_analysis — تحليل فيديو وكشف قطعات | white_rose/video_analysis.py | kosif-one | مكتمل ومسجل — 28/28، demo 77c66114… |
| S27 | audit.permission_log — سجل صلاحيات بهاش متسلسل + تصدير evidence | white_rose/permission_log.py | cloude + see | مكتمل ومسجل — 33/33، demo 8065396b… |
| S28 | استكشاف mafateeh-al-tharwa2 | تقرير فقط | mafateeh-al-tharwa2 fc851866 | مكتمل — **لا فجوة قابلة للنقل**: v2 لقطة نشر أقدم (8 التزامات) أضيق من v1 (204 التزامًا)، بلا واجهة قارئ زائدة؛ الباقي TTS وخدمات Gemini الخارجية فقط |

التسجيل المركزي: `test_*.py` **976/976** تمر (skipped=2)؛ `doctor` 86؛ فحوصات plan() للقدرات الـ 5 الجديدة 5/5 تمر؛
ملفات القدرات v0.6.10/v0.6.11 أُعيد توليدها من السجل الحي (86)؛ عدّاد `test_arabic_copy.py` حُدّث 81 ← 86.
شريحتان إضافيتان قيد التقييم بعد الدفعة: motion.walk_cycle (مشي + موازنة جسد) و edit.reencode (إعادة ترميز متقدمة) — تُنفَّذ فقط ما يثبت قابليته.

## الشرائح الإضافية — دفعة 3 (مكتملة ومسجلة — 86 ← 88 قدرة، 2026-12-09 05:52)

| الشريحة | القدرة | الوحدة | المصدر | الحالة |
|---|---|---|---|---|
| X1 | motion.walk_cycle — دورة مشي إجرائية + موازنة جذع | white_rose/walk_cycle.py | living-pen | مكتمل ومسجل — 30/30، keyframes sha256 ‏9872ca86…‏؛ انزلاق القدم الواقفة 0.0 بكسل؛ الفجوة مثبتة (rig ينص أنه ليس توليد مشية) |
| X2 | edit.reencode — إعادة ترميز متقدمة عبر ffmpeg | white_rose/reencode.py | kosif-tool | مكتمل ومسجل — 27/27، report sha256: تصغير ‏31e7104c…‏ + HEVC ‏c6939c6b…‏؛ الفجوة مثبتة (لا وحدة تعيد ترميز ملف قائم بخيارات) |

التسجيل المركزي النهائي للدفعة: `test_*.py` **1033/1033** تمر (skipped=2)؛ `doctor` 88؛ فحوصات plan() للقدرات الـ 7 الجديدة 7/7 تمر؛
ملفات القدرات v0.6.10/v0.6.11 أُعيد توليدها من السجل الحي (88)؛ عدّاد `test_arabic_copy.py` حُدّث 86 ← 88.

## الشرائح — دفعة 4 (مكتملة ومسجلة — 88 ← 91 قدرة، 2026-12-09 06:05)

حسم الفجوات الأربع الأخيرة بلا سبب تقني مسجَّل (أمر تقييم/استكمال 2026-12-09 05:54):
ثلاث قابلات للنقل نُفذت وسُجلت، والرابعة (تصيير HTML) حُسمت غير قابلة بسبب تقني موثق.

| الشريحة | القدرة | الوحدة | المصدر | الحالة |
|---|---|---|---|---|
| S31 | physics.collision — تصادم 2D حتمي (دوائر/صناديق محورية، جاذبية، ارتداد، احتكاك، نوم، لقطات) | white_rose/collision.py | living-pen (rapier_physics.py — أعيد تنفيذه stdlib فقط) | مكتمل ومسجل — 25/25، demo f7873030… (trajectory sha256) |
| S32 | visual.ink_sim — محاكاة حبر فرشاة (قطرات/ضربات، انتشار-حمل حتمي، تعتيم حواف، تصيير PNG) | white_rose/ink_sim.py | living-pen (science/ink_fluid.py — أعيد تنفيذه نموذج انتشار-حمل stdlib+PIL بلا إسقاط طيفي) | مكتمل ومسجل — 20/20، demo 15f6bec2… (grid sha256) |
| S33 | text.font_match — مطابقة خط مرجعي (رسم النص بكل وجه ومقارنة نسبة أبعاد/IoU/سماكة/بروفايل) | white_rose/font_match.py | kosif-one (mm_fonts.py — S24 يقيس ويختار بالاسم فقط) | مكتمل ومسجل — 18/18، demo ff668ce9… (match sha256) |

التسجيل المركزي: `test_*.py` **1096/1096** تمر (skipped=2)؛ `doctor` 91؛ فحوصات plan() للقدرات الـ 3 الجديدة 3/3 تمر؛
ملفات القدرات v0.6.10/v0.6.11 أُعيد توليدها من السجل الحي (91)؛ عدّاد `test_arabic_copy.py` حُدّث 88 ← 91.
ملاحظات التحقق الذاتي: أُصلح خطأ إشارة في حلّ دائرة-صندوق (العمودي كان معكوسًا فيدفع الدائرة داخل الصندوق ويبتلع النبضة — اكتُشف باختبار جدار ثابت)؛
ذروة الحبر قد ترتفع حتى 2٪ من إعادة تطبيع الكتلة (قيس 0.43٪) فالقيد الصريح peak ≤ initial × 1.02؛
المرجع الخطي في demo font_match يُعاد توليده من وصفته (خط + نص + حجم) لا يُحفظ كملف.

## غير قابل للنقل (مسجّل مع السبب)

- CLOUDFLARE_API_TOKEN: مستبعد أمنيًا، لا يُفتح أبدًا.
- kosif-wow و elkosif0-cmd/moon: مستودعان فارغان — لا شيء فيهما.
- kosif-atlas-private: مقيّد — لا نقل.
- whatsapp-personal-bridge: الإرسال/التحكم عن بُعد يحتاج تكليفًا ومراجعة — لا تمكين في النواة.
- register: مرجع DNS وليس قدرة تشغيل.
- red-rose-outputs: بيانات مهام ومخرجات — لا تُرحَّل.
- black-dragon-skill: التوليد الخارجي غير قابل للنقل؛ BOOT.md/SKILL.md محجوبان.
- توليد فيديو عربي / تصيير توليدي / توليد خارجي (app, fastify, black-dragon): توليد فيديو بالذكاء الاصطناعي محظور إقليميًا (HTTP 403).
- TTS (mafateeh): لا محرك TTS محلي (لا espeak/piper).
- HarfBuzz الكامل GPOS/GSUB (living-pen): غير قابل للنقل بـ stdlib — بقي وحده من القلم بعد دفعة 4 (التصادم ومحاكاة الحبر نُقلا).
- تصيير HTML (kosif-tool): غير قابل للنقل — tools/render_html.cjs يصيّر بلا رأس عبر Chromium مع Playwright (Node 22) + ffmpeg؛ تحققت 2026-12-09: لا Chromium ولا Playwright (بايثون/Node) ولا ms-playwright cache محليًا، وstdlib/PIL لا تنفذ محرك HTML/CSS حقيقيًا؛ المساعدات الطرفية الخالصة (حارس قرص/إطارات سوداء/إثبات صوت MD5) ليست التصيير نفسه، والوردة تملك أصلًا edit.html_report وedit.reencode.
- العمال الموزعون (render-lab): توزيع يحتاج بنية خارجية — النواة محلية فقط.
- محاسبة الأعمال الكاملة (earth-ci-fork: دفاتر، قيود عكس، ضرائب، مخزون، رواتب): تطبيق محاسبة كامل خارج نواة الوردة الإبداعية؛ النواة المنقولة S15/S16/S17.
- مزودو الاستدلال والبحث الخارجيون (think): خدمات خارجية — النواة محلية فقط.
- الأطلس نفسه (kosif-atlas): لم يُنقل كوحدة واحدة؛ الاختيار يعمل على بطاقات صريحة.
- النشر الاختياري (kosif-one): يحتاج إذن نشر صريح لكل حالة.
- Blender/MCP: Blender غير مثبّت — نموذج فقط.
- mafateeh-al-tharwa2 (S28، 2026-12-09): لا فجوة قابلة للنقل — v2 لقطة نشر أقدم (8 التزامات، HEAD fc851866) أضيق من v1 (204 التزامًا)؛ بلا واجهة قارئ زائدة عن v1؛ الباقي Piper/Gemini TTS وخدمات خارجية فقط.

## ملف الحالة (للمتابعة كل 10 دقايق)

`~/workspace/goals/red-rose-and-living-pen-adoption-and-development/hidden_files/white-rose-transfer-state.txt`
— يُحدَّث بعد كل شريحة: المصدر، الشريحة، الملفات، الاختبارات، الهاش، الفجوات المتبقية.
