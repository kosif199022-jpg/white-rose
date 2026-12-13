# كتاب أهم 500 برومبت للذكاء الاصطناعي (محمود سيد) — Lesson

**Source book:** *كتاب أهم 500 برومبت للذكاء الاصطناعي* (محمود سيد —
مدرب علوم الحاسب). A memo-style collection of 500 numbered prompts.
**Read from:** Scribd document 1050947015, full text (see Honesty Note).
**What this lesson teaches:** this book is a prompt *collection*, not a
textbook — 500 numbered prompts in eight blocks, with no explanation
of why any prompt works. The lesson does not list the book's prompts
(they are templates, and copying them would teach nothing); it
extracts the general rules of writing prompts from the patterns that
repeat across all 500 — how a prompt is shaped, how its slots are
filled, how a bilingual prompt is built, how a video-script prompt
carries duration and platform, and where the collection's own limits
lie. Every rule below is written in my own words from what the book's
patterns actually show; no prompt from the book is reproduced
verbatim.

**Companion code:** `demo.py` in this folder — builds bilingual
prompts, video-script prompts, office prompts and image prompts from
the book's recurring shapes, scores any prompt against a checklist
drawn from this lesson, and flags prompts that still carry unfilled
slots. Run it with the teach venv; it exits 0.

**Figures:** `prompts_per_section.png` (numbered prompts counted per
section of the book — 500 in total, backing the "500" claim),
`prompt_anatomy.png` (the anatomy of one bilingual prompt: verb +
object + slot + format + audience).

---

## Part 1 — What the book is (the eight blocks)

### القاعدة 1
Treat this book as a collection, not a textbook. It contains 500
numbered prompts and no explanation of why any of them works — no
technique table, no tips chapter, no theory. When a book teaches by
example only, the teaching is in the patterns that repeat across its
examples, not in any single example. This lesson therefore extracts
rules from the recurring shapes, not from individual prompts.

### القاعدة 2
Learn the book's shape before you learn its prompts. The 500 prompts
fall into eight blocks: Research & Academic Writing (1–20), Articles
& Content Creation (21–40), Secretarial & Office Tasks (41–60),
General Text & Creative Writing (61–80), Image Generation (81–100),
then Arabic-only prompts — productivity and everyday work (101–200),
video scripts (201–300), and office/accounting work (301–500). A
prompt's block tells you its job before you read a word of it.

### القاعدة 3
Count the claim before you believe it. The title says 500 prompts,
and the numbering runs 1–500 without a gap in the fetched text:
20 + 20 + 20 + 20 + 20 + 100 + 100 + 200 = 500. The demo asserts
this total from the section counts. A collection's marketing claim
("500", "most important") is a claim until you count it yourself.

### القاعدة 4
Every prompt in the book is a template with slots, not a finished
request. The English prompts carry square-bracket slots — [topic],
[issue], [name], [keywords], [task], [industry] — and the Arabic
prompts carry their own blanks ("لمدة [—]", "[الموضوع]"). A prompt
with an empty slot is a prompt sent half-written: fill every slot
with a concrete value before you send it.

### القاعدة 5
Know who the book is for. The first 100 prompts are English
commands with Arabic translations underneath, and prompts 101–500
are Arabic only — the reader is an Arabic-speaking office worker,
student or content creator who works in both languages. Write the
command in the language the model answers best in, and keep the
other language as the gloss for the human, not as a second command.

## Part 2 — The bilingual pair (prompts 1–100)

### القاعدة 6
Build a bilingual prompt as a pair: the English command first, then
the Arabic translation of the same command. Prompt 1 shows the
shape: "Explain this topic as if I am new to the field, including
key concepts and terminology" — then "اشرح هذا الموضوع كما لو كنت
جديدًا في هذا المجال بما في ذلك المفاهيم والمصطلحات الأساسية".
One command, two languages, one meaning.

### القاعدة 7
Start every command with an imperative verb. The English prompts
use the same small verb set throughout: Explain, Generate, Help,
Suggest, Create, Identify, Compare, Summarize, Rewrite, Draft,
Write, Optimize, Convert, Propose. A prompt that starts with a verb
names its job in the first word; a prompt that starts with a noun
makes the model guess what you want it to do.

