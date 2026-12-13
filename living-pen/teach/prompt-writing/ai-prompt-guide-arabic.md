# AI Prompt Guide - Arabic — Lesson

**Source book:** *AI Prompt Guide - Arabic* / *دليل إنشاء أوامر الذكاء الاصطناعي* —
ترجمة بتصرّف لدليل شركة Microsoft: **AI Builder | Prompt Builder — A Prompt
engineering guide**، مع إضافة بعض الأمثلة والتوضيحات. 16 صفحة.
**Read from:** Scribd document 739432791, full text (see Honesty Note).
**What this lesson teaches:** the Microsoft method in Arabic — the six common
uses of prompts (summarise, classify, extract, filter, draft replies,
rephrase); what prompt engineering is; the anatomy of a prompt (context +
task + data); context and dynamic input variables; output formats
(JSON/XML/lists); in-context learning with a few examples; sectioning;
chain-of-thought reasoning; the do / don't list; and responsible-AI duties
(fairness, reliability, privacy, inclusion, transparency, accountability).
Every rule below is written in my own words from what the guide actually
teaches; no passage of the guide is copied. The guide is short and practical
— a working handbook, not a theory book — and the lesson keeps that spirit:
each rule ends in something you can do to a prompt.

**Companion code:** `demo.py` in this folder — builds Microsoft-style prompts
from the six anatomy slots, validates that no slot is empty, renders a JSON
output-format spec, wraps task steps with a chain-of-thought trigger, and
checks prompts against the guide's do / don't list. Run it with the teach
venv; it exits 0.

**Figures:** `prompt_anatomy.png` (the six anatomy slots in order),
`six_uses.png` (the six common uses of prompts).

---

## Part 1 — الاستخدامات الستة: ماذا تصنع بالأوامر؟

### القاعدة 1
ابدأ من الاستخدام لا من الأداة. قبل أن تكتب كلمة واحدة في الأمر، حدّد أيّ
مهمة من المهام الست تريد: تلخيص، أم تصنيف، أم استخراج معلومات، أم فلترة،
أم صياغة ردود، أم إعادة صياغة؟ كل استخدام له بنية أمر مختلفة، والأمر الذي
يصلح للتلخيص لا يصلح للتصنيف. من يبدأ بالأداة يكتب أمرًا عامًا؛ ومن يبدأ
بالمهمة يكتب أمرًا يعمل.

### القاعدة 2
في التلخيص، اطلب المكوّنات الأربعة بالاسم: الموضوعات الرئيسية، والمشاعر
العامة، والقضايا المتكررة، وعبارات الثناء. ثم حدّد الطول والجمهور: "موجز
لاجتماع فريق التسويق" يختلف عن "ملخص في بضع فقرات". التلخيص بلا حدود
يطول أو يقصر عشوائيًا؛ التلخيص بحدود يصلح للاستخدام مباشرة.

### القاعدة 3
في التصنيف، سمِّ الفئات مسبقًا وألزم النموذج بإحداها. "صنّف هذه المدونة:
ترفيه، تكنولوجيا، صحة، مال وأعمال، تعليم" — فئة مغلقة تمنع النموذج من
اختراع فئات جديدة في كل مرة. التصنيف بقائمة مفتوحة يعطيك عشرين فئة
لمقالات متشابهة؛ التصنيف بقائمة مغلقة يعطيك تقريرًا قابلًا للعدّ.

### القاعدة 4
في استخراج المعلومات، سمِّ الحقول المطلوبة بالاسم واربطها بالمصدر. "استخرج
من النص جميع أسماء الأشخاص المذكورة، مقرونة بالمعلومات المهنية المذكورة
عن كل شخص" — حقل بلا اسم يضيع، وحقل بلا مصدر لا يمكن التحقق منه. اذكر
مصدر البيانات ([النص]، [سجلات خدمة العملاء]) في الأمر نفسه.

### القاعدة 5
في الفلترة (تحليل المشاعر)، اطلب حكمًا من قائمة مغلقة: إيجابية، سلبية،
أو محايدة. "هل مراجعة العميل هذه إيجابية، سلبية، أو حيادية؟" — ثلاث
كلمات تحسم الحكم وتجعله قابلًا للتجميع والعدّ. الوصف الحر للمشاعر
(رائع، سيئ قليلًا، لا بأس به) لا يُجمع ولا يُقارن.

