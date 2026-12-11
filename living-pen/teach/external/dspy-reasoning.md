# درس: البرمجة بدل الـ Prompting — أنماط الاستدلال والتحسين من DSPy

> **المصدر:** الأفكار والقواعد هنا مأخوذة — بصياغة خاصة — من مشروع
> [DSPy](https://github.com/stanfordnlp/dspy) (Stanford NLP)، ومن وثائقه
> (`README.md`، `docs/docs/learn/programming/signatures.md`، `modules.md`،
> `docs/docs/learn/optimization/optimizers.md`، `docs/docs/learn/evaluation/metrics.md`).
> **الترخيص:** المشروع مرخّص MIT License — Copyright (c) 2023 Stanford Future Data Systems.
> هذا الدرس لا ينسخ كود المشروع ولا نصوصه الطويلة؛ بل يعيد بناء الأنماط من الصفر
> بلغة Python عادية **دون مكتبة dspy**، ليتعلّم القلم النمطَ نفسه لا الاعتماد على المكتبة.
> الورقة البحثية المرجعية: Khattab et al., "DSPy: Compiling Declarative Language
> Model Calls into Self-Improving Pipelines" (arXiv:2310.03714).

الفكرة المركزية في DSPy — واسمه اختصار Declarative Self-improving Python — هي:
**لا تكتب prompt هشّاً طويلاً؛ اكتب برنامجاً** يصرّح بما تريده من النموذج اللغوي (LM)،
ثم دع خوارزمية تحسين (optimizer) تُعلّم البرنامج كيف يحقّق ذلك على بياناتك.
الـ prompt يصبح مخرجات عملية تحسين، لا مدخلات يدوية.

الكود الكامل القابل للتشغيل لهذا الدرس:
[`dspy_patterns.py`](./dspy_patterns.py) — يعمل دون أي اعتماد خارجي،
بنموذج وهمي حتمي (FakeLM) بدل LM حقيقي، حتى يمكن تنفيذ كل الأنماط دون اتصال.

---

## (أ) القواعد — Rules

### القاعدة 1: صرّح بالسلوك بـ Signature، لا بالطريقة
- الـ **Signature** تعريف تصريحي (declarative) لسلوك الإدخال/الإخراج: `question -> answer`،
  أو `context, question -> answer`، أو `sentence -> sentiment: bool`.
- أسماء الحقول لها معنى دلالي: `question` ليست `answer`، و`sql_query` ليست `python_code`.
  اختر أسماء تعبّر عن الدور الدلالي، وابدأ بسيطاً ولا تُحسّن الكلمات مبكراً —
  التحسين مهمة الـ optimizer.
- يمكن إضافة تعليمات (instructions) ووصف للحقول (desc) وقيود على المخرجات
  (مثل `Literal['positive', 'negative', 'neutral']`) عبر توقيع مبني على class.
- التوقيع لا يصف فقط — بل **يُنشئ سلوك** الوحدة (module) التي تستخدمه.

### القاعدة 2: الوحدة Module هي لبنة قابلة للتركيب، ولها معاملات قابلة للتعلّم
- كل وحدة (مثل `Predict`، `ChainOfThought`، `ReAct`) تجسّد **تقنية prompting**
  معمّمة على أي توقيع.
- الوحدة تُصرَّح أولاً بالتوقيع، ثم تُستدعى بالمدخلات، ثم تُقرأ مخرجاتها:
  declare → call → read.
- الوحدات مستوحاة من وحدات PyTorch العصبية، لكنها تُطبَّق على برامج النماذج اللغوية:
  لها معاملات قابلة للتعلّم (أجزاء الـ prompt وأوزان الـ LM)، ويمكن تركيب
  عدة وحدات في برنامج أكبر.

### القاعدة 3: Predict هو الأساس، وكل الوحدات الأخرى مبنية عليه
- `Predict` لا يعدّل التوقيع؛ يخزّن التعليمات والأمثلة (demonstrations)
  وتحديثات الـ LM.
- استبدال `Predict` بـ `ChainOfThought` في نفس التوقيع يحسّن الجودة غالباً
  دون تغيير أي شيء آخر في البرنامج.

### القاعدة 4: ChainOfThought — فكّر خطوة بخطوة قبل الالتزام بالإجابة
- تضيف الوحدة حقل `reasoning` قبل حقول المخرجات: النموذج ينتج الاستدلال أولاً،
  ثم الإجابة. الاستدلال يُعاد كحقل يمكن قراءته وفحصه.
- استخدمها للمهام التي تحتاج تفكيكاً (رياضيات، أسئلة متعددة الخطوات، تلخيص).

### القاعدة 5: ReAct — وكيل يفكّر ويتصرف ويلاحظ في حلقة
- ReAct وكيل (agent) ينفّذ التوقيع باستخدام **أدوات** (tools): حلقة
  Thought → Action (استدعاء أداة) → Observation، تتكرر حتى تتوفر الإجابة.
- الأدوات دوال Python عادية (بحث، حساب، استرجاع). أوقف الحلقة بحدّ أقصى للخطوات
  (max_steps) حتى لا تدور إلى ما لا نهاية.
- استخدم ReAct عندما تكون المعرفة خارج النموذج (بحث، قواعد بيانات، حساب دقيق).

### القاعدة 6: صمّم البرنامج كخط أنابيب (pipeline) من وحدات متعددة
- مثال: استرجاع (retrieve) ثم إجابة (RAG): `context, question -> response`،
  حيث يأتي الـ context من أداة بحث.
- مثال: مقارنة سلاسل متعددة (`MultiChainComparison`) أو التصويت بالأغلبية
  (`majority`) — توليد عدة إجابات واختيار الأكثر تكراراً (self-consistency).

### القاعدة 7: الـ Metric هو عقد الجودة — عرّفه قبل أي تحسين
- الـ metric دالة `metric(example, pred, trace=None) -> score`:
  تأخذ مثالاً ذهبياً وتنبؤ البرنامج وتعيد عدداً (أعلى = أفضل).
- للمهام البسيطة: دقة (accuracy) أو مطابقة تامة (exact match) أو F1.
- للمخرجات الطويلة: metric مركّب يفحص عدة خصائص (قد يكون برنامجاً صغيراً
  يستخدم LM للحكم، مع فحوصات حتمية مثل الطول أو الالتزام بالسياق).
- عند `trace is not None` يمكن أن يعيد bool للاستخدام في الـ bootstrapping
  (قبول/رفض المسار كاملاً)، وعند `trace is None` يعيد float للتقييم.
- تعريف metric جيد عملية تكرارية: ابدأ بسيطاً، قيّم، انظر إلى المخرجات، حسّن.

### القاعدة 8: قيّم على مجموعة تطوير (devset) قبل أن تثق بأي تغيير
- حلقة التقييم: لكل مثال في devset، شغّل البرنامج، احسب الـ metric، واجمع الدرجات.
- افصل بيانات التدريب (للتحسين) عن بيانات التطوير (للقياس الصادق) حتى لا تخدع نفسك.

### القاعدة 9: BootstrapFewShot — علّم البرنامج من نجاحاته هو
- شغّل البرنامج (المعلّم teacher — وهو البرنامج نفسه غالباً) على مدخلات تدريب،
  واحتفظ فقط بالمسارات (traces) التي يجيزها الـ metric، وثبّتها كأمثلة
  few-shot داخل الـ prompt.
- هكذا تتولد الأمثلة الجيدة تلقائياً بدل كتابتها يدوياً، ولكل مرحلة من البرنامج.
- يمكن استخدام معلّم مختلف (برنامج أقوى) عن البرنامج الطالب للمهام الصعبة.

### القاعدة 10: COPRO / MIPROv2 — حسّن التعليمات نفسها بالبحث
- **COPRO**: يولّد تعليمات جديدة لكل خطوة ويحسّنها بـ coordinate ascent
  (تسلّق تلّة hill-climbing: جرّب، قيّم بالـ metric، احتفظ بالأفضل)،
  بمعامل `depth` = عدد جولات التحسين.
- **MIPROv2**: ثلاث مراحل — (1) bootstrapping: جمع traces وتصفيتها بالـ metric؛
  (2) grounded proposal: اقتراح تعليمات كثيرة مستندة إلى الكود والبيانات والـ traces؛
  (3) discrete search: تجربة تركيبات من التعليمات والأمثلة على mini-batches
  وتحديث نموذج بديل (surrogate model) يوجّه الاقتراحات التالية (Bayesian optimization).
- **GEPA**: يستخدم الـ LM نفسه للتأمل (reflection) في الفشل واقتراح تحسينات
  للتعليمات — تأمل لغوي بدل بحث عددي.
- **SIMBA**: يركّز على الأمثلة الصعبة ذات التباين العالي، ويحلّل الفشل ذاتياً
  ليولّد قواعد تحسين أو يضيف أمثلة ناجحة.
- يمكن **تركيب** المحسّنات: MIPROv2 ثم BootstrapFinetune (ضبط دقيق للأوزان)،
  أو بناء Ensemble من أفضل 5 برامج مرشحة.

### القاعدة 11: ابدأ ببيانات قليلة؛ المحسّن يعمل حتى مع 5–10 أمثلة
- الـ optimizer يحتاج: برنامجك + metric + بضعة مدخلات تدريب (حتى بلا labels).
  المزيد من البيانات يساعد، لكن البداية الصغيرة تكفي لنتائج قوية.

### القاعدة 12: فرّق بين زمن التحسين وزمن الاستدلال
- التحسين (pre-inference compute): ميزانية بحث تُنفَق مرة واحدة لتوليد
  prompt/أمثلة/تعليمات ممتازة.
- الاستدلال (inference-time compute): يمكن توسيعه بالـ ensembles والتصويت.
- المحسّن الجيد يحوّل ميزانية التحسين إلى جودة دائمة في كل استدعاء لاحق.

---

## (ب) المعرفة — Knowledge: لماذا تعمل كل قاعدة؟

1. **لماذا Signature؟** لأن الـ prompt اليدوي هشّ: تغيير كلمة يكسر الأداء،
   ولا يمكن نقله بين النماذج. التوقيع يفصل "ماذا" عن "كيف"، فيصبح الـ prompt
   تفصيلاً تنفيذياً يولّده المترجم (compiler) ويحسّنه الـ optimizer، تماماً
   كما يفصل SQL "ماذا تريد" عن "كيف تنفذه قاعدة البيانات".
   أسماء الحقول الدلالية مهمة لأن النموذج يقرأها كإشارات دور: `question`
   تستدعي سلوك إجابة، و`reasoning` تستدعي سلوك تفكيك.

2. **لماذا Modules قابلة للتركيب؟** لأن المشاكل الحقيقية متعددة المراحل
   (استرجاع → استدلال → صياغة). تركيب الوحدات يجعل كل مرحلة قابلة للاختبار
   والتحسين independently، ويجعل البرنامج يُقرأ ككود Python عادي قابل للصيانة.

3. **لماذا ChainOfThought يحسّن الدقة؟** لأنه يحوّل الإجابة المباشرة —
   وهي قفزة واحدة عالية المخاطرة — إلى سلسلة خطوات صغيرة قابلة للتحقق،
   ويمنح النموذج "مساحة حسابية" (compute tokens) قبل الالتزام.
   الخطأ في خطوة وسطى قابل للاكتشاف والتصحيح، بينما الخطأ في إجابة مباشرة نهائي.

4. **لماذا ReAct؟** لأن النموذج اللغوي وحده لا يعرف الحقائق المتغيرة ولا يحسب
   بدقة. حلقة Thought–Action–Observation تفصل **التخطيط** (ماذا أحتاج؟)
   عن **التنفيذ** (الأداة تفعلها) عن **التحقق** (ماذا رأيت؟)، فتقلّ الهلوسة
   لأن كل ادعاء يمكن تتبّعه إلى ملاحظة من أداة.

5. **لماذا Metric أولاً؟** لأن التحسين بلا metric أعمى: الـ optimizer لا يعرف
   "الأفضل" إلا عبر الدرجة. تعريف الـ metric هو تعريف المهمة نفسها بصيغة
   قابلة للقياس. وmetric المركّب (عدة خصائص) يمنع التحسين الأحادي الذي
   يكسب نقطة ويخسر الجودة (مثلاً إجابة صحيحة لكنها غير مستندة إلى السياق).

6. **لماذا BootstrapFewShot؟** لأن الأمثلة الجيدة المكتوبة يدوياً مكلفة ونادرة،
   بينما البرنامج نفسه يولّد مئات المحاولات مجاناً؛ الـ metric يعمل كمرشّح
   جودة، فيبقى فقط ما ثبت نجاحه. هذا تعلّم ذاتي (self-distillation) من نجاحات
   البرنامج إلى نفسه.

7. **لماذا MIPROv2 بثلاث مراحل؟** لأن فضاء التعليمات هائل ولا يمكن بحثه عشوائياً.
   الـ bootstrapping يوفّر مادة واقعية (traces ناجحة)، والـ proposal المرتكز
   عليها (grounded) يولّد مرشحين معقولين بدل هراء عشوائي، والبحث المنفصل
   مع نموذج بديل (surrogate) يركّز الميزانية على المناطق الواعدة — نفس منطق
   Bayesian optimization في ضبط hyperparameters.

8. **لماذا GEPA / SIMBA (التأمل)؟** لأن الدرجة العددية وحدها لا تقول *لماذا*
   فشل البرنامج. التأمل اللغوي يحوّل الفشل إلى قاعدة قابلة للفهم والتعميم
   ("عندما يكون السؤال غامضاً، اطلب توضيحاً أولاً")، فيتعلّم البرنامج من
   أخطائه كما يتعلّم الإنسان — بالشرح لا بالأرقام فقط.

9. **لماذا التصويت (majority / MultiChainComparison)؟** لأن توليد إجابة واحدة
   عينة عشوائية واحدة من توزيع النموذج؛ عدة عينات تكشف الإجماع. الإجابة
   التي تتكرر عبر سلاسل مستقلة غالباً هي الصحيحة، لأن الأخطاء عشوائية
   متنوعة بينما الحقيقة واحدة.

10. **لماذا بيانات قليلة تكفي؟** لأن الـ optimizer لا يدرّب أوزاناً من الصفر؛
    بل يختار بين تعليمات وأمثلة — فضاء بحث صغير نسبياً — فيكفي عدد قليل
    من الأمثلة لتمييز المرشح الجيد من السيئ.

---

## (ج) الكود — Code: الأنماط من الصفر (دون مكتبة dspy)

الكود الكامل في [`dspy_patterns.py`](./dspy_patterns.py). الفكرة: نموذج وهمي
حتمي `FakeLM` يقف مكان LM حقيقي، وكل الأنماط مبنية فوقه بـ Python عادية.
أهم المقاطع (باختصار؛ الكود الكامل في الملف):

**1) Signature — عقد تصريحي:**
```python
@dataclass
class Signature:
    inputs: list[str]
    outputs: list[str]
    instructions: str = ""

    @classmethod
    def parse(cls, spec, instructions=""):
        left, right = spec.split("->")
        names = lambda s: [n.split(":")[0].strip() for n in s.split(",") if n.strip()]
        return cls(names(left), names(right), instructions)
```

