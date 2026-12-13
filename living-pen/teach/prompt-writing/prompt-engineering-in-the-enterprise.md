# Prompt Engineering in the Enterprise — Lesson

**Source book:** *Prompt Engineering in the Enterprise — An Introduction:
Competitive Advantages through Generative AI and Large Language Models*,
Daniel Koch, Andreas Kohne, Nils Brechbühler, Springer, 2025 (124 pages).
**Read from:** Scribd document 967757135, full text (see Honesty Note).
**What this lesson teaches:** how to write prompts that reliably steer a
language model inside a company — why good prompting is a competitive
advantage, how the model underneath actually works, how to measure prompt
quality, the linguistic basics, six proven prompt frameworks, four advanced
techniques, metaprompting, reasoning models, and AI agents. Every rule
below is written in my own words from what the book actually teaches; no
passage of the book is copied.

**Companion code:** `prompt-engineering-in-the-enterprise/demo.py` — builds
prompts with all seven frameworks from the book (RTF, TAG, BAB, CARE, RISE,
EPF, and the reasoning-model framework), scores any prompt against the
book's 12-factor Prompt Quality Model, and compares a vague prompt with its
engineered rewrite. Run it with the teach venv; it exits 0.

**Figures:**
- `prompt-engineering-in-the-enterprise/fig1.png` — PQM factor scores of
  a vague prompt vs. its EPF rewrite (10 → 73 out of 100).
- `prompt-engineering-in-the-enterprise/fig2.png` — PQM totals for the
  same business task built with each of the seven frameworks.

---

## Part 1 — Why prompt engineering is a business skill

### القاعدة 1
A poor prompt gives a poor result even with the best model, and a
well-crafted prompt can give an excellent result even with a weaker model.
Prompt quality, not model choice alone, decides what you get back. When a
result disappoints, fix the prompt before blaming the model.

### القاعدة 2
Beware the AI trap. Because a language model answers in natural language,
people assume no skill is needed to use it — then get vague, wrong or
generic answers and dismiss the technology as immature. The failure is
usually in the query, not in the model. Treat prompting as a skill to be
learned, the way communication training is learned, even though the model
is far less capable than a human conversation partner at guessing intent.

### القاعدة 3
A company has two honest postures toward AI, and both beat ignoring it.
"Play to win" means investing, experimenting, accepting failures and
learning fast in uncharted territory. "Play to not lose" means adopting
proven solutions at a moderate pace and letting others make the mistakes.
Ignoring AI entirely is the one fatal option: the advantage goes to
whoever engages with it.

### القاعدة 4
Introduce AI with Crawl, Walk, Run. Crawl: lay foundations, experiment,
and pick a few "lighthouse" use cases to test. Walk: spread what worked
through the company, keep experimenting, move lighthouses into regular
operation. Run: professionalise and scale into a real transformation.
Accompany the whole path with change management — name stakeholders early,
take fears seriously, and make the change tangible for each person.

### القاعدة 5
The competitive advantage of generative AI is mostly the sum of many small
optimisations along the value chain, not one flagship project. Faster
drafts, better summaries, quicker code review, cheaper document handling —
each saves a little time, and together they lower the cost of creating
value and free people for work only people can do.

### القاعدة 6
Prompt engineering is a new organisational capability, not a hobby. The
book points to a Chief AI Officer role, to legal and compliance duties
(the EU AI Regulation requires staff training and risk classification of
in-house systems), and to data protection: personal data fed into a model
may be used for training and can afterwards be impossible to remove. Train
people, assign ownership, and treat prompts as company assets with rules.

## Part 2 — How the model underneath actually works

### القاعدة 7
A language model predicts the next token, not the truth. It continues
your text with the most likely next word, learned from training. The
"temperature" setting controls how freely it picks less likely words: low
temperature gives conservative, predictable answers; high temperature
gives creative, sometimes exaggerated ones. Set temperature to match the
job — low for facts and contracts, higher for brainstorming.

