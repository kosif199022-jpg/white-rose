# 100+ ChatGPT Programming Prompts — Lesson

**Source book:** *100+ ChatGPT Programming Prompts* (Scribd document
645290884, 15 print pages). No author is named on the document; the
closing pages point the reader to a companion work, *Prompt
Engineering for Programmers*.
**Read from:** Scribd document 645290884, full text (see Honesty Note).
**What this lesson teaches:** how to write programming prompts from
templates — the general rules hidden inside a collection of 100+
prompt templates for developers. The book is a set of fill-in-the-blank
patterns plus worked examples, not a textbook: one section per kind of
programming job (algorithms, tools, new languages, functions,
cutting-edge programs, whole apps in a named stack, and programming
knowledge). This lesson extracts the reusable rules those patterns
teach — how to name the language, the task, the input, the output and
the constraints so the model has nothing left to guess — and it does
not reproduce the book's templates or its example prompts verbatim.

**Companion code:** `demo.py` in this folder — builds programming
prompts from the lesson's seven template patterns, scores any prompt
against the six-point code checklist (and explanation prompts against
their own three-point checklist), generates the book's 12-app × 6-stack
matrix (72 prompts), and demonstrates the beginner-to-seasoned
specificity ladder. Run it with the teach venv; it exits 0 with all 24
checks passing.

**Figures:** `prompt_completeness.png` (checklist scores: a vague prompt
scores 2/6, slot-filled prompts score 5–6/6), `template_coverage.png`
(examples counted per section in the book: 168 in total).

---

## Part 1 — What this collection actually is (the whole book)

### القاعدة 1
Recognise the genre before you learn from it: this book is a template
collection, not a textbook. It teaches by pattern, not by explanation —
each section gives a bracketed pattern with slots to fill, then a list
of filled-in examples. The lesson is in the pattern, so learn the
pattern and throw the examples away: an example that names a sorting
algorithm in Python is only useful if you can see the shape underneath
it and reuse that shape for a graph algorithm in Go.

### القاعدة 2
Treat every template as a contract with slots, and never leave a slot
empty. A bracket in a template is a question the model will answer for
you if you do not answer it yourself: the language, the task, the
input, the output, the constraint. The book's examples are strong
exactly where every slot is filled with something concrete, and weak
exactly where a slot stays vague — "a specific value", "some data",
"various topics" are slots the author left unfilled, and the model
will fill them with its own guess.

### القاعدة 3
Count what the book actually contains before you trust its title.
The title promises "100+", and the count holds: 168 worked examples
were counted in the text actually read — 24 algorithms, 12 tools,
12 new-horizon programs, 24 functions, 12 cutting-edge programs,
72 app prompts (12 app ideas × 6 stacks), and 12 knowledge questions.
But the number is a count of examples, not of distinct ideas: the
72 app prompts are the same 12 apps repeated across six stacks, so
the book's real idea count is closer to 100 than to 168. Judge a
collection by its distinct patterns, not by its headline number.

### القاعدة 4
Notice what the book deliberately does not teach. Its own closing
pages say the prompts "haven't been optimized", that they were
"designed for learning the capabilities of ChatGPT", and that the
author's favourite template — called "God Mode" — was left out on
purpose. A template collection is a starting kit, not a finished
system: it shows you the shape of a good programming prompt and leaves
the optimisation, the testing and the best template to you.

## Part 2 — The anatomy of a programming prompt (all sections)

### القاعدة 5
Build every code-producing prompt from the same six elements: an
action verb, a language, a task, an input, an output, and a
constraint. The book never states this list — it is visible only
because every one of its templates contains the same pieces in the
same order. A prompt missing any element is incomplete in exactly
the way the missing element describes: no verb, and the model does
not know whether to write, explain or fix; no language, and it
guesses one; no input or output, and it invents both.