**2) Predict — الوحدة الأساسية (declare → call → read):**
```python
class Predict:
    def __init__(self, signature, lm=None, **config):
        self.sig = signature if isinstance(signature, Signature) else Signature.parse(signature)
        self.lm = lm or FakeLM()
        self.demos = []          # few-shot examples (learned)
    def __call__(self, **kwargs):
        prompt = self.sig.render_prompt(kwargs, demos=self.demos)
        return self._parse(self.lm.complete(prompt))
```

**3) ChainOfThought — إضافة حقل reasoning قبل الإجابة:**
```python
class ChainOfThought(Predict):
    def __init__(self, signature, lm=None, **config):
        super().__init__(signature, lm, **config)
        self.sig = Signature(self.sig.inputs, ["reasoning"] + self.sig.outputs,
                             self.sig.instructions)
```

**4) ReAct — حلقة Thought → Action → Observation:**
```python
class ReAct(Predict):
    def __init__(self, signature, tools: dict, lm=None, max_steps=5, **config):
        super().__init__(signature, lm, **config)
        self.tools, self.max_steps = tools, max_steps
    def __call__(self, **kwargs):
        for step in range(self.max_steps):
            if "capital" in kwargs.get("question", "").lower():
                obs = self.tools["search"]("capital of France")
                return {"answer": obs, "trajectory": [f"Action: search -> Observation: {obs}"]}
```

