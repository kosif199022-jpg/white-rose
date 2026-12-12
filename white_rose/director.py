"""المخرج: وجّه المشهد بقواعد الإخراج وانقد المخالفات.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذج
القلم الحي ``pen_director.py`` (وضع المخرج: ``direct()`` يكتب
برومبت توليد صور مفصّلًا من القواعد، و``critique()`` يقيّم
وصف مشهد مقابل القواعد نفسها ويراجع البرومبت عند المخالفة).
لا نسخ حرفي ولا استيراد من القلم: القواعد الـ 114 هنا بيانات
(تشمل مبادئ الحركة الاثني عشر PRINCIPLE-01..12 لنوع figure
وحده، لأن الشخصيتين تتحركان فتُوجَّه اللقطة وحركتها معًا)
بصياغة الوردة الخاصة (العناوين والتوجيهات مكتوبة من فهم
النموذج)، والدوال والفحوصات مكتوبة من الصفر.

المكتبة القياسية فقط. المخرج يكتب برومبتات وينقد نصًا فقط؛
لا يولّد صورًا ولا فيديو ولا يتصل بأي خدمة.

القاعدة الأصلب في الوردة، فوق القواعد الـ 114: الشخصيتان
فقط هما المسموح بهما في أي مشهد — بنت بضفيرة طويلة ومعطف
خمري وحذاء أحمر، وولد بشعر مجعد ونظارة سوداء ووشاح خمري
ومعطف رمادي. لا شخصية ثالثة ولا أسماء مخترعة لهما، والبرومبت
يثبّت وصفيهما حرفيًا في كل مرة، والنقد يفشل أي مشهد يضيف
شخصية أخرى. كذلك لا نص داخل الصورة أبدًا (الكلمات تظهر على
الفيديو لا داخل الصورة المولّدة).
"""

import math

KINDS = ("portrait", "landscape", "figure", "still_life")
ALL = KINDS

# الشخصيتان الوحيدتان المسموح بهما — الوصف الثابت الذي يدخل
# كل برومبت حرفيًا. (من مواصفات الوردة، لا أسماء مخترعة.)
GIRL = ("a girl with a long brown braid, burgundy coat and red boots")
BOY = ("a boy with curly brown hair, black glasses, maroon scarf "
       "and grey coat")
CHARACTERS_LINE = GIRL + "; " + BOY