### القاعدة 6
Start with an action verb that names the kind of work: implement,
write, build, develop, create, explain, discuss. The verb is the
contract for the shape of the answer — "implement an algorithm"
promises code, "explain a concept" promises words, "build a tool"
promises a working program. The book uses a different verb per
section on purpose, and the verb is the fastest way to tell the
sections apart.

### القاعدة 7
Name the language in every prompt, even when it feels obvious. The
book's templates always carry a language slot, and its examples
rotate through Python, Java, JavaScript, C++, Go, R, Ruby, Swift,
TypeScript, C# and MATLAB for the same task — because the same
algorithm in two languages is two different programs, with different
idioms, libraries and edge cases. A prompt without a language is a
prompt that lets the model choose your stack for you.

### القاعدة 8
Describe the input and the output as types and shapes, not as
intentions. "A list of numbers" is an input; "something to sort" is
not. "Return the second largest integer" is an output; "return the
answer" is not. The book's best examples name the container (array,
list, string, graph, file), the element type (integers, floats,
dates, characters, strings) and the ordering (ascending,
descending, chronological, alphabetical) — three details that
together pin the data down.

### القاعدة 9
State at least one constraint the model must obey, because a
constraint is what turns a generic program into the program you
asked for. A complexity bound ("in a single pass", "in O(n) time"),
a format rule ("return -1 when missing"), an edge case ("handle an
empty list"), or a behaviour rule ("at least one digit and one
symbol") — any one of these narrows the answer more than a
paragraph of extra description. The book's weakest examples are the
ones with no constraint at all: they read like wishes, not
specifications.

### القاعدة 10
Score your own prompt before you send it, with a fixed checklist:
verb, language, input, output, constraint, specific detail. A vague
prompt ("write some code for me") scores 2 out of 6 on this
checklist; a slot-filled prompt scores 5 or 6. The demo in this
folder implements exactly this check, and the rule is mechanical on
purpose: if you cannot tick the boxes, the model will have to guess
the unticked parts.

## Part 3 — Algorithm prompts (Section 1: Implement an Algorithm)

### القاعدة 11
Name the algorithm family before the task, because the family
carries the method with it. Sorting, searching, graph traversal,
dynamic programming, greedy choice, genetic search, neural
classification — each name tells the model which family of ideas to
reach for, so the rest of the prompt can stay short. The book's
algorithm section works by swapping one family name into the same
pattern twenty-four times, and that is the whole technique: the
pattern is stable, the family name is the variable.

### القاعدة 12
Climb the ladder of difficulty in the order the book climbs it:
sorting first, then searching, then graph traversal, then
optimisation, then machine learning. Each rung reuses the previous
rung's pattern and adds one new demand — a data structure (graph,
binary tree, navigation map), a goal (shortest path, global optimum,
predictive model), a framework (TensorFlow, scikit-learn, PyTorch).
When you write an algorithm prompt, check which rung you are on and
say so: a prompt for a neural network needs the framework named,
a prompt for a sort does not.

### القاعدة 13
Always demand the complexity and the edge cases in an algorithm
prompt. The book's examples rarely do this — they name the
algorithm, the language and the goal and stop — and that is their
main weakness: a bubble sort with no complexity statement and no
empty-input rule is an unfinished specification. Add both yourself:
"state the time and space complexity" and "handle an empty list and
a missing value" cost one sentence and remove a whole class of
wrong answers.

### القاعدة 14
Use the algorithm section as a test bank, not as a shopping list.
Twenty-four named algorithms, each in a different language, is a
ready-made set of prompts for checking whether a model (or a
student, or your own prompt template) actually works: run the same
pattern across languages and compare. The value is in the coverage,
not in any single example — and the demo's checklist is the grader.

## Part 4 — Function prompts: the beginner-to-seasoned ladder (Section 4)

### القاعدة 15
Write a function prompt as input-in, output-out, with the
transformation named in between: what goes in (type and shape),
what comes out (type and meaning), and what happens in the middle
(sum, average, reverse, count, find). The book's function templates
are the purest form of Rule 5 — three slots and nothing else — and
that purity is why they are the easiest prompts in the book to get
right and the easiest to grade.

