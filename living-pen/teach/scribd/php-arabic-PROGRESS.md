# تعلم البرمجة بلغة PHP — حالة القراءة (محاولة 2026-12-02، الاستئناف)

**الكتاب:** تعلم البرمجة بلغة PHP — أحمد أبو السعود وعبد اللطيف ايمش (ط2، 2013)، رخصة GNU FDL 1.2
**المصدر:** Scribd doc 767101356 — https://www.scribd.com/document/767101356/تعلم-البرمجة-بلغة-Php-تعليمي
**الحالة: UNREAD / BLOCKED — لم يُقرأ كاملًا، ولا يوجد درس مكتمل.**

## ما تمت قراءته فعلًا
- السطور 0–6104 من أصل 11,861 سطرًا (نحو 51.5%).
- المحاولة الأولى (سطور 0–1256): المقدمة + الفهرس (الفصول 1–16 + الملاحق 1–3)، الفصل الأول كاملًا تقريبًا (المتغيرات، العمليات الحسابية، التحويل، ++/--، المعاملات المركبة، HTML داخل PHP، print/printf)، الفصل الثاني حتى منتصف حلقات الدوران (الثوابت، if/else، الثلاثي، العمليات المنطقية، == مقابل ===، switch/case، defined/isset، for مع continue/break، بداية while).
- محاولة الاستئناف هذه (سطور 1256–6104)، نافذة واحدة في كل مرة مع فواصل ~13 ثانية:
  - بقية الفصل الثاني: while غير المنتهية مقابل المنتهية، do-while، الصيغ البديلة (endif/endwhile/endfor/endswitch).
  - الفصل الثالث كاملًا: المصفوفات (مفهرسة، متعددة الأبعاد، مترابطة، => ، var_dump/print_r/var_export)، foreach، explode/implode، is_array، إضافة عنصر ([] و array_push)، in_array، array_reverse، array_unique، sort/asort؛ الدوال (تعريف، وسائط، return، تداخل الدوال، قيم افتراضية، إرجاع مصفوفة، تمرير بالمرجع &).
  - الفصل الرابع كاملًا: GET عبر الروابط (?id=31&name=user) و $_GET مع isset، include/include_once/require/require_once، ثغرتا RFI و LFI والحماية بفلترة القيم أو switch على id، نماذج HTML (action/method POST) و $_POST.
  - الفصل الخامس كاملًا: strlen، strtolower/strtoupper، str_replace (بمصفوفات) و str_ireplace، htmlentities/htmlspecialchars (ENT_QUOTES/ENT_NOQUOTES) و strip_tags ضد XSS، التعابير النظامية PCRE (POSIX أُزيلت في 5.3.0)، الأنماط [] و ^ و \d \D \s \S \w و {x} و {x,y}، نمطا التاريخ YYYY-MM-DD والبريد الإلكتروني، preg_match مع مصفوفة المطابقات، preg_replace مع $1 $2 $3.
  - الفصل السادس كاملًا: مدى المتغيرات (محلي/عام، &، global)، JSON (كائن/مصفوفة، json_encode، json_decode مع true للمصفوفة الترابطية أو -> للكائن)، تطبيق تسجيل كامل: نموذج بقيم لاصقة، دوال التحقق username_v/pass_v/email_v بالتعابير النظامية، checkUser و signUp بحفظ JSON في ملف (fopen 'w'، fwrite، fclose، die)، login مع تنقية preg_replace ضد SQL injection، ملاحظة أن JSON لا يصلح لعدد كبير من المستخدمين.
  - الفصل السابع كاملًا: الكعكات setcookie ($name, $value, $expire, $path, $domain, $secure, $httponly) و $_COOKIE وحذفها (قيمة فارغة أو وقت منتهٍ)، الجلسات session_start و $_SESSION و unset، تسجيل دخول بجلسة + تحويل header("location:...") و exit، صفحة رئيسية محمية وصفحة تسجيل خروج، حماية ملف البيانات بـ .htaccess (deny from all).
  - الفصل الثامن كاملًا: date() والتنسيقات d/j/m/n/w/h/H/i/s/Y، أسماء الشهور والأيام بالعربية (month_name/day_name)، الطابع الزمني time/mktime، getdate، gmdate مع إزاحة المنطقة، microtime، حساب العمر (ناقص 1970 أو القسمة على 31536000، floor)، دالة "منذ ..." (getElapsedTime) وصيغتها العربية للمعدود (ثانية/ثوانٍ، دقيقة/دقائق...)، مدى الطوابع 13 ديسمبر 1901 – 19 يناير 2038 (32-bit)، عمر لمواليد قبل 1970 بطوابع سالبة.
  - الفصل التاسع كاملًا: المسارات النسبية/المطلقة (./ و ../)، realpath، file_exists، filesize، استخراج الامتداد بـ explode، filectime/filemtime/fileatime، is_readable/is_writable/is_executable، unlink، chmod الثماني (0600/0755)، copy/rename، fopen وأوضاع r/r+/w/w+/a/a+ و b، fclose، fread/fgets، fwrite/fputs، feof، fseek، file_get_contents/file_put_contents، opendir/readdir/closedir مع تخطي . و ..، rmdir وحذف مجلد متداخل تكراريًا (remove_dir)، mkdir (0777 افتراضيًا).
  - الفصل العاشر كاملًا: SQL (SELECT * و WHERE وعوامل المقارنة و LIKE و IN و AND/OR، INSERT INTO بصيغتين، UPDATE مع تحذير WHERE)، إنشاء قاعدة test بترميز utf8_general_ci في phpMyAdmin، mysqli_connect و mysqli_connect_error و die، CREATE TABLE users (INT UNSIGNED AUTO_INCREMENT، VARCHAR NOT NULL، UNIQUE، PRIMARY KEY، DEFAULT CHARACTER SET utf8)، mysqli_query و === true، ملفا database_connect.php و database_close.php (mysqli_close)، إعادة كتابة checkUser/signUp/login على MySQL مع mysqli_num_rows، SET NAMES 'utf8'.
  - الفصل الحادي عشر: بدايته فقط — نموذج HTML بطريقة post وترميز multipart/form-data (توقف عند السطر 6104 قبل إكماله).
