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

## Punctual: تحويل الرسم البرمجي إلى SVG قابل للتعديل

```sh
python -m white_rose.browser_art punctual /path/to/profile motif.svg
```

هذا مسار عينة ثابتة على Linux x86-64 مع Python Pillow: يتطلب `shell.zip`
أعلاه و[`punctual.js` الأصلي عند 67f84659](https://github.com/dktr0/Punctual/blob/67f846599108ef5179067ad4bf9e1c084bddd8b6/punctual.js).
لا يتطلب Node أو Playwright لهذا الخيار. بصمة JavaScript:
`9c66299d748f0b84fd76cb2427aa09757c95e9d68d48457f60c0b930f2db8b2d`.
لا يُنقل JavaScript المرخّص GPL إلى الوردة ولا يتصل الاختبار بخادم.
تظل حماية المتصفح مفعّلة.

تُقاس حدود ٣ أشكال لونية من خرج WebGL2 الفعلي ثم تُحفظ
كثلاثة مسارات مغلقة منفصلة على خلفية شفافة. في الإثبات كان الناتج
٩٨ رأسًا مقيسًا، وأعاد Inkscape فتح الرسم بألوان المراكز الثلاثة نفسها.
استُلهم المسار من [اختبار القلم الحي #22](https://github.com/kosif199022-jpg/living-pen/pull/22)
مع إعادة تنفيذ استخراج الحدود والتحقق داخل الوردة. لا يشغّل هذا الخيار
برامج المستخدم، ولا يقدم الصوت أو التحريك المباشر أو إثبات GPU.
