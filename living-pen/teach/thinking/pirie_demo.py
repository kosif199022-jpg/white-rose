#!/usr/bin/env python3
"""pirie_demo.py — companion code for the Pirie lesson (own code).

Executable procedures distilled from Madsen Pirie's
"How to Win Every Argument" (Scribd doc 483284613):
  * a fallacy-detection checklist over all 79 entries in the book,
  * a conditional-argument checker (modus ponens / modus tollens vs.
    affirming the consequent / denying the antecedent),
  * a syllogism checker (exclusive premises, undistributed middle,
    illicit process, existential fallacy, positive conclusion from a
    negative premise, false conversion, quaternio terminorum),
  * an argument-structure checker (premises / conclusion consistency,
    burden of proof, quantification).

Run:  python3 pirie_demo.py
"""

from dataclasses import dataclass, field

# ---------------------------------------------------------------- data ---

# category codes follow Pirie's own classification (pp. 179-182):
#   formal, linguistic, omission, intrusion, presumption
@dataclass
class Fallacy:
    name_en: str
    name_ar: str
    category: str
    signals: tuple  # words/phrases that should trigger the check
    test: str        # the detection question, in one line
    reply: str       # how to answer it, in one line


FALLACIES = [
    Fallacy("Abusive analogy", "التشبيه المُهين", "presumption",
            ("like a", "as much as", "no more than a"),
            "هل التشبيه يضيف مادة غير مُبرهَنة ليُثير السخرية بدل البرهان؟",
            "افصل التشبيه عن الدعوى: هل يبقى أي دليل بعد حذف الصورة؟"),
    Fallacy("Accent", "التشديد/النبرة", "linguistic",
            ("only", "merely", "just"),
            "هل يتغيّر المعنى إذا تغيّر التشديد على كلمة؟",
            "أعد صياغة الجملة بلا تشديد واطلب الالتزام بالمعنى الحرفي."),
    Fallacy("Accident", "الحادثة/الاستثناء الشاذ", "presumption",
            ("but what about the case where", "suppose"),
            "هل الحالة الشاذة تُلغي القاعدة العامة أم هي استثناء معترف به؟",
            "أقرّ بالاستثناء وذكّر بأن القاعدة تحمل تقييد «كل الأمور متساوية»."),
    Fallacy("Affirming the consequent", "إثبات التالي", "formal",
            ("if", "then", "so"),
            "هل استُدلّ من وقوع التالي على وقوع المقدَّم؟",
            "اذكر سببًا آخر ممكنًا للنتيجة نفسها."),
    Fallacy("Amphiboly", "الغموض التركيبي", "linguistic",
            ("which", "he", "she", "it"),
            "هل يمكن قراءة الجملة كلها بطريقتين بسبب النحو أو الضمير؟",
            "اطلب تحديد المرجع: مَن المقصود بالضمير؟"),
    Fallacy("Analogical fallacy", "المغالطة التشبيهية", "presumption",
            ("like", "just as", "similar to"),
            "هل يُفترض تشابهٌ في المجهول لمجرّد تشابهٍ في المعلوم؟",
            "التشبيه أداة توضيح لا مصدر معرفة: اطلب دليلًا مستقلًا."),
    Fallacy("Antiquitam, argumentum ad", "الاحتجاج بالقدم", "presumption",
            ("always been done", "traditional", "old ways"),
            "هل القدم وحده هو الدليل على الصواب؟",
            "العمر يشهد للتجربة لا للحقيقة: اطلب مزايا الحجة نفسها."),
    Fallacy("Apriorism", "المبدئية المسبقة", "presumption",
            ("we know", "cannot be", "must be"),
            "هل يُرفَض الدليل لأنه يخالف مبدأً مُسلَّمًا به مسبقًا؟",
            "المبادئ تُختبر بالوقائع لا العكس: اعرض الواقعة أولًا."),
    Fallacy("Baculum, argumentum ad", "الاحتجاج بالقوة/العصا", "intrusion",
            ("or else", "you wouldn't want", "if you don't"),
            "هل يُستبدل التهديد بالعواقب بالدليل؟",
            "سمِّ التهديد: القوة قد تُقنع لكنها لا تُبرهن."),
    Fallacy("Bifurcation", "الثنائية الزائفة", "presumption",
            ("either", "or", "you are either with us"),
            "هل الخياران المعروضان هما كل الخيارات فعلًا؟",
            "اذكر خيارًا ثالثًا واحدًا يكفي لإسقاط الثنائية."),
    Fallacy("Blinding with science", "التعمية بالعلم", "intrusion",
            ("studies show", "syndrome", "paradigm", "quantum"),
            "هل المصطلحات التقنية تخفي ادعاءً بلا دليل تجريبي؟",
            "ترجم الادعاء إلى لغة بسيطة ثم اسأل عن الدليل."),
    Fallacy("The bogus dilemma", "المعضلة الزائفة", "omission",
            ("either", "or", "must choose"),
            "هل النتائج المزعومة صحيحة وهل الخيار شامل فعلًا؟",
            "امسك بقرنَي المعضلة: أنكر نتيجة، أو مرّ بين القرنين بخيار ثالث."),
    Fallacy("Circulus in probando", "الدوران في البرهان", "presumption",
            ("because", "trust me", "as we know"),
            "هل الدليل نفسه مصدَّقٌ بالنتيجة التي يدعمها؟",
            "اطلب مصدرًا مستقلًا عن النتيجة."),
    Fallacy("The complex question", "السؤال المركّب", "presumption",
            ("have you stopped", "why did you", "when did you"),
            "هل السؤال يفترض واقعة لم تُثبَت؟",
            "قسّم السؤال: أنكر الافتراض قبل الإجابة."),
    Fallacy("Composition", "التركيب", "linguistic",
            ("each", "every member", "all of them"),
            "هل يُنسب للكل ما هو صحيح عن الأفراد؟",
            "الجماعة كيان مستقل: صفات الأفراد لا تنتقل إليها تلقائيًا."),
    Fallacy("Concealed quantification", "الكمّية المخفية", "omission",
            ("teenagers are", "lawyers are", "politicians are"),
            "هل الادعاء عن «كل» أم «بعض»؟ الكمّية غير مذكورة.",
            "اسأل: كلهم أم بعضهم؟ وألزم المتكلم بكمّية صريحة."),
    Fallacy("Conclusion which denies premises", "نتيجة تناقض مقدماتها", "formal",
            ("everything", "nothing", "all"),
            "هل النتيجة تناقض ما سُلِّم به في المقدمات؟",
            "أظهر التناقض: إحدى المقدمات أو النتيجة خاطئة حتمًا."),
    Fallacy("Contradictory premises", "المقدمات المتناقضة", "formal",
            ("both", "at the same time"),
            "هل يمكن أن تكون المقدمتان صحيحتين معًا؟",
            "من مقدمات متناقضة يُستدل على أي شيء؛ ارفض البناء كله."),
    Fallacy("Crumenam, argumentum ad", "الاحتجاج بالمال", "intrusion",
            ("rich", "millionaire", "if you're so right"),
            "هل الثروة تُستخدم مقياسًا للصواب؟",
            "المال لا علاقة له بالحقيقة: اطلب الدليل لا الرصيد."),
    Fallacy("Cum hoc ergo propter hoc", "مع هذا إذن بسببه", "presumption",
            ("correlated", "at the same time", "goes with"),
            "هل التزامن وحده هو دليل السببية؟",
            "ابحث عن عامل ثالث مشترك أو عن مصادفة."),
    Fallacy("Damning the alternatives", "تشويه البدائل", "omission",
            ("look at the others", "all the others are"),
            "هل إثبات سوء البدائل يثبت حُسن المقترح؟",
            "كل البدائل قد تكون سيئة: قيّم المقترح بذاته."),
    Fallacy("Definitional retreat", "التراجع التعريفي", "omission",
            ("what I meant was", "by that I mean"),
            "هل تغيّر معنى الكلمة بعد الاعتراض؟",
            "ألزم المتكلم بالمعنى الأصلي المتعارف عليه."),
    Fallacy("Denying the antecedent", "إنكار المقدَّم", "formal",
            ("if", "since not", "didn't"),
            "هل استُدلّ من عدم وقوع المقدَّم على عدم وقوع التالي؟",
            "اذكر سببًا آخر ممكنًا للنتيجة."),
    Fallacy("Dicto simpliciter", "التعميم المطلق", "presumption",
            ("all", "every", "always"),
            "هل تُطبَّق قاعدة عامة على حالة خاصة بلا استثناء؟",
            "أظهر خصوصية الحالة التي تجعلها استثناءً مشروعًا."),
    Fallacy("Division", "التقسيم", "linguistic",
            ("the group is", "as a nation"),
            "هل يُنسب للفرد ما هو صحيح عن الجماعة ككل؟",
            "صفة الكل لا تنتقل إلى أفراده تلقائيًا."),
    Fallacy("Emotional appeals", "المناشدات العاطفية", "intrusion",
            ("think of the children", "imagine", "fear"),
            "هل العاطفة تُستخدم لتقرير مسألة واقع؟",
            "العاطفة تحرّك الفعل لا الحكم: افصل الشعور عن الدليل."),
    Fallacy("Equivocation", "الالتباس اللفظي", "linguistic",
            ("end", "right", "free", "law"),
            "هل تُستخدم الكلمة نفسها بمعنيين في الحجة الواحدة؟",
            "ثبّت معنى واحدًا للكلمة طوال الحجة."),
    Fallacy("Every schoolboy knows", "كل تلميذ يعرف", "intrusion",
            ("everyone knows", "obviously", "it is obvious"),
            "هل يُستبدل الخجل من الجهل بالدليل؟",
            "«البداهة» ليست دليلًا: اطلب البرهان."),
    Fallacy("The exception that proves the rule", "الاستثناء الذي يثبت القاعدة", "omission",
            ("exception", "proves the rule"),
            "هل يُطرَد الاعتراض الصحيح بوصفه استثناءً؟",
            "الاستثناء الحقيقي ينقض القاعدة الكلية؛ ألزم بتقييد القاعدة."),
    Fallacy("Exclusive premises", "المقدمات السالبة", "formal",
            ("no", "none", "not"),
            "هل المقدمتان سالبتان معًا؟",
            "من سالبتين لا نتيجة: لا يُستدل بشيء."),
    Fallacy("The existential fallacy", "المغالطة الوجودية", "formal",
            ("all", "some", "therefore some"),
            "هل النتيجة الجزئية تفترض وجودًا لم تفترضه المقدمات الكلية؟",
            "الكلّي لا يثبت الوجود؛ اطلب دليل وجود مستقلًا."),
    Fallacy("Ex-post-facto statistics", "إحصاءات بعد الوقوع", "presumption",
            ("1 in a million", "what are the chances", "incredible coincidence"),
            "هل يُحسب احتمال حدثٍ وقع فعلًا كما لو كان تنبؤًا؟",
            "شيء ما لا بد أن يقع؛ الاحتمال المنخفض بعد الوقوع لا يدل على خارق."),
    Fallacy("Extensional pruning", "تقليم المعنى", "omission",
            ("all I said was", "strictly speaking", "literally"),
            "هل يُتراجَع إلى تعريف حرفي ضيق بعد أن فُهم معنى أوسع؟",
            "المعنى هو ما يفهمه السامع عادةً: ألزم به."),
    Fallacy("False conversion", "العكس الزائف", "formal",
            ("all", "some are not"),
            "هل عُكس موضوع ومحمول عبارة من نوع «كل» أو «بعض ليس»؟",
            "العكس الصحيح فقط لـ«بعض» و«لا أحد»."),
    Fallacy("False precision", "الدقة الزائفة", "presumption",
            ("63 per cent", "twice as good", "99 per cent"),
            "هل الأرقام الدقيقة تقيس ما لا يُقاس أصلًا؟",
            "اسأل عن أداة القياس ووحدة القياس وهامش الخطأ."),
    Fallacy("The gambler's fallacy", "مغالطة المقامر", "presumption",
            ("due", "third time lucky", "bound to"),
            "هل يُفترض أن الماضي يؤثر في حدث عشوائي مستقل؟",
            "كل محاولة مستقلة: الاحتمال لا يتذكر."),
    Fallacy("The genetic fallacy", "المغالطة الجينية/المصدر", "intrusion",
            ("came from", "Hitler", "Mussolini", "it was invented by"),
            "هل يُرفَض الرأي لمصدره بدل محتواه؟",
            "الحجة تقف وحدها: قيّم المحتوى لا القائل."),
    Fallacy("Half-concealed qualification", "التقييد نصف المخفي", "omission",
            ("practically", "almost every", "nearly all"),
            "هل التقييد موجود لفظًا لكنه مخفي بالتشديد على التعميم؟",
            "أبرز التقييد: الادعاء محدود به فعلًا."),
    Fallacy("Hedging", "التحوط اللفظي", "omission",
            ("reasonable", "limited", "in a sense"),
            "هل الصياغة تحتمل معنيين ليُختار لاحقًا ما يناسب النتيجة؟",
            "اطلب صياغة واحدة لا تحتمل التبديل."),
    Fallacy("Hominem (abusive), argumentum ad", "الشخصنة بالإهانة", "intrusion",
            ("you are", "he is a", "far be it from me"),
            "هل يُهاجَم الشخص بدل حجته؟",
            "الحجة تُوزن بذاتها؛ أعد النقاش إلى الدليل."),
    Fallacy("Hominem (circumstantial), argumentum ad", "الشخصنة بالظروف", "intrusion",
            ("as a Christian", "as a member of", "well he would say that"),
            "هل يُطلب القبول بسبب ظروف السامع أو يُرفَض الرأي بسبب ظروف قائله؟",
            "الظروف لا تثبت ولا تنفي: ناقش المضمون."),
    Fallacy("Ignorantiam, argumentum ad", "الاحتجاج بالجهل", "omission",
            ("no one has proved", "never been disproved", "cannot prove"),
            "هل يُستدل من غياب الدليل على ثبوت العكس؟",
            "غياب الدليل ليس دليل غياب؛ من يدّعي يثبت."),
    Fallacy("Ignoratio elenchi", "إثبات غير المطلوب", "intrusion",
            ("what we have done is", "the point is"),
            "هل المُثبَت فعلًا هو المطلوب إثباته؟",
            "أعد صياغة المطلوب وقارنه بالمُثبَت."),
    Fallacy("Illicit process", "العملية غير المشروعة", "formal",
            ("all", "some", "therefore all"),
            "هل النتيجة تتحدث عن «كل» فئة لم تتحدث عنها المقدمات إلا عن «بعض»؟",
            "الموزَّع في النتيجة يجب أن يكون موزَّعًا في المقدمة."),
    Fallacy("Irrelevant humour", "الفكاهة غير ذات الصلة", "intrusion",
            ("reminds me of a story", "joke"),
            "هل النكتة صرَفت الانتباه عن الحجة؟",
            "اضحك ثم أعد السؤال الأصلي."),
    Fallacy("Lapidem, argumentum ad", "الاحتجاج بالحجر", "omission",
            ("I won't hear", "nonsense", "there's an end on't"),
            "هل يُرفَض الدليل دون مناقشة؟",
            "الرفض بلا نقاش ليس ردًا: اطلب مناقشة الدعوى."),
    Fallacy("Lazarum, argumentum ad", "الاحتجاج بالفقر", "intrusion",
            ("poor", "simple", "humble"),
            "هل الفقر يُستخدم دليلًا على الصواب؟",
            "الفقر كالغنى لا علاقة له بالحقيقة."),
    Fallacy("Loaded words", "الكلمات المحمّلة", "intrusion",
            ("regime", "terrorists", "bribes", "snivelling"),
            "هل الوصف يحمل حكمًا مسبقًا بدل الوقائع المحايدة؟",
            "أعد الصياغة بألفاظ محايدة وقارن."),
    Fallacy("Misericordiam, argumentum ad", "الاحتجاج بالشفقة", "intrusion",
            ("think what will happen to", "poor", "imagine his wife"),
            "هل الشفقة تُستخدم لتقرير مسألة واقع؟",
            "الشفقة توجّه الفعل لا الحكم على الحقيقة."),
    Fallacy("Nauseam, argumentum ad", "الاحتجاج بالتكرار", "omission",
            ("as I have said", "again and again"),
            "هل التكرار هو الدليل الوحيد؟",
            "التكرار لا يضيف دليلًا: اطلب جديدًا."),
    Fallacy("Non-anticipation", "عدم التوقع", "presumption",
            ("why didn't they", "if it were any good"),
            "هل يُرفَض الجديد لأنه لم يُكتشف من قبل؟",
            "التقدم يعني أن الجديد ممكن دائمًا."),
    Fallacy("Novitam, argumentum ad", "الاحتجاج بالجدة", "presumption",
            ("new", "modern", "up-to-date"),
            "هل الجدة وحدها هي الدليل؟",
            "الجديد كالقديم: يُوزن بمزاياه."),
    Fallacy("Numeram, argumentum ad", "الاحتجاج بالعدد", "intrusion",
            ("millions", "everybody", "fifty million"),
            "هل كثرة المؤيدين تُستخدم دليلًا على الصواب؟",
            "الأعداد لا تصوّت على الحقيقة."),
    Fallacy("One-sided assessment", "التقييم من جانب واحد", "omission",
            ("think of the costs", "think of the benefits"),
            "هل عُرض جانب واحد فقط من الموازنة؟",
            "اطلب الجانب الآخر: القرار موازنة."),
    Fallacy("Petitio principii", "المصادرة على المطلوب", "presumption",
            ("because", "justice requires", "it is right that"),
            "هل المقدمة هي النتيجة بصياغة أخرى؟",
            "احذف المقدمة المشتبهة: هل بقي دليل؟"),
    Fallacy("Poisoning the well", "تسميم البئر", "intrusion",
            ("only an idiot", "everyone except"),
            "هل يُشوَّه كل من قد يعترض قبل أن يتكلم؟",
            "الإهانة المسبقة ليست حجة: اطلب مناقشة الدعوى."),
    Fallacy("Populum, argumentum ad", "الاحتجاج بالجماهير", "intrusion",
            ("the people", "the little man", "strangers"),
            "هل يُستند إلى تحيّز الجمهور بدل الدليل؟",
            "التحيز الشائع قد يكون خاطئًا شائعًا."),
    Fallacy("Positive conclusion from negative premise", "نتيجة موجبة من مقدمة سالبة", "formal",
            ("not", "no", "therefore some are"),
            "هل النتيجة موجبة بينما إحدى المقدمتين سالبة؟",
            "مع مقدمة سالبة لا تكون النتيجة إلا سالبة."),
    Fallacy("Post hoc ergo propter hoc", "بعد هذا إذن بسببه", "presumption",
            ("after", "since then", "followed by"),
            "هل التعاقب الزمني وحده هو دليل السببية؟",
            "اطلب الانتظام والملاصقة وآلية، لا مجرد تعاقب."),
    Fallacy("Quaternio terminorum", "أربعة حدود", "formal",
            ("is the father of", "is to the right of", "is in awe of"),
            "هل الحد الأوسط مكرر حرفيًا في المقدمتين؟",
            "بدون حد أوسط واحد مشترك لا استدلال."),
    Fallacy("The red herring", "السمكة الحمراء", "intrusion",
            ("but what about", "surely", "isn't it true that"),
            "هل انتقل النقاش إلى موضوع آخر جذاب؟",
            "أعد النقاش إلى الأثر الأصلي."),
    Fallacy("Refuting the example", "دحض المثال", "omission",
            ("such as", "for example", "your example is wrong"),
            "هل دحض مثال واحد يُقدَّم كدحض للأطروحة؟",
            "المثال يوضح لا يثبت: دحضه لا يدحض الأطروحة."),
    Fallacy("Reification", "التشييء", "linguistic",
            ("the essence of", "redness", "freedom itself"),
            "هل يُعامل وصف أو تجريد كشيء موجود؟",
            "الكلمات وسوم لا أشياء: اطلب الشيء المشار إليه."),
    Fallacy("The runaway train", "القطار الجامح", "intrusion",
            ("why stop there", "if we allow this"),
            "هل الحجة الداعمة لخطوة محدودة تدعم أيضًا المزيد منها بلا حد؟",
            "اطلب سببًا للتوقف عند الحد المقترح."),
    Fallacy("Secundum quid", "التعميم المتسرع", "presumption",
            ("I met three", "once", "I saw"),
            "هل التعميم مبني على عينة قليلة غير ممثلة؟",
            "اسأل عن حجم العينة وتمثيلها."),
    Fallacy("Shifting ground", "تبديل الأرض", "omission",
            ("what I really meant", "I have always thought"),
            "هل تغيّر الموقف نفسه مع ادعاء الاستمرارية؟",
            "ثبّت الموقف الأصلي وقارن."),
    Fallacy("Shifting the burden of proof", "نقل عبء الإثبات", "omission",
            ("prove me wrong", "give me one reason why not"),
            "هل يُطلب من المعترض دحض ادعاء بلا دليل؟",
            "من يغيّر الوضع القائم عليه الإثبات."),
    Fallacy("The slippery slope", "المنحدر الزلق", "intrusion",
            ("will lead to", "before we know it", "next it will be"),
            "هل يُفترض أن الخطوة الأولى تؤدي حتمًا إلى الكارثة؟",
            "كل خطوة اختيار: اطلب دليل الحتمية."),
    Fallacy("Special pleading", "التماس خاص", "omission",
            ("but in our case", "it's different for us", "never been properly tried"),
            "هل يُطبَّق معيار مزدوج بلا مبرر؟",
            "نظرية بنظرية أو ممارسة بممارسة."),
    Fallacy("The straw man", "رجل القش", "omission",
            ("so you think", "any society with", "what you're saying is"),
            "هل المُهاجَم هو موقف الخصم فعلًا أم نسخة مبالغ فيها؟",
            "أعد صياغة موقف الخصم كما قاله هو."),
    Fallacy("Temperantiam, argumentum ad", "الاحتجاج بالوسط", "intrusion",
            ("middle course", "meet in the middle", "compromise"),
            "هل يُفترض أن الوسط صحيح لمجرد أنه وسط؟",
            "الوسط بين صواب وخطأ قد يكون خطأً: 2+2 لا تساوي 5."),
    Fallacy("Thatcher's blame", "لوم تاتشر", "presumption",
            ("whatever happens", "either way", "heads you lose"),
            "هل يُلام الشخص مهما كانت النتيجة؟",
            "حكم مسبق على كل النتائج ليس حكمًا على أي منها."),
    Fallacy("Trivial objections", "الاعتراضات التافهة", "omission",
            ("but what about", "think of the maps", "the paperwork"),
            "هل الاعتراض يمس الأطروحة المركزية أم تفصيلًا هامشيًا؟",
            "الاعتراض التافه قد يكون صحيحًا لكنه غير كافٍ."),
    Fallacy("Tu quoque", "أنت أيضًا", "intrusion",
            ("but you", "you did it too", "last year you"),
            "هل يُردّ على الاتهام باتهام المُتَّهِم؟",
            "سجل القائل لا يغيّر حقيقة الدعوى."),
    Fallacy("Unaccepted enthymemes", "الحماسات غير المسلَّم بها", "omission",
            ("must be", "you have to be", "one simply cannot"),
            "هل الحجة تعتمد مقدمة مضمرة لم يسلّم بها الطرف الآخر؟",
            "أظهر المقدمة المضمرة واسأل: هل نسلّم بها؟"),
    Fallacy("The undistributed middle", "الحد الأوسط غير الموزع", "formal",
            ("all", "are", "so"),
            "هل الحد الأوسط يغطي كل فئته ولو مرة واحدة؟",
            "بلا توزيع للحد الأوسط لا رابط بين الطرفين."),
    Fallacy("Unobtainable perfection", "الكمال غير الممكن", "omission",
            ("never be completely safe", "cannot guarantee", "not perfect"),
            "هل يُرفَض خيار لنقصه مع أن البدائل كلها ناقصة؟",
            "السؤال هو الأفضل نسبيًا لا الكامل."),
    Fallacy("Verecundiam, argumentum ad", "الاحتجاج بالسلطة الزائفة", "intrusion",
            ("leading scientists", "experts say", "celebrity"),
            "هل السلطة المستشهد بها خبيرة في هذا المجال تحديدًا؟",
            "الخبرة في مجال لا تنتقل إلى غيره؛ والسّلطة المجهولة ليست سلطة."),
    Fallacy("Wishful thinking", "التفكير الرغبوي", "intrusion",
            ("of course it will", "it can't be", "I hope"),
            "هل يُقبَل الادعاء لأنه مرغوب فيه؟",
            "الرغبة لا تغيّر الواقع: ما الدليل؟"),
]

