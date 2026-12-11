# Master Advanced AI Prompt Engineering — Lesson

**Source book:** *Master Advanced AI Prompt Engineering (How to Become a
Prompt God)*, Mark Austin (nettrain / Prompt@Nettrain).
**Read from:** Scribd document 941097514, full text, lines 0–6623 of the
fetched text (see Honesty Note).
**What this lesson teaches:** how to write prompts that steer a language
model with precision — the C.R.E.A.T.E. framework, personas and scenarios,
chain-of-thought and few-shot structures, sampling controls (temperature,
top-p, max tokens), forced formats and guardrails, meta-prompting and
self-critique, cross-model work, and the ethics that keep all of it honest.
Every rule below is written in my own words from what the book actually
teaches; no passage of the book is copied.

**Companion code:** `master-advanced-ai-prompt-engineering/demo.py` — a
C.R.E.A.T.E. prompt builder with a completeness score, a meta-prompt
generator, a sampling-config recommender, and a self-critique scorer.
Run it with the teach venv; it exits 0.

**Figures:**
`master-advanced-ai-prompt-engineering/fig1.png` (C.R.E.A.T.E.
completeness: vague prompt vs. built prompt — 15 vs. 100),
`master-advanced-ai-prompt-engineering/fig2.png` (temperature: one dial,
three zones — facts / balanced / chaos).

---

## Part 1 — How a language model reads your prompt

### القاعدة 1
Treat the model as a next-token prediction engine, not as a mind reader.
It does not understand your request the way a person does; it continues
the text you give it with the most likely next words. Your whole job in a
prompt is to set up the text so that the most likely continuation is the
answer you actually want.

### القاعدة 2
Prompting is an iterative craft, not a one-shot spell. Expect to rewrite,
test, compare and keep several versions before one is good enough to use
repeatedly. A prompt that works once is a draft; a prompt that works on
varied inputs, again and again, is the finished product.

### القاعدة 3
Four forces decide what comes out: the model you chose, its training data,
its configuration settings, and your own word choice, structure and
context. When an output disappoints, change one force at a time, so you
know which change fixed it instead of guessing.

### القاعدة 4
Match the prompt to the model. A prompt tuned for one model may need
retuning for another, because each model was trained differently and reacts
differently to the same words. Re-test your prompts whenever you switch
models, and never assume a prompt is portable.

