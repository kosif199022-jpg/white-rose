# ChatGPT Cheat Sheet for Data Science — Lesson

**Source sheet:** *ChatGPT Cheat Sheet for Data Science* (DataCamp;
author credited in the sheet's footer as Travis Tang). A cheat sheet,
not a book — a short reference of prompt templates for common data
science work, plus a five-tip "Guide for Great Prompts" and a short
limitations note.
**Read from:** Scribd document 633502525, full text (see Honesty Note).
**What this lesson teaches:** the sheet's whole prompting system for
data science — the five guide principles for any prompt, the honesty
rule about hallucination, and one reusable prompt pattern per workflow
family: debugging, explaining, optimising, simplifying and translating
code; generating data and SQL; analysing data in pandas and tidyr;
plotting in matplotlib and ggplot2; training, tuning and explaining
machine-learning models; time-series work; NLP tasks; and conceptual
and career prompts. Every rule below is written in my own words from
what the sheet actually teaches; no passage of the sheet is copied.

**Companion code:** `demo.py` in this folder — builds data-science
prompts from the sheet's template families, scores any prompt against
the five-tip checklist plus the fact-check rule, and compares a vague
prompt with its rewritten version. Run it with the teach venv; it
exits 0.

**Figures:** `templates_by_family.png` (how many prompt templates the
sheet gives per workflow family, counted from the rendered text),
`checklist_vague_vs_rewritten.png` (the guide checklist applied to a
vague prompt and to its rewritten version).

---

## Part 1 — The guide for great prompts (and its one warning)

### القاعدة 1
Open every prompt by naming the role the model should play. The sheet's
first tip is to start with a role — "you are a …" or "act as a …" — and
it gives the fallback "you are a helpful assistant" for when no sharper
role comes to mind. A role is the cheapest precision a prompt can buy:
one short clause at the start steers the vocabulary, the level and the
shape of everything that follows, so write it before the task, not
after it.

### القاعدة 2
Ask for common tasks first, because the model is strongest on work it
has seen often. The sheet's second tip is blunt: the more common the
task, the better the chances of success. That is a triage rule, not a
limitation to accept silently — when a job is unusual, break it into
common subtasks (generate, clean, plot, summarise) instead of asking for
the unusual whole in one prompt, and expect the rarest step to need the
most checking.

### القاعدة 3
Offer context, because context is what turns a generic answer into a
specific one. The sheet's third tip says context lets the model grasp
the nuances of the problem and give a more informed response. In
practice that means: name the dataset, its columns, the tools and
versions in play, and who the answer is for. The sheet's own example
makes the point twice over — the same explanation of how a language
model works changes completely once you add "to a business executive
with no technical background."

### القاعدة 4
Be precise about the input and about the desired outcome, and say both
in the same prompt. The sheet's fourth tip is that precision minimises
the need to tweak the output afterwards. Precision here is concrete:
name the input you are handing over (the code, the table, the columns),
name the outcome you want (a query, a plot, a cleaned table, a number),
and give numbers where a number exists — a version, a window of days,
a count of words. A prompt that names neither is a request for the
model to guess twice.

### القاعدة 5
Keep trying, and treat each new attempt as a new perspective rather
than a repeat. The sheet's fifth tip is not to be afraid of trying
multiple prompts, because different prompts give different perspectives
on the same problem and a variety of responses. The working habit that
follows is: change one thing per attempt — the role, the context, the
precision — so you learn which change improved the answer, and keep the
prompt that worked instead of re-deriving it next time.

### القاعدة 6
Expect hallucination and fact-check every answer. The sheet's
limitations section warns that the model can generate wrong information
and state incorrect answers in an authoritative tone, and that checking
its answers is very important. This is the rule that governs all the
others: a prompt that asks for code can be checked by running the code,
a prompt that asks for a query can be checked by running the query, and
a prompt that asks for a fact must be checked against a source — never
against the confidence of the answer itself.

## Part 2 — Prompts for general coding workflows

### القاعدة 7
Write a debugging prompt as four named parts: the role, the code, the
problem, and the error message. The sheet's debugging templates for
Python, R and SQL all follow the same shape — a programmer role in the
named language, the snippet, a short statement of what is wrong, and
the exact error text — and then one question: what is the reason for
the bug? The error message is the load-bearing part; "it doesn't work"
gives the model nothing to reason about, while the exact error plus the
code that produced it usually points straight at the cause.

### القاعدة 8
Write an explanation prompt by asking for two things at once: what the
code does, and an example of it. The sheet's explanation templates for
Python, R and SQL all pair the explainer role with a request for an
explanation plus a worked example of the function or snippet in
question. The example is not decoration — it is the test that the
explanation is real. If the model can explain a function but cannot show
it running on a small input, the explanation was probably paraphrase,
not understanding.

### القاعدة 9
Write an optimisation prompt by naming the quality you want, using one
of the sheet's own quality words: more Pythonic, cleaner, more
efficient, faster, more readable. The sheet's optimisation templates
for Python, R and SQL all ask the optimiser role to improve the code
toward a named quality, and they invite you to describe the problem
with the current code first when you can. Pick one quality per prompt —
"faster and more readable and more Pythonic" is three jobs, and the
model will trade them off silently. If you know what is wrong with the
code now, say so; the diagnosis is part of the prompt, not a separate
conversation.

### القاعدة 10
Write a simplification prompt as a constrained rewrite: name what must
survive the simplification. The sheet's simplification templates for
Python, R and SQL all ask for simpler code while keeping it efficient,
easy to read, and (for Python) Pythonic — and the SQL version adds the
database version you are running, because a simpler query is only
simpler if it runs on your database. Simplification without constraints
is just deletion: the model will happily remove the parts that made the
code correct. State the qualities to preserve before you ask for
shorter code.

### القاعدة 11
Write a translation prompt by naming both languages and the direction
of travel. The sheet gives two translation templates — R to Python and
Python to R — and both name the source language in the role and the
target language in the task, with the code attached. Direction matters
because the idioms differ: translating into Python means reaching for
pandas idioms, translating into R means reaching for tidyverse ones,
and a prompt that only says "translate this code" leaves the model to
guess which idioms the result should use. Name the target, and the
translation lands in the right dialect.

### القاعدة 12
Write a testing or benchmarking prompt by naming the function and the
requirements the tests must cover. The sheet's quality-and-testing
templates ask a programmer role to write unit tests for a named
function, with any test requirements supplied up front and the code
attached — and, separately, to write code that compares the speed of
two named functions. Both are the same discipline: the prompt must name
the thing under test, not gesture at it. "Write tests" with no function
and no requirements produces generic tests for a generic function;
"write unit tests for this function, covering these cases" produces
tests you can actually run — and running them is the fact-check that
Rule 6 demands.

## Part 3 — Prompts for data analysis workflows

### القاعدة 13
Write a data-generation prompt for SQL by naming the database version,
the table, its columns, and the constraints and index you need. The
sheet's SQL generation template asks a data-generator role for queries
that create a named table with named columns, including relevant
constraints and an index. A table without constraints is a sketch, not a
schema: the prompt must say which columns are keys, which are required,
and what should be indexed, or the model will invent a plausible but
arbitrary design and you will discover the missing constraint only when
the data breaks.

### القاعدة 14
Write a common-table-expression prompt as a rewrite request, not a
fresh query. The sheet's CTE template hands the model an existing query
plus the database version and asks it to rewrite the query using a CTE.
That shape — "here is what I have, rewrite it in this form" — is
different from asking for a query from scratch: the correctness is
already established by the original query, so the model only has to
preserve it while restructuring. When you want a structural change,
always give the working original; asking for the new form from nothing
reintroduces every error the original had already solved.

### القاعدة 15
Write a natural-language-to-SQL prompt in three layers: the database,
the tables, and the question. The sheet's templates build up in exactly
that order — first the version you run, then the tables with their
columns and descriptions, then the aggregation or filter you want
(count, sum, average, a 7-day running average, a window function).
Each layer removes a guess: the version removes dialect guesses, the
schema removes column-name guesses, and the named operation removes
the guess about what "analyse sales" even means. The worked examples
make the same point by naming the window — seven days, not "recently" —
because a window is a number, and numbers belong in the prompt.

### القاعدة 16
Write a data-generation prompt for files by naming the format, the
data, and the filename. The sheet's Python and R generation templates
are identical in shape — a data-generator role, a Markdown, CSV or JSON
file, the data requirement, and the file to save it to — and the lesson
is that the format is part of the task, not a detail to leave for later.
A prompt that says "generate data" without a format hands you whatever
shape the model fancies; a prompt that says "generate a CSV file with
these columns and save it to this filename" hands you something your
next step can open.

### القاعدة 17
Write a data-cleaning prompt by naming the dataframe, its columns, the
dataset's context, and the cleaning requirements. The sheet's cleaning
templates for Python (pandas) and R (tidyr) all give the model the
frame name, the column names, what the data is about, and then the
requirements — because cleaning is entirely about the specifics: which
columns have missing values, which have the wrong type, which duplicates
count. "Clean this data" with no columns and no requirements is not a
task; it is an invitation for the model to make silent decisions about
your data, and silent decisions about data are the ones that corrupt
an analysis.

### القاعدة 18
Write a pandas or tidyr analysis prompt by naming the table, the
columns, and the exact operation. The sheet's analysis templates cover
aggregation, merging two tables, and reshaping, and every one of them
names the table and its columns before stating the requirement — the
merge template names both tables and both column lists. That order is
the rule: the data first, the operation second. An operation named
without its data ("merge the tables") leaves the model to guess which
tables and on which keys; an operation named after its data is a
complete instruction, and it can be checked by running it.

## Part 4 — Prompts for data visualisation workflows

### القاعدة 19
Write a reshaping prompt by stating the direction of the reshape in
words: long to wide, or wide to long. The sheet gives both directions
as separate templates, in both pandas and tidyr, and the only thing
that changes between them is the direction and the value column being
aggregated. That is the rule in miniature: a reshape has a direction,
and naming the wrong one produces a table that is the exact inverse of
the one you need. Say "convert it from long to wide format" (or the
reverse) and name the value being aggregated — never just "reshape this
data."

### القاعدة 20
Write a plotting prompt by naming the dataframe, its columns, the chart
type, and the relationship to show. The sheet's plotting templates for
ggplot2 and matplotlib all follow one shape: a data-scientist role
coding in the named language, the dataframe with its columns, the
library, and the chart type with its requirement. The chart type is the
decision the prompt must make — a scatter plot, a line chart, a bar
chart — because "plot the data" leaves the model to choose a chart that
may hide the very pattern you are looking for. Name the chart, and name
the variables whose relationship it should show.

### القاعدة 21
Write a pair-plot prompt when the question is the relationship between
variables, and name the pair. The sheet gives pair-plot templates in
both ggplot2 and matplotlib that ask for one variable plotted against
another across the dataframe. A pair plot is a question — "how does
this variable move with that one?" — and the prompt must state the
question by naming both variables. A pair plot of everything against
everything is a wall of small charts; a pair plot of the two variables
you actually suspect are related is an answer.

### القاعدة 22
Write an annotation and formatting prompt as a second, separate
instruction from the chart itself. The sheet's annotation templates ask
for the chart first and then take the annotation and formatting
requirements as an extra slot — labels, titles, formatting choices —
and the theme templates do the same for colour themes. The split is the
rule: the chart is the content, the annotations are the presentation,
and mixing them in one breath produces a prompt where neither is
specified well. Ask for the chart, then say how it should be labelled
and coloured, in that order.

### القاعدة 23
Write a theme-change prompt by naming the target theme explicitly.
The sheet's theme templates in both libraries ask for the same chart
with the colour theme changed to match a named theme. A theme is a
name, not a feeling — "make it prettier" is not a theme instruction,
and the model will pick whatever palette it associates with pretty.
Name the theme (or the palette, or the style you are matching), and the
change becomes checkable: the result either matches the named theme or
it does not.

## Part 5 — Prompts for machine learning workflows

### القاعدة 24
Write a feature-engineering prompt by naming the dataset, its columns,
and the variable to predict — and then ask for ideas and engineering
together. The sheet's feature-engineering template gives the model the
dataset name, its columns and the target variable, then asks it to
suggest data that would help the problem and to perform feature
engineering for it. The two halves belong together: ideas without
engineering are a wish list, and engineering without ideas is just
transforming the columns you already have. The target variable is the
anchor — every suggested feature must be justified by whether it helps
predict that one thing.

### القاعدة 25
Write a model-training prompt by naming the dataset, its columns, and
the output variable, in the language you will run the code in. The
sheet's training templates for Python and R are the same shape: a
data-scientist role programming in the named language, the dataframe
with its columns, and the output to predict. The output variable is the
part most often left out, and it is the part the whole prompt exists
for — a training prompt without a named target is a request for a model
that predicts nothing in particular. Name the target, name the
language, and the code the model writes can be run as-is.

### القاعدة 26
Write a hyperparameter-tuning prompt by naming the model type, because
the tuning prompt is about the model, not the data. The sheet's tuning
templates for Python and R are strikingly short — a data-scientist
role, the model type, and a request to write code that tunes its
hyperparameters — with no dataset in sight. That brevity is the lesson:
tuning is a property of the model (a random forest has different
knobs from a gradient-boosting machine), so the one thing the prompt
must carry is which model it is tuning. Give the model type; the data
belongs in the training prompt that came before it.

### القاعدة 27
Write an explainability prompt by naming the model, the predictor
variable, and the explanation method. The sheet's explainability
templates for Python and R ask for code that explains an output of a
named model type predicting a named variable, using SHAP values. The
method is part of the prompt, not a detail for the model to choose:
"explain this model" could mean coefficients, permutation importance,
or partial dependence plots, and each gives a different story. Naming
SHAP pins the method down — and SHAP values are numbers, which means
the explanation can be checked instead of merely admired.

## Part 6 — Prompts for time series workflows

### القاعدة 28
Write a frequency-conversion prompt by naming the original frequency,
the desired frequency, the timestamp index, and the column. The sheet's
templates for Python and R both give the model a time-series dataframe
with a timestamp index at an original frequency and one column, and ask
for the frequency to be converted to a desired one. Every one of those
four facts is load-bearing: without the original frequency the model
cannot know what it is converting from, without the desired frequency
it cannot know the target, without the timestamp index it cannot know
what to resample on, and without the column it cannot know what values
to aggregate. A resample prompt missing any of the four is a guess.

### القاعدة 29
Write a forecasting prompt by stating the stationarity assumption out
loud. The sheet's forecasting templates for Python and R both ask for a
forecasting model "assuming data is stationary" — the assumption is
written into the prompt, not left implicit. That is the rule: a
forecasting model rests on an assumption about the data, and the prompt
must say which assumption it is using, because the model cannot verify
it from the prompt alone. State the assumption, and the person who runs
the code knows exactly what to check first — which is the subject of
the next rule.

### القاعدة 30
Write a stationarity-test prompt by naming the test, not just the
question. The sheet's templates for Python and R ask for a Dickey-Fuller
test on a named time-series dataframe, with its timestamp index,
frequency and column. "Check if my data is stationary" is a question;
"perform a Dickey-Fuller test on this series" is an instruction with a
verifiable answer. The test name matters because different tests answer
different questions, and the test's result — a statistic and a p-value —
is the check that Rule 29's assumption was safe to make.

## Part 7 — Prompts for NLP, concepts and careers

### القاعدة 31
Write a sentiment-classification prompt by giving the label set up
front and the origin of the text. The sheet's sentiment template asks a
classifier role to label text from a described origin as positive,
negative, neutral or unsure — and "unsure" is the important label. A
classifier without an unsure option is forced to guess on every
ambiguous text, and its confident wrong answers look exactly like its
confident right ones. Give the full label set including the escape
hatch, say where the text came from (a review, a comment, a survey),
and the classification becomes checkable: the labels are finite, and
the unsure cases are visible instead of hidden inside false positives.

### القاعدة 32
Write a regular-expression prompt as a test condition, not a
description. The sheet's regex template asks a programmer role to use
regular expressions to test whether a string meets stated
requirements. The shape matters: a regex is a predicate — it either
matches or it does not — so the prompt must state the requirement the
string must satisfy, and the answer must be code you can run against
test strings. "Write a regex for emails" is a description that invites
a generic pattern; "test if a string meets these requirements" is a
condition that invites a pattern plus the cases that prove it.

### القاعدة 33
Write a text-dataset-generation prompt by naming the number of texts,
the topic, the context, and any extra requirements. The sheet's dataset
template asks a generator role for a stated number of texts on a
required topic and context, with additional requirements attached. The
number is the part that turns a vague request into a deliverable — ten
texts and a thousand texts are different jobs with different costs —
and the context is what keeps the texts on-topic instead of drifting
into generic filler. Name the count, the topic and the context, and the
dataset that comes back is countable and checkable.

### القاعدة 34
Write a machine-translation prompt by naming the phrase, the origin
language and the target language. The sheet's translation template asks
a translator role to translate a named phrase from one named language
to another. All three slots are required: the phrase is the input, and
the two languages are the direction — and direction matters, because
translating into Arabic and translating out of Arabic are different
tasks with different pitfalls. A translation prompt missing either
language is not a task at all; it is a riddle the model will solve by
guessing your language.

### القاعدة 35
Write a concept-explanation or paper-summary prompt by naming the
audience's level, because the level sets the vocabulary. The sheet's
concept template asks a corporate data scientist to explain a concept
to a business executive, and its summary template asks a research
data scientist to explain a paper to a named level — a software
developer, a five-year-old, a business executive, a professor. The
audience is not politeness; it is the instruction that decides which
words are allowed. The same concept explained to a professor and to a
five-year-old shares almost no sentences, so the prompt must name the
reader before it names the concept — and Rule 3's context principle is
what makes that work.

### القاعدة 36
Write a career or tutorial prompt by naming your background, your
objective, and the numbers. The sheet's portfolio template asks a
career-coach role for project ideas given a described background, a
career objective and the portfolio's objective; its tutorial template
asks a data-science writer for a tutorial introduction of a stated word
count on a named title with key points. Both are the same rule applied
twice: a career prompt without a background produces generic advice
for a generic person, and a tutorial prompt without a word count
produces a piece of whatever length the model fancies. Describe where
you are, say where you want to go, and put a number on the deliverable.

---

## التمارين

### التمرين 1
Take the vague prompt "Tell me about my data" and rewrite it three
times using the sheet's five guide tips: once adding only a role, once
adding role plus context, once adding role, context and precision (the
dataframe, its columns, the exact outcome). Score all three with the
six-item checklist in `demo.py` and note which single addition moved
the score most.

### التمرين 2
Write a full debugging prompt for a broken pandas snippet of your own
choosing: name the language, paste the code, state the problem in one
sentence, and paste the exact error message. Then delete the error
message from the prompt and describe, in one paragraph, what the model
would be forced to guess — and why that guess would probably be wrong.

### التمرين 3
Pick one small function and write both an explanation prompt (Rule 8)
and an optimisation prompt (Rule 9) for it. For the optimisation
version, choose one quality word only — faster, cleaner, or more
readable — and write down what you would lose if you had chosen a
different one.

### التمرين 4
Write a natural-language-to-SQL prompt for the sheet's own worked
example: the 7-day running average of a quantity in a sales table.
Name the database version, the table, its columns, and the window.
Then rewrite it without the window ("recent average") and explain why
the second version is not a usable instruction.

### التمرين 5
Write two reshaping prompts for the same table: one long-to-wide and
one wide-to-long. List exactly which words change between the two
prompts, and explain what would happen if you sent the long-to-wide
prompt but the data was already wide.

### التمرين 6
Write a matplotlib prompt for a line chart of monthly revenue: name
the dataframe, the columns, the chart type, and the two variables.
Then add, as a separate sentence, the annotation requirements (title,
axis labels) and a named colour theme. Explain why the theme belongs
in its own sentence rather than inside the chart description.

### التمرين 7
Design a four-prompt machine-learning chain for one dataset you invent:
feature engineering (Rule 24), model training (Rule 25),
hyperparameter tuning (Rule 26), SHAP explanation (Rule 27). Write
each prompt so the output of one is the input of the next, and mark
which slot — dataset, columns, target, model type — each prompt must
carry for the chain to hold together.

### التمرين 8
Write three time-series prompts for one series: a frequency conversion
(Rule 28), a Dickey-Fuller test (Rule 30), and a forecasting model
(Rule 29). Run them in that order and explain why the test must come
before the forecast — what would go wrong if you forecast first and
tested second?

### التمرين 9
Write a sentiment-classification prompt for ten short texts from a
source you choose, with the full label set including "unsure", and a
regex prompt that tests whether a string meets three requirements you
state. For the sentiment prompt, mark which of your ten texts you
expect the classifier to label "unsure" — and why that label existing
is a feature, not a failure.

### التمرين 10
Take a weak prompt you wrote recently for any data task and score it
against the sheet's five tips plus the fact-check rule (the six-item
checklist in `demo.py`). Revise it twice, changing one thing per
revision (Rule 5), re-scoring after each. Then fact-check the answer
the revised prompt produces — run the code, run the query, or verify
the fact — and write one paragraph on what the checking caught that
the prompting did not.

