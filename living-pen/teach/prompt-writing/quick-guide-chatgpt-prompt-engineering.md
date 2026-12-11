# Quick Guide to ChatGPT Prompt Engineering — Lesson

**Source book:** *Prompt Engineering for ChatGPT: A Quick Guide to Techniques,
Tips, and Best Practices*, Sabit Ekin (Texas A&M University), ~20 pages /
11 numbered pages plus FAQ. The article was drafted with ChatGPT from the
author's prompts and then reviewed and edited by the author.
**Read from:** Scribd document 647848099, full text (see Honesty Note).
**What this lesson teaches:** how to steer a large language model with
words alone — the fundamentals of what a prompt is, the techniques that
make a prompt clear, the habits that keep improving it, the advanced
controls (temperature, tokens, chaining), and four real-world uses. Every
rule below is written in my own words from what the guide actually
teaches; no passage of the book is copied.

**Companion code:** `quick-guide-chatgpt-prompt-engineering/demo.py` — builds
prompts from role, context, task, examples, constraints and verbosity;
routes System 1 vs System 2 questions; picks temperature and token
budgets; builds multi-turn chains; flags ambiguous prompts; and scores any
prompt 0–100 against this lesson's checklist. Run it with the teach venv;
it exits 0.

**Figures:** `quick-guide-chatgpt-prompt-engineering/temperature-spectrum.png`
(determinism vs creativity across temperature, with the guide's 0.2 and 1.0
markers), `quick-guide-chatgpt-prompt-engineering/before-after-chain.png`
(checklist score of a vague prompt vs its rewrite: 0 → 85, plus the
three-turn chain that deepens a question).

---

## Part 1 — Fundamentals: what a prompt is and why it matters

### القاعدة 1
A prompt is the only steering wheel you have. The model reads your words
and continues them; it cannot see your intention, your audience, or the
answer already in your head. Everything you want must be put into words,
or it will be guessed — and the guess is usually the most generic one.

### القاعدة 2
Prompt engineering is the deliberate design of that steering: choosing the
words, the order, the examples and the limits so the model's most likely
continuation is the answer you actually want. It is a skill, not a trick —
it can be practised, measured and improved.

### القاعدة 3
Quality in, quality out, almost literally. The same model gives a shallow
answer to a shallow prompt and a precise answer to a precise prompt. When
an answer disappoints, blame the prompt first and the model second: change
the prompt and test again before concluding the model cannot do the task.

### القاعدة 4
Before writing a prompt, name the user's goal in one sentence: information,
a draft, a decision, a story, a fix. A prompt written for "learn about a
topic" and a prompt written for "decide between two options" need different
shapes; if you cannot name the goal, the model cannot serve it either.

### القاعدة 5
Know the model you are steering. Every model has strengths it is good at
and blind spots where it invents or fails — even the best ones. Design
prompts that lean on the strengths (fluent summary, structured rewriting,
brainstorming) and fence off the weaknesses (ask for sources to be checked,
give it the facts instead of asking it to recall them).

### القاعدة 6
Match the prompt to the domain. A gardening question answered in a
gardener's vocabulary is better than the same question answered in general
words. When the task belongs to a field, put that field's terms, units and
conventions into the prompt so the model answers inside the field.

### القاعدة 7
Anticipate how the model will misread you. Read your own prompt as a
literal stranger would: every pronoun without a clear referent, every
"it", "that", "best", "soon" is a fork where the model may take the wrong
road. Remove the fork before sending, or the model will choose for you.

### القاعدة 8
Prompt engineering is iterative by nature, not one-shot. A first prompt is
a probe: you read the answer, see where it drifted, tighten one thing, and
try again. Budget for three to five rounds; the best prompt in a project is
usually version four, not version one.

---

## Part 2 — Techniques: clarity, constraints, examples, questions, verbosity

