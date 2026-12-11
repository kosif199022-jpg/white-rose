# How to Write 1000+ ChatGPT Prompts — Lesson

**Source book:** *How to Write 1000+ ChatGPT Prompts (ChatGPT Book Writing
Prompts Guide)*, Wania Khan. 74+ pages.
**Read from:** Scribd document 982051942, full text (see Honesty Note).
**What this lesson teaches:** how to write prompts that steer a language
model into producing real books — the book's secret five-step formula,
the anatomy of a prompt, punctuation and placeholders as control tools,
role prompts, style modifiers, and a complete prompt toolkit for every
stage of writing a novel, a children's book, a mystery, or a non-fiction
book. Every rule below is written in my own words from what the book
actually teaches; no passage of the book is copied.

**Companion code:** `demo.py` in
`how-to-write-1000-chatgpt-prompts/` — builds prompts from the secret
formula, scores any prompt against a checklist drawn from this lesson,
compares a vague prompt with its rewrite, builds role prompts and style
modifiers, and lays out the book's mystery-novel structure. Run it with
the teach venv; it exits 0.

**Figures:** `secret_formula.png` (the five-step formula as a pipeline),
`before_after.png` (checklist score of a vague prompt vs. its formula
rewrite: 12 → 100).

---

## Part 1 — What a prompt is, and what the model really is

### القاعدة 1
A prompt is an instruction you hand to the model, and the quality of the
answer follows the quality of that instruction. Vague words in, vague
text out; precise words in, usable text out. Treat every disappointing
answer first as a prompt problem, not a model problem.

### القاعدة 2
The model is a pre-trained language engine: it learned patterns from
vast amounts of text before you ever met it, and it predicts the most
likely continuation of whatever you write. (Note: the book spells the
middle word "Pre-educated"; the correct term is "Pre-trained". The idea
is the same — the learning happened before use — but use the right word
when you teach or write about it.)

### القاعدة 3
The model reads context, not just keywords. It weighs the whole
passage — the flow, the relationships between words, the tone you set —
so a prompt that establishes a scene, a purpose and a voice will always
outperform a bare keyword command.

### القاعدة 4
Think of prompting as casting a spell only in one sense: the words you
choose are the instrument, and small changes in wording change the
result. Unlike a spell, though, it is testable — change one phrase,
re-run, compare. Never treat a prompt as magic you cannot inspect.

### القاعدة 5
State the goal before you state the task. "Generate 5 titles for a
children's book" works because the goal (titles), the number (5) and the
audience (children) are all present before the model starts writing.
A prompt without a goal is a journey without a destination.

### القاعدة 6
Clarity beats cleverness. Short, direct, specific sentences outperform
flowery, ambiguous ones. If a human editor would have to guess what you
mean, the model will guess too — and its guess will rarely be yours.

---

## Part 2 — The secret formula: Context, Task, Instruction, Clarify, Refine

### القاعدة 7
Build every serious prompt from five steps, in this order: Context,
Task, Instruction, Clarify, Refine. Context sets the world, Task names
the job, Instruction says how to do it, Clarify removes ambiguity,
Refine improves the result. Skip a step and you pay for it in the
output.

### القاعدة 8
Context is the ground the answer stands on: genre, audience, setting,
what has already happened, what the piece is for. Put it first, because
everything the model writes afterwards leans on it.

### القاعدة 9
The Task is one job, stated as a verb: write, describe, compare,
generate, outline, revise. A prompt that asks for three different jobs
at once will do all three badly; split it into three prompts or three
turns.

### القاعدة 10
The Instruction is the how: the constraints that shape the Task. "Write
a chapter" is a Task; "Write a chapter that introduces the crime first,
plants two clues and one red herring, and ends on a cliffhanger" is a
Task plus Instruction — and the difference is the difference between a
usable chapter and a generic one.

### القاعدة 11
Clarify is where you name what the model would otherwise have to
guess: tone, length, language, point of view, style. If you do not
clarify, the model fills the gap with the most common default — which
is almost never your voice.

