# المرفقات — تراك تعليم القلم الحي من ملفات ZIP (ATTACHMENTS)

**المصدر:** 12 ملف ZIP أرسلها المالك في 2026-12-03 (10 ملفات 14:16 + ملفان 14:17)، في `workspace/user/files/`.
**الاستخراج:** `~/workspace/living-pen-build/attachments/<zip-name>/` — مادة عمل فقط، لا تُرفع للريبو.
**الدروس:** `~/workspace/living-pen-build/teach/attachments/<slug>.md` — درس واحد لكل ZIP، بصيغة الدروس القياسية (قواعد + معرفة + كود منفَّذ ومُتحقَّق + 10 تمارين + ملاحظة أمانة). كلها بصياغة خاصة، بلا نص منسوخ حرفيًا، بلا كود copyleft مضمَّن، بلا إعادة نشر style packs.
**القواعد المطبَّقة:** قراءة كاملة لكل ملف (شرط القراءة الكاملة)، QA قبل الاحتساب (القواعد معدودة فعلًا، الديمو يعمل exit 0)، أرقام حقيقية، ترخيص موثَّق لكل مصدر.
**الخطوط:** كل خطوط OFL في هذا التراك للاستخدام المحلي فقط — لا تُرفع على الريبو العام أبدًا.
**الصوت:** أدوات الصوت (faceless-shorts voice.py وأي أدوات صوت مشابهة) دراسة/تحليل فقط؛ ريلات الدعاء تستخدم دائمًا صوت الفيديو المرجعي نفسه.

## الجدول

| # | الملف | ما هو | ماذا يكسب القلم | أين يتركّب | الترخيص | الدرس | القواعد / التمارين |
|---|-------|-------|----------------|-----------|---------|-------|-------------------|
| 1 | dua_video_generator.zip | مولّد فيديو دعاء (render.py + خطوط OFL) | بناء ريل دعاء من خطة JOB: تقسيم التوقيت، تراكب نص، تجميع | خط أنابيب الدعاء `~/workspace/red-rose-dua/` — قواعد 32–34 تمنع استبدال بوابة V69 أو قاعدة «لقطات المكتبة فقط» أو قاعدة «صوت المرجع» | الكود بلا ترخيص (لا ملف ترخيص)؛ الخطوط OFL 1.1 | `teach/attachments/dua-video-generator.md` | 36 / 10 |
| 2 | arabic-case-file-documentary-v2.zip | مهارة وثائقي قضية عربية (align_timing / board_engine / sound_bed / vintage_engine / arabic_text) | محاذاة نص عربي مع توقيت، لوحات مشاهد، فرشة صوت، معالجة قديمة (vintage) | المونتاج + توقيت النص العربي | بلا ملف ترخيص | `teach/attachments/arabic-case-file-documentary.md` | 36 / 10 |
| 3 | arabic-ad-fonts.zip | خطا Lalezar + Cairo Variable | محاور الخط المتغير (wght 200–1000، slnt −11–+11)، عدّ الحروف، اختيار خط إعلاني عربي | مكتبة الخطوط المحلية (لا تُرفع للريبو) + التيبوجرافي | OFL 1.1 للخطين | `teach/attachments/arabic-ad-fonts.md` | 36 / 10 |
| 4 | ai-style-atlas-prompts-FULL.zip | أطلس أنماط Futurepedia: ملف نصي واحد، 104,032 سطرًا، 86 نمطًا في 14 عائلة | تصنيف الأنماط (14 عائلة) واختيار النمط حسب الموضوع — بلا نسخ نص الـprompts حرفيًا | اختيار المظهر/الأسلوب للمشاهد والريلز | بلا ترخيص ولا إشعار حقوق معلَن في الملف (العنوان + رابط Futurepedia فقط) | `teach/attachments/ai-style-atlas-prompts.md` | 40 / 10 |
| 5 | cartoon-face-history-shorts-ai-geek.zip | محرك وجه كرتوني بارامتري (engine_25d.py) | وجه بـ7 تعابير من معاملات، رسم وجه كرتوني بالكود | وحدات الوجه/التعبير في المحرك | «Created & Powered by AI Geek» — يُحفَظ شريط النسبة | `teach/attachments/cartoon-face-history-shorts.md` | 36 / 10 |
| 6 | film_project.zip | مشروع فيلم (analyze/render/sheet.py + words.json: 8 أسطر، 49 كلمة) | ربط الكلمات المنطوقة بالتوقيت واللقطات، ورقة فيلم | سير عمل فيديو الكلمات (lyric video) | بلا ملف ترخيص | `teach/attachments/film-project.md` | 36 / 10 |
| 7 | cartoon-short-kit.zip | عدة أفلام كرتونية قصيرة (محرك JS: roman/motion/paint + مثال الجندي) | محرك حركة ورسم JS، بناء مشهد كرتوني قصير | معرفة الحركة/الرسوم المتحركة | مكتبة القلم الأساسية MIT (github.com/mromidev/claude-animated-shorts)؛ العدة نفسها بلا ترخيص معلَن | `teach/attachments/cartoon-short-kit.md` | 36 / 10 |
| 8 | Fares_Motion.zip | لوحة After Effects + مهارة pro-motion (text-animations، overlap-rig) | حركات نص، rig تداخل (overlap) — ملاحظة: آخر تسليم rig يقيس 79.5% مقابل قاعدة 83% المعلَنة في المصدر | معرفة المونتاج/التحرير (حركات النص) | بلا ملف ترخيص | `teach/attachments/fares-motion.md` | 36 / 10 |
| 9 | Cinema_C_V31_SmartMedia_iPhone.zip | سكربت تنزيل Cinema_C + اختبارات + README_AR | تأكيد أداة التنزيل المستخدمة أصلًا (الـ.sh مطابق بايتًا للنسخة قيد الاستخدام، sha256 `e2ab93f0…`) + الاختبارات | أداة التنزيل (TikTok) قيد الاستخدام | بلا ملف ترخيص | `teach/attachments/cinema-c-downloader.md` | 36 / 10 |
| 10 | 498CF5C6-…-faceless-shorts-skill.zip | مهارة faceless-shorts (247 ملفًا: words/voice/estimate/scripts + styles) | خط أنابيب شورتات بلا وجه: تقدير مدة، تقسيم كلمات، أنماط — الصوت دراسة فقط | إنتاج الريلز/الشورتات (التخطيط والتقدير والأنماط) | three.js المضمَّن MIT (vendor/LICENSE-three.txt)؛ المهارة نفسها بلا ملف ترخيص | `teach/attachments/faceless-shorts.md` | 36 / 10 |
| 11 | khaam-styles.zip | مهارة أنماط ريلز/فيديو (looks/beats/captions/voice + 3 kits) | looks + beats + captions + voice للريلز، مع CONTRACT يحكم الخطة (9 beats) | الريلز/المونتاج/التيبوجرافي | مهارة مجانية لـراشد الحازمي (استخدام/نشر في أي مكان بلا نسبة؛ لا تُباع ولا تُنشَر باسم آخر)؛ three.js r187 MIT؛ الخطوط OFL | `teach/attachments/khaam-styles.md` | 36 / 10 |
| 12 | khaam-whatif.zip | عدة أفلام «ماذا لو» (storytelling: core/film/people/places/props) | تخطيط قصة «ماذا لو» (8 beats / 11 لقطة / 272 كلمة / 125.2 ث) | السرد/الأفلام + مسار الروايات والخيال | نفس ترخيص المهارة المجانية (راشد الحازمي)؛ الخطوط BalooBhaijaan2/Kufam/Lalezar OFL 1.1 | `teach/attachments/khaam-whatif.md` | 36 / 10 |
| 13 | maharat-al-dua-v2.zip | محرك إعادة بناء ريل دعاء تلقائي كامل (dua.py + dua_engine: 12 وحدة ~2,972 سطرًا + legacy + playbook + فهرس خطوط 1,076) | قياس اللقطات/الانتقالات، تتبع ECC، ماتينج زمني بمحاذاة المقياس، مطابقة خط بـIoU/SSIM أو مسار vector، اختبار أبيض/أسود، بوابات QA | خط أنابيب الدعاء `~/workspace/red-rose-dua/` — يثبت كمهارة `~/workspace/custom-skills/maharat-al-dua/`؛ يعمل داخل قواعد الـplaybook (بوابة V69، لقطات المكتبة فقط، صوت المرجع) ولا يستبدلها | بلا ملف ترخيص (الكود بلا ترخيص معلَن — استخدام محلي فقط)؛ الخطوط OFL/مجهولة حسب الفهرس | `teach/attachments/maharat-al-dua-v2.md` | 36 / 10 |
| 14 | whiteboard-animation-prompt-v1.zip | مهارة كتابة برومبت فيديو سبورة بيضاء (SKILL.md + plugin.json؛ ملفا references المذكوران مفقودان من الـzip) | برومبت سبورة بيضاء بطوابع زمنية: فكرة بصرية واحدة لكل طابع، أفعال رسم، ترجمة لـdoodles، انضباط لوني | كتابة برومبتات الفيديو التوضيحية + وحدة doodle جديدة في المحرك | بلا ملف ترخيص (استخدام محلي فقط) | `teach/attachments/whiteboard-animation-prompt.md` | 36 / 10 |