### القاعدة 5
A token limit is a cutoff, not a style instruction. A low limit does not
make the model write concisely — it makes it stop mid-thought. If you need
a short answer, say so in the prompt itself ("in one paragraph", "in three
sentences") as well as in the configuration.

### القاعدة 6
Output tokens cost time, energy and money, so keep the output as long as
the task needs and no longer. Set a token budget that fits the answer, and
remember that techniques which make the model reason out loud will spend
tokens on that reasoning too.

## Part 2 — Clarity, specificity, structure

### القاعدة 7
Clarity is the golden rule: a vague prompt gets a vague answer. The model
cannot read your mind, so say exactly what you want in plain, direct
language. "Write a 300-word blog intro about AI in healthcare" will always
beat "say something smart about robots and doctors."

### القاعدة 8
Be specific the way a control freak is specific: name the format, the
length, the audience, the tone and the purpose in the same prompt. "Write
a 500-word horror story about a sentient Roomba obsessed with cleaning
blood" gives the model something to aim at; "write a story" gives it
nothing.

### القاعدة 9
Use the SPEC lens on every important prompt — Style (what voice),
Purpose (what it must achieve), Examples (what to imitate), Constraints
(what limits apply). If any of the four is missing, the prompt is
under-specified and the output will drift.

### القاعدة 10
Structure prompts with reusable templates, the way IKEA instructions
structure assembly. Keep three templates ready: the Taskmaster ("Do
[ACTION] in [FORMAT] about [TOPIC] with [TONE]"), the Role-Play ("Act as
a [ROLE] who [TASK]"), and the Fixer-Upper ("Improve this text: [DRAFT].
Make it [FUNNIER / SHORTER / MORE DRAMATIC]").

### القاعدة 11
One prompt, one job. An overloaded prompt that asks for a novel, a theme
song and a slide deck at once will do all three badly. Split big jobs into
a chain of small prompts, each with its own clear task, and feed the output
of one into the next.

### القاعدة 12
Do prompt surgery on every weak prompt: find the vague verb, the missing
audience, the absent format, and replace each with something concrete.
"Help me with science" becomes "Explain quantum entanglement like I am a
golden retriever" — same topic, but now the model knows the level, the
style and the shape of the answer.

## Part 3 — The C.R.E.A.T.E. framework

### القاعدة 13
Build important prompts with C.R.E.A.T.E. — Context, Role, Examples,
Action, Tone, Experiment. It is the prompt's DNA: six slots, and a prompt
missing one of them is a prompt with a hole in it. Check all six before
you send anything that matters.

### القاعدة 14
Context sets the stage. Give the model the scene it is writing in — who
the reader is, where this happens, what has already happened — instead of
dropping it into a blank room. A pirate cursed to speak only in TikTok
captions writes a very different diary entry from a pirate with no context
at all.

### القاعدة 15
Role assigns a persona, and a persona is a set of guardrails with a
costume on. "Act as a NASA scientist explaining black holes to a toddler"
narrows the model's choices and flavours every sentence; a prompt with no
role leaves the model to default to bland corporate voice.

### القاعدة 16
Examples beat instructions: show, don't tell. Two or three examples of
the format, tone or structure you want teach the model the pattern faster
than any paragraph of description. If you want a joke in a certain style,
paste one joke in that style.

### القاعدة 17
Action must be a concrete verb with a concrete object. "Generate 10
bullet points", "write a haiku", "roast my LinkedIn profile" — each one
tells the model exactly what to produce. Avoid verbs like "do something"
or "help me", which name no deliverable.

### القاعدة 18
Tone is a dial, not a decoration, and Experiment is the loop that keeps
the prompt alive. Name the tone explicitly (sarcastic, empathetic,
unhinged, documentary narrator), then deliberately vary one thing — "try
this again, but 20% weirder" — and keep the version that works better.
A prompt without an experiment step never improves.

## Part 4 — Personas and scenarios

### القاعدة 19
Cast a persona from occupation plus a quirk: "a sleep-deprived detective
solving the case of the missing coffee", "a zen gardener secretly furious
about weeds". Occupation gives the model knowledge; the quirk gives it
voice. A persona made of occupation alone sounds like a textbook.

### القاعدة 20
Never overload a persona. One persona per prompt: "Be Einstein, Dolly
Parton and a sentient toaster at the same time" short-circuits the model,
and "be creative" under-specifies it into corporate buzzword soup. One
clear costume, worn well, beats three costumes at once.

### القاعدة 21
Build scenarios from three elements — Setting, Audience, Conflict.
"You are on a Mars colony where coffee is illegal" (setting), "explain
rocket science to aliens who think gravity is a myth" (audience),
"convince a sceptical investor that sentient pizza is the next big thing"
(conflict). Constraints plus creativity is where the best outputs live.

### القاعدة 22
Role-play has ethics: never make the model impersonate a real living
person, and never use a persona to push a harmful stereotype. If the
prompt would be "be Elon Musk", rewrite it as "be a sci-fi billionaire
weirdly obsessed with Mars" — a fictional archetype, not a real identity.
If the prompt feels like an episode of a dystopian TV show, rethink it.

## Part 5 — Advanced prompt structures

### القاعدة 23
Use chain-of-thought prompting whenever the answer needs reasoning:
make the model show its work. "Solve 3x + 5 = 20. Explain each step as
if I am a middle schooler" exposes the logic, so you can spot the error
before it becomes a confident wrong answer. Phrases that trigger it:
"think step by step", "show your work and justify each decision".

### القاعدة 24
Treat the first draft as a first date: awkward and overeager. Refine it
iteratively — give one piece of feedback at a time ("make it angrier",
"shorter", "rhyme 'lazy' with 'daisy'") and let each revision build on
the last. Save the drafts, so you can see how the prompt evolved from
"meh" to good, and reuse the winning version.

### القاعدة 25
Use few-shot (multi-shot) learning: give 2–3 examples of the exact
format, tone or structure you want, then ask for one more in the same
pattern. The model mimics patterns, so examples act as guardrails that
stop it wandering off into a different genre — a resume stays a resume
instead of becoming a space opera.

### القاعدة 26
Break big tasks into a step-by-step prompt chain. "Plan a vacation"
becomes three prompts: suggest three cities, pick one and outline four
days, then turn day two into a caption. Each step is small enough to
succeed, and the chain as a whole does what one giant prompt cannot.

## Part 6 — Controlling outputs with precision

### القاعدة 27
Temperature is the chaos dial. Low temperature (around 0.2) makes the
model a rule-following librarian — best for facts, code and summaries.
High temperature (around 0.8–0.9) makes it an espresso-fuelled poet —
best for brainstorming and creative writing. Set it by task, never by
habit, and never leave it at the default when the task has a clear need.

### القاعدة 28
Top-p is the focus filter: it narrows the model's choices to the most
likely words. Use around 0.9 for a balanced answer and around 0.5 when
you need strict, predictable output. Adjust temperature and top-p
together — they are two dials on the same soundboard, not independent
magic buttons.

### القاعدة 29
Force the format, don't hope for it. Say "list 3 flavours in JSON with
'name' and 'weirdness_score' keys", "summarise in 5 bullet points",
"format as [Character]: [Dialogue]". Add "Strictly adhere to this
format:" when the model keeps drifting into creative detours, and give
one example of the exact output shape.

### القاعدة 30
Build guardrails with negative prompts and tone constraints. "Do NOT
mention sand, water or sun" and "Do NOT use the words 'ghost', 'scary'
or 'chainsaw'" force the model to find a different route to the same
idea, which is often the more creative one. Add "keep it professional"
or "avoid sarcasm" when the tone must stay inside a boundary.

### القاعدة 31
When the output is wrong, diagnose it like a mechanic: ignored
constraints mean "add 'strictly adhere' and repeat the key constraint";
vague output means "add specificity with C.R.E.A.T.E."; runaway length
means "set max tokens or demand three sentences"; broken code means
"add 'explain your logic step by step' and 'test the code before
sharing'". Fix the cause, not the symptom.

## Part 7 — Meta-prompting and self-improvement

### القاعدة 32
Teach the model to critique itself in three steps: generate, then
critique ("is the rhyme scheme lazy? are the metaphors cliché?"), then
rewrite fixing exactly the flaws it named. Self-critique catches
mistakes you would miss, and the rewrite is measurably better than the
first draft because it has a concrete list of defects to fix.

### القاعدة 33
Build a prompt generator instead of writing every prompt by hand. Feed
it examples of good prompts, set rules ("every prompt must include a
role, a format and a constraint"), then test it on new tasks. One good
meta-prompt produces a hundred good prompts — a minion that hires more
minions.

### القاعدة 34
Meta-prompting has ethics too: never force the model to trash itself
("insist this essay was written by a moron"), never use self-grading
without disclosing it, and always ask whether the critique could
reinforce a harmful stereotype. Critique the work, never the author's
identity — "critique this essay's structure and clarity, ignoring who
wrote it" — and add "assume good faith" to keep critiques constructive.

## Part 8 — Cross-model work, ethics and practice

### القاعدة 35
No single model does everything: adapt the prompt to the model and chain
models together. ChatGPT takes role-play and humour, Claude takes
pros-and-cons debates and ethical nuance, open-source models need
explicit hand-holding and detailed comments. Chain them — one model's
output becomes the next model's prompt (text to image to code) — and
when a prompt works on one model but fails on another, shorten it,
soften the tone, or demand the format up front.

### القاعدة 36
Run every serious prompt through the S.H.I.E.L.D. ethics check before
you send it — Scrutinise ("could this harm someone?"), Human-centric
("does it prioritise human dignity?"), Inclusive ("am I defaulting to
stereotypes?"), Evaluate ("have I tested for bias?"), Legal ("does it
violate laws or terms of service?"), Document ("keep records of ethical
choices"). Then keep a prompt journal of your best prompts, weirdest
outputs and the model's occasional meltdowns: that journal is how a
prompt user becomes a prompt god.

---

## التمارين

### التمرين 1
جراحة برومبت: خذ البرومبت "Write something about exercise" وحوّله إلى
برومبت C.R.E.A.T.E. كامل (سياق + دور + مثالان + فعل + نبرة + تجربة).
قارن نتيجته قبل وبعد باستخدام دالة التقييم في `demo.py`.

### التمرين 2
ابنِ برومبتًا بإطار C.R.E.A.T.E. لكتابة منشور مدونة من 400 كلمة عن موضوع
تختاره، ثم احذف عنصرًا واحدًا في كل مرة (السياق، ثم الدور، ثم الأمثلة)
وسجّل كيف يتدهور المخرج. أي عنصر كان غيابه أضرّ؟

### التمرين 3
اخترع شخصية (مهنة + عيب/طبع غريب) واطلب منها شرح موضوع تقني ممل
(مثل الحوسبة السحابية). ثم جرّب شخصية مثقلة بثلاث هويات دفعة واحدة
وسجّل الفرق في تماسك المخرج.

### التمرين 4
أعد كتابة مسألة حسابية أو منطقية بصيغة سلسلة التفكير: اطلب من النموذج
أن يعرض كل خطوة ويبرر كل قرار، ثم تعمّد إدخال خطأ في خطوة وسيطة واطلب
منه أن يكتشفه بنفسه.

### التمرين 5
قدّم مثالين على "مراجعات رعب لمطعم" ثم اطلب ثالثًا بنفس النمط لمكان
مسكون آخر. جرّب بعدها بدون أمثلة إطلاقًا وقارن: هل حافظ النموذج على
الصيغة والنبرة؟

### التمرين 6
اطلب من النموذج قائمة من 3 نكهات آيس كريم بصيغة JSON بمفاتيح `name`
و`weirdness_score`، ثم اطلب نفس القائمة كنقاط بلا أي تنسيق مفروض.
أي المخرجين أسهل في الاستخدام برمجيًا؟ ولماذا؟

### التمرين 7
ورشة الحواجز: اطلب مراجعة Yelp لبيت مسكون، ثم أضف "لا تستخدم كلمات
ghost أو scary أو chainsaw" و"الحد الأقصى 50 كلمة". هل صار المخرج
أكثر إبداعًا أم أضعف؟ ولماذا؟

### التمرين 8
حلقة النقد الذاتي: اطلب قصيدة قصيرة، ثم اطلب من النموذج نقدها
بصراحة ("كن قاسيًا بصراحة")، ثم اطلب إعادة كتابتها بعد إصلاح العيوب
التي سمّاها. احتفظ بالمسودات الثلاث وقارنها سطرًا بسطر.

### التمرين 9
ابنِ مولّد ميتا-برومبتات: اكتب برومبتًا واحدًا يعلّم النموذج أن يولّد
برومبتات — بقاعدة "كل برومبت يجب أن يحتوي دورًا وصيغة وقيدًا" —
واختبره على ثلاث مهام مختلفة (قصة، كود، خطة تسويق).

### التمرين 10
تكييف عبر النماذج: خذ البرومبت "اشرح تغير المناخ" وكيّفه لثلاثة
نماذج مختلفة — واحد بأسلوب درامي، وآخر ببعد أخلاقي وحجج مؤيدة
ومعارضة، وثالث بأمثلة برمجية صريحة. سجّل أي تكييف غيّر المخرج أكثر.

---

## قواعد مقترحة للمخرج (pen_director.py)

القواعد التالية مأخوذة من هذا الدرس وتنفع تُضاف إلى سجل قواعد المخرج
(`direct` / `critique`)، لأنها تخص بنية البرومبت نفسه قبل أي صورة:

1. **نص القاعدة:** "كل برومبت صورة يجب أن يحتوي العناصر الستة
   C.R.E.A.T.E. صراحةً: سياق المشهد، دور/شخصية، مثال بصري مرجعي، فعل
   محدد، نبرة/أسلوب، وتجربة مقترحة."
   **صياغة فحص الـcritique:** "هل البرومبت يسمّي السياق والدور والفعل
   والنبرة صراحة؟ إن غاب أي عنصر، ارفض البرومبت وسمِّ العنصر الغائب."

2. **نص القاعدة:** "الفعل في البرومبت يجب أن يكون فعلًا ملموسًا مع
   مفعول محدد (ارسم، صِف، أظهر)، لا فعلًا غامضًا مثل 'اعمل شيئًا' أو
   'اجعله أجمل'."
   **صياغة فحص الـcritique:** "هل يحتوي البرومبت على فعل أمر ملموس
   ومفعول محدد؟ إن كان الفعل غامضًا، ارفضه واطلب فعلًا محددًا."

3. **نص القاعدة:** "القيود السلبية تُكتب صراحة بصيغة 'لا تفعل' (لا
   تظهر وجوهًا إضافية، لا نصوص عشوائية، لا ألوان نيون)، لأن غياب القيد
   يجعل النموذج يملأ الفراغ افتراضيًا."
   **صياغة فحص الـcritique:** "هل البرومبت يحتوي قيدًا سلبيًا واحدًا
   على الأقل بصيغة 'لا'؟ إن لم يوجد، أضف قيدًا سلبيًا مناسبًا للمشهد."

4. **نص القاعدة:** "اطلب صيغة مخرج مفروضة في البرومبت (أبعاد، نسبة
   عرض، عدد العناصر) ولا تترك الصيغة للتخمين."
   **صياغة فحص الـcritique:** "هل يحدد البرومبت أبعاد الصورة ونسبة
   العرض وعدد العناصر؟ إن غابت، ارفضه واطلب تحديدها."

5. **نص القاعدة:** "قبل قبول أي برومبت، مرّره على فحص S.H.I.E.L.D.:
   هل يمكن أن يضر بأحد؟ هل يعتمد صورة نمطية؟ هل ينتحل شخصًا حقيقيًا؟"
   **صياغة فحص الـcritique:** "هل يجتاز البرومبت فحص S.H.I.E.L.D.
   الستة؟ إن فشل في أي بند، ارفضه وسمِّ البند الفاشل."

## القدرة المدمجة

**الملف المقترح تعديله:** `engine/pen_director.py` (دالة `direct` +
دالة `critique` في سجل القواعد).

**نص القاعدة الجديدة بالظبط (تُضاف إلى سجل القواعد):**
"CREATE completeness: every image prompt produced by direct() must name
all six C.R.E.A.T.E. slots explicitly — Context (the scene and its
setting), Role (who the subject is), Examples (a visual reference or
prior frame to imitate), Action (one concrete verb with a concrete
object), Tone (the visual mood and style), and Experiment (one variation
to try next). A prompt missing any slot is incomplete and must be
rejected by critique() with the missing slot named."

**الاختبار الذي يثبتها:**
اسم دالة الاختبار: `test_direct_prompt_has_all_create_slots`
ما تتحقق منه: تستدعي `direct()` بطلب صورة عادي (مثلًا: مشهد ليلي
رومانسي للشخصيتين)، ثم تفحص نص البرومبت الناتج وتتأكد أنه يحتوي
العناصر الستة — سياق مذكور، ودور/شخصية مذكورة، ومثال أو مرجع بصري،
وفعل أمر ملموس، ونبرة/أسلوب مذكور، وتجربة/تنويع مقترح — وتفشل إن غاب
أي عنصر. واختبار ثانٍ `test_critique_rejects_prompt_missing_tone`
يتأكد أن `critique()` ترفض برومبتًا بلا نبرة وتسمّي العنصر الغائب
("Tone") في سبب الرفض.

---

## Honesty Note

- **ما قُرئ بالظبط:** كتاب *Master Advanced AI Prompt Engineering
  (How to Become a Prompt God)* لمارك أوستن، كاملًا، من نص Scribd
  المستند 941097514 عبر `browser.open` على رابط المستند مباشرة:
  السطور 0–6623 من النص المسترجع، وتشمل صفحة العنوان وفهرس المحتويات
  والفصول 1–15 كاملة (فهم نماذج اللغة؛ المبادئ الأساسية؛ تشريح
  البرومبت المثالي وإطار C.R.E.A.T.E.؛ البنى المتقدمة؛ لعب الأدوار؛
  التحكم بالمخرجات؛ الميتا-برومبتنج؛ العمل عبر النماذج؛ الأخلاق؛
  التطبيقات الصناعية؛ أتمتة سير العمل؛ دفع الحدود؛ الاتجاهات الناشئة؛
  بناء مهنة؛ الخاتمة) والملاحق A–E كاملة (مكتبة القوالب؛ المسرد؛
  الأدوات والموارد؛ دليل استكشاف الأخطاء؛ ورقة الغش).
- **ما لم يُقرأ:** لا شيء من متن الكتاب — كل السطور المسترجعة
  (0–6623) قُرئت. عدد صفحات الكتاب الورقية غير مؤكد من Scribd (النص
  المسترجع لا يذكر رقم صفحة إجماليًا)، لذلك التوثيق هنا بالسطور لا
  بالصفحات.
- **مصدر القراءة:** Scribd doc 941097514،
  https://www.scribd.com/document/941097514/ — نص مسترجع عبر
  `browser.open`، آخر زحف مسجل 2026-12-05 07:33 UTC. لم يظهر أي خطأ
  429 أثناء القراءة.
- **ملاحظة عن المحتوى:** النص المسترجع من Scribd كان نصًا مفككًا
  (كلمات مقطعة عبر الأسطر وعلامات `[Link]` مكان الروابط)، لكن المحتوى
  التعليمي كامل ومفهوم. بعض أمثلة الكتاب الفكاهية أُعيدت صياغتها
  بكلامي في القواعد؛ لم يُنسخ أي مقطع من الكتاب حرفيًا.
