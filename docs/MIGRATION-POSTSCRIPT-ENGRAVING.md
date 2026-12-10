# نقش دوّار متحرك بـPostScript

الوردة البيضاء تشغّل عامل PostScript مرفق لرسم نقش بخطوط دقيقة متداخلة.
Ghostscript يحسب المسارات الفعلية، والوردة تحرّك ظهورها وتجمعها مع بقية المشهد.
التنفيذ ده يضيف اختيارًا جديدًا خارج حصر الـ١٧٣ الأصلي؛ لا يغيّر حالة الحصر.

أضف طبقة `{"language":"postscript","seed":18,"window":[0.06,0.91]}` داخل
لقطة `language`، أو شغّل:

```sh
python -m white_rose.produce examples/postscript-engraving/production.json postscript.mp4
```

المطلوب: تثبيت موثوق ومحدّث من Ghostscript 10 أو أحدث وFFmpeg.
على ويندوز يُبحث عن `gswin64c` أو `gswin32c`؛ اختبار الإخراج الحالي على لينكس.
المدخل رقم فقط: لا يوجد استيراد لملفات PostScript/EPS أو تشغيل سكربتات المشاريع.

مصدر فكرة النقش: [مدرسة Guilloché في أطلس القلم الحي](https://github.com/kosif199022-jpg/living-pen/blob/66e7ca7872ac763009a977b6e198fbaaaed33e44/engine/style_atlas_index.py#L106-L112).
[دليل تشغيل Ghostscript](https://ghostscript.readthedocs.io/en/latest/Use.html)
