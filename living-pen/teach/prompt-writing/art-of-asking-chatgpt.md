# The Art of Asking ChatGPT for High-Quality Answers — Lesson

**Source book:** *The Art of Asking ChatGPT for High-Quality Answers: A Complete
Guide to Prompt Engineering Techniques*, Ibrahim John, 2023 (Nzunda
Technologies Limited).
**Read from:** Scribd document 634060079, full text (see Honesty Note).
**What this lesson teaches:** how to ask a language model so that it answers
well — the anatomy of a good prompt, 23 prompt techniques (instructions,
role, few-shot, seed-word, self-consistency, knowledge generation and
integration, multiple choice, controlled generation, dialogue, adversarial,
clustering, reinforcement and curriculum learning, sentiment, named entities,
classification, generation), and above all how to combine techniques into
one prompt. Every rule below is written in my own words from what the book
actually teaches; no passage of the book is copied.

**Companion code:** `art-of-asking-chatgpt/demo.py` — builds prompts from the
book's formula (task + instructions + role, plus seed-word, few-shot
examples, format, length and a self-consistency demand), scores any prompt
against a nine-point checklist drawn from this lesson, and rewrites one vague
prompt in three stages, scoring 0 → 44 → 90 → 100. Run it with the teach
venv; it exits 0.

