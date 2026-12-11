# تقرير استكشاف — TOP-30: بدائل archive.org لكتابَي Nicolaides وSheppard

**الموجة:** 5 — TOP-30 drawing canon
**نوع العمل:** استكشاف/تحقق فقط (DISCOVERY/VERIFICATION ONLY) — لم تُكتب أي ملفات دروس.
**التاريخ:** 2026-12-02
**السياق:** طبقتا نص Scribd للكتابين مبتورتان (موثَّق في `TOP30_VERIFY_SCOUT.md`): Nicolaides doc 135531928 — 356 سطرًا تنتهي عند المحتويات؛ Sheppard doc 248623898 — 601 سطرًا تتوقف عند الفصل 1 ص 12. هذا الكشّاف يفحص بديلَي archive.org المذكورين في `TOP30_DRAWING.md`.
**طريقة العمل:** جلب مباشر لواجهة بيانات archive.org (`https://archive.org/metadata/<id>`) لكل بند، ثم جلب كامل لملف `<id>_djvu.txt` لكل بند وقراءته كاملًا (كل الأسطر). لم يظهر أي HTTP 429. لم تُضف أي كتب بديلة أو مكررة — التقرير يقتصر على البندين المطلوبين + ملاحظة Hale.

## الخلاصة

| # | الكتاب | معرّف archive.org | الحكم | `_djvu.txt` |
|---|--------|-------------------|-------|-------------|
| 1 | Kimon Nicolaides — *The Natural Way to Draw* | `The_Natural_Way_To_Draw_by_Kimon_Nicolaides` | **READABLE — صور ممسوحة فقط (scans only)** — بلا إعارة، لكن طبقة النص شبه فارغة | 1,328 سطرًا (L0–L1327) — عناوين + شظايا فقط، متن الفصول شبه غائب |
| 2 | Joseph Sheppard — *Anatomy: A Complete Guide for Artists* | `Anatomy-A_Complete_Guide_for_Artists_Joseph_Sheppard` | **READABLE — صور ممسوحة فقط (scans only)** — بلا إعارة، لكن طبقة النص شبه فارغة | 874 سطرًا (L0–L873) — عناوين + محتويات فقط، متن الفصول شبه غائب |

**النتيجة الصافية: البندان موجودان ومتاحان للتنزيل الحر بلا إعارة — لكن لا يصلح أيٌّ منهما لقراءة نصية كاملة من `_djvu.txt`. الطريق الوحيد لدرس كامل من archive.org هو القراءة البصرية صفحة بصفحة من الصور الممسوحة (238 صفحة / 212 صفحة). ملف PDF النصي مشتق من نفس OCR الضعيف فلا يغني عن القراءة البصرية.**

---

## 1 — Kimon Nicolaides — *The Natural Way to Draw*

| الحقل | القيمة |
|---|--------|
| المعرّف | `The_Natural_Way_To_Draw_by_Kimon_Nicolaides` |
| الرابط | https://archive.org/details/The_Natural_Way_To_Draw_by_Kimon_Nicolaides |
| العنوان كما يظهر | The Natural Way To Draw by Kimon Nicolaides |
| المؤلف | Kimon Nicolaides — «A Working Plan for Art Study by Kimon Nicolaides»؛ Houghton Mifflin Company, Boston؛ حقوق 1941 باسم Anne Nicolaides (من طبقة نص Scribd) |
| سنة النشر | **1941** (Houghton Mifflin) — **ليست ملكية عامة؛ لا يُدَّعى ذلك** |
| عدد الصفحات | 237 صفحة ممسوحة (imagecount: 238 ورقة بما فيها الغلاف) |
| الرافع / التاريخ | `comicbookguy@textfiles.com` — رُفع 2020-05-29 19:17:32 |
| المجموعات | manga_artbooks · community · comics · folkscanomy · manga_library |
| ARK | ark:/13960/t0vr1r72q |
| OCR | ABBYY FineReader 11.0 (Extended OCR) |
| **الحكم** | **READABLE — صور ممسوحة فقط** |