assert len(FALLACIES) == 79, len(FALLACIES)


# ------------------------------------------------- conditional logic ---

def check_conditional(if_part: str, then_part: str, observed: str) -> dict:
    """Check an 'if P then Q' argument given what was observed.

    observed: "P" (antecedent affirmed), "not P", "Q" (consequent
    affirmed), or "not Q". Returns the form used and whether it is valid.
    Valid: modus ponens (affirm P -> Q) and modus tollens (deny Q -> not P).
    Fallacies: affirming the consequent (Q -> P), denying the
    antecedent (not P -> not Q).
    """
    verdicts = {
        "P": ("modus ponens", True, f"affirming {if_part} gives {then_part}"),
        "not Q": ("modus tollens", True, f"denying {then_part} gives not {if_part}"),
        "Q": ("affirming the consequent", False,
              f"{then_part} may have other causes than {if_part}"),
        "not P": ("denying the antecedent", False,
                  f"other causes than {if_part} may still give {then_part}"),
    }
    form, valid, note = verdicts[observed]
    return {"form": form, "valid": valid, "note": note}


# ------------------------------------------------------- syllogisms ---

@dataclass
class Statement:
    """One categorical statement. kind: A (all S are P), E (no S are P),
    I (some S are P), O (some S are not P)."""
    kind: str  # A, E, I, O
    subject: str
    predicate: str

    def distributed_subject(self) -> bool:
        return self.kind in ("A", "E")

    def distributed_predicate(self) -> bool:
        return self.kind in ("E", "O")

    def is_negative(self) -> bool:
        return self.kind in ("E", "O")

    def is_universal(self) -> bool:
        return self.kind in ("A", "E")

    def is_particular(self) -> bool:
        return self.kind in ("I", "O")


