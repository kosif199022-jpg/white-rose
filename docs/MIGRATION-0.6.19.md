# 0.6.19: رصيف نيون بثلاث لغات

Bash يرسم منظور الرصيف، وAWK يرسم الحلقات المضيئة ونقط السماء، وWindows PowerShell يرسم انعكاسات الضوء. كل مولّد يرسل ضربات قابلة لإعادة الرسم، ويصنع المحرك الفيديو النهائي. الاختيار يبقى من ١١ لغة مدعومة، لكن حد اللقطة ٨ طبقات و١٠٠ ضربة، وليس تشغيل الـ١١ في لحظة واحدة.

```sh
python -m white_rose.language_layers --check
python -m white_rose.produce examples/language-layers/windows-shell-production.json harbor.mp4
```

يحتاج المثال Bash وAWK وWindows PowerShell وFFmpeg/ffprobe. يمكن إتاحة Bash وAWK المرفقين مع Git for Windows في PATH للجلسة فقط. لا يُعدّل النظام أو ينزّل برامج. تُشغّل نصوص المشروع المرفقة فقط من دون ملفات تهيئة Bash، ولا يقبل المستخدم أمرًا أو وسيطات أو سكربتًا خارجيًا. لو سياسة ويندوز تمنع السكربتات، لا يحصل تجاوز لها.