### القاعدة 8
Mind the tokens and the context window. The model reads and writes in
tokens (words or word parts), and each conversation can only hold a
limited number of them — the context window is the model's memory. As new
text arrives the window shifts down and anything outside it is forgotten,
so long outputs can push your original instructions out of reach. Keep
prompts compact, repeat what matters, and split long work into steps.

### القاعدة 9
Every model has a knowledge cutoff: the date its training data ends.
Anything after that date — news, prices, new regulations — is unknown to
it. Never ask a model for current facts as if it were a search engine;
give it the current information yourself, or use a model with search.

### القاعدة 10
Expect hallucinations. A model is built to always answer, even when it
does not know, so it can invent numbers, names, facts and whole contexts
that look perfectly correct. Verify every checkable claim before you use
an answer — especially in business, where a confident fake figure can
reach a customer or a contract.

### القاعدة 11
Expect bias. A model knows the world only as its training data showed it,
so skewed data produces skewed answers — for example, under-represented
groups getting worse treatment in a hiring screen. Bias is usually hidden
in small ways and only shows up in use, so test prompts on varied cases
and never let a model make a people decision unsupervised.

### القاعدة 12
Remember the system prompt. Behind every user prompt sits a long hidden
instruction written by the provider that sets the model's behaviour, tone,
boundaries and checks, and it runs before every one of your prompts. You
cannot see it or change it, and it explains why the same words can behave
differently in different systems. Your own prompts work inside its frame.

## Part 3 — Measuring quality: the Prompt Quality Model

### القاعدة 13
You cannot improve what you cannot measure. Judge a prompt by comparing
its output with the expectations you set in advance, and improve it in a
structured way — one criterion at a time — instead of changing things at
random. Even the best quality model is partly subjective, because there is
no straight line from a quality score to a result; it is a compass, not a
guarantee.

### القاعدة 14
Score relevance first. The Valisory Prompt Quality Model (PQM) judges
relevance on three factors: question formulation (does the prompt clearly
ask for the information or action?), specificity (are requirements and
objectives concrete enough to produce relevant answers?), and
comprehensibility (is the prompt simple and clear enough for the model —
and for you — to interpret correctly?). A prompt that fails relevance
cannot be saved by style.

### القاعدة 15
Score creativity and originality second. Three factors: innovation
potential (does the prompt push the model beyond generic knowledge toward
creative solutions?), inspiration (does it invite original, non-obvious
ideas and perspectives?), and variability (does it leave room for
different answers and solution paths?). Tighten these factors when you
want fresh thinking; loosen them when you want one predictable answer.

### القاعدة 16
Score language and audience last, and score both. Linguistic quality has
three factors — clarity (no ambiguous or misleading wording), style
adaptation (formal, technical, plain or friendly as the job demands), and
structure (logically organised, encouraging a structured answer). Target
audience appropriateness has three more — understanding of the audience
(prior knowledge, interests, needs), addressing the audience (tone and
directness fit the readers), and usefulness (the answer is practical and
interesting to them). A prompt can be perfectly clear and still fail
because it was written for the wrong reader.

## Part 4 — Linguistic formulation: the basics that carry everything

### القاعدة 17
Be precise, because natural language is ambiguous. Clear up double
meanings before you submit, define technical terms that could be read two
ways, use punctuation deliberately — it changes meaning — and use
colloquial language sparingly. If you can imagine two readings of your
sentence, the model can too.

### القاعدة 18
Phrase instructions positively, and skip the politeness. "Focus on the
strengths" reliably beats "Do not focus on the weaknesses", because a
negation tells the model what to think about before telling it what to
avoid. Words like "please", "thank you" and "hello" add nothing to the
result — spend those words on the task instead.

### القاعدة 19
Define the output format before you submit. Decide the structure (list,
table, headings), the sorting, what to include and what to leave out, and
say so explicitly — otherwise the model chooses for you and you will get
a table one day and running text the next. A model can also reformat into
machine formats: ask for CSV to open the result in a spreadsheet, or HTML
with CSS to drop it straight into a website. If a result is almost right,
do not repeat the whole prompt; just tell the model which parts to adjust.