def check_syllogism(p1: Statement, p2: Statement, conclusion: Statement) -> list:
    """Return a list of fallacy names detected in a three-line argument."""
    found = []
    if p1.is_negative() and p2.is_negative():
        found.append("Exclusive premises")
    if p1.is_negative() or p2.is_negative():
        if not conclusion.is_negative():
            found.append("Positive conclusion from negative premise")
    if p1.is_universal() and p2.is_universal() and conclusion.is_particular():
        found.append("The existential fallacy")
    # undistributed middle: the shared term must be distributed at least once
    terms = {}
    for st in (p1, p2):
        terms.setdefault(st.subject, []).append(st.distributed_subject())
        terms.setdefault(st.predicate, []).append(st.distributed_predicate())
    middle = [t for t in terms
              if t not in (conclusion.subject, conclusion.predicate)]
    if middle and not any(any(v) for v in (terms[t] for t in middle)):
        found.append("The undistributed middle")
    # illicit process: a term distributed in the conclusion must be
    # distributed in a premise
    for term, dist_in_conc in ((conclusion.subject, conclusion.distributed_subject()),
                               (conclusion.predicate, conclusion.distributed_predicate())):
        if dist_in_conc and term in terms and not any(terms[term]):
            found.append("Illicit process")
    return found


def check_conversion(stmt: Statement) -> dict:
    """Only I (some are) and E (none are) convert validly."""
    valid = stmt.kind in ("I", "E")
    return {"statement": f"{stmt.kind}: {stmt.subject} / {stmt.predicate}",
            "conversion_valid": valid,
            "fallacy": None if valid else "False conversion"}


