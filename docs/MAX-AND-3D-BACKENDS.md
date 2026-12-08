# 3ds Max كبديل فعلي للرندر، لا مجرد اسم

عند تحديد **3ds Max بدل Blender**، فحص الوردة يختار مسار Max، ولا
يعتبر Blender متطلبًا ما لم تطلبه صراحة. هذه خيارات المضيف:

1. **جهاز Windows خاص أو سحابي:** نسخة Windows المدعومة للإصدار،
   و3ds Max مرخّص وملحقات وخامات المشهد، ومحرّك رندر يشتغل في بيئة
   الجهاز. 3ds Max 2027 موثق على Windows 11. Autodesk تذكر أن دعم
   الاستكشاف الفني لبيئات المحاكاة الافتراضية محدود. لازم تُراجع صلاحية الترخيص.
2. **Autodesk Platform Services (APS):** خدمة موثقة تشغّل 3ds Max Batch
   بالسحابة، وتدعم حالات مثل معالجة ‎.max‎ والرندر عبر MaxScript أو Python
   وملحقات مناسبة. تحتاج حسابًا وتطبيقًا وصلاحيات واستيثاقًا وضوابط تكلفة
   وإذن رفع الأصول. لا تفترض دعم كل ملحق أو GPU. الوردة تفصل هذا المسار
   في الحصر لكن لا تنشئ حسابًا أو ترسل أي job للسحابة.
3. **السحابة الحالية للوردة (Linux):** تصلح للبرومبت والفحص والمونتاج،
   ولرندر Blender إذا كان متاحًا، لكنها ليست مضيف Windows لـ3ds Max.

```sh
python -m white_rose.studio_ready preflight "بأقصى قوة استخدم 3ds Max بدل Blender"
python -m white_rose.studio_ready preflight "رندر 3ds Max على Autodesk APS" --mode pro
python -m white_rose.max_job examples/max-one-frame.json
```

أمر Max Job يولّد **خطة معاملات فقط** لفريم واحد من مشروع يملكه المستخدم،
ولا يشغّلها. بعد إذن المستخدم، وعلى ويندوز مرخص، جهّز إطار معاينة من
مشهد موثوق بملحقات معتمدة وخامات موجودة. خُد تسلسل PNG نظيف لمرحلة
التجميع بـFFmpeg، وأعد دمج الصوت والترجمة وفق شروط العمل. لا تفتح ملفات
مشاهد أو تنفّذ سكربتات ماكس غير موثوقة.

بدائل إضافية في سجل الكمبيوتر: **Maya** لتجهيز وتحريك الشخصيات،
**Cinema 4D** للموشن والـMoGraph، **Houdini/Karma** للمحاكاة وUSD،
**Unreal Movie Render Queue** للإخراج الآني، و**Natron** لتركيب الطبقات.
هذه بطاقات متطلبات حاليًا، لا رندر متحقق عبر الوردة.

مصادر Autodesk:
- [متطلبات 3ds Max 2027](https://help.autodesk.com/view/3DSMAX/2027/ENU/?caas=caas%2Fsfdcarticles%2Fsfdcarticles%2FSystem-requirements-for-Autodesk-3ds-Max-2027.html)
- [تشغيل Max في بيئات افتراضية](https://www.autodesk.com/support/technical/article/caas/sfdcarticles/sfdcarticles/Running-3ds-Max-and-Maya-in-Virtual-Environments.html)
- [معاملات 3dsmaxcmd](https://help.autodesk.com/cloudhelp/2021/ENU/3DSMax-Rendering/files/GUID-E5239450-557C-4F51-8DBE-B9BE22F881CA.htm)
- [خدمة Autodesk Automation API](https://aps.autodesk.com/en/docs/design-automation/v3/overview)
