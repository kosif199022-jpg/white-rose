# ChatGPT & Midjourney Prompting Guide (Colt Steele) — Lesson

**Source book:** *ChatGPT & Midjourney Prompting Guide — The Ultimate
Guide to ChatGPT and Midjourney* (Colt Steele). A short reference-sheet
style guide, not a long textbook: the text served by Scribd is 339 lines
in total (see Honesty Note).
**Read from:** Scribd document 699128140, full served text, lines 0–339.
**What this lesson teaches:** the vocabulary of ChatGPT (tokens, context,
hallucination, cutoff, embeddings), Steele's four-ingredient recipe for a
good prompt (initial context + instructions + input data + constraints and
format), n-shot prompting (zero-, one- and few-shot), six working
techniques (incremental prompting, self-criticism, chain of thought,
multiple perspectives, asking the model to write its own prompt, and
citations against hallucination), how to use ChatGPT for coding, and the
four advanced API parameters (temperature, top-p, frequency penalty,
presence penalty). Every rule below is written in my own words from what
the guide actually teaches; no passage of the guide is copied.

**Important scope note:** despite the title, the text Scribd serves for
this document contains **no Midjourney section** — every page is about
ChatGPT. Part 7 of this lesson therefore does not pretend to quote
Midjourney material from the book: it transfers Steele's four-ingredient
framework to image prompting and marks that transfer explicitly as an
application, not as book content. See the Honesty Note.

**Companion code:** `demo.py` in this folder — builds prompts from
Steele's four ingredients, scores any prompt against a checklist drawn
from this lesson, builds zero-/one-/few-shot sentiment prompts, picks the
n-shot level for a task, returns the book's parameter presets, and
supplies the five recommended coding phrasings. Run it with the teach
venv; it exits 0.

**Figures:** `four_ingredients.png` (Steele's four ingredients in order,
with what each one does), `parameters.png` (the four advanced parameters
and what each one controls).

---

## Part 1 — The vocabulary: how ChatGPT works (Key Terms)

### القاعدة 1
Remember what GPT is: a Generative Pretrained Transformer that works by
predicting the next word in a sequence. A prompt is therefore not a
question you ask a database — it is the beginning of a sequence the
model continues. The words you choose are the model's raw material: a
prompt that starts like a story gets a story-like continuation, and a
prompt that starts like a list gets a list. Write the opening of the
sequence you actually want completed.

### القاعدة 2
Count in tokens, not words. A token is a unit of information — usually
a word or part of a word, and punctuation marks and spaces count too.
Two prompts that look the same length in words can cost very different
amounts of tokens, so a prompt stuffed with repetition, filler and
redundant examples is not just untidy, it is expensive. Keep the prompt
lean: every token should earn its place.

### القاعدة 3
Respect the token limit, because input and output share one budget.
The guide names the 4096-token limit of GPT-3.5: the maximum number of
tokens, input plus output together, that the model can handle in a single
sequence. A very long input leaves almost no room for the answer, and a
very long requested answer leaves almost no room for the input. When a
response gets cut off mid-sentence, the first suspect is a budget that
ran out — shorten the input, or ask for a shorter output, or split the
job.

### القاعدة 4
Treat context as the steering wheel. Context is the preceding series of
tokens the model uses as a reference to predict the next word, so
everything already said in the conversation shapes everything that
follows. That is why a role set early, a definition given once, or an
example shown at the start keeps influencing later answers — and why a
sloppy early message can poison a whole session. Put the important
context first, and restate it when the conversation has drifted.