### القاعدة 16
Use the beginner examples to learn the shape, then leave them
behind. The book splits its function examples into "For Beginners"
(sum two integers, average a list, count vowels, reverse a string)
and "For Seasoned Key-slappers" (longest palindromic substring,
edit distance, longest increasing subsequence, combinations that
sum to a target). The beginner set teaches the pattern; the
seasoned set teaches what the pattern is for. A prompt that only
ever asks for beginner functions is a prompt that never tests
anything.

### القاعدة 17
Raise the difficulty by adding one demand at a time: a named
algorithm ("using Manacher's algorithm"), a complexity bound
("in O(n) time"), a validation rule ("a valid IP address"), or a
harder data structure (a graph instead of a list). Each added
demand is a slot in the template, and the seasoned examples are
simply beginner prompts with two or three extra slots filled. When
a prompt fails, check which demand you added last — that is usually
the one the model misunderstood.

### القاعدة 18
Keep the function prompt to one function and one job. The book
never asks for two functions in one prompt, and the discipline
matters: a prompt that asks for a function and its tests, or a
function and its documentation, is two prompts wearing one
sentence. Split them, run them in order, and feed the first result
into the second — the chaining rule the book's app section implies
but never states.

## Part 5 — Tool prompts (Section 2: Build a Simple Tool)

### القاعدة 19
Prompt for a tool by naming what it does to what: a formatter
formats code, a shortener shortens URLs, a converter converts
currency, a checker checks spelling. The tool's name is its job
description, so write the prompt as "build a [tool] that [does
the job] to [the input] and returns [the result]". If you cannot
fill those four slots in one sentence, you do not yet know what
tool you want.

### القاعدة 20
Name the user's interaction, not just the computation. The book's
tool examples always say who gives what and who sees what: "takes
a string as input and returns a list of errors", "displays the
current weather for a specified city", "allows users to add, edit
and delete tasks". A tool prompt without an input and a visible
result is a library prompt, not a tool prompt — and the model will
give you a function when you wanted an application.

### القاعدة 21
Borrow the book's tool list as a catalogue of small, testable
programs: formatter, regex evaluator, URL shortener, weather app,
to-do list, calculator, file compressor, unit converter, colour
picker, spell checker, password generator, currency converter.
Twelve tools, each one buildable in an afternoon, each one a
complete prompt-and-test cycle. When you need a practice prompt,
pick one tool and change exactly one slot — the language, the input
type, the constraint — and you have a new exercise.

## Part 6 — Horizons prompts: learning a new stack (Section 3)

### القاعدة 22
Prompt to learn by asking for a small program that demonstrates
one thing in the new stack: basic syntax, file I/O, a REST API, a
smart contract, a VR scene. The book's "Expand your Coding
Horizons" section is a learning method disguised as a template
list — each example is a first program in a language or framework
you do not know yet, and the prompt's job is to make the first
program small enough to finish and concrete enough to learn from.

### القاعدة 23
Name the concept the program must demonstrate, not just the
program. "Build a web application in Flask" teaches nothing; "build
a web application in Flask that displays a list of items and allows
users to add, edit and delete items" teaches routing, templates and
state. The concept slot — syntax, control structures, file I/O,
process management — is what turns a code request into a lesson,
and the book's horizons examples work exactly when that slot is
filled with a real concept.

### القاعدة 24
Keep a horizon prompt small on purpose: one framework, one
feature, one file of input. The book's examples stay small —
a Fibonacci sequence, a 2D game, a CSV reader with a visual report
— because a first program in a new stack must be finishable in one
sitting. If your horizon prompt needs three frameworks and a
database, split it: the first prompt learns the syntax, the second
prompt learns the framework, the third prompt builds the thing.

## Part 7 — Cutting-edge prompts (Section 5)