# القواعد الـ 114 كبيانات: id -> {title, group, kinds, note}.
# العناوين والملاحظات صياغة خاصة من فهم النموذج المدروس.
RULES = {
    # --- الشبه والشخصية ---
    "COLLIER-1": {"title": "الشبه يأتي قبل كل شيء",
                  "group": "الشبه والشخصية", "kinds": ("portrait",),
                  "note": "الوجه يُعرف من أول نظرة قبل أي زخرفة."},
    "COLLIER-2": {"title": "الشخصية قبل الزينة",
                  "group": "الشبه والشخصية", "kinds": ("portrait",),
                  "note": "الزخرفة والخلفية خدم للشخصية لا العكس."},
    "COLLIER-3": {"title": "ارسمه على طبيعته اليومية",
                  "group": "الشبه والشخصية", "kinds": ("portrait",),
                  "note": "الشخصية تظهر بهيئتها المعتادة لا في وضع مصطنع."},
    "COLLIER-5": {"title": "بلا مبالغة كاريكاتيرية",
                  "group": "الشبه والشخصية",
                  "kinds": ("portrait", "figure"),
                  "note": "الملامح تبقى طبيعية؛ المبالغة تشوّه الشبه."},
    "COLLIER-7": {"title": "الوقار والضبط قبل الإبهار",
                  "group": "الشبه والشخصية",
                  "kinds": ("portrait", "figure"),
                  "note": "التعبير هادئ ومحترم؛ لا انفعال مبالغ فيه."},
    "COLLIER-9": {"title": "الدقة أساس الحرية",
                  "group": "الشبه والشخصية",
                  "kinds": ("portrait", "figure"),
                  "note": "الرسم الدقيق للملامح يتيح بعدها أي حرية أسلوبية."},
    # --- التأطير والنسب ---
    "CIVARDI-6": {"title": "الشبه جسد وروح معًا، من العام إلى الخاص",
                  "group": "التأطير والنسب", "kinds": ("portrait",),
                  "note": "ابدأ بالكتلة العامة ثم ضيّق على التفاصيل."},
    "CIVARDI-7": {"title": "اختر ما ترسمه من الإنسان أولًا",
                  "group": "التأطير والنسب", "kinds": ("portrait",),
                  "note": "التأطير قرار: ما الذي يبقى وما الذي يُستبعد."},
    "CIVARDI-8": {"title": "الوجه بحد أقصى ثلثي الحقيقي وفوق المركز",
                  "group": "التأطير والنسب", "kinds": ("portrait",),
                  "note": "حجم الوجه محدود وموضعه أعلى منتصف الكادر قليلًا."},
    "CIVARDI-9": {"title": "وضعية مريحة طبيعية من مترين بزاوية ثلاثة أرباع",
                  "group": "التأطير والنسب",
                  "kinds": ("portrait", "figure"),
                  "note": "الوضعية المريحة بزاوية ثلاثة أرباع أنجح من الأمامية."},
    "CIVARDI-10": {"title": "الثياب تحكي الشخصية والعصر",
                   "group": "التأطير والنسب",
                   "kinds": ("portrait", "figure"),
                   "note": "الملابس جزء من الهوية لا مجرد تغطية."},
    "CIVARDI-11": {"title": "خلفية سادة لا تطغى على الوجه",
                   "group": "التأطير والنسب", "kinds": ("portrait",),
                   "note": "الخلفية هادئة وتترك الوجه بطلًا."},
    "CIVARDI-12": {"title": "مصدر ضوء واحد ناعم من الجانب وأعلى قليلًا",
                   "group": "التأطير والنسب",
                   "kinds": ("portrait", "figure", "still_life"),
                   "note": "ضوء واحد منتشر يكفي؛ تعدد المصادر يشتت."},
    "CIVARDI-22": {"title": "الوجه ثلاثة أثلاث متساوية",
                   "group": "التأطير والنسب", "kinds": ("portrait",),
                   "note": "قسّم الوجه أثلاثًا متساوية للتحقق من النسب."},
    # --- القيمة والظل ---
    "BARGUE-7": {"title": "النقاط القصوى أولًا: مستطيل الإحاطة",
                 "group": "القيمة والظل",
                 "kinds": ("figure", "still_life", "landscape"),
                 "note": "ثبّت حدود الشكل الخارجية قبل أي تفصيل داخلي."},
    "BARGUE-14": {"title": "حدّ الظل قبل النمذجة",
                  "group": "القيمة والظل",
                  "kinds": ("figure", "still_life", "landscape"),
                  "note": "ارسم خط الفصل بين النور والظل قبل التظليل."},
    "BARGUE-16": {"title": "لا تثبّت أنصاف الدرجات",
                  "group": "القيمة والظل",
                  "kinds": ("figure", "still_life", "landscape"),
                  "note": "اترك الدرجات الوسطى مرنة؛ التثبيت المبكر يجمّدها."},
    "BARGUE-17": {"title": "القيمة محلية وضوئية معًا",
                  "group": "القيمة والظل",
                  "kinds": ("figure", "still_life", "landscape"),
                  "note": "كل لون له قيمته الذاتية وقيمته تحت الضوء."},
    # --- اللون والضوء ---
    "GURNEY-3": {"title": "خطة إضاءة واحدة والتزم بها",
                 "group": "اللون والضوء",
                 "kinds": ("landscape", "still_life"),
                 "note": "اختر نظام إضاءة واحدًا ولا تخلط الأنظمة."},
    "GURNEY-4": {"title": "ضوء النهار ثلاثة أنظمة تعمل معًا",
                 "group": "اللون والضوء", "kinds": ("landscape",),
                 "note": "شمس مباشرة وسماء زرقاء وضوء منعكس دافئ."},
    "GURNEY-7": {"title": "افصل النور عن الظل بفاصل قيمي واضح",
                 "group": "اللون والضوء", "kinds": ALL,
                 "note": "درجات قيمية واضحة بين جانب النور وجانب الظل."},
    "GURNEY-8": {"title": "الظل ليس أسود: قلب وضوء منعكس وظل انسداد",
                 "group": "اللون والضوء", "kinds": ALL,
                 "note": "داخل الظل تفاصيل: قلب داكن وضوء مرتد ومنطقة انسداد."},
    "GURNEY-12": {"title": "للون ثلاثة أبعاد مستقلة",
                  "group": "اللون والضوء",
                  "kinds": ("still_life", "landscape"),
                  "note": "الصبغة والقيمة والتشبع أبعاد تُضبط كل على حدة."},
    "GURNEY-20": {"title": "ظلال الألوان المتكاملة",
                  "group": "اللون والضوء",
                  "kinds": ("portrait", "landscape"),
                  "note": "ظل اللون يميل نحو مكمّله."},
    "GURNEY-23": {"title": "خريطة الجاموت مثلث يحدد المسموح",
                  "group": "اللون والضوء", "kinds": ALL,
                  "note": "لوحة محدودة داخل مثلث واحد قبل أول لمسة."},
    # --- بنية البرومبت ---
    "PROMPT-PERSONA": {"title": "الدور يحدد الذوق قبل التفاصيل",
                       "group": "بنية البرومبت", "kinds": ALL,
                       "note": "افتح بالدور؛ الذوق يتبعه."},
    "PROMPT-TEMPLATE": {"title": "قالب ثابت بخانات مكتوبة بأحرف كبيرة",
                        "group": "بنية البرومبت", "kinds": ALL,
                        "note": "خانات ثابتة الترتيب تُملأ كل مرة."},
    "PROMPT-FACTCHECK": {"title": "قائمة حقائق قابلة للفحص في النهاية",
                         "group": "بنية البرومبت",
                         "kinds": ("portrait", "figure"),
                         "note": "أنهِ البرومبت بحقائق يمكن التحقق منها."},
    "PROMPT-REFLECTION": {"title": "تبرير واحد للزاوية والإضاءة",
                          "group": "بنية البرومبت", "kinds": ALL,
                          "note": "كل اختيار زاوية أو ضوء له سبب واحد مكتوب."},
    "PROMPT-CONTEXT": {"title": "قائمتا ضمّن واستبعد صراحة",
                       "group": "بنية البرومبت", "kinds": ALL,
                       "note": "اكتب ما يدخل المشهد وما يخرج منه صراحة."},
    "PROMPT-ALTERNATIVES": {"title": "بديل واحد قبل تثبيت الاختيار",
                            "group": "بنية البرومبت",
                            "kinds": ("portrait", "landscape", "figure"),
                            "note": "قارن بديلًا واحدًا قبل قفل القرار."},
    # --- تشريح البرومبت ---
    "DIRECTOR-RULE-PROMPT-ANATOMY": {
        "title": "تشريح البرومبت: دور وسياق وفعل وتكوين وصيغة ونسبة",
        "group": "تشريح البرومبت", "kinds": ALL,
        "note": "الخانات الست بالترتيب ولا خانة تُحذف."},
    "DIRECTOR-RULE-WORKFLOW-4Q": {
        "title": "سير عمل من أربعة أسئلة: من وماذا ومعطى وشكل",
        "group": "تشريح البرومبت", "kinds": ALL,
        "note": "أجب عن الأربعة قبل كتابة البرومبت."},
    "DIRECTOR-RULE-PROGRAMMING-PROMPT-ANATOMY-6": {
        "title": "تشريح من ست خانات مع قائمة فحص من ست نقاط",
        "group": "تشريح البرومبت", "kinds": ALL,
        "note": "كل خانة تُفحص بعد كتابتها."},
    "DIRECTOR-RULE-FUNNEL-IMAGE-BRIEF": {
        "title": "موجز الصورة: جمهور وألم ومنفعة وصيغة وفعل بؤري",
        "group": "تشريح البرومبت", "kinds": ALL,
        "note": "فعل واحد في البؤرة لا أكثر."},
    "DIRECTOR-RULE-CREATOR-PROMPT-COMPLETE": {
        "title": "برومبت المبدع الكامل بلا خانات فارغة",
        "group": "تشريح البرومبت", "kinds": ALL,
        "note": "الدور والجمهور والأرقام والاستبعاد كلها مملوءة."},
    "DIRECTOR-RULE-VAULT-SLOTS-8": {
        "title": "خانات مسماة بفعل بناء وأرقام ومرشح صدق",
        "group": "تشريح البرومبت", "kinds": ALL,
        "note": "سمِّ كل خانة بفعلها وحدد أرقام الإخراج."},
    "DIRECTOR-RULE-PROMPT-ANATOMY-6": {
        "title": "التشريح الستّي: مهمة وصيغة وموضوع ونبرة وسياق ومتطلبات",
        "group": "تشريح البرومبت", "kinds": ALL,
        "note": "ست خانات لا تُحذف منها واحدة."},
    "DIRECTOR-RULE-ASKING-ANATOMY": {
        "title": "التشريح الكامل مع كلمة بذرة وقائمة فحص من سبع نقاط",
        "group": "تشريح البرومبت", "kinds": ALL,
        "note": "كلمة بذرة واحدة تضبط الاتساق."},
    "SCHMIDT-ELICIT": {"title": "استنبط المواصفات بالأسئلة قبل التثبيت",
                       "group": "تشريح البرومبت", "kinds": ALL,
                       "note": "اسأل لتستخرج المواصفات لا لتخمّنها."},
    "SCHMIDT-STOP": {"title": "شرط توقف صريح لكل برومبت استكشافي",
                     "group": "تشريح البرومبت", "kinds": ALL,
                     "note": "حدد متى يتوقف الاستكشاف."},
    "SCHMIDT-CONTRADICTION": {"title": "افحص تناقض المواصفات قبل التوليد",
                              "group": "تشريح البرومبت", "kinds": ALL,
                              "note": "مواصفتان متضادتان تُحلّان قبل الرسم."},
    "SCHMIDT-DERIVE": {"title": "اشتقّ من نمط عام بدل الاختراع من الصفر",
                       "group": "تشريح البرومبت", "kinds": ALL,
                       "note": "ابدأ من نمط مجرّب ثم خصّصه."},
    "SCHMIDT-QUALITY": {"title": "سمات الجودة على البرومبت: صيانة وموثوقية",
                        "group": "تشريح البرومبت", "kinds": ALL,
                        "note": "البرومبت الجيد يُصان ويُعاد استخدامه بثقة."},
    "SCHMIDT-NARROW": {"title": "لا تحصر المشهد في أول بديل",
                       "group": "تشريح البرومبت",
                       "kinds": ("portrait", "landscape", "figure"),
                       "note": "أبقِ البدائل مفتوحة حتى يتضح الأفضل."},
    "DIRECTOR-RULE-ROLE-PRECISION-CONTEXT": {
        "title": "دور ثم موضوع دقيق ثم سياق",
        "group": "تشريح البرومبت", "kinds": ALL,
        "note": "لا تطلب في البرومبت ما لا يُرسم."},
    "DIRECTOR-RULE-DEV-PROMPT-DISCIPLINE": {
        "title": "سلوك مطلوب أولًا ثم قيود ثم مشهد واحد",
        "group": "تشريح البرومبت", "kinds": ALL,
        "note": "مشهد واحد في كل برومبت."},
    "DIRECTOR-RULE-STEELE-4-INGREDIENTS": {
        "title": "السياق والتعليمة والبيانات والقيود والصيغة في مواضعها",
        "group": "تشريح البرومبت", "kinds": ALL,
        "note": "السياق قبل التعليمة والقيود قبل الصيغة."},
    "PROMPTENG-34": {"title": "خمسة عناصر: دور ونتيجة وهدف وسياق وقيد",
                     "group": "تشريح البرومبت", "kinds": ALL,
                     "note": "لا برومبت بلا عناصره الخمسة."},
    "DIRECTOR-RULE-COPY-CHAIN-A-B": {
        "title": "من الصورة الرمزية والتحول: قبل وبعد مع تمريرة أسلوب",
        "group": "تشريح البرومبت", "kinds": ALL,
        "note": "أظهر الحال قبل والحال بعد في مشهد واحد."},
    "PROMPT-FORMULA": {"title": "صيغة من خمس خطوات: سياق ومهمة وتعليمة وتوضيح وتحسين",
                       "group": "تشريح البرومبت", "kinds": ALL,
                       "note": "حسّن بعد التوضيح لا قبله."},
    "DIRECTOR-RULE-CREATE-SLOTS": {
        "title": "اكتمال C.R.E.A.T.E: سياق ودور وأمثلة وفعل ونبرة وتجربة",
        "group": "تشريح البرومبت", "kinds": ALL,
        "note": "مثال واحد على الأقل قبل الفعل."},
    "DIRECTOR-RULE-DOMAIN-PACK": {
        "title": "حزمة المجال من خمس خانات",
        "group": "تشريح البرومبت", "kinds": ALL,
        "note": "الدور والمهمة والجمهور والنتيجة والقيود."},
    "DIRECTOR-RULE-ENTERPRISE-PROMPT-STRUCTURE": {
        "title": "بنية دور ومهمة وصيغة مع هدف قابل للقياس",
        "group": "تشريح البرومبت", "kinds": ALL,
        "note": "الهدف رقم لا انطباع."},
    "DIRECTOR-RULE-EXPLICIT-CONSTRAINT": {
        "title": "قيد إخراج صريح وموضوع بفعل واحد",
        "group": "تشريح البرومبت", "kinds": ALL,
        "note": "فعل واحد يقود الموضوع."},
    "DIRECTOR-RULE-PROMPT-PRESCRIPTIVE-STRUCTURE": {
        "title": "تعليمة أمرية لا سؤال",
        "group": "تشريح البرومبت", "kinds": ALL,
        "note": "ابدأ بالفعل وحدد الصيغة والقيود."},
    "profit_prompt_slots": {
        "title": "خانات الربح الأربع مملوءة أو غير معروفة صراحة",
        "group": "تشريح البرومبت", "kinds": ALL,
        "note": "ميزانية ومهارة ووقت وجمهور."},
    "educational_prompt_slots": {
        "title": "الخانات الأربع للبرومبت التعليمي",
        "group": "تشريح البرومبت", "kinds": ALL,
        "note": "دور ومعلم وموضوع ومخرج بهيكله ونبرة وجمهور."},
    "EDU-PROMPT-NUMBERS": {
        "title": "برومبت التقييم يثبّت العدد والأنواع ومفتاح الإجابات",
        "group": "تشريح البرومبت", "kinds": ALL,
        "note": "لا أسئلة بلا عدد ولا إجابات بلا مفتاح."},
    "EDU-PROMPT-ONE-AT-A-TIME": {
        "title": "التبني تدريجي: برومبت واحد ثم التوسع بعد نجاحه",
        "group": "تشريح البرومبت", "kinds": ALL,
        "note": "نجاح واحد صغير قبل التوسع."},
    "DIRECTOR-RULE-ARABIC-500-SHAPE": {
        "title": "فعل أمري أولًا ثم الخانات الأربع والحقائق قبل الأسلوب",
        "group": "تشريح البرومبت", "kinds": ALL,
        "note": "لا خانة فارغة ولا أسلوب بلا حقائق."},
    "DIRECTOR-RULE-MICROSOFT-ANATOMY": {
        "title": "التشريح الستّي بالترتيب الثابت",
        "group": "تشريح البرومبت", "kinds": ALL,
        "note": "السياق والغرض ثم الفعل ثم المدخلات ثم الصيغة ثم الأمثلة ثم الأقسام."},
    "gemini_prompt_ten_components": {
        "title": "برومبت كامل من عشر خانات لا خانة واحدة",
        "group": "تشريح البرومبت", "kinds": ALL,
        "note": "الشخصية والهدف والتعليمات والنبرة والضمانات والسياق والأمثلة والقيود والصيغة والمحفزات."},
    "prompt_injection_guard": {
        "title": "افصل التعليمات عن البيانات بنيويًا",
        "group": "تشريح البرومبت", "kinds": ALL,
        "note": "تعليماتك في خانة والمحتوى الخارجي في خانة مغلقة معلنة."},
    "arabic_openai_prompt_structure": {
        "title": "شخصية في رسالة النظام وخطوات مرقمة ومرجع موثوق",
        "group": "تشريح البرومبت", "kinds": ALL,
        "note": "امتناع معلن عما لا يُفعل."},
}

