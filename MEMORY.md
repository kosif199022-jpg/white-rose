# ذاكرة الوردة البيضاء

اقرأ أحدث قيد أولًا، ثم ارجع إلى الدليل المرتبط بالمهمة. [الدستور](AGENTS.md) · [دليل التشغيل](README.md) · [فهرس القدرات](capabilities.json) · [تاريخ التغييرات](https://github.com/kosif199022-jpg/white-rose/commits/main/)

## 2026-12-18 | تطوير مهارة المالك «الراجل والست» (الطريقة 3، القلم الحي)

**الطلب:** المالك بعت النسخة المحلية 2026-12-18 من المهارة وقال «طور مهارة الراجل والست». الشغل ده مصدر مدروس وتجربة محلية، والمهارة مهارة مالك برّه الحزمة، ومفيش كود منها اتنقل لـ white_rose/.

**أخطاء لقيتها واتصلّحت في engine_v3:**
- الخط: الرندر كان بيكمّل بخط Pillow الافتراضي من غير ما يقول. دلوقتي بيرفع FontMissing ومعاه الأمر اللي يصلّحه.
- أمر make_v3.sh بالـ 3 مدخلات اللي في SKILL.md كان بيفشل.
- مفيش كان فحص إن dur قد طول الصوت. دلوقتي الرندر بيرفض لو الفرق أكتر من فريم.
- الـ bokeh والقلوب والكريدت كانوا بيطلعوا دواير مصمتة، ومنهم دايرة على وش البنت في الديمو القديم. السبب: `ImageDraw` على صورة RGBA بيستبدل البكسل بدل ما يمزج. الحل طبقات شفافة بتتركّب، ومعاه اختبار رجوع اتأكدت إنه بيفشل على الكود القديم.
- البتلات كانت دايمة. بقت اختيارية لكل لقطة.
- شريط الكلام بقى لكل لقطة (فوق أو تحت).
- السطر الطويل بيتقسم لصفين بدل ما يصغر تحت 58 بكسل.
- صيغة README ماكانتش مطابقة للكود.

**إضافات:**
- song_builder.py: الكابشن حرفيًا مع توقيت Whisper، وبيطلّع الكلمات اللي مش متأكد منها.
- `render.py --sheet`: لقطة لكل سطر عشان فحص الوشوش بالعين.

**الدليل:**
- test_v3: 19 اختبار OK (الـ 9 الأصليين عدّوا قبل التعديل).
- ديمو 12 ث، 360 فريم، 1080×1920، verify pass، وPCM MD5 بتاع الصوت مطابق للمصدر.
- اتفرجت على فريم كل ثانية: مفيش دواير، ومفيش سطر على وش.

**الحدود:**
- المحرك مابيشوفش الوشوش، فاختيار الشريط لسه بالعين.
- الخطوط مش جوه الـ zip.

**التسليم:**
- zip v3.1 (sha256 45d654d0cbb8233f) اتبعت للمالك، واتثبّت في ~/.claude/skills.

**الخطوة الجاية:** أول أغنية حقيقية بالطريقة 3.

## 2026-12-16 | رحلة الوردة من رابط GitHub، والمراجعة الذاتية، والأدوات المرافقة، ودمج Sovereign Studio

طلب المالك: أي agent يستلم الرابط يشوف المتطلبات ويفحص الجهاز، وبعدها خريطة ذهنية مختصرة للقدرات، وبعدها «ماذا تريد؟». بعدها خليط قدرات وخطة وستوريبورد متوقع وخريطة، وبعدها موافقة أو تعديل، وفي الآخر التنفيذ. وأضاف بعدها المراجعة والتقييم والنقد الذاتي. وقرر إن المستودعات اللي مش مسموح ندمج قدراتها تبقى أدوات يثبتها الوكيل في البداية.

**التنفيذ:**
- white_rose/journey.py (11 قدرة journey.*) وwhite_rose/journey_cli.py.
- الأمر `python start.py journey`، وأوامره: check وmap وpropose وrevise وapprove وgate وreview.
- docs/JOURNEY.md، وقسم جديد في AGENTS.md والدليل وREADME وCLAUDE.md.

**قواعد الموافقة:**
- المقترح بيتختم ببصمة SHA-256.
- أي تعديل بيعمل نسخة جديدة ويلغي الموافقة القديمة.
- الموافقة لازم تكون كلام المالك نفسه.
- البوابة بتقفل لأي قدرة برا الخطة الموافَق عليها.

**المراجعة الذاتية:**
- journey.self_review بيدّي درجة من 10 وأضعف نقطة وpre-mortem.
- journey.final_review بيطلب دليل لكل سؤال ناقد، وقياس الناتج، ونقد ذاتي قبل التسليم.

**مشاكل كشفتها المراجعة الذاتية أول ما اشتغلت** (اتصلحت كلها، وكل واحدة ليها اختبار رجوع):
- برنامج اختياري ناقص كان بيوقف مجموعة كاملة (dot أوقف كل think.*). بقى الفحص على كود القدرة نفسها.
- طلب «فيلم 3D» طلع من غير مرحلة 3D. بقى كل نوع ناتج مطلوب ليه مرحلة، وfilm.blender_connect أول مرحلة الـ 3D.
- خليط ريل الدعاء كان 50 قدرة. بقى 3 لكل مرحلة، والباقي بدائل.
- اتضح إن audit.* مراجعة حسابات، فاتفصلت في فرع «المراجعة والمحاسبة» بعيد عن الإعلام.

**الأدوات المرافقة:**
- tools/COMPANION_REPOS.json فيه 6 مستودعات مثبتة على commit محدد (3 start و3 on_demand)، ومعاه tools/install_companions.py.
- اتجرب المثبّت هنا وثبّت التلاتة الأساسيين في 11 ثانية.

**مهارات المالك الخمسة** (الراجل والست، مهارات الدعاء V27، Maven Map v2، Maven Craft، Cinema Skill):
- اتسجلت في skills/owner/OWNER_SKILLS.json، وملفاتها ماترفعتش لأن فيها خطوط ووسائط وحقوق.
- اتنسخت في ~/.claude/skills بجلسة السحابة.
- من الراجل والست وصل SKILL.md بس، من غير المحركات.

**Sovereign Studio** (ملف المالك 15ff011a): اتدمج كما هو، مع تقوية أمان الخادم والرندر (docs/SOVEREIGN-STUDIO-MERGE.md). العدد 419 ← 435 ← 446، واتحدّث في 174 ملف اختبار.

**ملحوظة اتقالت للمالك في المحادثة:** golden-dragon-alloy-private عام على GitHub، وفيه ذاكرة خاصة ومهارات Maven ممنوعة من النشر. ماتغيّرش فيه حاجة لحد ما يقرر.

**الحدود:**
- كل القدرات لسه implemented_unverified.
- الستوريبورد تخطيط متوقع، مش ناتج.
- فحص البرامج الناقصة تقدير من الكود.

**الخطوة الجاية:** أول طلب إنتاج حقيقي بالرحلة كلها.

## 2026-12-16 | تثبيت مهارات المالك التسع الخارجية وقدرة design.slop_audit

وافق المالك: «ثبتها كلها وطور بها الوردة البيضاء». حُددت تسع مهارات من لقطة شاشته (10-12 مقطوعة ولم تُثبت): Impeccable وUnslop وHallmark وUI UX Pro Max وHyperFrames وArchify وCloudflare Security Audit وMatt Pocock وSuperpowers، بتراخيص MIT وApache-2.0 وCC BY 4.0. ثُبتت 67 مهارة في ~/.claude/skills بجلسة السحابة (مؤقتة)، ومعها الرخصة الأصلية؛ code-review لمات بوكوك ثُبتت باسم matt-code-review لتعارضها مع الأمر المدمج. لم يُشغَّل أي سكربت منها. أُضيف skills/external/EXTERNAL_SKILLS.json مثبتًا بالالتزامات وtools/install_external_skills.py (جُرّب على 3 مهارات من الالتزامات المثبتة) وskills/external/README.md يربط كل مهارة باستخدامها في الوردة.
تطوير أصلي: design.slop_audit (419) يعيد صياغة قائمة علامات unslop كفحص حتمي لنص HTML/CSS/Tailwind بالسطر والإصلاح، مع قواعد العربية وRTL (dir/lang، التتبع، الخصائص الفيزيائية، الترقيم اللاتيني، خلط الأرقام، الكلام الدعائي العربي)، ويُرجع نسبة الفضل المطلوبة بالرخصة. 5 اختبارات نجحت بعد إصلاح خطأين كشفتهما: نمط التتبع العربي، و\d في بايثون يطابق الأرقام الهندية.
الاختبارات الشاملة: 475 ملفًا؛ 9 فشلت وهي تفشل بنفسها على الأساس 882ef2c (smoke_v04 وdemostudio وfilm_render وfont_qa وnoteforge وopenscreen وreadback وrecordly وreel_render)؛ 16 فشلت فقط أثناء نافذة تغيير العدد ونجحت عند الإعادة؛ test_ai_packaging يحتاج نسخة نظيفة وأعيد بعد الالتزام.

## 2026-12-16 | تفكيك كل ملفات القلم الحي وست قدرات جديدة واطلب أكبر

فُك الأرشيف كاملًا على Linux: تحققت بصمات 5,381/5,381 ملفًا. أضيف tools/decompose_living_pen.py: تحليل ثابت لكل ملف (AST لبايثون وتعبيرات منتظمة لجافاسكريبت وعناوين Markdown فقط، بلا تشغيل ولا نص كتب)، ودور ومجال وأقرب قدرات الوردة بحكم covered/partial/gap. النتيجة في docs/living-pen-decomposition: 1,560 وحدة كود، 18,791 دالة، 784 صنفًا، 191 أمر CLI، 0 أخطاء تحليل؛ covered 857 وpartial 1,504 وgap 932 وnot_applicable 2,088. الحكم تقدير لفظي للترتيب وليس إثبات تطابق سلوك.
أعيد تنفيذ ست قدرات من أعلى الفجوات (412 ← 418): look.optics_fresnel وvisual.wet_reflection وvisual.lamp_glow (مصدر optics.py ec8f3320…)، motion.acting_beats (disney_acting.py 110d30e2…)، visual.spectral_grain (numerics.py 91bd09b9…، تحتاج NumPy)، film.constellation_timeline (من محرك pen dua-constellation في الوردة الحمراء). 11 اختبارًا في tests/test_living_pen_gaps_v1.py نجحت؛ أحدها كشف أن العين كانت تتحرك بعد فتح الجفن فأُصلح (المخفي 0.50 ← 0.84). حُدث العدد الثابت في 174 ملف اختبار.
من دليل «خلّ Claude يشتغل عنك» (خام) أضيفت skills/ask-bigger/SKILL.md وسطر في CLAUDE.md. الاختبارات الشاملة كانت جارية عند الحفظ: 72 نجحت وفشل smoke_v04 وtest_ai_packaging ولم تُقارن بعد بالأساس 882ef2c. لم تُثبت مهارات خارجية. الخطوة التالية: إكمال المقارنة بالأساس، ودراسة لستة المهارات الـ12 التي أرسلها المالك.

## 2026-12-13 | استيعاب قدرات الرسم والحركة من القلم الحي

راجعت سبع وحدات من الأرشيف المتحقق منه، وقارنت التشريح والمنظور والألوان وبناء الشخصية بالسجل الحالي فوجدت لها وظائف أصلية مسبقة ولم أكررها. أعدت تنفيذ ثلاث قدرات مستقلة: visual.action_line (خط C/S وقياس الانحناء وإخراج SVG)، motion.area_preserving_squash (حفظ المساحة ثنائية الأبعاد وتحريك ملامح الشكل)، visual.value_sphere (رسم PNG بإضاءة محسوبة قبل اللون). سُجلت في النواة والمخطط والفهرس، 408 ← 411، لا قدرات مفقودة. نجحت 5 اختبارات جديدة و43 من drawing_craft وثلاثة مسارات تخطيط. أنتجت محليًا SVG مرتين وGIF من 25 عينة حركة وPNG للكرة؛ خطأ المساحة النسبي الأقصى 2.22e-16، ومدى الإضاءة 0.819988. الأدلة وبصمات المصدر: docs/LIVING-PEN-DRAWING-DYNAMICS.md. لا نسخ للكتب أو استيراد للنواة القديمة؛ لا ادعاء بدمج كامل لكل الملفات. ما زال فحص التداخل الظلي والظل الساقط والقدرات الأخرى مطلوبًا، ولم أعد مجموعة الاختبارات الشاملة أو بناء التوزيع.

## 2026-12-13 | إصلاح إخراج UTF-8 على Windows أثناء الدمج

فشل اختبار حزمة التوزيع أولًا بسبب تغيير الالتزام أثناء المقارنة، فأعيد على eccd8a6f دون تعديلات: نجحت مقارنة بصمتي الأرشيف وفحص المحتويات، ثم فشل install.py في طباعة المثال العربي إلى pipe بترميز cp1252. أُعيد نفس الخطأ على main الأصلي 17e0e418. أُصلح إخراج install.py وCLI إلى UTF-8 وأضيف اختبار subprocess صريح بترميز cp1252؛ نجح الاختبار على جهاز المالك. لم يعد بعد اختبار الحزمة الكاملة بعد هذا الإصلاح.

## 2026-12-13 | تسجيل الالتقاط المحلي داخل نواة الوردة البيضاء

سُجلت القدرة `render.local_html_capture` في النواة والفهرس (407 ← 408). التنفيذ مستقل من كود الوردة، يطلب موافقة صريحة وبصمة SHA-256 للمصدر المحلي الموثوق، ومجلد إخراج جديد، ويمنع الطلبات الشبكية في سياق المتصفح، ولا يثبت أدوات أو يرفع ملفات. ليس صندوقًا آمنًا لـ HTML غير موثوق. شُغل على Windows بمتصفح محلي وPlaywright وFFmpeg، ونجحت اختبارات القدرة الستة بما فيها تكرار ستة إطارات مختلفة وفيديو متطابق البصمة. حُدث العدد الثابت في 173 ملف اختبار دون تعديل بصمات الصور المرجعية. اختبارات framecap وframeclock وshowreel: 80 من 83 نجحت؛ الفشل الثلاثة نفسها موجودة في النسخة الأساسية 17e0e418 وبالبصمات ذاتها مع Pillow 13.0.0، ولم تُخفَ أو تُعدَّل. دلتا run350 تعالج منع إنشاء مجلد figures عند استيراد مثال رسم، ولا تُنفذ حزمة القلم القديمة داخل النواة. الدمج يخص هذه القدرة وتدقيق النقل، ولا يعني فهم أو تشغيل كل ملف أو استعادة كل مستبعد.

## 2026-12-13 | تحقق فعلي من نقل القلم الحي واستعادة التقاط الإطارات

على جهاز Windows للمالك فُك الأرشيف الحقيقي من main عند 17e0e418، وتحققت بصمات 5,381/5,381 ملفًا. 1,434 تحليل AST و2,094 فهرسة نصية و738 بنية JSON و1,115 تحتاج مراجعة أخرى؛ لا ادعاء بفهم دلالي شامل. دلتا run350 ملفان لم يطبقا، وعشرة عناصر إضافية (سبعة pyc وثلاثة وثائق نقل) لم تستخرج. فُحصت 118 مستبعدة: 47 مرشحة و17 تشابه اسم و52 لم توجد في نطاق البحث و2 تطابقا مع خط منقول. 162/162 من مراسي Faceless Shorts تطابقت، وحُفظت 8 مرشحات محليًا؛ لم تُنشر الأكواد الأصلية لعدم وضوح ترخيص إعادة التوزيع. أُعيد تنفيذ التقاط HTML محلي مستقل في tools/capture_local_html.py؛ 6 إطارات مختلفة وفيديو MP4 متطابق البصمة بتكرار التشغيل، ونجح اختباران. [الدليل والحدود](docs/LIVING-PEN-RECOVERY-2026-12-13.md). لا دمج للنواة أو حذف؛ تسجيل القدرة والاختبارات الشاملة بعد مراجعة الواجهات والحقوق.

## 2026-12-13 | جرد أرشيف القلم الحي قبل الدمج

تحققت عبر GitHub من وجود أربع قطع للأرشيف (66,730,556 بايت)، وفهرست TRANSFER-MANIFEST.json كاملاً: 5,381 ملفاً منقولاً (engine 2,408؛ teach 1,564؛ skill 25؛ program 172؛ build 1,212)، و5,086 مستبعداً. لم أقرأ محتويات الأرشيف الثنائية أو أتحقق من بصماتها مباشرة؛ جهاز Windows المتصل غير متاح. أضفت tools/audit_living_pen_transfer.py على فرع integration/living-pen-audit-20261213 لفك الملفات المطابقة للبصمة في مجلد مراجعة مستقل وفهرسة بنية Python والنصوص وJSON وحصر دلتا run350 دون تطبيقها. لم أشغل الأداة على الأرشيف الحقيقي ولم أدمج النواة أو أحذف المصدر. الخطوة التالية اختبار الأداة، فحص كل وحدة ودروسها وحقوقها، مقارنة سجل القدرات وإعادة تنفيذ الفجوات وفق الدستور ثم اختبار الإنتاج.

## 2026-12-13 | آخر نجمة — فيلم ثلاثي الأبعاد مدته 180 ثانية

أنتجت في بيئة Linux فيلمًا مستقلًا من 36 لقطة، مدة كل منها خمس ثوانٍ. رسمت البطل والوشاح والتنين والحوت والأسد بأشكال هندسية ثلاثية الأبعاد في C++ وOpenMP مع حساب العمق والإضاءة والظلال وحركة المفاصل والكاميرا. صححت اتجاه السطح ومشكلة حجب الصخور للمشهد الأخير. ألّفت الموسيقى عبر Python وFluidSynth وTimGM6mb وصممت أصوات الموج والزئير باستخدام NumPy وSciPy. أضفت الحوار العربي المكتوب عبر libass وخطوط Noto ومزجت الصوت وصدّرت H.264 وAAC عبر FFmpeg. لا دبلجة ولا مطابقة دقيقة للوجه. النتيجة كرتونية مبسطة.

فككت ترميز النسختين بالكامل وفحصت عينات بصرية. 4320 إطارًا لكل نسخة بسرعة 24 إطارًا في الثانية. لم يرصد freezedetect توقفًا عند عتبة ‎-55 dB لمدة 0.6 ثانية. الأصل Dawn.mp4 بمقاس 1024×512 ونسخة الهاتف Dawn-Mobile.mp4 بمقاس 768×384. أعددت Dawn-Source.zip لإعادة البناء باستخدام sh render.sh. تعذر حفظ الملفات في المساحة الدائمة لامتلائها، والتسليم بروابط الجلسة. لم أرفع الوسائط للمستودع.

## 2026-12-13 | تشغيل حلبة المواجهات على Windows

أعدت بناء مشروع Blender على جهاز المالك بعد طلبه الصريح. استخدمت Blender 5.2.3 وPython 3.12.10 وبيئة محلية وFFmpeg. تحت WhiteRose/Arena3D توجد صفحة Studio.html واختصار سطح المكتب ومجلد seq وArena-3D.blend وثلاث صور عكسية. اجتاز ملف المشهد اختبار 829 مجسمًا وثماني عظام. لم أنقل صورة المستخدم أو الإطارات إلى المستودع.

شغلت محليًا Test-Tools.cmd. حُل خطأ عنوان مستودع Tonyu2 باستخدام package-lock المثبت وتجهيز npm ci. تم تنزيل Pyxel 3.0.6 وHSP 3.7 ونسخ المشروع من Nadesiko وTonyu2 وRuby 4 WASI وتشغيل Ruby الأصلي وmruby. كانت بعض المشغلات متاحة أيضًا في ملفات القلم الحي. ثبّتُّ مكونات pMetaPost وupMetaPost في مجلد معزول بعد فحص SHA512 من فهرس TeX Live وضبط MPINPUTS للعمل محليًا. نجحت ست بصمات بعد توحيد نهايات الأسطر وبقي اختلاف Pyxel بحد أقصى 2.98023224e-8. استخرج HSP توقيت 49 و133 و217. نجح تصدير عينة Effekseer وملف MIDI تجريبي باستخدام Sakura MML 0.2.2 وفحص 10 خطوط محلية. لم تدخل عينتا Effekseer وMIDI في النسخة النهائية. فُك Dolittle وفُحص مدخله بلا تشغيل تفاعلي. OpenToonz 1.8 موجود وفشل اختبار PNG عبر tconverter. Siv3D مصدر فقط. لا تعميم على قائمة المئة.

اكتمل الرندر في 14 دقيقة و14 ثانية تقريبًا على المعالج. نجح اختبار التتابع وفك الترميز ومراجعة لوحة العينات. 252 إطارًا 24fps بدقة 768×432 ومدة 10.5 ثانية وفروق البداية والنهاية صفر. بصمة الفيديو على Windows هي ea8e9f0b382370420cc8428546aebc7646f9992c4b2ef14c27b985a267fcb2c6. تقارير audit.json وverified.json محلية.

## 2026-12-13 | حلبة ثلاثية الأبعاد فعلية

[مصدر إعادة البناء](skills/motion-mesh-director/scripts/arena3d/) عند 98401f357d66a0bf8d4fe412ea7b4b2c9906a302. طلب المالك مجسمات وحركة فعلية بدل صور النسخة الرابعة. بنيت مجسمات أصلية مبسطة في Blender 4.3.2 دون خامات صور. في Arena-3D.blend ثلاث كاميرات و829 كائن Mesh وثماني عظام للأطراف. اختبرت تغير مواقع نهايات العظام وأعدت فتح الملف. عدلت نقطة الضربة والوشاح والكاميرا بعد معاينة ثمانية إطارات. أضفت 44 إطارًا بديلًا لقفز الحوت واقتراب الأسد. رندرت من زاوية معاكسة 49 و133 و217. الحركات بمفاتيح وتحكم هندسي، وليست محاكاة كاملة للتصادم. الوجه كرتوني تقريبي. Cycles على المعالج بأربع عينات، لم يتوفر OpenImageDenoise فاستخدمت ترشيح OpenCV، مع بقاء بعض الحبيبات.

اختبرت Nadesiko وTonyu2 وRuby 4 WASI وPyxel وpMetaPost وupMetaPost في إعادة توليد منحنيات طرد من السما مع TypeScript. تطابقت سبع بصمات. استخدمت Pyxel لتعديل ضجيج الأمواج في الفيلم الجديد وأصلحت استدعاء exp قبل تهيئته. لم أثبت كل التطبيقات اليابانية. نجح فحص الفيلم 252 إطارًا و24fps و768×432 وصوت ‎−16 LUFS وفروق أطراف صفر. SHA256 5a77f9fdda328e2b8c2b9c5cdd491cf570c4a8f97571ae69fe4f55af36d62d60. حُفظت لوحة مقارنة صغيرة فقط لحد السعة وأتيحت الملفات الأصلية مباشرة. الخطوة التالية تحسين الوجه وتثبيت القدم وقت الارتكاز وزيادة عينات الرندر.

## 2026-12-13 | المواجهات الثلاث — Motion Mesh Director V4

[المصدر والدليل](skills/motion-mesh-director/SKILL.md). طورت حزمة المالك motion-mesh-director-v3.zip ببصمة SHA256 335dd1e48d286bf29477094bf7e2931d9964fbea1730d0bb5c67b09b71b7a9fe. راجعت تقرير V6 ودليل الزئير وفهرس الأدوات وعنوان مختبر اليابان، ولم أشغّل أدواته المئة. أنشأت لوحتين بمرجع صاحب الصورة وتحققت من نشر 25 ملفًا نصيًا فقط بمقارنة المحتوى. ثماني لقطات باستعمال C++17 وشبكة عمق وFABRIK للمرفق وPython للتوقيت والشرر وSciPy للصوت. تحكم يدوي بنقاط التأثير في الإطارات 66 و146 و218. التنين ثم الحوت ثم الأسد. تحريك 2.5D محدود بالرسومات، بلا هيكل مجسم أو إثبات تماس تشريحي. لا ترفع الصور أو الفيلم مع الكود.

نجحت 60 تجربة منها أربع جديدة. فشل أول فحص لوسوم BT.709 وارتفعت ذروة الصوت، فعدلت x264 وطبقت loudnorm وأعدت الرندر. راجعت لوحة زمنية ونجح الفحص النهائي للقطات السبع الفاصلة والتزامن و10 عينات مع إعادة ترتيب الرسم. أقصى وميض مرصود مرتان في ثانية. Trials.mp4 بدقة 1280×640 ومعدل 24، 288 إطارًا و12 ثانية، ‎−16.1 LUFS وبصمة c787eb9557ee59b2d447c8ec3bf17608a3a50ce4c0fb1d315016c9e0568c37bf. نسخة 960×480 بنفس بصمة AAC. تعذّر حفظهما الدائم لضيق السعة، فوفرت رابطين مباشرين وحفظت معاينة 480×240. التطوير التالي رسم أوضاع تحضيرية إضافية لكل خصم وعزل أطرافه.

## 2026-12-12 | طرد من السما V6 — رحلة الفراشات

[دليل التشغيل والمصدر](skills/stormbound-v6/motion-v6/README_AR.md). استعدت حزمة V5 وثبتُّ التبعيات في بيئة منفصلة وتحققت من سبع بصمات للحركة. أبقيت تحريك الشخصية بشبكة عمق 2.5D وTonyu2 وNadesiko وRuby عبر WASI وPyxel وMetaPost وTypeScript. أضفت خامة خلفية للشخصية والكوخ ووسعت المشهد بعد تماس النجمة مع الكف. يحسب Java 21 عدد 3024 عينة لـ21 فراشة. Lua يرسم منحنيات الأجنحة وC يحرك الماء وTcl يوجه الكاميرا وPerl يوزع 14 نغمة. تتولى Python وC++ وFFmpeg التركيب والرندر والصوت.

استخدمت من التنين الذهبي 3e878f3d9bfc دالة terms لفهرسة ثماني لقطات ومن الوردة الحمراء verify_media. من القلم الحي 0d07facd754c اختبرت البصريات والمطر واستخدمت سرعات 470 قطرة والانعكاس والتوهين والهالة والتموجات. حسبت التوهين بقيم منفردة. راجعت الاستمرارية واستخدمت الرذاذ وفحوص التتابع والتسليم بالوردة البيضاء 1efd13c85cf7. عاينت 15 إطارًا ثم رندرت 528 إطارًا في 22 ثانية بمعدل 24 ودقة 1920×1080. راجعت لوحة كل ثانية ووهج فتح الصندوق 128–137 الذي سجّل الفحص طرفيه 130 و135. صححت الصوت من ‎−17.42 إلى ‎−15.98 LUFS بكسب 1.42 ديسيبل مع اختيار WAV صراحة. الذروة ‎−2.43 dBTP وفروق البداية والنهاية صفر. نجح فك الترميز وفحص التسليم. بصمة StarParcel-V6.mp4 هي 7d0f19ecfed20246045efd9cce0c990070bee0d937c36eed80bbe5505f104d4e.

أنشأت أيضًا StarParcel-V6-Mobile.mp4 بحجم 7598538 بايت ودقة 1280×720 مع الاحتفاظ بالصوت، وفحصت فك ترميزها كاملًا. حفظت النسخة الخفيفة والأرشيف، وتبقى نسخة Full HD للتحميل المباشر بسبب حد المساحة.

اختبرت سلامة StarParcel-V6-Motion.zip ذات 56 ملفًا وأعدت إخراج 15 عينة بعد الفك. الصور والجداول والتقارير في الأرشيف الخاص. الكود ودليل المتطلبات في المستودع. لا يتضمن الأرشيف المترجمات أو وحدات الفحص الخاصة. الخطوة القادمة فصل مفاصل الأصابع وقياس انزلاق الجسم عن القبضة مع مرجع ثانٍ.

## 2026-12-12 | فحص انزلاق الجسم عن نقطة الإمساك

أعدت بناء فكرة الفحص إطارًا بإطار من `white_rose/frame_clearance.py` لمراجعة
حماية القبضة على طرد أو نجمة متحركة. [الدليل](docs/CONTACT-TRACK.md).
نجحت ثلاثة اختبارات. قيست العلامات بعد فك مقطعين اصطناعيين FFV1، 72 إطارًا
لكل مقطع. التماس السليم بلا انحراف؛ ظهر الانزلاق المقصود بقدر 6 بكسلات
في الإطارات 27–31 فقط. الأداة تقرأ قياسات معلنة ولا تتعقب اليد تلقائيًا.
الخطوة التالية تصدير نقاط القبضة من محرك الشخصية في مشروع إنتاج.

## 2026-12-12 | حفظ الفصول والترجمة مع استبدال لقطة

وصلت مسار استبدال الإطارات في طلب 152 بسلوك حفظ علامات الفصول من
`white_rose/production_chapters.py`. أفشل الاختبار الأول الإخراج الذي
أهمل مسار الترجمة؛ ثم اتضح أن منع كل خرائط البيانات الوصفية حذف عناوين
الفصول. أصبح منع البيانات الوصفية العامة منفصلًا عن حفظ المسارات والفصول.

نجحت ثلاثة اختبارات. استُبدلت لقطة الزئير في نسخة اختبار من Stormbound
بطول 420 إطارًا مع تحقق النص العربي المشكول وتوقيت عرضه وعنوانَي الفصلين
وبصمة الصوت وتوقيت حُزمه. الاقتباس الاختباري محلي ولم تُرفع أية وسائط.
الترجمة المضمنة MP4 mov_text فقط؛ لم تُختبر ترجمة bitmap أو HDR.

## 2026-12-12 | استبدال لقطة مرندرة مع تثبيت الصوت

أعدت رندر لقطة الزئير من خامة RGBA على شبكة إسقاط 2.5D أصلية، بمسار رقبة
محسوب فعليًا في Nadesiko3، وفك وكاميرا في JavaScript، وتصنيع صورة C++
وتلوين وتركيب في Python/OpenCV. استُخدمت عينات المطر وTonyu2 المعدة سابقًا،
ولم تُعد بقية اللقطات من المصدر. لم يُستخدم نموذج ثلاثي الأبعاد كامل.

حُوّلت خطوة تركيب الفريمات إلى [أداة مستقلة](docs/SHOT-SPLICE.md). نجح
اختبارا رجوع وتجربة كاملة: استبدال الإطارات 96–187، فك 420 إطارًا 1080p
عند 48 إطارًا/ث، وتطابقت بصمة AAC ومواعيد الحزم. الأداة لا تغيّر طول اللقطة
ولا تعيد توليد الصوت. الملفات الإعلامية لم تدخل المستودع؛ نجح أيضًا فحص مصغّر
بمعدل ‎24000/1001‎ مع تطابق الصوت.

## 2026-12-12 | طرد من السما V5 — استقرار النجمة على الكف

[المصدر](skills/stormbound-v6/motion-v5/README_AR.md). المخرجات الخاصة بالمالك StarParcel-V5.mp4 وStarParcel-V5-Motion.zip. راجعت إصدارات التثبيت المتاحة وتحققت من رأس Tonyu2 عند 37555ff3. استخدمت Ruby 4.0.0 عبر WASI لنابض المعصم وتأخر الإبهام، TypeScript 7.0.2 للسقوط والارتداد، Nadesiko 3.8.12 لميل الرأس، Tonyu2 للكعب والصدر، Pyxel 3.0.6 للتنفس، pMetaPost وupMetaPost للقدم والرفع. زدت حركة القبضة والركبة، وأضفت خامة سابعة وتفاعلًا ضوئيًا يراعي لون البشرة. التماس المبرمج عند 342 و354 و360. تبقى الشخصية شبكة 2.5D والأصابع تتحرك كمناطق.

عالجت تعارض اسم frames في TypeScript بتسميته poses. استبدلت tmp التابعة للمترجم بالإصدار 0.2.7 بعد تحذيرات حزم قديمة. ثبّتُّ التبعيات من حزمة الـ38 ملفًا المفكوكة في بيئة افتراضية جديدة واختبرت 28 إطارًا من المصدر. نجح pip check وتطابقت بصمات الحركة السبع. فحصت 20 عينة مرئية و384 إطارًا 1920×1080 بمعدل 24 عبر OpenCV 5.1 وFFmpeg. مدة الفيلم 16 ثانية، فرق طرفي الصوت صفر. البصمة 7a45ae497e642dc65a73322a04e1c9f84d5041ef4e07af7e706dc51e56eb23fc. التالي فصل الأصابع وتعدد زوايا الحذاء.

## 2026-12-12 | طرد من السما V4 وحركة الشخصية

[مصادر الحركة](skills/stormbound-v6/motion-v4/README_AR.md) — احتفظ المالك بالخامات والبيانات في StarParcel-V4-Motion.zip. توليد خلفية فارغة ثم فصل الساقين والجزء العلوي إلى ثلاث شبكات بملامسة ماء وإسقاط منظور. خطوات عند 0 و12 و24 و36. حركة الرقبة والجفون والصندوق والفك، مع رذاذ White Rose وصوت خطوات. لكل ساق خامة واحدة واليدان مع الصندوق، دون تحريك أصابع مستقل.

بتوجيه المالك نُزّلت المشغلات الناقصة محليًا. رفض سجل npm اسم Tonyu2 بخطأ 404 فثبتنا أرشيف المصدر 37555ff3 من GitHub. نجح تشغيله للورك والكتف وNadesiko 3.8.12 للرقبة وRuby 3.3.3 عبر WASI للفك وPyxel 3.0.6 للتنفس. عمل pmpost وupmpost عبر -ini وتعريف delimiters بعد تعذر plain. اختلفت بدايةً بصمة micro.json، فأصلحنا البذرة بـnseed(42) وأعدنا التوليد والرندر. تطابقت بصمات المنحنيات الستة. يلزم إعادة تثبيت التبعيات في بيئة جديدة لإعادة حساب المنحنيات فقط.

OpenCV 4.11.0 وFFmpeg فحصا 312 إطارًا و13 ثانية عند 24 إطارًا بالثانية و1920×1080. الفرق عند طرفي الصوت والصورة صفر وأقل فرق متوسط بين الإطارات المصغرة المتجاورة 1.662. تمت مراجعة عينات للمشي والرمش. التالي تنويع وضعيات الحذاء وتفصيل قبضات اليدين. لم نختبر إعادة بناء زئير التنين في هذه المهمة.

## 2026-12-12 | مهارة Stormbound V6 وطرد من السما V3

أضفت [المهارة ومصدرها](skills/stormbound-v6/SKILL.md) ودليل الأدوات والتشغيل وفحص الجهاز وخطة تطوير بثماني مراحل. الحزمة الكاملة الخاصة بالمالك تتضمن ملفات الصور والفيديو ونتائج V4–V6. بصمة ZIP هي f056c67753b3f004e632ae4e42f08631febd50489dd78015a5160d3495cee52e. طابقت بصمة الفيلم الأصلي وفحصت 420 إطارًا واستخرجت 92 إطارًا. غياب OpenCV منع تجربة إعادة بناء الزئير من الكود. اللقطات الأخرى والصوت مدمجة فقط.

طبقت التغطية والتقريب الهادئ عبر ست صور جديدة وشبكة عمق C++ ونجمة مجسمة ومطر وموسيقى حسابية. أصلحت معالجة مسارات النقطة الواحدة وعدّلت تأطير الرأس. استُخدمت 226 ضربة مخزنة من 16 لغة. فحصت فيديو المثال 1920×1080 و312 إطارًا عند 24 إطارًا في الثانية. الوجه محدود الحركة. الأولوية التالية إعادة بناء الزئير في بيئة OpenCV والتحقق من القطعين.

## 2026-12-12 | طرد من السما V2

راجعت [مرجع First Rain](https://github.com/drkhaledalrefay-coder/code-animation-film-skill/tree/main/examples/first-rain) وشغلت موجز الإخراج المحلي. استخدمت Blender 4.3.2 مباشرة بعد فحصه. بنيت صندوقًا بغطاء مفصلي ونجمة مجسمة ملتفة وإضاءة متحركة وكاميرا تتقدم. فشل OpenImageDenoise في هذه النسخة، فأعدت Cycles بثماني عينات بلا إزالة تشويش، 96 إطار RGBA بقياس 450×800 من الثانية 3 إلى 7. تظهر حبيبات على الشريط. الشخصية ثنائية الأبعاد.
اختبرت 23 عاملًا بالبذرة 31. أنتجت المسارات الستة عشر الناجحة المذكورة في سجل SQLite أدناه 226 مسارًا استُخدمت لحركة الضوء. تعذر Ruby وRust وPHP وFortran وGo وFennel وNadesiko. جمعت Python وFFmpeg الفيديو 720×1280 مع موسيقى مولدة. راجعت 24 عينة. قرأ temporal_review الإطارات الـ288 بلا تحذير تجمد وقيست الأطراف من 0 إلى 12 ثانية للمسارين. سلمت حزمة المصدر للمستخدم وحده. التالي تحسين تقاطع الشريط وتحريك مفاصل الشخصية.

## 2026-12-12 | طرد من السما

جرّبت موشن جرافيك بشخصية من لوحة المستخدم. شغلت direct.production_brief، وتعذرت مكتبة الدروس. اعتمدت coverage للقطة واسعة ثم رد فعل قريب، وcontinuity-cut لاستمرار وضع الطرد. ركبت وضعيات ثابتة مع نجمة ومسارات ضوء ومدينة متعددة الطبقات وموسيقى مولدة حسابيًا في Python، وصدرت عبر FFmpeg. راجعت عينات كل ثانية وعدّلت قص الكتفين. فحص temporal_review باللون قرأ 288 إطارًا بلا تنبيه تجمد، وتطابقت أطراف الصوت والصورة من 0 إلى 12 ثانية. StarParcel.mp4 رأسي 720×1280 عند 24 إطارًا/ث. الخطوة التالية تحريك مفاصل الشخصية بدل تبديل الوضعيات. لم تُرفع الوسائط للمستودع.

## 2026-12-12 | تشغيل المطر من SQLite المدمج ومطابقة 16 مسارًا

**آخر حالة محلية** نجح 16 من 23 بعد التعديل، مقابل 15 قبل التعديل. المتبقي Ruby وRust وFortran وPHP غير مكتشفة، وGo لم ينجح في تعريف المترجم، وFennel وNadesiko دون إعداد اختياري. لا ينطبق هذا العدد على كل بيئة.

- [التنفيذ](https://github.com/kosif199022-jpg/white-rose/commit/4cfcedf1b9dd3db3949eccedab704e6ae0827444) يفضّل برنامج sqlite3 ويحترم المسار الصريح. عند غيابه يستخدم مكتبة SQLite المدمجة في Python لتشغيل قالب المطر المحدد بالبصمة في الذاكرة للقراءة فقط. لا تثبيت. [التوثيق](docs/LANGUAGES.md).
- نجحت [خمسة اختبارات](tests/test_embedded_rain.py) تشمل أولوية المشغّل، والمسار الخاطئ، وغياب المكتبة، ورفض قالب مختلف، ومقارنة المرجع وتكرار البذرة وتغييرها. التحقق محلي على وحدات معزولة، ولم تُشغّل حزمة اختبارات المستودع كاملة.
- فشلت المقارنة الأولى لبذرة 31 لأن فحص اللغات يستخدم 180×320 وبصمة الضربات تتأثر بالمقاس. اختبرت عدة أبعاد ووجدت المطابقة عند 480×270. أبقيت البصمة المرجعية وأصلحت مدخل الاختبار. شغّلت كل لغة ناجحة منفردة في `languages.layers` بمقاس 480×270 والبذرة المسجلة لكل عامل. تطابقت جميع بصمات الضربات الست عشرة مع Stormbound V4. لم أعد إنتاج الفيلم كاملًا.

<details><summary>مرجع إعادة المقارنة عند 480×270</summary>

| العامل | البذرة | SHA-256 المطابق |
|---|---:|---|
| javascript | 31 | `1bc67ad0094e759216cc64f5b8a22b76f9c61010c2ce4bb0b941b705d7bc4dc5` |
| c | 31 | `ec6b4553b93621499a52346ddcaf215962d723eb5dbc1f7b7ae6e93425343980` |
| cpp | 31 | `4f363e9b3a16105c74ab3e4ed028fbf63f54a6c62f5ee041cbc39bb61ae312f4` |
| perl | 31 | `df2697a120a2d073cea7795ce1fd2a4d0e37dbb21bdbc6fc9f7a911f9275f9b4` |
| tcl | 31 | `eefc6b30bc8fd36c1deeab4b9f1b6817bfc1ad7867b2e393678d7983092765d4` |
| bash | 31 | `3321d9652111cb4acea57145ca2e334cc5513c9b854d539b32b0fe17ffe0cef9` |
| awk | 31 | `3345db2668a5819623888d9ae134786574d48505d745329d2b993824e4693dc0` |
| java | 31 | `7eb3a11d5978a2dc27bfa114e905ceade3fc186a2a9ed7e79ee8e8d6cb890b06` |
| python | 31 | `add8f53ae57860b6c13653603978059dc4d76ad83a098e732330858f0f0f6d0c` |
| jq | 31 | `06f879c9030cabc06b0feac39cc20c900ea5b1f339784948d263b146c2100333` |
| typescript | 31 | `586269100a0493fdef06821995dc8ca9be726d9ac6fa9ed597d44943cb275a2a` |
| lua | 31 | `fd280deedbe5a62c0c01ee0308ea5651dcff5fd1161538363ea0acc663c5433e` |
| metafont | 31 | `b1762928ad3115f97e4d1cc5356abd9e1c8e002d0113940e0648a40e3b3b4b11` |
| metapost | 31 | `971b856913fdc10a07ab8dc1dd0163507d91949035734dc6d2864a6797192e0a` |
| sql | 31 | `1ca21ad69779170c5f436e9e6d7d58d2d125e7df01174d6994539ff066ee7a1e` |
| postscript | 31 | `e4d3852e8f685664970c6679ad270572b11cc581e380e20f810d5996e9138d97` |

</details>

الاستئناف المقترح هو استعادة بيئة Nadesiko المقفولة عند توفرها واختبارها بنفس أبعاد المرجع. لا تستبدلها بحساب النقاط بلغة أخرى ثم تسجّلها كنجاح ياباني.

## 2026-12-12 | البحث الموسّع وإعادة اختبار اللغات

[نتائج المختبر والمصادر وفهرس القدرات](docs/RESEARCH-2026-12-12.md) · [تأسيس الذاكرة](https://github.com/kosif199022-jpg/white-rose/commit/064bca9058a0fbac093842bab67f6e68df7afc35) · [قاعدة التحديث](https://github.com/kosif199022-jpg/white-rose/commit/ad88416986f41d418cd75c342cc6addd4b2e7a34) · [إضافة البحث](https://github.com/kosif199022-jpg/white-rose/commit/2e1397e612a784207fd70af631b9d6bb9328fcb5)

- طلب محمود تعميق البحث بالأدوات واللغات اليابانية والتطبيقات والمستودعات. راجعت ثمانية مستودعات مرجعية عند نسخ محددة، ووثائق الأدوات، وفهرست مجموعات القدرات الـ21. أدخلت قاعدة القراءة والتسجيل في AGENTS.md الذي تحيل إليه تعليمات Claude وGemini وCopilot. يعتمد تنفيذها على قراءة الوكيل للدستور وصلاحية الكتابة.
- شغلت فحص اللغات مرتين بالمدخل نفسه. تطابقت النتائج. نجح 15 من 23، وتجميع دفعتين أعطى 98 + 98 ضربة. لم يظهر Ruby أو Rust أو Fortran أو PHP أو sqlite3، وفشل فحص Go، وغاب إعداد Nadesiko وFennel. هذه نتيجة البيئة الحالية، ويظل نجاح V4 التاريخي محفوظًا منفصلًا.
- نجح استعلام SQL منفصلًا وأنتج 24 صفًا. اختبرت Blender بصورة صغيرة والرذاذ ببذرة ثابتة، وكشف فحص اللون قطعًا فوّته السطوع في مقطع اصطناعي، وتطابقت أطراف مساريه. لم أغير محرك الإنتاج أو أثبت برامج أو أعتمد فيلمًا جديدًا.
- الاستئناف المقترح عند توفر البيئة المناسبة هو إعادة اختبار العامل الياباني أولًا، ثم مقارنة مسارات الحركة عند 24 و48 إطارًا/ث. عند مراجعة قطع بين لونين متقاربي السطوع فعّل chroma وراجع الإطارات بصريًا.

## 2026-12-12 | تأسيس السجل واستعادة مسار التطوير

طلب محمود حفظ العمل والقرارات والتجارب للرجوع إليها. راجعتُ الفرع الرئيسي عند [c02dfad](https://github.com/kosif199022-jpg/white-rose/commit/c02dfad6f2e605415172ce7fd5944848f381e7aa) وفهرس 0.6.20 وستة تقارير فحص. البيانات أدناه توثيق استعادي، لم أعد رندر الأفلام في هذه المراجعة. أرقام طلبات الدمج تعرّف أعمال المشروع ولا تنسب كل مساهمة إلى وكيل واحد.

**نقطة الاستئناف.** في الفهرس 338 معرّفًا فريدًا، كلّها بحالة `implemented_unverified`. اختبارات لقطات محددة أدناه لا تمنح اعتمادًا شاملًا. لا تستخدم رقم 43 في مقدمة الدليل لحساب الفهرس الحالي. لا تعتمد على وجود اسم أداة وحده لإثبات عملها على جهاز آخر.

### من النواة إلى الفيلم

1. تأسيس نواة مستقلة للتخطيط وفهرسة القدرات وتشخيص البيئة وتشغيل المدخلات الصريحة محليًا. فصل المستودعات المرجعية عن اعتماديات التشغيل.
2. مسارا الهاتف والكمبيوتر ثم فحص التجهيزات، جمع المسارات في خط إنتاج، كاميرا وطبقات بكسل ورسم بالقلم وإعادة رسم مرجع.
3. توقيت الصوت والكلمات والانتقالات، إضاءة تستجيب للصوت، ترجمة عربية وفحص القراءة ثم تجميع طبقات بلغات متعددة. تفاصيل الإصدارات في [الدليل عند نقطة المراجعة](https://github.com/kosif199022-jpg/white-rose/blob/c02dfad6f2e605415172ce7fd5944848f381e7aa/README.md).
4. توسّع إلى اختبار الحركة والاحتجاب والتصادم، وتقدير زمن الرندر واستئنافه. ربط موجز الإخراج بدروس القلم الحي في [#137](https://github.com/kosif199022-jpg/white-rose/pull/137). سجّل القاعدة التي غيّرت قرارًا فعليًا.
5. الانتقال من قياس الإطار المفرد إلى فحص الفيلم زمنيًا، ثم إضافة لوحة مراجعة وفحص طرفي الصوت والصورة. راجع الفهرس التاريخي أدناه.

### تجربة Stormbound

ثبّتت السلسلة الدقة 1920×1080 والمدة 8.75 ثانية. استخدمت شبكات عمق مفصلية بخامات مولّدة ورندر Python وC++، من دون إعادة بناء هندسي كامل للمشهد.

| النسخة | ما تغيّر والدليل | ما ينبغي تذكّره |
|---|---|---|
| V2 | 210 إطارات، نجح 15 من 20 مسارًا. لم يظهر Ruby وRust في المسار، غاب إعداد Fennel وNadesiko وفشل Go عند build | افحص هوية المترجم وإصداره قبل احتساب النجاح |
| V3 | 20 من 20، و261 ضربة، 210 إطارات. سجّل Go إصدار 1.24.4 وأثرًا في 25988 بكسل بالإطار 23 | عزل طبقة واحدة بنفس البذرة يبيّن مساهمتها في العينة |
| V4 | 420 إطارًا عند 48 إطارًا/ث، 23 مسارًا و304 ضربات. لكل مسار أثر موجب في عينة الاختبار. Fortran للماء وPHP للبرق وSQL للمطر الأمامي | لا تجمع نسب التأثير المتداخلة. لم يفشل قناع التداخل في 420 إطارًا. تكرّر تحذير ازدحام منطقة الكتابة في V2–V4 |
| V5 | معالجة إطارات V4 قبل الترميز للبصريات والسوائل والرذاذ والصوت. استُخدمت RainField وInkTank و13 ضربة قلم وwhite_rose.splash_sheet. نجحت 839 عينة فصل تقريبية | المسارات الـ23 موروثة. صفر أزواج متجاورة متطابقة لا يثبت وحده طبيعية الحركة |
| V6 | استبدال الإطارات 96–187 بلقطة الزئير. Ruby للكاميرا والفك، Nadesiko للرقبة وTonyu2 للتذبذب. انتشار الضوء في كل الإطارات، والصوت موروث. أدنى فصل إسقاطي 17 بكسل عند 229 | قياس شاشة قبل التلوين والترميز. فحص المسافات السابق يخص اللقطات الثنائية غير المتغيرة فقط. نجح فحص Red Rose، 420 إطارًا وقرابة ‎−16.30 LUFS |

**Rainline – After the Storm.** وجد محلل الوردة البيضاء القطعات الأربع عند 50 و80 و148 و210 من 270 إطارًا دون تلقينه المواقع، وطابقت الخطة. ظلّت المراجعة البصرية مطلوبة. [المراجعة الزمنية](docs/TEMPORAL-REVIEW.md) تدعم اللون للقطعات متقاربة السطوع. [فحص الأطراف](docs/DELIVERY-AV-EDGES.md) يقارن بداية ونهاية المسارين عند تفعيله ولا يثبت تطابق الشفاه. لا تنسب تطبيق الفحوص اللاحقة لهذا الفيلم دون تقرير.

<details><summary>بصمات الفيديو كما وردت في تقارير الفحص، SHA-256</summary>

- Stormbound-V2-QA.json → `84112afc9e308bc4c545687b74cb5c4472540680c0fc5d41de7c36d6a5b27dcf`
- Stormbound-V3-QA.json → `e6baa424c555b80c88522b8c25da492950f07fbd2f043c2f126ba66591dd7b7e`
- Stormbound-V4-QA.json → `4cefc8d6eb230532e9483cfc3994c10094d4d13304a78cdf838a4af487938443`
- Stormbound-V5-QA.json → `8108f5cd48fb40f6757eac7622e6466dc75cba0d6411d0f98ff2a037c1588c08`
- Stormbound-V6-QA.json → `75ca3bba7af8e83d4245d3cc4dca515ce81634c648abb8851fb37aafe918a8eb`
- Rainline-After-the-Storm-QA.json → `c279a1b43446c1f04dca7e622826aa79538939bf8b0150ef3b6bac896234bc2c`

</details>

### تغييرات مباشرة مختارة خارج فهرس الدمج

- [c02dfad](https://github.com/kosif199022-jpg/white-rose/commit/c02dfad6f2e605415172ce7fd5944848f381e7aa) white-rose transfer: soundcut root 2026-12-12
- [84f826b](https://github.com/kosif199022-jpg/white-rose/commit/84f826b445fae63402939c5917feca411daa0833) white-rose books batch1 root 2026-12-12
- [1c635ae](https://github.com/kosif199022-jpg/white-rose/commit/1c635ae3eb336751bafc19495949fbc68267c3b6) white-rose transfer: movelib root 2026-12-12
- [963f34a](https://github.com/kosif199022-jpg/white-rose/commit/963f34aa05b8311df98cbd7815072fb1c11de992) white-rose transfer: fcpbridge-edljson root 2026-12-12
- [8bdc4cf](https://github.com/kosif199022-jpg/white-rose/commit/8bdc4cfadda1ad31cbb3e2642788e380815beb95) white-rose transfer: audit192 root 2026-12-12
- [2edcb28](https://github.com/kosif199022-jpg/white-rose/commit/2edcb28ca277d6f9a09fc3ca87c3d46c405e0bfd) Add deterministic water-contact spray and shutter projection for Stormbound shots
- [d56548f](https://github.com/kosif199022-jpg/white-rose/commit/d56548f14f7813a8a90ef3256e8207d3d8fccab5) Add native Fortran waves, PHP lightning and SQLite rain to White Rose with timed sampling and integrity checks
- [0be0943](https://github.com/kosif199022-jpg/white-rose/commit/0be0943bc131f9da3c8408518e6dee9bb7549504) white-rose transfer: coedit-txedit-leasecut root 2026-12-12
- [818974a](https://github.com/kosif199022-jpg/white-rose/commit/818974a18e998ce0fd2ce05146c8f3e670b6fc10) Teach Stormbound staging and package verified native drawing paths in bounded batches
- [c728994](https://github.com/kosif199022-jpg/white-rose/commit/c728994fe61c3b4e8a00369647010f5b30654060) white-rose transfer: inventory root 2026-12-12
- [4669433](https://github.com/kosif199022-jpg/white-rose/commit/466943351cbee8fa2b82d77180683fc619faf5ad) white-rose transfer: audit186 root 2026-12-12
- [1ed88b8](https://github.com/kosif199022-jpg/white-rose/commit/1ed88b8f537eef6570b6357ac88c6672c95fc08a) white-rose transfer: htmltl root 2026-12-12

<details><summary>فهرس 148 طلب دمج مدمجًا حتى #150 حسب الرقم</summary>

- [#1](https://github.com/kosif199022-jpg/white-rose/pull/1) Merge Japanese Ruby drawing and White Rose 0.6.17 artifacts
- [#2](https://github.com/kosif199022-jpg/white-rose/pull/2) Integrate White Rose 0.6.17 source into main
- [#3](https://github.com/kosif199022-jpg/white-rose/pull/3) Integrate Go, Rust, and Ruby native drawing layers
- [#4](https://github.com/kosif199022-jpg/white-rose/pull/4) Add verified Bash and AWK drawing routes
- [#5](https://github.com/kosif199022-jpg/white-rose/pull/5) White Rose 0.6.20: Native Java, Python and jq layers
- [#6](https://github.com/kosif199022-jpg/white-rose/pull/6) Render authored Arabic LRC timing into video and SRT
- [#7](https://github.com/kosif199022-jpg/white-rose/pull/7) Restore verified LRC files as UTF-8 source
- [#8](https://github.com/kosif199022-jpg/white-rose/pull/8) Apply measured beat-grid lighting to rendered frames
- [#9](https://github.com/kosif199022-jpg/white-rose/pull/9) Apply local color grades per shot during production
- [#10](https://github.com/kosif199022-jpg/white-rose/pull/10) Render a Studio-style reference paint-on shot
- [#11](https://github.com/kosif199022-jpg/white-rose/pull/11) Render Fastify storyboards in White Rose
- [#13](https://github.com/kosif199022-jpg/white-rose/pull/13) Merge TypeScript and Lua drawing, with portable font checks
- [#14](https://github.com/kosif199022-jpg/white-rose/pull/14) Join render shards with decoded frame verification
- [#15](https://github.com/kosif199022-jpg/white-rose/pull/15) Render Living Pen wet ink in White Rose timelines
- [#16](https://github.com/kosif199022-jpg/white-rose/pull/16) Apply the Living Pen reading-pause lesson in production edits
- [#17](https://github.com/kosif199022-jpg/white-rose/pull/17) Extract exact review frames from the final White Rose film
- [#18](https://github.com/kosif199022-jpg/white-rose/pull/18) Apply a preparatory reverse move to the 2D drawing camera
- [#19](https://github.com/kosif199022-jpg/white-rose/pull/19) Review authored cuts against beats in the exported soundtrack
- [#20](https://github.com/kosif199022-jpg/white-rose/pull/20) Opt in to snapping clip cuts to measured beats
- [#21](https://github.com/kosif199022-jpg/white-rose/pull/21) Direct attention to one subject in local drawing shots
- [#22](https://github.com/kosif199022-jpg/white-rose/pull/22) Render seeded additive sparks inside local drawings
- [#23](https://github.com/kosif199022-jpg/white-rose/pull/23) Add damped spring easing to live drawing cameras
- [#24](https://github.com/kosif199022-jpg/white-rose/pull/24) Keep burned 9:16 captions in a measured safe region
- [#25](https://github.com/kosif199022-jpg/white-rose/pull/25) Duck the backing music across authored narration windows
- [#26](https://github.com/kosif199022-jpg/white-rose/pull/26) Reframe landscape clips to 9:16 with authored pan
- [#27](https://github.com/kosif199022-jpg/white-rose/pull/27) Render a native Fennel drawing layer on pinned PUC Lua 5.4
- [#28](https://github.com/kosif199022-jpg/white-rose/pull/28) Render anime-style drawing holds without slowing camera or effects
- [#29](https://github.com/kosif199022-jpg/white-rose/pull/29) Recolor named drawing swatches across shots from one palette
- [#30](https://github.com/kosif199022-jpg/white-rose/pull/30) Render seamless motion-graphics waves independently of held drawings
- [#31](https://github.com/kosif199022-jpg/white-rose/pull/31) Validate exact Arabic lyric timings against rendered caption samples
- [#32](https://github.com/kosif199022-jpg/white-rose/pull/32) Keep Arabic lyrics readable over white footage with a measured backplate
- [#33](https://github.com/kosif199022-jpg/white-rose/pull/33) Transfer sharpness between two authored drawing regions
- [#34](https://github.com/kosif199022-jpg/white-rose/pull/34) Render frame-locked transitions through authored colors
- [#35](https://github.com/kosif199022-jpg/white-rose/pull/35) Add a native Japanese Nadesiko ink layer
- [#36](https://github.com/kosif199022-jpg/white-rose/pull/36) Choreograph native ink layers on separate timing windows
- [#37](https://github.com/kosif199022-jpg/white-rose/pull/37) Align identical PCM copies at exact sample offsets
- [#38](https://github.com/kosif199022-jpg/white-rose/pull/38) Render color-preserving bloom around drawing highlights
- [#39](https://github.com/kosif199022-jpg/white-rose/pull/39) Render an off-center circular iris open or close
- [#40](https://github.com/kosif199022-jpg/white-rose/pull/40) Align supplied WAV to timeline before captioned production
- [#41](https://github.com/kosif199022-jpg/white-rose/pull/41) Render seeded drifting petals in a repeatable cycle
- [#42](https://github.com/kosif199022-jpg/white-rose/pull/42) Add a feathered, off-center edge vignette for drawing shots
- [#43](https://github.com/kosif199022-jpg/white-rose/pull/43) Add authored camera roll without empty frame corners
- [#44](https://github.com/kosif199022-jpg/white-rose/pull/44) Bring cinematic finishing to native-language drawing shots
- [#45](https://github.com/kosif199022-jpg/white-rose/pull/45) Add sample-aligned equal-power WAV crossfade at picture cuts
- [#46](https://github.com/kosif199022-jpg/white-rose/pull/46) Highlight approved timed Arabic words in a fixed on-screen line
- [#47](https://github.com/kosif199022-jpg/white-rose/pull/47) Render approved geometric SVG shots using native Inkscape
- [#48](https://github.com/kosif199022-jpg/white-rose/pull/48) Reveal actual SVG layers through frame-locked native Inkscape snapshots
- [#49](https://github.com/kosif199022-jpg/white-rose/pull/49) Composite timed transparent SVG artwork over clips
- [#50](https://github.com/kosif199022-jpg/white-rose/pull/50) Render bundled GLSL motion graphics on headless EGL
- [#51](https://github.com/kosif199022-jpg/white-rose/pull/51) Composite timed SVG directly on generated GLSL shots
- [#52](https://github.com/kosif199022-jpg/white-rose/pull/52) Render Arabic process diagrams with native Graphviz
- [#53](https://github.com/kosif199022-jpg/white-rose/pull/53) Render timed poster palettes via native ImageMagick
- [#54](https://github.com/kosif199022-jpg/white-rose/pull/54) Render authored camera moves over still art in production
- [#55](https://github.com/kosif199022-jpg/white-rose/pull/55) Composite depth layers in still-photo camera shots
- [#56](https://github.com/kosif199022-jpg/white-rose/pull/56) Connect native METAFONT curves to timed drawing
- [#57](https://github.com/kosif199022-jpg/white-rose/pull/57) Project native OpenSCAD stencils into production
- [#58](https://github.com/kosif199022-jpg/white-rose/pull/58) Render a true studio orbit around an OpenSCAD mesh
- [#59](https://github.com/kosif199022-jpg/white-rose/pull/59) Paint native MetaPost arc-length paths on the timeline
- [#60](https://github.com/kosif199022-jpg/white-rose/pull/60) Add stereo sound placement tied to picture cues
- [#61](https://github.com/kosif199022-jpg/white-rose/pull/61) Duck the stereo music bed around placed sound cues
- [#62](https://github.com/kosif199022-jpg/white-rose/pull/62) Add a native PostScript guilloche drawing layer
- [#63](https://github.com/kosif199022-jpg/white-rose/pull/63) Film PDF pages with the production camera
- [#64](https://github.com/kosif199022-jpg/white-rose/pull/64) Add direction-aware wipes that preserve edit timing
- [#65](https://github.com/kosif199022-jpg/white-rose/pull/65) Add frame-locked eased picture dissolve
- [#66](https://github.com/kosif199022-jpg/white-rose/pull/66) Export Arabic MP4 chapters at actual cut points
- [#67](https://github.com/kosif199022-jpg/white-rose/pull/67) Add bounded curved 2D camera paths for photos and drawing
- [#68](https://github.com/kosif199022-jpg/white-rose/pull/68) Render a localized foil highlight across drawings
- [#69](https://github.com/kosif199022-jpg/white-rose/pull/69) Render picture-only clip reversal without disturbing the edit
- [#70](https://github.com/kosif199022-jpg/white-rose/pull/70) Apply baked color recipes in production videos
- [#71](https://github.com/kosif199022-jpg/white-rose/pull/71) Derive per-shot color correction from a video frame
- [#72](https://github.com/kosif199022-jpg/white-rose/pull/72) Duck music automatically from narration stem activity
- [#73](https://github.com/kosif199022-jpg/white-rose/pull/73) Render shaped Arabic captions with a safe entrance motion
- [#74](https://github.com/kosif199022-jpg/white-rose/pull/74) Render animated crosshatching inside polygon stencils
- [#75](https://github.com/kosif199022-jpg/white-rose/pull/75) Freeze selected picture frames without moving the edit clock
- [#76](https://github.com/kosif199022-jpg/white-rose/pull/76) Change picture cadence without retiming sound or captions
- [#77](https://github.com/kosif199022-jpg/white-rose/pull/77) Composite round-lens and binocular apertures in production
- [#78](https://github.com/kosif199022-jpg/white-rose/pull/78) Add deterministic handheld camera motion
- [#79](https://github.com/kosif199022-jpg/white-rose/pull/79) Add two-ink risograph printing to photo shots
- [#80](https://github.com/kosif199022-jpg/white-rose/pull/80) Measure and adjust soundtrack loudness at export
- [#81](https://github.com/kosif199022-jpg/white-rose/pull/81) Review independent lyric timings before export
- [#82](https://github.com/kosif199022-jpg/white-rose/pull/82) Assemble independently reviewed lyric chapters
- [#83](https://github.com/kosif199022-jpg/white-rose/pull/83) Render timed pressure strokes in production
- [#84](https://github.com/kosif199022-jpg/white-rose/pull/84) Composite animated pressure ink over video
- [#85](https://github.com/kosif199022-jpg/white-rose/pull/85) Export pressure ink as editable OpenRaster layers
- [#86](https://github.com/kosif199022-jpg/white-rose/pull/86) Combine seven creative techniques in one film
- [#87](https://github.com/kosif199022-jpg/white-rose/pull/87) Render synchronized impact with native Rapier physics
- [#88](https://github.com/kosif199022-jpg/white-rose/pull/88) Drive animated impacts with native Librosa onsets
- [#89](https://github.com/kosif199022-jpg/white-rose/pull/89) Add measured dua delivery verification
- [#90](https://github.com/kosif199022-jpg/white-rose/pull/90) Render dua backgrounds without reusing clips
- [#91](https://github.com/kosif199022-jpg/white-rose/pull/91) Place approved dua graphics at exact frames
- [#92](https://github.com/kosif199022-jpg/white-rose/pull/92) Run local dua reel assembly and verification
- [#93](https://github.com/kosif199022-jpg/white-rose/pull/93) Recover verified dual-background dua artwork
- [#94](https://github.com/kosif199022-jpg/white-rose/pull/94) Move dua layers along measured frame positions
- [#95](https://github.com/kosif199022-jpg/white-rose/pull/95) Measure supplied dua plate motion from reference frames
- [#96](https://github.com/kosif199022-jpg/white-rose/pull/96) Track longer Dua ornament motion without cut points
- [#97](https://github.com/kosif199022-jpg/white-rose/pull/97) Render compiled screen camera tracks to MP4
- [#98](https://github.com/kosif199022-jpg/white-rose/pull/98) Preserve approved AAC in screen camera exports
- [#99](https://github.com/kosif199022-jpg/white-rose/pull/99) Add reviewed local tools from the owner bundle
- [#100](https://github.com/kosif199022-jpg/white-rose/pull/100) Explain missing Pillow before starting White Rose
- [#101](https://github.com/kosif199022-jpg/white-rose/pull/101) Reject remuxed duplicate backgrounds in dua reels
- [#102](https://github.com/kosif199022-jpg/white-rose/pull/102) Export reviewed silence cuts as lossless WAV
- [#103](https://github.com/kosif199022-jpg/white-rose/pull/103) Export retimed Arabic captions from reviewed edit plans
- [#104](https://github.com/kosif199022-jpg/white-rose/pull/104) Render Tooncraft sprite rigs to MP4
- [#105](https://github.com/kosif199022-jpg/white-rose/pull/105) Compare Arabic subtitle numerals without rewriting text
- [#106](https://github.com/kosif199022-jpg/white-rose/pull/106) Keep repeated lyric words aligned to their recorded times
- [#107](https://github.com/kosif199022-jpg/white-rose/pull/107) Export composited LayerForge poses as transparent PNG
- [#108](https://github.com/kosif199022-jpg/white-rose/pull/108) Export PixVec animations as verified lossless APNG
- [#109](https://github.com/kosif199022-jpg/white-rose/pull/109) Recover native pixel-art PNGs at the declared cell size
- [#110](https://github.com/kosif199022-jpg/white-rose/pull/110) Export timed chapters for the chosen storyboard route
- [#111](https://github.com/kosif199022-jpg/white-rose/pull/111) Render procedural sprite groups into a silent MP4 preview
- [#112](https://github.com/kosif199022-jpg/white-rose/pull/112) Preview framing from the active LensBlock camera
- [#113](https://github.com/kosif199022-jpg/white-rose/pull/113) Test decoded BoneDry poses instead of PNG encoder bytes
- [#114](https://github.com/kosif199022-jpg/white-rose/pull/114) Render Foley chamber motion to stereo WAV
- [#115](https://github.com/kosif199022-jpg/white-rose/pull/115) Export dated shooting schedules as iCalendar
- [#116](https://github.com/kosif199022-jpg/white-rose/pull/116) Render ReelCue timing and dialogue ducking to WAV
- [#117](https://github.com/kosif199022-jpg/white-rose/pull/117) Render scored event sounds into a timed stereo WAV
- [#118](https://github.com/kosif199022-jpg/white-rose/pull/118) Package White Rose for any AI tool (Claude, Gemini, Copilot)
- [#119](https://github.com/kosif199022-jpg/white-rose/pull/119) Build release archives only from allowlisted committed files
- [#120](https://github.com/kosif199022-jpg/white-rose/pull/120) Render a color barcode from an existing local video
- [#122](https://github.com/kosif199022-jpg/white-rose/pull/122) Render prepared X-sheet drawings as a transparent master
- [#123](https://github.com/kosif199022-jpg/white-rose/pull/123) Export exposure sheets as transparent PNG sequences
- [#124](https://github.com/kosif199022-jpg/white-rose/pull/124) Render cartoon exposure timing as transparent PNGs
- [#125](https://github.com/kosif199022-jpg/white-rose/pull/125) Extract exact review stills from rendered PNG sequences
- [#126](https://github.com/kosif199022-jpg/white-rose/pull/126) Render a smooth moving hold for prepared cartoon art
- [#127](https://github.com/kosif199022-jpg/white-rose/pull/127) Audit sampled Blender clearance before rendering
- [#128](https://github.com/kosif199022-jpg/white-rose/pull/128) Estimate shot render time using measured frames
- [#129](https://github.com/kosif199022-jpg/white-rose/pull/129) Audit Blender clearance between whole frames
- [#130](https://github.com/kosif199022-jpg/white-rose/pull/130) Verify existing PNG frames before resuming a render
- [#131](https://github.com/kosif199022-jpg/white-rose/pull/131) Export a lossless master from verified render frames
- [#132](https://github.com/kosif199022-jpg/white-rose/pull/132) Composite pooled watercolor pigment on textured paper
- [#133](https://github.com/kosif199022-jpg/white-rose/pull/133) Integrate the native White Rose film skill
- [#134](https://github.com/kosif199022-jpg/white-rose/pull/134) Animate watercolor brush paths by travel distance
- [#135](https://github.com/kosif199022-jpg/white-rose/pull/135) Film styles in code, Blender step 0 check, and all language workers as capabilities
- [#136](https://github.com/kosif199022-jpg/white-rose/pull/136) Verify Blender readiness with a real local render
- [#137](https://github.com/kosif199022-jpg/white-rose/pull/137) Consult packaged lesson rules in the creative brief
- [#138](https://github.com/kosif199022-jpg/white-rose/pull/138) Render a verified PhysX trajectory to SVG
- [#139](https://github.com/kosif199022-jpg/white-rose/pull/139) Carry shot duration and style preferences into director plans
- [#140](https://github.com/kosif199022-jpg/white-rose/pull/140) Draw verified libfive contours in White Rose
- [#141](https://github.com/kosif199022-jpg/white-rose/pull/141) Draw a verified CindyScript curve as SVG
- [#142](https://github.com/kosif199022-jpg/white-rose/pull/142) Export verified local NodeBox artwork to SVG
- [#143](https://github.com/kosif199022-jpg/white-rose/pull/143) Render verified Pencil Code and DXOpal samples
- [#144](https://github.com/kosif199022-jpg/white-rose/pull/144) Audit exact alpha overlap in layered animation
- [#145](https://github.com/kosif199022-jpg/white-rose/pull/145) Require silhouette visibility during selected shots
- [#146](https://github.com/kosif199022-jpg/white-rose/pull/146) Verify exported video cadence frame by frame
- [#147](https://github.com/kosif199022-jpg/white-rose/pull/147) Validate temporal review on an actual cinematic cut
- [#148](https://github.com/kosif199022-jpg/white-rose/pull/148) Detect editing cuts between equally bright colors
- [#149](https://github.com/kosif199022-jpg/white-rose/pull/149) Add an offline storyboard for temporal review alerts
- [#150](https://github.com/kosif199022-jpg/white-rose/pull/150) Gate delivery on audio and picture stream endpoints

</details>

### طريقة إضافة قيد

أضف فوق آخر قيد التاريخ والهدف، الحالة، ما جُرّب ولماذا، الملفات والإصدارات، نتيجة الاختبار ومصدرها، الفشل والإصلاح، ما بقي وخطوة الاستئناف. اربط التصحيح بالقيد السابق. لا تنقل وسائط أو أسرارًا أو بيانات شخصية.


### 2026-12-13: Living Pen paper surface

Native procedural paper texture and pigment mobility map: 412 registry IDs, all prior 411 retained. See docs/LIVING-PEN-PAPER-SURFACE.md for evidence and limitations.