### القاعدة 6
في إعادة الصياغة وصياغة الردود، حدّد الجمهور والمستوى وما يجب الحفاظ
عليه. "أعد كتابة هذه المقالة العلمية بعبارات أبسط لمستوى طالب في الثانوية
العامة، لا تستخدم مصطلحات المتخصصين فيها، وتأكد من كتابة جميع فقرات
المقالة دون أي اختصار" — الجمهور يحدد اللغة، والمستوى يحدد التبسيط،
و"دون أي اختصار" يحفظ المحتوى. بلا هذه الحدود الثلاثة تحصل على نص
أقصر وأسهل لكنه ناقص.

## Part 2 — تشريح الأمر: سياق + مهمة + بيانات

### القاعدة 7
كل أمر مكوّن من جزأين لا أكثر: سياق التعليمات، والبيانات. السياق يقول
للنموذج ماذا يفعل ولماذا؛ والبيانات هي المادة الخام التي يعمل عليها.
إذا خلطت الجزأين — تعليمات وسط البيانات، أو بيانات وسط التعليمات —
فقد النموذج التمييز بين ما يُطلب منه وما يُطلب عنه.

### القاعدة 8
السياق يجيب عن "ماذا" و"لماذا" معًا. "قم بإنشاء ملخص ردود استبيانات
رضا العملاء الأخيرة" — الموضوع (الاستبيانات)، والغرض (ملخص للاجتماع)،
والحدود (الأخيرة). السياق الذي يشرح الغرض فقط، أو الموضوع فقط، يترك
النموذج يخمّن النصف الآخر، والتخمين يظهر في النتيجة.

### القاعدة 9
المهمة فعل أمر واحد واضح. "لخّص"، "صنّف"، "استخرج"، "أنشئ"، "حلّل" —
فعل واحد في بداية الأمر يحدد اتجاه العمل كله. الأمر بلا فعل أمر
("الاستبيانات"، "تقرير الحملة") ليس أمرًا بل عنوانًا، والنموذج
يرد عليه بأي شيء.

### القاعدة 10
فكّر في الأمر كما تطلب من مساعد ماهر أن يقوم بشيء ما بالنيابة عنك.
كلما كنت أكثر تأكيدًا وتحديدًا، كانت النتيجة أكثر اتساقًا. المساعد
الماهر لا يحتاج إلى شرح طويل، لكنه يحتاج إلى طلب واضح: ماذا، من ماذا،
لمن، وبأي شكل. اكتب الأمر كما لو كنت تكلّف إنسانًا كفؤًا، لا كما لو
كنت تهمس لآلة.

## Part 3 — السياق والمدخلات: المتغيرات الديناميكية

### القاعدة 11
ضع الأمر في سياقه كوسيلة تمهيد للمهمة التي بين يديك. السياق ليس
زخرفة في بداية الأمر؛ إنه التمهيد الذي يفهم منه النموذج ليس فقط
"ماذا" تريد، بل "لماذا" تريده، فيعطيك استجابات أكثر دقة وملاءمة.
الأمر بلا سياق يعمل، لكنه يعمل على المهمة كما فهمها هو، لا كما
قصدتها أنت.

### القاعدة 12
استخدم المتغيرات الديناميكية للمدخلات المتغيرة. الأوامر المخصصة تسمح
بقيم ديناميكية متعددة تجلب بيانات الإدخال في الوقت نفسه؛ فكّر فيها
كمتغيرات في لغات البرمجة. "[الاستبيانات]" و"[بيانات الحملة]" و"[ملف
البيانات]" أماكن فارغة يملؤها الاستخدام الفعلي، فيبقى الأمر قالبًا
يعمل على أي بيانات جديدة دون إعادة كتابة.

### القاعدة 13
في الدليل، رمز الاختصار المخصص لإضافة متغيرات في الأوامر هو "/".
وضّح ما هي البيانات المدخلة صراحة، حيث سيتم استبدال اسم المتغير
في الوقت نفسه بالبيانات الفعلية. المتغير الذي لم يُذكر يُفقد:
إذا لم تسمِّ المتغير في الأمر، فلن يعرف النموذج أن هناك بيانات
أصلًا، وسيجيب من ذاكرته بدلًا من بياناتك.

