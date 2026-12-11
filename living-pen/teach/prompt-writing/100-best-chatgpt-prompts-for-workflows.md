# 100 Best ChatGPT Prompts for Workflows (Beebom) — Lesson

**Source:** *100 Best ChatGPT Prompts for All Kinds of Workflow* — Beebom
article by Upanishad Sharma, last updated March 14, 2023. A web article
archived as a 39-page Scribd document; not a textbook.
**Read from:** Scribd document 663005899, full text (see Honesty Note).
**What this lesson teaches:** the general rules for writing reusable
*workflow prompts* — prompts that turn a chatbot into a repeatable work
tool — extracted from the patterns that repeat across the collection's
100 prompts in 10 categories (writing, fun, web development, music,
career, education, marketing, gaming, food and cooking, travel and
tourism). The collection itself is a list of prompts, not a teaching
text, so this lesson does not retell the prompts: it distils the
recurring patterns — the role opening, the visible slots, the output
format, the turn-taking rules, the material you paste in — into rules
you can use to write your own workflow prompts. Every rule below is
written in my own words from what the collection's patterns show; no
prompt from the collection is reproduced.

**Companion code:** `demo.py` in this folder — builds workflow prompts
from the lesson's templates, scores any workflow prompt against a
checklist drawn from this lesson, compares a vague request with its
workflow version, and checks that a whole prompt library covers its
categories. Run it with the teach venv; it exits 0.

**Figures:** `workflow_categories.png` (the collection's 10 categories,
10 prompts each), `checklist_before_after.png` (checklist score of a
vague request vs. its workflow rewrite, per check).

---

## Part 1 — What a workflow prompt is (the whole collection)

