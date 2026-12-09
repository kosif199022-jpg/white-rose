# 0.6.15: كتابة عربية منضّدة داخل خط الإنتاج

المسار يعيد تنفيذ الأفكار التي ثبتت في
[كتابة القلم الحي](https://github.com/kosif199022-jpg/living-pen/blob/28fe83339a66ff2b96779d0897cc0f944ce8ad50/README.md)،
[دليل الوردة الحمراء](https://github.com/kosif199022-jpg/golden-dragon-alloy-private/blob/cf87f36ff1301763f1b7c57f3103147cba7a0fd2/red-rose/references/DUA_REELS_PLAYBOOK.md)
و[أمر الترجمة في KOSIF One](https://github.com/kosif199022-jpg/kosif-one/blob/2529473ff7770ca33eebc4010dff605d7e4619d4/tools/kosif-montage-motion/scripts/kmotion.py).
الكتابة تتبني من النص الموقّت لا من بكسلات فيديو مرجعي؛ التشكيل عبر
libass داخل FFmpeg، وخط Noto Naskh Arabic المحلي وحدّ تباين.
التنفيذ لا يستورد أي مستودع ولا ينسخ خطوطه أو صوره.

## الاستخدام
```sh
PYTHONPATH=. python examples/arabic-captions/build.py /tmp/new-wr-arabic
python -m white_rose.produce /tmp/new-wr-arabic/production.json /tmp/arabic-demo.mp4
```

يدعم `burn_captions.style` القيم `warm` و`white`، ويتطلب FFmpeg
بفلتر ASS وFontconfig و[Noto Naskh Arabic](https://github.com/notofonts/arabic)
مثبتًا مسبقًا (OFL، لا تنزيل آلي). بدون الحزمة يظهر خطأ محدد ولا ينتج فيديو
يدّعي التطابق. يعتمد على مقاطع قصيرة من نص عادي معتمد، من SRT أحادي السطر
أو `words` موقّتة؛ لا HTML ولا تحكم ASS ولا إعادة صياغة. إذا طول سطر
يُقسم من محرر المشروع. لا يستخرج الكلام أو يطابق خط المرجع تلقائيًا.
الترجمة المرئية على أقرب فريم يستحق الظهور وفق الوقت، وملف SRT المستقل
يحتفظ بأوقات المللي ثانية. لا يُعاد ترميز حزم AAC لإضافة الكتابة؛
يُفك الناتج كاملًا وتُراجع أوقات الفريمات. مثال الجبال والمطر بمواد أصلية فقط.