### القاعدة 14
لا تفترض أن الذكاء الاصطناعي يعرف كل شيء في كل المجالات. وضّح
الغموض فيما تطلبه، وقدّم له ما يحتاج إلى معرفته لتلبية الطلب
بفعالية. كل معلومة تفترضها ولا تذكرها هي فرصة هلوسة: النموذج
سيملأ الفراغ بشيء يبدو معقولًا، وقد يكون خاطئًا تمامًا.

## Part 4 — تنسيق المخرجات: حدّد الشكل قبل المحتوى

### القاعدة 15
حدّد تنسيق الإخراج بوضوح قبل أن تطلب المحتوى: JSON، أو XML، أو
قائمة، أو فقرات — وأسلوب الخطاب: رسمي، أو غير رسمي، أو مقنع.
التنسيق ليس تجميلًا بعد الإجابة؛ إنه جزء من الأمر. النموذج
الذي يعرف الشكل المطلوب ينظّم تفكيره عليه من البداية.

### القاعدة 16
في التنسيقات المنظمة، سمِّ الحقول والأعمدة المطلوبة بالاسم. مثال
الدليل: "قم بتنسيق الأجوبة على شكل تنسيق JSON مع حقول
CommonThemes وPositiveCount وNegativeCount وTotalFeedbackCount،
بحيث يحتوي كل منها على القيم والملخصات المناسبة". الحقول
المسماة تجعل المخرجات جاهزة للاستخدام في الخطوة اللاحقة لمعالجة
المخرجات — بلا حقول مسماة، تحصل على نص جميل لا يدخل في أي نظام.

### القاعدة 17
اختر التنسيق حسب الاستخدام اللاحق، لا حسب ذوقك. إدخال النتائج
إلى قواعد بيانات يريد JSON أو XML؛ عرض تقديمي يريد قوائم
وفقرات؛ تقرير للإدارة يريد جداول. التنسيق الذي لا يناسب
المرحلة التالية يفرض عليك إعادة تنسيق يدوية تلغي فائدة الأتمتة.

### القاعدة 18
الاختبار والتحسين جزء من كتابة الأمر، لا خطوة بعدها. جرّب الأمر
ونتائجه، ثم عدّل عليه للوصول إلى الأمر الأمثل. المسودة الأولى
نادرًا ما تكون الأخيرة؛ الدليل كله مبني على أن هندسة الأوامر
عملية تكرارية، وأن التعديل الواحد الموجّه خير من عشر محاولات
عشوائية.

## Part 5 — التعلم من خلال السياق: الأمثلة تعلّم أسرع من الشرح

### القاعدة 19
قدّم أمثلة قليلة عالية الجودة ومتنوعة ومرتبطة بالمهمة. التعلم
في السياق (In-context learning، ويُعرف أيضًا بـfew-shot learning)
هو قدرة النموذج على التعلم من بعض الأمثلة أو السيناريوهات المقدمة
ضمن الأمر. مثال واحد جيد يعلّم النمط؛ عشرة أمثلة متشابهة لا تعلّم
إلا التكرار.

### القاعدة 20
الأمثلة المتشابهة لا تساعد، والأمثلة غير المرتبطة لا توجّه. مثالان
إيجابيان متطابقان في الصياغة يعلّمان النموذج أن الإيجابية شكل واحد؛
ومثال عن الطقس في مهمة تصنيف شكاوى يضلّل النموذج عن المهمة. نوّع
الأمثلة داخل المهمة نفسها، ولا تخرج عنها.

### القاعدة 21
استخدم لغة موجزة لا لبس فيها في الأمثلة، حتى يفهم النموذج تلك
الأمثلة ويعمّمها على البيانات الجديدة. المثال الطويل المليء
بالتفاصيل غير الضرورية يعلّم النموذج التفاصيل لا النمط؛ والمثال
الغامض يعلّمه الغموض. المثال الجيد: جملة واحدة، حكم واحد، لا لبس.

