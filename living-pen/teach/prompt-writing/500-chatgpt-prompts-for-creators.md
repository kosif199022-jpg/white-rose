# 500+ ChatGPT Prompts for Creators — Lesson

**Source book:** *500+ ChatGPT Prompts for Creators* (Kumail Mehdi,
First Edition, May 2025). 25 chapters; 77 print pages.
**Read from:** Scribd document 891943400, full text (see Honesty Note).
**What this lesson teaches:** this book is a prompt *collection*, not a
textbook — 22 workflow chapters, each split into phases, each phase a
list of templated prompts with slots to fill. The lesson does not list
the book's prompts (they are templates, and copying them would teach
nothing); it extracts the general rules of writing creator prompts
from the patterns that repeat across all 701 numbered prompts in the
collection — how to shape a prompt, how to fill its slots, how to chain
prompts phase by phase, and where the collection's own limits lie.
Every rule below is written in my own words from what the book's
patterns actually show; no prompt from the book is reproduced.

**Companion code:** `demo.py` in this folder — builds creator prompts
from the book's phase templates, scores any creator prompt against a
checklist drawn from this lesson, chains a full six-phase workflow,
picks the right phase for a task, and flags prompts that need human
verification before use. Run it with the teach venv; it exits 0.

**Figures:** `prompts_per_chapter.png` (numbered prompts counted per
workflow chapter — 701 in total, backing the "500+" claim),
`creator_pipeline.png` (the six-phase creator workflow pipeline).

---

## Part 1 — What a prompt is (Chapters 1, 24, 25)

### القاعدة 1
Treat a prompt as directions you give to a smart assistant, not as a
search query. A search engine guesses what you meant from a few words;
the model follows the directions you actually wrote. The book's whole
premise is one sentence: the better your prompt, the better the answer
— so when the answer disappoints, fix the directions first.

### القاعدة 2
Always include context and your goal. The book's standing pro tip,
given right after its technique table, is that context plus goal is
what turns a generic answer into a useful one: who the work is for,
what situation it belongs to, and what it must achieve. A prompt
without a goal is a direction without a destination.

### القاعدة 3
Treat the model as a co-creator, not as an oracle and not as a
replacement for your judgement. The book's framing is that you lead
with clarity and curiosity and the model helps you think better,
faster and deeper — you stay in charge of the idea, the taste and the
final call. A prompt collection is a toolkit, and a toolkit needs a
craftsperson holding it.

### القاعدة 4
Make your prompt personal: write it to match exactly what you want.
The book's first of five tips for better prompts is customization —
the more the prompt is shaped to your specific want, the better the
reply. A prompt copied word for word from a collection, with your
situation left out, is a prompt written for someone else.

### القاعدة 5
Give the model your facts first. If you already have facts, data or
background information, put them in the prompt before you ask the
question — that is the book's second tip, and it is the single
cheapest way to get a more accurate and more useful answer. A model
that has your facts does not have to invent them.

### القاعدة 6
Ask follow-up questions after the first answer. The first reply is a
starting point, not a verdict: ask more questions to go deeper, narrow
the topic, or refine the draft. The book's third tip treats prompting
as a conversation — one prompt opens the work, the follow-ups finish
it.

### القاعدة 7
Be clear and specific, and never be vague on purpose. The book's
fourth tip is blunt: do not be vague, tell the model exactly what you
want, because the more details you give, the better the answer. Every
detail you leave out is a detail the model invents, and its invention
is rarely what you wanted.

### القاعدة 8
Write a longer prompt. Instead of a short sentence, write a full
paragraph — the book's fifth tip. More information in means better
output out, and the cost of a longer prompt is tiny compared with the
cost of three rounds of guessing what a one-line prompt meant.

### القاعدة 9
Use the tool daily, because prompting is a practice, not a trick you
learn once. The introduction's advice is to use it every day — for
habits, content, or problem-solving — since the model gets more useful
the more you practice, and so do you: your prompts get sharper with
every round you run.

## Part 2 — The technique table (Chapter 1)

### القاعدة 10
Assign the model a role before you ask it anything: "act like an
expert in X" or "you are a X". The book's technique table puts role
first, and the whole collection uses it constantly — a role sets the
expertise, the vocabulary and the voice in one short clause, and it is
the fastest way to change the level of an answer without rewriting
the rest of the prompt.