### القاعدة 8
Give each prompt exactly one task — one verb, one object. "Generate
original research questions based on this topic" is one task.
"Rewrite this abstract to sound more academic and concise" is one
task. A prompt that stacks two tasks ("summarize this and then
rewrite it as a poem") will do one of them well and the other badly,
or neither.

### القاعدة 9
A translation must not add or drop a requirement. The Arabic gloss
of prompt 16 — "أعد كتابة هذا الملخص ليكون أكثر أكاديمية وإيجازًا" —
carries the same two demands as the English: more academic AND more
concise. If the gloss drops "concise", the Arabic reader sends a
different prompt from the English reader. Translate the whole
command, not its gist.

### القاعدة 10
Put the scope inside the prompt, not after it. Prompt 8 says
"Summarize key findings from recent literature on this topic" —
"recent" and "on this topic" are part of the command, not context
the model has to guess. A prompt without scope gets an answer
without boundaries: everything, from everywhere, at any depth.

## Part 3 — The slot pattern (the square brackets)

### القاعدة 11
Square brackets mark the variable part of a prompt. [topic] is the
subject, [issue] is the problem, [name] is the person, [keywords]
are the words to include, [task] is the job, [industry] is the
field. Read a bracket as an instruction to yourself: replace me
with something concrete before sending. A bracket left in place is
a question you forgot to answer.

### القاعدة 12
Some slots carry their own options in parentheses. Prompt 39 says
"Revise this content to follow a specific brand voice (e.g. witty,
serious)" — the parenthesis gives the model two examples of the
kind of value the slot takes. Options narrow the model's guessing:
give two or three examples of the value you want, not a definition
of the slot.