### القاعدة 12
Refine is a loop, not a step you do once. Read the output, name exactly
what is wrong with it ("the harbour needs more sensory detail", "the
dialogue is too formal"), and send that back as the next prompt. A
prompt is a draft; the conversation is the editing process.

### القاعدة 13
Separate Context from Command with a colon. "Create a brief story about
a cat: Describe a scene in which the cat discovers a hidden treasure"
works because everything before the colon is the world and everything
after it is the order. The colon is a small piece of punctuation doing
real structural work.

### القاعدة 14
Use punctuation deliberately, as the book teaches: a question mark asks,
an exclamation mark energises, a colon separates setup from order.
Punctuation is not decoration in a prompt; it is the grammar the model
uses to parse your intent.

### القاعدة 15
Use curly braces `{}` and square brackets `[]` as placeholders and
slots: `{topic}`, `[children's book]`, `[INSERT SYNOPSIS]`. A prompt
with slots is a reusable template — the same prompt can generate a
hundred books by changing only what sits inside the brackets.

### القاعدة 16
Use the hash sign `#` for notes to yourself inside a prompt template:
purpose, placeholder values, reminders. It marks "this is a comment
from the margins, not part of the instruction", and keeps a template
readable when you return to it months later.

---

## Part 3 — Prompt formats and the dialogue dance

### القاعدة 17
Choose the format that fits the job. A question-and-answer format
("What is the capital of France?") suits facts; a command format
("Write a paragraph about the history of the United States") suits
production; a fill-in-the-blank format ("The ___ is the largest organ
in the human body") suits testing and recall. The wrong format fights
the goal.

### القاعدة 18
Prompting is a dialogue, not a single shot. Ask a follow-up, add a
detail, steer the conversation the way a scene unfolds — "Tell me a
funny story about a clever cat", then "What happens next in the cat's
adventure?" Each turn narrows and deepens the result.

### القاعدة 19
Balance specificity with open-endedness. Too specific and you strangle
the model's creativity; too open and you get generic filler. Give it a
firm frame (genre, length, tone, one twist) and leave the middle open
for it to invent inside.

### القاعدة 20
Ask for alternatives instead of accepting the first output. "Provide
three different opening lines for a suspenseful short story" gives you
a choice and shows you the range of what the prompt can do; a single
output hides that range from you.

### القاعدة 21
Test and iterate on purpose: run the prompt, read the output, change
one thing, run again. Keep the version that wins and note why it won.
Prompt skill is mostly a library of tested phrasings, not a talent you
are born with.

### القاعدة 22
Name the language explicitly when it matters — "Please write in the
English language" — because the model defaults to the language of your
prompt, and a mixed-language prompt can drift. State it once, up front,
and the whole output follows.

---

## Part 4 — Controlling length, style and tone

### القاعدة 23
Control length with a number, not an adjective. "Write around 100 words
on [TOPIC]" and "Write a story (500–700 words)" are enforceable;
"write something short" is not — the model's idea of short and yours
will differ by hundreds of words.

### القاعدة 24
Control style by naming it, not describing it. "Write it in Narrative
style", "in APA style", "in the style of Ernest Hemingway" — the book's
two closing lists (about twenty writing styles, from Academic to
Scriptwriting, and ten author styles, from Jane Austen to Toni
Morrison) exist precisely so you can point at a style instead of
explaining it in a paragraph.

### القاعدة 25
Control tone the same way: name it in the prompt. Suspenseful,
whimsical, elegant, dark, humorous, thought-provoking — a named tone is
a dial the model can actually turn; "make it nice" is not a dial at all.

### القاعدة 26
Keep the prompt simple when the task is simple. A one-line prompt —
"Write a poem about the moon" — is correct for a one-line job. Adding
formula steps to a trivial task adds noise, not quality. Match the
weight of the prompt to the weight of the job.

### القاعدة 27
For idea generation, clarify four things: what you are brainstorming
about, which topics to consider, how many ideas you want, and what the
ideas must accomplish. A brainstorm prompt missing the number will give
you three ideas when you wanted thirty, or thirty when you wanted three.

---

## Part 5 — Writing a book with prompts, stage by stage

### القاعدة 28
Use role prompts — "I want you to act as a novelist / screenwriter /
storyteller / worldbuilder" — to fix the model's job before you give it
the task. A role is a contract: it tells the model which expertise to
draw on and which standards to meet, and it keeps the answer inside
that profession.

### القاعدة 29
Generate ideas by naming the block precisely. "I am experiencing
writer's block on the plot of my short story — give me opening lines"
beats "give me ideas", because the model can aim at the exact stuck
place instead of spraying generic inspiration.

### القاعدة 30
Use the model to break a block by changing the angle, not by pushing
harder on the same scene: write a scene from another character's point
of view, take a walk and return, or ask for a 180-degree fresh take.
The book's advice is practical — a stuck scene is usually a stuck
perspective.

### القاعدة 31
Build descriptions with the senses. Ask for a description that uses all
five senses, or that captures one precise feeling — the smell of a
forest after rain, the tension before a battle, the eerie silence of a
deserted city. A sense named in the prompt is a sense present in the
output.

### القاعدة 32
Build characters from conflict, not from appearance. A character torn
between loyalty and desire, haunted by a secret, or struggling with a
power they cannot control gives the model something to write about; a
list of hair colours does not.

### القاعدة 33
Structure a mystery in seven beats, in order: introduce the crime,
introduce the detective, establish the setting, introduce the suspects,
add clues and red herrings, build suspense, reveal the solution. Ask
for them in that order and the plot assembles itself; ask out of order
and the reveal lands before the reader has anything to solve.

### القاعدة 34
Use the model as a feedback reader, not just a writer: paste an excerpt
and ask for critique on one thing at a time — pacing, dialogue,
tension, character consistency. "Review this battle scene: how can I
increase the tension?" gets a useful answer; "is this good?" gets
flattery.

### القاعدة 35
Plan the whole book in the prompt, not just the chapter. A book-outline
prompt should name the title, the audience, the themes, the key
elements, and then ask for description, writing plan and publication
strategy. A chapter prompt written without that outline drifts; one
written inside it stays on course.

### القاعدة 36
For children's books, prompt in three passes — concept, characters,
content — and keep the language simple in the prompt itself: short
sentences, friendly tone, a clear beginning, middle and end, and a
twist or surprise at the end of each chapter. The prompt's own
simplicity is what keeps the output simple enough for a young reader.

---

## Exercises

### التمرين 1
Take the vague prompt "Write a story about a detective" and rewrite it
with all five steps of the secret formula. Score both versions with
`demo.py`'s checklist and confirm the rewrite scores at least 85.

### التمرين 2
Write one prompt in each of the book's three formats — question-answer,
command, fill-in-the-blank — for the same topic (a lighthouse keeper).
Compare the three outputs and note which format fits which purpose.

### التمرين 3
Build a reusable template with `{}` and `[]` slots for generating
children's-book titles: genre slot, age-range slot, number slot, moral
slot. Fill it three different ways and check the titles actually change
with the slots.

### التمرين 4
Write a role prompt ("act as a worldbuilder") for a setting of your
choice, then ask it for the political system, culture and geography.
Rewrite the same request without the role and compare the two answers.

### التمرين 5
Take a 600-word story prompt and change only the length control:
"around 100 words", then "500–700 words", then no length at all.
Record how the outputs differ and decide which control you trust.

### التمرين 6
Apply the same prompt with three style modifiers from the book's
lists — one writing style (e.g. Journalistic), one author style (e.g.
Ernest Hemingway), one tone (e.g. suspenseful) — and describe in one
sentence each what changed in the output.

### التمرين 7
Outline a mystery novel with the seven-beat structure using
`mystery_outline()` in `demo.py`: crime, detective, setting. Then write
one prompt per beat, in order, and check the reveal still works after
the clues.

### التمرين 8
Paste a paragraph you wrote into a feedback prompt that asks about one
thing only — pacing, or dialogue, or tension. Then ask the same
question vaguely ("is this good?") and compare which answer you can
actually act on.

### التمرين 9
Write a three-pass children's-book prompt set (concept → characters →
content) for a story about a girl who finds a hidden garden. Keep every
prompt's sentences short and simple, and check the output stays
age-appropriate.

### التمرين 10
Run the full loop: write a prompt, score it, read the (imagined or
real) output, refine it once with a precise correction, and score it
again. Write down the one change that gained the most points — that
change is your personal prompt rule from now on.

---

## قواعد مقترحة للمخرج

Rules from this lesson that belong in the `pen_director.py` registry
(`direct()` / `critique()`), in ready-to-use wording with their critique
check:

1. **Rule text:** "Every image prompt must name its Context, Task,
   Instruction, Clarify and Refine steps — world, job, how, tone/length
   and the follow-up — instead of a single vague sentence."
   **Critique check:** fail if the prompt is a single sentence with no
   named subject, setting, style or length; pass if at least three of
   the five steps are visibly present.

2. **Rule text:** "Control length with a number, not an adjective:
   state the exact word count, page count or shot count the output
   must hit."
   **Critique check:** fail if the prompt says only 'short', 'long' or
   'brief' with no number; pass if a number + unit (words, pages,
   shots) is present.

3. **Rule text:** "Name the style explicitly — a writing style or an
   author style — instead of describing it in vague adjectives."
   **Critique check:** fail if the prompt uses only vague style words
   ('nice', 'beautiful', 'good style'); pass if a named style or a
   concrete visual description is present.

4. **Rule text:** "Use placeholders {…} and [slots] for anything that
   varies between generations, so one prompt template produces many
   controlled variants."
   **Critique check:** fail if a prompt hard-codes a value (a name, a
   number, a place) that the brief says will change per scene; pass if
   the varying value is a slot.

5. **Rule text:** "Separate setup from order with a colon: everything
   before the colon is the world, everything after it is the command."
   **Critique check:** fail if a long prompt mixes setting and
   instruction in one unbroken sentence; pass if context and command
   are separated by a colon or a line break.

6. **Rule text:** "Ask for alternatives: request two or three variants
   of an opening, a title or a composition instead of accepting the
   first output."
   **Critique check:** fail if the prompt asks for exactly one variant
   of a creative element with no alternative requested; pass if it asks
   for 2+ variants or a follow-up refinement.

---

## القدرة المدمجة

**Proposed engine change (proposal only — not applied by this lesson):**

- **File:** `engine/pen_director.py` (Living Pen engine, Director mode
  — `direct()` builds the prompt, `critique()` checks the image against
  the rules).
- **New rule text (exact):** "PROMPT_FORMULA — Every generated image
  prompt must carry the five secret-formula steps: Context (subject,
  setting, audience), Task (the single job), Instruction (how it must
  be done), Clarify (tone, style and length, with numbers not
  adjectives), and Refine (what to change if the first result is flat).
  A prompt missing the Context or the Clarify step is incomplete."
- **How `direct()` changes:** before emitting a prompt, assemble it from
  the five labelled steps; if the caller supplies no Clarify values,
  `direct()` must insert defaults (tone + style + a numeric length)
  rather than emitting a bare one-sentence prompt.
- **How `critique()` changes:** add a check `check_formula(prompt)` that
  returns a violation when the prompt has no identifiable Context
  (subject/setting) or no Clarify element (named tone/style or numeric
  length); the critique message must name the missing step, e.g.
  "missing Clarify: no tone or style named".
- **Test that proves it:** `test_director_formula_steps()` in the
  Director test suite — (a) call `direct()` with a minimal brief and
  assert the returned prompt contains all five step labels (Context,
  Task, Instruction, Clarify, Refine); (b) call `critique()` on a
  one-sentence vague prompt and assert it reports a formula violation
  naming the missing step; (c) call `critique()` on a full five-step
  prompt and assert no formula violation is reported.

---

## Honesty Note

- **What was read:** the full text of *How to Write 1000+ ChatGPT
  Prompts (ChatGPT Book Writing Prompts Guide)* by Wania Khan, Scribd
  document 982051942, as served by Scribd's document reader — all
  3,489 fetched text lines, from the cover and contents (Introduction
  p. 4 through Chapter 9 and the closing style lists) to the final
  "Message to my readers", the FAQ section and the document details
  block. Read in six consecutive passes (lines 0–583, 583–1151,
  1151–1663, 1663–2135, 2135–2633, 2633–3113, 3113–3472, 3472–3489)
  on 2026-12-05. No 429 rate-limit error appeared at any point.
- **What was not read:** nothing of the book's body was skipped. Two
  honest caveats: (1) the children's-storybook section repeats many of
  its prompts several times with small variations (e.g. the lemonade
  stand, secret garden and fishing-trip prompts recur) — the repetition
  is in the book itself, and this lesson counts the pattern once rather
  than counting each duplicate as new teaching; (2) the fetched text is
  the Scribd reader's text layer, so page images, layout and any
  image-only content were not seen — the lesson is drawn from the text
  that was available, and no rule depends on unseen images.
- **Terminology correction:** the book writes "Generative Pre-educated
  Transformer"; the correct expansion is "Generative Pre-trained
  Transformer" — noted in Rule 2 rather than repeated as fact.
- **Source:** Scribd doc 982051942,
  https://www.scribd.com/document/982051942/ — read via the document
  page directly (Scribd search pages were not used).
- **Originality:** all 36 rules and 10 exercises are written in my own
  words from the book's ideas. The book's example prompts (cat story,
  moon poem, detective, Whisker the Wonder Kitten) are referred to by
  their gist only; no passage of the book is copied verbatim.