### القاعدة 20
Reference texts with delimiters and named sections, never by pasting them
bare. Wrap a quoted passage in triple quotes or `###` on its own lines,
and give longer inputs a name followed by a colon ("Technical response:"
then the text) so the model can tell instruction apart from material.
Sections also let you refer back to a passage later, and they work for
attached files as well as pasted text.

### القاعدة 21
Specify the solution approach, and let the model interview you. Tell the
model how to get to the answer — the steps, in order, with limits (for
example, "four factors per SWOT quadrant") — and it will show its
intermediate results so you can check and correct each step. Or flip it:
instruct the model to ask you the clarifying questions it needs, either
questions you name in advance or questions it chooses itself, and keep
asking until all relevant information is there. The interview format is
worth the extra turns whenever the situation is detail-rich.

## Part 5 — Frameworks: structure you can reuse

### القاعدة 22
Chain your prompts. Break a task into steps, run one step per prompt, and
review and correct each intermediate result before moving on — identify
topics, select the best five with justification, build an outline, then
write. Watch the context window on long chains. A useful variant is
expert levels: get a plain answer, call it level 1 out of 10, ask for
level 2, then ask for level 10 — the jump from 2 to 10, with two data
points to extrapolate from, produces a visibly deeper result. One more
round after expert level rarely adds anything.

### القاعدة 23
Give the model a role — it is the cheapest big win in the book. "You are
an experienced labour-law attorney with 20 years of experience" focuses
the model on the right knowledge, vocabulary and tone. Name a real or
fictional person, a job title, or an abstract role; state years of
experience (it measurably helps); and if the role is uncommon, describe it
or attach a role file. The model will not ask when it does not know a
role — it will guess — so be precise. Role prompting is a building block
of almost every other framework, so use it in every prompt beyond a simple
question.