RULES.update({
    # --- المنصات ---
    "midjourney_four_slot_structure": {
        "title": "هيكل الخانات الأربع بالترتيب مع فعل افتتاحي ومزاج مسمى",
        "group": "المنصات", "kinds": ALL,
        "note": "الفعل أولًا ثم الموضوع ثم الأسلوب ثم المزاج."},
    "midjourney_prompt_formula": {
        "title": "صيغة الخانات الخمس مع بارامترات داخل النطاق",
        "group": "المنصات", "kinds": ALL,
        "note": "البارامترات في النهاية وكل قيمة داخل نطاقها."},
    "photoreal_prompt_slots": {
        "title": "الخانات السبع للصورة الواقعية مع إضاءة ممكنة",
        "group": "المنصات", "kinds": ALL,
        "note": "الإضاءة المذكورة يجب أن تكون ممكنة فيزيائيًا."},
    "fantasy_prompt_world": {
        "title": "عالم الفانتازيا: نموذج أصلي ودافع وإضاءة وأسلوب ونسبة واحدة",
        "group": "المنصات", "kinds": ALL,
        "note": "نسبة أبعاد واحدة لا تتغير داخل المشهد."},
    "midjourney_three_parts": {
        "title": "الأجزاء الثلاثة بالترتيب مع بارامترات في النهاية",
        "group": "المنصات", "kinds": ALL,
        "note": "الوصف ثم الأسلوب ثم البارامترات."},
    "mj_v5_params": {"title": "كتلة بارامترات مغلقة في النهاية",
                     "group": "المنصات", "kinds": ALL,
                     "note": "لا بارامتر مبعثر داخل الوصف."},
    "abstract_prompt_slots": {
        "title": "خانات التجريدي: مرساة وعائلة أسلوب ولوحة محدودة",
        "group": "المنصات", "kinds": ALL,
        "note": "المرساة تثبّت المعنى واللوحة محدودة الألوان."},
    "sref_style_lock": {
        "title": "قفل الأسلوب بمرجع أسلوب مع وزن وإصدار ونسبة",
        "group": "المنصات", "kinds": ALL,
        "note": "مرجع الأسلوب ووزنه وإصدار المحرك تُذكر معًا."},
    "midjourney_craft_11": {
        "title": "العناصر الأحد عشر مع أوزان وبارامترات في النهاية",
        "group": "المنصات", "kinds": ALL,
        "note": "الأوزان بين 1 و3 ولا عنصر بلا وزن."},
    "image_formula_10": {
        "title": "صيغة الخانات العشر بترتيب ثابت مع مخرج واحد وكلمة مزاج واحدة",
        "group": "المنصات", "kinds": ALL,
        "note": "مزاج واحد فقط؛ مزاجان يتصارعان."},
    "dalle_photo_variables": {
        "title": "المتغيرات الخمسة للصورة الفوتوغرافية بالترتيب",
        "group": "المنصات", "kinds": ALL,
        "note": "الوقت والفيلم والعصر والعدسة والجو بالترتيب."},
    "sd_two_structures": {
        "title": "البنيتان القانونيتان مع الأقواس والأوزان والبرومبت السلبي",
        "group": "المنصات", "kinds": ALL,
        "note": "الإيجابي والسلبي حقلان منفصلان لا جملة واحدة."},
    "leonardo_prompt_formula": {
        "title": "صيغة خماسية بالترتيب مع ملمس وإضاءة ومزاج واحد",
        "group": "المنصات", "kinds": ALL,
        "note": "الملمس والإضاءة والمزاج في مواضعها."},
    "leonardo_generator_two_structures": {
        "title": "صيغتا المولّد: واقعية بالموضوع أولًا وفنية بالنوع أولًا",
        "group": "المنصات", "kinds": ALL,
        "note": "اختر الصيغة حسب الهدف ولا تخلطهما."},
    "leonardo_examples_two_modes": {
        "title": "نمطا الأمثلة: الرصّ والفقرة الوصفية",
        "group": "المنصات", "kinds": ALL,
        "note": "الرصّ للقوائم والفقرة للوصف المتصل."},
    "firefly_prompt_formula": {
        "title": "الصيغة الأساسية: موضوع ووصف وسياق وأسلوب",
        "group": "المنصات", "kinds": ALL,
        "note": "أربعة مكونات تجمع الصورة."},
    "dalle_prompt_ladder": {
        "title": "سلّم الأنواع مع رفض أسلوب الفنان الحي",
        "group": "المنصات", "kinds": ALL,
        "note": "لا تطلب أسلوب فنان حي."},
    "sd_prompt_anatomy": {
        "title": "الفئات السبع بالترتيب مع حقل سلبي وأوزان محدودة",
        "group": "المنصات", "kinds": ALL,
        "note": "الأوزان بين 0.1 و2.0."},
    "letsenhance_three_part_prompt": {
        "title": "الأجزاء الثلاثة بالترتيب مع توجيه المنصة",
        "group": "المنصات", "kinds": ALL,
        "note": "توجيه المنصة جزء من البرومبت لا ملحق به."},
    "knight_dragon_identity_lock": {
        "title": "قفل هوية مع تغيير واحد معلن وثلاث نبضات ونقطة قطع",
        "group": "المنصات", "kinds": ALL,
        "note": "تغيير واحد في كل مرة؛ أكثر من تغيير يكسر الهوية."},
    "illustration_prompt_ladder": {
        "title": "الجوانب الأحد عشر بالترتيب مع بناء مرحلي وعاطفة ولوحة مطابقة",
        "group": "المنصات", "kinds": ALL,
        "note": "ابنِ المشهد مرحلة مرحلة ولا تقفز للنهاية."},
    "ugc_ad_five_step_prompt": {
        "title": "بطاقة هوية بثمانية حقول مع صوت وحوار وكاميرا",
        "group": "المنصات", "kinds": ALL,
        "note": "الهوية والصوت والحوار والكاميرا في بطاقة واحدة."},
    "faceless_fitness_workflow": {
        "title": "قاعدة شخصية ثابتة حرفيًا مع مشهد واحد لكل فكرة",
        "group": "المنصات", "kinds": ALL,
        "note": "الشخصية الأساسية لا تتغير حرفًا؛ وكل فكرة مشهد واحد قصير."},
    # --- الدقة والقياس (قواعد قياس من الكتالوج المدروس؛ تضبط النسب
    # والتحويلات في التكوين، لا قواعد رسم بذاتها) ---
    "AHLFORS-4": {"title": "الإسقاط المجسّم: انقل الكرة إلى المستوى مع حفظ الزوايا",
                  "group": "الدقة والقياس", "kinds": ALL,
                  "note": "عند فرد سطح منحَنٍ على المستوى احفظ الزوايا."},
    "AHLFORS-34": {"title": "التحويلات المطابقة تحفظ الزوايا",
                   "group": "الدقة والقياس", "kinds": ALL,
                   "note": "تحويلات موبيوس تنقل الدوائر إلى دوائر."},
    "APOSTOL-13": {"title": "التقريب بحدوده الأولى مع باقٍ معلن",
                   "group": "الدقة والقياس",
                   "kinds": ("figure", "landscape"),
                   "note": "كل تقريب يذكر حدّه والباقي معه."},
    "APOSTOL-30": {"title": "فكّك الإيقاع إلى موجاته",
                   "group": "الدقة والقياس", "kinds": ALL,
                   "note": "كل إيقاع مركّب يُقرأ من معاملات موجاته."},
    "STEWART-24": {"title": "افصل المتغيرات؛ النمو له سقف",
                   "group": "الدقة والقياس",
                   "kinds": ("figure", "landscape"),
                   "note": "المعادلة القابلة للفصل تُحل بفصل متغيراتها."},
    "STEWART-27": {"title": "القطوع المخروطية بانحرافها المركزي",
                   "group": "الدقة والقياس",
                   "kinds": ("landscape", "still_life"),
                   "note": "الشكل يتبع انحرافه لا تخمينه."},
    "STEWART-34": {"title": "الدوال المتجهة والانحناء وإطار الحركة",
                   "group": "الدقة والقياس",
                   "kinds": ("figure", "landscape"),
                   "note": "المسار له انحناء وإطار يتحرك معه."},
    "STEWART-42": {"title": "الاهتزازات: حلّلها إلى أنماطها قبل ضبطها",
                   "group": "الدقة والقياس",
                   "kinds": ("figure", "landscape"),
                   "note": "كل اهتزاز مزيج أنماط؛ افصلها أولًا."},
    "SPIVAK-6": {"title": "المشتقة تحويل خطي لا عدد فحسب",
                 "group": "الدقة والقياس", "kinds": ALL,
                 "note": "معدل التغير اتجاه وحجم معًا."},
    "SPIVAK-21": {"title": "تغيير المتغيرات يضرب في محدد جاكوبي",
                  "group": "الدقة والقياس",
                  "kinds": ("landscape", "still_life"),
                  "note": "عند تبديل الإحداثيات صحّح المقياس."},
    "JUDSON-12": {"title": "التناظر: اعرف تناظر الشكل قبل تكراره",
                  "group": "الدقة والقياس",
                  "kinds": ("landscape", "figure", "still_life"),
                  "note": "الزمرة المتناوبة وثنائية السطوح تصفان التكرار."},
    "BURTON-36": {"title": "النسب المتتالية تقرّب الذهبية",
                  "group": "الدقة والقياس", "kinds": ALL,
                  "note": "فيبوناتشي والكسور المستمرة أدوات نسبة لا زينة عددية."},
    "AXLER-27": {"title": "كل تحويل دوران وتمدد معًا",
                 "group": "الدقة والقياس", "kinds": ALL,
                 "note": "التحليل القطبي وتفكيك القيمة المنفردة يفصلان الدوران عن التمدد."},
    "ARTIN-35": {"title": "التكرار الدائري له جذوره المنتظمة",
                 "group": "الدقة والقياس",
                 "kinds": ("landscape", "still_life"),
                 "note": "جذور الوحدة تنظم التكرار حول الدائرة."},
})

