# Google Prompt Engineering Guide — Lesson

**Source book:** *Prompt Engineering* (Google whitepaper), Lee Boonstra and
contributors, Google, February 2025. 68 pages.
**Read from:** Scribd document 846554774, full text (see Honesty Note).
**What this lesson teaches:** how to write prompts that reliably steer a
large language model — the prompt's anatomy, the sampling knobs that shape
its output, the main prompting techniques, and the working habits that turn
prompt-writing from guessing into an engineering discipline. Every rule
below is written in my own words from what the book actually teaches; no
passage of the book is copied.

**Companion code:** `demo.py` in this folder — builds prompts from their
components, scores any prompt against a checklist drawn from this lesson,
compares a vague prompt with its rewritten version, and suggests sampling
configs. Run it with the teach venv; it exits 0.

**Figures:** `prompt_anatomy.png` (the prompt's layered components),
`before_after.png` (checklist score of a vague prompt vs. its rewrite:
20 → 85).

---

## Part 1 — How a language model reads your prompt

### القاعدة 1
Treat the model as a next-token prediction engine, not as a mind reader.
It continues the text you give it with whatever tokens are most likely
given its training. Your job in a prompt is to set up the text so that the
most likely continuation is the answer you actually want.

### القاعدة 2
Prompt engineering is an iterative craft, not a one-shot spell. Expect to
rewrite, test, compare and document several versions before one lands in
production. A prompt that works once is a draft; a prompt that works
repeatedly, on varied inputs, is the finished product.

### القاعدة 3
Every prompt is judged by the same four forces: the model you chose, its
training data, its configuration settings, and your own word choice, style,
structure and context. When an output disappoints, change one force at a
time so you know which change fixed it.

### القاعدة 4
Match the prompt to the model. A prompt tuned for one model (Gemini, GPT,
Claude, Gemma, LLaMA) may need retuning for another, because each model
was trained differently and reacts differently to the same words. Re-test
your prompts whenever you switch models.

### القاعدة 5
Never set the token limit and then forget it. A low limit does not make
the model write concisely — it makes it stop mid-thought. If you need a
short answer, say so in the prompt itself ("in one paragraph", "in a
tweet-length message") as well as in the configuration.

### القاعدة 6
Remember that more output tokens cost more time, energy and money. Keep
the output as long as the task needs and no longer, and set a token limit
that fits the answer, especially for techniques like ReAct where the model
will otherwise keep emitting filler after the answer it already gave.

### القاعدة 7
Use temperature to control randomness deliberately: 0 means the most
probable token always wins (greedy decoding, near-deterministic); higher
values spread the choice over less likely tokens and make the output more
varied. Low temperature for facts, classification and code; high
temperature for brainstorming, stories and open-ended writing.

### القاعدة 8
Use top-K to cap the candidate pool: only the K most probable next tokens
may be chosen. Top-K of 1 is greedy decoding. A small K keeps output
restrained and factual; a large K lets in rarer, more surprising tokens.

### القاعدة 9
Use top-P (nucleus sampling) to cap the pool by cumulative probability:
take the most probable tokens until their probabilities add up to P.
P near 0 behaves like greedy decoding; P near 1 admits almost the whole
vocabulary. Prefer experimenting with top-K and top-P together rather than
assuming one is "the" randomness knob.

### القاعدة 10
Know how the knobs interact, because extreme settings cancel the others
out: temperature 0 makes top-K and top-P irrelevant; top-K 1 makes
temperature and top-P irrelevant; top-P 0 makes temperature and top-K
irrelevant. If changing a knob seems to do nothing, check whether another
setting has already made it meaningless.

### القاعدة 11
Start from the book's tested starting points, then tune: balanced work —
temperature 0.2, top-P 0.95, top-K 30; creative work — temperature 0.9,
top-P 0.99, top-K 40; restrained factual work — temperature 0.1, top-P
0.9, top-K 20; a task with one single correct answer — temperature 0.

### القاعدة 12
Watch for the repetition loop: when a response degenerates into the same
word, phrase or sentence structure repeated to the end of the window, the
sampling settings are usually at fault — too deterministic and the model
sticks to one path, too random and it stumbles back into a loop by chance.
Rebalance temperature, top-K and top-P instead of blaming the prompt text.

---

## Part 2 — The prompting techniques

### القاعدة 13
Start with zero-shot: a task description and nothing else. It is the
simplest test of whether the model already understands the task. If the
zero-shot answer is good enough, stop — examples cost tokens and can add
noise.

### القاعدة 14
When zero-shot fails, add examples — one-shot (a single example) or
few-shot (several). Examples teach the model the pattern, the structure
and the style you want, often more reliably than extra instructions do.

### القاعدة 15
Use three to five few-shot examples as the default, more for complex tasks
and fewer when the input window is tight. The count depends on task
complexity, example quality and the model's capability — it is a dial, not
a law.

### القاعدة 16
Choose examples that are relevant, diverse, high-quality and well written.
One small mistake in an example will be imitated faithfully, so proofread
examples harder than the rest of the prompt. Include edge cases — unusual
inputs the model must still handle — when the output has to be robust.

### القاعدة 17
Separate the three layers of a prompt by their job: the system prompt sets
the big picture (what the model is doing, and the rules for its output);
the contextual prompt supplies the facts of this one task; the role prompt
sets the voice, expertise and tone. They overlap, but each has a primary
purpose — keep them distinct so you can change one without breaking the
others.

### القاعدة 18
Use the system prompt to pin down the output shape. A line such as "only
return the label in uppercase" or a JSON schema can hold the output steady
even at a high temperature, because the model has an explicit format to
follow instead of inventing one.

### القاعدة 19
Ask for JSON (or another structured format) whenever the output will be
parsed by code. Structured output comes back in the same shape every time,
keeps the focus on the data you asked for, reduces hallucination by
forcing a structure, carries real data types, and can be sorted. Prefer
JSON for extraction, selection, parsing, ordering, ranking and
classification tasks.

### القاعدة 20
Give the model a role ("act as a travel guide", "act as a book editor")
when you need a consistent voice and a focused body of knowledge. A role
is a blueprint for tone, style and expertise; changing the role changes
the answer, so pick the role that matches the reader, not the writer.

### القاعدة 21
Name the style explicitly when tone matters. The book's working list —
confrontational, descriptive, direct, formal, humorous, influential,
informal, inspirational, persuasive — is a usable menu; pick one word
rather than describing a mood in a paragraph.

### القاعدة 22
Feed the model context, not just instructions. A line of background
("you are writing for a blog about retro 80's arcade games") lets the
model tailor its answer to the situation instead of answering in the
abstract. Context is the cheapest accuracy you can buy.

### القاعدة 23
Use step-back prompting for hard specific questions: first ask a general
question about the principles behind the task, then feed that general
answer into the prompt for the specific task. Activating the background
knowledge first makes the specific answer richer and less biased toward
surface details.

### القاعدة 24
Use chain of thought for any task that needs reasoning: ask the model to
think step by step before answering. The intermediate steps make the
answer more accurate, make mistakes findable, and make the prompt's
performance drift less between model versions. The cost is more output
tokens — budget for them.

### القاعدة 25
Put the reasoning before the answer, never after it. In chain of thought,
the final answer is predicted from the tokens of the reasoning that came
before it; an answer written first cannot benefit from reasoning that
hasn't happened yet.

### القاعدة 26
Combine chain of thought with few-shot examples for the hardest reasoning
tasks: show one worked example with its full reasoning trace, then ask the
new question with "let's think step by step". A worked trace teaches the
model how to reason, not just that it should.

### القاعدة 27
Use self-consistency when a single chain of thought might go wrong:
sample the same reasoning prompt several times at a high temperature,
extract the answer from each run, and take the majority answer. It gives
a rough sense of how likely an answer is to be right — at the price of
many more tokens, so reserve it for high-stakes answers.

### القاعدة 28
Use tree of thoughts when a problem needs exploration, not a single line
of reasoning: keep a tree of intermediate thoughts, branch into several
candidate paths, and compare them. One chain is a road; a tree is a map
of the roads you could have taken.

### القاعدة 29
Use ReAct (reason + act) when the answer needs facts the model does not
have: let the model alternate thinking, acting with a tool (search, code,
an API), and observing the result, in a loop until it can answer. Each
observation updates the next thought. Remember to resend the history, trim
the extra generated text, and cap the token limit so the loop stops.

### القاعدة 30
Use automatic prompt engineering to generate candidate prompts at scale:
ask a model to produce many phrasings of the same instruction, score each
candidate against a metric (BLEU, ROUGE, or your own task metric), keep the
best, tweak it, and repeat. A prompt that writes prompts is a legitimate
engineering tool, not a shortcut around testing.

---

## Part 3 — Prompting for code, and best practices

### القاعدة 31
When prompting for code, name the language, the inputs and the exact
behaviour — then read and test the code before trusting it. A model can
produce confident, documented code that is still wrong; run it on a small
test folder first, as the book does with its file-renaming script.

### القاعدة 32
Use the same prompt patterns for code work as for text: ask the model to
write code, to explain code line by line, to translate it to another
language, and to debug it from a pasted error message plus the code. For
debugging, paste the full traceback and ask what is wrong and how to
improve the code — the model often finds secondary bugs you did not ask
about.

### القاعدة 33
Design with simplicity: if the prompt confuses you, it will confuse the
model. Cut unnecessary information, use plain language, and rewrite a
wandering request into one direct instruction. Start the instruction with
an action verb — act, analyze, classify, compare, create, describe,
evaluate, extract, generate, identify, list, rank, recommend, return,
rewrite, sort, summarize, translate, write.

### القاعدة 34
Be specific about the output: name its length, its shape and its style.
"Generate a blog post about video game consoles" is a wish; "Generate a
3-paragraph blog post about the top 5 video game consoles, informative and
engaging, in a conversational style" is a specification the model can
actually hit.

### القاعدة 35
Prefer positive instructions over lists of constraints. Tell the model
what to do ("only discuss the console, the company, the year, and total
sales") instead of what not to do ("do not list video game names").
Instructions state the desired outcome; constraints leave the model
guessing what is allowed, and a long list of constraints can contradict
itself. Keep constraints for safety, strict formats, or a genuinely
necessary boundary.

### القاعدة 36
Treat prompt-writing as a documented, team discipline: keep a table of
every attempt (name and version, goal, model, temperature, token limit,
top-K, top-P, full prompt, output, OK / NOT OK / SOMETIMES OK, feedback),
save prompts in a file separate from code, re-test them when the model or
its configuration changes, and back the whole process with automated tests
and evaluation. A prompt without a record is a result you cannot reproduce.

---

## Extra working rules distilled from the book

(The 36 numbered rules above are the lesson's core; the practices below
are the same book's supporting habits, stated here so the demo's checklist
covers them.)

- **Variables:** put repeated values in `{variables}` (a city, a name, a
  date) and substitute them at run time, instead of hard-coding them into
  every prompt. One template, many inputs.
- **Input format experiments:** try the same task as a question, a
  statement and an instruction — the form changes the output. Pick the form
  that scores best and record it.
- **Classification few-shot order:** mix up the classes in few-shot
  examples for classification tasks (POSITIVE, NEGATIVE, NEUTRAL in varied
  order, about 6 examples to start). Ordered examples teach the model the
  order, not the classes.
- **Output format experiments:** for non-creative tasks, prefer a
  structured output format; JSON costs more tokens and can be truncated
  into invalid JSON by a token limit — keep a repair step (e.g. a JSON
  repair library) in the pipeline and leave headroom in the token limit.
- **Schemas for input too:** give structured input a JSON Schema so the
  model knows the fields, their types and their relationships — it focuses
  attention on the relevant fields and can even make the model time-aware
  through date fields.
- **CoT settings:** for chain of thought, set temperature to 0 (greedy
  decoding — reasoning usually has one right answer) and make sure the
  final answer is extractable, separate from the reasoning.
- **Model updates:** re-test prompts on every new model version and adjust
  to new capabilities; a prompt frozen in time silently rots.
- **Team experiments:** have several prompt engineers attempt the same
  task independently and compare — variance between attempts is information
  about which phrasings are fragile.

---

## Exercises

### التمرين 1
Take the vague prompt "Write about dogs" and rewrite it with a role, a
context, an action verb, a length and an output format. Score both versions
with `demo.py`'s `score_prompt` and report the two scores.

### التمرين 2
Write a zero-shot classification prompt (sentiment: POSITIVE / NEGATIVE /
NEUTRAL) with temperature 0.1 and a token limit of 5. Then convert it to a
few-shot prompt with 3 examples and one edge case (a review that mixes
praise and criticism). Note which version you would ship and why.

### التمرين 3
Pick one reasoning question (an age word-problem like the book's, or a
logic puzzle). Ask it plain, then ask it with "let's think step by step",
then ask it with a one-shot worked example. Compare the three answers and
write down which step, if any, went wrong in the plain version.

### التمرين 4
Run the same creative prompt at temperature 0, 0.2 and 0.9 (top-P 0.95,
top-K 30). Describe in two sentences each how the outputs differ, and
decide which temperature fits which use.

### التمرين 5
Write a step-back prompt for a hard specific question of your choice:
first the general-principles question, then the specific question with the
general answer pasted in as context. Compare with the direct prompt and
judge whether the step-back answer used more background knowledge.

### التمرين 6
Build a ReAct-style loop on paper (no live tools needed): a question that
needs two facts, the search you would run for each, the observation each
search returns, and how each observation changes the next thought. End
with a final answer and a token-limit rule that stops the loop.

### التمرين 7
Write a prompt that asks for JSON output with a schema (fields, types,
allowed values), then deliberately set a tiny token limit and observe the
truncated, invalid JSON. Write the repair step you would add to the
pipeline.

### التمرين 8
Rewrite a prompt that is currently a list of five "do not" constraints
into positive instructions that say what to do instead. Keep at most one
constraint, and justify why that one must stay.

### التمرين 9
Create a prompt-attempts table (the book's Table 21 format) for one task
and fill in three versions of the same prompt with different temperatures.
Mark each OK / NOT OK / SOMETIMES OK and write one line of feedback per
version.

### التمرين 10
Use automatic prompt engineering by hand: write 10 different phrasings
of one instruction, score each with the demo checklist, keep the best two,
merge their strengths into one final prompt, and re-score it.

---

## قواعد مقترحة للمخرج (Director rules proposed)

These rules are ready to be added to the Director's rule registry
(`pen_director.py` — `direct()` builds prompts from them, `critique()`
checks images/prompts against them). Each entry gives the rule text and
the critique check that would enforce it.

1. **Rule:** "Every image-generation prompt must open with a clear action
   verb and name its subject, setting and style in one sentence before any
   decoration."
   **Critique check:** the prompt's first sentence contains an action verb
   (create / show / depict / draw / paint) and names a subject; fail if
   the prompt opens with adjectives or a mood word alone.
2. **Rule:** "State the output format and the aspect ratio in the prompt
   itself (e.g. 9:16 vertical, 1080×1920), never as an afterthought."
   **Critique check:** the prompt contains an explicit aspect-ratio or
   orientation token (9:16, vertical, portrait); fail if absent.
3. **Rule:** "Use positive instructions: say what the image should
   contain, not a list of things it must not contain; keep at most one
   negative constraint."
   **Critique check:** count negative constraints ("no", "without",
   "don't", "avoid", "never") in the prompt; fail if more than one.
4. **Rule:** "When a prompt needs a consistent character or style, give
   the role/context first (who, where, in what style) and the action
   second — never bury the character description after decoration."
   **Critique check:** the character/style description appears before the
   decorative details; fail if the prompt starts with lighting or
   atmosphere before naming the subject.
5. **Rule:** "Specify the composition concretely: subject placement,
   framing and number of elements — a vague scene description produces a
   vague image."
   **Critique check:** the prompt names a framing or placement (close-up,
   centered, left, wide shot, full body); fail if no composition token is
   present.
6. **Rule:** "For few-shot style guidance, the Director prompt must
   include at least one concrete reference example of the desired look,
   not only adjectives."
   **Critique check:** the prompt contains an example reference (a named
   style, artist, or a concrete visual example); fail if it relies on
   adjectives alone.

---

## القدرة المدمجة (Integrated capability — proposal, NOT yet applied)

**Target file:** `engine/pen_director.py` (Living Pen engine, Director mode
— `direct()` / `critique()`).

**New rule to add to the Director registry (exact text):**

> "DIRECTOR-RULE-PROMPT-ANATOMY: Build every image-generation prompt in
> layers — role/context first, then the action with the subject, then the
> composition, then the output format and aspect ratio (9:16 vertical
> unless stated otherwise). Use positive instructions only: describe what
> the image must contain; allow at most one negative constraint. Name the
> composition concretely (framing, placement, number of elements)."

**Critique check to add (exact behaviour):** in `critique()`, after the
existing checks, add a check named `prompt_anatomy` that (a) verifies the
prompt contains a role/context clause before the main action verb, (b)
verifies it contains an explicit aspect-ratio token, (c) verifies it
contains a composition token (close-up / wide shot / centered / full
body / left / right), and (d) counts negative constraints and fails the
prompt if there are more than one. The check returns a violation message
naming the missing layer so `direct()` can revise the prompt.

**Test that proves it (to be added in the engine test suite):**

- `test_director_prompt_anatomy_layers()` — calls `direct()` on a simple
  request ("a girl with a long braid standing in the rain") and asserts
  the returned prompt (1) names a role/context before the action,
  (2) contains "9:16", (3) contains a composition token, and (4) contains
  at most one negative constraint.
- `test_critique_rejects_prompt_without_aspect_ratio()` — calls
  `critique()` on a prompt with no aspect-ratio token and asserts it
  reports a `prompt_anatomy` violation mentioning the missing ratio.
- `test_critique_rejects_two_negative_constraints()` — calls `critique()`
  on a prompt containing two negative constraints ("no rain", "without
  text") and asserts it reports a `prompt_anatomy` violation.

**Why this is the right integration:** the book's single most reusable
teaching for the Director is that a prompt has an anatomy (system/role/
context/task/output) and that positive instructions beat constraint lists.
Encoding that as one registry rule plus one critique check turns the whole
lesson into a capability the Pen applies on every image prompt, instead of
leaving it as text in a lesson file.

---

## Honesty Note

- **What was read:** the complete text of *Prompt Engineering* (Google,
  February 2025) as served on Scribd document 846554774 — all 3,103 lines
  of the fetched text, lines 0–3103, covering the title page, table of
  contents, introduction, LLM output configuration (output length,
  temperature, top-K, top-P, and their interaction), all prompting
  techniques (zero-shot, one-shot/few-shot, system, role, contextual,
  step-back, chain of thought, self-consistency, tree of thoughts, ReAct,
  automatic prompt engineering, code prompting, multimodal prompting),
  all best practices (examples, simplicity, output specificity,
  instructions over constraints, token length, variables, input formats,
  mixed few-shot classes, model updates, output formats, JSON repair,
  schemas, team experiments, CoT best practices, documenting attempts),
  the summary, and the endnotes (page 68). Read in six sequential
  `browser.open` passes over the same document page (lines 0–427,
  427–919, 919–1337, 1337–1781, 1781–2370, 2370–2819, 2819–3103).
- **What was NOT read:** nothing of substance. The Scribd rendering
  replaces some inline code identifiers and hyperlinks with "[Link]"
  placeholders (e.g. in the code snippets of Tables 16–19), so a few
  function names inside the book's own code examples are unreadable in
  this rendering; no rule in this lesson depends on those names. Figure 1
  (CoT vs. Tree of Thoughts visualization) is described in text but its
  image itself was not viewed.
- **No 429 / no block:** the document fetched cleanly on every pass; no
  rate-limit error occurred at any point.
- **Originality:** all rules, exercises and code in this lesson are written
  in my own words. Short functional phrases from the book (e.g. "let's
  think step by step", the action-verb list, the config starting points
  0.2/0.95/30, 0.9/0.99/40, 0.1/0.9/20, temperature 0) are facts and
  short phrases reused as the lesson's subject matter, not copied passages.
- **Counts:** 36 numbered rules, 10 exercises, demo executed with exit 0,
  2 figures generated by the demo code.
