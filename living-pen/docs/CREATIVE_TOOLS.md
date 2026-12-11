# أدوات القلم الحي الإبداعية

الحزمة اختيارية ومحلية، ولا تربط حسابًا خارجيًا أو تطلب خدمة مدفوعة.
التوصيلات أدناه لا تضيف بنودًا إلى كشف ربط اللغات والأدوات الـ١٧٣.

```sh
PYTHONPATH=engine python engine/rose.py pen creative-tools
```

| المصدر | ما يُشغّل من القلم | الحد الحالي |
|---|---|---|
| [Lemo-Opuscar](https://github.com/lemomo-ai/lemo-opuscar) | `creative-ink`: يحسب محرك الحبر الأصلي مواضع وسماكات الشعيرات من ضربات القلم؛ يرسمها القلم فوق ورق واشي. `creative-compose`: أربع معالجات أصلية في القلم للحبر المائي والألوان المائية ودفتر الرسم والطباعة الخشبية. | يُفهرس ٩٩ ستايل، لكن لا يشغّل ديموهاتها. المصيّر النهائي للحبر من القلم، لا المصيّر الأصلي الكامل للمشروع. |
| [Manim Community](https://github.com/ManimCommunity/manim) | `creative-manim`: يصل هندسة القلم بـManim 0.19.1 لإنشاء فيديو تعليمي قصير برسم تدريجي واختياريًا شبكة إحداثيات. | ليس منفذًا عامًا لكود Python أو LaTeX من المشاهد. |
| [PixelFX](https://github.com/patch-gg/pixelfx) | `creative-pixelfx`: يشغّل الأصل المعتمد من confetti وcoin-collect وbubbles فوق طرف الضربة، وينتج PNG. | قائمة سماح من ٣ مؤثرات، وليست استيراد كل المؤثرات. |
| [Librosa](https://github.com/librosa/librosa) | `creative-beats`: يحلّل صوتًا محليًا ويُخرج نقاط الإيقاع وأرقام الإطارات، ويوقّت ظهور الضربات غير المجدولة عندما تكفي النبضات. | تقدير آلي للإيقاع. يحافظ على توقيت الضربات المكتوب مسبقًا. |
| [Video Shotcraft](https://github.com/Vincentwei1021/video-shotcraft) | `creative-catalog`: ١٢٤ بطاقة و١٥٠ تنويعًا من الفهرس المثبّت. `creative-compose`: يحوّل أزمنة المشاهد والإيقاع إلى ظهور الضربات وحركة كاميرا ثنائية الأبعاد، مع أربع وصفات محلية. | محوّل بيانات للقلم، ليس تشغيل Remotion أو نسخ عروض Shotcraft. |
| [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) | `creative-blender`: ملف Blender أصلي يُعاد فتحه للتأكد من المنحنيات ومعرّفات الضربات وألوانها وأبعادها. | تسليم ملف قابل للتعديل لفتحه يدويًا في جلسة مخوّلة؛ غير متصل بإضافة MCP مباشرة. |
| [React Three Rapier](https://github.com/pmndrs/react-three-rapier) | `creative-rapier`: يشغّل React Three Rapier 2.2.0 ومحرك Rapier WASM للهبوط والارتداد، ثم ينقل الحركة إلى ضربة قلم كـSVG متحرك أو JSON. | اختبار أصلي محدّد لجسم واحد، وليس محاكاة أي مشهد 3D يرسله المستخدم. |

## وصفة جاهزة للرسم واللقطات

يلزم Node.js 24 لاختبار فرشاة Lemo في العملية المعزولة. يُنزّل سكربت
الملف التعريفي خمسة ملفات فقط من المصدرين الموثوقين؛ يتحقق من SHA-256 لكل
ملف، ولا ينفذ أيًا منها وقت التنزيل.

```sh
python scripts/fetch-creative-recipes.py ./creative-profiles
S=engine/living_pen/sample_paper_rose.json
PYTHONPATH=engine python engine/rose.py pen creative-catalog --profile ./creative-profiles
PYTHONPATH=engine python engine/rose.py pen creative-ink "$S" --profile ./creative-profiles \
  --frame 55 --out ink.png --approve-write
PYTHONPATH=engine python engine/rose.py pen creative-compose "$S" \
  --shot draw-svg-trace --shot-plan ./creative-profiles/shot-plan.json \
  --out shot.json --approve-write
```

يمكن لآخر أمر إضافة `--style ink-wash` واختيار PNG أو MP4 بدل JSON، طالما
بقي المشهد ضمن ميزانية بيكسلات المحرك. لا تُقرأ أوامر أو نصوص أو روابط
وسائط من ملف خطة اللقطات. ومدخلات المصدر هي
[ترخيص Lemo](https://github.com/lemomo-ai/lemo-opuscar/blob/439b98af08b04400f8fd8a8dd19cd773c0c96532/LICENSE)
و[ترخيص Shotcraft](https://github.com/Vincentwei1021/video-shotcraft/blob/c358f0c84e17d731fd4b16a96b4389675c8dc4bd/LICENSE).
تبقى حقوق المواد الخارجية لكل صاحبها، ولا تُضمَّن الديموهات أو الخطوط أو الصوت هنا.

## ملفات التشغيل الاختيارية

- **Librosa:** اختُبرت حزم Linux x86-64 لـPython 3.12 بقفل
  `requirements-creative-audio-linux-x64.lock`، داخل بيئة منفصلة:
  `python -m pip install --only-binary=:all: --require-hashes -r requirements-creative-audio-linux-x64.lock`.
  استعمل Python تلك البيئة لتشغيل `pen creative-beats AUDIO --fps 24 --out beats.json --approve-write`.
- **Manim:** حضّر Python موثوقًا مع Manim Community 0.19.1 وCairo وPango
  وFFmpeg؛ مرّر المسار إلى `creative-manim --runtime-python`. لا تُنزّل أصولًا
  أو مشاهد Python باسم المستخدم.
- **PixelFX:** استخدم نسخة محلية من المرجع الرسمي MIT عند
  `5294518ce7c72e48b6100a744596e0acf57f2826` مع Node.js 22.13+
  ومررها إلى `creative-pixelfx --profile`. يرفض المحوّل أي اختلاف في بصمات
  الملفات المعتمدة. تُشغَّل نسخة معزولة للملفات المحدّدة فقط.
- **Blender:** استعمل Blender مثبتًا موثوقًا على PATH، من غير تشغيل إضافة
  MCP. أنشئ الملف بـ`creative-blender SCENE --frame N --out new.blend --approve-write`.
- **React Three Rapier:** انسخ ملفات `creative-rapier.package.json` و
  `creative-rapier.package-lock.json` من `engine/living_pen/workers` إلى
  `package.json` و`package-lock.json` داخل مجلد منفصل. ثبّت بقفل npm عبر
  `npm ci --ignore-scripts --no-audit --no-fund` ثم مرّره إلى
  `creative-rapier SCENE --stroke ID --profile PROFILE --out drop.svg --approve-write`.

الاختبارات تستخدم أمثلة أصلية للقلم، ولا تُثبت أدوات على جهاز المالك ولا
تشغّل خادمًا خارجيًا.
