# كل لغات البرمجة في الوردة

الوردة تحمل 23 عاملًا أصليًا تحت `white_rose/workers/`، كل عامل يرسم طبقة خطوط بلغة مختلفة:
JavaScript وC وC++ وPerl وTcl وRuby وGo وRust وBash وAWK وJava وPython وjq وTypeScript وLua
وFennel وNadesiko وMETAFONT وMetaPost وPostScript وFortran وPHP وSQL.

[أدوات العاصفة](STORM-FX.md) تحوّل خطوط اللغات الثلاث الأخيرة إلى إضاءة ومطر وإزاحة للمياه.

| القدرة | ماذا تفعل |
| --- | --- |
| `render.languages` | حالة كل لغة. مع `test: true` يشغّل عامل كل لغة متاحة ويعيد عدد الخطوط وبصمتها. |
| `render.language_layers` | مشهد من 1–8 طبقات بلغات وبذور مختلفة إلى `scene.json`، و`mp4: true` يرسمه فيلمًا عبر FFmpeg. |

الحالات: `tested_ok` (شُغّل فعلًا ونجح)، `detected_not_tested` (البرنامج موجود ولم يُشغَّل)،
`missing_or_not_on_path`، `failed` (مع الخطأ)، `optional_profile_not_configured` لـFennel
وNadesiko (انظر [MIGRATION-FENNEL-LAYER.md](MIGRATION-FENNEL-LAYER.md)).

```sh
echo '{"test": true}' > p.json && python -m white_rose run render.languages p.json
echo '{"scene": {"width": 180, "height": 320, "layers": [{"language": "go", "seed": 3}, {"language": "rust", "seed": 3}]}, "out_dir": "out/lang", "mp4": true}' > q.json
python -m white_rose run render.language_layers q.json
```

`python -m white_rose doctor` يبيّن برامج كل اللغات الموجودة. الوردة لا تثبّت مترجمًا ولا
تنزّل شيئًا، وتشغّل العمال المشحونة معها فقط، لا كود المستخدم.

## تجهيز طبقات كثيرة لمشهد عالي الدقة

[درس Stormbound](STORMBOUND.md) يشرح توقيت الحركة وفصل أقنعة الأجسام عن المطر.

شغّل من جذر المشروع في مجلد خرج جديد. كل أمر مستقل.

```sh
python -m white_rose.language_pack out/all --width 1920 --height 1080 --seed 31
python -m white_rose.language_pack out/python --languages python
```

تعالج الأداة كل عامل مرة، وتقسم الناتج عند 8 طبقات أو 100 ضربة مع إبقاء الترتيب. ملف `manifest.json` يسجل حالة كل لغة ورقم الدفعة وموضع أول ضربة بدءًا من الصفر والبصمات. اضرب الإحداثيات في `scale_xy` لاستخدامها في المصيّر النهائي. مثال 1080p يستعمل شبكة 480×270 ومعامل 4 للمحورين. ملفات الدفعات لوحات رسم ذات خلفية، لذا اجمع الضربات قبل رسم الخلفية. لا تكدّس اللوحات المعتمة. رمز الخروج 2 يعني أن الحزمة ناقصة عند وجود بيان بنتيجة `complete=false`. لا يُتجاوز حدّ الرسم الأصلي ولا يُغيّر الأمر `render.language_layers` مقاسه تلقائيًا.

## إصلاح البيئة المضيفة

المسارات الاختيارية الآتية مطلقة ويحددها المضيف فقط. المسار المعيّن الخاطئ يوقف اكتشاف ذلك العامل. فحص التوفر لا يشغّل كودًا. مع طلب التنفيذ يفحص Go هوية المترجم قبل البناء ويجرب مسارات SDK معروفة عند تصادم الاسم في PATH.

| العامل | الإعداد |
|---|---|
| Go | `WHITE_ROSE_GO` لمسار برنامج Go SDK الذي يجتاز `go version` |
| Ruby | `WHITE_ROSE_RUBY` أو ruby أو أحد أسماء ruby3.0 حتى ruby3.5 |
| Rust | `WHITE_ROSE_RUSTC` أو rustc من PATH أو مجلد Cargo للمستخدم، مع رابط نظام متاح |
| Fennel | `WHITE_ROSE_LUA54` و[مفسر Fennel المثبت بالبصمة](MIGRATION-FENNEL-LAYER.md) عبر `WHITE_ROSE_FENNEL_COMPILER` |
| Nadesiko | `WHITE_ROSE_NODE` و[مجلد الحزمة المقفولة](MIGRATION-NADESIKO-LAYER.md) عبر `WHITE_ROSE_NADESIKO_ROOT` |

لفحص الخمسة دون تثبيت شغّل `bash scripts/prepare-stormbound.sh --out out/check-five`. يختبر المشغلات المثبتة مسبقًا ولا يستبدل لغة بأخرى.

فقط إذا اختار المالك تثبيت الأدوات على Debian أو Ubuntu، يمكن جمع الخيارات التالية أو استعمال كل واحد منفردًا. يحتاج تثبيت الحزمة اليابانية إلى Node 22+ وnpm، ومجلد جديد، وشبكة لتنزيل تبعيات ملف القفل. يُمرَّر ملف Fennel الموثوق محليًا ويُفحص قبل استعماله. لا يعدّل السكربت ملفات بدء الصدفة. في الجلسات اللاحقة اضبط متغيرات المسار أعلاه.

```sh
bash scripts/prepare-stormbound.sh --out out/verify-five \
  --install-debian-tools --install-nadesiko "$HOME/rose-nadesiko-3.8.12" \
  --fennel "$HOME/tools/fennel-1.5.3"
```

## مطر SQL عند غياب برنامج sqlite3

تظل أداة سطر الأوامر هي الاختيار الأول. إن لم توجد ولم يُحدَّد WHITE_ROSE_SQLITE3، يمكن تشغيل استعلام المطر المرفق فقط عبر مكتبة Python القياسية sqlite3. يظهر اسم المشغل `python:sqlite3` في التقرير، ويظهر إصدار المكتبة في تقرير الطبقة. المسار المحدد صراحةً لا يستبدل تلقائيًا عند الخطأ.

قاعدة البيانات مؤقتة في الذاكرة للقراءة فقط. تمرر البذرة كقيمة مقيدة وتُفحص بصمة قالب المطر قبل التنفيذ. عند تعديل القالب راجع نصه والبصمة المرجعية معًا. اختبار `python -m unittest discover -s tests -p test_embedded_rain.py` يقارن النتيجة عند 480×270 بالبذرة 31. فحص اللغات المختصر يستخدم 180×320 فتختلف بصمته.