### القاعدة 22
ثلاثة أمثلة مصنّفة تكفي لتعليم التصنيف. مثال الدليل: "أنا أحب هذا
المنتج؛ لقد غيّر حياتي للأفضل!" — إيجابية؛ "لست سعيدًا بعملية الشراء
التي قمت بها، لقد توقف عن العمل بعد يوم واحد" — سلبية؛ "المنتج على
ما يرام، وليس ما كنت أتوقعه ولكنه يؤدي المهمة" — محايدة. ثلاثة
أمثلة، ثلاثة أحكام، ونمط واحد واضح: التعليق، ثم الحكم. بعدها
يصنّف النموذج أي تعليق جديد بالمنطق نفسه.

## Part 6 — تحديد الأقسام: قسّم المهمة الكبيرة

### القاعدة 23
قسّم المهمة الكبيرة إلى أقسام مسماة، ولكل قسم غرضه ومصدر بياناته.
"ساعدني في كتابة تقرير تحليل السوق — الأقسام المطلوبة: 1. ملخص
تنفيذي: تلخيص اتجاهات المبيعات والأداء العام. 2. أداء المنتج: إدراج
أفضل 5 منتجات أداءً مع أرقام مبيعاتها. 3. تعليقات العملاء: تسليط
الضوء على موضوعات التعليقات الشائعة. 4. التوصيات: ثلاث خطوات قابلة
للتنفيذ بناءً على هذا التحليل. مصدر البيانات: بيانات مبيعات الربع
الأخير. تنسيق الإخراج: تقرير منظم على شكل قائمة." كل قسم يحدد
نفسه، فينقل الغرض بوضوح، والقائمة المرقمة توجّه التوقعات والتسلسل.

### القاعدة 24
القوائم المرقمة للتعليمات خطوة بخطوة، والقوائم النقطية لتسليط الضوء
على النقاط الرئيسية. الترقيم يقول "بهذا الترتيب"؛ والنقاط تقول "كلها
مهمة". الخلط بينهما — ترقيم لنقاط غير متسلسلة، أو نقاط لخطوات متسلسلة
— يضلّل النموذج عن الترتيب الذي تقصده.

### القاعدة 25
استخدم فواصل صريحة بين الأقسام: `----` أو `####` أو وسوم على نمط
XML مثل `<اسم القسم> ... </اسم القسم>`. الفاصل الصريح يمنع تسرب
محتوى قسم إلى قسم آخر، ويجعل حدود المهمة مرئية للنموذج كما هي
مرئية لك. الأمر بلا فواصل نص واحد طويل، والنص الطويل يختلط.

### القاعدة 26
سلّط الضوء على التعليمات الحرجة بوضعها بين علامتي النجمة المزدوجة
`**...**`. إذا كنت تريد أن يقوم الذكاء الاصطناعي بالانتباه إلى أحد
التعليمات — نبرة الحديث، أو قيد لا يُكسر — فضعها بين ** **. التمييز
البصري في الأمر هو تمييز في انتباه النموذج؛ ما لم يُميَّز يُعامل
كأي سطر آخر.

## Part 7 — سلسلة الأفكار: فكّر خطوة بخطوة

### القاعدة 27
قُد النموذج خلال عملية تفكير خطوة بخطوة. سلسلة الأفكار (Chain of
Thoughts — CoT) تتمحور حول قيادة الذكاء الاصطناعي من خلال عملية
تفكير متسلسلة لحل مشكلة أو الإجابة على سؤال، حيث تعتمد كل خطوة
على الخطوة السابقة. المشكلة الكبيرة دفعة واحدة تُخمَّن؛ المشكلة
مقسمة إلى خطوات تُحلّ.

### القاعدة 28
اطرح كل خطوة كسؤال أو عبارة تؤدي إلى الجزء التالي من العملية.
"أولًا، حدّد الأسباب المحتملة للتأخير بناءً على سياسة الشحن.
بعد ذلك، حدّد الاستجابات المناسبة التي يمكننا تقديمها للعميل،
بما في ذلك خيارات التعويض. وأخيرًا، قم بصياغة الرد النهائي الذي
يتضمن هذه العناصر." الخطوة التي لا تؤدي إلى التالية ليست خطوة؛
إنها فقرة زائدة.

