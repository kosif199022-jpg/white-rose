# AI Prompt Engineering Absolute Beginner's Guide — Lesson

**Source book:** *AI Prompt Engineering: Absolute Beginner's Guide*
(Michael Miller, Pearson, 2026). ISBN-13: 978-0-13-557046-3. 24 chapters
plus Appendix A (prompt templates) and an index; about 240 print pages.
**Read from:** Scribd document 1054022129, full text (see Honesty Note).
**What this lesson teaches:** the complete beginner's system for prompt
engineering — what a prompt is made of, how to specify the output you
want, the six core prompting strategies and when to use each, how to chain
and combine prompts, how to evaluate and refine them, how to prompt for
writing, productivity, images, video and music, and how to do all of it
responsibly. Every rule below is written in my own words from what the
book actually teaches; no passage of the book is copied.

**Companion code:** `demo.py` in this folder — builds prompts from
Miller's six components, scores any prompt against a checklist drawn from
this lesson, picks the right strategy for a task, runs a simulated
evaluate-and-refine loop, and compares a vague prompt with its rewritten
version. Run it with the teach venv; it exits 0.

**Figures:** `prompt_anatomy.png` (Miller's prompt anatomy: task, format,
topic, tone, context, requirements), `strategy_map.png` (which strategy
fits which task, with the cost/accuracy trade-off).

---

## Part 1 — What prompt engineering is (Chapters 1–2)

### القاعدة 1
Treat a prompt as an instruction you give a very literal assistant, not
as a search query. A search engine guesses what you meant from a few
words; an AI model follows what you actually wrote. The more explicit and
detailed your instructions, the better the result — prompt engineering is
the discipline of writing those instructions well.

### القاعدة 2
Remember that the model cannot read your mind. When a prompt is vague,
the model does not ask for clarification — it guesses, and its guess is
usually wrong. Every detail you leave out is a detail the model invents:
the kind of cat, the setting, the audience, the length. If the output
surprises you, the first suspect is the missing detail in your prompt.

### القاعدة 3
Judge a prompt by the rule "garbage in, garbage out." A prompt that is too
broad, has no clear goal or format, misses necessary context, demands the
impossible, contradicts itself, or crams five jobs into one sentence will
produce output with exactly those faults. Fix the prompt, not the model,
first.

### القاعدة 4
Know the difference between the two kinds of AI the book opens with.
Predictive AI forecasts an outcome from existing data; generative AI
creates new content — text, images, video, music — that resembles its
training data. Prompt engineering is the skill of steering the generative
kind, and it works because the model learned patterns from vast data and
then predicts the most likely continuation of your words.

### القاعدة 5
Expect the model to hallucinate when it does not know. The book's image
is a know-it-all bar regular who states invented facts with total
confidence — the model does the same. Never accept a factual answer
without checking it, and never build a prompt that asks the model to
produce facts it cannot possibly know, such as next weekend's prices.

## Part 2 — The anatomy of a prompt (Chapter 3)

### القاعدة 6
Build every prompt from the same six components, in this order: task,
format, topic, tone, context, requirements/constraints — plus optional
elements (goal, role, examples). A prompt that names all six leaves the
model almost nothing to guess: "Write (task) a 1,000-word paper in MLA
format (format) about the Revolutionary War (topic), in a scholarly tone
(tone), for college history professors (context), including the role of
the Founding Fathers (requirements)."

### القاعدة 7
Start the task with an action verb and say exactly what the model must
do: write, explain, generate, create, summarize, analyze, translate,
compare. A verb is a contract — "write a blog post" promises a different
shape than "list the pros and cons" — so pick the verb that matches the
output you want, not the first verb that comes to mind.

### القاعدة 8
Make the topic specific by narrowing it with adjectives, numbers and
boundaries. "Write about banks" invites anything; "write about the
history and different types of American banking institutions" invites one
thing. The same holds for images: not "a girl" but a girl of a given age,
hair, eyes and clothing; not "a dinner menu" but a gluten-free
Mediterranean dinner for four with three courses.