### القاعدة 5
Expect hallucination and plan for it. A hallucination is output
unrelated to the input or to the model's pretrained knowledge — the model
inventing details nobody asked for and that are not true, and stating
them as if they were facts. Never treat a confident answer as a verified
one. The guide's remedy is direct: ask for citations or references with
any facts the model provides ("include citations with any facts you
provide"), and check anything that matters against a real source.

### القاعدة 6
Do not build a workflow on jailbreaks. A jailbreak is a strategy for
making the model output information beyond its trained restrictions —
details past its training cutoff, or content against its ethical
guidelines. The guide defines the term; the lesson to take from it is
that jailbreaks are fragile tricks, not techniques: they break without
warning, they differ between model versions, and a prompt that depends
on one will fail the moment the model is updated. Build on the four
ingredients and the n-shot techniques instead.

### القاعدة 7
Remember the training cutoff. The cutoff is the end date of the data
used to train the model, and the model's knowledge stops there. Do not
ask for events, prices, versions or developments after that date and
then blame the model for inventing them — a question past the cutoff can
only produce a guess or a hallucination. For anything recent, supply the
facts yourself as input data (Rule 11) instead of asking the model to
know them.

### القاعدة 8
Use the model's sense of meaning, not just its spelling. An embedding
is a representation of words or text as points in high-dimensional
space, learned during training, expressing semantic meaning and
relationships between words. In practice this means the model reacts to
what words *mean*, not only to the letters in them: synonyms steer it
in similar directions, and a word with the wrong connotation pulls the
answer off course even when it is technically correct. Choose words for
their meaning and associations — "tutor" and "drill sergeant" are both
teachers, but they point the model at very different answers.

## Part 2 — The four ingredients of a good prompt

### القاعدة 9
Build every prompt from the same four ingredients, in this order:
(1) initial context, (2) the instruction(s), (3) input data, (4)
constraints and format. A prompt that names all four leaves the model
almost nothing to guess; a prompt missing one hands the model a free
choice it will make badly. Check every prompt you send against the four
before you send it — the checklist in `demo.py` (`check_prompt()`)
automates exactly this test.

### القاعدة 10
Start with the initial context: tell the model which role it should
play, and distill the role into an "Act as..." phrase. The guide's
examples are a writing tutor who helps people improve spelling, writing
and tone; a tech-industry hiring expert who specializes in getting
clients jobs at FAANG companies; a Python code-reviewing assistant; a
hiring manager; a strict English tutor. A role is not decoration — it
sets the expertise, the vocabulary, the standard of correctness and the
attitude of everything that follows. Name the role in the first line,
and make it specific: "a Python code-reviewing assistant" beats "an
assistant".

### القاعدة 11
State the instruction plainly: describe the actual task or question you
want help with, as a direct verb phrase. The guide's examples are
"respond to the following email", "translate this paragraph", "write a
cover letter for the following job description", "write a Javascript
function that generates random prime numbers". One instruction, one job:
the instruction is the contract, and a prompt with two competing
instructions ("summarize this and also rewrite it as a poem") is two
prompts pretending to be one. Split it, or pick one.

### القاعدة 12
Supply the input data the model needs, inside the prompt. If the task
needs material to work on, the model cannot invent it: paste the email
to answer ("respond to the following email: Dear So-and-so, ..."), the
paragraph to translate ("There once was a man from Nantucket"), or the
job description to write the cover letter for ("We're looking for
a..."). Mark the data clearly — with quotes, a code block, or a label
such as "Here is the article text:" — so the model can tell where your
instruction ends and the data begins. Data past the training cutoff
belongs here, not in the model's memory (Rule 7).

### القاعدة 13
Constrain the output, or the model will choose its own shape. A
constraint is a specific requirement: "summarize The Great Gatsby in
2–3 sentences", "as concisely as possible, describe Frodo's journey to
Gondor", "explain superconductivity in terms a 5th grader could
understand", "responding with only 'yes' or 'no', answer the following
questions". Notice that every one of these is measurable — a sentence
count, a reading level, a one-word answer. A constraint you cannot
check ("make it good", "be thorough") is not a constraint; replace it
with a number, a level, or a yes/no.

### القاعدة 14
Name the format separately from the content, because format is where
machine-readable output is won or lost. The guide's format examples
are: "print all Pokemon and their resistances in CSV format", "give me
a list of all Pokemon and their descendants as JSON", "generate a list
of all Poker hands formatted as a Markdown Table", and "fetch the
historic statistics for ___ plotted as a Histogram / Scatter Plot /
Bar Graph" (using Code Interpreter). Say the container (CSV, JSON,
Markdown table, chart type) in the prompt itself — never assume the
model will guess the format you need, and never ask for a chart in the
same breath as a paragraph of prose.

### القاعدة 15
Learn the four ingredients from the guide's complete worked examples,
because each one shows all four working together. To explain
microprocessors to a middle schooler in fewer than 200 characters: the
context is the audience (a middle schooler), the instruction is
"explain microprocessors", and the constraint is the character limit.
To run a front-end developer interview: the context is the interviewer
role, the instruction is to ask interview questions, and the constraint
is one question at a time, rating each answer 1–10 before asking the
next. To summarize news: the context is a news-article summarizer, the
instruction is to summarize the main points, the data is the article
text, and the constraints are a 2-sentence overview plus 4–6 bullet
points, no direct quotes, no more than 100 words. To write a blog post
arguing that live coding interviews are a terrible way to assess
developers: the context is the position (why they are terrible), the
instruction is to write a 3-paragraph post, and the format is Markdown
with key sentences bolded. Copy the shape of these examples, not their
topics: context, instruction, data, constraints — in that order, every
time.

## Part 3 — N-shot prompting

### القاعدة 16
Use zero-shot prompting — no examples at all — for a task the
instruction alone can carry. The guide's zero-shot example is a bare
instruction: "Classify the sentiment in the following tweet: 'I've
never seen Vini THIS frustrated...'" Zero-shot is the fastest and
cheapest form, and it works when the task is familiar and the labels are
obvious. Its weakness is exactly its spareness: with no example to show
the format, the model may answer in a paragraph when you wanted one
word, or invent its own label set. Use it for simple, well-specified
tasks — and add an example the moment the output format matters.

### القاعدة 17
Use one-shot prompting — exactly one example — when a single
input/output pair is enough to pin the format down. The guide's
one-shot example sets the role ("You are a sentiment analysis
assistant. Given a tweet, respond with the overall sentiment of that
tweet."), then shows one pair — Input: "Arsenal completely gave up on
winning the league this year", Output: Negative — and then gives the new
input ("At least I'm looking forward to next season. Come on Arsenal!")
for the model to classify. One example teaches the label vocabulary
(Positive / Negative), the one-word answer shape, and the tone, all at
once. Pick an example that is representative and correctly labelled:
the model will copy its format faithfully, including its mistakes.

### القاعدة 18
Use few-shot prompting — several examples — when the job is a pattern
to learn, not a single format to copy. The guide's few-shot example is
a long, demanding brief: act as an expert web-development instructor,
course creator and blog writer; create a blog post on preparing for
coding interviews; follow the instructions very carefully and do not
deviate; reason step by step about each decision; write an engaging
professional title for entry-level developers and bootcamp graduates;
write a 100–150 word abstract in two paragraphs (first: why the post
matters, second: what it covers); give 3 key takeaways; use a credible,
professional, accessible voice like DataCamp or McKinsey; then write the
entire post. The lesson is that a few-shot prompt is itself a small
specification document: numbered steps, exact numbers, a named audience,
a named voice to imitate. Use few-shot when the output has many moving
parts; do not use it for a one-line answer, where it only burns tokens.

### القاعدة 19
Choose the number of shots by the job, not by habit. Zero-shot when
the instruction is complete and the format is obvious; one-shot when
the format or label set needs showing once; few-shot when the task is a
multi-part pattern (a blog post with a title, an abstract and
takeaways) or a house style the model has never seen. Every example
costs tokens and attention — an example that teaches nothing the
instruction already says is pure cost, and examples that contradict
each other teach the model to be inconsistent. Start at zero, and add
shots only until the output shape is stable.

## Part 4 — Six working techniques

### القاعدة 20
Use incremental prompting for anything complex: rather than writing a
single complex prompt, write multiple smaller prompts and run them
individually in sequential order. The guide singles out code-related
prompts for this, and the reason generalizes: a giant prompt forces the
model to plan, write and check everything at once, while small steps
let you see each intermediate result, correct it, and feed the corrected
version into the next step. If a prompt has more than one "and then",
split it.

### القاعدة 21
Use self-criticism: ask the model to criticize its own output. The
guide's phrasings are "How can you improve this?" and "Can you improve
the blog post?" A first draft is rarely the best draft, and the model
can often spot its own vagueness, repetition or missing points when
asked directly — but only if you ask. Make self-criticism a fixed step:
first draft, then "how can you improve this?", then a revised draft.
Do not accept the first answer as the final answer on anything that
matters.

### القاعدة 22
Use chain-of-thought reasoning for anything that must be worked out,
not just stated. The guide's instruction is two words: "Think step by
step." Asking for the reasoning before the answer makes the model show
its working, which makes errors visible and checkable — and a chain you
can read is a chain you can correct. Put the instruction in the prompt
itself ("explain your reasoning step-by-step"), and ask for the final
answer after the steps, not before them.

### القاعدة 23
Ask for multiple perspectives when a single view would be too narrow.
The guide's examples are "from the perspective of [a] medieval
peasant" and "from the perspective of a college student". The same
question answered from two different lives is two different answers,
and comparing them exposes assumptions a single answer hides. Use this
for explanations, arguments, stories and decisions — anywhere the
answer depends on who is speaking — and name the perspectives
concretely, not "different perspectives" in the abstract.

### القاعدة 24
Ask ChatGPT to write its own prompt. The guide's phrasing is "Help me
craft a GPT prompt for..." — a meta-prompt that turns the model into
your prompting assistant. It is the fastest way to learn prompting:
describe the job in plain words, let the model propose a structured
prompt (often with the four ingredients already in place), then edit
its proposal with the rules of this lesson before you use it. The
model's draft is a starting point, not a finished prompt — check it
against the four ingredients and add the constraints it forgot.

## Part 5 — Coding with ChatGPT

### القاعدة 25
Use ChatGPT for code generation at the size of a self-contained
snippet: API calls, simple algorithms, unit tests, boilerplate. A
function, a test, a call to an unfamiliar API — these are the jobs the
model does well, because each one has a clear input, a clear output,
and a pattern the model has seen a thousand times. Ask for one snippet
per prompt, and say the language, the inputs and the expected output in
the instruction. A snippet you can read in full is a snippet you can
trust; a wall of code you cannot read is a liability.

### القاعدة 26
Ask for annotation and explanation, not just code. The guide's advice
is to explicitly request that the model annotate your code — comments
that enhance readability and future maintenance — and, when you ask for
an algorithm, to ask not only for the algorithm itself but for a
step-by-step clarification of how it works. Code you do not understand
is code you cannot debug, so the explanation is part of the deliverable:
"generate the function, annotate every non-obvious line, and explain
how it works step by step."

### القاعدة 27
Use ChatGPT to refine code you already have: ask it to simplify,
deduplicate or optimize what you wrote. Refinement is a different job
from generation — the input data is your existing code, and the
instruction is the specific improvement ("simplify this", "remove the
duplication", "make this faster"). Give it the code, name the one
improvement you want, and check the result by running it: a refactor
that changes behaviour is a bug, not an improvement.

### القاعدة 28
Ask for the small professional habits, too: naming conventions and
language idioms. Seek the model's recommendations for naming variables
and functions, adhering to best practices for code clarity, and use it
to learn language-specific idioms and practices — the way experienced
programmers in that language actually write. These are cheap asks with
a high return: a well-named function is easier to read, and an idiomatic
solution is easier for the next programmer (or the next model) to work
with. Ask for error handling in the same spirit: request strategies to
manage potential errors and exceptions, so the code is robust instead
of merely working on the happy path.

### القاعدة 29
Know the limits, and use the five recommended phrasings. Writing code
is complex, and the guide is blunt about the weakness: GPT struggles
with the generation of larger applications, complex interdependencies,
and software popularized or updated after its training cutoff date. So
do not ask for a whole application in one prompt — ask for the pieces,
incrementally (Rule 20). The guide's recommended usage is five exact
patterns, and they are worth keeping as templates: "Generate a function
to perform [task]." / "Identify the errors in this code snippet..." /
"What does this error mean?" / "Suggest enhancements for this
algorithm." / "Convert this Python code to Scala." Each one is a single
job with a clear input and a checkable output — the shape every coding
prompt should have.

## Part 6 — Advanced parameters (Playground / API)

### القاعدة 30
Control randomness with temperature: it ranges from 0 to 2 and defaults
to 1. Higher values make the output more random; lower values make it
more deterministic. Use a low temperature (near 0) when there is one
right answer — facts, code, classification — and a higher temperature
when you want variety and surprise — brainstorming, stories, slogans.
Temperature is a dial, not a virtue: the same prompt at temperature 0
and at temperature 1.5 is two different tools, so set it deliberately
for the job instead of leaving it at the default.

### القاعدة 31
Control randomness a second way with top-p (nucleus sampling): it
limits the set of words the model can choose from, and it defaults to
1, meaning 100% of the values are available. A lower value such as 0.2
means only the top 20% is available, and the output becomes more
predictable. Top-p and temperature both tune randomness, but they are
not the same knob: temperature reshapes the probabilities, top-p cuts
off the tail of unlikely words entirely. As a rule of thumb, adjust one
of them, not both at once — changing two randomness knobs together
makes the effect impossible to predict or reproduce.

### القاعدة 32
Fight repetition with the frequency penalty: it decreases the model's
likelihood of repeating output verbatim by penalizing words based on how
frequently they have already appeared in the text so far. To reduce
repetitive samples, use a penalty from 0.1 to 1. A negative value does
the opposite — it induces more repetition, which is a rare use case
(deliberate refrains, repeated slogans). When the model keeps saying
the same phrase in different words, the frequency penalty is the fix,
not a longer prompt.

### القاعدة 33
Fight sameness with the presence penalty: it decreases the model's
likelihood of repeating output verbatim by penalizing words based on
whether they have appeared in the text so far at all — a one-off
penalty per word, rather than proportional to frequency. To induce more
variation in your output, use a presence penalty from 0.1 to 1. The
difference from the frequency penalty matters: frequency penalty punishes
words the model leans on again and again; presence penalty punishes any
word once it has been used, pushing the model toward new vocabulary and
new ideas. Use presence penalty when the output feels stale and samey,
frequency penalty when it feels stuck on one phrase. Both knobs live in
the Playground and the API — in the plain chat interface you get the
same effects by wording the prompt ("use varied vocabulary", "do not
repeat the same phrase").

## Part 7 — Transferring the framework to Midjourney (application, not book text)

### القاعدة 34
Apply Steele's four ingredients to image prompts, even though the
book's served text never does. The transfer is direct: initial context
becomes the scene's role and setting ("a photorealistic portrait, in
the style of a studio photograph"); the instruction becomes the image
to make ("show a girl with a long brown braid in a burgundy coat and
red boots standing in the rain"); the input data becomes the subject
details (age, clothing, expression, objects, place); and the
constraints and format become the technical spec (9:16 vertical,
--ar 9:16, lighting, colour palette, "no text"). An image prompt that
names all four is checkable in exactly the same way a ChatGPT prompt
is — and `check_prompt()` in `demo.py` scores it with the same four
checks. **Mark this honestly:** this rule is my application of the
book's framework to image generation, not something the book's text
states; the book's readable text contains no Midjourney material at
all (see Honesty Note).

---

## التمارين

### التمرين 1
Take the vague prompt "explain microprocessors" and rewrite it using
all four ingredients, following the guide's own worked example: a middle
schooler as the audience, fewer than 200 characters as the constraint.
Then write a second version for a different audience (a university
engineering student, 3 paragraphs) and list which ingredient changed
most between the two versions.

### التمرين 2
Work out a token budget by hand. A prompt of about 300 words plus a
1,000-word article pasted as input data, with an answer of about 500
words requested: roughly how many tokens is that in total (count about
4 characters per token as a rough guide), and how close does it come to
the 4,096-token limit the guide names for GPT-3.5? Then rewrite the
prompt so the total drops by a third, and say what you cut.

### التمرين 3
Build three sentiment prompts for the same task — classify short fan
tweets as Positive or Negative — in zero-shot, one-shot and few-shot
form, using the guide's Arsenal example as your one-shot pair ("Arsenal
completely gave up on winning the league this year" → Negative). Run
all three on the same five tweets (invent five short ones) and record
where the three versions disagree, and which version gave the most
consistent one-word answers.

### التمرين 4
Rebuild the guide's news-summarizer prompt from memory, then check it
against the book's specification: role (news article summarizer), 2
sentence overview, then 4–6 bullet points, no direct quotes, no more
than 100 words. Paste in a short real article (100–200 words), run the
prompt, and count: sentences in the overview, bullets, words in total,
and any direct quote that slipped in. Fix the prompt once, changing
only the constraint that failed.

### التمرين 5
Take a code job too big for one prompt — for example, "build a small
to-do list app with add, delete and save" — and split it into an
incremental sequence of five small prompts (data model, add function,
delete function, save/load, main loop). Write each prompt with its own
four ingredients, run them in order, and after each step write down
what you corrected before feeding the result into the next step.

### التمرين 6
Write a chain-of-thought prompt for a small reasoning problem ("A
library lends 3 books per member; 47 members borrowed books today and
12 books were returned; how many books are out?"), ask for step-by-step
reasoning and the final answer separately, then apply self-criticism:
"How can you improve this?" — and check whether the improved version
changes the answer or only the explanation. Record which step of the
reasoning, if any, was wrong.

### التمرين 7
Use the five recommended coding phrasings from Rule 29 on one real
snippet of your own code: (a) "Generate a function to perform [task]"
for a helper you need; (b) "Identify the errors in this code snippet"
on a buggy version; (c) "What does this error mean?" on a real error
message; (d) "Suggest enhancements for this algorithm"; (e) "Convert
this Python code to Scala" (or another language). For each one, write
down the input data you supplied and the one constraint you added, and
note which phrasing gave the most useful answer.

### التمرين 8
Choose parameter settings for three jobs and justify each choice from
Rules 30–33: (a) a factual summary of a contract, where a wrong word
is expensive; (b) ten slogan ideas for a new product, where variety is
the point; (c) a long story that keeps repeating the same phrase and
the same adjectives. For each job give a temperature, a top-p, a
frequency penalty and a presence penalty (with values inside the
ranges the guide states), and say which single knob you would change
first if the output disappointed you.

### التمرين 9
Test the hallucination defence. Ask the model for three facts about an
event after its training cutoff (for example, a 2026 sports result or a
new software release) without supplying any input data, and record what
it answers. Then ask again, this time supplying the facts as input data
and adding "include citations with any facts you provide". Compare the
two answers and write one paragraph on what changed — and what still
needs checking by hand.

### التمرين 10
Transfer the framework to an image prompt (application of Rule 34,
not book text). Write a Midjourney-style prompt for a portrait of the
two Living Pen characters — the girl with the long brown braid, burgundy
coat and red boots, and the boy with curly brown hair, black glasses,
maroon scarf and grey coat — naming all four ingredients: context
(photorealistic portrait, studio light), instruction (show both
characters together), input data (their exact clothing and features),
constraints and format (9:16 vertical, warm palette, no text). Then
delete the constraints and format, and describe in one paragraph what
an image generator would be free to guess — and why that guess would
probably be wrong.

---

## قواعد مقترحة للمخرج (Director rules proposed)

The Living Pen Director (`pen_director.py`) writes image-generation
prompts and critiques them. These rules from this lesson map directly
onto that job:

1. **Rule:** "Every Director prompt must carry Steele's four
   ingredients — initial context, instruction, input data, constraints
   and format — in that order."
   **Critique check:** the prompt names a role/context clause, an
   instruction verb, subject data, and a constraint/format token;
   fail naming the first missing ingredient.

2. **Rule:** "A Director prompt must name the output format in
   machine-usable terms: aspect ratio, style/medium, and at least one
   technical token (9:16, photorealistic, --ar)."
   **Critique check:** the prompt contains an aspect-ratio token and a
   medium/style token; fail if either is missing.

3. **Rule:** "A Director prompt must not be a bare instruction with no
   context: a prompt of only 'draw a girl' fails, because it carries no
   role, no data and no constraints."
   **Critique check:** the prompt contains at least one context token
   and at least one constraint token; fail naming which is absent.

4. **Rule:** "When a Director prompt is revised, change one ingredient
   at a time and re-check (incremental prompting, Rule 20): never
   rewrite all four ingredients in one revision pass."
   **Critique check:** a revision must list the single ingredient
   changed; fail a revision that changes two or more.

5. **Rule:** "A Director prompt must ask for citations of its own
   sources when it describes a real place, person or event — the
   hallucination defence (Rule 5) applies to image briefs too."
   **Critique check:** a prompt naming a real place/person/event must
   include a source or reference clause; fail if it asserts a real
   subject with no reference.

---

## القدرة المدمجة (Integrated capability — proposal, NOT yet applied)

**Target file:** `engine/pen_director.py` (Living Pen engine, Director
mode — `direct()` / `critique()`).

**New rule to add to the Director registry (exact text):**

> "DIRECTOR-RULE-STEELE-4-INGREDIENTS: Build every image-generation
> prompt from Steele's four ingredients, in order: (1) initial context —
> the role, medium and style (e.g. 'photorealistic portrait, studio
> light'); (2) instruction — the single image to make, starting with an
> action verb ('show', 'depict', 'paint'); (3) input data — the subject
> with concrete details (age, clothing, expression, objects, setting);
> (4) constraints and format — aspect ratio (9:16 vertical unless stated
> otherwise), lighting, colour palette, and at most one negative
> constraint ('no text'). A prompt missing any ingredient is incomplete
> and must be revised before it is accepted."

**Critique check to add (exact behaviour):** in `critique()`, after the
existing checks, add a check named `steele_four_ingredients` that (a)
verifies the prompt contains a context/medium token (photorealistic,
illustration, painting, oil, watercolour, digital art, cinematic,
studio), (b) verifies it contains an instruction verb (show, depict,
paint, create, generate, portrait of) in the first third of the prompt,
(c) verifies it contains subject data — at least three concrete detail
tokens (age, clothing item, colour, expression, object, setting word),
(d) verifies it contains a constraint/format token (an aspect-ratio
token such as 9:16, 16:9 or --ar, or a lighting/palette token), and (e)
fails if more than one negative constraint ('no …', 'without …',
'avoid …') is present. The check returns a violation message naming the
first missing ingredient so `direct()` can revise the prompt.

**Test that proves it (to be added in the engine test suite):**

- `test_director_prompt_has_four_ingredients()` — calls `direct()` on a
  simple request ("a girl with a long braid standing in the rain") and
  asserts the returned prompt (1) names a medium/context token, (2)
  contains an instruction verb, (3) contains at least three concrete
  subject details, and (4) contains an aspect-ratio token ("9:16").
- `test_critique_rejects_prompt_missing_constraints()` — calls
  `critique()` on a prompt with context, instruction and data but no
  constraint or format ("a photorealistic portrait of a girl with a
  long brown braid in a burgundy coat") and asserts it reports a
  `steele_four_ingredients` violation naming the missing ingredient
  (constraints/format).
- `test_critique_rejects_prompt_missing_context()` — calls `critique()`
  on a bare instruction ("draw a girl with a braid") and asserts it
  reports a `steele_four_ingredients` violation naming the missing
  ingredient (initial context).
- `test_critique_rejects_two_negative_constraints()` — calls
  `critique()` on a prompt containing two negative constraints ("no
  rain", "without text") and asserts it reports a
  `steele_four_ingredients` violation.

**Why this is the right integration:** Steele's four ingredients are
the book's central teaching and the one most directly enforceable: a
Director prompt is a prompt, and the same four-part anatomy that makes
a ChatGPT prompt complete makes an image prompt complete. Encoding it
as one registry rule plus one critique check turns the whole lesson
into a capability the Pen applies on every image prompt, instead of
leaving it as text in a lesson file.

---

## Honesty Note

- **What was read:** the complete text served by Scribd for *ChatGPT &
  Midjourney Prompting Guide* (Colt Steele), document 699128140 — all
  339 lines, lines 0–339, read in 2 sequential `browser.open` passes
  (0–339, then 339–339 confirming the end). Coverage: title and author
  line ("Colt Steele The Ultimate Guide to ChatGPT and Midjourney"),
  ChatGPT Key Terms (GPT, Token, Context, Hallucination, Jailbreaks,
  Token Limits, Training Cutoff, Embedding), 4 Ingredients to a Good
  Prompt (Initial Context, Instructions, Input Data, Constraints and
  Format) with complete examples, Prompting Techniques: N-Shot Prompting
  (Zero Shot, One Shot, Few Shot), Prompting Techniques (Incremental
  Prompting, Self-Criticism, Chain of Thought Reasoning, Ask for
  multiple perspectives, Ask ChatGPT to write its own prompt, Avoiding
  Hallucinations), Coding with ChatGPT (Code Generation, Code
  Annotation, Code Refinement, Comprehending Algorithms, Naming
  Conventions, Error Mitigation, Language Proficiency, Weaknesses,
  Recommended Usage), GPT Advanced Parameters (Temperature, Top P,
  Frequency Penalty, Presence Penalty), and the document's own
  "Additional Details" summary, which describes exactly this same
  content.
- **Identity check passed:** the page opened as Colt Steele's guide
  (title line: "Colt Steele The Ultimate Guide to ChatGPT and
  Midjourney"). The near-number document 699128227 flagged in the task
  was not opened and was not needed: 699128140 itself is the right book.
- **What was NOT read / the Midjourney gap:** the served text contains
  **no Midjourney section at all** — no Midjourney parameters, no
  image-prompt examples, nothing about --ar, --v, --style or image
  generation. The title promises Midjourney, and the footer on every
  page repeats "The Ultimate Guide to ChatGPT and Midjourney", but the
  readable text is ChatGPT-only; the Midjourney pages, if they exist in
  the PDF, are image-only slides with no text layer (or the document is
  a ChatGPT reference sheet carrying the combined title). Scribd's own
  "Additional Details" summary of the document likewise never mentions
  Midjourney. Part 7 (Rule 34) and Exercise 10 are therefore explicitly
  marked as my application of Steele's framework to image prompting,
  not as content of the book, and no Midjourney rule is presented as
  book content. The book's page count is not stated in the served text
  and is not asserted here.
- **What else was not read:** the guide's figures/screenshots, if any,
  were not viewed — the text layer carries no figure captions; no rule
  in this lesson depends on an image. The "fi" markers in the served
  text are PDF page-end artifacts, not content.
- **No 429 / no block:** the document fetched cleanly on both passes;
  no rate-limit error occurred.
- **Originality:** all rules, exercises and code in this lesson are
  written in my own words. Short functional phrases from the guide
  (e.g. "Think step by step", "Act as...", the four ingredient names,
  the parameter names and ranges, the five recommended coding
  phrasings, and the guide's own examples such as the Arsenal
  sentiment pair and the news-summarizer specification) are facts and
  short phrases reused as the lesson's subject matter, not copied
  passages. No paragraph of the guide is reproduced.
- **Counts:** 34 numbered rules, 10 exercises, demo executed with exit
  0, 2 figures generated by the demo code.