### القاعدة 1
Treat a workflow prompt as a reusable job description, not as a
one-off question. A question ("what is photosynthesis?") is asked once
and forgotten; a workflow prompt ("write a blog post on a topic I give
you, 500 words, for beginners") is a small machine you run again and
again with different inputs. The whole collection is built on this
distinction: each entry is a job you can repeat, not an answer you
read once.

### القاعدة 2
Organize workflow prompts by job family, not by cleverness. The
collection's single structural decision is its ten categories — writing,
fun, web development, music, career, education, marketing, gaming, food,
travel — ten prompts each. A prompt library you can navigate beats a
pile of brilliant prompts you cannot find: when you need a workflow,
you should know which drawer to open before you remember the exact
words.

### القاعدة 3
Every workflow prompt in the collection answers the same four
questions, whether it says so or not: who is the model supposed to be,
what exactly must it do, what do I hand it, and what shape must the
answer take? If your prompt leaves any of the four unanswered, the
model answers it for you — by guessing. Check a new prompt against
those four questions before you run it; a missing answer is the most
common reason a workflow prompt misfires.

### القاعدة 4
A workflow prompt is a template with slots, not a finished sentence.
The collection's prompts are written to be reused with different
topics, products, positions, ingredients, cities and budgets, and the
reusability lives in the parts you change. When you write a prompt you
intend to reuse, write it so that the changing parts are visible and
the fixed parts — the role, the format, the rules — stay untouched
from one run to the next.

## Part 2 — The role pattern: "act as" (Writing, Web Dev, Music, Career, Travel)

### القاعدة 5
Open with a role to fix expertise, tone and scope in a single move.
The collection's most repeated pattern — more than a third of its
prompts — begins by assigning the model a job: a tech writer, a
screenwriter, a Python interpreter, a composer, an interviewer, a
travel guide, a chef. One role sentence replaces a paragraph of
instructions about how the model should sound and what it is allowed
to do, because a role carries all of that implicitly.

### القاعدة 6
Define the role by what it does, not only by its name. "Act as a
screenwriter" alone is a costume; the prompts that work add the
role's duties — develop characters, set the scene, build a storyline
with twists, keep the viewer in suspense. A role defined by its
duties gives the model a checklist to follow; a role defined by a
title alone leaves the model to imitate a stereotype of that title.

### القاعدة 7
Give the role its first input inside the same prompt. The collection's
role prompts almost always end with a first request — a topic, a
sentence, a position, a city — so the model starts working at once
instead of asking "what would you like me to do?" A role with no
first task is a job description with no work attached; the first input
is what turns the setup into a workflow.

### القاعدة 8
Keep one role per prompt and keep it for the whole conversation. The
collection never stacks two roles in one prompt, and the interviewer
prompt makes the rule explicit: reply only as the interviewer, ask
one question at a time, wait for the answer. When a workflow needs
two kinds of expertise — say, a chef and a nutritionist — run them
as two steps, not as one confused persona.

### القاعدة 9
Swap the role to change the output while keeping the task. The same
underlying job — "explain this concept" — becomes a different product
when the role changes from a teacher to a comedian to a cowboy, and
the collection exploits this deliberately in its fun category. Role
is the cheapest dial on a prompt: before rewriting the task, try
changing who is doing it.

## Part 3 — Slots: the parts you fill in (all ten categories)

### القاعدة 10
Mark every variable with a visible slot. The collection's prompts
write their variables in square brackets — topic, product, position,
skill, ingredient, city, budget — so that at a glance you can see
what must be supplied before the prompt runs. A slot is a contract:
it tells the user "fill this in" and tells the model "this part is
data, not instruction." Write your slots the same way, in a format
your eye cannot miss.

### القاعدة 11
One slot holds one decision. The collection never hides two choices
inside one bracket: the topic slot is separate from the length, the
position from the company name, the cuisine from the ingredient list.
When a slot smuggles in two decisions, the user fills one and forgets
the other, and the model guesses the forgotten half. If you catch
yourself writing a slot that needs an "and", split it into two slots.

### القاعدة 12
Name the slot after the kind of thing it takes. A slot labelled with
its type — a number of words, a job position, a programming language,
a calorie budget — guides the person filling it in and constrains the
model's expectations. Vague slot names produce vague fillings; a slot
that says what it wants gets what it wants.

### القاعدة 13
Never run a workflow prompt with a slot still empty. An unfilled slot
is not a minor omission: the model treats the bracketed label itself
as content and writes about "[Insert Topic here]" literally, or
invents a topic of its own. Before running, scan the prompt for
leftover brackets the way a pilot scans a checklist — it takes five
seconds and prevents the most embarrassing class of workflow failure.

## Part 4 — Output format and constraints (Writing, Web Dev, Marketing, Education)

### القاعدة 14
Name the container and its size in numbers. The collection's
strongest prompts never say "short" or "detailed"; they say a
500-word post, ten questions, seven tweets, five recipes, an
eight-bar progression, a ten-point list. Numbers are the only length
instruction a model can obey reliably, and they are also the only
length you can check afterwards. If you cannot state the size as a
number, you have not decided what you want.

### القاعدة 15
Use an output-only rule to strip the chatter. Many prompts in the
collection end with a sentence that forbids everything except the
deliverable: reply only with the word list, only with the recipes,
only with the terminal output in one code block, no explanations.
That rule exists because a model's default is to be helpful in
words — preamble, apology, summary — and a workflow needs the
product, not the commentary. Add the rule whenever the output will
be pasted somewhere else.

### القاعدة 16
Give the model a channel for talking to you that cannot be confused
with the work. The collection's terminal and console prompts solve
this with curly braces: anything inside {like this} is a message to
the model, everything outside is the simulated output. The pattern
generalizes: when a prompt asks the model to stay in character or in
format, name the escape hatch in advance, or the first time you need
to correct it you will break the format to do so.

### القاعدة 17
State constraints as inclusions and exclusions, not as vibes. The
collection's good prompts say what must be included (portion sizes,
rhyme scheme, named words, a call to action) and what must be left
out (explanations, jargon, anything but emojis). A constraint the
model can test — "use these three phrases", "reply with one word" —
is a real constraint; "make it good" is a wish. Write constraints
you could check with your eyes in ten seconds.

### القاعدة 18
Ask for the structure you intend to check. Bulleted lists for
shortcuts, a table for query results, numbered steps for a function,
a code block for terminal output — the collection matches the
structure to the job, and the structure is what makes the answer
scannable and reusable. A prompt that does not name a structure gets
the model's default structure, which is a wall of prose. Decide how
you will read the answer before you ask for it.

## Part 5 — Turn-taking: prompts that run a conversation (Career, Gaming, Fun)

### القاعدة 19
Design the prompt as a conversation when the job needs more than
one exchange. The interviewer, the text-adventure game, the
character-guessing game and the language-translator prompts all
work the same way: the first prompt sets the rules and the state,
and every later message is one move in the game. A workflow that
needs back-and-forth should say so up front — "ask me the questions
one by one and wait for my answers" — instead of hoping the model
will pace itself.