RULES.update({
    # --- مبادئ الحركة الاثنا عشر (PRINCIPLE-01..12) ---
    # القائمة الكلاسيكية المعروفة لمبادئ التحريك، بصياغة الوردة
    # الخاصة؛ لنوع figure وحده لأن الشخصيتين تتحركان، فتُوجَّه
    # اللقطة وحركتها معًا. مبالغة المبدأ 10 حركةٌ فوق الحقيقي
    # بقليل، لا كاريكاتير ملامح (COLLIER-5 يبقى حاكمًا للوجه).
    "PRINCIPLE-01": {"title": "السحق والتمدد مع ثبات الحجم",
                     "group": "مبادئ الحركة", "kinds": ("figure",),
                     "note": "الشكل ينضغط ويمتد عند الاصطدام دون أن يتغير حجمه."},
    "PRINCIPLE-02": {"title": "الترقب قبل الحركة الكبيرة",
                     "group": "مبادئ الحركة", "kinds": ("figure",),
                     "note": "حركة عكسية صغيرة تسبق الحركة الكبيرة فتُقرأ ولا تفاجئ."},
    "PRINCIPLE-03": {"title": "إخراج بتركيز واحد واضح",
                     "group": "مبادئ الحركة", "kinds": ("figure",),
                     "note": "في كل إيقاع فكرة واحدة تقود العين، لا أفكار متنافسة."},
    "PRINCIPLE-04": {"title": "طريقة بناء الحركة معلنة",
                     "group": "مبادئ الحركة", "kinds": ("figure",),
                     "note": "رسم مباشر متتابع أو وضعيات مفتاحية — الطريقة تُسمّى قبل التنفيذ."},
    "PRINCIPLE-05": {"title": "المتابعة والتداخل للأجزاء التابعة",
                     "group": "مبادئ الحركة", "kinds": ("figure",),
                     "note": "الضفيرة والوشاح والثوب يتأخرون قليلًا عن الجسم ولا يقفون معه دفعة واحدة."},
    "PRINCIPLE-06": {"title": "بطء في الدخول والخروج",
                     "group": "مبادئ الحركة", "kinds": ("figure",),
                     "note": "الحركة تتسارع وتهدأ عند الطرفين؛ لا سرعة خطية آلية."},
    "PRINCIPLE-07": {"title": "الحركة على أقواس لا خطوط مستقيمة",
                     "group": "مبادئ الحركة", "kinds": ("figure",),
                     "note": "الأيدي والرؤوس تسير في مسارات منحنية كالحياة."},
    "PRINCIPLE-08": {"title": "فعل ثانوي يدعم ولا ينافس",
                     "group": "مبادئ الحركة", "kinds": ("figure",),
                     "note": "حركة مساندة صغيرة تخدم الفعل الرئيسي ولا تسرق البؤرة."},
    "PRINCIPLE-09": {"title": "التوقيت على قدر الكتلة والمسافة",
                     "group": "مبادئ الحركة", "kinds": ("figure",),
                     "note": "الأثقل أبطأ والأبعد أطول؛ المدة تحكي الوزن."},
    "PRINCIPLE-10": {"title": "مبالغة الحركة بقليل فوق الحقيقي",
                     "group": "مبادئ الحركة", "kinds": ("figure",),
                     "note": "ادفع الحركة خطوة فوق الواقع لتُقرأ، دون تشويه الملامح."},
    "PRINCIPLE-11": {"title": "رسم متين بلا حجم منكسر",
                     "group": "مبادئ الحركة", "kinds": ("figure",),
                     "note": "الأحجام موجبة ومحدودة والجسم متماسك في كل وضعية."},
    "PRINCIPLE-12": {"title": "جاذبية مكتوبة للقطة",
                     "group": "مبادئ الحركة", "kinds": ("figure",),
                     "note": "ما يجعل اللقطة محبوبة يُكتب صراحة قبل التنفيذ."},
})

