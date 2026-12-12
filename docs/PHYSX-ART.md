# رسم مسار ارتداد من PhysX الحقيقي

هذا تشغيل اختياري محلي لمسار ثابت: حركة كرة خفيفة ضمن تجربة رسم، ثم تصدير مسارها إلى SVG. ليس محرك فيزياء عامًا ولا يعتمد على تثبيت القلم الحي.

```sh
python -m white_rose.physx_art /path/to/reviewed/profiles bounce.svg
```

يتطلب Node حديثًا يدعم VM modules وإعداد `dec11-physx/` تحت مجلد الملفات الذي اخترته. يجب أن يضم ملفي `physx-js-webidl.mjs` و`physx-js-webidl.wasm` من الإصدار 2.9.1 بالمقاسات والبصمات نفسها المذكورة في الكود. لا تحميل أو تثبيت تلقائي. غياب الملفات أو اختلافها يفشل قبل تشغيل المحرك. التقرير يميّز تشغيل WASM عن ملف تنفيذي أصلي. المخرج مسار ثابت في SVG، وليس ملف فيديو.

أعيد ربط محوّل واختبار القلم الحي (الفرع `moon/workforce-physx`، الالتزام [d3aa874](https://github.com/kosif199022-jpg/living-pen/tree/d3aa874d46030f2d2a8354f64923004e4b1d3484)) داخل الوردة مع إخراج SVG. لا تتضمن الحزمة ملفات مكتبة PhysX أو ملفات مملوكة لطرف ثالث؛ مدخلات المحرك موجودة خارجها. مصدر الوسيط: [physx-js-webidl](https://github.com/fabmax/physx-js-webidl).

## ترخيص الأجزاء المأخوذة من القلم الحي

```
MIT License

Copyright (c) 2026 kosif199022-jpg

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
