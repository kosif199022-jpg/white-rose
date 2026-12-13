# STEWART PRECALC SCOUT 2 — نسخة نظيفة كاملة من الطبعة السابعة؟ (تقرير استكشاف)

- **الكشّاف:** W10-SC-STEWARTPRE2 — الموجة 10، منسق الموجة e830c261
- **التاريخ:** 2026-12-03
- **النطاق:** اكتشاف فقط (DISCOVERY ONLY) — لم يُكتب أي درس، لم يُسند أي قارئ، لم يُرفع شيء، لم يُشترَ ولم يُستعَر شيء.
- **الكتاب المطلوب:** James Stewart, Lothar Redlin & Saleem Watson, *Precalculus: Mathematics for Calculus*, 7th ed. (Cengage 2016, ISBN 978-1-305-07175-9)
- **المصدر المحظور:** Scribd doc 1067373025 — فاسد (السجل: `teach/math-physics/stewart-precalculus-BLOCKED.md` — قُرئ أولًا؛ لم تُعَد قراءته هنا). جسد الكتاب غائب تمامًا؛ السطور 0–35 سبام، 36–1107 مقدمة فقط، 1108–5617 شظايا كتب أخرى.
- **قاعدة الحكم:** أي مرشح بلا جسد مقروء (وسط + ذيل) أو بشظايا غريبة يُحكم عليه فاسد/مقطوع بالأدلة، لا READABLE — تمامًا كما فُضح خطأ MATH_SCOUT1 الذي صنّف الوثيقة المحظورة READABLE من المقدمة وحدها.

## الخلاصة

| # | المرشح | الطبعة | الحكم | الدليل المختصر |
|---|---|---|---|---|
| A1 | archive.org `precalculus-mathematics-for-calculus-7th-edition-james-stewart-lothar-redlin-saleem-watson` | 7th ed. | **METADATA-ONLY** (بيانات قوية، الجسد لم يُقرأ مباشرة) | PDF أصلي 31,405,560 بايت / 1108 ص، `_djvu.txt` 3,088,733 بايت، مجموعة opensource بلا قيد إعارة؛ محاولة جلب `_djvu.txt` واحدة انتهت بمهلة جلب (timeout) بلا حالة HTTP ولم تُعَد |
| A2 | archive.org `precalculus-mathematics-for-calculus-7th-edition` | 7th ed. | **METADATA-ONLY** (نفس ملف A1 حرفيًا) | نفس md5 للـ PDF ونفس md5 لـ `_djvu.txt` — رفع مكرر لنفس الملف من رافع آخر |
| A3 | archive.org `precalculusmathe0000stew_m5x9` | 7th ed. 2016 | **METADATA-ONLY — إعارة فقط (borrow-only)** | مسح مكتبة IA الرسمي، ISBN ‏9781305071759‏ نفسه + LCCN ‏2014948805‏ نفسه، 1110 ص، `_djvu.txt` 2,603,355 بايت لكن `access-restricted-item: true` وكل الملفات `private` |
| B1 | strikinglycdn PDF — الطبعة الخامسة | 5th ed. | **مقطوع / فاسد** | 109 أسطر فقط: شرائح §1.7 أصلية (L0–L83) ثم سلطة سبام عشوائية (L84–L108)؛ لا جسد ولا فصول ولا ملحق ولا إجابات ولا فهرس |
| — | Scribd doc 1067373025 (المحظور) | 7th ed. | **فاسد** (موثّق سابقًا) | انظر `stewart-precalculus-BLOCKED.md`؛ لم يُعَد فتحه |
| — | Scribd بديل | — | **غير موجود** | لا وثيقة Scribd بديلة ظهرت في أي بحث |

**النتيجة الصافية: لا توجد نسخة نظيفة كاملة من الطبعة السابعة تم التحقق من جسدها مباشرة في هذا الكشّاف.** أقوى مرشح هو A1 (ومرآته A2): ملف حر التنزيل بلا إعارة وطبقة نصه 3.09 ميغابايت لكتاب من 1108 صفحات — لكن قارئًا تاليًا يجب أن يجلب `_djvu.txt` مباشرة ويفحص الرأس والوسط والذيل قبل احتساب أي درس. البديل الرسمي A3 مؤكد الطبعة والـ ISBN لكنه يحتاج استعارة من archive.org عبر متصفح المالك.