### القاعدة 9
Say exactly what you want, not the topic area. "Tell me about the solar
system" invites a ramble; asking for the planets in order from the Sun
invites a list. The narrower the instruction, the narrower — and more
useful — the answer.

### القاعدة 10
Put the verb first and make it specific. "Describe", "compare", "list",
"rank", "summarise in three sentences" each set a different contract.
A prompt that starts with a vague verb ("talk about", "tell me") signs a
vague contract and gets a vague answer.

### القاعدة 11
State explicit constraints: length, format, scope, audience, tone. A limit
such as "in three sentences" or "for a twelve-year-old" is not decoration;
it is the difference between an answer that fits its use and one that has
to be edited by hand afterwards.

### القاعدة 12
Constrain the format when the answer will be used by a machine or a
template. Ask for a numbered list, a table, JSON, or one label per line —
and name the exact shape. A model that is told the shape rarely invents a
different one; a model that is not told will invent a new shape each time.

### القاعدة 13
Give context and examples, especially for abstract or specialised ideas.
An example does more work than a paragraph of explanation: it shows the
model the pattern, the depth and the voice you expect, instead of asking
it to infer all three from an instruction alone.

### القاعدة 14
Choose examples that teach the boundary, not just the middle. One typical
example plus one edge case tells the model where the rule stops; three
nearly identical examples only teach it to repeat itself.

### القاعدة 15
Sort your questions into fast and slow. Fast questions ask for a fact the
model can retrieve directly ("what is the capital of Japan?") and want a
short, direct answer. Slow questions ask for judgement, comparison or a
scenario, and need room to reason. Asking a slow question in a fast
shape — or the reverse — wastes the model's effort.

### القاعدة 16
For a slow question, build the thinking into the prompt. Ask the model to
weigh advantages and disadvantages, to compare options against stated
criteria, or to reason step by step. A prompt that says "discuss" without
saying what to weigh will produce a list of generalities instead of an
analysis.

### القاعدة 17
For a fast question, keep the prompt fast: one question, no extra
scaffolding, no invitation to elaborate. Padding a factual question with
analysis instructions only adds noise the model has to work around.

### القاعدة 18
Control verbosity explicitly. "Briefly explain" and "explain in detail,
stage by stage" are two different products. If you do not state the depth,
the model picks a depth — usually the middle — and you pay for the
difference in reading time or in missing detail.

### القاعدة 19
Use a length word the model can count: sentences, words, bullets, steps.
"Short" is a feeling; "in three sentences" is a checkable instruction.
Whenever the answer must fit a slot — a caption, a card, a message — give
the size in countable units.

### القاعدة 20
Ask for one thing per prompt when precision matters. A prompt that asks
for a summary, a critique and a rewrite in one breath gets three mediocre
pieces; three short prompts, each with its own constraints, get three good
ones. Split first, combine later.

---

## Part 3 — Best practices: iterate, balance, borrow facts, stay honest

### القاعدة 21
Iterate in a loop and keep the versions. Write a prompt, read the answer,
note exactly where it drifted, change one thing, and test again. Keep the
best version and a note of what changed; a prompt library with a history
is an asset, a single clever prompt in a chat log is not.

### القاعدة 22
Change one thing at a time when refining. If you change the role, the
length and the examples all at once, you will never know which change
fixed the answer — and you cannot repeat the fix on the next prompt.

### القاعدة 23
Balance intent against creativity. A prompt that pins down every word
leaves the model no room to be useful; a prompt that pins down nothing
leaves it no direction. Fix the purpose, the audience and the shape — and
leave the wording, the examples and the angle open for the model to fill.

### القاعدة 24
When the task needs fresh or specialised facts, do not ask the model to
remember them — fetch them first, then hand them to the model. Give it the
weather reading, the article summary or the database row inside the prompt
and ask it to turn those facts into a readable answer. The model's job is
language; the data's job is truth.