# ------------------------------------------------- argument structure ---

@dataclass
class Argument:
    claim: str
    premises: list = field(default_factory=list)
    hidden_premise: str = ""
    quantifier: str = ""  # "all", "some", or "" (concealed)


def check_argument_structure(arg: Argument) -> list:
    """Checklist checks on a whole argument; returns findings."""
    findings = []
    if arg.claim.strip().lower() in [p.strip().lower() for p in arg.premises]:
        findings.append("Petitio principii: a premise restates the conclusion")
    if arg.hidden_premise:
        findings.append(
            f"Unaccepted enthymeme: hidden premise '{arg.hidden_premise}' "
            "must be agreed before the argument works")
    if not arg.quantifier:
        findings.append("Concealed quantification: no quantifier (all/some) stated")
    if not arg.premises:
        findings.append("Shifting the burden of proof: claim offered with no support")
    return findings


def detect_fallacy(text: str) -> list:
    """Signal-word scan: returns candidate fallacies whose signals appear."""
    low = text.lower()
    hits = []
    for f in FALLACIES:
        if any(sig in low for sig in f.signals):
            hits.append(f.name_en)
    return hits


# ---------------------------------------------------------------- demo ---

def main() -> None:
    print(f"fallacy catalogue: {len(FALLACIES)} entries")
    from collections import Counter
    print("by category:", dict(Counter(f.category for f in FALLACIES)))

    # 1. conditionals
    r = check_conditional("I drop the egg", "it breaks", "P")
    print("modus ponens:", r)
    assert r["valid"] is True
    r = check_conditional("I drop the egg", "it breaks", "Q")
    print("broken egg seen:", r)
    assert r["valid"] is False and r["form"] == "affirming the consequent"
    r = check_conditional("I eat too much", "I am ill", "not P")
    assert r["valid"] is False and r["form"] == "denying the antecedent"
    r = check_conditional("he is slow", "he loses", "not Q")
    assert r["valid"] is True and r["form"] == "modus tollens"

    # 2. syllogisms
    # undistributed middle: all horses are four-legged; all dogs are
    # four-legged; so all horses are dogs.
    bad = check_syllogism(Statement("A", "horses", "four-legged"),
                          Statement("A", "dogs", "four-legged"),
                          Statement("A", "horses", "dogs"))
    print("horses/dogs:", bad)
    assert "The undistributed middle" in bad
    # exclusive premises
    bad = check_syllogism(Statement("E", "handymen", "bakers"),
                          Statement("E", "bakers", "fishermen"),
                          Statement("E", "handymen", "fishermen"))
    assert "Exclusive premises" in bad
    # positive conclusion from a negative premise
    bad = check_syllogism(Statement("O", "cats", "stupid"),
                          Statement("A", "cats", "animals"),
                          Statement("I", "animals", "stupid"))
    assert "Positive conclusion from negative premise" in bad
    # existential fallacy: all -> some
    bad = check_syllogism(Statement("A", "UFOs", "spaceships"),
                          Statement("A", "spaceships", "extraterrestrial"),
                          Statement("I", "UFOs", "extraterrestrial"))
    assert "The existential fallacy" in bad
    # illicit process: all tax-collectors are civil servants; all
    # tax-collectors are bullies; so all civil servants are bullies.
    bad = check_syllogism(Statement("A", "tax-collectors", "civil servants"),
                          Statement("A", "tax-collectors", "bullies"),
                          Statement("A", "civil servants", "bullies"))
    assert "Illicit process" in bad
    # valid syllogism: no fallacy
    good = check_syllogism(Statement("A", "men", "mortal"),
                           Statement("A", "Socrates", "men"),
                           Statement("A", "Socrates", "mortal"))
    print("Socrates:", good)
    assert good == []

    # 3. conversion
    assert check_conversion(Statement("A", "cats", "animals"))["conversion_valid"] is False
    assert check_conversion(Statement("I", "cats", "animals"))["conversion_valid"] is True
    assert check_conversion(Statement("E", "cats", "dogs"))["conversion_valid"] is True
    assert check_conversion(Statement("O", "cats", "mortal"))["conversion_valid"] is False
    print("conversion rules: only I and E convert")

    # 4. argument structure — the checker catches a premise that restates
    # the conclusion verbatim; a reworded petitio (e.g. "justice requires
    # higher wages because it is right that people earn more") is the same
    # fallacy in disguise and needs the reader's judgement, not the checker.
    a = Argument(claim="Justice requires higher wages",
                 premises=["Justice requires higher wages"])
    print("petitio check:", check_argument_structure(a))
    assert any("Petitio" in f for f in check_argument_structure(a))
    b = Argument(claim="Bill must be stupid", premises=[],
                 hidden_premise="Bill failed his driving test")
    assert any("enthymeme" in f for f in check_argument_structure(b))
    c = Argument(claim="Teenagers are troublesome", premises=["I saw one"])
    assert any("Concealed quantification" in f for f in check_argument_structure(c))

    # 5. signal scan
    hits = detect_fallacy("Fifty million Frenchmen can't be wrong, everyone knows it")
    print("signal scan:", hits)
    assert "Numeram, argumentum ad" in hits
    assert "Every schoolboy knows" in hits
    hits = detect_fallacy("If you're so right, why aren't you rich?")
    assert "Crumenam, argumentum ad" in hits

    print("checks passed")


if __name__ == "__main__":
    main()