### القاعدة 25
Prompt for a cutting-edge program by naming the technique, not the
magic: computer vision, named-entity extraction, a GAN, a
variational autoencoder, a knowledge graph, deep reinforcement
learning. The technique name is the slot that does the work — it
tells the model which field to draw from — and the book's examples
show that one technique word plus a plain input/output description
is enough to specify a program that would otherwise take a
paragraph to describe.

### القاعدة 26
Keep the goal concrete even when the technique is advanced. "A
program that generates new music using machine learning" is a
wish; "a program that takes a melody as input and produces a
four-bar variation in the same key" is a specification. The book's
cutting-edge examples are at their weakest exactly here — several
name an impressive technique and then stop — so add the input, the
output and one constraint yourself, the way Rule 9 demands.

### القاعدة 27
Treat cutting-edge prompts as exploration prompts, not delivery
prompts. A GAN image generator or a GPT-like text generator is not
something a single prompt will deliver finished; it is something a
prompt can sketch, so you can see the shape of the solution and
decide the next step. Judge these prompts by what you learn from
the answer, not by whether the answer runs.

## Part 8 — App prompts and the stack matrix (Section 6)

### القاعدة 28
Prompt for a whole app by naming the app, the stack, and the data:
"develop a [app] using [stack] that [does the job]". The book's
app section is a matrix, not a list: 12 app ideas (weather, chat,
recipe search, scheduling, job board, budgeting, music player,
voting, and more) crossed with 6 stacks (JavaScript, React,
Python, PHP, Go, Solidity) to make 72 prompts. Learn the matrix
and you can generate any cell of it on demand — the demo does
exactly this, and verifies all 72 cells are distinct.

### القاعدة 29
Name the stack as language plus framework plus storage, never as
a language alone. "Using React" is half a stack; "using React
components and Ant Design" is a stack. "Using Flask" is half a
stack; "using Flask and SQLite" is a stack. The book's examples
always give two or three stack pieces, and the pieces matter:
the framework decides the shape of the code, the storage decides
the shape of the data, and a prompt that names only one of them
leaves the other to chance.

### القاعدة 30
Notice that the same app changes shape across stacks, and use
that as a test. A weather app in React is components and a design
system; in Python it is Flask or Django plus an API; in Go it is
Echo or Gin plus a framework; in Solidity the same "app" idea
becomes a decentralised voting or marketplace contract — a
different program entirely. When a stack changes the program's
nature, say so in the prompt: name the platform's own concepts
(smart contracts, on-chain storage) instead of copying the web
app's wording onto it.

### القاعدة 31
Add the features and the data rules the book's app examples leave
out. Its app prompts name the app and the stack and stop — no user
roles, no validation, no error handling, no tests. The book itself
says that a real app needs documentation and testing and points
the reader to a fuller work for that. So treat the book's app
prompt as the first sentence of your prompt, then add the missing
sentences: who the users are, what data is stored where, what must
never happen, and how the result will be tested.

### القاعدة 32
Use the matrix to compare, not just to generate. Run the same app
idea through two stacks and compare the answers: which stack gives
clearer structure, which one invents libraries that do not exist,
which one handles the data layer honestly. The book's 72 prompts
are a comparison experiment waiting to happen — and the comparison
is the part that teaches you which stack to actually choose.

## Part 9 — Knowledge prompts (Section 7)

### القاعدة 33
Prompt for knowledge with a different checklist, because an
explanation prompt produces words, not code. The six-point code
checklist does not apply: an explanation needs a concept, a context
and an aspect — "explain [concept] in [context], covering [aspect]".
Forcing a language or an input/output onto it is a false
requirement, and the demo scores explanation prompts on their own
three-point checklist for exactly this reason. Match the checklist
to the prompt's kind, or your grading will punish good prompts.