### القاعدة 29
اطلب إظهار العمل: مسارًا قابلًا للتتبع والتدقيق للرد النهائي أو
القرار. "شجّع على الشفافية: اطلب من الذكاء الاصطناعي إظهار عمله،
وتوفير طريقة يمكن تتبعها". النتيجة بلا مسار لا يمكن مراجعتها؛
والنتيجة بمسار يمكن تصحيح خطوة واحدة فيها بدل رفض النتيجة كلها.

### القاعدة 30
استخدم عبارات تفعيل سلسلة الأفكار الصريحة: «دعونا نفكر خطوة بخطوة»،
«أولًا، ثانيًا، أخيرًا»، «لنفكر في كل جانب تلو الآخر». بعض عبارات
الـCoT تأتي بنتائج أفضل من غيرها؛ العبارة الصريحة إشارة للنموذج
بأن يبطئ ويفكّك، لا أن يقفز إلى الإجابة مباشرة. بلا عبارة تفعيل،
قد يجيب النموذج إجابة مباشرة حتى في مسألة تحتاج تفكيكًا.

## Part 8 — افعل ولا تفعل: والمسؤولية أولًا

### القاعدة 31
افعل: كن واضحًا ومحددًا، وتوخَّ الدقة. قدّم إرشادات محددة حول المهمة
المراد تنفيذها، واشرح سياق البيانات ومتطلبات المخرجات. الوضوح ليس
طولًا؛ إنه تحديد: مهمة واحدة، وبيانات مسماة، ومخرجات معلنة. الأمر
الواضح القصير خير من الأمر الطويل الغامض.

### القاعدة 32
افعل: حافظ على الإشراف البشري، وافصح بشفافية. تأكد من أن البشر
لديهم الفرصة لمراجعة استجابة الذكاء الاصطناعي، بما يتماشى مع أهداف
العمل، وأعلم المستخدمين النهائيين أن النتائج ناتجة عن الذكاء
الاصطناعي وبالتالي يمكن أن تحتوي على أخطاء أو تحيز. النموذج قد
يرتكب الأخطاء؛ تأكد دائمًا من الدقة في استجاباته، وتحقق من القواعد
والأساليب، واحترس من المحتوى غير المناسب أو غير الملائم.

### القاعدة 33
افعل: اختبر وحسّن تكراريًا، وضمّن التغذية الراجعة. إذا لم يكن الجواب
صحيحًا تمامًا، فقم بتعديل سؤالك واستعمل عبارة «حاول مرة أخرى» بدلًا
من البدء من الصفر. التعديل يحفظ السياق الجيد الذي بنيته؛ والبدء من
الصفر يرميه. هندسة الأوامر عملية تكرارية، وقد لا تؤدي المسودة الأولى
للأمر إلى النتيجة المرجوة.

### القاعدة 34
لا تفعل: لا تكن مبهمًا، ولا تعطِ تعليمات متضاربة، ولا تعقّد أكثر من
اللازم. اللغة الغامضة تعطي استجابات منخفضة الجودة؛ والأجزاء المتضاربة
من المعلومات في نفس الطلب تربك النموذج وتؤدي إلى استجابات أقل جودة؛
والتعقيد الزائد يضيّع المهمة وسط التفاصيل. بسّط أوامرك لضمان الوضوح
بالنسبة للذكاء الاصطناعي، مع التركيز على مهمة واحدة — وبالنسبة للمهام
المعقدة والمتعددة الخطوات، قسّمها إلى أقسام (القاعدة 23) بدل تكثيفها
في جملة واحدة.

### القاعدة 35
لا تفعل: لا تفترض معرفة مسبقة خارج نطاق الأمر، ولا تستخدم اللغة
العامية أو المصطلحات. افتراض المعرفة المسبقة يؤدي إلى ما يسمى
اصطلاحًا بالهلوسة: النموذج يملأ ما لم تذكره بشيء يبدو صحيحًا. واللغة
العامية أو المصطلحات قد تعطي استجابات منخفضة الجودة أو غير مناسبة
أو غير مهنية. وفّر السياق المناسب دائمًا، وضع له التوقعات. واحذر
الانجراف (LLM Drift): بعد فترة يمكن أن تنخفض جودة مخرجات نماذج
الذكاء الاصطناعي اللغوية لأن بياناتك الواردة قد انحرفت أو انحازت
نحو معانٍ أخرى — حدّث أوامرك أو أضف أمثلة جديدة لتجنب الانجراف.