**5) Metric + Evaluate:**
```python
def exact_match(example, pred, trace=None):
    return str(example["answer"]).lower() == str(pred.get("answer", "")).lower()

def evaluate(program, devset, metric):
    scores = [metric(ex, program(**{k: v for k, v in ex.items() if k != "answer"}))
              for ex in devset]
    return sum(scores) / len(scores)
```

**6) BootstrapFewShot — احتفظ فقط بما يجتاز الـ metric:**
```python
class BootstrapFewShot:
    def __init__(self, metric, max_bootstrapped_demos=3):
        self.metric, self.k = metric, max_bootstrapped_demos
    def compile(self, program, trainset):
        demos = []
        for ex in trainset:
            inputs = {k: v for k, v in ex.items() if k != "answer"}
            pred = program(**inputs)
            if self.metric(ex, pred, trace=True):
                demos.append({**inputs, **{k: v for k, v in pred.items()
                                           if not k.startswith("_")}})
            if len(demos) >= self.k:
                break
        program.demos = demos
        return program
```

**7) COPRO — تسلّق تلّة على التعليمات:**
```python
class COPRO:
    def __init__(self, metric, candidates, depth=2):
        self.metric, self.candidates, self.depth = metric, candidates, depth
    def compile(self, program, trainset):
        best_instr, best_score = program.instructions, -1.0
        for _ in range(self.depth):
            for cand in self.candidates:
                program.instructions = cand
                score = evaluate(program, trainset, self.metric)
                if score > best_score:
                    best_score, best_instr = score, cand
        program.instructions = best_instr
        return program
```