### القاعدة 24
Solve deductively in two moves. First, have the model build a general
metamodel for the problem, independent of your situation ("develop a
strategy for planning an employee meeting"). Refine it until it is good.
Second, apply it to your concrete case ("now apply that strategy to our
meeting: 250 employees, 10 locations, one day, on site in Berlin"). The
general-then-specific split mirrors how people tackle big problems, and it
keeps the general thinking clean of your details.

### القاعدة 25
Use the compact frameworks for everyday prompts. R-T-F is Role, Task,
Format — best when the shape of the answer matters. T-A-G is Task,
Action, Goal — best when the steps are known and the goal must steer
them; state the goal last, but know it steers everything above it.
B-A-B is Before, After, Bridge — best for change and strategy: describe
the current situation, describe the target situation with measurable
numbers ("10,000 units in the first quarter"), then ask for the plan that
bridges the gap. Pick the framework by the job, not by habit.

### القاعدة 26
Use CARE and RISE when the input is heavy. C-A-R-E is Context, Actions,
Result, Example: set the scene, list the actions, specify exactly what the
result looks like (or point at a file that shows the format), and give one
concrete example. R-I-S-E is Role, Input, Steps, Expectations: use it when
you already hold the data — attach the files in the Input, ask for steps,
and close with measurable expectations ("stakeholder satisfaction from
67% to 85% within 90 days"). Both frameworks are built for prompts that
carry documents with them.

### القاعدة 27
Use the Expert Prompt Framework when the answer must be right the first
time. Its eight parts, in order: act as an expert role; "I need" the
result, described precisely; "You will" do the task; "In doing so, you
will" add the details and method; "Please" list the exceptions — what to
avoid, stated up front, which removes whole classes of errors before they
happen; develop the result for a named target audience (a persona file
helps); deliver it in a stated format; and close with an example. Writing
an EPF prompt takes longer, but it usually removes the need for iterations
afterwards — and writing it forces you to discover what you actually want.

## Part 6 — Advanced techniques

### القاعدة 28
Teach with examples: zero-shot, one-shot, few-shot. A zero-shot prompt
is a single direct request with no example — enough for simple factual
questions. A one-shot prompt adds one solved example, which silently
teaches the expected format as well as the approach. A few-shot prompt
adds several examples, and the model draws its own conclusions about
pattern and format and applies them to the new case — no explanation
needed, which is the point. Add examples when the task is complex, not
when it is simple.

### القاعدة 29
Use the cognitive verifier pattern when you do not know which details
matter. Instruct the model to generate the questions it needs, have you
answer them one by one, and then use the answers to complete the task.
Three questions is the book's working default — more is tedious, fewer
may miss something important — but you may set a range instead of a fixed
number, or let the model choose the count. The pattern hands the hard
question ("what information is relevant?") to the party best placed to
answer it.

### القاعدة 30
Make the model show its thinking. Adding "Proceed step by step" turns a
single leap into visible intermediate steps you can trace, question and
correct one at a time — often enough to fix a wrong answer without
rewriting the prompt. If the phrase is read as a mere formatting
instruction, rephrase until the steps are genuinely explained. Few-shot
chain-of-thought goes further: each example shows not just the answer but
the reasoning that produced it, so the model copies your method, not just
your format.

### القاعدة 31
Analyse from several roles at once. Ask the model to name the three most
important stakeholders for a decision, develop requirements from each
perspective (five items each, say), then report where the perspectives
agree and where they conflict. Multi-role analysis is effortful, so spend
it on judgements and concepts where a missed angle is costly — a company
AI-use policy, a product decision, a negotiation — and combine it with a
framework when the structure needs holding.

## Part 7 — Metaprompting: prompts that write prompts

### القاعدة 32
Let the model write the prompt. In metaprompting you do not ask for the
answer; you ask for a prompt that will produce the answer — for the same
model or for a different system (an image generator, another provider's
model). Three approaches: self-referential (the model analyses and
improves a prompt you give it, in a numbered list); dialogic iteration
(develop the prompt step by step, with a fixed output shape: current
prompt, improvements, questions); and role-based abstraction (a "critical
prompt reviewer" judges clarity and specificity while a creative developer
suggests directions). Always show the current version of the prompt, ask
at most three questions per round, and forbid the model from executing
the prompt itself — it will try, and no fully reliable prevention exists.

### القاعدة 33
For a big or reusable prompt, use the Prompt Studio pattern. It is one
metaprompt in three sections: A — prerequisites (which target model, and
whether to build new or improve existing; skip any question the user
already answered); B — improving an existing prompt (ask for it, derive
its objective, confirm the objective with the user, then jump to C step
3); C — developing a prompt (ask the objective, draft version one without
showing it, analyse it from two roles — critical reviewer and creative
developer — then always output the same four things: objective, current
prompt, reviewer suggestions, and at most three developer questions;
incorporate the answers and loop back to step 3 until the user is
satisfied). Repeat key instructions, because repetition makes the model
follow them more closely. Deploy it centrally as an agent (a CustomGPT, a
shared assistant) so every employee uses the current version — but do not
use it for small requests; it is a sledgehammer, and frameworks suffice
for ordinary prompts.

## Part 8 — Reasoning models, agents, and governance

### القاعدة 34
Use reasoning models for hard, interdependent problems — and only for
those. They apply chain of thought and stronger techniques (self-
consistency over several reasoning paths, tree of thoughts over branching
paths, ReAct's think-then-act split) automatically, and they can find
real structure in research data, contracts, budget plans and code that a
plain model misses. But they are slow (minutes per answer), expensive,
and their reasoning tokens eat the context window — so for small tasks
they are the wrong tool. When prompting them, do not force a chain of
thought, do not dictate the solution path, and usually do not assign a
role — experiments show roles can measurably worsen reasoning results.
Use the reasoning framework instead: Goal, Return Format, Warnings,
Context Dump — a clear frame with room left for the model's own thought.

### القاعدة 35
Know the difference between an agent and a workflow, and use both. An
agent is an augmented language model — it can search, keep selective
memory, and call tools and other agents — that decides its own steps and
executes them without you; a workflow is one or more models orchestrated
by code, deterministic by design. Five workflow patterns cover most
designs: iterative quality control (a second model as a sidecar reviewer),
selective model routing (a router model picks the best model per task),
parallelisation (several models at once, one integrator), multi-LLM
prompt chaining (models in sequence, with code transformers and stop
conditions between them), and orchestration (one model divides the work,
another synthesises). Real systems combine patterns. Agents are
programmed in natural language, so their prompts must be precise, their
tools and context must be fixed before deployment (nothing can be added
to a running agent), and they must be A/B tested — different prompt
versions, different models, results checked by another model — before
they touch real processes.

### القاعدة 36
Keep the human in charge, by design. Use agents for customer support,
recruiting screening and scheduling, document intake and compliance
checks, and IT-security triage — but verify outputs, keep personal data
out of prompts that may be trained on, and never trust a model blindly in
a critical area. AI will keep taking over repetitive work first and
complex processes next, and prompt engineering stays essential even as
models improve, because the ability to say exactly what you want — and to
question what you get back — is the skill that survives every model
generation. As the book closes: have the courage to use your own
understanding.

---

## Worked examples (my own renderings of the book's business cases)

**RTF — team offsite:**
"You are the head of logistics at a medium-sized company, managing a team
of 10. Your task is to plan a two-day team offsite — cooking, sports,
meditation, teambuilding, 9 a.m. to 6 p.m. each day. Develop a schedule
for both days: start and end times, a title, and a brief description for
each activity."

**TAG — fruit-juice potential analysis:**
"Your task is to develop a potential analysis for an innovative fruit
juice with added vitamins and minerals. Briefly identify possible target
groups. Select one target group with justification. Conduct a SWOT
analysis for this target group with three factors each. The goal is to
identify the customer market with the highest revenue potential."

**BAB — market entry:**
"We are developing a smart toaster, already sold in Germany and Austria.
We want it present in France, with 10,000 units sold in the first quarter
after market entry. Develop a market entry strategy that will achieve the
sales target; identify a target group and run a SWOT analysis for it.
Present the results in a table."

**Reasoning model — hybrid-work review (Goal / Return Format / Warnings /
Context Dump):** see `REASONING_PROMPT` in the demo — goal first, then
the five-section structure, warnings to use only current reputable
sources and stay under 1,000 words, then the company context.

**Multi-role — AI-use policy:**
"Requirements for a policy on the use of artificial intelligence are to
be developed. Address the task from three different perspectives.
Identify and name the three most important stakeholders in a company who
would be affected by such a policy. Develop requirements from the
perspective of each of the three stakeholders — five items each. Then
indicate where there are synergies and potential conflicts between the
three stakeholders."

---

## التمارين

### التمرين 1
Take the vague prompt "Write something about our new product launch."
Score it with the PQM checklist in the demo (it scores 10/100). Then
rebuild it with the EPF framework, score it again (the demo's version
scores 73/100), and name the three factors that improved the most and the
one factor that is still weak.

### التمرين 2
Build an RTF prompt for a real task in your own work: a role with years of
experience, a task with numbers in it, and a format that names structure,
length and sorting. Run it against the demo's `score_pqm` and iterate
until the total is at least 60.

### التمرين 3
Write a TAG prompt for a product potential analysis: task in one
sentence, three actions in logical order, and a goal that names the
decision the analysis must support. Swap the goal for a different one
(brand awareness instead of revenue) and note how the same actions would
produce a different analysis.

### التمرين 4
Write a BAB prompt for a change you actually want: the Before in one
sentence, the After with a measurable number and a date, and a Bridge
that asks for a plan, not for the steps you already know. If you already
know some steps, add them and instruct the model to add the missing ones.

### التمرين 5
Adapt an existing document with CARE: paste a short workshop agenda as
the Context, ask for it to be reworked for a different audience, specify
the Result by pointing at the original structure, and give the original
file as the Example. Check whether the model kept the format or drifted.

### التمرين 6
Write a RISE prompt for a stakeholder plan: role, attached inputs named
in the Input, steps with one objective each, and expectations with a
starting value, a target value and a deadline (as in 67% to 85% in 90
days). Score it with the demo and fix the weakest criterion.

### التمرين 7
Write a full EPF prompt for a 2,000-word article on a topic of your
choice: role, result, task, details (name a method, e.g. AIDA), two
exceptions, a named audience with a persona, a format (paragraph count,
bold key phrase per paragraph, introduction and conclusion), and an
example file. Compare the result with a zero-shot version of the same
request.

### التمرين 8
Build a few-shot prompt that classifies the tone of customer requests.
Give three solved examples (friendly / demanding / unfriendly) in a
consistent "Request: … / Tone: …" pattern, then a fourth unsolved
request. Run the same request as a zero-shot prompt and compare which
answer is more reliable.

### التمرين 9
Use the cognitive verifier pattern on a LinkedIn post: instruct the model
to ask you exactly three questions, answer them one by one, and then
write the post. Afterwards, repeat with the instruction "ask as many
questions as you need" and count how many it asks — decide which version
respects your time better.

### التمرين 10
Run a Prompt Studio round by hand: pick a prompt you use at work, give
the model the Studio roles (critical reviewer + creative developer), and
have it output the objective, the current prompt, reviewer suggestions and
at most three questions. Answer the questions, take the revised prompt,
and run one more round. Stop when the revision changes nothing material —
that is the signal the prompt is done.

---

## قواعد مقترحة للمخرج (Director rules proposed)

Rules from this lesson that belong in the `pen_director.py` registry
(`direct()` / `critique()`), in ready-to-use wording. Each gives the rule
text and the critique check that enforces it.

### 1. RTF structure — role, task, format, in that order

**Rule text (for the registry):** "Every generated image prompt must be
built in Role-Task-Format order: it opens with a role or scene context
that fixes the world of the image, then states the task (subject, action
and setting), and closes with an explicit output format — aspect ratio,
composition and visual style. A prompt that has no role/context or no
format token is incomplete."

**Critique check:** `critique()` fails the prompt with an
`rtf_structure` violation if (a) no role/context phrase appears before
the subject, or (b) no aspect-ratio token (e.g. "9:16") and no composition
token (e.g. "wide shot", "close-up", "rule of thirds") is present. The
violation message names the missing layer so `direct()` can revise it.

### 2. Positive phrasing — at most one negative constraint

**Rule text (for the registry):** "Phrase the image prompt positively:
say what should be in the frame, not what should be kept out. A prompt
may carry at most one negative constraint ('no text', 'without rain');
two or more negations confuse the image model and must be rewritten as
positive instructions ('clean background', 'clear sky')."

**Critique check:** `critique()` counts negative constraints
("no …", "without …", "avoid …", "don't …") and fails the prompt with
a `positive_phrasing` violation if there are two or more, naming each
one found.

### 3. Explicit audience and measurable target

**Rule text (for the registry):** "Every generated image prompt must name
its viewer and its measurable target: who the image is for (audience or
use — e.g. 'a lyric-video frame for a general audience') and one concrete
measure of success (e.g. 'the girl's braid clearly visible', 'warm
evening light'). A prompt with no audience and no measurable target is
vague, however pretty its words."

**Critique check:** `critique()` fails the prompt with an
`audience_target` violation if it contains neither an audience token
("for … viewers/audience", "lyric video", "poster") nor a measurable
target token (a number, a named light, a named composition element).
The message names which of the two is missing.

---

## القدرة المدمجة (Integrated capability — proposal, not applied by me)

**Target file:** `engine/pen_director.py` (Living Pen engine — the
`direct()` prompt builder and the `critique()` checker).

**Exact new registry rule to add** (as one entry in the Director rule
registry, following the existing rule format):

> **enterprise_prompt_structure:** "Build every image prompt in
> Role-Task-Format order — role/scene context first, then the subject
> and action, then an explicit output format (aspect ratio, composition,
> style). Phrase it positively: at most one negative constraint, and
> name the audience and one measurable visual target. A prompt missing
> its role, its format, or its audience/target is incomplete and must
> be revised before use."

**Critique check to add** (one function in `critique()`):

> `check_enterprise_prompt_structure(prompt)` — returns a violation
> `enterprise_prompt_structure` with a message naming the missing
> layer(s) when any of these holds: (a) no role/context phrase before the
> subject; (b) no aspect-ratio token and no composition token; (c) two or
> more negative constraints; (d) neither an audience token nor a
> measurable target token. `direct()` must re-run after a violation and
> the revised prompt must pass all four sub-checks.

**Tests that prove it** (to be added in the engine test suite):

- `test_director_rtf_order()` — calls `direct()` on a simple request
  ("a girl with a long braid standing in the rain") and asserts the
  returned prompt (1) names a role/context before the subject, (2)
  contains "9:16", (3) contains a composition token, and (4) names an
  audience or a measurable visual target.
- `test_critique_flags_missing_format()` — calls `critique()` on a
  prompt with a role and a subject but no aspect ratio and no
  composition token, and asserts it reports an
  `enterprise_prompt_structure` violation mentioning the missing format.
- `test_critique_flags_two_negatives()` — calls `critique()` on a
  prompt containing two negative constraints ("no rain", "without
  text") and asserts it reports an `enterprise_prompt_structure`
  violation naming the negations.
- `test_critique_accepts_complete_prompt()` — calls `critique()` on a
  prompt satisfying all four sub-checks and asserts no
  `enterprise_prompt_structure` violation is reported.

**Why this is the right integration:** the book's single most reusable
teaching for the Director is that a prompt is not a wish but a structure
— RTF order, positive phrasing, explicit format, named audience, and a
measurable target — and that quality can be checked against a fixed
checklist (the PQM) before the prompt is ever used. Encoding that as one
registry rule plus one four-part critique check turns the whole lesson
into a capability the Pen applies on every image prompt, instead of
leaving it as text in a lesson file.

---

## Honesty Note

- **What was read:** the complete text of *Prompt Engineering in the
  Enterprise* (Koch, Kohne & Brechbühler, Springer 2025) as served on
  Scribd document 967757135 — all 8,243 lines of the fetched text, lines
  0–8243, covering the title page and foreword, preface, full table of
  contents, chapter 1 (AI in business, LLMs, tokens and context windows,
  model differences, system prompts), chapter 2 (fundamentals, the
  Valisory Prompt Quality Model, linguistic formulation, output format,
  referencing texts, solution approaches, interview format), chapter 3
  (frameworks: chaining, role prompting, deductive problem solving, RTF,
  TAG, BAB, CARE, RISE, Expert Prompt Framework), chapter 4 (zero/one/
  few-shot, cognitive verifier, chain of thought, multi-role analysis),
  chapter 5 (metaprompting and the Valisory Prompt Studio), chapter 6
  (reasoning models and their prompting framework), chapter 7 (AI agents
  and workflow architectures), chapter 8 (outlook), chapter 9 (copy
  templates), references, and the FAQ section at the end. Read in
  sequential `browser.open` passes over the same document page.
- **What was NOT read:** five small inter-page gaps, about 65 lines in
  total out of 8,243 (lines 1729–1750, 2606–2620, 5321–5330, 6205–6220,
  7084–7090). When I tried to close them, the browser service returned
  HTTP 429 (rate limit: "You have exceeded the maximum number of requests
  allowed within a given time frame") and I was instructed not to retry
  the request. All five gaps are mid-paragraph continuations whose
  surrounding text I did read, so no chapter, section, framework or
  technique is missing; the book's substance is fully covered. The
  Scribd rendering also replaces some hyperlinks with "[Link]"
  placeholders, so a few URLs inside the book are unreadable in this
  rendering; no rule depends on them.
- **No Scribd 429 / no block on the book itself:** the document fetched
  cleanly on every main pass; no rate-limit error from Scribd occurred.
  The only 429 came from the browser service while re-fetching the five
  small gaps above, after the full read was already complete.
- **Originality:** all rules, exercises and code in this lesson are
  written in my own words. Short functional phrases from the book (the
  framework names RTF/TAG/BAB/CARE/RISE/EPF, "Proceed step by step",
  "Crawl, Walk, Run", the PQM factor names) are facts and short phrases
  reused as the lesson's subject matter, not copied passages. The
  business examples (smart toaster in France, fruit-juice potential
  analysis, stakeholder satisfaction 67% to 85% in 90 days) are the
  book's own worked cases, re-rendered briefly in my own wording.
- **Counts:** 36 numbered rules, 10 exercises, demo executed with exit
  0, 2 figures generated by the demo code.
---