## الإجماليات

- **12 درسًا / 436 قاعدة / 120 تمرينًا** (11 درسًا × 36 قاعدة + درس الأطلس 40 قاعدة؛ 12 × 10 تمارين).
- **الدفعة الثانية (2026-12-05): +2 درس / +72 قاعدة / +20 تمرينًا** — maharat-al-dua-v2 (36/10) + whiteboard-animation-prompt (36/10). **الإجمالي المجمَّع: 14 درسًا / 508 قواعد / 140 تمرينًا.**
- **العمال:** 20 عاملًا (12 عامل ZIP + 8 قرّاء مقاطع أطلس + 1 دمج) — كلهم أكملوا؛ لا عامل سقط.
- **الديموهات:** 12 ديمو Python في `teach/attachments/*_demo.py` — كلها exit 0 عند إعادة التشغيل من المنسق (2026-12-03).
- **محظور/غير مقروء:** لا شيء محظور في هذا التراك. استثناءات موثَّقة في ملاحظات الأمانة: `cartoon-short-kit` — ملف stills.jpg (صورة) لم يُقرأ كنص؛ `faceless-shorts` — 12 خطًا + 6 PNG ثنائية فقط (قراءة رأس/ترخيص)؛ `film_project` — ملف song.mp3 صوتي (لم يُنسَخ نصه)؛ الأطلس — boilerplate الـH-helper/SOUND المتكرر قُرئ كاملًا في مدخل واحد لكل مقطع وتحقَّق تطابقه بايتًا بـdiff في المقاطع الأخرى.

## ملاحظات

- لم يُدفَع شيء إلى GitHub من هذا التراك يدويًا — كرون الدفع التلقائي (living-pen-auto-push-5min) يلتقط دروس teach/ الجديدة.
- أمر المالك 14:24 «اقرا الاف الكتب» (DRAWING_THOUSANDS) ليس جزءًا من هذا التراك — هو تراك Wave-10 الموازي.
