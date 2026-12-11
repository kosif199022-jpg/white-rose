# ChatGPT for Software Developers — Lesson

**Source book:** *ChatGPT for Software Developers* (Sergio Pereira,
O'Reilly live training course, 2023). A slide-based training: about 96
slides, 16 use cases in 5 situations, each use case with a context
explanation, a live prompt, the result, and an exercise template.
**Read from:** Scribd document 772277253, full fetched text (see Honesty
Note).
**What this lesson teaches:** what ChatGPT is and why developers use it,
the three risks you must guard against before pasting any code, and the
16 concrete use cases — brainstorming and boilerplate when starting a
project, explaining / debugging / refactoring code you inherited,
pair-programming on daily work (review, comments, tests), offloading the
tedious jobs (naming, regexes, test data, format conversion,
documentation), and using it to land a job (take-home challenges, mock
interviews). Every rule below is written in my own words from what the
course actually teaches; no passage of the course is copied.

**Companion code:** `demo.py` in this folder — builds all 16 developer
prompts from the course's exercise templates, scans a prompt for the
forbidden secret types, scores a developer prompt against a checklist
drawn from this lesson, routes a job description to the right use case,
and simulates the review discipline. Run it with the teach venv; it
exits 0.

**Figures:** `use_case_map.png` (the 16 use cases across the 5
situations), `risk_table.png` (the 3 risks and the guard for each).

---

## Part 1 — What ChatGPT is (Introduction)

### القاعدة 1
Know what you are dealing with: ChatGPT is a conversational model that
launched on 30 November 2022 and reached a million users in days and a
hundred million soon after — not because it is a search engine, but
because it answers in full, usable text. Treat it as a fast, tireless
junior colleague you can talk to in plain words, not as a database that
returns facts.

### القاعدة 2
Use it where it actually helps a developer. The course's list is the
working map of this whole lesson: breaking down requirements,
researching implementation options, creating boilerplate and repetitive
code, helping with difficult syntax, reviewing code, and generating tests
and documentation. If a task is not on that map, ask first whether the
model is the right tool for it at all.

### القاعدة 3
Remember who else uses it: writers, support staff, educators, marketers,
researchers — and developers. The point is not that the tool is special
to programming; it is that the same conversational skill transfers, and
the developer who learns to instruct it well gets the same leverage in
every other part of the job.

### القاعدة 4
Measure the promise honestly. The course's claim is that tasks which
took three hours can take a few minutes — and the honest version of that
claim is that the *first draft* takes a few minutes. The review, the
correction and the responsibility for the result still take your time;
the saving is real, but it is a saving on drafting, not on thinking.

## Part 2 — The three risks (before any prompt)

### القاعدة 5
Treat every prompt as public. Whatever you send to ChatGPT can end up in
training data and can surface, in part, in answers given to other users.
So before pasting anything, ask: would I be comfortable posting this on
a public forum like StackOverflow? If the answer is no, it does not go
in the prompt.

### القاعدة 6
Never put secrets in a prompt — no exceptions, no "just this once."
The forbidden list is short and absolute: authentication credentials,
API keys, client data, information about internal processes or business
logic, and any confidential company information. Paste those and you may
be breaking the confidentiality clauses in your own employment contract,
not just being careless.

### القاعدة 7
Paste isolated functions only. The course repeats this on almost every
use case, and it is the practical form of Rule 6: one function, stripped
of anything sensitive, is enough for the model to explain, debug, review
or document. A whole repository is never the right unit — it is too much
context, too much exposure, and too much for the model to reason about
reliably.

### القاعدة 8
Respect the knowledge cut-off. The model the course was built on stops
at September 2021: it will answer about a framework as it was then, so
if the current version is 20 and the model knows version 16, its answer
is confidently out of date. This risk is harmless for greenfield work
and older stacks, and dangerous exactly where you depend on recent
events — framework updates and security patches. Check the version
yourself; never let the model be your source of truth about what is new.

### القاعدة 9
Expect wrong or incomplete answers — confidently delivered. Even with
the best prompt the model sometimes gets it wrong, and it never sounds
unsure when it does. Apply your best critical thinking and review its
output with at least the same diligence you would use on a colleague's
pull request.

### القاعدة 10
Ask follow-up questions instead of accepting or discarding. When an
answer is wrong or incomplete, the repair is usually a question, not a
new prompt from scratch: point at the part that fails, restate the
requirement it missed, and ask again. A developer who only ever asks
once gets the model's first guess; a developer who follows up gets its
best work.

## Part 3 — Starting a new project (use cases 1–3)

### القاعدة 11
Brainstorm implementation ideas before you write code. When a new task
arrives, hours can disappear into searching for the best technology, the
best use of an external API, or the best database. Ask the model for the
options first, then the trade-offs of each, and only then for boilerplate
— options, then trade-offs, then code, in that order.

### القاعدة 12
Make the brainstorm prompt concrete: name the task in your own words and
list the options you are actually considering, then ask for the trade-offs
of each option. "Should I use PostgreSQL or MongoDB for a task-management
API?" produces a useful comparison; "what database should I use?"
produces a generic essay. The options you list are what focus the answer.

### القاعدة 13
Generate the test cases for the requirements before you code. Writing
the test plan first — as part of a TDD process or simply as good practice
— is a way of understanding the requirements better, and the model can
speed up that ramp-up. Give it the requirements as a list and name the
test format you follow, so the plan it returns is one your team can
actually use.

### القاعدة 14
Generate boilerplate with the stack named, not implied. To scaffold a
new app from scratch, tell the model what the app must do and name the
languages, frameworks and versions you want — the course's example is a
proof of concept integrating with a partner API. A scaffold built on the
wrong stack is worse than no scaffold, because you will spend the saved
time undoing it.

## Part 4 — Picking up code from someone else (use cases 4–6)

### القاعدة 15
Ask the model to explain code you inherited, instead of reading
undocumented spaghetti line by line. The classic case is landing on a
project whose original developer has left and whose code has no comments:
paste one key function, isolated and cleaned, and ask for an explanation
of each line, each function, and the snippet as a whole.

### القاعدة 16
Ask for three levels of explanation at once — line, function, whole
snippet — because each level catches a different misunderstanding. A line
explanation tells you what happens; a function explanation tells you why
it is grouped that way; the overall explanation tells you what the code
is for. One level alone leaves you guessing at the other two.

### القاعدة 17
Find bugs by stating the desired behaviour first. Most of a developer's
time goes to tracking down bugs, and the model helps only if it knows
what "correct" means: describe what the code should do, then paste the
code. Without the requirement, the model can only guess which behaviour
is the bug and which is intended.

### القاعدة 18
Refactor across languages and versions through the model, but keep the
unit small. Rewriting code from JavaScript to Python, or updating a
framework version inside the same language, is a good job for the model
— one isolated function at a time, with the target language, framework
and preferences named. A whole-file rewrite hides the places where the
translation silently changed meaning.

## Part 5 — Pair programming on daily work (use cases 7–9)

### القاعدة 19
Use the model as your first code reviewer, before opening the pull
request. Review cycles with colleagues take long lead times, and the
regression loops force context switching; a model review is instant. It
points at improvements and suggests an improved version — and you still
send the result to a human reviewer afterwards, having already fixed the
obvious problems.

### القاعدة 20
Tell the reviewer what to focus on. "Write a code review for this code"
returns a generic review; "focusing on readability and error handling"
returns a review you can act on. The focus is the instruction — without
it the model reviews everything shallowly instead of something deeply.

### القاعدة 21
Let the model write the comments, then correct them yourself. Under
tight deadlines, commenting is the standard that gets compromised first;
the model can draft clear comments following your named commenting
standard, inside a code block, and your job becomes reviewing and fixing
them before the PR — a much cheaper job than writing them from scratch.

### القاعدة 22
Generate test cases for code you have already written, the same way you
generate them for requirements. Name the cases to be tested, the unit
testing guidelines to follow, and the language and framework the tests
must be written in. Then review the generated tests the way you would
review a colleague's tests — a generated test that never fails is not a
test.

## Part 6 — Offloading the tedious work (use cases 10–14)

### القاعدة 23
Let the model pick names, and ask it to rewrite the code with them.
Naming is where perfectionism turns into paralysis by analysis: a few
minutes per variable, multiplied across a codebase. Ask for relevant
names for the variables and functions, and have the model return the
whole snippet rewritten with its suggestions, enclosed in a code block —
so you judge the names in context, not as a list.

### القاعدة 24
Offload hard syntax to the model: regular expressions, cron expressions
and anything else where you must speak machine language. Describe what
the pattern must match in plain natural language — "a valid email
address", "every weekday at 9am" — and let the model produce the syntax.
It is faster than most online widgets, and unlike a widget it can explain
the pattern it produced.

### القاعدة 25
Never trust generated syntax without testing it. A regex or a cron
expression is exactly the kind of output the model gets subtly wrong
while sounding certain (Rule 9). Run the pattern against examples that
should match and examples that should not, before it reaches production.

### القاعدة 26
Generate test data instead of typing it or scripting it. Dummy data for
a few rows can be typed by hand and a large volume can be scripted, but
both are tedious; the model can produce SQL insert statements for named
tables, a named number of entries, and named data rules, in seconds.
Name the schema (the create statements), the row count, and what the data
must look like — realistic names, valid ranges, no real client data.

### القاعدة 27
Convert file formats through the model instead of hunting for a widget
or writing a one-off script. Long reference files and provider payloads
often need to move from one format to another — XML to JSON is the
course's example. Name the current format and the target format, paste
the file, and ask for the answer enclosed in a code block. And remember
Rule 6: strip sensitive company data from the payload before pasting it.

### القاعدة 28
Generate documentation for code you have written, following guidelines
you name. Nobody wants to spend the time writing it, but the future
reader — including your future self — works without context. Tell the
model what the documentation must include (parameters, return value,
examples, edge cases), paste the code, and then review and correct the
result before the PR, exactly as with comments and tests.

## Part 7 — Interviewing for a new job (use cases 15–16)

### القاعدة 29
Use the model on take-home interview challenges — and be ready to defend
the solution. A take-home challenge is done on your own time, so the
model can give you implementation ideas and actual code for it. The
follow-up interview exists precisely to test whether you understand what
you submitted, so use the model to learn the solution, not to rent one.

### القاعدة 30
Practise interviews with a mock interviewer, not with a search engine.
Most developers are introverted and interviewing does not come naturally,
so practice is the fix — and a model that impersonates a named interviewer
from a named company and asks questions from a real job description is a
better sparring partner than hours of Googling. Name your job title, the
interviewer's role, the company, the number of questions, and paste the
relevant excerpt of the job description.

### القاعدة 31
Make the mock interview specific to the job, or it is generic practice.
The job description excerpt is what turns "ask me interview questions"
into an interview for *this* role: the responsibilities and skills listed
there are the questions the real interviewer will ask from. A mock
interview without it rehearses confidence, not the job.

## Part 8 — How to write the prompts (the craft behind all 16)

### القاعدة 32
Write every developer prompt from the same skeleton: task, then
constraints, then the code or requirements. Look at the course's exercise
templates and the pattern is visible in all sixteen: say what you want,
say how it must be done (format, standard, stack, guidelines), then give
the material. A prompt that jumps straight to the code with no task
leaves the model to guess the job.

### القاعدة 33
Name the output container every time: "your response should be enclosed
in a code block" appears in the templates for commenting, naming, format
conversion — and it should appear in yours too whenever the answer is
code. A model that returns code mixed with prose forces you to extract
it by hand; a model told to use a code block returns something you can
copy.

### القاعدة 34
Fill every slot of the template before you send it. Each template has
bracketed slots — [language and framework], [test format guidelines],
[requirements], [code you want reviewed] — and an empty slot is a
decision handed to the model. The quality of the answer is set by the
quality of what you put in the brackets, not by the wording around them.

### القاعدة 35
Work at function level, never at repository level. This is the course's
closing technical rule and the one that makes all the others safe: the
model is better used on an isolated function than on a whole repository.
A function fits in its working memory, can be reviewed properly, and
carries little confidential surface; a repository fits in none of those.

## Part 9 — Takeaways

### القاعدة 36
Remember the closing line, and act on it: "AI won't take our jobs.
Humans who leverage AI will outcompete those who don't!" The course's own
takeaways are the summary of this lesson — ChatGPT can help, a lot;
tasks that took three hours can take a few minutes; it has known
limitations and risks; it is better used on an isolated function than on
a repository; and AI tools are in their infancy, so they will likely get
better. The advantage goes to the developer who learns the leverage
early, with the risks in view.

---

## التمارين

### التمرين 1
You inherit an undocumented function from a developer who left the
company. Write the use-case-4 prompt for it: ask for an explanation of
each line, each function and the overall snippet — and first strip the
function of anything sensitive, following Rule 7. List exactly what you
removed before pasting.

### التمرين 2
Write the use-case-1 brainstorm prompt for a real decision you face
("I need to build … Should I …? Explain the trade-offs of each
option."). Then write the same request with the options deleted, and in
one paragraph explain why the second version's answer would be generic.

### التمرين 3
Take a function with a bug and write the use-case-5 prompt: state what
the code should do, then paste the code. Then deliberately write a bad
version that pastes the code with no statement of desired behaviour, and
note which wrong "bug" the model would be free to report.

### التمرين 4
Write a use-case-7 code-review prompt for a pull request you are about
to open, naming the focus (for example readability and error handling).
Then write a use-case-8 comment prompt and a use-case-9 test prompt for
the same code, and check that the three prompts name the same stack and
standard — if they disagree, fix them.

### التمرين 5
Describe in plain words a regular expression you need (for example a
valid email address or a date in YYYY-MM-DD), using the use-case-11
template. Then write five test strings — three that must match, two that
must not — and explain why Rule 25 forbids shipping the generated regex
before running those tests.

### التمرين 6
Write a use-case-12 prompt that generates 50 rows of SQL dummy data for
a table you invent (users, orders or products): give the CREATE TABLE
statement, the row count, and the data rules. Then scan your prompt with
the lesson's forbidden list and confirm it contains no real client data.

### التمرين 7
Write a use-case-13 prompt converting a short XML snippet to JSON,
asking for the answer in a code block. Then write a use-case-14 prompt
generating documentation for the same snippet's parser function, listing
the guidelines the documentation must follow. Compare the two prompts:
which slots do they share, and which are different?

### التمرين 8
Write a use-case-3 boilerplate prompt for a proof of concept: name what
the app must do and the exact languages, frameworks and versions. Then
delete the versions from the prompt and, using Rule 8, explain what
out-of-date answer the model could now give you.

### التمرين 9
Write a use-case-16 mock-interview prompt: your job title, the
interviewer's role, a brief company description, the number of
questions, and an excerpt of a real job description. Then answer the
first question it would ask in your own words, and note one gap in your
answer the follow-up interview would expose.

### التمرين 10
Take a prompt you wrote recently for coding help and score it with the
lesson checklist in `demo.py` (isolated function, desired behaviour,
stack named, output format, follow-up). Rewrite it until it scores 5/5,
changing one element at a time — and run `scan_for_secrets()` on the
final version to confirm it carries nothing forbidden.

---

## قواعد مقترحة للمخرج (Director rules proposed)

The Living Pen Director (`pen_director.py`) writes image-generation
prompts and critiques them. These rules from this lesson map onto that
job — the course is about instructing a model, and the Director is a
prompt-writer:

1. **Rule:** "Every Director prompt must state the desired behaviour
   before the material — one sentence saying what the image must do or
   show — then the subject details, never the subject alone."
   **Critique check:** the prompt contains a task verb plus a desired-
   outcome clause before the subject description; fail if the subject
   appears with no stated intent.
2. **Rule:** "Work at one scene at a time, never a whole story: a
   Director prompt describes one isolated scene, the way the course
   works on one isolated function, not a repository."
   **Critique check:** the prompt contains one scene only (one setting,
   one action); fail if it names two settings or two separate actions.
3. **Rule:** "Name the output container: every Director prompt must
   state the aspect ratio and the medium (photorealistic / painting /
   illustration) explicitly, the way the course's templates demand a
   code block."
   **Critique check:** the prompt contains an aspect-ratio token and a
   medium token; fail naming the missing one.
4. **Rule:** "Review the generated image like a colleague's PR: the
   Director must ask a follow-up (a critique question) after every
   generation instead of accepting the first result."
   **Critique check:** a generation is not accepted until `critique()`
   has been called on it; fail an accept-without-critique.
5. **Rule:** "Never paste secrets into a prompt — and for the Director
   that means never letting a real person's name, photo reference or
   private detail leak into a generated-image prompt unless the owner
   supplied it for that image."
   **Critique check:** the prompt contains no personal identifier
   (real name, handle, private detail) that was not in the brief; fail
   and name it.

---

## القدرة المدمجة (Integrated capability — proposal, NOT yet applied)

**Target file:** `engine/pen_director.py` (Living Pen engine, Director mode
— `direct()` / `critique()`).

**New rule to add to the Director registry (exact text):**

> "DIRECTOR-RULE-DEV-PROMPT-DISCIPLINE: Build every Director prompt the
> way Pereira builds a developer prompt: state the desired behaviour
> first ('show …', 'depict …'), then the constraints (medium, style,
> aspect ratio, one negative constraint at most), then the subject
> details. Describe exactly one scene — one setting, one simple action —
> never a whole story or two scenes at once. Name the medium and the
> aspect ratio explicitly (9:16 vertical unless stated otherwise). After
> every generation, run critique() and ask one follow-up question about
> the result before accepting it; never accept the first image
> unchecked, because the model is confidently wrong sometimes. Never
> carry a real person's name, handle or private detail into a prompt
> unless the owner's brief supplied it for that image."

**Critique check to add (exact behaviour):** in `critique()`, after the
existing checks, add a check named `dev_prompt_discipline` that (a)
verifies the prompt opens with a desired-behaviour clause (a task verb
such as show/depict/portray/render followed by the outcome) before the
subject details, (b) fails if the prompt names two different settings or
two separate actions (more than one scene), (c) fails if no aspect-ratio
token (9:16, 16:9, 1:1, 4:5) or no medium token (photorealistic,
painting, illustration, digital art) is present, naming the missing one,
(d) fails if more than one negative constraint ("no …", "without …",
"avoid …") is present, and (e) fails if the prompt contains a personal
identifier (a real name or handle) that was not present in the brief.
The check returns a violation message naming the first failing element
so `direct()` can revise the prompt.

**Test that proves it (to be added in the engine test suite):**

- `test_director_dev_discipline_complete()` — calls `direct()` on a
  simple request ("a girl with a long braid standing in the rain") and
  asserts the returned prompt (1) opens with a desired-behaviour verb,
  (2) names one scene only, (3) contains an aspect-ratio token ("9:16")
  and a medium token, and (4) contains at most one negative constraint.
- `test_critique_rejects_two_scenes()` — calls `critique()` on a prompt
  describing two settings ("a girl in the rain, then the same girl in a
  desert at noon") and asserts it reports a `dev_prompt_discipline`
  violation for the second scene.
- `test_critique_rejects_missing_aspect_ratio()` — calls `critique()` on
  a prompt with subject, setting and lighting but no aspect-ratio token
  and asserts it reports a `dev_prompt_discipline` violation naming the
  missing aspect ratio.
- `test_critique_rejects_leaked_handle()` — calls `critique()` on a
  prompt containing a handle that was not in the brief and asserts it
  reports a `dev_prompt_discipline` violation naming the leaked
  identifier.

**Why this is the right integration:** the course's most transferable
teaching is not any single use case but its prompting discipline —
desired behaviour first, named constraints, one isolated unit, output
container stated, review before accepting, secrets never pasted. That
discipline is exactly what the Director needs when it writes
image-generation prompts: one scene, fully specified, critiqued before
it is accepted. Encoding it as one registry rule plus one critique check
turns the whole lesson into a capability the Pen applies on every image
prompt, instead of leaving it as text in a lesson file.

---

## Honesty Note

- **What was read:** the complete fetched text of *ChatGPT for Software
  Developers* (Sergio Pereira, O'Reilly) as served on Scribd document
  772277253 — all 986 lines, lines 0–986, read in 2 sequential
  `browser.open` passes over the same document page (0–623, 623–986).
  The page title verified on open matches the book: "Chatgpt For
  Software Developers: Sergio Pereira". Coverage: author intro, learning
  objectives, the 3 risks, the 16 use cases with their context
  explanations and all 16 exercise prompt templates (in text), the 5
  situation groups, key takeaways, course outcomes, and the closing
  quote. The document is a slide deck: the fetched text carries the
  slide numbers 1–96, and the book is about 96 slides (the task's "16
  use cases" figure is confirmed; no print page count exists for a slide
  course and none is asserted).
- **What was NOT read:** the live demo content on the "Prompt:" and
  result slides. Each of the 16 use cases has slides headed "Prompt" and
  a following result slide, but the actual prompt bodies and the
  ChatGPT answers on those slides are screenshots/images — their text is
  not present in the Scribd text extraction, only the slide headings and
  numbers. The 16 exercise templates (the "Use the prompt template"
  slides) ARE in the extracted text and carry the actual prompt wording
  the course teaches, so every template-based rule in this lesson is
  grounded in readable text; no rule in this lesson claims to quote a
  live demo prompt or a ChatGPT result that was not readable. Slide
  images, charts (e.g. the Pragmatic Engineer productivity slide) and
  the author's photo were not viewed. The final line (L986) is the
  author's email, truncated by a "[Link]" placeholder.
- **No 429 / no block:** the document fetched cleanly on both passes; no
  rate-limit error occurred at any point.
- **Originality:** all rules, exercises and code in this lesson are
  written in my own words. Short functional phrases from the course
  (e.g. the template wordings paraphrased in `demo.py`, the three risk
  names, the 16 use-case names, and the closing quote "AI won't take our
  jobs. Humans who leverage AI will outcompete those who don't!") are
  facts and short phrases reused as the lesson's subject matter, not
  copied passages. No paragraph of the course is reproduced. Note the
  course's knowledge cut-off (September 2021) is a fact of the 2023
  course and is stated as such, not as a current fact about ChatGPT.
- **Counts:** 36 numbered rules, 10 exercises, demo executed with exit 0,
  2 figures generated by the demo code.