### القاعدة 34
Ask for comparison, benefits and limits — not just definition.
The book's knowledge examples never ask "what is X"; they ask
"explain the difference between X and Y", "discuss the benefits
and limitations of X", "describe how X can be used for Y". A
comparison prompt forces the model to draw a boundary, and a
benefits-and-limitations prompt forces it to argue both sides.
That is why this section, though the shortest in the book, is the
one that produces the most useful answers.

## Part 10 — Honest limits: what the book does not give you

### القاعدة 35
Treat the book's own disclaimer as a rule: these prompts were
"designed for learning the capabilities of ChatGPT" and "haven't
been optimized". An unoptimised template is a draft, not a
deliverable — run it, score it against the checklist, change one
slot, run it again. The book gives you the starting shape; the
optimisation loop is yours, and no lesson that skips it is honest
about what the book is.

### القاعدة 36
Never claim a template you were not given. The book names a
"God Mode" template, calls it the author's personal favourite, and
withholds it — and this lesson does not reconstruct it, guess at
it, or pretend it was read. A withheld template is a gap, not a
puzzle to solve by invention: note it, move on, and build your own
best template from the rules in this lesson instead. The demo
contains no "God Mode" template for the same reason — nothing in
this lesson is invented to fill a hole the book left open.

---

## التمارين

### التمرين 1
Pick one algorithm from the book's list (for example binary search)
and write its prompt three times: once with only verb + language +
task, once with input and output added, and once with a complexity
bound and an edge case added. Score all three with the six-point
checklist from Rule 10 and record which single addition moved the
score most.

### التمرين 2
Take the vague prompt "Write some code for me." and rewrite it as a
function prompt (Rule 15) for a real job you need: name the input
type, the output type, the transformation, and one constraint. Then
run the demo's `score_prompt` on both versions and confirm the
rewrite scores at least 5/6 while the vague version scores 2/6.

### التمرين 3
Build the beginner-to-seasoned ladder for one function family:
write a beginner prompt (sum, average, or reverse a string) and a
seasoned prompt (longest palindromic substring, edit distance, or
longest increasing subsequence) for the same kind of input. List
the slots you added to climb the ladder and name the algorithm or
complexity bound in the seasoned version.

### التمرين 4
Choose one tool from the book's catalogue (password generator,
URL shortener, spell checker, or currency converter) and write its
prompt with all four slots of Rule 19 filled: tool, job, input,
result. Then change exactly one slot — the language — and describe
in two sentences how the expected answer changes.

### التمرين 5
Write a horizon prompt (Rule 22) for a language or framework you
have never used, asking for a first program that demonstrates one
named concept on a small input. Keep it to one framework and one
feature (Rule 24), then list what you would ask in the second
prompt once the first program works.

### التمرين 6
Write a cutting-edge prompt (Rule 25) that names a technique and
a concrete input and output — for example, an image file in and a
list of detected objects with confidence scores out. Then write
the same request as a vague wish ("a program that does AI vision")
and explain in one paragraph why the first version is testable
and the second is not.

### التمرين 7
Use the demo's stack matrix: pick one app idea and generate its
prompt in two different stacks (for example React and Go). Compare
the two prompts slot by slot and write down three differences the
stack forces (framework piece, storage piece, platform concept)
following Rule 30.

### التمرين 8
Write a knowledge prompt (Rule 33) in the concept-context-aspect
shape about a topic you know: "explain the difference between X
and Y" or "discuss the benefits and limitations of X". Score it
with the demo's three-point explanation checklist and confirm it
scores 3/3 — then deliberately delete the aspect and confirm the
score drops.

### التمرين 9
Take one of the book's app prompts and complete it the way Rule 31
demands: add who the users are, what data is stored where, what
must never happen, and how the result will be tested. Score the
original and the completed version with the six-point checklist
and record the difference.

### التمرين 10
Write your own "best template" for programming prompts — the
template the book withheld under the name "God Mode" — built only
from the rules in this lesson: six anatomy elements, a complexity
bound, an edge case, and a test instruction. Then use it to write
one prompt for an algorithm, one for a tool, and one for an app,
and score all three with the demo. State in one sentence what
your template adds that the book's templates do not.