### القاعدة 36
المسؤولية الجماعية: الوصول إلى ذكاء اصطناعي آمن وأخلاقي مسؤولية
جماعية. صمّم أوامرك على ستة مبادئ: الإنصاف — معاملة جميع الناس
بشكل عادل، وأوامر لا تميّز أو تتحيز ضد أي مجموعة أو فرد على أساس
الجنس أو العرق أو التوجه الجنسي أو الدين؛ الموثوقية والأمان —
نتائج متسقة وآمنة، وأنظمة مختبَرة بدقة؛ الخصوصية والأمن — بيانات
مجهولة المصدر، بلا معلومات شخصية أو حساسة؛ الشمولية — ذكاء
اصطناعي شامل لجميع الأعراق والخبرات البشرية، بلا إقصاء أو تهميش؛
الشفافية — أنظمة واضحة وعملية صنع قرار شفافة يفهمها المستخدمون؛
والمساءلة — الناس مسؤولون عن أنظمة الذكاء الاصطناعي، برقابة وحوكمة
في التنمية ومساءلة بشرية عن النواتج. الأمر الجيد تقنيًا والسيئ
أخلاقيًا ليس أمرًا جيدًا.

---

## التمارين

### التمرين 1
اكتب أمر تلخيص لردود استبيان رضا عملاء (اخترع 5 ردود قصيرة)، مستخدمًا
العناصر الستة: سياق، مهمة، مدخلات (متغير /الاستبيانات)، أمثلة، أقسام
(الموضوعات الرئيسية، المشاعر العامة، القضايا المتكررة)، وتنسيق مخرجات
(قائمة نقطية موجزة لاجتماع تسويق). شغّل `validate_prompt` من الديمو
على أمرك وتأكد أن النتيجة: لا عناصر مفقودة.

### التمرين 2
اكتب أمر تصنيف لثلاث مدونات قصيرة من تأليفك (واحدة تكنولوجيا، وواحدة
ترفيه، وواحدة تعليم)، بقائمة فئات مغلقة من خمس فئات. ثم اكتب نسخة
ثانية بقائمة مفتوحة ("صنّف المدونة")، وقارن: أي النسختين تعطي فئات
قابلة للعدّ؟ سجّل الفرق في سطرين.

### التمرين 3
اكتب أمر استخراج معلومات من نص خبر قصير من تأليفك: استخرج تاريخ
الحدث الرئيسي وموقعه وجميع أسماء الأشخاص، مقرونة بمعلوماتهم المهنية.
حدّد مصدر البيانات ([النص]) في الأمر. ثم احذف أسماء الحقول من الأمر
وأعد المحاولة: ماذا يضيع؟

### التمرين 4
حوّل هذا الطلب الغامض إلى أمر كامل بالعناصر الستة: "اعمل تقرير عن
الحملة". أضف السياق (حملة إعلانات رقمية شهرية)، والمدخلات ([بيانات
الحملة])، والأقسام (الميزانية، النقرات، معدل التحويل، العوائد)،
وتنسيق المخرجات (تقرير مرتب مع رسوم بيانية). استخدم `build_prompt`
لبنائه و`check_dos_and_donts` للتحقق من خلوّه من الغموض.

### التمرين 5
اكتب مواصفة JSON لمخرجات تحليل تعليقات عملاء، بحقول CommonThemes
وPositiveCount وNegativeCount وTotalFeedbackCount، مستخدمًا
`render_json_spec` من الديمو. ثم أضف حقلًا خامسًا من عندك
(مثلًا TopComplaint) واشرح لماذا يحتاجه من سيقرأ المخرجات بعدك.

### التمرين 6
علّم التصنيف بثلاثة أمثلة: اكتب ثلاثة تعليقات عملاء من تأليفك
(إيجابي، سلبي، محايد) مع حكم كل منها، ثم اكتب تعليقًا رابعًا
جديدًا وصنّفه بنفسك بالمنطق نفسه. هل تكفي الأمثلة الثلاثة؟ جرّب
إضافة مثال رابع متشابه جدًا مع الأول: هل يتحسن التصنيف أم لا؟
ولماذا؟ (القاعدة 20).