### القاعدة 9
Name the tone and style even when it feels optional, because tone is
where most "close but wrong" outputs fail. Use plain tone words —
professional, friendly, witty, formal, casual, academic, conversational,
concise — and style references the model can anchor on, such as a
hardboiled mystery voice or a named poet's manner. If you want a result
to feel warm, say warm; the model will not infer warmth from silence.

### القاعدة 10
Give context the model cannot invent: who the output is for, what
situation it belongs to, and what background facts matter. Context is the
difference between "explain clouds" and "explain how clouds make rain,
as an elementary-school teacher, to a class of eight-year-olds." It also
covers the reading level — "at an 8th-grade reading level" is a context
instruction, not a decoration.

### القاعدة 11
State requirements and constraints as explicit inclusions and exclusions:
what must appear (citations, a summary, a named argument), what must
never appear (jargon, a named person, a colour, a topic), and who the
audience is. Then add the optional elements only when they earn their
place: a goal ("convince the reader to request a sample"), a role
("assume you are a drill sergeant"), or an example that shows the desired
shape. And know what to leave out: never stack several unrelated tasks
into one prompt, never contradict yourself ("serious and lighthearted",
"concise and detailed"), never drown the model in irrelevant background,
and never use insider jargon the model cannot be assumed to know.

## Part 3 — Specifying the output (Chapter 4)

### القاعدة 12
Specify the output as carefully as the task, because the task says what
to do and the output specification says how to deliver it. Without it you
may get a brilliant 200-word social post when you needed a five-page
report. Output specification covers format, length, tone and style, amount
of detail, and point of view — name each one that matters for the job.

### القاعدة 13
Pin down format and length in numbers, not adjectives. "Short" means
nothing; "100 words", "five pages", "three minutes", "15 slides", "9:16
vertical, 1080p, 30 fps" mean something. For text, name the container
(blog post, email, report, story) and its structure (bulleted list, Q&A,
three sections with headings). For images, name the type, orientation and
aspect ratio; for video, resolution, frame rate and file format; for
music, tempo in BPM, key, and file format.

### القاعدة 14
Control the amount of detail and the point of view separately from the
length. "Give a high-level overview" and "include detailed steps" are
different instructions that produce different outputs at the same length.
Likewise, first person, second person and third person, and active versus
passive voice, change how the same facts read. When in doubt, combine
several descriptors — format plus length plus tone plus detail — because a
single descriptor rarely pins the output down.

## Part 4 — The six prompting strategies (Chapters 5–11)

### القاعدة 15
Learn the six strategies as one menu, and choose by task, not by habit.
Zero-shot gives no examples and is fast and simple; one-shot gives one
example and pins down a format; few-shot gives several examples and
teaches a pattern; role-based assigns a persona and steers tone and
expertise; chain-of-thought asks for step-by-step reasoning; self-
consistency runs several reasoning paths and takes the most common
answer. No single strategy fits everything — the skill is matching the
strategy to the job.

### القاعدة 16
Use zero-shot prompting — a prompt with no examples — for the majority of
simple work: quick questions, everyday writing, summaries, translations,
comparisons, simple code. Make it work by being extra detailed about the
task and the output, since there is no example to carry that weight. Its
weakness is exactly that: with no example, small changes in wording can
swing the result, and it is the wrong tool for complex reasoning, strict
formats, or work where nuance is critical.

### القاعدة 17
Use one-shot prompting — one example — when words alone cannot pin the
output down: an unusual format, a scholarly or legal convention, a
specific style. Put the example inside the prompt, point at a web page,
name a well-known work ("in the style of the Bill of Rights"), or upload
a file as the example. Keep the example representative, correctly
formatted, error-free and clearly separated from the task with headers or
delimiters — and use exactly one. A bad example is worse than none,
because the model will faithfully copy its flaws and its biases.