## الطريقة

1. انتظار 45 ثانية قبل أول بحث/فتح؛ فاصل ~45 ثانية بين الفتوحات.
2. ‏`browser.search` — نحو 14 استعلامًا (archive.org + ISBN ‏9781305071759‏ + الطبعات 5/6/7/8 + Scribd بديل). لم يظهر أي بند archive.org ولا أي وثيقة Scribd بديلة في نتائج البحث العام — محرك البحث لا يفهرس بنود archive.org المقيدة جيدًا.
3. ‏`archive.org/advancedsearch.php` (الطريقة الموثقة في `TOP30_ARCHIVE_ALTERNATES.md` و`PROKO_ARCHIVE_SCOUT.md`): استعلام `title:(precalculus mathematics for calculus)` — **26 نتيجة**، منها 3 بنود للطبعة السابعة (A1، A2، A3) + الطبعة السادسة `isbn_9781133234708` (2012) + الطبعة الثامنة `precalcforcalc8` (2024) — الأخيران لم يُفحصا (انظر «خيوط لم تُفحص»).
4. ‏`archive.org/metadata/<id>` لكل من A1 وA2 وA3 (3 جلبيات، بفواصل 45 ثانية).
5. محاولة جلب واحدة لملف `_djvu.txt` الخاص بـ A1 — انتهت بمهلة جلب (timeout) بلا حالة HTTP؛ **لم تُعَد المحاولة** (لا بنفس الرابط ولا برابط معدل ولا بأداة أخرى).
6. فتح واحد لملف B1 (الطبعة الخامسة) — قُرئ كاملًا (109 أسطر).
7. **بلا أي خطأ HTTP 429** في أي بحث أو جلب طوال الكشّاف.

## 1 — المرشح A1: الطبعة السابعة، archive.org (المرشح الأول)

| الحقل | القيمة |
|---|---|
| المعرّف | `precalculus-mathematics-for-calculus-7th-edition-james-stewart-lothar-redlin-saleem-watson` |
| الرابط | https://archive.org/details/precalculus-mathematics-for-calculus-7th-edition-james-stewart-lothar-redlin-saleem-watson |
| العنوان كما يظهر | Precalculus Mathematics For Calculus 7th Edition ( James Stewart, Lothar Redlin, Saleem Watson) |
| المجموعة | `opensource` — **لا يوجد أي قيد إعارة** (لا `inlibrary` ولا `access-restricted-item` ولا `printdisabled`) |
| الرافع / التاريخ | `ellecim.m@gmail.com` — رُفع 2026-05-11 13:32:58 |
| ARK | ark:/13960/s25vh355r73 |
| OCR | Tesseract 5.3.0-6-g76ae، إنجليزي (ثقة اللغة 1.0000)، `page_number_confidence: 94` |
| الصفحات | 1108 (عدد ملفات `_jp2.zip`)، PPI 300 |

### قائمة الملفات (17 ملفًا)
| الملف | الحجم | ملاحظة |
|---|---|---|
| `Precalculus Mathematics for Calculus 7th edition (James Stewart, Lothar Redlin, Saleem Watson).pdf` (أصلي) | **31,405,560 بايت** | Text PDF — md5 ‏`33d7bcf389f80f0708a2ea4274185773`‏ |
| `…_djvu.txt` (مشتق، DjVuTXT) | **3,088,733 بايت** | md5 ‏`4cbec0bb7d59b68cc1281a421a237905`‏ — حجم نص كامل لكتاب من 1108 ص (للمقارنة: `_djvu.txt` الفارغ في Nicolaides كان 2,877 بايت فقط) |
| `…_djvu.xml` | 46,757,623 بايت | OCR بمستوى الكلمة |
| `…_hocr_searchtext.txt.gz` | 856,113 بايت | إحصاء ثقة الكلمات: **465,370 كلمة بثقة 91–100** من أصل ~572 ألف كلمة — طبقة نص حقيقية كثيفة، لا عناوين فقط |
| `….epub` | 9,247,749 بايت | مشتق من نفس OCR |
| `…_jp2.zip` | 438,800,831 بايت | 1108 صفحة |
| `…_page_numbers.json` (186,104 بايت) · `…_scandata.xml` · `…_daisy.zip` · `…_chocr.html.gz` · `…_hocr.html` · `…_hocr_pageindex.json.gz` · `…_archive.torrent` · `…_files.xml` · `…_meta.sqlite` · `…_meta.xml` · `__ia_thumb.jpg` | — | بيانات/مشتقات ثانوية |