### القاعدة 25
Treat the API like a function with parameters, not like a chat box. The
call takes a model, a prompt, a temperature, a token limit and a stop
sequence; each parameter is a decision. Write the call down — model,
temperature, max tokens — next to the prompt, so the result can be
reproduced and the cost can be predicted.

### القاعدة 26
Never hard-code a secret into a prompt or a code sample. An API key pasted
into an example is a key leaked into logs, screenshots and shared chats.
Keep keys in environment variables or a secret store, and write examples
with an obvious placeholder instead of a real key.

### القاعدة 27
Watch for bias and correct it in the prompt, not after the answer. A
request for "the most successful entrepreneurs" will quietly return one
kind of person; asking for "a diverse range of individuals across
backgrounds, genders and industries" changes the selection the model
makes. The prompt is where fairness is decided.

### القاعدة 28
Use inclusive language as a default. Words that invite many perspectives
("various", "a range of", "including") cost nothing and keep the answer
from collapsing onto the most common stereotype in the training data.

### القاعدة 29
Check the answer before you pass it on. Read the generated text for
bias, for invented facts and for tone, and refine the prompt when you find
a problem. A content filter or a human review step is part of the prompt
system, not an afterthought bolted on when something goes wrong.

---

## Part 4 — Advanced controls: temperature, tokens, chains, ambiguity

### القاعدة 30
Temperature is the creativity dial, and it runs from 0 to about 1. Low
temperature (around 0.2) makes the output focused and deterministic —
nearly the same answer every time, best for facts, summaries and code.
High temperature (around 1.0) makes it diverse and surprising — best for
poems, stories and brainstorming. Choose the dial before you judge the
answer: a wild answer at temperature 1.0 is the setting working, not the
model failing.

### القاعدة 31
Never use a high temperature to fix a vague prompt. Randomness amplifies
whatever direction the prompt already has; a vague prompt at high
temperature gives a confidently random answer. Fix the words first, then
tune the temperature.