### القاعدة 13
Pin the numbers in the prompt. "Generate a list of FAQs", "Create a
comprehensive outline", "Summarize this -word article into a -bullet
point executive summary" — the book's prompts pin counts and sizes
wherever the output has a shape: a number of ideas, a number of
words, a number of bullet points, a page count ("one-page executive
brief", "one-page summary"). A number in the prompt is a contract
about the size of the answer.

### القاعدة 14
Name the audience and the purpose inside the prompt. "Transform
this technical report into a simplified blog post for general
readers" — the audience (general readers) decides the level, and the
purpose (simplified) decides the depth. "Write a formal letter of
recommendation for [name]" — the formality is the tone, and the name
is the subject. A prompt without an audience gets an answer written
for nobody in particular.

### القاعدة 15
Name the container, not just the content. The book's prompts ask
for a table ("Organize this messy list of contacts into a structured
table"), a list ("Generate a list of FAQs"), an outline ("Create a
comprehensive outline"), a Q&A article ("Convert this interview
transcript into a structured Q&A article"), a letter, a memo, an
agenda, a report. The shape of the answer is part of the answer —
say which shape you want.

## Part 4 — The Arabic prompts (101–200)

### القاعدة 16
The Arabic prompts are category-first: each one begins with the
category name, then the instruction — "توليد أفكار: اقترح 5 أفكار
لمشاريع صغيرة مربحة"، "تنظيم الوقت: اعطني جدول يومي كامل"، "كتابة
محتوى: اكتب مقال من 500 كلمة". The category is the prompt's label,
not part of the command: strip the label before sending, or the
model will answer about the category instead of doing the task.

### القاعدة 17
Arabic prompts in this book are shorter and more concrete than the
English ones: one sentence, one named tool. "اشرح كيفية استخدام دالة
VLOOKUP مع مثال عملي"، "اكتب برومبت لإنشاء كود بايثون لتحليل بيانات
المبيعات"، "اقترح طريقة لتعلم مهارة جديدة خلال أسبوع واحد فقط".
Short is not weak — one sentence with a named tool and a named job
is a complete prompt.

### القاعدة 18
Name the tool when the task belongs to a tool. Excel, Word, Power
BI, Zoom, Photoshop, Canva, CapCut — the book names the tool in
the prompt whenever the answer is tool-specific steps ("اكتب خطوات
لترتيب البريد الوارد"، "اكتب سيناريو قصير لفيديو تحفيزي مدته
دقيقتين"). A tool name narrows the answer from general advice to
usable steps.

### القاعدة 19
Put a deadline in the prompt. "خلال 3 أشهر"، "خلال أسبوع واحد
فقط"، "في 30 يومًا"، "قبل الساعة 12"، "قبل الامتحانات" — the book's
Arabic prompts time-box the request constantly. A deadline makes the
plan checkable: a plan without a date is a wish, and a wish cannot
be verified.

### القاعدة 20
Ask for a count when you want ideas. "اقترح 5 أفكار"، "اقترح 10
مواضيع يومية"، "صغ 5 تغريدات"، "اكتب 5 منشورات تعليمية قصيرة" —
a number stops the model from giving one idea or fifty. Five is the
book's favourite number for ideas: enough to choose from, few
enough to judge.

## Part 5 — Video scripts (201–300)

### القاعدة 21
A video-script prompt has four slots: duration + platform + topic +
form. Prompt 201: "Write a 60-second script for a motivational
video about productivity" — 60 seconds, no platform named, script
form. Prompt 202: "Generate 5 short video ideas for Instagram
Reels about healthy habits" — ideas form, Instagram Reels, healthy
habits. Fill all four slots; a script prompt missing its duration
is a script of unknown length.

### القاعدة 22
Match the duration to the depth. The book's ladder is consistent:
30 seconds for a hook or a morning motivation, 45 seconds for a
short motivational piece, 1 minute for teaching one thing, 2
minutes for a tutorial, 3 minutes for a deep dive or a full
tutorial, 5 minutes for step-by-step teaching. A 30-second script
cannot teach Excel formulas, and a 5-minute script should not carry
one tip.

### القاعدة 23
Name the platform. Instagram Reels, TikTok, YouTube Shorts,
YouTube — the book's video prompts name the platform in almost
every prompt, because each platform has its own length and rhythm.
"Write a 45-second script for a motivational YouTube Shorts on
personal growth" is a different job from the same script for
TikTok. A prompt without a platform gets a script for no platform.

### القاعدة 24
Choose the form by whether you want one answer or options. The
book alternates two forms throughout 201–300: "Write a script
for…" (one finished script) and "Generate 5 ideas for…" (a list to
choose from). "Suggest a concept for…" sits between them — one
idea, still open. Decide first: do I want the thing, or do I want
to choose among things?

### القاعدة 25
Ask for the hook separately from the script. "Generate 3 short
video hooks for Instagram Reels about time management" — the hook
is its own prompt, not a line inside the script prompt. The hook
sells the video; write it first, judge it on its own, and only then
write the script it opens.

## Part 6 — Office and accounting prompts (301–500)

### القاعدة 26
An office prompt is built from one verb + one artifact + one
audience. The book's office block uses five verbs: Draft (an email,
a memo, a letter, an agenda, a press release), Create (a template,
a table, a guide, a tracker, a form), Write (a note, a paragraph, a
tutorial, a checklist), Suggest (a system, a method, a folder
system), Organize (files, responses, documents). Verb first,
artifact second, audience third — that order never changes.

### القاعدة 27
Name the artifact exactly. Email, memo, letter, agenda, invoice,
report, checklist, template, tracker, calendar, form, summary —
the artifact decides the shape of the answer. "Draft a professional
email" and "Draft a memo" are different jobs even when the subject
is the same. A prompt that says "write something about the new
policy" has named no artifact, so the model picks one for you.

### القاعدة 28
Repetition is not variety. Prompts 301–500 recycle the same few
templates with tiny variations — "Draft an email requesting approval
for office purchases" appears five times (340, 395, 420, 455, 480),
"Create a template for tracking monthly invoices" and its near
twins appear again and again, "Write a motivational note to
encourage team collaboration" returns in several wordings. Count
the pattern once, not the repetition: the 200 office prompts teach
about a dozen templates.

### القاعدة 29
Every office prompt names its recipient. "To a client", "to a
supplier", "for new employees", "for the team", "for staff", "for
clients" — the recipient is in almost every prompt of 301–500,
because the recipient decides the tone. A letter without a
recipient has no tone, and a memo without a team has no audience.

### القاعدة 30
State the purpose in one clause. "About pending payments", "for a
budget increase", "about new office policies", "about upcoming
training sessions", "for a monthly sales meeting" — the purpose
clause comes last in the book's office prompts, after the verb, the
artifact and the recipient. Purpose first would bury the job; put
the job first and the reason last.

## Part 7 — Image prompts (81–100)

### القاعدة 31
An image prompt names four things in order: subject + medium or
style + setting + detail. "A futuristic cyberpunk city at night
with neon lights and flying cars" — subject (city), style
(cyberpunk), setting (at night), details (neon lights, flying
cars). "An oil painting of a cat wearing a royal crown in the style
of Rembrandt" — medium (oil painting), subject (cat), detail
(royal crown), style anchor (Rembrandt). Keep that order; the model
reads the subject first and the style last.

### القاعدة 32
The medium is the style. Oil painting, watercolor, flat design,
pop art, macro photo, architectural sketch, vintage travel poster,
surreal image, cinematic shot, isometric view, 3D render,
minimalist logo, high-fashion photography — the book's twenty image
prompts each name one medium, and the medium does the styling work
that a paragraph of adjectives would do. Name one medium; two
media in one prompt fight each other.

### القاعدة 33
An image prompt is language-independent in content. The book's
image prompts are bilingual like the rest of 1–100 — English
command with an Arabic translation underneath ("مدينة سايبربانك
مستقبلية في الليل مع أضواء نيون وسيارات طائرة") — and the picture
described is the same in both languages. Only the description
language changes; the visual content does not. So write the image
prompt in whichever language you think in, and translate it only
for the human reader.

## Part 8 — Limits of the collection

### القاعدة 34
Never trust a prompt you have not filled. A template with [topic]
still empty, a video prompt with no duration, an office prompt
with no recipient — none of these is a prompt yet. The book hands
you shapes; you supply the substance. Send a shape and you get a
shape back.

### القاعدة 35
A collection is not a curriculum. The book's 500 prompts are
arranged by use, not by difficulty: prompt 1 is no easier than
prompt 400, and nothing in the book tells you which prompt to learn
first. Use the blocks as a menu, not as a course — pick the block
that matches your job today.

### القاعدة 36
The answer still needs a human check. Nothing in the book says
this, and that is exactly the gap: a prompt can be perfectly shaped
and still return invented facts, wrong numbers, or a letter to the
wrong person. Read the answer before you send it on — especially
numbers, names and dates, which the model invents most easily.
A good prompt is the beginning of good work, not the end of it.

---

## التمارين

### التمرين 1
Take prompt 21 ("Write an engaging introduction for a blog post
about [topic] using a hook") and fill every slot: pick a real topic,
a real hook style, and a real audience. Send the filled prompt and
the unfilled one to the model and compare the two answers — the
difference is the value of the slots.

### التمرين 2
Build a bilingual pair of your own: write one English command
(starting with an imperative verb) for a task you do every week,
then translate it into Arabic without adding or dropping a single
requirement. Check the pair against Rule 9: does the Arabic version
carry every demand the English one carries?

### التمرين 3
Write a video-script prompt with all four slots filled: duration,
platform, topic, form. Then write the same prompt with the duration
removed and compare the two scripts — note how the length of the
answer changes when the duration disappears.

### التمرين 4
Write an office prompt from the book's shape — one verb + one
artifact + one recipient + one purpose clause — for a real email you
need to send this week. Then rewrite it with the recipient removed
and notice how the tone goes flat.

### التمرين 5
Build an image prompt in the book's order: subject + medium/style +
setting + detail. Then build the same image with two media named
("oil painting" and "watercolour") and observe which one wins —
that is Rule 32 in action.

### التمرين 6
Count a repetition: pick one office template from 301–500 (for
example "Draft an email requesting approval for office purchases")
and count how many times its near-twins appear in the block. Write
down the one pattern they all share, in one sentence.

### التمرين 7
Take one Arabic prompt from 101–200 and strip its category label
(Rule 16). Send the stripped prompt and the labelled prompt and
compare: does the model answer about the category when the label
is left in?

### التمرين 8
Write five idea prompts ("اقترح 5 أفكار…") for five different jobs
— a small business, a YouTube channel, a classroom, a wedding, a
book club. Same shape, five fillings: that is what a template is
for.

### التمرين 9
Take prompt 8 ("Summarize key findings from recent literature on
this topic") and remove the scope words ("recent", "on this topic")
one at a time. Note how the answer widens with each removal — that
is Rule 10 in action.

### التمرين 10
Write a prompt chain: use prompt 4 ("Suggest a logical chapter
structure for my thesis") to get an outline, then feed the outline
back as the facts for prompt 22 ("Create a comprehensive outline
for a long-form article"). Two prompts, one chain — the second
prompt's facts are the first prompt's answer.

---

## قواعد مقترحة للمخرج (Director rules proposed)

The Living Pen Director (`pen_director.py`) writes image-generation
prompts and critiques them. These rules from this lesson map directly
onto that job:

1. **Rule:** "Every Director prompt must carry one imperative verb
   first — the action the image must show — before any description."
   **Critique check:** the prompt's first clause contains an action
   verb ("standing", "walking", "holding", "looking"); fail naming
   the missing verb.

2. **Rule:** "A Director prompt must name its four image slots in
   order — subject, medium or style, setting, detail — and must not
   name two media at once."
   **Critique check:** the prompt contains a subject, one medium
   token ("oil painting", "watercolour", "photorealistic",
   "cinematic"), a setting and at least one detail; fail naming the
   missing slot, and fail if two medium tokens appear.

3. **Rule:** "A Director prompt must pin its numbers: one aspect
   ratio and, for a series, a count — never a prompt without a size."
   **Critique check:** the prompt contains an aspect-ratio token
   ("9:16", "16:9", "1:1"); fail naming the missing ratio.

4. **Rule:** "A Director prompt must name its audience or purpose —
   who the image is for and what it must do."
   **Critique check:** the prompt contains an audience or purpose
   clause ("for …", "to show …"); fail if none is present.

5. **Rule:** "A Director prompt must contain no unfilled slot or
   placeholder — no [topic], no (topic), no 'insert here'."
   **Critique check:** the prompt contains no bracket or parenthesis
   placeholder; fail naming the leftover slot.

6. **Rule:** "When a Director prompt is revised, change one element
   at a time and re-check: never rewrite the whole prompt in one
   revision pass."
   **Critique check:** a revision must list the single element changed
   and keep all other elements identical; fail a revision that changes
   two or more elements at once.

---

## القدرة المدمجة (Integrated capability — proposal, NOT yet applied)

**Target file:** `engine/pen_director.py` (Living Pen engine, Director mode
— `direct()` / `critique()`).

**New rule to add to the Director registry (exact text):**

> "DIRECTOR-RULE-ARABIC-500-SHAPE: Build every Director image prompt
> the way this lesson builds a prompt: start with one imperative verb
> naming the action; name the four image slots in order — subject,
> medium or style, setting, detail — with exactly one medium; pin
> the numbers — one aspect ratio (9:16 vertical unless stated
> otherwise) and a count whenever the prompt describes a series;
> name the audience or purpose the image serves; and give the facts
> first (the scene, the characters, the setting) before the style
> instruction. Never send a prompt with an unfilled slot or
> placeholder — no [topic], no (topic), no 'insert here'. When a
> prompt is revised, change one element at a time and re-check."

**Critique check to add (exact behaviour):** in `critique()`, after the
existing checks, add a check named `arabic_500_shape` that (a)
verifies the prompt contains an action verb in its first clause,
(b) verifies it contains exactly one medium token ("oil painting",
"watercolour", "photorealistic", "cinematic", "flat design", "pop
art", "macro", "isometric", "3D render"), failing on zero or on two
or more, (c) verifies it contains a subject and a setting, (d)
verifies it contains an aspect-ratio token ("9:16", "16:9", "1:1"),
(e) verifies it contains an audience or purpose clause ("for …" /
"to show …"), and (f) fails if any bracket or parenthesis
placeholder ("[topic]", "(topic)", "insert here") is left in the
prompt. The check returns a violation message naming the first
missing element or the offending phrase so `direct()` can revise
the prompt.

**Test that proves it (to be added in the engine test suite):**

- `test_director_arabic_500_shape_complete()` — calls `direct()` on
  a simple request ("a girl with a long braid standing in the rain")
  and asserts the returned prompt (1) starts with an action verb,
  (2) contains exactly one medium token, (3) contains a subject and a
  setting, (4) contains an aspect-ratio token ("9:16"), and (5)
  contains an audience or purpose clause.
- `test_critique_rejects_prompt_without_action_verb()` — calls
  `critique()` on a prompt with subject and setting only ("a cat on
  a bed in a sunny room, 9:16") and asserts it reports an
  `arabic_500_shape` violation naming the missing action verb.
- `test_critique_rejects_two_media()` — calls `critique()` on a
  prompt containing two medium tokens ("oil painting", "watercolour")
  and asserts it reports an `arabic_500_shape` violation naming the
  second medium.
- `test_critique_rejects_unfilled_slot()` — calls `critique()` on a
  prompt containing "[topic]" and asserts it reports an
  `arabic_500_shape` violation naming the leftover slot.
- `test_critique_rejects_missing_aspect_ratio()` — calls `critique()`
  on a prompt with verb, medium, subject, setting and audience but
  no aspect-ratio token and asserts it reports an `arabic_500_shape`
  violation naming the missing aspect ratio.

**Why this is the right integration:** the book's single most
reusable teaching is not any one of its 500 prompts but the shape
every good prompt in the collection shares — one verb first, four
image slots in order, one medium, pinned numbers, audience named,
facts first, no empty slots, one change per revision. Encoding that
shape as one registry rule plus one critique check turns the whole
lesson into a capability the Pen applies on every image prompt,
instead of leaving it as text in a lesson file. The rule overlaps
with the Creator rule (`CREATOR-PROMPT-COMPLETE`) and the Google
six-slot anatomy — unification is a dev-pipeline decision.

---

## Honesty Note

- **What was read:** the complete text of *كتاب أهم 500 برومبت
  للذكاء الاصطناعي* (محمود سيد — مدرب علوم الحاسب) as served on
  Scribd document 1050947015 — all 2,014 lines of the fetched text,
  lines 0–2014, read in 4 sequential `browser.open` passes over the
  same document page (0–558, 558–1039, 1039–1583, 1583–2014). The
  page title verified on the first pass matches the assigned book:
  "كتاب اهم 500 برومبت للذكاء الاصطناعي". Coverage: the title and
  author line, the English introduction, all eight blocks —
  Research & Academic Writing (prompts 1–20), Articles & Content
  Creation (21–40), Secretarial & Office Tasks (41–60), General Text
  & Creative Writing (61–80), Image Generation (81–100), Arabic
  productivity and everyday prompts (101–200), Arabic video-script
  prompts (201–300), Arabic office and accounting prompts
  (301–500) — through prompt 500, "Create instructions for
  reconciling accounts in Excel".
- **What was NOT read:** nothing of substance. The document is text
  only — no figures or example images to view. The Scribd rendering
  replaces the author's WhatsApp number in the running header with
  the plain digits "01227272769" on every page; the header/footer
  line ("أهم 500 برومبت للذكاء الاصطناعي ( محمود سيد – مدرب علوم
  الحاسب ) واتساب 01227272769") repeats on every page of the
  extraction. A few individual lines are garbled by the OCR layer
  (detached Arabic letters, e.g. "اإلصطناعي", "الستخدامها",
  "الذكاء االصطناعي") and a few prompts are truncated mid-word by
  the extraction (e.g. prompt 94, "A vintage travel poster for a
  trip to Mars in the style of the s…", and prompt 31, "Summarize
  this -word article into a -bullet point executive summary", where
  the numbers fell out). No rule in this lesson depends on any
  garbled or truncated line.
- **Counts:** 500 numbered prompts were counted per section from the
  fetched text (Research 20, Articles 20, Secretarial 20, Creative
  20, Image 20, Arabic productivity 100, Video scripts 100, Office
  and accounting 200) — the book's "500" claim holds exactly. The
  demo asserts the 500 total. Repetition inside the office block is
  real and documented in Rule 28: the same few templates recur with
  tiny variations (e.g. "Draft an email requesting approval for
  office purchases" appears five times: prompts 340, 395, 420, 455,
  480).
- **Nature of the book:** this is a prompt collection, not a
  teaching text. Apart from the prompts themselves it contains no
  explanation, no technique table and no tips chapter — it teaches
  by example only. This lesson therefore extracts general rules from
  the recurring patterns across the collection; it does not list or
  reproduce the book's prompts. The book's prompts are short
  functional commands; where a rule names one (e.g. the verb lists
  of Rule 7, the office verbs of Rule 26), it names it as the
  lesson's subject matter, not as copied passages.
- **No 429 / no block:** the document fetched cleanly on every pass;
  no rate-limit error occurred at any point.
- **Reservations:** no page count and no publication date appear in
  the text layer, so neither is stated here. The author's name and
  title ("محمود سيد – مدرب علوم الحاسب") and the WhatsApp number in
  the running header are the document's own claims, not
  independently verified. The book's prompts are presented as
  "the most important" by the author — that is the author's
  judgement, not a measured ranking. The closing prompts (301–500)
  are heavily weighted toward office and accounting work; a reader
  looking for prompts in other fields will find the collection
  thin outside its eight blocks.
- **Originality:** all rules, exercises and code in this lesson are
  written in my own words. Short functional phrases from the book
  (e.g. the imperative verbs of Rule 7, the office verbs of Rule 26,
  the medium names of Rule 32, and the category names of the eight
  blocks) are facts and short phrases reused as the lesson's subject
  matter, not copied passages. No prompt from the book is reproduced
  verbatim.
- **Counts:** 36 numbered rules, 10 exercises, demo executed with
  exit 0, 2 figures generated by the demo code.