### الحقوق
رفع مستخدم (user upload)، وليس ملكية عامة؛ لا يوجد حقل ترخيص (`license`) في البيانات. الكتاب محمي بحقوق النشر (Cengage 2016). **الاستخدام: دروس فقط (rules + knowledge بألفاظنا)، ولا يُقدَّم النص نفسه كنص حر أبدًا — ومراجعة حقوق قبل أي نشر.**

### فحص الجسد — لم يكتمل (وهذا هو القيد الجوهري في هذا التقرير)
- **محاولة جلب `_djvu.txt` واحدة فقط** (الرابط المباشر `archive.org/download/<id>/<filename>_djvu.txt`): فشلت بمهلة جلب (timeout) في مرحلة `source_fetch` بلا حالة HTTP — **ليست 429، وليست دليلًا على غياب الملف أو فساده**؛ الملف موجود في قائمة الملفات بحجم ومجموع md5 موثقين. لم تُعَد المحاولة بأي صيغة.
- **لم تُقرأ أي عينة من وسط الكتاب أو ذيله** في هذا الكشّاف — لا الدوال ولا المثلثات ولا القطوع المخروطية ولا الملحق ولا الإجابات ولا الفهرس. لذلك الحكم **METADATA-ONLY** وليس READABLE، رغم قوة البيانات: حجم نص 3.09 ميغابايت + 465 ألف كلمة عالية الثقة + 1108 صفحات + تطابق md5 مع رفع مستقل ثانٍ (A2) يجعل احتمال أن يكون الملف شظايا أو مبتورًا ضعيفًا، لكنه احتمال غير مستبعد بالقراءة المباشرة.
- بحث الويب عن عبارات من جسد الطبعة السابعة مع معرّف archive.org لم يُرجع مقتطفات من نص archive.org (المحرك يفهرس نص وثيقة Scribd المحظورة فقط) — لا يؤكد ولا ينفي.

## 2 — المرشح A2: الطبعة السابعة، archive.org (مرآة A1 — نفس الملف)

| الحقل | القيمة |
|---|---|
| المعرّف | `precalculus-mathematics-for-calculus-7th-edition` |
| الرابط | https://archive.org/details/precalculus-mathematics-for-calculus-7th-edition |
| العنوان كما يظهر | Precalculus Mathematics For Calculus, 7th Edition |
| المجموعة | `opensource` — بلا قيد إعارة |
| الرافع / التاريخ | `bestreason@gmail.com` — رُفع 2026-04-08 11:40:49 |
| ARK | ark:/13960/s28g39f39c8 |
| الصفحات | 1108 (عدد ملفات `_jp2.zip`)، PPI 300، نفس OCR (Tesseract 5.3.0) |

- **الدليل على أنه نفس الملف:** PDF الأصلي 31,405,560 بايت بنفس md5 ‏`33d7bcf389f80f0708a2ea4274185773`‏، و`_djvu.txt` ‏3,088,733 بايت بنفس md5 ‏`4cbec0bb7d59b68cc1281a421a237905`‏، ونفس إحصاء ثقة الكلمات (465,370 كلمة بثقة 91–100). رفعان مستقلان لنفس ملف PDF في أبريل ومايو 2026.
- **الحكم: METADATA-ONLY** — نفس قيد A1: الجسد لم يُقرأ مباشرة. لا يُحتسب مرشحًا مستقلًا عن A1؛ قيمته تأكيدية فقط (ملف واحد موثق من مصدرين مستقلين).

## 3 — المرشح A3: الطبعة السابعة 2016، مسح مكتبة IA الرسمي (إعارة فقط)