### القاعدة 32
A token limit is a guillotine, not a style knob. Setting max_tokens low
does not make the model write concisely — it cuts the answer off
mid-sentence. If you need a short answer, say so in the prompt ("in three
sentences") and set the token limit only high enough to hold the whole
answer you asked for. Estimate roughly 1.3 tokens per English word when
budgeting.

### القاعدة 33
Chain prompts instead of stuffing everything into one. Ask broadly first,
then ask a follow-up that points at one part of the previous answer, then
a third that asks for the detail inside that part. Each turn narrows the
conversation, and the model stays on track because every new prompt
carries the context of the last answer.

### القاعدة 34
Design each chain step to use the previous answer explicitly. A follow-up
that says "tell me more about the antioxidants you just mentioned" is a
chain; a follow-up that restarts the topic from scratch is just another
first question. Reference the earlier answer by name so the thread holds.

### القاعدة 35
When the input is ambiguous, make the model ask instead of guess. A
prompt such as "how long does it take to charge?" has no answer until the
device is named. Instruct the model to request the missing fact — or to
offer the two or three most likely interpretations — rather than picking
one silently and presenting it as certain.

### القاعدة 36
When the input is contradictory, answer the contradiction, not one side
of it. Two diets, two prices, two dates that cannot both be true deserve
an answer that says so, weighs each option against the person's needs,
and points to a human expert where the stakes are real. A prompt that
demands a single winner from a false choice manufactures a false certainty.

---

## Part 5 — Case studies: the same rules at work

The guide's four cases are one lesson repeated in four rooms: put the role
in the prompt ("as a customer support chatbot", "as a gardening expert"),
give the context, and state the shape of the answer. A support bot that is
told its role and asked for steps gives steps. A story prompt that sets a
scene ("you are an adventurer entering a cave") and names what must appear
(a hidden treasure) gives a scene with a treasure in it. The technique does
not change with the domain — only the nouns do.

---

## Exercises

### التمرين 1
Take the vague prompt "Tell me about AI" and rewrite it three ways: one
for a beginner who wants a definition, one for a manager who wants
applications, one for a student who wants subfields. Score all four
versions with `score_prompt()` in `demo.py` and report which rewrite wins
and why.

### التمرين 2
Write a prompt that asks for a summary of photosynthesis in exactly three
sentences, then test it against the checklist: does it name the task, the
length, and the audience? Remove the length constraint and compare the two
scores.

### التمرين 3
Classify five of your own recent questions with `classify_question()`:
which are System 1 and which are System 2? Rewrite one System 2 question
so it explicitly asks the model to weigh pros and cons against named
criteria, and note how the shape of the answer should change.

### التمرين 4
Using `suggest_sampling()`, pick the temperature for: (a) a poem about
spring, (b) a summary of a contract, (c) ten brand-name ideas, (d) a
factual list of planets. Justify each pick in one sentence, then run the
figure generator and read the temperature spectrum chart.

### التمرين 5
Budget tokens: a prompt asks for a 60-word answer. Use
`estimate_tokens()` to find the token budget, then check with
`token_budget_ok()` whether max_tokens=10, 50 and 100 each suffice.
Explain in your own words why the smallest limit truncates instead of
shortening.

### التمرين 6
Build a three-turn chain with `build_chain()` on a topic of your choice
(broad question → one part of the answer → the detail inside that part).
Then deliberately break the chain by making turn 2 restart the topic, and
explain what is lost.

### التمرين 7
Feed `flag_ambiguity()` three prompts: "How long does it take to charge?",
"Write a poem.", and a fully specified prompt of your own. For each
flagged prompt, write the clarifying question you would want the model to
ask, and then rewrite the prompt so it is no longer flagged.

### التمرين 8
Write a contradictory prompt ("which is better: a high-fat diet or a
high-carb diet for weight loss?") and then rewrite it so the model must
answer the contradiction: name the person's needs, ask for both options
weighed, and add a pointer to a human expert. Compare the two prompts
with the scorer.

### التمرين 9
Reproduce the guide's external-data pattern with `external_data_prompt()`:
invent a small set of verified facts (weather, a match score, a product
price), build the prompt, and explain why handing the model facts beats
asking it to recall them. Then list one risk of this pattern (stale facts,
wrong source) and how you would guard against it.

### التمرين 10
Take the biased prompt "List the most successful entrepreneurs of the 21st
century" and rewrite it twice: once with inclusive wording only, once with
inclusive wording plus an explicit output shape (a table with name, field,
country). Score both rewrites and write down what each added constraint
changed.

---

## قواعد مقترحة للمخرج

Rules from this lesson that belong in the Director's registry
(`pen_director.py`, `direct()` / `critique()`). Each entry gives the
ready-to-use rule text and how `critique()` should check it.

1. **Rule text:** "Every image prompt must name one specific subject and
   one specific action or arrangement, never a bare topic area."
   **Critique check:** fail if the prompt contains only a topic noun with
   no verb or arrangement (e.g. "a forest", "the sea"); pass if a verb or
   spatial arrangement is present.
2. **Rule text:** "State explicit constraints in every prompt: the format,
   the length or size, the audience and the tone."
   **Critique check:** fail if the prompt names neither a format nor a
   size nor an audience; pass if at least two of the three are present.
3. **Rule text:** "Give the model one example of the expected output
   whenever the shape matters."
   **Critique check:** fail if the prompt asks for a shaped output (list,
   table, JSON, captioned image) with no example of that shape; pass if an
   example or a schema is present.
4. **Rule text:** "Match the sampling to the goal: low temperature for
   factual and repeatable work, high temperature only for creative work."
   **Critique check:** fail if a factual task (list, summary, exact
   wording) is paired with a high-temperature setting, or a creative task
   with a near-zero temperature.
5. **Rule text:** "Never let a token or length limit truncate the answer:
   the limit must cover the whole requested output, and brevity must be
   asked for in words."
   **Critique check:** fail if a short limit is set with no in-prompt
   length instruction; pass if the prompt itself states the length.
6. **Rule text:** "When the request is ambiguous, ask a clarifying
   question instead of guessing."
   **Critique check:** fail if the prompt contains an unresolved pronoun
   ("it", "that", "this") with no stated referent and no clarifying step;
   pass if the referent is named or a clarification is requested.
7. **Rule text:** "Use inclusive wording that invites a diverse range of
   subjects, settings and people."
   **Critique check:** fail if the prompt asks for "the best" or "the
   most successful" with no diversity qualifier; pass if it names a range
   or variety.
8. **Rule text:** "Split a multi-part request into a chain: broad first,
   then one part, then the detail — each step referencing the previous
   answer."
   **Critique check:** fail if a prompt asks for three or more distinct
   outputs in one breath with no ordering; pass if the steps are ordered
   or split.

---

## القدرة المدمجة

**Proposed engine change (proposal only — not applied by this reader):**

- **File:** `engine/pen_director.py` (the Director registry used by
  `direct()` and `critique()`).
- **New rule text (exact):** "Every generated image prompt must state an
  explicit output constraint — format, size or audience — and must name
  one specific subject with one specific action or arrangement; a bare
  topic noun with no verb and no constraint is rejected and rewritten."
- **Where it goes:** add the rule to the Director rules registry
  alongside the existing clarity/specificity rules, and wire its check
  into `critique()` so a prompt that fails it is flagged with the
  violation "missing constraint or specific subject" and sent back to
  `direct()` for one revision round.
- **Test that proves it (new test):**
  `test_director_rejects_bare_topic_prompt()` in the Director test file —
  build a prompt from the bare topic "a forest" via `direct()` and assert
  (a) `critique()` flags it as a violation, and (b) the revised prompt
  returned by the revision round contains both a specific subject with an
  action (e.g. "tall pines leaning over a footpath") and an explicit
  constraint (e.g. format or audience); also assert that an already
  specific, constrained prompt (e.g. "a watercolour of tall pines leaning
  over a footpath, vertical 9:16, for a children's book cover") passes
  `critique()` with no violation.

---

## Honesty Note

- **What was read, exactly:** the full text of Scribd document 647848099,
  *Quick Guide to ChatGPT Prompt Engineering* by Sabit Ekin, fetched via
  `browser.open` on the document URL and read in four consecutive windows
  covering lines 0–333, 333–711, 711–1018 and 1018–1048 of the fetched
  text (1,048 lines total) — abstract, contents, sections 1–7, references,
  author biography, and the full FAQ section. No 429 or other rate-limit
  error appeared at any point.
- **What was NOT read:** nothing. The fetched text ends with the document's
  own "Additional Details" block (rating 5.0); no page of the guide is
  missing from the fetch. The DALL-E cover image mentioned in the text was
  not viewed (text-only read), and the two example code listings in
  sections 4.3–4.4 were read in the fetched text but are reproduced here
  only as paraphrased patterns, not copied — the OpenAI API sample in the
  book is outdated (Completion API, text-davinci-002) and is not reused
  as code.
- **Source of reading:** Scribd doc 647848099, fetched 2026-12-05
  (~07:38 UTC crawl), via the document page, not a search page.
- **How this lesson was written:** all rules, exercises and code are my
  own wording and my own examples, built from the ideas the guide teaches.
  Short prompt phrases used as illustrations (e.g. asking for a capital
  city, a poem about spring) follow the guide's own example topics, but
  the wording, the demo code and the figures are original.
- **Counts in this file:** 36 rules (`### القاعدة 1`–`### القاعدة 36`) and
  10 exercises (`### التمرين 1`–`### التمرين 10`), verified by counting
  the headings in the file.