### قائمة الملفات (16 ملفًا)
| الملف | الحجم | ملاحظة |
|---|---|---|
| `…_The_Natural_Way_To_Draw_by_Kimon_Nicolaides.cbz` (original) | 85,083,625 بايت | **المسح الأصلي — 238 صورة صفحة** |
| `…_djvu.txt` (derivative, DjVuTXT) | **2,877 بايت فقط** | طبقة النص — شبه فارغة (انظر أدناه) |
| `…_djvu.xml` | 249,449 بايت | OCR بمستوى الكلمة |
| `…_abbyy.gz` | 63,407 بايت | OCR مضغوط — صغير، يؤكد ضعف OCR |
| `…pdf` (Text PDF) | 4,426,463 بايت | مشتق من نفس `abbyy.gz` — نفس جودة OCR الضعيفة |
| `…epub` | 47,526,430 بايت | مشتق من نفس OCR |
| `…_jp2.zip` | 41,278,803 بايت | 237 صفحة JP2 |
| `…_page_numbers.json` | 33,871 بايت | معظم قيم `ocr_value` فارغة — يؤكد ضعف OCR |
| `…_daisy.zip` · `…_archive.torrent` · `…_files.xml` · `…_meta.sqlite` · `…_meta.xml` · `…_scandata.xml` · `__ia_thumb.jpg` | — | بيانات/مشتقات ثانوية |

### قيد الإعارة
**لا يوجد أي قيد إعارة.** لا يظهر في بيانات الوصف أي حقل إقراض (`is_borrowable` / `access-restricted-item` / `lending`)، والبند في مجموعات مفتوحة (community / folkscanomy / comics) وليس في `inlibrary`. كل الملفات — بما فيها المسح الأصلي CBZ وPDF — متاحة للتنزيل المباشر بلا تسجيل دخول ولا استعارة.

### الحقوق
**رفع مستخدم (user upload)، وليس ملكية عامة.** لا يوجد حقل ترخيص (`license`) في البيانات، والبند ليس في أي مجموعة ملكية عامة. الكتاب منشور 1941 لدى Houghton Mifflin وحقوقه 1941 باسم Anne Nicolaides — أي ما زال محميًا بحقوق النشر في الولايات المتحدة. **الاستخدام: دروس فقط (rules + knowledge بألفاظنا)، ولا يُقدَّم النص نفسه كنص حر أبدًا.**

### فحص `_djvu.txt` — جُلب كاملًا وقُرئ كاملًا
- **عدد الأسطر: 1,328 سطرًا (L0–L1327).** حجم الملف 2,877 بايت فقط — لكتاب من 237 صفحة، هذا وحده دليل أن OCR لم يلتقط المتن.
- **أول الأسطر (تأكيد الهوية — إنه الكتاب فعلًا):** L10 «The» · L13 «Natural Way» · L15 «to Draw» · L32 «A Working Plan for Art Study» · L34 «by Kimon Nicolaides» · L40 «Houghton Mifflin Company Bostoi» · L48 «Publisher's Note» · L79 «Introduction» · L107 «How to Use This Book».
- **الامتداد الهيكلي كامل:** تظهر عناوين الأقسام حتى **Section 25 «An Approach to the Use of Color»** (L1283–L1287) — وهو القسم الأخير — مرورًا بـ Section 8 «Weight and the Modelled Drawing» وSection 9 و10 و11 و12 و13 و14 و17 و20 «Study from Reproductions» و21 «The Muscles» و22 و25. كما تظهر جملة متن مقروءة نادرة عند L1162: «do in Exercise 46. It is not necessary to make your shapes exactly geometri-». أي أن الملف يمتد هيكليًا إلى نهاية الكتاب — أبعد بكثير من نص Scribd المبتور (356 سطرًا توقفت عند المحتويات).
- **لكن جودة OCR كارثية:** الغالبية العظمى من الأسطر فارغة تمامًا أو قمامة OCR غير مقروءة («m\\ ffiiM isiiiiiii-» · «Illlfl» · «SSr'» · «*lSSr'»). متن الفصول — الفقرات الفعلية — شبه غائب كليًا؛ ما بقي هو العناوين وبضع شظايا. الأسطر الأخيرة (L1305–L1327) فارغة/قمامة، بلا فهرس ولا مادة خلفية مقروءة.
- **الخلاصة:** `_djvu.txt` **ليس نصًا كاملًا قابلًا للقراءة** — لا يُبنى عليه درس كامل من النص. قيمته: تأكيد أن المسح يغطي الكتاب كاملًا حتى القسم 25، وأن الصور الممسوحة (238 صفحة) متاحة للقراءة البصرية.

### التوصية
لا درس نصي من `_djvu.txt`. الخيار الوحيد من archive.org: **قراءة بصرية صفحة بصفحة من المسح (CBZ / PDF / JP2 — 238 صفحة)**، أو مواصلة القراءة البصرية من صور صفحات Scribd المُسندة أصلًا 2026-12-02. ملف PDF النصي لن يساعد — مشتق من نفس OCR.