### القاعدة 11
Ask for a table or a list when you want information you can read
quickly. The table's advice is to ask for organized output — a table
for comparisons, a numbered list for ideas — because the shape of the
answer is part of the answer. A good prompt names the container, not
just the content.

### القاعدة 12
Use exclusions to keep the answer focused: say what not to include.
"Don't write about X" is a first-class instruction in the book's
table, and it does work a positive instruction cannot do — it closes
doors. One clear exclusion ("avoid professional bakeries", "do not
include closeout merchandise") is worth a paragraph of positive
description.

### القاعدة 13
Use a focus instruction — "only explain X" — when the job is one idea
and one idea only. Where an exclusion closes a door, a focus
instruction locks the model into a single room: it stops the answer
from wandering across neighbouring topics and forces depth on the one
thing you actually asked about.

### القاعدة 14
Name the target audience in the prompt, because the audience decides
the level. "For beginners in coding" and "for upper management" are
not decorations — they set the vocabulary, the depth, the examples and
the tone in one stroke. A prompt without an audience gets an answer
written for nobody in particular.

### القاعدة 15
Ask for step-by-step instructions when the job is a process, and ask
for a detailed plan when the job is a strategy. The table separates
the two for a reason: steps are for doing ("give me step-by-step
instructions"), plans are for deciding ("produce a detailed plan
for…"). Picking the wrong one gives you a strategy when you needed a
checklist, or a checklist when you needed a strategy.

## Part 3 — Slots, placeholders and templates

### القاعدة 16
Build creator prompts as templates with slots — (topic), (audience),
[Your Niche], (product or service) — and fill every slot before you
send the prompt. The book's prompts are almost all templates, and a
template with an empty slot is a prompt sent half-empty: the model
will fill the blank itself, with something generic. Filling the slots
is the actual work of using the book.

### القاعدة 17
Fill each slot with something concrete, never with a generic word.
"(Your Niche)" filled with "home baking for beginners in Cairo" is a
different prompt from the same template filled with "cooking"; a
named product, a named audience and a named goal are what turn a
collection prompt into your prompt. Vague slots produce vague answers
no matter how good the template is.

### القاعدة 18
Keep one template per job type and reuse it. The book's real value is
not any single prompt but the library shape itself: a reusable
template for keyword research, one for outlines, one for email
sequences, one for video scripts. Once a template works for you, save
it with notes on what you filled in and why — that saved template is
worth more than the next fifty prompts you could collect.

## Part 4 — Workflow phasing: chain prompts, don't stack them (Chapters 2–23)

### القاعدة 19
Split any creative job into phases and prompt one phase at a time.
Every workflow chapter in the book is built the same way — blogging
runs research, outlining, writing, optimization, visuals, promotion;
SEO runs keyword research, content, on-page, links, tracking, local;
marketing runs eight phases; storytelling runs five. The phase split
is the book's deepest teaching: a job too big for one prompt becomes
six small prompts, each with one clear deliverable.

### القاعدة 20
Feed each phase's output into the next prompt explicitly. The chain
only works if the prompts are linked: the outline prompt says "using
the research above", the draft prompt says "following the outline
above", the optimization prompt says "optimize the draft above". A
chain of unlinked prompts is just six separate prompts; a chain that
names its input is a workflow.

### القاعدة 21
Start every workflow from research and ideation, before any drafting.
The first phase in nearly every chapter is the same move: find the
keywords, the questions people actually ask, the angles, the
examples — and only then outline. Research first is what keeps the
draft from being a guess about what the audience wants.

### القاعدة 22
Separate drafting from optimizing, and run them as different passes.
Write the post, the script or the story first; then, in a second
prompt, ask for better headlines, sharper hooks, tighter structure or
search optimization. The book's phase order is deliberate: a draft
written while also being optimized is neither well written nor well
optimized.

### القاعدة 23
End every workflow with promotion: the same material repackaged for
each channel. The last phase in the blogging, marketing and
storytelling chapters is always the same idea — social posts, emails,
community building, a launch plan — because finished work that nobody
sees is unfinished work. Plan the promotion prompts while you still
have the draft in front of you.

## Part 5 — Authority and style anchors

### القاعدة 24
Anchor the prompt on a named authority, model or style: "like X
would", "in the style of Y", "using Z's approach". Almost every
prompt in the collection carries such an anchor — a named expert, a
named publication, a named company — because a name is a compact
instruction: it tells the model which tradition, level and taste to
borrow without a paragraph of description. Pick the anchor whose work
you actually know, not the most famous name on the shelf.

### القاعدة 25
Use a named framework as shorthand for structure instead of
describing the structure from scratch. The collection leans on
frameworks everywhere — AIDA and PAS for copy, SWOT and OKRs for
business, the Three-Act Structure and the Hero's Journey for story,
StoryBrand for messaging, Toulmin for argument, Bloom's taxonomy for
teaching. One framework name in a prompt buys you a whole structure
the model already knows; describing that structure in your own words
costs a paragraph and usually describes it worse.

### القاعدة 26
Ask for the same material in another voice or from another point of
view when you want a genuinely different draft. The storytelling
chapter's rewrite prompts — the same scene from the villain's point
of view, the same story retold in another author's manner — show the
move: changing the voice changes the choices, the emphasis and the
details, not just the wording. A rewrite prompt that only asks for
"better" wording gives you the same draft in a different coat.

## Part 6 — Shaping the output

### القاعدة 27
Pin counts and durations in numbers, never in adjectives. The
collection's prompts almost always carry a number — ten ideas, five
emails, a 30-second script, a 3-minute sketch, seven questions —
because a number is a contract the model can actually keep, while
"a few" and "some" are not. If the output has a size, state the size.

### القاعدة 28
Ask for several variations, then choose. Five taglines, ten
headlines, three endings, eight subject lines — the collection asks
for multiples everywhere, and the reason is economic: generation is
cheap and selection is the skill. Never accept the first version of a
headline or a hook; ask for a set, pick the strongest, and then ask
for more in the style of the winner.

### القاعدة 29
Name the container and the channel, because format follows the
destination. Email subject lines, tweets, an Instagram carousel, a
screenplay, a query letter, a back-cover blurb — the collection's
prompts are specific about where the words will live, and that
specificity is what makes the output usable without reformatting. A
prompt that does not name the destination gets an answer shaped for
no destination at all.

### القاعدة 30
Ask for an example when words alone cannot pin the shape down:
"what's a good example of X?" One good example teaches the model the
format, the level and the tone faster than three paragraphs of
description — and it teaches you, too, what the model thinks the
shape is, so you can correct it before the real draft.

### القاعدة 31
Ask for hooks and openings explicitly. The first line decides
whether the rest is read — the collection knows this, and it asks for
hooks, query letters, blurbs and opening paragraphs as separate
deliverables, not as afterthoughts. A prompt that asks for a whole
piece and never mentions the opening usually gets a flat one.

### القاعدة 32
Ask for a checklist or a plan before the work, not only after it. The
SEO chapter's bonus prompt — a comprehensive checklist of everything
needed for a fully optimized post — shows the move: a checklist turns
a vague job ("make it good") into verifiable steps you can tick off.
When a job feels too big to prompt, prompt for its checklist first.

## Part 7 — Working with your own material, and knowing the limits

### القاعدة 33
Paste your material into the prompt and ask the model to work on
that exact text. The collection's most practical pattern is the
paste-in: "paste your essay here", "paste the scene", "paste the
lyrics", "paste the article". The model cannot edit, summarize,
rewrite or fact-check what it cannot see — so the material goes in
the prompt, named clearly, before the instruction that uses it.

### القاعدة 34
Ask the model to compare, contrast and evaluate — not just to
produce. Pros and cons, credibility of sources, what supports or
refutes an argument, which of two sources is more trustworthy: the
student, education and history chapters are built on evaluative
prompts, and they show that prompting is also a thinking tool. An
answer you asked the model to argue for is weaker than an answer you
asked it to weigh.

### القاعدة 35
Repurpose one source into many formats, and ask for the
transformation explicitly. The blogging chapter asks for creative
ways to repurpose old posts — into video, infographics, a series of
smaller posts — because one good piece of work should feed many
channels. Name the source and the target format in the same prompt;
"turn this outline into a 30-second video script" is one job, not two.

### القاعدة 36
Verify before you trust, especially where the answer matters. The
book itself carries the warning in its health chapter: its prompts
are for information only, and health advice must be cross-checked
with a licensed professional or a trusted source. Generalize that
warning to every chapter where the model is not the authority —
health, finance, law, medicine: use the prompt to explore and draft,
then check the answer against a source that is accountable for being
right. A prompt collection never removes the need for a human check.

---

## التمارين

### التمرين 1
Take the vague prompt "Write a blog post about travel" and rewrite
it using the lesson's checklist: add a role, an audience, a number, a
format, your facts, and one exclusion. Score both versions with the
demo's `score_creator_prompt()` and note which single addition moved
the score most.

### التمرين 2
Take a template with slots — (topic), (audience), [Your Niche] — and
fill it twice: once with generic words ("cooking", "people") and once
with concrete ones ("home baking for beginners in Cairo", "beginner
home bakers"). Compare the two filled prompts and explain, in two
sentences, why the concrete version would get a better answer.

### التمرين 3
Build a six-phase blogging chain for one topic you actually care
about: research, outline, draft, optimize, visuals, promote. Write
each prompt so that phase N+1 explicitly names phase N's output as
its input ("using the outline above"). Run the chain through the
demo's `chain_workflow()` shape and check every phase scores 90 or
more.

### التمرين 4
Write the same request three ways: (a) as a plain question, (b) as a
command with a role ("You are an expert…"), (c) as a template with
slots, a number and an exclusion. Score all three with the demo
scorer and write one paragraph on which version you would actually
send — and why.

### التمرين 5
Write a headline prompt three ways: with no anchor, with a named
framework (AIDA), and with a named expert style. List three concrete
differences you would expect between the three outputs, and one risk
of the expert-style version (what happens if the model imitates the
name instead of the craft?).

### التمرين 6
Ask for 10 headlines for a post about your own work. Pick the
strongest three, then prompt for 5 more "in the style of" the best
one. Explain in two sentences why the second round is better than
asking for 15 headlines in one go.

### التمرين 7
Paste a short paragraph you wrote into a prompt and ask for three
rewrites: shorter, simpler for a 10-year-old, and formal. For each
rewrite, list exactly what changed (words, sentences, tone) and one
thing the rewrite lost that the original had.

### التمرين 8
Write one health prompt and one finance prompt from the collection's
patterns. For each, list the trusted source you would check the
answer against before using it (a named institution, not "the
internet"), and write one sentence explaining why the model alone is
not enough for that topic.

### التمرين 9
Take one blog outline and prompt the model to repurpose it three
ways: a 30-second video script, five social-media posts, and a
checklist. Check each output against the outline: does every repurposed
version keep the outline's main points, or did something get lost in
the transformation?

### التمرين 10
Run a research prompt, then write two follow-up questions that deepen
the answer (narrow the topic, ask for examples). Explain what each
follow-up adds that the first prompt could not have asked for, and
why the follow-up works better as a second prompt than as part of the
first one.

---

## قواعد مقترحة للمخرج (Director rules proposed)

The Living Pen Director (`pen_director.py`) writes image-generation
prompts and critiques them. These rules from this lesson map directly
onto that job:

1. **Rule:** "Every Director prompt must assign a role or style
   anchor — a named medium, a named artist's manner, or an expert
   role — instead of leaving the style to chance."
   **Critique check:** the prompt contains a role/style anchor token
   ("in the style of", "like …", "as a …", a named medium); fail
   naming the missing anchor.

2. **Rule:** "A Director prompt must name its audience or purpose —
   who the image is for and what it must do — because the audience
   decides the level, the mood and the detail."
   **Critique check:** the prompt contains an audience or purpose
   clause ("for …", "to show …", "for a …"); fail if none is present.

3. **Rule:** "A Director prompt must pin its numbers: one aspect
   ratio, and a count or a duration whenever the prompt describes a
   scene or a series."
   **Critique check:** the prompt contains an aspect-ratio token
   ("9:16", "16:9", "1:1") and, for a series, a count; fail naming
   the missing number.

4. **Rule:** "A Director prompt must carry exactly one exclusion —
   one thing the image must not contain — stated once, not three
   different bans."
   **Critique check:** the prompt contains exactly one negative
   constraint ("no …", "without …", "avoid …"); fail if there are
   zero or more than one.

5. **Rule:** "A Director prompt must contain no unfilled slot or
   placeholder — no (topic), no [niche], no 'insert here' — because
   an unfilled slot is a prompt sent half-empty."
   **Critique check:** the prompt contains no bracket or parenthesis
   placeholder; fail naming the leftover slot.

6. **Rule:** "When a Director prompt is revised, change one element
   at a time and re-check: never rewrite the whole prompt in one
   revision pass."
   **Critique check:** a revision must list the single element changed
   (e.g. lighting only) and keep all other elements identical; fail a
   revision that changes two or more elements at once.

---

## القدرة المدمجة (Integrated capability — proposal, NOT yet applied)

**Target file:** `engine/pen_director.py` (Living Pen engine, Director mode
— `direct()` / `critique()`).

**New rule to add to the Director registry (exact text):**

> "DIRECTOR-RULE-CREATOR-PROMPT-COMPLETE: Build every Director
> image prompt the way this lesson builds a creator prompt: assign a
> role or style anchor (a named medium, a named artist's manner, or
> an expert role); name the subject with concrete details and the
> audience or purpose the image serves; pin the numbers — one aspect
> ratio (9:16 vertical unless stated otherwise) and a count whenever
> the prompt describes a series; state exactly one exclusion (one
> thing the image must not contain); and give the facts first (the
> scene, the characters, the setting) before the style instruction.
> Never send a prompt with an unfilled slot or placeholder — no
> (topic), no [niche], no 'insert here'. For a scene/video prompt,
> add one simple action and one camera motion in a separate sentence
> from the scene description."

**Critique check to add (exact behaviour):** in `critique()`, after the
existing checks, add a check named `creator_prompt_complete` that (a)
verifies the prompt contains a role/style anchor token ("in the style
of", "like …", "as a …", or a named medium such as "photorealistic",
"watercolour", "oil painting"), (b) verifies it contains an audience
or purpose clause ("for …" / "to show …"), (c) verifies it contains
an aspect-ratio token ("9:16", "16:9", "1:1"), (d) verifies it
contains exactly one negative constraint ("no …", "without …",
"avoid …") — failing on zero or on two or more, (e) fails if any
bracket or parenthesis placeholder ("(topic)", "[niche]", "insert
here") is left in the prompt, and (f) for a scene/video prompt,
verifies one action verb and one camera-motion token are present in a
separate sentence. The check returns a violation message naming the
first missing element or the offending phrase so `direct()` can
revise the prompt.

**Test that proves it (to be added in the engine test suite):**

- `test_director_creator_prompt_complete()` — calls `direct()` on a
  simple request ("a girl with a long braid standing in the rain") and
  asserts the returned prompt (1) contains a role/style anchor, (2)
  contains an audience or purpose clause, (3) contains an aspect-ratio
  token ("9:16"), (4) contains exactly one exclusion, and (5) contains
  no placeholder.
- `test_critique_rejects_prompt_without_role_anchor()` — calls
  `critique()` on a prompt with subject and setting only ("a
  photorealistic cat on a bed, 9:16") and asserts it reports a
  `creator_prompt_complete` violation naming the missing role/style
  anchor.
- `test_critique_rejects_unfilled_slot()` — calls `critique()` on a
  prompt containing "(topic)" and asserts it reports a
  `creator_prompt_complete` violation naming the leftover slot.
- `test_critique_rejects_two_exclusions()` — calls `critique()` on a
  prompt containing two negative constraints ("no rain", "without
  text") and asserts it reports a `creator_prompt_complete`
  violation.
- `test_critique_rejects_missing_aspect_ratio()` — calls `critique()`
  on a prompt with role, audience and exclusion but no aspect-ratio
  token and asserts it reports a `creator_prompt_complete` violation
  naming the missing aspect ratio.

**Why this is the right integration:** the book's single most reusable
teaching is not any one of its 700 prompts but the shape every good
prompt in the collection shares — role, audience, numbers, format,
facts first, one exclusion, no empty slots. Encoding that shape as one
registry rule plus one critique check turns the whole lesson into a
capability the Pen applies on every image prompt, instead of leaving
it as text in a lesson file.

---

## Honesty Note

- **What was read:** the complete text of *500+ ChatGPT Prompts for
  Creators* (Kumail Mehdi, First Edition, May 2025) as served on
  Scribd document 891943400 — all 5,371 lines of the fetched text,
  lines 0–5371, read in 11 sequential `browser.open` passes over the
  same document page (0–633, 633–1230, 1230–1777, 1777–2323,
  2323–2864, 2864–3397, 3397–3931, 3931–4457, 4457–4982, 4982–5365,
  5365–5371). The page title verified on the first pass matches the
  assigned book: "500+ ChatGPT Prompts for Creators", Kumail Mehdi,
  First Edition May 2025. Coverage: copyright and dedication,
  acknowledgments, preface, introduction with the technique table and
  pro tip, full table of contents, all 25 chapters (1 Introduction,
  2 Bloggers and Content Creators, 3 SEO, 4 Marketing and Copywriting,
  5 Business, 6 Storytelling, 7 Web Development, 8 Students,
  9 Education, 10 Comedy, 11 History, 12 Health and Medicine, 13 Art,
  14 Food and Cooking, 15 Music, 16 Gaming, 17 Pets, 18 Finance,
  19 Health and Fitness, 20 Science, 21 Technology, 22 Sports,
  23 Travel, 24 Five Easy Ways to Write Better Prompts, 25 Wrapping
  Up), the closing FAQ, and the Scribd "Additional Details" block.
  The table of contents runs to print page 77 (Chapter 25 at p. 76,
  FAQ at p. 77).
- **What was NOT read:** nothing of substance. The book has no
  figures to view — it is text only. The Scribd rendering replaces
  hyperlinks with "[Link]" placeholders (notably the publisher link,
  the contact email, and the Chapter 25 upsell link), and it injects
  stray extraction fragments ("/", "m", "co", "g.", "tin", "ilis",
  "lla", "//a", "s:", "tp", "ht") between lines throughout; a few
  individual prompts are garbled or truncated by the extraction (e.g.
  Chapter 6 prompt 2, Chapter 10 prompt 3, Chapter 14 prompt 19). No
  rule in this lesson depends on any garbled line.
- **Counts:** 701 numbered prompts were counted per chapter from the
  fetched text (Blogging 28, SEO 34, Marketing 48, Business 31,
  Storytelling 32, Web Dev 35, Students 32, Education 29, Comedy 35,
  History 32, Health 32, Art 28, Food 32, Music 32, Gaming 27, Pets
  28, Finance 25, Fitness 40, Science 32, Technology 30, Sports 30,
  Travel 29) — the book's "500+" claim holds, with room to spare.
  Bonus unnumbered prompts (the SEO checklist generator, the
  education variations, the comedy and history format-ready lists)
  are not included in the 701. The demo asserts the 701 total.
- **Nature of the book:** this is a prompt collection, not a
  teaching text. Apart from the introduction's technique table, the
  pro tip, and Chapter 24's five tips, the book teaches by example
  only — it never explains *why* a prompt works. This lesson
  therefore extracts general rules from the recurring patterns across
  the collection; it does not list or reproduce the book's prompts.
- **Reservations:** the expert attributions throughout the book
  ("like Neil Patel would", "in the style of Seth Godin", "as Brian
  Dean recommends") are the author's claims, not verified
  endorsements — the named experts did not write or approve these
  prompts. Chapter 25 is an upsell: it promotes a separate 20,000-
  prompt library behind an external link, which was not followed or
  verified. The closing FAQ and "Additional Details" block (including
  the 5.0 rating from 11 ratings) are Scribd-generated metadata, not
  the author's text. The health chapter's own disclaimer — prompts
  are informational only, verify with a licensed professional — is
  carried into Rule 36 of this lesson.
- **No 429 / no block:** the document fetched cleanly on every pass;
  no rate-limit error occurred at any point.
- **Originality:** all rules, exercises and code in this lesson are
  written in my own words. Short functional phrases from the book
  (e.g. "act like an expert in X", "give me step-by-step
  instructions", the five tip headings of Chapter 24, the phase names
  of the workflow chapters, and framework names such as AIDA and PAS)
  are facts and short phrases reused as the lesson's subject matter,
  not copied passages. No prompt from the book is reproduced
  verbatim.
- **Counts:** 36 numbered rules, 10 exercises, demo executed with
  exit 0, 2 figures generated by the demo code.
