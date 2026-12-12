# مسارات كتب الوردة البيضاء — 2026-12-12

أمر المالك 2026-12-12 12:51: تطوير قدرات الوردة البيضاء بقراءة كتب في
الريندر، البليندر، الثري دي، الرسم، التحريك بالكود، ولغات البرمجة اليابانية.

## قواعد ثابتة
- كتاب يُحسب فقط إذا قُرئ كاملًا؛ الجزئي يُوسم PARTIAL ولا يُحسب.
- الدروس قواعد وأفكار بكلماتنا + كود أصلي قابل للتشغيل؛ لا نصوص كتب ولا صفحات ممسوحة.
- الترخيص يُدوَّن لكل مصدر؛ الكوبي لفت لا يُضمَّن.
- كل دفعة: قدرة موصولة حقيقية + اختبارات + إثبات تشغيل، ثم رفع main.

## نقطة البداية (متحقق 2026-12-12)
- القدرات المسجلة محليًا: 330 (doctor 330)، آخر HEAD بعيد معروف a47ebdf (مزامنة movelib).
- التغطية القائمة: render 14 (تشغيل/تصدير، لا محرك تتبع أشعة)، motion 12،
  visual 20، rig 3، film.blendermcp + film.blender_connect، visual.perspective.
- دروس القلم الحي: 615 درسًا؛ الرسم مغطى بكثافة (~902 ملف في teach/drawing)،
  GRAPHICS_SCOUT غطى WebGL/Three.js/p5؛ غائب موثق: Nature of Code، Real-Time Rendering،
  Book of Shaders، وكتاب Ruby كامل.

## الدفعة الأولى (جارية)
| المسار | المصدر | القدرة المستهدفة |
|---|---|---|
| ريندر | Ray Tracing in One Weekend (Shirley، مفتوح) | render.pathtrace |
| بليندر | Blender Manual — Python scripting (CC BY-SA) | blender.bpyscene |
| ثري دي | 3D Math Primer (Dunn، PDF حر) | three.meshkit |
| رسم | كتاب ملكية عامة في فجوة غير مغطاة (يحدده العامل) | visual.* |
| تحريك بالكود | The Nature of Code (Shiffman، CC BY-NC-SA) | motion.procedural |
| ياباني | Ruby in Twenty Minutes + mruby + Siv3D + JLREQ | jp.rubytext / jp.creativesketch |

## مرشحون لاحقون (يُستكمل من تقارير الاكتشاف)
- ريندر: Ray Tracing: The Next Week / Rest of Your Life، PBRT (جزئي)، Real-Time Rendering.
- بليندر: كتب Scribd في bpy والأنيميشن، Blender Studio open movies docs.
- ثري دي: Watt 3D Graphics، Ganovelli WebGL (مكشوف)، Game Engine Architecture.
- رسم: حسب فجوات teach/DRAWING.md.
- تحريك: Book of Shaders، Generative Design (مكشوف)، Animator's Survival Kit (مكشوف).
- ياباني: Programming Ruby (Pickaxe)، Siv3D reference كامل، DxLib، HSP، Mind.

## سجل الدفعات
- دفعة 1 (2026-12-12): قدرات 330 ← 337 محليًا (doctor 337)، 78 اختبارًا ناجحًا.
  كتب قُرئت كاملة: Ray Tracing in One Weekend (Shirley، CC0، 15 فصلًا)،
  A Theory of Pure Design (Ross 1907، ملكية عامة).
  جزئي معلن لا يُحسب: 3D Math Primer (Dunn)، The Nature of Code (Shiffman، CC BY-NC-SA)،
  Blender Manual bpy (CC BY-SA)، Ruby in Twenty Minutes + mruby + Siv3D Basics + JLREQ (أقسام).
  قدرات: render.pathtrace، blender.bpyscene، three.meshkit، visual.notan،
  motion.procedural، jp.rubytext، jp.creativesketch.
  الرفع: بانتظار مزامنة remote (HEAD 20a195e وقت الإعداد) ثم رفع ويب على دفعات.