---

## قواعد مقترحة للمخرج (Director rules proposed)

The Living Pen Director (`pen_director.py`) writes image-generation
prompts and critiques them. This sheet is about data-science prompts,
not image prompts — but its five guide tips transfer directly onto the
Director's job, because a Director prompt is a prompt:

1. **Rule:** "Every Director prompt must open with a role — the model
   is told what it is (a photographer, a painter, an illustrator)
   before it is told what to draw."
   **Critique check:** the prompt begins with, or contains near the
   start, a role phrase ("as a …", "in the style of a …", "you are a
   …"); fail naming that the role is missing.

2. **Rule:** "A Director prompt must name its input and its desired
   outcome precisely — the subject with concrete details, and the
   output (medium, aspect ratio) — not a vague topic."
   **Critique check:** the prompt names a concrete subject (age,
   clothing, expression or equivalent detail) and an output token
   (medium or aspect ratio); fail naming the missing half.

3. **Rule:** "A Director prompt must carry context — the setting, the
   situation, the audience — so the image is specific, not generic."
   **Critique check:** the prompt contains a setting or situation
   clause (a place, a time, a scene); fail if the subject floats in no
   setting at all.

4. **Rule:** "When a Director prompt fails, revise it by changing one
   element at a time — the lighting, or the setting, or the camera —
   and re-check, so the improvement can be traced to the change."
   **Critique check:** a revision lists the single element changed and
   keeps all other elements identical; fail a revision that changes
   two or more elements at once.

5. **Rule:** "A Director prompt must be fact-checkable: every claim in
   it that can be verified (a named place, a period, a physical fact)
   must be one the Director can check, and a prompt that asks for
   something impossible — unreadable text, impossible physics — must
   be flagged before generation."
   **Critique check:** the prompt contains no impossible-physics or
   unreadable-text demand (tiny legible text inside a busy scene, a
   physically impossible pose); fail and name the demand.

---

## القدرة المدمجة (Integrated capability — proposal, NOT yet applied)

**Target file:** `engine/pen_director.py` (Living Pen engine, Director mode
— `direct()` / `critique()`).

**New rule to add to the Director registry (exact text):**

> "DIRECTOR-RULE-ROLE-PRECISION-CONTEXT: Build every image-generation
> prompt from the cheat sheet's guide — open with a role (photographer,
> painter, illustrator), name the subject with concrete details (age,
> clothing, expression, action), state the desired outcome precisely
> (medium, style, aspect ratio, resolution), and give the setting as
> context (place, time, situation). Prefer common, well-tested
> combinations over exotic ones; when a prompt fails, change one
> element at a time and re-check. Never ask for what cannot be rendered
> — tiny legible text inside a busy scene, or physically impossible
> poses — and treat every named place, period or physical fact in the
> prompt as a claim to be checked before generation."