KIND_RULES = {kind: [rid for rid in RULES if kind in RULES[rid]["kinds"]]
              for kind in KINDS}

# قواعد الوردة الصلبة فوق الكتالوج الـ 114 (ليست من الـ 114).
CHARACTER_LOCK = {"id": "ROSE-CHARACTER-LOCK",
                  "title": "الشخصيتان فقط — لا ثالثة ولا أسماء مخترعة",
                  "note": "البنت بضفيرة طويلة ومعطف خمري وحذاء أحمر؛ "
                          "الولد بشعر مجعد ونظارة سوداء ووشاح خمري "
                          "ومعطف رمادي. أي شخصية أخرى مخالفة."}
NO_TEXT_IN_IMAGE = {"id": "ROSE-NO-TEXT",
                    "title": "لا نص داخل الصورة أبدًا",
                    "note": "الكلمات تظهر على الفيديو لا داخل الصورة المولّدة."}

_DEFAULT_PLANS = {
    "portrait": {
        "view": "three-quarter view",
        "framing": "head and shoulders, face slightly above the centre",
        "light": "single soft diffused light from the side, slightly above",
        "palette": "limited harmonious palette: warm skin tones, muted greys",
        "background": "plain dark unobtrusive background",
        "style": "classical oil painting portrait",
        "mood": "calm and dignified, natural expression",
        "subject": "the two characters as they usually appear",
        "composition": "face on a thirds intersection, breathing room above",
        "role": "classical portrait painter",
        "medium": "oil painting",
        "aspect": "9:16",
        "setting": "quiet studio interior",
        "action": "looking gently toward the viewer",
    },
    "landscape": {
        "view": "eye-level view with foreground, middle ground and background",
        "framing": "wide framing, horizon off-centre",
        "light": "one lighting plan kept throughout: warm direct sun, "
                 "cool sky fill, warm reflected light",
        "palette": "limited harmonious palette within one gamut triangle",
        "background": "sky graded from cool blue to pale gold near the horizon",
        "style": "oil painting of an observed landscape, from nature",
        "mood": "quiet and true to the place",
        "subject": "the two characters walking through the landscape",
        "composition": "leading lines converge on the characters",
        "role": "observational landscape painter",
        "medium": "oil painting",
        "aspect": "9:16",
        "setting": "open landscape at golden hour",
        "action": "walking together along a path",
    },
    "figure": {
        "view": "three-quarter view, full figure, about two metres away",
        "framing": "full figure with the enclosing rectangle fixed first",
        "light": "single soft diffused light from the side, slightly above",
        "palette": "limited harmonious palette: burgundy, maroon, grey, "
                   "warm skin tones",
        "background": "plain unobtrusive background that stays behind "
                      "the figures",
        "style": "classical figure painting, natural proportions",
        "mood": "calm and warm, gentle movement",
        "subject": "the two characters as they usually appear, in everyday dress",
        "composition": "figures on thirds intersections, clear ground line",
        "role": "figure painter",
        "medium": "oil painting",
        "aspect": "9:16",
        "setting": "a quiet courtyard at dusk",
        "action": "standing side by side, listening",
    },
    "still_life": {
        "view": "eye-level view, objects arranged on one table",
        "framing": "enclosing rectangle fixed first, extremes marked",
        "light": "single soft diffused light from the side, slightly above",
        "palette": "limited harmonious palette within one gamut triangle",
        "background": "plain dark unobtrusive background",
        "style": "classical still life, observed from nature",
        "mood": "quiet and still",
        "subject": "objects the two characters left behind: a lantern, "
                   "a book, a cup of tea",
        "composition": "one clear focal object, leading lines toward it",
        "role": "still life painter",
        "medium": "oil painting",
        "aspect": "9:16",
        "setting": "a table by a window at dusk",
        "action": "no figures; the objects tell the story",
    },
}

_PLAN_KEYS = ("view", "framing", "light", "palette", "background",
              "style", "mood", "subject", "composition", "role",
              "medium", "aspect", "setting", "action")

