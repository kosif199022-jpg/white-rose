# رسم Pencil Code وDXOpal داخل الوردة

أمران اختياريان محليان؛ لا مواقع تفاعلية ولا تنفيذ أكواد يكتبها المستخدم. يشغّلان عينتين أصليتين من [القلم الحي عند b9a18d0](https://github.com/kosif199022-jpg/living-pen/tree/b9a18d0aeeae56f5c5384c25863d4781c316a51f) ثم يخرجان SVG قابلًا للتعديل. يعتمد Pencil Code على CoffeeScript والسلحفاة في عينة ٣٧ نقطة، وDXOpal على Ruby عبر Opal وCanvas في عينة ١٧ نقطة؛ يتحقق الثاني من كل بكسلات اللوحة البالغ عددها ٣٢٬٢٥٦.

```sh
python -m white_rose.browser_art pencil /path/to/profile spiral.svg
python -m white_rose.browser_art dxopal /path/to/profile marks.svg
```

الملف الشخصي يتطلب Linux x86-64 مع Node ودعم عزل Chromium ومكتباته المضيفة. ضَع فيه الملفات المطابقة لبصمات `FILES` في المحوّل:

- `shell.zip`: [متصفح الاختبار Headless الخاص بـGoogle 131.0.6778.0](https://storage.googleapis.com/chrome-for-testing-public/131.0.6778.0/linux64/chrome-headless-shell-linux64.zip)، للاختبار المعزول فقط، وليس للتصفح اليومي.
- `playwright.tgz`: [Playwright Core 1.49.1](https://registry.npmjs.org/playwright-core/-/playwright-core-1.49.1.tgz).
- `turtlebits.js`: [حزمة Pencil Code الرسمية](https://pencilcode.net/turtlebits.js) للمسار الأول.
- `dxopal.min.js`: الملف `build/dxopal.min.js` داخل [DXOpal 1.6.0](https://rubygems.org/downloads/dxopal-1.6.0.gem) للمسار الثاني.

تُراجع البصمات قبل التشغيل. تبقى حماية المتصفح مفعّلة، وتُحظر طلبات الصفحة الخارجية. لا يُضمّن المتصفح أو المكتبات في إصدار الوردة. ترخيص أجزاء المحوّل المأخوذة من القلم الحي MIT، والإشعار في [دليل PhysX](PHYSX-ART.md).
