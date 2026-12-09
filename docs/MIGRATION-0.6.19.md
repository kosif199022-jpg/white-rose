# 0.6.19: رصيف نيون بـBash وAWK

Bash يرسم منظور الرصيف، وAWK يرسم الحلقات المضيئة ونقط السماء. كل مولّد يرسل ضربات قابلة لإعادة الرسم، ويصنع المحرك الفيديو النهائي. الاختيار يبقى من ١٠ لغات مربوطة، لكن حد اللقطة ٨ طبقات و١٠٠ ضربة.

```sh
python -m white_rose.language_layers --check
python -m white_rose.produce examples/language-layers/windows-shell-production.json harbor.mp4
```

يحتاج المثال Bash وAWK وFFmpeg/ffprobe. يمكن إتاحة Bash وAWK المرفقين مع Git for Windows في PATH للجلسة فقط. لا يُعدّل النظام أو ينزّل برامج. تُشغّل نصوص المشروع المرفقة فقط من دون ملفات تهيئة Bash، ولا يقبل المستخدم أمرًا أو وسيطات أو سكربتًا خارجيًا. لم يدخل PowerShell في هذه الدفعة لأن سياسة ويندوز على الجهاز المختبر منعت تشغيل ملفه.