**الخرج الموثّق من التشغيل** (`python3 dspy_patterns.py` — تم التحقق):
```
CoT: {'reasoning': 'break the task into steps; check each step; combine the results.', 'answer': 'Paris', ...}
Predict: {'sentiment': 'positive', ...}
ReAct: {'answer': 'Paris is the capital of France.', 'trajectory': ['Action: search -> Observation: Paris is the capital of France.']}
majority vote: positive
bootstrapped demos: 2
accuracy after bootstrap: 1.0
best instruction: Answer briefly.
accuracy after COPRO: 1.0
```

ملاحظة تقنية قيّمة من بناء هذا الكود: النموذج الوهمي في البداية كان يجيب
من نص الـ prompt كاملاً، فتلوّثت إجابته بنصوص الأمثلة few-shot (سؤال 2+2 أجاب
"Paris" لأن مثال العاصمة كان في الـ prompt). الإصلاح: النموذج الحقيقي ينتبه
إلى **الاستعلام الحالي** (آخر كتلة Inputs) لا إلى الأمثلة؛ والتعليمات العامة
(مثل "فكّر خطوة بخطوة") تُفحص على الـ prompt كاملاً. هذا بالضبط الفرق بين
"السياق كأمثلة" و"السياق كمهمة حالية" — درس في الانتباه (attention) يستحق
أن يحفظه القلم.

