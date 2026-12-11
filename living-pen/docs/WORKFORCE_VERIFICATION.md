# التحقق من ربط اللغات والأدوات بالقلم الحي

تتبّع هذه الميزة المحاولة السابقة في الوردة الحمراء:
[محوّلات Wenyan/Lua/HSP/Paper.js](https://github.com/kosif199022-jpg/golden-dragon-alloy-private/pull/115)
و[أكاديمية اللغات](https://github.com/kosif199022-jpg/golden-dragon-alloy-private/pull/120).
تستعمل المحوّلات الموجودة بالفعل في المستودع المستقل بدل نسخ مستودعٍ كامل.
تمرين أكاديمية أو تشغيل تاريخي ليس شهادة ربط لنسخة اليوم.

## تشغيل التقرير

```sh
# فهرس فقط، لا يشغّل كامِلاً أي أداة خارجية ولا يكتب ملفات
PYTHONPATH=engine python engine/rose.py pen workforce-verify

# اختبارات أصلية محددة؛ لا تنزيل ولا تثبيت
PYTHONPATH=engine python engine/rose.py pen workforce-verify \
  --only Python --only JavaScript --only C --only 'C++' --only Blender --only FFmpeg \
  --out /tmp/pen-proof --approve-run --approve-write --require-all
```

احذف `--only` لتجربة جميع الاختبارات المدمجة. مجلد النتيجة يجب ألا يكون
موجودًا. `verification.json` يسجّل القائمة كاملة، والحالة والسبب وبصمة
SHA-256 لكل ملف خرج. للاختبارات الاختيارية يمكن تمرير مسار موثوق سبق تجهيزه:
`--profiles-root` للمحوّلات العالمية، `--nadesiko-dir` و`--tonyu-dir` لملفَّي
التشغيل الأصليين. لا ينفّذ الأمر أي برنامج يكتبه المستخدم داخل المشهد أو الإيصال؛
البرامج المختبرة ثابتة في المستودع، ومحاولات الرجوع إلى Python لا تُحسب تشغيلًا أصليًا.

| الحالة | الإثبات |
|---|---|
| `verified_png` | العامل المحدد أنتج مسارًا أو عينات أصلية. تلقّاها القلم الحي ورسم منها PNG غير فارغ. |
| `verified_blend` / `verified_mp4` | ملف Blender مُنشأ من مشهد القلم وأعيد فتحه، أو فيديو FFmpeg مرّ بفك ترميز كامل وعدّ الإطارات على الترتيب. |
| `unavailable` | شرط تشغيل غائب؛ يُذكر السبب ولا ينتج شهادة. |
| `failed` | تشغيل أو تحقق بدأ ولم ينجح. |
| `not_qualified` / `not_selected` | بند فهرس بلا مسار اختبار هنا، أو مسار متاح لم يُطلب تشغيله. |

C/C++ في هذا التقرير يستعملان GCC/G++ فعليًا وينقلان منحنى ثابتًا إلى القلم.
مسار Zig/WASM السابق يظل منفصلًا. Java وGo وTonyu يؤهلها التقرير بتمرير
عينات حركة/فيزياء للرسم، لا بتشغيل مشهد إنتاج كامل. HSP مُهيّأ في المسار
الموجود لبيئة Windows. لا يثبت هذا التقرير استعمال جميع المرشحين في فيديو واحد
ولا يشمل كل لغة برمجة موجودة في العالم.

## ملفات تشغيل اختيارية قابلة للمراجعة

المسار العالمي يُتحقق من حزم Wenyan `@wenyan/core@0.3.4` وPaper.js `paper@0.12.18`
في مجلديهما المعزولين؛ Lua هو Lua 5.4 الحقيقي من Lupa 2.6 (وليس إعادة تنفيذ
للغة داخل Python). ملف Nadesiko القائم يثبت 3.8.12. لا يلحق التقرير هذه
الحزم بعملية تثبيت Studio الأساسية، ولا يغير مجلدات النظام.

## الدفعة الموسّعة

التقرير يخرج أيضًا `verification.csv`، وفيه سطر لكل بند من الـ١٧٣.
المناهج البحثية مثل Meander وJoSTC تُسجّل `reference_only`؛ هي مراجع،
وليست برامج مستقلة قابلة للتشغيل. البنود غير المربوطة تُسجّل على أنها
تحتاج محولًا مثبتًا، وليس على أنها تعمل لمجرد ظهور الاسم.

- METAFONT وMetaPost: منحنيات أصلية تُراجع مقابل حساب مرجعي ثم يرسمها القلم.
- TypeScript: مترجم `tsc` الفعلي ثم تشغيل الناتج على Node.
- Rough.js وPerfect Freehand: هندسة فعلية ترسم بخط القلم؛ resvg يصيّر SVG
  أصليًا من القلم إلى PNG مفحوص.
- Rust: محول اختياري عبر مترجم `rustc` المحلي. لا تُحسب المحاكاة أو مجرد
  معرفة مسار المترجم نجاحًا.

التحقق يعمل دون شبكة. إذا جهّزت مسبقًا مجلد Node مع
`typescript@5.9.3`، `roughjs@4.6.6`، `perfect-freehand@1.2.3`،
و`@resvg/resvg-js@2.6.2`، مرّره عبر `--extension-profiles`. الفحص يرفض
أي إصدار آخر. لا يلزم ملف Node هذا لاختبارات METAFONT أو MetaPost؛ تحتاج
هنا أدوات TeX Live المختصة أو أدوات متوافقة.

## دفعة المترجمات والرسم والفيزياء

- CoffeeScript وLiveScript: المترجمان الأصليان يحولان برنامج Bézier ثابتًا؛
  المقارنة تتم على إحداثيات تنفيذ الكود قبل رسم PNG بالقلم.
- Zig: برنامج مكتوب بـZig نفسه، وليس مترجم C فقط. يُستعمل مترجم النظام أو
  wheel `ziglang==0.15.2` عند توفير الملف المعزول.
- Taichi: تنفيذ kernel أصلي على CPU؛ GLSL: ترجمة shader فعلي في سياق
  OpenGL 3.3 عبر EGL (قد يكون GPU أو تصييرًا برمجيًا حسب المُضيف).
- Bullet: ينتج مواقع جسم باستخدام Bullet عبر Ammo.js؛ تُفحص المواضع
  مقابل مرجع حسابي ثابت ثم تُرسم. هذا اختبار تكامل فيزياء، لا مشهد لعبة.
- Skia: يستقبل SVG الفعلي الناتج من القلم ويعيد PNG مفحوصًا.

للتشغيل الاختياري، جهّز داخل مجلد `--extension-profiles` حزم Node
`coffeescript@2.7.0` و`livescript@1.6.0` و`ammo.js@0.0.10`، وفي
المجلد الفرعي `python` حزم `ziglang==0.15.2` و`skia-python==138.0`،
و`taichi==1.7.4` و`moderngl==5.12.0` حسب الاختبار المطلوب. الألعاب
والمشاريع والسكربتات الخارجية ليست مدخلات لهذا التحقق.

## الحوسبة العددية المعزولة

تحتاج دفعة Dr.Jit وNVIDIA Warp إلى `drjit==1.2.0` و`warp-lang==1.9.0`
في المجلد الفرعي `numeric-python` داخل `--extension-profiles`. يستعمل
الاختبار Dr.Jit LLVM وWarp CPU، ويمرر عينات Bézier الأصلية إلى مصيّر القلم
بعد مقارنة عددية مستقلة. لا يحتاج الاختبار GPU ولا يدل على أداء GPU.

## تشغيل الدفعة المتوازية

- Grease Pencil: إنشاء ضربة قابلة للتحرير وإعادة فتح ومطابقة النقاط، على
  Blender 4.3.2. Godot 4: إنشاء `Line2D` في ملف `.tscn` مستقل وإعادة
  فتحه للتحقق. GDScript يشغّل اختبارًا منفصلًا لإنتاج هندسة يرسمها القلم.
- Nim وD: تثبيت Linux اختياري في المجلد الفرعي `compiler-native`:
  `nim-2.2.4/bin/nim` و`dmd2/linux/bin64/dmd` (DMD 2.111.0).
  يحسب كل منهما منحنيين مستقلين لرسم ورقة، ثم تُطابق ٣٣ نقطة حسابيًا.
- WGSL: الحزمة `wgpu==0.28.1` في `shader-python`. يشغّل شيدر حسابيًا
  أصليًا ويقرأ إحداثياته، مع إثبات هل العتاد GPU أم محرك برمجي.
- Typst وCeTZ: تحت `typeset-native` ضع `typst==0.14.2` في `python`،
  ولـCeTZ ضع أيضًا أرشيفَي CeTZ 0.4.2 وoxifmt 1.0.0 دون فكهما. يفحص
  البرنامج البصمات قبل فك هذين الأرشيفين محليًا. يتحقق الاختبار من الخلفية
  وموقع الخط الفعلي في PNG، وليس من نجاح استدعاء البرنامج فقط.

`verified_scene` هو مشهد محرر أصلي أعيد فتحه ومطابقته (Godot)، بينما
`verified_raster` ملف PNG مُصيَّر من إطار القلم عبر أداة مستقلة.

ولمسارات Futhark وJulia ضع المترجم `futhark/futhark` ‏(0.26.4) وبيئة
`julia-1.11.7/bin/julia` تحت `numeric-native` في ملف الإضافات. Futhark
يُترجم البرنامج إلى تنفيذ CPU، وJulia يعمل بلا إعدادات المستخدم.
يمكن إضافة OCaml 4.13.1 تحت `compiler-native/ocaml-4.13.1` بالتوزيع
الرسمي Debian amd64، لتشغيل نفس اختبار الورقة من مصدر مكتوب بـ OCaml.

لـHLSL جهّز أيضًا `shader-bin/glslang` بإصدار glslang 15.2.0. يترجم
HLSL إلى SPIR-V، وتنفَّذ الهندسة فعليًا عبر wgpu ثم ترسم بالقلم. لا يعد
ذلك اختبارًا لـDirectX. أما p5.js فيحتاج ملف `web-native` مع
`p5@1.11.3` و`playwright-core@1.49.1` ومتصفح Chromium مثبت؛ مسار
التحقق يرسم إطار القلم الفعلي على Canvas محليًا ويطابق مواقع الخط في PNG.

يُخرج Asymptote إطار القلم بصيغة EPS من نقاطه الفعلية، ويُستخدم
Ghostscript في وضع `SAFER` لإنتاج PNG وفحص البكسلات. استخدم Asymptote
2.85 المثبت أو المستخرج اختياريًا إلى `typeset-native/asy/usr`.

يستعمل مسار Atrament الحزمة `atrament@4.0.0` في `web-native` نفسه؛
ترسم واجهته الأصلية الضربات في Chromium، ثم يفحص التقرير الخلفية ومواقع النقاط.

## لغات إضافية وهندسة ورسم إجرائي

كل ملف تشغيل هنا اختياري ومنفصل تحت `--extension-profiles`:

| الملف الفرعي | المسارات في هذه الدفعة |
|---|---|
| `shader-bin/slang/bin/slangc` و`shader-python` | Slang 2026.17.1 يترجم إلى SPIR-V ويحسب المسار في wgpu. |
| `osl-native/blender-4.3.2-linux-x64` | OSL أصلي في Cycles CPU من Blender الرسمي، مع مقارنة عينات EXR ثم رسم الناتج بالقلم. |
| `compiler-b5-native` | Kotlin 2.1.20 وScala 2.13.17 على JVM، وHaxe 4.3.7 يترجم إلى JS ويشغله Node. ينتج كل مترجم هندسة الورقة من مصدر مستقل. |
| `interpreters-native` | mruby 3.3.0، Clojure 1.12.0، Racket 8.16، Fennel 1.5.3، Gforth 0.7.3، MoonScript من إصدار المصدر v0.6.0، وJanet 1.42.1. تستعمل Fennel وMoonScript مفسر Lua 5.4 الأصلي. |
| `b5-geometry` | OpenCascade عبر OCP 7.8.1.1 وSpiro عبر libspiro 1.5. تعاد مقارنة العينات بأقواس مرجعية مستقلة. |
| `logo-native/jslogo/logo.js` | مفسر [JSLogo](https://github.com/inexorabletash/jslogo/tree/26dfcac41daa4477182ce7c1a00acbd913ab5fd5) المثبت ببصمة المصدر. يحسب برنامج Logo وردة هندسية عبر التكرار والدوال المثلثية قبل رسمها بالقلم. |
| `art-native` | [FishDraw](https://github.com/LingDong-/fishdraw/tree/a514372de1d05b4aa32a9e35aadec9a5299689a2) يولّد خطوط سمكة، و[LineDraw](https://github.com/LingDong-/linedraw/tree/3aedc2f61d0ef3a3eb2e1ba18b933cbcd95a44ad) يستخرج خطوطًا من رسمة ثابتة للقلم. يرسم القلم هندسة الأداتين ويقيد عدد نقاطها. |

تحدد الوحدات `workforce_b5_*.py` تخطيط المسار والملفات المطلوبة
والبصمات. لا يحتاج اختبار المخزون إلى تثبيت هذه الحزم. عند غيابها،
يُسجّل البند `unavailable` وليس نجاحًا.

في `b5-numeric` جهّز Halide 22.1.0 في `halide-python` وJ 9.6.3 في
`bin/j64/jconsole` وUiua 0.19.1 في `bin/uiua`. Halide يشغّل نواة CPU
أصلية، وJ وUiua ينفّذان البرنامج عبر بيئتيهما الفعليتين. تُطابق العينات
بخوارزمية Bézier مرجعية مستقلة قبل رسمها.

في `art-native` أيضًا يلزم ملف Maven الرسمي لمعالج Processing
Core 4.3.1. يُرسم إطار قلم متعدد الضربات بمصيّر Processing JAVA2D
دون شاشة، وتُفحص مواقع نقاط الرسم في الصورة الناتجة قبل اعتمادها.

## CGAL وlibmypaint على Linux x86-64

فك حزم Debian trixie الرسمية في ملف تعريف موثوق خارج المستودع دون
تثبيتها على النظام. تحقّق من البصمات في فهرس Debian الموقّع قبل الفك.

| المجلد داخل ملف الإضافات | الحزم وبصماتها SHA-256 (Debian amd64) |
|---|---|
| `wake-cgal` | `libcgal-dev_6.0.1-1`: `462110b9e0779ff7a214bb4c1048c0dee475c1522a0ba293d9fd6c7600ace777`؛ `libboost1.83-dev_1.83.0-4.2`: `1f11fc6fb2ffe9378a0f0ebc8f2fd9223fb958b4a40bb9381c67a8857d947ca3`. الترويسات تحت `wake-cgal/usr/include`؛ يلزم `g++` موثوق. |
| `libmypaint-native` | `libmypaint-1.5-1_1.6.0-4`: `5cb3cc094c282afc4e468cc53e4edae0839997faebc55a1d125f0c7b8fadc680`. يفحص العامل أيضًا بصمة المكتبة نفسها قبل تحميلها. |

```sh
PYTHONPATH=engine python engine/rose.py pen workforce-verify \
  --only CGAL --only libmypaint --extension-profiles /trusted/profiles \
  --out /tmp/pen-native-proof --approve-run --approve-write --require-all
```

يحسب CGAL غلافًا محدبًا أصليًا، يقارنه بمرجع ثابت، ثم يرسم القلم النقاط
المتحققة (`verified_png`). أما libmypaint فيرسم إطار القلم بفرشاته
الأصلية، مع فحص مواضع الضربات على الخلفية (`verified_raster`).
الاختباران محدودان ولم يُشغّلا على ويندوز.

## دفعة الرسم واللغات التالية على Linux x86-64

استخرج الحزم الموثوقة محليًا خارج المستودع بعد التحقق من فهرس Debian
trixie الموقّع؛ الأدوات لا تثبّت شيئًا. هذه ملفات إضافية اختيارية
داخل المجلد الذي تمرّره إلى `--extension-profiles`:

| الإضافة | مسار الملف الاختياري | ما يُفحص |
|---|---|---|
| Raku | `raku-native`، حزم rakudo وMoarVM وNQP من Debian | ٣٣ نقطة لورقة رسم، تُراجع بحساب De Casteljau مستقل. |
| Vala | `vala-native`، مترجم Vala 0.56.18 ومكتبات التطوير؛ يلزم GCC وGLib موثوقان | هندسة وردة من برنامج Vala مترجم إلى C ثم إلى ملف تنفيذي محلي، وتُراجع عيناته حسابيًا. |
| CFDG | `wake-vector`، `cfdg 3.4.2` و`libagg2t64` و`libagg-dev` | ثماني بتلات يولّدها Context Free؛ تُراجع مصفوفاتها ثم يرسمها القلم. |
| Anti-Grain Geometry | `wake-vector` نفسه؛ يلزم G++ | مصيّر AGG الأصلي يرسم نقاط إطار القلم؛ تُراجع الخلفية ومواضع الخط. |
| OpenHSP | `openhsp-native`، المصدر الرسمي عند `3dbb8729dad53ee876fc681696c8fe542698860b`، مترجم `hspcmp` ومحرك `hsp3cl` على Linux وملحقاتهما المعزولة | يشغّل ملف الكائن الأصلي ويُراجع ٣٣ نقطة. هذا بند مستقل عن HSP على ويندوز. |
| Pyxel | `pyxel-native`، مكتبة Pyxel 3.0.6 من عجلة Linux x86-64 المطابقة للبصمة المعلنة على PyPI | يرسم إطار القلم بألوان لوحة Pyxel دون واجهة عرض؛ تُفحص مواقع البكسلات. |
| LÖVE | `love-native`، حزمة Debian LÖVE 11.5 وLuaJIT المعزولان، مع SDL offscreen وMesa llvmpipe | يرسم إطار القلم إلى Native Canvas فعلي ويتحقق من البكسلات ومسار الخط. |

عجلة Pyxel التي استُخدمت لها SHA-256:
`c15e9e4ff4bc63e3525270ca1f6236ed745c48531e3f726f36292290585cd97f`.
يمكن أيضًا استدعاء Ruby وRust الموجودَين على `PATH`. أُعيد اختبار
Ruby 3.3.14 وRust 1.85.1 من حزم Debian موثوقة معزولة، تفعيلًا
للمحوّلات الموجودة سلفًا. هذا لا يغيّر نتائج الاختبار السابق على ويندوز.

```sh
PYTHONPATH=engine python engine/rose.py pen workforce-verify \
  --only Ruby --only Rust --only Raku --only Vala --only CFDG \
  --only 'Anti-Grain Geometry' --only Pyxel --only 'LÖVE' --only OpenHSP \
  --extension-profiles /trusted/profiles \
  --out /tmp/pen-native-followup --approve-run --approve-write --require-all
```

## الدفعة السادسة: C# وAnimCJK وShan Shui وPyMO (ويندوز 11، 2026-12-04)

المسارات في `workforce_dec4_batch6.py`. كل بند يشغّل الأصل بمدخل ثابت، ويراجع
ناتجه بحساب مستقل، ثم يمرّره للقلم الذي يرسم PNG (`verified_png`). ملفات المصدر
تُفحص ببصمة SHA-256 قبل الاستعمال، والمتصفح يعمل محليًا والشبكة مغلقة.

| البند | الملف تحت `--extension-profiles` | ما يُفحص |
|---|---|---|
| C# | لا شيء؛ `csc.exe` من .NET Framework 4.x على ويندوز | برنامج C# مترجم يحسب منحنيين بيزيه بأعداد صحيحة؛ تُطابق ٦٦ نقطة بخوارزمية De Casteljau بكسور دقيقة. |
| AnimCJK | `animcjk-native/27704.svg` من الالتزام `5bcfadee2ecd` | يقرأ خطوط 永 الخمسة بترتيبها (`--d:1s…5s`)، ويشغّل حركة CSS الأصلية في Chromium: لا حبر قبل الضربة الأولى، وكل منتصفات الخطوط مغطاة بعد الأخيرة. |
| Shan Shui | `shanshui-native/index.html` من الالتزام `9f754d2b2e73` | المولّد الأصلي بالبذرة 1729، يُشغَّل مرتين، ويجب أن يتطابق SVG حرفيًا؛ ثم عينة ثابتة من خطوطه داخل إطار قص يرسمها القلم بحبر واحد. |
| Pymo | `pymo-native/src` و`source-commit.txt` = `ba24f5f8d891` | `BVHParser` و`MocapParameterizer('position')` على ملف المشي الأصلي (1064 إطارًا)؛ يُشترط بقاء طول عظمة الساعد-اليد ثابتًا ومساويًا لإزاحة BVH. يرسم القلم ست وضعيات للهيكل. |

```sh
PYTHONPATH=engine python engine/rose.py pen workforce-verify \
  --only 'C#' --only AnimCJK --only 'Shan Shui' --only Pymo \
  --extension-profiles /trusted/profiles --out pen-batch6 --approve-run --approve-write --require-all
```

ملاحظات ويندوز من نفس اليوم: HSP أعيد اختباره بنجاح بملف `hsp-3.7` على النسخة
الحالية. بند C يفشل إذا كان أول `gcc` على `PATH` هو مترجم i386 القديم المرفق مع
Free Pascal؛ هذا عطل بيئة وليس في المحوّل. بتقديم WinLibs GCC 16.2.0 على `PATH` نجح C (`verified_png`). ملف `dolittle-3.31.zip` المحلي تالف
(ليس أرشيف zip صالحًا)، فبقي Dolittle دون إثبات.

مشهد كامل مترابط: `scripts/e2e_pen_scene.py` (AnimCJK ← PyMO ← Librosa ← Blender + MP4)،
وكشف الحالة الموحد: `scripts/workforce_status_173.py`.

الأدلة: `docs/verification/20261204-windows/` (JSON الفحص الكامل، صور الدفعة، إيصال المشهد)، والكشف `docs/verification/STATUS_173_20261204.csv`.

## الدفعة السابعة: Dart وFactor وEzhil (ويندوز 11، 2026-12-04)

`workforce_dec4_batch7.py`: كل لغة تشغّل برنامجًا ثابتًا يحسب نفس منحنيي ورقة C#
بأعداد صحيحة. تُطابق النقاط الـ٦٦ حساب De Casteljau الدقيق قبل أن يرسمها القلم.
خرجت صورة القلم متطابقة بالبايت للغات الأربع (`38f13f24…`)، فهي تحقق متبادل بين
أربعة محركات مستقلة.

| البند | الملف تحت `--extension-profiles` | الأصل والبصمة |
|---|---|---|
| Dart | `dart-native/dart-sdk` من `dartsdk-windows-x64-release.zip` 3.14.2 | الأرشيف يطابق ملف `.sha256sum` الرسمي `8b30218b…`؛ `dart run` (VM). |
| Factor | `factor-native/factor` من `factor-windows-x86-64-0.100.zip` | لا ينشر factorcode.org بصمة؛ ثُبّتت بصمة أول تنزيل `547fa409…` وبصمتا `factor.com` و`factor.image`. |
| Ezhil | `ezhil-native/venv` (بيئة Python معزولة) وأرشيف المصدر `d70279e4e663` | لغة برمجة بكلمات تاميلية. إصدار PyPI ‏0.99 يستورد `time.clock` الذي حُذف في Python 3.8، فلا يعمل على 3.12؛ استُعمل فرع `main` الرسمي (1.0rc0) دون تعديل. الترخيص GPL-3.0. |

المسارات الثلاثة ويندوز x64 فقط في هذه الدفعة.

الأدلة: `docs/verification/20261204-windows/verification_batch7.json`، والكشف بعد الدفعة: ٨٣ شغّال حاليًا، ٨٦ محتاج اعتماد أو محوّل، ٤ مراجع بحثية.

## تحقق إضافي على Linux x86-64: ٥ ديسمبر ٢٠٢٦

يُعاد تشغيل هذه الأدوات من مصادر ثابتة في وقت الاختبار؛ لا ينزّل المحرك
برامج تلقائيًا ولا يستقبل كودًا من المشروع. استعمل صفحة المصدر للتحقق من
الإصدار وجهّز ملفات التشغيل في مجلد معزول خارج المستودع.

| البند | ملف التشغيل | ما اختُبر |
|---|---|---|
| BQN | `dec5-bqn/BQN` من [CBQN v0.12.0](https://github.com/dzaima/CBQN/tree/v0.12.0) | برنامج مصفوفات BQN أصلي يحسب منحنيين (٦٦ نقطة). تُقارن النقاط بحساب De Casteljau مستقل قبل التصيير. |
| Wa | `wa-native/wa.zip` من [Wa v1.8.0](https://github.com/wa-lang/wa/releases/tag/v1.8.0) | ترجمة برنامج Wa فعلي إلى WebAssembly وتشغيل الناتج والتحقق من ٦٦ نقطة. `Wa` و`WaPEN` بندان مستقلان. |
| Ezhil | `ezhil-native/`، أرشيف [Ezhil](https://github.com/Ezhil-Language-Foundation/Ezhil-Lang) المثبّت في الدفعة السابعة و[Open-Tamil 1.1](https://pypi.org/project/Open-Tamil/1.1/) | تشغيل اختبار Tamil نفسه على Linux؛ لا يُحسب بندًا إضافيًا فوق نتيجته التاريخية على Windows. |
| Geogram | `dec5-geogram/source` ومجلد `build` من وسم [v1.9.10](https://github.com/BrunoLevy/geogram/tree/v1.9.10)، يبلّغ وقت التشغيل عن 1.10.0 | حساب Delaunay حقيقي لـ١٤ مثلثًا، مقارنة باختبار دائرة مستقل، ورسم ٢٤ حافة. |
| Enoki | `dec5-enoki/source/include` من [Enoki v0.1.0](https://github.com/mitsuba-renderer/enoki/tree/v0.1.0) | يترجم G++ برنامجًا بـ Enoki Float4 وSSE4.2، يتطابق مع مرجع عددي لوردة من ٦٥ نقطة ويصيّرها القلم. |

بناء CBQN المفحوص على Debian x86-64 مع GCC 14.2.0، دون تثبيت نظامي:

```sh
git clone --depth 1 --branch v0.12.0 https://github.com/dzaima/CBQN.git /tmp/CBQN
cd /tmp/CBQN
git rev-parse HEAD  # b4db324a99d6590d91b9b09bc36847f3254c1543
git submodule update --init build/bytecodeSubmodule
git -C build/bytecodeSubmodule rev-parse HEAD  # 156b47caf895f6706811c5c34bbbbaf192b8018b
make c-makeonly FFI=0 REPLXX=0 j=3
sha256sum BQN  # 9bc69dc6894deda1001081332fcb3b84164969a5c7f4e7f6bcfaad2d78d53569
```

لا تُنفّذ نسخة أخرى ببصمة مختلفة؛ قد يختلف الملف التنفيذي مع مترجم أو
إعداد بناء آخر، ويحتاج عندها إلى إعادة تحقق بدل تعطيل فحص البصمة. الإصدار
الأكثر صرامة يربط Wa بأرشيف GitHub Linux amd64 وملفه التنفيذي ذوي البصمتين
في وحدة العمل. يتحقق اختبار Enoki من بصمة شجرة الترويسات الأصلية.

```sh
PYTHONPATH=engine python engine/rose.py pen workforce-verify \
  --only BQN --only Wa --only Enoki --only Ezhil --only Geogram --extension-profiles /trusted/profiles \
  --out /tmp/pen-dec5-proof --approve-run --approve-write --require-all
```

قد تتطابق صور Wa وBQN لأنهما ينفّذان نفس هندسة الاختبار؛ دليل كل مسار
هو التنفيذ المستقل ونتائجه العددية وبصمته الخاصة، لا مجرد اختلاف ملف الصورة.
هذه أدلة لمهام فنية محددة، لا اعتماد لكل قدرات الأداة.

## تحقق Linux بعد الدمج (٦ ديسمبر)

اختبرنا خمسة مسارات جديدة عبر أمر التحقق نفسه: APL وOdin وGeometry Central
وPenrose تولّد هندسة يراجعها القلم ويرسمها، وExcalidraw يصيّر إطارًا حقيقيًا من
القلم بمحركه الأصلي. [التثبيت المعزول وبصمات الأدلة](verification/20261206-linux/)
لا تعني تثبيت هذه الأدوات مع الاستوديو أو إثبات تشغيل بقية الفهرس.

## دفعة ٧ ديسمبر ٢٠٢٦

[سجل ١٧٣ بندًا وإثباتات التشغيل](verification/20261207-linux/PROFILES.md).
أربعة مسارات جديدة: SeExpr وTIC-80 وtldraw (بيئة تطوير محلية فقط)
وBASIC-256 (نسخة WASM الرسمية، لا نسخة سطح المكتب).
الإجمالي ٩٦ مثبتًا، منها ٧١ في فحص Linux الحالي و٢٥ بأدلة سابقة؛
٧٣ مسارًا لم يثبت تشغيله، و٤ مراجع بحثية. الإضافات اختيارية وليست
اعتماديات للتثبيت الأساسي.