---

## قواعد مقترحة للمخرج (Director rules proposed)

The Living Pen Director (`pen_director.py`) writes image-generation
prompts and critiques them. The rules below are the programming-prompt
rules of this lesson, translated into Director rules — the Director's
job is the same job as a programming prompt's job (a precise
instruction for a generative system), so the anatomy transfers
directly:

1. **Rule:** "Every Director prompt must be built from the six anatomy
   elements of a programming prompt: an action verb, a named medium
   (the 'language'), a task, an input (the subject and its details),
   an output (the image specification), and at least one constraint."
   **Critique check:** the prompt contains a task verb, a medium token,
   a specific subject, an output specification (format / aspect ratio),
   and a constraint clause; fail naming the first missing element.

2. **Rule:** "A Director prompt must state a complexity-like bound for
   the scene: at most one simple action, one camera motion, and one
   mood — the scene equivalent of a complexity bound and an edge
   case."
   **Critique check:** the prompt contains no more than one action
   verb phrase for the subject and no more than one camera-motion
   token; fail if the scene asks for two actions or two motions.

3. **Rule:** "For a Director prompt, name the stack: medium plus style
   plus output format, the way an app prompt names language plus
   framework plus storage."
   **Critique check:** the prompt contains a medium token, a style
   token, and a format token (aspect ratio or resolution); fail
   naming the missing piece.

4. **Rule:** "Score every Director prompt on a checklist before it is
   accepted, and never accept a prompt that scores below the
   threshold — a vague prompt scores 2/6, a complete one 5/6 or
   better."
   **Critique check:** the six-point score is computed and the prompt
   is rejected with the list of failing checks when the score is
   below 5.

5. **Rule:** "When a Director prompt fails, change one element at a
   time and re-score — the optimisation loop the book leaves to the
   reader."
   **Critique check:** a revision must list the single element changed
   and keep all other elements identical; fail a revision that
   changes two or more elements at once.

6. **Rule:** "Never claim a capability or a template the source did
   not give: a Director prompt must not name a style, a model or a
   technique that is not in the Pen's own registry."
   **Critique check:** every named style, medium or technique token in
   the prompt appears in the Director registry; fail naming the
   unknown token.

---

## القدرة المدمجة (Integrated capability — proposal, NOT yet applied)

**Target file:** `engine/pen_director.py` (Living Pen engine, Director mode
— `direct()` / `critique()`).

**New rule to add to the Director registry (exact text):**

> "DIRECTOR-RULE-PROGRAMMING-PROMPT-ANATOMY-6: Build every
> image-generation prompt the way a programming prompt is built: an
> action verb, a named medium (the 'language'), a task, an input (the
> subject with concrete details), an output (format and aspect ratio),
> and at least one constraint (one complexity-like bound: at most one
> simple action, one camera motion, one mood). Name the stack as
> medium plus style plus format. Score the prompt on the six-point
> checklist (verb, medium, input, output, constraint, specific
> detail) and reject it below 5/6, naming the failing checks. When a
> prompt fails, revise exactly one element and re-score. Never name
> a style, medium or technique that is not in the Director registry."

**Critique check to add (exact behaviour):** in `critique()`, after the
existing checks, add a check named `programming_prompt_anatomy_6`
that (a) verifies the prompt contains a task verb and a medium token
(photorealistic / painting / illustration / digital art / watercolour
/ oil painting), (b) verifies it contains an output specification
(an aspect-ratio token such as 9:16 or a resolution token), (c)
verifies it contains at least one constraint clause ("no …",
"without …", "at most …", "only …"), (d) counts the specific-detail
families present (subject detail, setting, lighting, palette, mood,
composition) and fails if fewer than three are present, (e) fails if
the prompt contains more than one action verb phrase for the subject
or more than one camera-motion token, and (f) fails if it names a
style, medium or technique token that is not in the Director
registry. The check returns a violation message naming the first
failing element so `direct()` can revise the prompt.