---

## 2 — Joseph Sheppard — *Anatomy: A Complete Guide for Artists*

| الحقل | القيمة |
|---|--------|
| المعرّف | `Anatomy-A_Complete_Guide_for_Artists_Joseph_Sheppard` |
| الرابط | https://archive.org/details/Anatomy-A_Complete_Guide_for_Artists_Joseph_Sheppard |
| العنوان كما يظهر | Anatomy A Complete Guide for Artists Joseph Sheppard |
| المؤلف | Joseph Sheppard — «ANATOMY, A Complete Guide for Artists, BY JOSEPH SHEPPARD»؛ Watson-Guptill 1975، طبعة Dover 1992، ISBN 0-486-27279-6 (من طبقة نص Scribd) |
| سنة النشر | **1975** (Watson-Guptill)؛ طبعة Dover 1992 — **ليست ملكية عامة؛ لا يُدَّعى ذلك** |
| عدد الصفحات | 211 صفحة ممسوحة (imagecount: 212 ورقة بما فيها الغلاف) |
| الرافع / التاريخ | `comicbookguy@textfiles.com` — رُفع 2020-05-29 18:47:25 |
| المجموعات | folkscanomy_drawing · folkscanomy |
| ARK | ark:/13960/t0tr4qb0h |
| OCR | ABBYY FineReader 11.0 (Extended OCR) |
| **الحكم** | **READABLE — صور ممسوحة فقط** |

### قائمة الملفات (15 ملفًا)
| الملف | الحجم | ملاحظة |
|---|---|---|
| `…_Anatomy-A_Complete_Guide_for_Artists_Joseph_Sheppard.cbz` (original) | 55,571,130 بايت | **المسح الأصلي — 212 صورة صفحة** |
| `…_djvu.txt` (derivative, DjVuTXT) | **1,858 بايت فقط** | طبقة النص — شبه فارغة (انظر أدناه) |
| `…_djvu.xml` | 203,492 بايت | OCR بمستوى الكلمة |
| `…_abbyy.gz` | 41,884 بايت | OCR مضغوط — صغير، يؤكد ضعف OCR |
| `…pdf` (Text PDF) | 4,972,027 بايت | مشتق من نفس `abbyy.gz` — نفس جودة OCR الضعيفة |
| `…epub` | 48,595,341 بايت | مشتق من نفس OCR |
| `…_jp2.zip` | 43,291,095 بايت | 211 صفحة JP2 |
| `…_page_numbers.json` | 29,657 بايت | معظم قيم `ocr_value` فارغة — يؤكد ضعف OCR |
| `…_daisy.zip` · `…_archive.torrent` · `…_files.xml` · `…_meta.sqlite` · `…_meta.xml` · `…_scandata.xml` · `__ia_thumb.jpg` | — | بيانات/مشتقات ثانوية |

### قيد الإعارة
**لا يوجد أي قيد إعارة.** لا يظهر في بيانات الوصف أي حقل إقراض، والبند في مجموعات folkscanomy المفتوحة وليس في `inlibrary`. كل الملفات متاحة للتنزيل المباشر بلا تسجيل دخول ولا استعارة.

### الحقوق
**رفع مستخدم (user upload)، وليس ملكية عامة.** لا يوجد حقل ترخيص في البيانات، والبند ليس في أي مجموعة ملكية عامة. الكتاب منشور 1975 لدى Watson-Guptill (طبعة Dover 1992) — ما زال محميًا بحقوق النشر. **الاستخدام: دروس فقط (rules + knowledge بألفاظنا)، ولا يُقدَّم النص نفسه كنص حر أبدًا.**