**Figures:** `art-of-asking-chatgpt/fig1.png` (quality score of the vague
prompt vs. its three engineered rewrites: 0 → 44 → 90 → 100),
`art-of-asking-chatgpt/fig2.png` (which techniques each rewrite stage adds —
the book's central lesson that techniques stack).

---

## Part 1 — What prompt engineering is

### القاعدة 1
Prompt engineering is the craft of shaping the input you give a language
model so that the output it returns is the one you actually wanted. The
model does not read your mind; it continues the text you hand it. Change
the input and you change the output — that is the whole lever you have.

### القاعدة 2
Every prompt is built from three elements: a **task** (a clear, short
statement of what must be produced), **instructions** (how it must be
produced), and a **role** (whose voice or expertise it must speak in). A
prompt missing any of the three is a guess; a prompt carrying all three is
a specification.

### القاعدة 3
Before you write a prompt, name the model's limits out loud: it can write
human-like text and follow patterns, but it will not produce the desired
output without guidance, and it can contradict itself. Every technique in
this book exists to close one of those gaps.

### القاعدة 4
Prompt engineering is iterative, not one-shot. Write a prompt, read the
answer, find the exact place it went wrong, and change one element — the
task, the instructions, or the role — then test again. Change one thing at
a time so you know which change fixed it.

---

## Part 2 — The core techniques

### القاعدة 5
**Instructions prompt:** state the task, then state the rules the answer
must obey, in plain imperative sentences. Formula: "Generate [task]
following these instructions: [instructions]". Vague instructions produce
vague answers; instructions that name tone, accuracy and scope produce
answers that obey them.

### القاعدة 6
**Role prompting:** tell the model who it is before you tell it what to do.
"As a customer service representative, generate responses to customer
inquiries" and "As a lawyer, generate a legal document" differ in
vocabulary, caution and structure because the role sets the register.
Formula: "Generate [task] as a [role]".

### القاعدة 7
**Standard prompts:** the simplest possible form — just the task, "Generate
a [task]". Use it as the starting point and the control group: write the
standard prompt first, see what it returns, and only then add roles,
instructions and examples. If you never measure the baseline, you cannot
tell which technique actually helped.

### القاعدة 8
**Zero-shot:** when you have no examples, say so by giving only the task
and letting the model rely on what it already knows. Zero-shot works when
the task is common and well-defined; it fails when the task is new, rare,
or needs a specific format — that is when you move to one-shot or few-shot.

### القاعدة 9
**One-shot:** give exactly one example of input and desired output. One
example is enough to fix the format, the length and the tone, and it costs
almost nothing. Choose the example carefully: it should be typical, not
exceptional, because the model will copy its shape.

### القاعدة 10
**Few-shot:** give two to five examples. Few-shot beats one-shot when the
task has edge cases, because several examples show the pattern *and* its
variation. Keep the examples consistent in format — mixed formats teach
mixed behaviour — and put the hardest example last, closest to the real
task.

### القاعدة 11
**"Let's think about this":** open a reflective task with an invitation to
think — "Let's think about the impact of climate change on agriculture",
"Let's discuss the current state of artificial intelligence". The phrase
shifts the model from answering to exploring, which suits essays, poems and
open-ended discussion. Add an open question or a piece of text to continue
and the model will build on it instead of closing the topic.

### القاعدة 12
**Self-consistency:** demand that the answer agree with the facts you gave
it. Formula: "Please ensure the following text is self-consistent" or
"Generate a product review that is consistent with the following product
information". Use it for fact-checking, summarising and data validation —
anywhere a contradiction would be worse than a short answer. After the
answer arrives, read it back against the input and check the numbers
yourself; the instruction helps, it does not guarantee.

### القاعدة 13
**Seed-word:** anchor the whole answer on one word or phrase — "Dragon",
"love", "innovative". Formula: "Please generate text based on the
following seed-word: [word]". A seed word is a topic magnet: everything the
model writes bends toward it. Use it to keep a long generation on-topic,
and combine it with a role and instructions to pin down style as well.

### القاعدة 14
**Knowledge generation:** ask the model to produce new information from
what it already knows — "Generate new and accurate information about
[topic]" or "Answer the following question: [question]". This is the
technique for brainstorming, drafting and explaining. Treat its output as a
draft, not a source: generation invents fluently, so verify facts that
matter.

### القاعدة 15
**Knowledge integration:** give the model new information *and* existing
knowledge and ask it to merge them — "Integrate the following information
with the existing knowledge about [topic]", "Update the existing knowledge
about [topic] with the following information". Integration prompts are how
you keep an answer current: the new facts are supplied in the prompt, so
the model does not have to guess them.

### القاعدة 16
**Multiple choice:** restrict the answer to a fixed set of options —
"Answer the following question by selecting one of the following options".
Use it for classification, testing and any task where a free-form answer
would be hard to grade. Naming the options in the prompt is what makes the
output checkable: no option list, no reliable grade.

### القاعدة 17
**Interpretable soft prompts:** give controlled inputs plus a little
freedom — characters and a theme for a story, an author whose style to
imitate, a historical period to write in. The prompt fixes the frame and
leaves the details open, so the output is controllable *and* varied. This
is the right technique when you want the same shape every time but
different content inside it.

### القاعدة 18
**Controlled generation:** control the output with an explicit template, a
fixed vocabulary, or grammatical rules — "Generate a story based on the
following template", "Complete the following sentence using the following
vocabulary". Templates are the strongest control in the book: when the
shape of the answer matters as much as its content, write the shape into
the prompt.

### القاعدة 19
**Question-answering prompts:** ask one question and name the kind of
answer you want — a fact ("Answer the following factual question"), a
definition ("Define the following word"), or retrieval from a named source
("Retrieve information about [topic] from the following source"). A
question without a specified answer type invites a ramble; a question with
a named answer type invites a precise reply.

### القاعدة 20
**Summarization prompts:** hand the model a long text and fix the length
and the focus of the summary in the prompt — "Summarize the following news
article in one short sentence", "Summarize the following meeting
transcript by listing the main decisions and actions taken". Length and
focus are the two dials: turn either one and the summary changes. Never
ask for "a summary" with neither dial set.

### القاعدة 21
**Dialogue prompts:** give the model characters with roles and
backgrounds, a context, and the kind of conversation you want — "Generate
a conversation between the following characters in the following context".
Dialogue only stays in character if the characters are specified; without
roles and context the speakers blur into one voice. This is the technique
behind chatbots, scripted scenes and interviews.

### القاعدة 22
**Adversarial prompts:** deliberately ask for text that is hard to
classify, hard to translate, or hard to place — "Generate text that is
difficult to classify as [label]". The point is not the answer but the
stress test: adversarial prompts expose where a classifier or a model is
fragile, so you can harden it. Use them to test your own prompts too — ask
for the answer that would break your format and see whether your format
survives.

### القاعدة 23
**Clustering prompts:** hand the model a set of items and a grouping rule —
"Group the following customer reviews into clusters based on sentiment",
"…news articles… based on topic", "…scientific papers… based on research
area". Name the number of clusters when you can, and name the feature to
group by — sentiment, topic, area — because an unnamed grouping rule is
just a pile of items.

### القاعدة 24
**Reinforcement learning prompts:** frame the task as behaviour shaped by
reward — "Use reinforcement learning to generate text that is consistent
with the following style", "…to translate the following text…". In a
prompt, this means: state the desired behaviour, state what counts as a
good outcome, and iterate — keep the outputs that match, discard the rest,
and feed the winners back as examples. The prompt sets the reward; the
loop does the learning.

### القاعدة 25
**Curriculum learning prompts:** order the tasks from easy to hard —
"Use curriculum learning to generate text that is consistent with the
following styles in the following order". Do not ask for the hardest
version first: start simple, confirm the model handles it, then raise the
difficulty one step at a time. A curriculum turns one impossible prompt
into a staircase of possible ones.

### القاعدة 26
**Sentiment analysis prompts:** ask for a classification and name the
labels in the prompt — "Perform sentiment analysis on the following
customer reviews and classify them as positive, negative, or neutral". The
labels must be exhaustive and exclusive: if an item can be both, or
neither, the model will guess. Three labels (positive / neutral /
negative) cover most texts; add labels only when the task genuinely needs
them.

### القاعدة 27
**Named entity recognition prompts:** name the entity types before the text
— "Perform named entity recognition on the following news article and
identify and classify people, organizations, locations, and dates". The
type list is the whole technique: the model finds what you asked it to
find, and misses the types you forgot to name. Write the list, then the
text, in that order.

### القاعدة 28
**Text classification prompts:** give the text and the categories, and
demand a category per item — "Perform text classification on the following
customer reviews and classify them into electronics, clothing and
furniture". Classification is not sentiment analysis: sentiment asks *how
the writer feels*, classification asks *what the text is about*. Keep the
two questions in separate prompts, or the answers will mix.

### القاعدة 29
**Text generation prompts:** the umbrella technique — story writing,
translation, completion — always with the constraints written into the
prompt: "Generate a story of at least 1000 words, including characters
[characters] and a plot [plot]", "Translate the following text into
[target language] and make sure that it is accurate and idiomatic",
"Complete the following text and make sure that it is coherent and
consistent with the input text". Generation without constraints drifts;
generation with length, characters, plot and quality words in the prompt
stays on the rails.

---

## Part 3 — Combining techniques and judging quality

### القاعدة 30
**Combine techniques — that is the book's central lesson.** One technique
rarely suffices: instructions + role + seed-word ("As a marketing
representative, generate an informative, persuasive product description
that highlights the innovative features of the new smartphone") beats any
one of the three alone. Stack deliberately: role sets the voice,
instructions set the rules, seed-word sets the focus, few-shot sets the
shape, format sets the container.

### القاعدة 31
**Order the components the same way every time:** role first, then task,
then instructions, then seed-word, then examples, then output format and
length, then the consistency demand. A fixed order makes prompts
comparable and debuggable — when two prompts differ, you can see exactly
which component changed.

### القاعدة 32
**Specify the output's shape, not just its content.** Name the format
(list, table, paragraph, JSON), the length (words, sentences, items) and
the audience (beginners, first-time buyers, experts). A prompt that says
"a list of five features, each with one verdict, about 200 words, for
first-time buyers" leaves the model almost nothing to guess — and guessing
is where quality dies.

### القاعدة 33
**Score your prompts, don't just feel them.** Build a checklist from the
rules above — task stated, role named, instructions given, examples shown,
format set, length bounded, consistency demanded — and score every prompt
before you send it. The demo for this lesson does exactly that: a vague
prompt scores 0/100, the same prompt fully engineered scores 100/100, and
every missing check is named. A score turns "this prompt feels weak" into
"this prompt is missing three things".

### القاعدة 34
**Test every prompt against its own failure mode.** After the answer
arrives, run the self-consistency check (do the numbers agree with the
input?), the adversarial check (did the model slip out of the format?) and
the classification check (is the answer in the requested category and
format?). A prompt is finished only when its output survives all three.

### القاعدة 35
**Correct, don't restart.** When an answer is close but wrong, reply with
a correction prompt — "Update the existing knowledge about [topic] with
the following information", "Revise the answer so it is consistent with
[fact]" — instead of starting a new conversation. The model keeps the
context; a fresh prompt throws it away. Revision prompts are cheaper than
re-generation and they preserve the good parts of the first answer.

### القاعدة 36
**Document the prompt that worked.** Keep the winning prompt, its score,
its examples and its failure cases together, so the next person (or the
next you) starts from the working version instead of the vague one. A
prompt library is a prompt that has been tested, scored and saved — the
book's 23 techniques are the index, your own tested prompts are the
entries.

---

## التمارين

### التمرين 1
Take the vague prompt "Write about phones." and rewrite it with the
formula of rule 2 (task + instructions + role). Then score both versions
with the demo's checklist and report the two scores and which checks are
still failing.

### التمرين 2
Write three prompts for the same task — zero-shot, one-shot and few-shot
— for writing a product description of a smartwatch. Compare the three
outputs and state, in one sentence each, when each level of examples is
the right choice.

### التمرين 3
Pick a seed word ("innovative", "love", "dragon") and write the same
prompt twice: once with the seed word alone, once with the seed word plus
a role and instructions. Show how the second version narrows the output.

### التمرين 4
Write a self-consistency prompt for a news summary: give the model an
article containing two numbers that contradict each other, ask it to flag
the contradiction, and verify by hand whether it found it.

### التمرين 5
Write a multiple-choice prompt that classifies five short customer
reviews as positive, neutral or negative, then a second prompt that
classifies the same five reviews by product category. Explain why the two
questions must live in separate prompts (rule 28).

### التمرين 6
Write a controlled-generation prompt with a template for a story opening
(characters, setting, one plot turn), then fill the same template with
different characters and show that the shape stays fixed while the
content changes.

### التمرين 7
Write a dialogue prompt for a customer-service chatbot with two
characters, roles and a context, then rewrite it with the characters
removed. Compare the two dialogues and note where the speakers blur.

### التمرين 8
Design a curriculum of three prompts for teaching the model a hard task
(for example, writing a legal clause): an easy version, a medium version
and the full version, each building on the previous one. Run them in
order and note where the model first struggles.

### التمرين 9
Write an adversarial prompt that tries to break your own best prompt from
exercise 1 — ask for an answer that escapes its format — and then harden
the prompt (add a format rule and a consistency demand) until the
adversarial answer stays inside the format.

### التمرين 10
Build a prompt library entry: take your best prompt from this lesson,
score it with the demo checklist, record its score, its examples, and
two failure cases with their correction prompts (rule 35). Save it in the
format: task / role / instructions / seed-word / examples / format /
length / score.

---

## قواعد مقترحة للمخرج

Rules from this lesson that belong in the Director's rule registry
(`pen_director.py` — `direct()` builds prompts, `critique()` checks the
generated image prompt against the rules). Each entry gives the rule text
and the critique check that would enforce it.

1. **Prompt anatomy (task + instructions + role).**
   Rule: "Every generated image prompt must name the task, the instructions
   and the role it speaks in — a prompt missing any of the three is a
   guess, not a specification."
   Critique check: fail if the prompt contains no explicit subject/task
   verb phrase, no style or quality instruction, and no role or viewpoint
   phrase ("as a…", "in the style of…", "from the perspective of…").

2. **Seed-word anchor.**
   Rule: "Anchor every image prompt on one seed word or phrase that the
   whole image bends toward (a mood, a material, a light), and repeat it
   in the prompt."
   Critique check: fail if no single dominant descriptive keyword is
   repeated or emphasised in the prompt.

3. **Few-shot shape.**
   Rule: "Show the shape before asking for the content: give one or two
   example prompts in the same format as the desired output, so the model
   copies the structure, not just the words."
   Critique check: fail if a multi-part image brief (character + scene +
   light) is requested with no example of the expected structure.

4. **Output format and length bound.**
   Rule: "Fix the output's shape in the prompt: name the format and bound
   the length (one scene, one composition, named elements only)."
   Critique check: fail if the prompt leaves the composition open ("and
   other things", "etc.", "something nice") instead of naming the elements.

5. **Self-consistency demand.**
   Rule: "Demand that the image prompt be self-consistent with the facts
   given: the same character, the same coat, the same light in every part
   of the description."
   Critique check: fail if two parts of the prompt contradict each other
   (different colours, different times of day, different character
   features).

6. **Combine techniques, in a fixed order.**
   Rule: "Stack techniques in one fixed order — role, task, instructions,
   seed-word, examples, format — instead of relying on any single
   technique."
   Critique check: fail if the prompt uses only one technique (for
   example a bare task with no role, no instruction and no example).

7. **Score before sending.**
   Rule: "Score every generated prompt against a checklist (task stated,
   role named, instructions given, examples shown, format set, length
   bounded, consistency demanded) and revise any prompt scoring below 80
   before it is used."
   Critique check: compute the checklist score; fail the prompt if the
   score is below 80 and list the missing checks.

---

## القدرة المدمجة

**Proposed engine change (proposal only — not applied by this lesson):**

- **File:** `engine/pen_director.py` (Living Pen engine, Director mode —
  `direct()` builds the image prompt, `critique()` checks it).
- **New rule to add to the Director registry (exact text):**
  "Every generated image prompt must carry the full anatomy — task,
  instructions and role — plus one seed word, one output-format bound,
  and a self-consistency demand; a prompt missing any of these is revised
  before use. Score the prompt on the seven-point checklist (task stated,
  role named, instructions given, seed-word anchor, example shown, format
  set, consistency demanded) and reject any prompt scoring below 80/100."
- **Test that proves it (new test file
  `tests/test_pen_director_prompt_anatomy.py`):**
  `test_direct_builds_full_anatomy_prompt` — calls `direct()` with a
  minimal brief (one character, one scene) and asserts the returned
  prompt contains a role phrase, an instruction phrase, a seed word, a
  format bound and a consistency demand, and that the checklist score
  computed by the new `score_prompt_anatomy()` helper is >= 80.
  `test_critique_rejects_anatomy_free_prompt` — passes a bare-task
  prompt ("a girl in a coat") to `critique()` and asserts it returns a
  violation naming the missing anatomy elements and a revised prompt that
  scores >= 80.
  `test_critique_accepts_full_anatomy_prompt` — passes a prompt carrying
  all seven checklist elements to `critique()` and asserts zero
  violations.
- **Why it matters:** the Director currently writes image prompts from
  drawing rules; this adds the prompt-engineering layer from this book,
  so the prompts it writes are specified, checkable and self-consistent
  before any image is generated — the same discipline the book teaches
  for ChatGPT, applied to the Pen's own prompt-writing.

---

## Honesty Note

- **What was actually read:** the full text of *The Art of Asking ChatGPT
  for High-Quality Answers* (Ibrahim John, 2023) as served by Scribd
  document 634060079, read in full through `browser.open` on
  2026-12-05: lines 0–519, 519–1039, 1039–1527 and 1527–1908 — all 1908
  lines of the extracted text, from the title page through the
  conclusion and the About the Author section. No 429 error occurred at
  any point. The document's page count is not stated in the extracted
  text; the Scribd listing gives no page count either, so none is claimed.
- **What was NOT read / gaps in the source copy:** the copy on Scribd is
  missing the body of the last two chapters — "Chapter 25" does not
  appear at all, and "Chapter 26: Word prediction prompts" appears only
  as a bare heading (line 1816) with no content beneath it, the text
  jumping straight to the Conclusion. Nothing about chapters 25–26 is
  therefore taught in this lesson, and no rule here is attributed to
  them. The book's own table of contents lists 24 chapters (Introduction
  + chapters 1–24); the "25 techniques" figure in the assignment is the
  book's marketing framing — the text itself teaches 23 techniques
  (chapters 2–24), and this lesson covers all 23 plus combination and
  quality rules.
- **Source of reading:** Scribd document 634060079
  (https://www.scribd.com/document/634060079/), text layer as fetched
  2026-12-05. No other copy of the book was used.
- **Originality:** all rules, exercises and code in this lesson are
  written in my own words from what the book teaches. Short prompt
  formulas such as "Generate [task] as a [role]" are the book's own
  formula patterns, quoted as formulas (not prose) because they are the
  technique itself; no paragraph of the book's prose is reproduced.
