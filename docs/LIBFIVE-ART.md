# رسم منحنيات من libfive

`python -m white_rose.libfive_art /path/to/profiles contour.svg`

المخرج رسم SVG ثابت قابل للتعديل: حلقة وست نقاط محيطة بها. المحرك الأصلي يحسب ثمانية حدود، ثم تستخدم الوردة القياسات الفعلية من دون استبدالها بحلقات محاكاة. التجربة لا تدعم النمذجة العامة أو ملفات مشاريع عشوائية.

يلزم Linux x86-64، ومترجم النظام `/usr/bin/cc` ومكتبات التشغيل، وملفا `dec11-libfive/libfive.h` و`dec11-libfive/libfive.so` خارج الحزمة. يقبل الأمر بصمتَي ترويسة ونسخة مكتبة مدققة بعينها. لا يُنزّل المكتبة أو يثبتها. الاختبار استخدم Debian 13 وGCC 14.2، وبناء libfive بدون `-march=native` وبدون RPATH وبربط Zlib الديناميكي؛ الملف الناتج جُرّد من معلومات التنقيح. البصمات مثبتة في `white_rose/libfive_art.py`؛ بناء مختلف ليس بديلًا معتمدًا حتى يُراجع.

المحوّل وعينة C من [مسار القلم الحي عند 4cc47d7](https://github.com/kosif199022-jpg/living-pen/tree/4cc47d7d260f838d3d3741aee27265b1b95b3855) (MIT، إشعار الترخيص في [دليل PhysX](PHYSX-ART.md)). المكتبة غير مضمّنة، ومصدرها [libfive عند 918387a](https://github.com/libfive/libfive/tree/918387a9220dbac2f7ab32fb35e274c6794439cf).