| الحقل | القيمة |
|---|---|
| المعرّف | `precalculusmathe0000stew_m5x9` |
| الرابط | https://archive.org/details/precalculusmathe0000stew_m5x9 |
| العنوان | Precalculus : mathematics for calculus |
| المؤلف / الناشر | Stewart, James, 1941- (مع Redlin وWatson وPanman) — Boston, MA: Cengage Learning |
| السنة / الطبعة | **2016 — الطبعة السابعة** (تاريخ النشر 2016؛ وصف المحتوى يطابق فصول الطبعة السابعة 1–13) |
| **ISBN** | **‏9781305071759‏** (و‏1305071751‏) — **يطابق ISBN المطلوب حرفيًا**؛ LCCN ‏2014948805‏ — يطابق LCCN وثيقة Scribd المحظورة |
| الوصف (من البيانات) | «Includes index» — الفصول: Fundamentals — Functions — Polynomial and rational functions — Exponential and logarithmic functions — Trigonometric functions: unit circle approach — Trigonometric functions: right triangle approach — Analytic trigonometry — Polar coordinates and parametric equations — Vectors in two and three dimensions — Systems of equations and inequalities — **Conic sections** — Sequences and series — **Limits: a preview of calculus** |
| الصفحات | 1110 (imagecount)، مسح Cebu 2022-02-10، PPI 360، `page_number_confidence: 97` |
| `_djvu.txt` | 2,603,355 بايت، md5 ‏`50130b168428dec5bd04cd4b6f37f294`‏ |
| **القيد** | **`access-restricted-item: true`** — المجموعات `internetarchivebooks` + `printdisabled`؛ كل ملفات النص/PDF/EPUB موسومة `private: true` — **إعارة (borrow) فقط، لا تنزيل مباشر** |

- **الحكم: METADATA-ONLY — إعارة فقط.** الطبعة والـ ISBN مؤكدان من بيانات المكتبة نفسها، والوصف يثبت وجود القطوع المخروطية والملحق والفهرس هيكليًا — لكن الجسد غير متاح للقراءة المباشرة من هذا الكشّاف؛ يحتاج **استعارة عبر متصفح المالك الموقَّع في archive.org** (كما في حالة Hale في `TOP30_ARCHIVE_ALTERNATES.md`). لا يُسند قارئ إليه إلا بعد الاستعارة.

## 4 — المرشح B1: الطبعة الخامسة، strikinglycdn PDF — مقطوع / فاسد

| الحقل | القيمة |
|---|---|
| الرابط | https://uploads.strikinglycdn.com/files/d552ce38-7d04-49a4-9b57-da1a627fa110/precalculus_fifth_edition_stewart_redlin_watson.pdf |
| الطبعة | **الخامسة (5th ed.)** — ليست الطبعة السابعة المطلوبة؛ سُجلت كمرشح ثانٍ بطبعتها حسب المهمة |
| **عدد الأسطر: 109 أسطر فقط (L0–L108) — قُرئ كاملًا** | |

### ما قُرئ فعلًا
- **L0–L83: شرائح أصلية من الطبعة الخامسة** — قسم 1.7 المتباينات فقط: تعريف المتباينة، حل المتباينات الخطية وغير الخطية (أمثلة Z.B. 1–7)، نمذجة بالمتباينات: بطاقات الكرنفال (Z.B. 8: الخطة A ‏5$ + 0.25x‏ مقابل B ‏2$ + 0.50x‏ — أكثر من 12 رحلة)، فهرنهايت/سيلسيوس (Z.B. 9: ‏41°F–86°F‏)، تذاكر الحفلة (Z.B. 10: أكثر من 50 طالبًا). الصياغة ألمانية جزئيًا («Z.B.» = zum Beispiel) — تصدير شرائح محاضرات، لا نص الكتاب الكامل.
- **L84–L108: سلطة سبام عشوائية** — كلمات بلا معنى («Fuwa pozeca noletewi lomo wufubo…») + قوائم خدمات («dish network channels… how to change time on timex ironman watch…») + أسماء ملفات PDF عشوائية (`56244211298.pdf`، `georgia_hosa_competitive_events_guidelines…`) — **نفس نمط فساد وثيقة Scribd المحظورة**: رأس أصلي + ذيل قمامة.
- **الغائب:** كل الفصول 2–13 (الدوال، الأسس واللوغاريتمات، المثلثات، القطوع المخروطية، المتتابعات، النهايات)، والملحق، والإجابات، والفهرس. لا يوجد أي فصل كامل.

### الحكم: **مقطوع / فاسد — لا يصلح.** ليس بديلًا للطبعة السابعة ولا حتى قراءة كاملة للطبعة الخامسة.

## 5 — Scribd: لا وثيقة بديلة