# خيار خطة اللقطة -> القواعد التي يمسّها عند تجاوزه.
_OPTION_RULES = {
    "view": ("CIVARDI-9",),
    "framing": ("CIVARDI-7", "CIVARDI-8"),
    "light": ("CIVARDI-12", "GURNEY-3", "GURNEY-4"),
    "background": ("CIVARDI-11",),
    "palette": ("GURNEY-23", "GURNEY-20"),
    "style": ("COLLIER-2", "COLLIER-5"),
    "mood": ("COLLIER-7",),
    "subject": ("COLLIER-3", "CIVARDI-10"),
    "composition": ("BARGUE-7", "CIVARDI-7"),
    "role": ("PROMPT-PERSONA",),
    "medium": ("DIRECTOR-RULE-PROMPT-ANATOMY-6",),
    "aspect": ("DIRECTOR-RULE-PROMPT-ANATOMY",),
    "setting": ("GURNEY-4",),
    "action": ("CIVARDI-9",),
}

_NEGATIVE_DEFAULT = ("no on-screen text, no subtitles, no watermark, "
                     "no third character, no extra characters, "
                     "no caricature, no deformed hands, no blurry, "
                     "no low quality")

# جانب ملاحظة -> (قاعدة، كلمات متوقعة، كلمات مناقضة، تصحيح).
_CHECKS = {
    "characters": ("ROSE-CHARACTER-LOCK",
                   ("two characters", "الشخصيتان", "the girl", "the boy",
                    "البنت", "الولد"),
                   ("third character", "third man", "third woman",
                    "third boy", "third girl", "another man", "another woman",
                    "extra character", "شخصية ثالثة", "شخص ثالث",
                    "رجل آخر", "امرأة أخرى", "شخص آخر", "third person",
                    "a crowd", "crowd of people", "جمهور من الناس"),
                   "Keep only the two approved characters; remove any "
                   "third or extra person from the scene."),
    "likeness": ("COLLIER-1",
                 ("likeness", "recognisable", "resemblance", "الشبه",
                  "تشبه", "recognizable"),
                 ("unrecognisable", "no likeness", "لا تشبه",
                  "مشوهة الملامح", "unrecognizable"),
                 "Restore the likeness first: face, braid, glasses and "
                 "scarf must read at first glance."),
    "usual_appearance": ("COLLIER-3",
                         ("as usual", "everyday", "المعتادة", "طبيعية",
                          "everyday dress"),
                         ("unusual costume", "out of character", "زي غريب",
                          "costume change", "different outfit"),
                         "Return the characters to their usual appearance "
                         "and everyday dress."),
    "caricature": ("COLLIER-5",
                   ("natural proportions", "no exaggeration", "طبيعية",
                    "proportions correct"),
                   ("caricature", "exaggerated", "كاريكاتير", "مبالغ",
                    "cartoonish distortion"),
                   "Remove the exaggeration; keep natural proportions."),
    "dignity": ("COLLIER-7",
                ("dignified", "calm", "وقار", "هادئ", "respectful"),
                ("mocking", "undignified", "ساخر", "مهين", "ridiculous"),
                "Restore a calm, dignified expression and posture."),
    "framing": ("CIVARDI-7",
                ("head and shoulders", "well framed", "تأطير",
                 "framed", "full figure"),
                ("cropped face", "face cut", "وجه مقصوص",
                 "head cut off", "feet cut off"),
                "Reframe so nothing essential is cropped."),
    "view": ("CIVARDI-9",
             ("three-quarter", "ثلاثة أرباع"),
             ("frontal", "profile", "أمامي", "جانبي"),
             "Use the planned three-quarter view."),
    "background": ("CIVARDI-11",
                   ("plain", "unobtrusive", "سادة", "هادئة", "simple"),
                   ("busy", "distracting", "مزدحمة", "تطغى",
                    "cluttered background"),
                   "Simplify the background so it never competes with "
                   "the characters."),
    "light": ("CIVARDI-12",
              ("single soft", "one light", "ضوء واحد", "ناعم",
               "soft diffused"),
              ("multiple lights", "harsh", "أضواء متعددة", "قاس",
               "conflicting lights"),
              "Return to one soft diffused light from the side, "
              "slightly above."),
    "value_separation": ("GURNEY-7",
                         ("clear separation", "فاصل واضح",
                          "light and shadow separated"),
                         ("flat values", "no separation", "مسطحة",
                          "muddy values"),
                         "Separate light from shadow by clear value steps."),
    "shadow": ("GURNEY-8",
               ("reflected light", "core", "قلب", "منعكس",
                "shadow with detail"),
               ("pure black", "أسود خالص", "black shadow",
                "pitch black shadow"),
               "Give the shadow a core, reflected light and occlusion; "
               "never pure black."),
    "gamut": ("GURNEY-23",
              ("limited palette", "gamut", "لوحة محدودة",
               "harmonious palette"),
              ("clashing colours", "ألوان متضاربة",
               "random colours", "clashing colors"),
              "Restrict the palette to one gamut triangle."),
    "text_in_image": ("ROSE-NO-TEXT",
                      ("no text", "clean image", "بلا نص",
                       "no writing in the image"),
                      ("text in the image", "on-screen text",
                       "نص داخل الصورة", "كتابة على الصورة",
                       "عنوان داخل", "title text", "words written"),
                      "Remove all text from inside the image; words belong "
                      "on the video, not in the picture."),
}

# جوانب نقد مبادئ الحركة — تُفحص لنوع figure وحده (PRINCIPLE-01..12).
_MOTION_CHECKS = {
    "motion_squash": ("PRINCIPLE-01",
                      ("squash and stretch", "volume preserved",
                       "سحق وتمدد", "الحجم ثابت"),
                      ("volume changes", "volume broken", "يتغير الحجم",
                       "حجم منكسر", "dead stop"),
                      "Squash and stretch on impact while preserving "
                      "the volume."),
    "motion_anticipation": ("PRINCIPLE-02",
                            ("anticipation", "counter-move", "ترقب",
                             "حركة عكسية"),
                            ("no anticipation", "teleport", "بلا ترقب",
                             "يظهر فجأة"),
                            "Add a small counter-move before the big move."),
    "motion_staging": ("PRINCIPLE-03",
                       ("one focus", "single focus", "تركيز واحد",
                        "بؤرة واحدة"),
                       ("two focuses", "competing actions", "تركيزان",
                        "أفعال متنافسة", "cluttered action"),
                       "Stage one clear focus per beat."),
    "motion_method": ("PRINCIPLE-04",
                      ("pose-to-pose", "straight-ahead", "وضعيات مفتاحية",
                       "رسم مباشر"),
                      ("method undeclared", "no method", "طريقة غير معلنة"),
                      "Declare the method: straight-ahead or pose-to-pose."),
    "motion_follow_through": ("PRINCIPLE-05",
                              ("follow-through", "follow through",
                               "overlapping", "متابعة", "تداخل",
                               "يتأخر قليلًا"),
                              ("stops dead", "no follow-through",
                               "يقف فجأة", "بلا متابعة"),
                              "Let trailing parts (braid, scarf, cloth) "
                              "lag a little behind the body."),
    "motion_easing": ("PRINCIPLE-06",
                      ("slow in", "ease-in-out", "ease out", "بطء في الدخول",
                       "تتسارع وتهدأ"),
                      ("linear motion", "linear ease", "حركة خطية",
                       "سرعة ثابتة"),
                      "Ease in and out; never move at a linear speed."),
    "motion_arcs": ("PRINCIPLE-07",
                    ("arc", "arcs", "قوس", "أقواس", "مسار منحني"),
                    ("straight line path", "straight path", "خط مستقيم",
                     "مسار مستقيم"),
                    "Bend spatial movement into arcs."),
    "motion_secondary": ("PRINCIPLE-08",
                         ("secondary action supports", "فعل ثانوي يدعم",
                          "supports the main action"),
                         ("secondary action competes", "steals the focus",
                          "فعل ثانوي ينافس", "يسرق البؤرة"),
                         "Keep the secondary action supporting, never "
                         "competing with the focus."),
    "motion_timing": ("PRINCIPLE-09",
                      ("timing fits", "heavier is slower", "توقيت مناسب",
                       "الأثقل أبطأ"),
                      ("too fast for its weight", "timing wrong",
                       "سريع على وزنه", "توقيت خاطئ"),
                      "Fit duration to mass and distance: heavier "
                      "moves slower."),
    "motion_exaggeration": ("PRINCIPLE-10",
                            ("slightly exaggerated motion",
                             "مبالغة حركة خفيفة", "فوق الحقيقي بقليل"),
                            ("motion understated", "flat motion",
                             "حركة باهتة", "بلا مبالغة حركة"),
                            "Push the motion a little past reality so it "
                            "reads — without distorting the faces."),
    "motion_solid": ("PRINCIPLE-11",
                     ("solid drawing", "رسم متين", "حجم متماسك"),
                     ("broken volume", "negative scale", "حجم مكسور",
                      "مقياس سالب"),
                     "Keep volumes positive, bounded and solid in "
                     "every pose."),
    "motion_appeal": ("PRINCIPLE-12",
                      ("appeal note", "lovable", "جاذبية مكتوبة", "محبوبة"),
                      ("no appeal", "unappealing", "بلا جاذبية",
                       "غير محبوبة"),
                      "Write down what makes this shot lovable."),
}