**Critique check to add (exact behaviour):** in `critique()`, after the
existing checks, add a check named `role_precision_context` that (a)
fails if the prompt contains no role phrase near the start ("as a …",
"in the style of a …", "you are a …", or an equivalent craft role),
(b) fails if the subject has no concrete detail (age, clothing,
expression, action) and names the missing detail, (c) fails if no
output token is present (medium, style, or aspect-ratio token such as
"9:16"), (d) fails if the prompt contains no setting or situation
clause, and (e) fails if the prompt demands something unrenderable
(tiny legible text in a busy scene, or a physically impossible pose),
naming the demand. The check returns a violation message naming the
first failure so `direct()` can revise the prompt one element at a
time.

**Test that proves it (to be added in the engine test suite):**

- `test_director_role_precision_context_complete()` — calls `direct()`
  on a simple request ("a girl with a long braid standing in the rain")
  and asserts the returned prompt (1) opens with a role phrase, (2)
  names a concrete subject detail, (3) contains a medium or
  aspect-ratio token, and (4) names a setting.
- `test_critique_rejects_prompt_without_role()` — calls `critique()`
  on a prompt with subject and setting but no role ("a girl in the
  rain in a street") and asserts it reports a `role_precision_context`
  violation naming the missing role.
- `test_critique_rejects_prompt_without_setting()` — calls `critique()`
  on a prompt with role, subject and medium but no setting ("as a
  photographer, a photorealistic portrait of a girl") and asserts it
  reports a `role_precision_context` violation naming the missing
  setting.
- `test_critique_rejects_unrenderable_text_demand()` — calls
  `critique()` on a prompt demanding tiny legible text inside a busy
  scene and asserts it reports a `role_precision_context` violation
  naming the demand.

**Why this is the right integration:** the sheet's single most reusable
teaching is its five-tip guide — role first, common tasks, context,
precision, keep trying — plus its warning to fact-check everything.
Those five tips are not specific to data science; they are the anatomy
of any good prompt, and the Director writes prompts all day. Encoding
them as one registry rule plus one critique check turns the whole
lesson into a capability the Pen applies on every image prompt,
instead of leaving it as text in a lesson file.

---

## Honesty Note

- **What was read:** the complete text of *ChatGPT Cheat Sheet for
  Data Science* (DataCamp) as served on Scribd document 633502525 —
  all 1,170 lines of the fetched text, lines 0–1169, read in 2
  sequential `browser.open` passes over the same document page
  (0–619, 619–1170). The page title was verified on the first pass to
  be "ChatGPT Cheat Sheet for Data Science" before reading continued.
  Coverage: the introduction (what ChatGPT is, how to get started,
  what to expect), the full "Guide for Great Prompts" (5 tips), the
  Limitations note, and every prompt-template section — general coding
  (debugging, explanation, optimisation, simplification, translation,
  testing/benchmarking in Python, R and SQL), data analysis (SQL
  generation, CTEs, natural-language-to-SQL, Python data generation /
  cleaning / pandas analysis, R data generation / cleaning / tidyr
  analysis), data visualisation (ggplot2 and matplotlib: plots, pair
  plots, annotation/formatting, themes), machine learning (feature
  engineering, training, tuning, SHAP explainability, Python and R),
  time series (frequency conversion, forecasting, Dickey-Fuller test,
  Python and R), NLP (sentiment, regex, dataset generation,
  translation), conceptual and career prompts (explain a concept,
  summarise a paper, portfolio ideas, tutorials), and the footer
  (author Travis Tang, "60 ChatGPT prompts for data science", rating
  4.7 from 13 ratings).
- **What was NOT read:** the sheet's example screenshots and figures
  are images, not text, and were not viewed; no rule in this lesson
  depends on them. The Scribd rendering replaces hyperlinks with
  "[Link]" placeholders, so the linked DataCamp pages were not
  followed. The sheet's own page count is not stated in the rendering
  and is not asserted here.
- **Count discrepancy (honest):** the sheet's footer claims "60
  ChatGPT prompts", but counting every rendered template — Python and
  R variants counted separately, since the sheet prints both — gives
  66 (coding 17, data analysis 20, visualisation 8, machine learning
  7, time series 6, NLP 4, conceptual/career 4). The demo asserts the
  counted 66 and the lesson's figure shows it; the sheet's "60" is
  reported as the sheet's own claim, not as a verified count.
- **This is a cheat sheet, not a book:** it is a short reference of
  templates, not a teaching text with chapters, arguments or worked
  explanations. The 36 rules are therefore general principles drawn
  from the sheet's five guide tips and from the shape of each template
  family — not summaries of long passages, because there are no long
  passages. Nothing was padded to reach 36: each rule maps to a
  distinct tip or template family actually present in the sheet, and
  rules that would have duplicated a family (for example, separate
  rules for the Python and R versions of the same template) were merged
  into one.
- **No 429 / no block:** the document fetched cleanly on both passes;
  no rate-limit error occurred at any point.
- **Originality:** all rules, exercises and code in this lesson are
  written in my own words. Short functional phrases from the sheet
  (e.g. "You are a {x}", "act as a {x}", the template slot names such
  as "7-day running average" and "Dickey-Fuller test", and the five
  guide-tip wordings) are facts and short phrases reused as the
  lesson's subject matter, not copied passages. No paragraph of the
  sheet is reproduced.
- **Counts:** 36 numbered rules, 10 exercises, demo executed with exit
  0, 2 figures generated by the demo code.