**Test that proves it (to be added in the engine test suite):**

- `test_director_programming_prompt_anatomy_complete()` — calls
  `direct()` on a simple request ("a girl with a long braid standing
  in the rain") and asserts the returned prompt (1) names a task verb
  and a medium token, (2) contains an aspect-ratio token ("9:16"),
  (3) contains a constraint clause, and (4) scores at least 5/6 on
  the six-point checklist.
- `test_critique_rejects_prompt_missing_output_spec()` — calls
  `critique()` on a prompt with subject and setting but no
  aspect-ratio or resolution token and asserts it reports a
  `programming_prompt_anatomy_6` violation naming the missing output
  specification.
- `test_critique_rejects_two_actions()` — calls `critique()` on a
  prompt asking the subject to do two different actions ("running
  and dancing in the rain") and asserts it reports a
  `programming_prompt_anatomy_6` violation for the second action.
- `test_critique_rejects_unknown_style_token()` — calls `critique()`
  on a prompt naming a style not in the Director registry and
  asserts it reports a `programming_prompt_anatomy_6` violation
  naming the unknown token.

**Why this is the right integration:** the book's single most reusable
teaching is not any one of its 168 examples but the anatomy they all
share — verb, language, task, input, output, constraint — plus the
discipline of scoring a prompt against a fixed checklist before
sending it. That anatomy transfers directly to the Director, whose
prompts are instructions for a generative system just as programming
prompts are: encoding it as one registry rule plus one critique
check turns the whole lesson into a capability the Pen applies on
every image prompt, instead of leaving it as text in a lesson file.

---

## Honesty Note

- **What was read:** the complete text of *100+ ChatGPT Programming
  Prompts* as served on Scribd document 645290884 — all 832 lines of
  the fetched text, lines 0–832, read in 2 sequential `browser.open`
  passes over the same document page (0–509, 509–832). Coverage: the
  title and introduction, all seven template sections (1 Implement an
  Algorithm from Scratch, 2 Build a Simple Tool, 3 Expand your Coding
  Horizons, 4 Write Basic + Advanced Functions, 5 Dive into
  Cutting-Edge programming, 6 Build an App with any Tech Stack —
  JavaScript, React, Python, PHP, Go, Solidity — 7 Sharpen your
  Programming Knowledge), and the closing pages (the "teach a man to
  fish" quotation, the disclaimer that the prompts "haven't been
  optimized", the withheld "God Mode" template, and the pointer to
  *Prompt Engineering for Programmers*). The document's own page
  footers run to "100+ ChatGPT Programming Prompts 15", so the
  document is 15 print pages; no author name appears on the
  document, and none is asserted here.
- **What was NOT read:** the document as rendered contains no figures
  and no table of contents to miss; its hyperlinks appear as "[Link]"
  placeholders in the fetched text (for example in the app-stack
  examples, where library names are replaced by "[Link]"), so the
  exact libraries behind those placeholders could not be read and no
  rule in this lesson depends on them. The book's examples were read
  in full and counted (168 examples; see Rule 3), but the lesson
  deliberately does not reproduce the book's templates or its example
  prompts verbatim — it extracts the general rules behind them.
- **No 429 / no block:** the document fetched cleanly on both passes;
  no rate-limit error occurred at any point.
- **Originality:** all rules, exercises and code in this lesson are
  written in my own words from my understanding of the book's
  patterns. Short functional words from the book (section titles,
  algorithm and language names, the six anatomy element names, the
  "teach a man to fish" quotation in the Honesty-adjacent closing
  note, and the name "God Mode" as the withheld template's title)
  are facts and short phrases reused as the lesson's subject matter,
  not copied passages. No template sentence and no example prompt
  from the book is reproduced.
- **Counts:** 36 numbered rules, 10 exercises, demo executed with
  exit 0 (24 checks passing), 2 figures generated by the demo code.