- آخر سطر مقروء: L6104 (نهاية نافذة 5598–6104).

## ما الذي منع الإكمال
- بعد نافذة line_start=6104، ردّت خدمة المتصفح بخطأ 429:
  "You have exceeded the maximum number of requests allowed within a given time frame"
  (browser_open upstream unavailable after 3 attempts، service_status 429).
- تعليمات التشغيل تمنع إعادة المحاولة بعد هذا الخطأ في هذه الجلسة، فتوقفت القراءة عند السطر 6104.
- لم يُكتب أي درس (لا ملف php-arabic.md ولا كود مرافق)، التزامًا بقاعدة المالك: القراءة الجزئية لا تُحتسب درسًا مكتملًا.
- ملاحظة: فواصل ~13 ثانية بين النوافذ نجحت في 9 نوافذ متتالية قبل أن يضرب الحد — الحد يبدو تراكميًا على الجلسة/اليوم وليس على التتابع وحده؛ الاستئناف الأفضل بعد فترة راحة أطول أو في جلسة جديدة.

## للاستئناف لاحقًا
- استأنف من السطر 6104 (نافذة browser.open التالية: line_start=6104 على نفس الصفحة، url_id 6868289380287806412).
- الفصول المتبقية بعد نقطة التوقف: بقية الفصل الحادي عشر (رفع الملفات)، الفصول 12–16، والملاحق الثلاثة (1–3).
- لا يوجد مفسّر PHP على هذا الجهاز (php -v: command not found) — الكود المرافق للدرس سيكون Python فقط ما لم يُثبَّت PHP.