# جوانب النقد النصي للبرومبت نفسه (تُقرأ من نص البرومبت لا من ملاحظة).
_PROMPT_CHECKS = ("prompt_anatomy", "prompt_characters", "prompt_no_text")

_NEGATIONS = ("no ", "not ", "without ", "never ", "لا ", "بدون ",
              "بلا ", "غير ", "لا يوجد ")


def _clean(value):
    text = str(value or "").strip()
    return " ".join(text.split())


def _contains_unnegated(text, phrase):
    """هل العبارة موجودة بلا نفي قبلها مباشرة؟"""
    low = text.casefold()
    phrase = phrase.casefold()
    start = 0
    while True:
        i = low.find(phrase, start)
        if i < 0:
            return False
        window = low[max(0, i - 14):i]
        if not any(neg in window for neg in _NEGATIONS):
            return True
        start = i + len(phrase)


def director_rules(kind=None):
    """أعد كتالوج القواعد (كلها أو لنوع مشهد واحد)."""
    if kind is None:
        return [{"id": rid, **RULES[rid]} for rid in RULES]
    if kind not in KINDS:
        raise ValueError("kind must be one of: " + ", ".join(KINDS))
    return [{"id": rid, **RULES[rid]} for rid in KIND_RULES[kind]]


def _build_prompt(kind, brief, plan):
    lines = [
        "Role: " + plan["role"] + ".",
        "Subject: " + brief + ".",
        "Characters: " + CHARACTERS_LINE + ". Only these two characters "
        "appear; no third character, no extra people, no invented names.",
        "Action: " + plan["action"] + ".",
        ("Motion: squash and stretch with volume preserved, a small "
         "anticipation counter-move before big moves, one clear focus, "
         "follow-through on braid and scarf, slow in and slow out, "
         "movement on arcs, a supporting secondary action, timing "
         "fitted to mass, motion pushed a little past reality, solid "
         "drawing, and a written appeal note."
         if kind == "figure" else "Motion: still image, no movement."),
        "Setting: " + plan["setting"] + ".",
        "Camera: " + plan["view"] + "; framing: " + plan["framing"] + ".",
        "Light: " + plan["light"] + ".",
        "Palette: " + plan["palette"] + ".",
        "Background: " + plan["background"] + ".",
        "Composition: " + plan["composition"] + ".",
        "Style: " + plan["style"] + ", " + plan["medium"] + ".",
        "Mood: " + plan["mood"] + ".",
        "Format: still image, aspect ratio " + plan["aspect"] + ".",
        "Exclude: " + _NEGATIVE_DEFAULT + ".",
        "Facts to check: the girl keeps her long brown braid, burgundy "
        "coat and red boots; the boy keeps his curly brown hair, black "
        "glasses, maroon scarf and grey coat.",
    ]
    return "\n".join(lines)


def direct(brief, kind="figure", **options):
    """وجّه مشهدًا: اكتب برومبت توليد صور مفصّلًا من موجز قصير.

    ``brief`` وصف قصير للموضوع، و``kind`` نوع المشهد
    (portrait / landscape / figure / still_life). أي خيار من
    خانات خطة اللقطة (view, framing, light, palette, background,
    style, mood, subject, composition, role, medium, aspect,
    setting, action) يجوز تجاوزه؛ كل تجاوز يُسجَّل مع القواعد
    التي يمسّها فلا تُكسر قاعدة بصمت. وصفا الشخصيتين ثابتان
    ولا يقبلان التجاوز.
    """
    if kind not in KINDS:
        raise ValueError("kind must be one of: " + ", ".join(KINDS))
    brief = _clean(brief)
    if not brief:
        raise ValueError("director: brief must not be empty")
    unknown = sorted(set(options) - set(_PLAN_KEYS))
    if unknown:
        raise ValueError("unknown option(s) for director: "
                         + ", ".join(unknown))
    plan = dict(_DEFAULT_PLANS[kind])
    overrides = []
    for name in sorted(options):
        value = _clean(options[name])
        if not value:
            raise ValueError("director: option %r must not be empty" % name)
        plan[name] = value
        touched = [rid for rid in _OPTION_RULES.get(name, ())
                   if rid in KIND_RULES[kind]]
        overrides.append({
            "option": name, "value": value, "rules_touched": touched,
            "note": ("overrides rule default %s" % ", ".join(touched)
                     if touched else "no lesson rule attached"),
        })
    return {
        "kind": kind, "brief": brief, "shot_plan": plan,
        "characters": {"girl": GIRL, "boy": BOY},
        "image_prompt": _build_prompt(kind, brief, plan),
        "negative_prompt": _NEGATIVE_DEFAULT,
        "rules_applied": list(KIND_RULES[kind]),
        "rules_total": len(RULES),
        "overrides": overrides,
    }


def director_plan(brief, kind="figure", **options):
    """خطة المخرج من موجز (واجهة الوردة فوق :func:`direct`)."""
    return direct(brief, kind=kind, **options)


def _prompt_text_checks(direction):
    """افحص نص البرومبت نفسه: التشريح وقفل الشخصيتين ومنع النص."""
    prompt = direction.get("image_prompt") or ""
    low = prompt.casefold()
    checks = []
    anatomy_labels = ("role:", "subject:", "characters:", "action:",
                      "camera:", "format:")
    missing = [label for label in anatomy_labels if label not in low]
    if missing:
        checks.append({"rule": "DIRECTOR-RULE-PROMPT-ANATOMY",
                       "aspect": "prompt_anatomy", "status": "fail",
                       "note": "prompt anatomy is missing: "
                               + ", ".join(missing)})
    else:
        checks.append({"rule": "DIRECTOR-RULE-PROMPT-ANATOMY",
                       "aspect": "prompt_anatomy", "status": "pass",
                       "note": "prompt anatomy complete: role, subject, "
                               "characters, action, camera, format"})
    if GIRL.casefold() in low and BOY.casefold() in low:
        checks.append({"rule": "ROSE-CHARACTER-LOCK",
                       "aspect": "prompt_characters", "status": "pass",
                       "note": "prompt names exactly the two approved "
                               "characters"})
    else:
        checks.append({"rule": "ROSE-CHARACTER-LOCK",
                       "aspect": "prompt_characters", "status": "fail",
                       "note": "prompt must name both approved characters "
                               "with their fixed descriptions"})
    if "no on-screen text" in low:
        checks.append({"rule": "ROSE-NO-TEXT",
                       "aspect": "prompt_no_text", "status": "pass",
                       "note": "prompt excludes on-screen text"})
    else:
        checks.append({"rule": "ROSE-NO-TEXT",
                       "aspect": "prompt_no_text", "status": "fail",
                       "note": "prompt must exclude on-screen text"})
    return checks


