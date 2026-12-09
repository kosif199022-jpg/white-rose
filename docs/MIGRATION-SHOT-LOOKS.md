# تدرّج الألوان أثناء التصدير

تستخدم الوردة مقابض `look.grade` على الإطارات نفسها. أضف حقل `grade`
للقطة معينة في `produce` أو لمقطع في `local_edit`:

```json
{"kind":"draw","source":"night-rain.json","frames":32,
 "grade":{"knobs":{"temperature":-65,"contrast":10,"saturation":12}}}
```

يمكن إضافة `mood` من الأسماء المعروفة في `look.grade` ووضع تعديلات فوقه
في `knobs`. تُرفض الملفات والمسارات الخارجية داخل `grade`. تُحسب شبكة
ألوان 17³ وتُطبّق بمرشح [FFmpeg lut3d](https://ffmpeg.org/ffmpeg-filters.html#lut3d).
المعادلات نفسها من `look_grade.grade_pixel`، مع استيفاء RGB بين نقاط
الشبكة؛ هذا ليس تحويل HDR أو معالجة كاميرا RAW.

يتغيّر اللون داخل المشهد قبل الحواف السوداء والانتقالات والترجمة المرسومة،
ولا تتغيّر مدد اللقطات أو الترجمة أو طريقة معالجة الصوت. اللقطات من غير
`grade` أو بمقابض محايدة لا تمر بمرشح الألوان. يسجل `shot_looks` في
سجل التصدير حدود الإطارات والمقابض وبصمة جدول الألوان.

```sh
python -m white_rose.produce examples/look-render-production.json shot-looks.mp4
```

المثال يعرض مشهد المطر نفسه ببرودة ثم بدفء خلال أربع ثوانٍ.