### القاعدة 18
Use few-shot prompting — two to five examples — when one example is not
enough to teach a pattern: lists, FAQs, classification, a house style, or
exact phrasing such as legal or medical wording. Write the prompt as
task, then input/output pairs, then the new input; keep the examples
similar to the real input but different enough from each other to show
variation, use identical formatting and labels across all of them, and
keep them short and error-free. Two to five examples is the sweet spot;
more adds length and cost without adding accuracy, and examples that are
too alike make the model overfit to them.

### القاعدة 19
Use role-based prompting — "You are a …" or "… like a …" — when the
answer must sound like a particular person or fit a particular audience:
a teacher for a given grade, a doctor, a lawyer, a chef, a coach, a
critic, a strategist, or a fictional voice. Put the role up front ("You
are a mechanic explaining…") or at the end ("…like an eighth-grade
teacher"), define the role precisely (not "a teacher" but "a second-grade
teacher"), set the scenario and the audience, and keep the same persona
across a chained conversation — reminding the model of its role if it
drifts. Remember the limits: the model imitates a role from patterns, it
does not possess the role's real judgement, and a role can carry the
persona's biases and stereotypes with it.

### القاعدة 20
Use chain-of-thought prompting — "think step by step", "show your work"
— for anything that must be reasoned through: maths word problems,
logic puzzles, multi-hop questions, planning and decisions. Ask for the
steps explicitly, structure the problem so the model walks through it in
order, and ask for the final answer separately after the steps. It
improves accuracy on hard tasks, but it is verbose, slower, costs more,
works best on large models, and a reasoning chain can look logical while
being wrong — so check the steps, not just the answer.

### القاعدة 21
Use self-consistency prompting for the tasks where being wrong is
expensive: hard maths and logic, or any answer you must trust. Ask the
model to solve the same problem several times along different reasoning
paths — optionally with a temperature setting to vary the paths (higher
temperature, more diversity) — and then take the most common final
answer. It is majority voting over reasoning, and it cuts hallucinations
that a single chain-of-thought run would miss. Its price is longer
prompts, slower runs and more compute, and it breaks down on ambiguous
tasks with no single right answer, where the most common answer may
simply be the most common mistake.

## Part 5 — Chaining and multimodal prompts (Chapters 12–13)

### القاعدة 22
Use prompt chaining when one prompt cannot hold the whole job: break the
task into subtasks, run them in order, and feed each output into the next
prompt. The book's working pattern is: brainstorm, pick the best idea and
outline it, draft section by section, then revise as an editor — and the
same shape fits data analysis (gather, extract, find trends, summarize),
problem-solving (clarify, generate options, weigh pros and cons, choose,
plan) and decisions (list factors, score them, decide). Start from a
clear end goal, work backwards to the steps, keep each step to one task,
format each step's output explicitly, and check each step before moving
on — an error in step one is inherited and amplified by every step after
it. Keep chains to six or eight steps at most, or the results drift.

### القاعدة 23
Use multimodal prompting — text plus files — whenever the task needs the
model to see, hear or read something words alone cannot carry: describe
a photo, compare two images, summarize a document, find trends in a
spreadsheet, turn a meeting recording into action items, fact-check a
video. Upload the file first, then name it clearly in the prompt and say
exactly what to do with it ("analyze the attached spreadsheet and
describe any positive or negative trends"). Ask focused questions about
one modality at a time, give the context the file belongs to, and watch
the limits: file-size caps, formats the model cannot read, blurry images,
text trapped inside images or PDFs, and the extra time large files cost.

## Part 6 — Evaluating and refining prompts (Chapters 14–15)

### القاعدة 24
Evaluate every prompt that matters, because a response can be accurate
and still fail: wrong level, wrong tone, wrong format, incomplete, or
irrelevant. Measure with quantitative metrics — accuracy, success rate,
consistency across reruns, response time, output length, how many
constraints were actually obeyed, tokens used — and qualitative ones —
relevance, completeness, coherence, clarity, conciseness, tone, formatting,
engagement, appropriateness, actionability, empathy, bias, trustworthiness,
creativity. Pick the metrics that fit the task; a chatbot and a content
generator are not judged by the same numbers.

### القاعدة 25
Evaluate simply and honestly: read the output yourself on a 1–5 scale per
metric and log it in a spreadsheet; run A/B tests changing exactly one
element at a time so you know which change caused the improvement; or ask
a model — even a different one — to rate the response on your chosen
metrics. For professional work, add expert review, rule-based validation
against fixed criteria, and similarity scores against a reference answer
(BLEU, ROUGE, F1, BERTScore). Never confuse length with quality, never
overfit your evaluation to one test case, and always run a test more than
once — some variation is pure randomness.

### القاعدة 26
Refine by iterating, not by rewriting from scratch. The loop is four
steps: prompt, response, reflect, revise — and repeat. After each run ask
the fixed questions: was it accurate, complete, clear, correctly
formatted, pitched at the right level and audience, free of irrelevant
material? Then make one small change: reword to sharpen the focus, add
context, reframe the question, add or remove a constraint, or split a
task that confused the model into chained subtasks. Start simple and add
detail across runs; change one variable at a time or you will never know
what fixed it; and if you are stuck, ask the model itself to suggest
improvements to your prompt.

### القاعدة 27
Guard the iteration loop against its own traps. Changing several things
at once hides the cause; revising without a goal is motion without
progress; long loops drift away from the original intent as the model
"forgets" early instructions — prevent that by periodically restating the
key context and constraints; and bias in an early prompt or answer gets
reinforced on every later run, like an echo chamber. When a prompt still
fails after several careful revisions, the fix is usually a different
strategy, not a fifth tweak of the same one.

## Part 7 — Prompting for writing and productivity (Chapters 16–17)

### القاعدة 28
Prompt for writing by naming the writing parameters that matter for that
kind of piece: task, topic, style/tone, structure and headings, length,
audience, reading level, key concepts, perspective, characters and plot
for fiction, role/persona, output format, research requirements, context
and constraints. Separate the sections of a long writing prompt with
dashes, hashes or headings so the model can see the parts. Use AI for
outlines and first drafts and ideas, but keep the actual writing in human
hands where it counts — if the model does all the writing, you are
prompting, not writing.

### القاعدة 29
Prompt for productivity with three principles and nothing else at the
centre: clarity, context, constraints. Treat the model as a capable junior
assistant and give it the instructions you would give a human doing the
job — the task, the topic, the goal, the milestones and dependencies, the
audience, the output format — and the boundaries that keep it on track,
such as "do not include closeout merchandise" or "avoid ideas outside
the project scope". Constraints are what turn a flood of generic
suggestions into a short list of usable ones. The same three principles
cover emails and memos, marketing copy, project plans, lesson plans,
data analysis and decisions.

## Part 8 — Prompting for images, video and music (Chapters 18–20)

### القاعدة 30
Prompt for images by describing the whole picture, not just the subject:
medium (photograph, oil painting, watercolour, digital art), style
(realistic, impressionistic, cartoonish), subject and its details
(clothing, textures, expression), other objects, setting, lighting
(soft morning light, neon glow, candlelit), colour palette, mood,
composition (framing, angle, depth of field), aspect ratio and
resolution. Replace empty adjectives with concrete ones — not "a
beautiful dog" but "a fluffy golden retriever puppy" — add motion and
emotion ("children chasing each other", "a couple looking lovingly"),
name a real place or a style to emulate when it helps, and use the
photographer's vocabulary (8K, macro shot, wide angle, cinematic
lighting, bokeh). Try several tools and remix the near-misses; no single
generator is best at everything, and most still struggle to render text
inside an image.

### القاعدة 31
Prompt for video by thinking like a director: subject and scene, setting,
characters and what they look like and want, the action (one simple action
per clip), camera motion (static, pan, zoom, tracking), genre, visual
style, mood, lighting, colour grading, audio (narration, dialogue,
soundtrack — only if the tool makes sound), aspect ratio, resolution,
frame rate and length. Put the technical specs in a separate sentence
from the scene description, keep the story simple because most tools make
only 6–12 second silent clips, and iterate — video prompts need several
runs. Expect the known failures and prompt against them: faces and hands
that change frame to frame, impossible physics, missing gravity, unreadable
text, mismatched sound, and the default bias that leaves characters white
and male unless you specify otherwise. Use negative prompts ("–no
paintings") where the tool supports them.

### القاعدة 32
Prompt for music by naming the musical parameters the way a musician
would: title, topic, audience, genre, style within the genre, song type
(ballad, anthem, love song), mood, rhythm and groove, tempo in BPM, dynamics,
time signature, key, melodic range, harmonic quality, song structure
(verse-chorus-verse, 12-bar blues), instrumentation, singer (male/female,
voice quality), length, and a reference artist or era when the tool allows
it. Write the lyrics yourself or in a text model and paste them into the
music tool's lyric editor, marking sections with [Verse] and [Chorus].
And keep the ethics in view: do not present an AI-generated band, voice
or song as a real artist, and do not use cheap machine music to quietly
replace working musicians without saying so.

## Part 9 — Advanced techniques (Chapter 21)

### القاعدة 33
Reach for the advanced techniques when the six basic strategies stop
being enough. Structure a long prompt with headings, bullet lists, tables
and delimiters (TASK / CONTEXT / OUTPUT FORMAT) so the model can see the
parts; decompose a complex task into substeps instead of one giant
instruction; use meta prompting to set the rules of engagement (role,
style, process, self-check) rather than only the task; grow
chain-of-thought into tree-of-thought by asking for three approaches,
evaluating them and pursuing the best; generate knowledge first and then
use it, so the model reasons from stated facts instead of guessing; and
use reflexion — ask the model to critique its own answer, name what went
wrong, and try again with the lesson learned. Keep a shared prompt
library and consistent roles and context when a team prompts together,
so nobody reinvents the same prompt twice.

## Part 10 — Responsibility, troubleshooting, and the future (Chapters 22–24)

### القاعدة 34
Prompt responsibly, because the prompt is where bias, ethics and legal
risk enter. Bias lives in training data and in your own wording: a
businessperson prompt defaults to a white man, a prompt that presumes its
conclusion ("explain why renewable energy is a failed experiment") only
ever returns its own opinion, and a stereotyped role ("a female nurse")
bakes the stereotype into the answer. Counter it with neutral, inclusive
wording, by asking for pros and cons and multiple sides, by explicitly
requesting diverse people in images, by checking examples for stereotypes
before using them, and by reading the output for bias and rerunning it
when you find any. Never put private or confidential information into a
prompt, never ask for illegal, violent, hateful or defamatory content,
never copy copyrighted characters or works (referencing is not copying),
and never present AI output as your own work or as real — label it
generated, and fact-check it before you use it.

### القاعدة 35
Troubleshoot a failing prompt by diagnosing the symptom first, then
changing one thing. The book's failure catalogue is: too vague, too broad
or open-ended, too ambiguous (including a dangling "it" the model cannot
resolve), missing context, contradictory ("highly detailed but short"),
leading or biased, unrealistic (asking for the unknowable), too complex,
or poorly structured with bad grammar. The repair loop is: recognize the
problem, identify which element is at fault, change exactly that one
element, rerun, evaluate — and repeat. Sometimes the repair is subtraction:
a shorter, simpler prompt beats a longer one. And the cheapest prevention
is a library of your own prompts that worked, with notes on why.

### القاعدة 36
Treat prompt engineering as a skill that will change shape, not disappear.
Models will get smarter, faster, cheaper and more specialized; prompts
will increasingly be generated and personalized by AI itself, refined
continuously from your past interactions, and eventually the interaction
may become a dialogue where intent needs no formal prompt at all. None
of that removes the need for the judgement in this lesson: knowing what
you want, saying it precisely, checking the result, and staying
responsible for it. The craft moves from writing prompts to directing a
thinking partner — and the director still needs to know the anatomy of a
good instruction.

---

## التمارين

### التمرين 1
Take the vague prompt "tell me about bats" and rewrite it three times
for three different audiences (a grade-school report, a social-media post,
a scientific paper), each time naming task, format, topic, tone, context
and requirements. Compare the three rewrites and mark which component
changed the result most.

### التمرين 2
Build a prompt for a 500-word article about local recycling resources for
a neighbourhood newspaper at an 8th-grade reading level, using the six
components of Rule 6. Then delete the output specification (format and
length) and describe, in one paragraph, what the model would be free to
guess — and why that guess would probably be wrong.

### التمرين 3
Write a zero-shot prompt, a one-shot prompt and a few-shot prompt for the
same task: classifying short movie reviews as POSITIVE, NEUTRAL or
NEGATIVE. For the one-shot version use one example; for the few-shot
version use three input/output pairs with a shared label format. Explain
in two sentences when you would actually pay the extra cost of the
few-shot version.

### التمرين 4
Write a role-based prompt that asks the model to explain photosynthesis
like a high-school biology teacher to 15-year-olds, then rewrite the same
task as a role-based prompt for a research scientist writing for peers.
List three concrete differences between the two outputs you would expect
(vocabulary, depth, examples) and one bias risk in the teacher version.

### التمرين 5
Solve this with a chain-of-thought prompt, then with a self-consistency
prompt: "A farmer has chickens and cows. In total there are 30 heads and
100 legs. How many chickens and how many cows are there?" Write the exact
wording of both prompts, then check the chain-of-thought steps by hand
and note whether the majority answer from the self-consistency version
matches your hand calculation (20 chickens, 10 cows).

### التمرين 6
Design a four-step prompt chain that turns a raw idea ("a blog about
adopting a pet") into a finished post: brainstorm, outline, draft one
section, revise. Write each prompt so that the output of step N is the
explicit input of step N+1, and add one checkpoint question you would ask
yourself after step 2 before continuing.

### التمرين 7
Write a multimodal prompt for a spreadsheet of last year's sales by
salesperson, region and product line: state the file, the task, the
constraints (which slice of the data), the audience (upper management) and
the output format (one-page executive summary with areas of opportunity).
Then write the same request as a text-only prompt and explain what is
lost without the file.

### التمرين 8
Score a prompt you wrote recently with the book's metrics: pick two
quantitative metrics (accuracy, constraint satisfaction) and three
qualitative ones (relevance, completeness, tone) and rate each 1–5. Then
run an A/B test: change exactly one element (for example, add a role)
and re-score. Record which single change moved the total most.

### التمرين 9
Write one complete image-generation prompt for a photorealistic portrait
using at least eight parameters from Rule 30 (medium, style, subject,
details, setting, lighting, palette, mood, composition, aspect ratio).
Then write the matching video-generation prompt for a 10-second 9:16
clip of the same subject, adding camera motion, action and audio — and
list the three failures from Rule 31 you would check for first in the
video result.

### التمرين 10
Take the biased prompt "explain why younger employees are more innovative
than older ones" and rewrite it three ways: (a) neutral and two-sided
("list the pros and cons…"), (b) explicitly asking for evidence on both
sides, (c) with an added instruction to avoid age bias. Then write a
one-paragraph responsible-use note for the output, stating what you would
check before publishing it and how you would label AI-generated content.

---

## قواعد مقترحة للمخرج (Director rules proposed)

The Living Pen Director (`pen_director.py`) writes image-generation
prompts and critiques them. These rules from this lesson map directly onto
that job:

1. **Rule:** "Every Director prompt must name the six anatomy elements
   of the book: task, format, topic, tone, context and requirements —
   a prompt missing any element is incomplete."
   **Critique check:** the prompt contains a task verb, a format token
   (photorealistic / painting / illustration / 9:16 / aspect ratio), a
   specific topic, a tone word, and a context or requirement clause;
   fail naming the first missing element.

2. **Rule:** "For image prompts, replace empty adjectives with concrete
   ones: never use 'beautiful', 'wonderful' or 'nice' as the only
   descriptor of a subject — name age, clothing, expression, setting and
   lighting instead."
   **Critique check:** the prompt contains no bare empty adjective
   ("beautiful", "wonderful", "nice", "pretty") without a concrete
   descriptor attached to the same subject; fail if an empty adjective
   stands alone.

3. **Rule:** "A Director image prompt must name medium, style, subject,
   setting, lighting and composition — at least six of the book's image
   parameters — before it is accepted."
   **Critique check:** count how many of the parameter families
   (medium, style, subject detail, setting, lighting, palette, mood,
   composition, aspect ratio) appear in the prompt; fail if fewer than
   six are present.

4. **Rule:** "A Director video/scene prompt must name one simple action,
   one camera motion and the technical specs (aspect ratio, resolution,
   frame rate, length) in a separate sentence from the scene description."
   **Critique check:** the prompt contains a camera-motion token
   (pan, zoom, tracking, static, dolly, crane), an action verb for the
   subject, and a technical-spec token (9:16, 1080p, 24 fps, seconds);
   fail if any of the three is missing.

5. **Rule:** "Director prompts must not carry a leading or stereotyped
   presumption: no role or description that assumes a gender, race or
   age for a profession, and no instruction that presumes the conclusion
   of the scene."
   **Critique check:** the prompt contains no stereotyped role pairing
   (e.g. "female nurse", "male CEO" used as a default) and no
   conclusion-presuming phrasing; fail and name the phrase.

6. **Rule:** "When a Director prompt is revised, change one element at
   a time and re-check: never rewrite the whole prompt in one revision
   pass."
   **Critique check:** a revision must list the single element changed
   (e.g. lighting only) and keep all other elements identical; fail a
   revision that changes two or more elements at once.

---

## القدرة المدمجة (Integrated capability — proposal, NOT yet applied)

**Target file:** `engine/pen_director.py` (Living Pen engine, Director mode
— `direct()` / `critique()`).

**New rule to add to the Director registry (exact text):**

> "DIRECTOR-RULE-PROMPT-ANATOMY-6: Build every image-generation prompt
> from the six anatomy elements — task, format, topic, tone, context,
> requirements. Name the medium, the style, the subject with concrete
> details (age, clothing, expression), the setting, the lighting and the
> composition (framing, angle, depth of field). Use concrete adjectives
> only — never a bare 'beautiful', 'nice' or 'wonderful'. State the
> aspect ratio explicitly (9:16 vertical unless stated otherwise) and put
> at most one negative constraint in the prompt. For a scene/video
> prompt, add one simple action and one camera motion in a separate
> sentence from the scene description."

**Critique check to add (exact behaviour):** in `critique()`, after the
existing checks, add a check named `prompt_anatomy_6` that (a) verifies
the prompt contains a task verb and a format token, (b) counts the image
parameter families present (medium, style, subject detail, setting,
lighting, palette, mood, composition, aspect ratio) and fails if fewer
than six are present, (c) fails if a bare empty adjective ("beautiful",
"wonderful", "nice", "pretty") appears without a concrete descriptor on
the same subject, (d) fails if no aspect-ratio token is present, and (e)
fails if more than one negative constraint ("no …", "without …", "avoid
…") is present. The check returns a violation message naming the first
missing element or the offending phrase so `direct()` can revise the
prompt.

**Test that proves it (to be added in the engine test suite):**

- `test_director_prompt_anatomy_6_complete()` — calls `direct()` on a
  simple request ("a girl with a long braid standing in the rain") and
  asserts the returned prompt (1) names a task verb and a format token,
  (2) contains at least six image-parameter families, (3) contains an
  aspect-ratio token ("9:16"), and (4) contains no bare empty adjective.
- `test_critique_rejects_prompt_missing_lighting_and_composition()` —
  calls `critique()` on a prompt that names subject and setting only
  ("a photorealistic cat on a bed") and asserts it reports a
  `prompt_anatomy_6` violation naming the missing parameter families.
- `test_critique_rejects_bare_beautiful()` — calls `critique()` on a
  prompt containing "a beautiful girl" with no concrete descriptors and
  asserts it reports a `prompt_anatomy_6` violation for the empty
  adjective.
- `test_critique_rejects_two_negative_constraints()` — calls `critique()`
  on a prompt containing two negative constraints ("no rain", "without
  text") and asserts it reports a `prompt_anatomy_6` violation.

**Why this is the right integration:** the book's single most reusable
teaching for the Director is its prompt anatomy (Chapter 3) plus its
image-parameter table (Chapter 18) — together they turn "write a good
image prompt" from taste into a checklist the engine can enforce on
every generation. Encoding that as one registry rule plus one critique
check turns the whole lesson into a capability the Pen applies on every
image prompt, instead of leaving it as text in a lesson file.

---

## Honesty Note

- **What was read:** the complete text of *AI Prompt Engineering:
  Absolute Beginner's Guide* (Michael Miller, Pearson, 2026) as served
  on Scribd document 1054022129 — all 14,996 lines of the fetched text,
  lines 0–14993, read in 32 sequential `browser.open` passes over the
  same document page (0–580, 580–1055, 1055–1505, 1505–1962, 1962–2432,
  2432–2902, 2902–3404, 3404–3902, 3902–4364, 4364–4814, 4814–5268,
  5268–5712, 5712–6165, 6165–6616, 6616–7076, 7076–7574, 7574–8032,
  8032–8492, 8492–8947, 8947–9409, 9409–9882, 9882–10316, 10316–10743,
  10743–11178, 11178–11616, 11616–12056, 12056–12478, 12478–12898,
  12898–13330, 13330–13790, 13790–14379, 14379–14993). Coverage: front
  matter and copyright, contents at a glance and full table of contents,
  About the Author, Introduction, all 24 chapters (1 Generative AI,
  2 What Prompt Engineering Is, 3 Anatomy of a Perfect Prompt, 4 Defining
  Output, 5 Comparing Strategies, 6 Zero-Shot, 7 One-Shot, 8 Few-Shot,
  9 Role-Based, 10 Chain-of-Thought, 11 Self-Consistency, 12 Prompt
  Chaining, 13 Multimodal Prompts, 14 Evaluating Prompt Performance,
  15 Refining Your Prompts, 16 Prompting for Writing, 17 Prompting for
  Productivity, 18 Prompting for Image Generation, 19 Prompting for
  Video Generation, 20 Prompting for Music Generation, 21 Advanced
  Strategies and Tools, 22 Prompting Responsibly, 23 Troubleshooting,
  24 Future Directions), Appendix A prompt templates (all categories,
  art through writing), and the full Index (A–Z).
- **What was NOT read:** nothing of substance. The Scribd rendering
  replaces hyperlinks with "[Link]" placeholders and the book's figures
  (screenshots of ChatGPT, Gemini, Midjourney outputs, etc.) are
  described in captions but their images were not viewed; no rule in
  this lesson depends on those images. The final 3 lines of the document
  (14993–14996) are the trailing tail of the index and add no content.
  The book's print page count is not stated in the Scribd rendering; the
  index's highest page reference is 239, so the book is about 240 print
  pages (the task's "24 chapters" figure is confirmed; the page count was
  never confirmed and is not asserted as exact).
- **No 429 / no block:** the document fetched cleanly on every pass; no
  rate-limit error occurred at any point.
- **Originality:** all rules, exercises and code in this lesson are
  written in my own words. Short functional phrases from the book (e.g.
  "think step by step", "garbage in, garbage out", the six component
  names task/format/topic/tone/context/requirements, the strategy names,
  and the farmer/chickens-and-cows problem used in Exercise 5) are facts
  and short phrases reused as the lesson's subject matter, not copied
  passages. No paragraph of the book is reproduced.
- **Counts:** 36 numbered rules, 10 exercises, demo executed with exit 0,
  2 figures generated by the demo code.