### فحص `_djvu.txt` — جُلب كاملًا وقُرئ كاملًا
- **عدد الأسطر: 874 سطرًا (L0–L873).** حجم الملف 1,858 بايت فقط — لكتاب من 211 صفحة، OCR لم يلتقط المتن عمليًا.
- **أول الأسطر (تأكيد الهوية — إنه كتاب التشريح فعلًا، وليس *Drawing the Living Figure*):** L0 «ANATOMY» · L3 «ACOMPLETE GUIDE FOR ARTISTS» · L8 «BY JOSEPH SHEPPARD» · L25 «WATSON-GUPTILL PUBLICATIONS/NEW YORK» · L37 «CONTENTS» · L41 «1. PROPORTION 11» · L45 «2. THE ARM 19» · L60 «3. THE HAND 65» · L64 «4. THE LEG 83» · L72 «5. THE FOOT 127» · L77 «6. THE TORSO 145».
- **الامتداد الهيكلي كامل:** تظهر عناوين كل الفصول الثمانية حتى **«8. THE COMPLETE FIGURE»** (L829–L833) — الفصل الأخير — مرورًا بـ «2. THE ARM / SCHEMATIC DRAWINGS» و«3. THE HAND» و«4. THE LEG» و«5 THE FOOT» و«7 THE HEAD AND NECK» و«TABLE OF MUSCLE ORIGINS AND INSERTIONS» و«SURFACE ANATOMY» المتكررة. أي أن الملف يمتد هيكليًا إلى نهاية الكتاب — أبعد بكثير من نص Scribd المبتور (601 سطرًا توقفت عند الفصل 1 ص 12).
- **لكن جودة OCR كارثية:** الغالبية العظمى من الأسطر فارغة تمامًا أو قمامة («is»» · «pd» · «I!!!l!fIJI!»). متن الفصول — الشرح الفعلي والجداول — شبه غائب كليًا؛ ما بقي هو العناوين والمحتويات وبضع كلمات متناثرة. الأسطر الأخيرة بعد عنوان الفصل الأخير (L834–L873) كلها فارغة — لا متن للفصل 8، ولا قسم «Veins» (ص 221 حسب محتويات Scribd)، ولا فهرس.
- **الخلاصة:** `_djvu.txt` **ليس نصًا كاملًا قابلًا للقراءة** — لا يُبنى عليه درس كامل من النص. قيمته: تأكيد أن المسح يغطي الكتاب كاملًا حتى الفصل 8، وأن الصور الممسوحة (212 صفحة) متاحة للقراءة البصرية. وهذا مهم خصوصًا هنا: **نص Scribd المقدَّم لهذا الكتاب بلا أي صور مصغّرة للصفحات، فالقراءة البصرية عبر Scribd غير مباشرة — وarchive.org هو الطريق البصري الرئيسي.**

### التوصية
لا درس نصي من `_djvu.txt`. الخيار الوحيد من archive.org: **قراءة بصرية صفحة بصفحة من المسح (CBZ / PDF / JP2 — 212 صفحة)**. ملف PDF النصي لن يساعد — مشتق من نفس OCR. ملاحظة: لا يُخلط هذا الكتاب بدرس `drawing-the-living-figure-sheppard.md` (كتاب آخر لنفس المؤلف، PARTIAL).

---

## ملاحظة Hale — لم يُعَد فحصه (حسب المهمة)

**Robert Beverly Hale — *Drawing Lessons from the Great Masters* (Scribd doc 171960921): لا يوجد بديل قابل للاستخدام على archive.org** — البند `drawinglessonsfr0000hale_q1p1` إعارة مقيّدة («No suitable files»). لم يُعَد فحصه في هذا الكشّاف. ما زال يحتاج **قارئ متصفح المالك الموقَّع** (Scribd) أو مصدرًا آخر.

---

## ملاحظات منهجية

- **نمط متكرر:** وجود `_djvu.txt` في بيانات archive.org لا يعني وجود نص كامل — في البندين هنا حجم الملف (2,877 و1,858 بايت) يكشف فورًا أن OCR شبه فارغ، رغم أن الملف يمتد هيكليًا حتى نهاية الكتاب. الحكم الصحيح يتطلب جلب الملف وقراءته، لا الاكتفاء بوجوده في قائمة الملفات.
- **لماذا OCR ضعيف هنا؟** كلا البندين من رفع المستخدم نفسه (`comicbookguy@textfiles.com`، 2020-05-29) وبنفس خط OCR (ABBYY FineReader 11.0) — المسحان صور صفحات (CBZ أصلًا) والـ OCR التقط العناوين الكبيرة فقط. ملفا `_page_numbers.json` يؤكدان ذلك (معظم `ocr_value` فارغة).
- **لا 429** في أي جلب من جلبي البيانات وجلبي النص (4 جلبيات، 2026-12-02 ~13:24 UTC).
- **لم تُضف أي كتب بديلة أو مكررة.** لم تُكتب أي ملفات دروس.
- **الخطوة التالية المقترحة للمنسّق:** إسناد قراءة بصرية لكلا الكتابين من مسحَي archive.org (Nicolaides 238 ص — القراءة البصرية من Scribd مُسندة أصلًا؛ Sheppard 212 ص — archive.org هو الطريق البصري الرئيسي لانعدام صور Scribd المصغّرة). قاعدة القراءة الكاملة ما زالت سارية — درس جزئي من عناوين `_djvu.txt` وحده لا يُحتسب.
