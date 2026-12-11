# منهج تعليم القلم الحي — كيف نعلّم القلم من الكتب

**المستودع:** kosif199022-jpg/living-pen («القلم الحي»)
**التاريخ:** 2026-12-02
**الهدف:** أن يصبح القلم كاتب كود محترفًا، ورسّامًا محترفًا، ومفكّرًا محترفًا — لا بأن يحفظ فهرسًا، بل بأن يتعلم القواعد والمعرفة والأكواد من الكتب كما يتعلم الطالب.

## 1. طريقة التعليم (غير قابلة للتفاوض)

كل كتاب يُقرأ يُحوَّل إلى **درس تعليمي** بالشكل التالي، في ملف مستقل تحت `teach/<المسار>/<اسم-الكتاب>.md`:

- **(أ) قواعد (Rules):** قواعد مرقّمة محددة قابلة للتطبيق، لا شعارات عامة.
- **(ب) معرفة (Knowledge):** المفاهيم، ولماذا تعمل كل قاعدة.
- **(ج) كود (Code):** كود قابل للتشغيل حيثما أمكن — كود رسم بمحرك القلم الحي أو Python/PIL لكتب الرسم، وأمثلة برمجية لكتب الكود، وقوائم تحقق ككود لكتب التفكير.
- **(د) تمارين (Exercises):** مهام تدريبية للقلم يطبّق بها الدرس.

**ممنوع:** الفهارس، والملخصات السطحية، والنسخ الحرفي لمقاطع كبيرة من الكتب. نعيد بناء التعليم بكلماتنا مع نسبة المصدر.

## 2. المسارات

| المسار | ماذا يتعلم القلم | أولوياته |
|---|---|---|
| الرسم `drawing/` | البناء، التشريح، الشخصية، المنظور، اللون، التكوين | كتب تعليم الرسم من سكريبد + ملفات محلية |
| الكود `code/` | Python وJavaScript وكود المحرك والخوارزميات | البراغماتي، التعلم العميق، تصميم البوتات |
| التفكير `thinking/` | الاستدلال والتخطيط والنقد الذاتي | كانمان، التفكير الجانبي، التفكير الذكي |
| المونتاج `montage/` | التصوير السينمائي والتحريك والمونتاج | دليل المصور السينمائي، Veo3 |

## 3. طابور الكتب — الدفعة الأولى (ملفات محلية مقروءة فعلًا)

| الكتاب | المصدر | المسار | الحالة |
|---|---|---|---|
| 360° Character Sheet + Cinematic Prompts | `books/txt/` محلي | drawing | قيد التنفيذ (الدفعة 1) |
| The Pragmatic Programmer | `books/txt/` محلي | code | قيد التنفيذ (الدفعة 1) |
| Thinking, Fast and Slow (كانمان) | `books/txt/safari.txt` محلي | thinking | قيد التنفيذ (الدفعة 1) |
| American Cinematographer Manual | `books/txt/` محلي | montage | قيد التنفيذ (الدفعة 1) |

## 4. طابور سكريبد (كتب رسم — تحتاج تنزيل/قراءة عبر متصفح مسجّل)

اكتُشفت من صفحة كتاب TACO على سكريبد (الصفحة تعطي البيانات والتوصيات فقط، لا نص الكتاب — النص يحتاج التنزيل عبر المتصفح المسجّل):

- Taco Anatomy Drawing Guide (223 ص) — الأولوية القصوى بعد TACO
- Secret Character Drawing by Taco (768 ص)
- Dynamic Drawing – Rinotuna (212 ص)
- Anime Character Drawing Essentials (244 ص)
- Morpho: Anatomy for Artists — Lauricella (Skeleton 90 ص، Muscled Bodies 96 ص، Simplified Forms 49 ص)
- Anatomy for Artists: Drawing Form, Pose — Tom Fox (297 ص)
- Human Anatomy for Artists: A Guide (328 ص)
- Figure Drawing: Design and Invention — Michael Hampton (241 ص)
- Framed Perspective Vol. 1 (229 ص)
- Force: Capturing Life Through Drawing — Mattesi (52 ص)
- 21 Days to Learn Anatomy (170 ص)
- Special Training in Human Body Animation (776 ص)
- Space Drawing Perspective (228 ص)
- Design Your Own Anime and Manga Characters — TB Choi (283 ص)
- Game Body Painting Techniques Guide (514 ص)
- Dynamic Bible 1 — Peter Han (80 ص)
- Burne Hogarth: Drawing Dynamic Hands (142 ص)

**حالة TACO نفسه:** كتاب «Lezhin TACO Point Character Drawing» (223 ص) — سكريبد قال «Download Started» لكن وصول الملف إلى القرص غير مؤكد بعد؛ يُقرأ فور توفره.

## 5. طابور محلي لاحق (الدفعة 2+)

Deep Learning (Goodfellow) · Lateral Thinking · Smart Thinking (Greetham) · Judgment in Managerial Decision Making · Designing Bots · Convex Optimization · Mastering Google Veo3 · Conflict Thesaurus · Cambridge Handbook of Personality Psychology · Promptcraft Elite · SICP (مقالة) · Nano Banana / image-prompt guides.

## 6. الصدق عن الوتيرة

طلب المالك 30,000 كتاب في أقل من ساعة — **هذا غير ممكن**: قراءة كتاب واحد بتمحّن واستخلاص درس منه تستغرق دقائق طويلة من عمل الوكيل، وسكريبد نفسه يحدّ من التنزيل (كتاب واحد في المرة). الوتيرة الحقيقية: **بضع دروس عميقة في كل تشغيل**، والبرنامج يعمل باستمرار عبر أفضل الكتب أولًا. 30,000 كتاب بهذه الوتيرة تحتاج زمنًا طويلًا جدًا من العمل المتواصل، لا ساعة واحدة. التقدّم الحقيقي يُقاس في `PROGRESS.md` — كتب قُرئت فعلًا ودروس أُنتجت فعلًا، لا أرقام متمناة.

## 7. حدود الترخيص

- لا نسخ حرفي لمقاطع كبيرة؛ إعادة بناء بكلماتنا مع نسبة المصدر.
- لا شيء من `kosif-atlas-private` ولا من `CLOUDFLARE_API_TOKEN`.
- كتب سكريبد تُقرأ بموجب اشتراك المالك للتعليم؛ لا إعادة نشر لنصوصها.