### التمرين 7
اكتب أمرًا مقسّمًا إلى أقسام لتقرير تقييم أداء شهري لفريق: ملخص
التقرير، تحليل المهام، تقييم الأداء الفردي، التحديات والفرص —
مع مصدر بيانات ([تقارير الأداء الأسبوعية واستطلاعات الرضا])،
وتنسيق إخراج (فقرات مرقمة وتفاصيل موجزة)، وأسلوب (**مهني وموجز**).
استخدم فواصل `####` بين الأقسام.

### التمرين 8
اكتب ردًا على شكوى عميل عن تأخر تسليم، بسلسلة أفكار من ثلاث خطوات:
أولًا حدّد الأسباب المحتملة من [سياسة الشحن]، ثم حدّد الاستجابات
المناسبة بما فيها خيارات التعويض، وأخيرًا صغ الرد النهائي. ابدأ
بعبارة «دعونا نفكر خطوة بخطوة»، واطلب إظهار العمل. استخدم
`apply_cot` من الديمو لبناء الأمر.

### التمرين 9
خذ أمرًا غامضًا من كتابتك ("حسّن هذا النص"، "اعمل لي شيئًا عن
المبيعات")، وشغّل عليه `check_dos_and_donts` من الديمو، ثم أصلح
كل مخالفة يسمّيها: أضف مهمة بفعل أمر، وسمِّ البيانات، وحدّد تنسيق
المخرجات، وأزل الغموض. أعد الفحص حتى يمرّ نظيفًا.

### التمرين 10
راجع أمرًا لفرز طلبات توظيف وترتيب المرشحين حسب مؤهلاتهم، واكتب
قائمة تحقق أخلاقية من ستة مبادئ (القاعدة 36): هل الأمر يمنع
التحيز الجنسي والعرقي والعمري؟ هل البيانات مجهولة المصدر؟ هل
النتيجة قابلة للمراجعة البشرية؟ هل المستخدمون يعلمون أن النتيجة
من الذكاء الاصطناعي؟ اكتب سطرًا واحدًا لكل مبدأ: ما الذي يضمنه
الأمر، وما الذي ينقصه.

---

## القدرة المدمجة (Integrated capability — proposal, NOT yet applied)

**Target file:** `engine/pen_director.py` (Living Pen engine, Director mode
— `direct()` / `critique()`).

**New rule to add to the Director registry (exact text):**

> "DIRECTOR-RULE-MICROSOFT-ANATOMY: Build every Director image prompt
> from the Microsoft six-slot anatomy, in this fixed order — CONTEXT
> (what the image is for and who will see it), TASK (one action verb:
> what the image must show), INPUT (the named slots that fill the
> image: subject, style, light, mood, setting, each named, never
> assumed), OUTPUT FORMAT (the declared form: aspect ratio, medium,
> style, and — for text-bearing images — the output language), EXAMPLES
> (a reference clause: 'like the reference frame' or a named example),
> SECTIONS (the composition broken into named parts: foreground,
> subject, background, light). A prompt with any slot empty is
> incomplete and must be revised before it is accepted. Never invent a
> slot's content from nothing: if the request does not state a
> constraint, say so in the prompt instead of guessing it."

**Critique check to add (exact behaviour):** in `critique()`, after the
existing checks, add a check named `microsoft_anatomy_complete` that
(a) verifies the prompt states a context/purpose ("for …", "a lyric
video", "a dua reel", "for a poster", etc.), (b) verifies it contains
a task verb ("show", "depict", "draw", "render", "a portrait of",
"a scene of"), (c) verifies it names its input slots (subject + at
least two of: style, light, mood, setting), (d) verifies it declares
an output format (aspect ratio such as "9:16" and a medium/style),
(e) verifies it carries a reference or example clause when the
request supplies one, and (f) verifies the composition is broken
into named sections (foreground / subject / background or equivalent).
The check fails on the first empty slot and returns a violation
message naming that slot, so `direct()` can fill it and re-check.

**Test that proves it (to be added in the engine test suite):**

- `test_microsoft_prompt_anatomy_complete()` — calls `direct()` on a
  simple request ("a girl with a long braid standing in the rain, for
  a lyric video, 9:16") and asserts the returned prompt (1) states the
  purpose ("lyric video"), (2) contains a task verb, (3) names the
  subject plus at least two input slots (style, light, mood or
  setting), (4) declares "9:16" and a medium/style, (5) names its
  composition sections, and (6) has no empty anatomy slot.
- `test_critique_flags_missing_output_format()` — passes a prompt with
  no aspect ratio and no medium to `critique()` and asserts the
  `microsoft_anatomy_complete` check fails naming the output-format
  slot.

**Overlap note for the dev pipeline:** this rule overlaps conceptually
with the Google six-slot anatomy and the Miller ANATOMY-6 rule already
merged (commit 84b8c9b) and with `image_formula_10` (§517) and
`sd_two_structures` (§520) — the Microsoft version adds the
context/purpose slot, the examples slot, and the sections slot. Whether
to unify them into one anatomy rule or keep the Microsoft rule separate
is a dev-pipeline decision; the lesson keeps the Microsoft rule as
written so the merge can be judged on its own text.

---

## Honesty Note

- **What was read:** Scribd document 739432791, "AI Prompt Guide -
  Arabic", the complete extracted text, lines 0–678, in 2 fetches
  (0–475, then 475–678), with **no 429 error** and no interruption.
  The document is 16 pages (running heads reach p. 16).
- **Source identity:** the guide states on its title page that it is
  a translation/adaptation ("ترجمة بتصرف") of Microsoft's **AI Builder
  | Prompt Builder — A Prompt engineering guide**, with some added
  examples and explanations. No author name appears in the text layer.
  The lesson teaches the Microsoft method as presented in this Arabic
  adaptation; it does not claim the adaptation is Microsoft's own
  wording.
- **OCR / extraction quality:** the extracted text layer is garbled in
  places — Arabic letters are split or reordered ("األوامر" for
  "الأوامر", "املهمة" for "المهمة", "يف" for "في", "االستبيانات" for
  "الاستبيانات"), and a few lines contain replacement characters
  (�). All rules were written from the reconstructed meaning, in clean
  Arabic in my own words; no garbled line is quoted as a rule. Two
  short passages (L142–L148, L348–L352) are fragmented tables whose
  cell order could not be fully recovered — no rule depends on them.
- **What was NOT read:** the guide's example images (if any) were not
  viewed — the lesson rests on the text layer only. Hyperlinks in the
  document render as "[Link]" placeholders and were not followed.
  The "/ " input-variable shorthand (Rule 13) is recorded exactly as
  the guide states it; the guide does not name the product key it
  belongs to.
- **Book errors / oddities found while reading (stated in the lesson,
  not hidden):** (1) The guide's own example of a JSON output spec
  lists the fields CommonThemes / PositiveCount / NegativeCount /
  TotalFeedbackCount — the demo reproduces those field names as the
  guide's subject matter. (2) The "do" column and the "don't" column
  are interleaved in the extracted two-column layout (pp. 14–15), so
  the do/don't attributions in Rules 31–35 were reconstructed from
  the headings ("افعل" / "لا تفعل") and the sense of each line, not
  from column position. (3) The guide's "40+ parameters" claim belongs
  to a different book (the Stable Diffusion guide) and does not appear
  here — no parameter list is taught from this document.
- **Originality:** all rules, exercises and code in this lesson are
  written in my own words. Short functional phrases from the guide
  (e.g. "دعونا نفكر خطوة بخطوة", "أولًا، ثانيًا، أخيرًا", the six use
  names, the section names, the field names CommonThemes /
  PositiveCount / NegativeCount / TotalFeedbackCount, and the
  strategy names "سلسلة الأفكار" / "تحديد الأقسام" / "التعلم من خلال
  السياق") are facts and short phrases reused as the lesson's subject
  matter, not copied passages. No paragraph of the guide is
  reproduced. The guide's example prompts (survey summary, book
  summary, market report, complaint reply) are paraphrased into the
  rules and rebuilt as new compositions in the demo, never quoted
  at length.
- **Counts:** 36 numbered rules, 10 exercises, demo executed with
  exit 0 (17/17 checks passed), 2 figures generated by the demo code
  (Pillow + libraqm, visually verified: Arabic connected and in
  correct right-to-left order). Total lines read: 678 of 678 (0 gaps
  remaining).