def critique(observations, direction):
    """انقد وصف مشهد مقابل قواعد التوجيه، وراجع البرومبت عند المخالفة.

    ``observations`` قاموس جانب -> ملاحظة نصية قصيرة عمّا يُرى في
    المشهد (يكتبها من يرى الصورة؛ المخرج لا يرى صورًا)،
    و``direction`` قاموس سبق أن أعاده :func:`direct`.

    يعيد ``verdict`` ("pass" / "revise") وقائمة ``checks``
    (القاعدة والجانب والحالة pass/fail/unknown والملاحظة)
    و``revised_prompt`` (None عند النجاح؛ وإلا البرومبت الأصلي
    مضافًا إليه كتلة تصحيحات تعالج المخالفات فقط — الأجزاء
    الناجحة تبقى كما هي حرفيًا).
    """
    if not isinstance(direction, dict) or "kind" not in direction:
        raise ValueError("direction must be a dict returned by direct()")
    if not isinstance(observations, dict):
        raise ValueError("observations must be a dict of aspect -> note")
    kind = direction["kind"]
    if kind not in KINDS:
        raise ValueError("unknown kind in direction: %r" % (kind,))
    checks = []
    failed = []
    plan = direction.get("shot_plan") or {}
    aspects = dict(_CHECKS)
    if kind == "figure":
        aspects.update(_MOTION_CHECKS)
    for aspect, (rule_id, expected, contradicts, fix) in aspects.items():
        if aspect == "view":
            planned = str(plan.get("view", "")).casefold()
            if "front" in planned:
                expected, contradicts = (("front", "frontal", "أمامي"),
                                         ("three-quarter", "three quarter",
                                          "profile", "جانبي"))
            elif "profile" in planned:
                expected, contradicts = (("profile", "جانبي"),
                                         ("three-quarter", "three quarter",
                                          "frontal", "front view", "أمامي"))
        note = observations.get(aspect)
        if note is None or not str(note).strip():
            checks.append({"rule": rule_id, "aspect": aspect,
                           "status": "unknown",
                           "note": "not observed; no note supplied"})
            continue
        text = str(note).casefold()
        if any(_contains_unnegated(text, word) for word in contradicts):
            checks.append({"rule": rule_id, "aspect": aspect,
                           "status": "fail",
                           "note": "observation contradicts the rule: %s"
                                   % str(note).strip()})
            failed.append((aspect, rule_id, fix))
        elif any(_contains_unnegated(text, word) for word in expected):
            checks.append({"rule": rule_id, "aspect": aspect,
                           "status": "pass",
                           "note": "observation matches the rule: %s"
                                   % str(note).strip()})
        else:
            checks.append({"rule": rule_id, "aspect": aspect,
                           "status": "unknown",
                           "note": "observation does not settle the rule: %s"
                                   % str(note).strip()})
    for entry in _prompt_text_checks(direction):
        checks.append(entry)
        if entry["status"] == "fail":
            fix = {"prompt_anatomy": "Restore the full prompt anatomy: "
                                      "role, subject, characters, action, "
                                      "camera, format.",
                   "prompt_characters": "Name both approved characters "
                                        "with their fixed descriptions; "
                                        "no third character.",
                   "prompt_no_text": "Add the exclusion: no on-screen "
                                     "text inside the image."}[entry["aspect"]]
            failed.append((entry["aspect"], entry["rule"], fix))
    verdict = "revise" if failed else "pass"
    revised = None
    if failed:
        fixes = "\n".join("- [%s] %s: %s" % (rule, aspect, fix)
                          for aspect, rule, fix in failed)
        revised = (direction.get("image_prompt") or "") + \
            "\n\nCorrections (address only these):\n" + fixes
    return {"verdict": verdict, "checks": checks,
            "failed": [aspect for aspect, _r, _f in failed],
            "revised_prompt": revised,
            "rules_checked": len(checks),
            "failures": len(failed)}


def director_check(direction, observations):
    """نقد الوردة فوق :func:`critique` (الاتجاه أولًا ثم الملاحظات)."""
    return critique(observations, direction)


def director_report(direction, observations=None):
    """تقرير كامل: التوجيه + النقد (إن وُجدت ملاحظات) + نص."""
    if not isinstance(direction, dict) or "kind" not in direction:
        raise ValueError("director_report needs a direction from direct()")
    result = {"capability": "direct.director_rules",
              "kind": direction["kind"], "brief": direction["brief"],
              "rules_applied": len(direction.get("rules_applied", [])),
              "rules_total": len(RULES),
              "prompt": direction.get("image_prompt"),
              "negative_prompt": direction.get("negative_prompt"),
              "overrides": direction.get("overrides", [])}
    if observations is None:
        result["verdict"] = "not_checked"
        result["checks"] = []
        result["revised_prompt"] = None
        result["ok"] = True
    else:
        review = critique(observations, direction)
        result["verdict"] = review["verdict"]
        result["checks"] = review["checks"]
        result["failed"] = review["failed"]
        result["revised_prompt"] = review["revised_prompt"]
        result["ok"] = review["verdict"] == "pass"
    result["text"] = director_text(result)
    return result


def director_text(report):
    """سطر ملخص + سطر لكل مخالفة."""
    lines = ["المخرج (%s): %d قاعدة مطبقة من %d، البرومبت %s"
             % (report.get("kind"), report.get("rules_applied", 0),
                report.get("rules_total", len(RULES)),
                "جاهز" if report.get("prompt") else "ناقص")]
    verdict = report.get("verdict")
    if verdict == "not_checked":
        lines.append("لم يُنقد بعد — أرسل ملاحظات المشهد للنقد.")
    elif verdict == "pass":
        lines.append("النقد: يمر — لا مخالفات.")
    else:
        failed = report.get("failed", [])
        lines.append("النقد: يُراجَع — %d مخالفة: %s"
                     % (len(failed), ", ".join(failed)))
        for check in report.get("checks", []):
            if check["status"] == "fail":
                lines.append("[%s] %s: %s"
                             % (check["rule"], check["aspect"],
                                check["note"]))
        lines.append("البرومبت المراجَع جاهز في revised_prompt.")
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _director_handler(payload):
    if not isinstance(payload, dict) or "brief" not in payload:
        raise ValueError("director needs {'brief': ...}")
    options = {k: v for k, v in payload.items()
               if k not in ("brief", "kind", "observations", "seconds", "styles")}
    seconds = payload.get("seconds")
    if "seconds" in payload and (type(seconds) not in (int, float) or
                                 not 0 < seconds <= 600 or not math.isfinite(seconds)):
        raise ValueError("seconds must be finite and in (0, 600]")
    styles = payload.get("styles", [])
    if "styles" in payload:
        if ("style" in options or not isinstance(styles, list) or
                not 1 <= len(styles) <= 8 or any(not isinstance(label, str) or
                    not 1 <= len(label.strip()) <= 80 for label in styles)):
            raise ValueError("use 1–8 style labels, without a separate style override")
        styles = [label.strip() for label in styles]
        options["style"] = " + ".join(styles)
    direction = direct(payload["brief"], payload.get("kind", "figure"), **options)
    report = director_report(direction, payload.get("observations"))
    if "seconds" in payload or "styles" in payload:
        report.update(result_type="plan_only", requested_duration_seconds=seconds,
                      requested_styles=styles)
    return report


HANDLERS = {"direct.director_rules": _director_handler}
INFO = {
    "direct.director_rules": ("وجّه المشهد بقواعد المخرج وانقد المخالفات — "
                              "برومبت مفصّل من موجز ونقد نصّي",
                              "brief, kind?, observations?, view?, light?, "
                              "aspect?, setting?, action?, seconds?, styles[]?"),
}