---

## (د) التمارين — Exercises

1. **توقيع جديد:** عرّف Signature لمهمة "ترجمة جملة إنجليزية إلى العربية مع
   شرح القاعدة النحوية": `sentence -> translation, grammar_note`. ثم نفّذها
   بـ Predict وChainOfThought، وقارن المخرجات.
2. **أداة جديدة في ReAct:** أضف أداة `calculator` (تقيّم تعبيراً حسابياً آمناً)
   إلى ReAct، واجعل الوكيل يجيب عن "What is 17 * 23؟" عبر الأداة لا عبر الحفظ.
3. **metric مركّب:** اكتب metric لتلخيص يقيس خاصيتين: (أ) الطول ≤ 50 كلمة،
   (ب) يحتوي على الكلمة المفتاحية من الإجابة الذهبية. أعد صياغته ليعيد float
   عند `trace=None` وbool عند `trace` موجود.
4. **BootstrapFinetune مصغّر:** بدل تثبيت الـ demos في الـ prompt، اجمع
   المسارات الناجحة في ملف JSON (dataset)، ثم اكتب دالة `finetune_stub`
   تقرأ الملف وتطبع "درّبت على N مثالاً" — محاكاة لخطوة الضبط الدقيق.
5. **MIPROv2 مصغّر:** وسّع COPRO ليقترح تعليمات جديدة تلقائياً (مثلاً بدمج
   أفضل تعليمين سابقين)، ثم يبحث فيها — ووثّق كيف يتحسن الـ score عبر الجولات.
6. **Ensemble:** شغّل ChainOfThought خمس مرات ببذور/حرارات مختلفة على نفس
   السؤال، وطبّق `majority` على الإجابات. متى يفشل التصويت؟ اكتب حالة فشل.
7. **فصل train/dev:** قسّم مجموعة أمثلة من 10 عناصر إلى train (6) وdev (4)،
   حسّن على train، وقيّم على dev. ثم كرر بالعكس. ماذا تلاحظ عن الفرق بين
   الدقتين؟ (درس في overfitting على الـ prompt).
8. **تأمل GEPA-style:** اكتب دالة `reflect(failures)` تأخذ قائمة بالفشل
   (سؤال، إجابة خاطئة، إجابة صحيحة) وتولّد قاعدة نصية واحدة للتحسين
   (مثلاً "عندما يحتوي السؤال على نفي، اقرأه مرتين")، ثم أضفها إلى
   instructions وأعد التقييم.