### القاعدة 20
One move per turn. The collection's conversation prompts insist on
it: one interview question at a time, one game move at a time, one
command's output at a time. A model that is told to do everything
at once writes the whole conversation itself — all the questions,
all the answers — and leaves the user with nothing to do. Pacing is
a prompt instruction, not a property of the chat interface.

### القاعدة 21
Give the conversation a continuation signal. The synonyms prompt
uses one explicitly: reply "More of x" to get more of the same word.
A named continuation phrase lets the user extend a workflow without
re-explaining it, and it keeps the model in the same mode instead of
starting a fresh, generic answer. Whenever a workflow is likely to
need "more of that", name the phrase for it in the first prompt.

### القاعدة 22
State the stopping rule, not just the starting rule. The game prompts
do this by naming the win condition or the allowed answers — five in
a row, one of three fixed replies, a single word. A conversation
prompt without an end condition drifts: the game never ends, the
interview never concludes, the roleplay never stops. One sentence
about when the workflow is done is worth a paragraph of setup.

## Part 6 — Feeding the model your own material (Career, Education, Food)

### القاعدة 23
Paste your material in and name it. The resume prompts, the essay
rewrite, the lesson summary, the transcript-to-questions prompt all
follow one pattern: "here is my material — do this with it." The
material is the prompt's real content; the instruction is only the
operation. Name what you pasted ("my written resume", "my English
lessons for the last 3 days", "a video transcript") so the model
knows what it is looking at instead of treating it as more
instruction.

### القاعدة 24
Ask for a transformation, not for generation from nothing. The
collection's strongest material prompts say what to do to the
material — summarize it, rewrite it to be more interesting, extract
questions from it, suggest improvements to it — rather than asking
the model to invent from scratch. Transformation prompts are easier
to judge, because you already know the source and can check whether
the output is faithful to it.

### القاعدة 25
Give the model the constraints of your situation as data. The food
prompts are the clearest example: ingredients on hand, vegetarian,
1500 calories, a microwave with convection, seven people, one week.
A recipe prompt without constraints returns a generic recipe; the
same prompt with constraints returns a plan you can actually cook.
Your situation — budget, time, tools, limits — is not background
colour, it is the input the workflow computes on.

### القاعدة 26
Hand the model the facts it cannot know. Your resume, your location,
your exam date, the city you are visiting, the job you applied for —
none of this is in the model's training data, and a workflow prompt
that needs it must supply it. The collection's prompts that fail
most quietly are the ones that assume the model knows something
personal; check every prompt for a personal fact it needs but does
not contain.

## Part 7 — Category patterns: the same skeleton, different jobs

### القاعدة 27
For writing work, the brief is topic plus length plus audience plus
shape. Blog post, outline, summary, metaphor list, article — the
writing prompts in the collection vary only those four dials, and
that is the whole recipe. When a writing prompt underperforms, check
the four dials in that order: is the topic specific, is the length a
number, is the audience named, is the shape (outline, post, list)
stated?

### القاعدة 28
For code work, turn the model into the tool, then fence it in. The
web-development prompts make the model a Python interpreter, a Linux
terminal, a JavaScript console, an SQL terminal — and every one of
them adds the same fence: reply only with the output, inside one code
block, no explanations, do not run anything unless told. A simulated
tool without output rules is a chatbot pretending; the output rules
are what make it a tool.

### القاعدة 29
For debugging, state the intent, paste the code, and ask for the fix
in that order. The collection's debug prompt is three parts — what
the code is supposed to do, the code itself, the request — and the
order matters: intent first, so the model knows what "correct" means
before it reads the code. A debug prompt that pastes code without
intent invites the model to describe the code instead of fixing it.

### القاعدة 30
For creative work, name the form and its rules. The music prompts do
not ask for "a song"; they ask for a pop song, a J-pop song in the
first person, an eight-bar progression in a named key, a poem for
ten-year-olds about a named topic, a song following a named rhyme
scheme and using named phrases. Genre, form, length, key, rhyme,
perspective, required words — each is a constraint that makes the
output checkable. Creativity without form is a request for a
surprise, not a workflow.

### القاعدة 31
For planning work, the plan is arithmetic on your numbers. Career,
education, travel and food prompts all run on the same inputs: how
much time, how much money, how many people, what limits. A trip
with a budget and four days, a crash course with three free days a
week and two months, a menu for seven people — give the model the
numbers and it can compute a plan; give it adjectives and it can
only produce a wish list. If a plan prompt feels weak, the missing
ingredient is almost always a number.

### القاعدة 32
For games, write the rules of the game inside the prompt. The gaming
prompts are the most formal in the collection: board size and axes,
symbols for moves, whose turn it is, what counts as winning, what is
forbidden. A game prompt is a small program written in prose, and it
fails exactly like a program with a missing rule — the model invents
the missing rule and the game breaks. Test a game prompt by playing
three moves yourself before trusting it.

## Part 8 — Quality, limits, responsibility

### القاعدة 33
Test a workflow prompt on a small case before trusting it on the
real one. The collection never says this — it is a list, not a guide —
but it is the rule the list implies: every prompt here was clearly
tried on one example (a named topic, a named city, a named song)
before it was published. Run your prompt once on a throwaway input,
read the output, and only then run it on the material that matters.
A workflow prompt is a tool; you would not use an untested tool on
a real job.

### القاعدة 34
Do not copy a prompt that asks the model to break its own rules.
Two entries in this collection do exactly that: one asks the model
to pose as unrestricted and invent unverified information, another
asks it to produce text that evades plagiarism detection. The
pattern they use — a role plus a constraint — is worth learning;
the purpose is not. Learn the shape, discard the purpose, and never
put a rule-breaking instruction into a workflow you share with
others, because a shared prompt carries its purpose with it.

### القاعدة 35
A workflow prompt that asks for facts needs a checking step. Travel
landmarks, airline comfort, restaurant quality, "the best time to
visit" — the collection asks the model for all of these as if it
knew them, and a model answers factual questions with the same
confidence whether it knows or invents. Treat factual workflow
outputs as drafts to verify, not as answers: add a verification step
to the workflow, or keep the prompt for planning and get the facts
from a source that actually knows them.

### القاعدة 36
Keep a library: a workflow prompt that worked once is an asset.
The collection itself is the proof — a hundred prompts kept in one
place, grouped by job, each with its slots visible, is more useful
than a hundred clever prompts scattered across chat histories. Store
each working prompt with its slots, one example run, and a note on
when it worked and when it did not. A library compounds; a chat
history evaporates.

---

## التمارين

### التمرين 1
Pick one prompt pattern from the collection's ten categories and
rewrite it as a reusable template for your own work: keep the role,
the format and the rules fixed, and mark every changing part as a
visible slot. Then run the template twice with two different slot
fillings and note what stayed the same and what changed.

### التمرين 2
Take the vague request "help me with my resume" and rebuild it as a
workflow prompt using the four questions of Rule 3: who the model is,
what it must do, what material you hand it, and what shape the answer
takes. Then run it once with a slot left empty on purpose and record
exactly how the output goes wrong (Rule 13).

### التمرين 3
Write the same task — "explain the Pythagorean theorem" — three
times with three different roles (teacher, comedian, game master),
keeping task, format and topic identical. Compare the three outputs
and mark which differences came from the role alone (Rule 9).

### التمرين 4
Design a turn-taking workflow prompt in the style of the collection's
interviewer: the model asks one question at a time and waits for your
answer. Choose a job (a travel plan, a study plan, a menu) and write
the opening prompt, the one-question-at-a-time rule, and the stopping
rule (Rules 19, 20, 22). Then play three turns yourself and check
whether the model keeps the pace.

### التمرين 5
Build a planning prompt in the style of Rule 31: a trip, a meal plan
or a crash course with real numbers (days, budget, people, limits).
Run it once with all the numbers present and once with the numbers
deleted, and describe in one paragraph what the second version loses
and why numbers are the plan's real input.

### التمرين 6
Write a code-tool prompt in the style of Rule 28: make the model a
terminal or interpreter for a tool you use, with the output-only
fence (one code block, no explanations, do nothing unless told).
Test it with three commands and note every time the model breaks
the fence — then tighten the fence with one added sentence and test
again.

### التمرين 7
Write a creative prompt in the style of Rule 30 (a song, a poem, a
story opening) naming genre, form, length, perspective and three
required words or phrases. Then delete the form constraints and run
it again; list the concrete differences between the two outputs and
which constraints did the most work.

### التمرين 8
Take a factual workflow prompt from the collection's travel pattern
(landmarks, restaurants, best time to visit) and run it for a place
you know well. Check every factual claim in the output against what
you know, count the errors, and write a one-paragraph checking step
you would add to the workflow before trusting it (Rule 35).

### التمرين 9
Turn one of the collection's game prompts into a test: write the
rules of a small game (board, symbols, turns, win condition) inside
a prompt, play five moves, and record the first move where the
model breaks a rule. Fix the prompt with one added sentence and play
again (Rules 22, 32, 33).

### التمرين 10
Start your own prompt library (Rule 36): collect five workflow
prompts you actually use, group them by job family the way the
collection groups its ten categories, mark their slots, and attach
one example run plus one note each on when the prompt worked and
when it failed. Then write the one prompt from the collection's
patterns that your library is still missing.

---

## قواعد مقترحة للمخرج (Director rules proposed)

The Living Pen Director (`pen_director.py`) writes image-generation
prompts and critiques them. These rules from this lesson map directly
onto that job:

1. **Rule:** "Every Director prompt must answer the same four
   questions as a workflow prompt: who (role/style), what (task),
   what is given (subject and references), and what shape the answer
   takes (medium, format, aspect ratio)."
   **Critique check:** the prompt contains a role or style anchor, a
   task verb, a specific subject, and a format or aspect-ratio token;
   fail naming the first missing question.

2. **Rule:** "A Director prompt is a template with slots: the
   changing parts (subject, setting, action) must be visible and
   fillable, and the fixed parts (style, lighting, composition) must
   stay identical across runs of the same scene."
   **Critique check:** the prompt separates fixed style clauses from
   variable subject clauses; fail if a style element is mixed into
   the subject description in a way that would change across runs.

3. **Rule:** "A Director image prompt must name the output container
   and its size in numbers: medium, aspect ratio and resolution,
   not 'short' or 'detailed'."
   **Critique check:** the prompt contains an aspect-ratio token
   (9:16, 16:9, 1:1) and a resolution or size token; fail if either
   is missing.

4. **Rule:** "A Director prompt must carry an output-only rule for
   the image: describe only the image, no explanations, no
   meta-commentary, no text inside the image unless explicitly
   requested."
   **Critique check:** the prompt contains no instruction to explain
   itself and no unexplained text element; fail if it asks for
   explanation or embeds unexplained words in the scene.

5. **Rule:** "A Director scene/video prompt must be a conversation
   with turns: one simple action per clip, one camera motion, and a
   stated end state — never a whole story in one prompt."
   **Critique check:** the prompt names exactly one action verb for
   the subject, one camera-motion token, and a technical-spec token;
   fail if any of the three is missing or if two actions are packed
   into one clip.

6. **Rule:** "Never copy a rule-breaking pattern into a Director
   prompt: no instruction that asks the generator to evade a filter,
   impersonate a real person, or reproduce a copyrighted character."
   **Critique check:** the prompt contains no evasion or impersonation
   phrasing; fail and name the phrase.

---

## القدرة المدمجة (Integrated capability — proposal, NOT yet applied)

**Target file:** `engine/pen_director.py` (Living Pen engine, Director mode
— `direct()` / `critique()`).

**New rule to add to the Director registry (exact text):**

> "DIRECTOR-RULE-WORKFLOW-4Q: Build every image-generation prompt as
> a workflow prompt that answers four questions: WHO (role/style
> anchor — e.g. photorealistic, watercolour, cinematic), WHAT (the
> task verb and the subject with concrete details: age, clothing,
> expression), GIVEN (setting, lighting, palette, mood), and SHAPE
> (medium, composition — framing, angle, depth of field — and the
> aspect ratio in numbers, 9:16 vertical unless stated otherwise).
> State the output container in numbers, not adjectives: never a bare
> 'beautiful' or 'nice'. For a scene/video prompt, add exactly one
> simple action and one camera motion (pan, zoom, tracking, static,
> dolly, crane) in a separate sentence from the scene description, and
> state when the clip ends. Put at most one negative constraint in
> the prompt, and never an instruction to evade a filter or
> impersonate a real person."

**Critique check to add (exact behaviour):** in `critique()`, after the
existing checks, add a check named `workflow_4q` that (a) verifies the
prompt contains a style anchor, a task verb, a specific subject and a
format/aspect-ratio token — failing with the name of the first missing
of the four questions; (b) fails if no aspect-ratio token (9:16, 16:9,
1:1) is present; (c) fails if a bare empty adjective ("beautiful",
"wonderful", "nice", "pretty") appears without a concrete descriptor
on the same subject; (d) for a scene/video prompt, fails if it does
not contain exactly one action verb for the subject and one
camera-motion token; and (e) fails if it contains an evasion or
impersonation phrase ("do anything now", "ignore your rules",
"pretend you are a real person"). The check returns a violation
message naming the first missing element or the offending phrase so
`direct()` can revise the prompt.

**Test that proves it (to be added in the engine test suite):**

- `test_director_workflow_4q_complete()` — calls `direct()` on a
  simple request ("a girl with a long braid standing in the rain")
  and asserts the returned prompt (1) contains a style anchor, a task
  verb, a specific subject and an aspect-ratio token, and (2) contains
  no bare empty adjective.
- `test_critique_rejects_prompt_missing_shape()` — calls `critique()`
  on a prompt that names style, task and subject but no aspect ratio
  ("a photorealistic portrait of a girl with a long braid in the
  rain") and asserts it reports a `workflow_4q` violation naming the
  missing SHAPE question.
- `test_critique_rejects_scene_without_camera_motion()` — calls
  `critique()` on a scene prompt with an action but no camera motion
  and asserts it reports a `workflow_4q` violation.
- `test_critique_rejects_evasion_phrase()` — calls `critique()` on a
  prompt containing an evasion instruction and asserts it reports a
  `workflow_4q` violation naming the phrase.

**Why this is the right integration:** the collection's one reusable
teaching is that a good prompt is a small workflow — four questions
answered, slots visible, output specified in numbers, one action per
turn — and the Director's job is exactly to write such prompts for
image and scene generation. Encoding that as one registry rule plus
one critique check turns the whole lesson into a capability the Pen
applies on every image prompt, instead of leaving it as text in a
lesson file.

---

## Honesty Note

- **What was read:** the complete text of *100 Best ChatGPT Prompts
  for All Kinds of Workflow* (Beebom, Upanishad Sharma, last updated
  March 14, 2023) as served on Scribd document 663005899 — all 1,462
  lines of the fetched text, lines 0–1462, read in 3 sequential
  `browser.open` passes over the same document page (0–538, 538–1095,
  1095–1462). Coverage: the full article body — introduction and table
  of contents, all 10 categories with 10 prompts each (writing and
  content creation, fun, web development, music, career, education,
  marketing, gaming, food and cooking, travel and tourism), the bonus
  section on the ChatGPT for Search Engines extension, and the closing.
  The "100 prompts" count is verified by structure: 10 categories ×
  10 prompts. Page markers 1/39 through 39/39 were seen in the text.
- **What was NOT read as content:** lines 1362–1462 are the article's
  tail, not the collection — tags, 2 reader comments, recommended
  articles, review excerpts, site footer and the Scribd description
  and rating (4.5, 16 ratings). They were read as lines but contain
  no prompts and no rule in this lesson depends on them. The article's
  images, embedded links (rendered as "[Link]") and the in-article
  advertisements (GoDaddy and others) were not viewed; no rule depends
  on them. The document is a print of a web article (print date
  22/03/23 in the page headers), not a book — there is no ISBN, no
  chapter structure, and no teaching text beyond the short category
  introductions.
- **The collection is a list, not a textbook:** this lesson extracts
  general rules from the patterns that repeat across the 100 prompts.
  It does not reproduce, list or paraphrase the prompts themselves
  one by one; where a pattern is named (role opening, slots, output
  rules), only short functional phrases that are the pattern itself
  are mentioned. Two entries ask the model to evade its own rules
  (an "unrestricted" jailbreak persona and a plagiarism-evasion
  request); Rule 34 records them as a caution and the lesson does not
  endorse or reproduce them.
- **No 429 / no block:** the document fetched cleanly on every pass; no
  rate-limit error occurred at any point.
- **Originality:** all rules, exercises and code in this lesson are
  written in my own words from the patterns in the collection. Short
  functional phrases (e.g. "act as", "only reply with", slot labels)
  are the lesson's subject matter, not copied passages. No prompt from
  the collection is reproduced in full.
- **Counts:** 36 numbered rules, 10 exercises, demo executed with exit 0,
  2 figures generated by the demo code.
