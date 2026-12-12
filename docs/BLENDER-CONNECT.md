# الخطوة صفر: ربط Blender واختبار الاتصال

قبل أي فيلم ثلاثي الأبعاد بالكود شغّل `film.blender_connect`. `ready: true` يعني أن الفحص بلا واجهة نجح. المنفذ وحده لا يثبت جاهزية MCP؛ اختبره من العميل قبل استخدامه.

| الوضع | ماذا يفحص |
| --- | --- |
| `auto` (الافتراضي) | يبحث عن Blender، ويفحص منفذ Blender MCP المحلي، ويشغّل الاختبار بلا واجهة إذا `run_test: true`. |
| `mcp` | منفذ Blender MCP على `127.0.0.1` فقط (الافتراضي 9876). |
| `headless` | `blender -b --factory-startup` مع سكربت الفحص `white_rose/_blender_connect_check.py`. |

```sh
echo '{"run_test": true, "render": true}' > p.json
python -m white_rose run film.blender_connect p.json
```

اختَر برنامج Blender من إعداد المضيف: متغير `BLENDER`، ثم PATH، ثم مسارات التثبيت المعروفة.
المسار المطلق في `blender` قد يُفحص، ولكن لا يُشغّل إلا إذا طابق برنامج المضيف.

سكربت الفحص يقرأ الإصدار والمحركات، ينشئ مجسمًا في المشهد ثم يحذفه، ومع `render: true`
يرندر إطار Workbench بحجم 32×32 في مجلد مؤقت. لا يفتح اتصالًا ولا يغيّر إعدادات المستخدم.

## تسجيل Blender MCP في أداة الذكاء

النتيجة تعيد في `mcp_register` أمر التسجيل لـClaude Code وGemini CLI وVS Code/Copilot.
خادم MCP وإضافته في Blender من طرف ثالث (GPL-3.0-or-later من الإصدار 2.4.0)؛ صاحب الجهاز
يثبّتهما بموافقته، والوردة لا تثبّت شيئًا. بعد التشغيل، `film.blendermcp` يحدد الأدوات
المسموح بها.

## جسر الملفات

مذكور كبديل معلن فقط (`state: not_started`) ولا يُشغَّل من الوردة: تشغيل ملفات بايثون من
مجلد وارد بلا مراجعة خطر.

## المصدر

الخطوة مدروسة من [Code Animation Film لخالد الرفاعي](https://github.com/drkhaledalrefay-coder/code-animation-film-skill/tree/74007016051542dd0c6ce48a13b9ca82af51bf41)
(MIT، الالتزام `7400701`). سكربت الفحص والعقد مكتوبان للوردة من الصفر؛ النسخة المرجعية
تحت `vendor/code-animation-film/` كما هي.