- كل استعلامات Scribd (بالعنوان + المؤلف + ISBN ‏1305071759‏ / ‏9781305537163‏ + «Seventh Edition» مع استثناء doc ‏1067373025‏) أعادت **الوثيقة المحظورة نفسها فقط** — لا وثيقة Scribd ثانية للطبعة السابعة ظهرت في أي بحث.
- الوثيقة المحظورة نفسها لم تُعَد قراءتها؛ حكمها **فاسد** موثق في `stewart-precalculus-BLOCKED.md`.

## خيوط لم تُفحص (للكشّاف/المنسق التالي)

- **الطبعة السادسة (6th ed., 2012):** archive.org ‏`isbn_9781133234708`‏ — ظهر في نتائج `advancedsearch` فقط؛ لم تُجلب بياناته ولم يُفحص نصه.
- **الطبعة الثامنة (8th ed., 2024):** archive.org ‏`precalcforcalc8`‏ — ظهر في نتائج `advancedsearch` فقط؛ لم تُجلب بياناته ولم يُفحص نصه.
- **الطبعة الخامسة — مرآة ثانية:** ‏`leetcode.study/archive-ga-23-48/precalculus-mathematics-for-calculus-5th-edition.pdf`‏ — ظهر في البحث فقط؛ لم يُفتح (B1 أثبت أن نسخ الطبعة الخامسة المتداولة مبتورة/مفسدة بنفس النمط).
- **مواقع بيع الكتب الإلكترونية** (textbook-ebook.com ‏19$‏، ebookmass.com ‏25$‏): عروض شراء — **لم تُفتح ولم تُشترَ** حسب المهمة (لا شراء ولا استعارة).

## التوصية للقارئ التالي (للمنسق)

1. **المرشح الأول: A1** (ومرآته A2 نفس الملف) — ‏`https://archive.org/download/precalculus-mathematics-for-calculus-7th-edition-james-stewart-lothar-redlin-saleem-watson/Precalculus%20Mathematics%20for%20Calculus%207th%20edition%20%28James%20Stewart%2C%20Lothar%20Redlin%2C%20Saleem%20Watson%29_djvu.txt`‏ — تنزيل مباشر حر (مجموعة opensource، بلا إعارة)، 3,088,733 بايت. **قبل أي احتساب:** فحص نهاية (end-check) إجباري — عينات من الوسط (الفصل 4: الأسس واللوغاريتمات؛ الفصل 7: المثلثات التحليلية؛ الفصل 11: القطوع المخروطية) والذيل (الملحق A ص 949 + ANSWERS A1 + INDEX I1) للتأكد أن الجسد ستيوارت فعلًا وليس شظايا. إن ثبت الجسد كاملًا يُرفع الحكم إلى READABLE ويُسند قارئ واحد للطبعة السابعة.
2. **البديل الاحتياطي: A3** — يحتاج استعارة archive.org عبر متصفح المالك الموقَّع؛ الطبعة والـ ISBN مؤكدان، لكن لا يُسند قارئ قبل الاستعارة والتحقق من النص.
3. **لا يُسند قارئ على B1** (مقطوع) **ولا على Scribd ‏1067373025‏** (فاسد) — كلاهما مثبت الفساد بالأدلة أعلاه.
4. إن فشل A1 في فحص النهاية أيضًا، الخيار التالي: فحص بيانات الطبعة السادسة `isbn_9781133234708` والثامنة `precalcforcalc8`، أو قرار المالك بقبول طبعة بديلة (كما حدث مع Calculus ET) أو رفع ملف محلي.

## سجل الأخطاء والفواصل

- **بلا أي خطأ HTTP 429** في كل عمليات هذا الكشّاف (14 استعلام بحث + 4 جلبيات archive.org + محاولة جلب `_djvu.txt` واحدة + فتح PDF واحد).
- محاولة جلب `_djvu.txt` الخاصة بـ A1: مهلة جلب (timeout) في `source_fetch` بلا حالة HTTP — **لم تُعَد** (لا بنفس الرابط ولا بصيغة معدلة ولا بأداة أخرى).
- الفواصل: 45 ثانية قبل أول بحث/فتح؛ ~45 ثانية بين الفتوحات.
- لم تُكتب أي ملفات دروس؛ لم يُمسّ PROGRESS.md؛ لم يُرفع شيء.
