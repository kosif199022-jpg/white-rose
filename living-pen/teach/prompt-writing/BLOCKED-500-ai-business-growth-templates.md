# BLOCKED — 500+ AI Business Growth Templates

- **الكتاب:** 500+ AI Business Growth Templates (ChatGPT AI Business Prompts) — Alex Wright MBA، 2025
- **المصدر:** Scribd doc 895519544 — https://www.scribd.com/document/895519544/
- **الحالة:** BLOCKED — الفصلان 19 و20 مذكوران في الفهرس لكنهما غائبان من نص Scribd (القفزة من نهاية الفصل 18، السطر 4267، إلى Bonus Section 1، السطر 4285 — تحقق المنسق بنفسه بفتح المستند). لم يُحتسب درس، طبقًا لقاعدة القراءة الكاملة (القراءة الجزئية ليست درسًا).
- **تاريخ المحاولة:** 2026-12-05 (بتوقيت +03)
- **مسودة محفوظة:** الدرس المكتوب من الفصول 1–18 + الأقسام الإضافية الخمس (36 قاعدة / 10 تمارين + demo.py خروج 0 + شكلان PNG — تحقق المنسق) محفوظ في هذا الملف ومجلد `500-ai-business-growth-templates/` — يُكمَّل منه عند توفر الفصلين.
- **بحث عن نسخة كاملة:** لم يُعثَر على نسخة كاملة في المصادر المفتوحة (بحث ويب 2026-12-05: النتيجة الوحيدة هي نفس مستند Scribd؛ لا نسخة archive.org).

---

# 500+ AI Business Growth Templates — Lesson

**Source book:** *500+ AI Business Growth Templates (ChatGPT AI Business
Prompts)*, by Alex Wright MBA, copyright 2025. 20 chapters listed in the
table of contents plus five bonus sections; the Scribd rendering runs
chapters 1–18 and then the bonus sections (see Honesty Note).
**Read from:** Scribd document 895519544, full text (see Honesty Note).
**What this lesson teaches:** the general rules for writing business
growth prompts, distilled from the patterns the collection repeats —
its four-part prompt structure, its advice on specificity, context,
tone and limits, its test-and-iterate discipline, and the way it
organizes prompts by business function (marketing, sales, service,
social media, operations, strategy, finance, crisis, HR, legal, ESG,
international). This book is a collection of ready-to-use templates,
not a textbook: the lesson extracts the general rules behind the
templates and does not reproduce the templates themselves. Every rule
below is written in my own words from what the book actually teaches;
no template of the book is copied.

**Companion code:** `demo.py` in this folder — builds business prompts
from Wright's four-part structure, scores any business prompt against
a checklist drawn from this lesson, audits unfilled placeholders,
picks the right business function for a task, and runs a simulated
test-and-iterate loop. Run it with the teach venv; it exits 0.

**Figures:** `prompt_structure.png` (Wright's four-part structure:
context, specific instructions, output format, additional parameters),
`score_comparison.png` (vague vs. structured prompt scores across
five business functions, computed by the demo's own scorer).

---

## Part 1 — Wright's four-part structure (Chapter 1)

### القاعدة 1
Build every business prompt from the same four parts, in this order:
context, specific instructions, output format, additional parameters.
Context gives the model the background it cannot invent; specific
instructions say exactly what to produce; the output format says how
to deliver it; the parameters add the limits and constraints. A prompt
that names all four leaves the model almost nothing to guess — and a
prompt missing any one of them is the usual reason a business answer
comes back generic.

### القاعدة 2
Put the context first and make it concrete: the business, the
industry, the audience, the situation, the present circumstances and
the intended result. "Write a customer email" is not a prompt; a
prompt names whose customer, about what, in which situation. The
book's working pattern is that context is the single highest-value
ingredient — in its own phrase, in the age of AI, context is king —
because the same instruction produces a different answer for a bakery
than for a software company, and the model cannot know which business
it is serving unless you tell it.

### القاعدة 3
Write the specific instructions as a direct order with an action verb
and a defined deliverable: create, write, develop, analyze, compare,
design. A vague verb invites a vague answer. The book contrasts a
failing prompt ("help me with marketing") with a working one that
names the deliverable, the audience and the occasion ("create a 30-day
social media plan for a local coffee shop"), and the whole difference
is in the instruction: the working version tells the model what to
make, for whom, and about what.

### القاعدة 4
Name the output format and its size in numbers, not adjectives. The
book's templates always ask for a counted shape — a 50-word version
and a 200-word version, three selling points, five post ideas, a
two-week plan, a table with one row per day. "Short" means nothing to
a model; "2–3 sentences", "150 words maximum", "five versions" mean
something. Format is a separate part of the structure from the
instruction for a reason: the instruction says what to do, the format
says what the result must look like when it arrives.

### القاعدة 5
Put the limits in the parameters part, and say what must be included
as well as what must be excluded. Parameters are where the book's
templates put the tone, the length cap, the required elements
(hashtags, a call to action, three subject-line options), the
compliance requirements, and the forbidden words. A limit the model
does not know about cannot be obeyed — the book is explicit that a
model will happily produce a 500-character tweet when asked for a
tweet, and a LinkedIn post that ignores the platform's display rules,
unless the limit is written into the prompt.

### القاعدة 6
Open with a role when the answer needs an expert's judgement, and
keep the role specific. The collection's templates almost always begin
"act as a senior brand strategist", "serve as a market research
analyst", "you are a funnel optimization specialist" — never just "act
as an expert". A precise role steers the vocabulary, the priorities
and the depth: a strategist writes a plan, a copywriter writes copy,
an analyst writes a framework. The role is the first line of the
prompt because it colours everything that follows.

## Part 2 — Specificity, context and limits (Chapters 1 and 5)

### القاعدة 7
Be specific about the thing, not just the task. The book's advice is
to replace a bare noun with a narrowed one: not "a business email" but
a follow-up email to a client who attended a product demo last week;
not "a social media post" but a promotional LinkedIn post, 2–3
sentences long, for a named event on a named date. Every added
specific — a date, a name, a number, a platform — removes one guess
the model would otherwise have to make, and each guess it makes is a
place the answer can go wrong.

### القاعدة 8
Give the model the facts it needs and nothing it does not. The book
warns in both directions: a prompt with too little background produces
generic output, and a prompt stuffed with irrelevant detail produces
confused output. The test is whether a fact changes the answer — the
company's industry, the audience's age, the budget, the deadline all
change it; the company's founding story usually does not. Add
information until the answer would be wrong without it, then stop.

### القاعدة 9
Name the tone of voice as a parameter, because a brand is recognised
by its tone before its logo. The book's social-media chapter makes the
point with an image: hide the logos and you can still tell one brand's
posts from another's by how they sound. So the prompt must say how the
output should sound — professional, casual, enthusiastic, thoughtful,
humorous — and it must say it the same way every time, so that ten
prompts produce one voice instead of ten voices. A tone word is not
decoration; it is a constraint on every sentence the model writes.

### القاعدة 10
Set platform limits explicitly and never assume the model knows them.
The book's own advice is blunt on this: ask for a series of tweets and
you may get suggestions over 500 characters; ask for a LinkedIn post
and the model may ignore how much text shows before the "see more"
cut-off. The rule generalises beyond social media — every channel has
limits (characters, words, slides, minutes, file size) and the model
does not reliably know any of them. Write the limit into the prompt:
"each caption no more than 25 words", "each poll answer at most 25
characters", "the opening line no more than 20 words".

### القاعدة 11
Ask for several versions instead of one, whenever the output is a
matter of taste. The book repeats this across marketing, social media
and email: five post ideas, three subject lines, five hooks, three
versions of a call to action, five ways to phrase one opening line.
One output gives you a take-it-or-leave-it answer; several versions
give you a choice, and the comparison between them usually shows what
the prompt got right and what it missed. Variations are cheap to
generate and expensive to regret not having.

### القاعدة 12
Split a complex request into smaller prompts instead of writing one
giant one. The book's best-practice advice is to divide complicated
requests into manageable chunks, and its sales chapter shows the
shape: research the prospect first, then write the email, then prepare
the meeting agenda, then draft the proposal — four prompts, each with
its own output, instead of one prompt asking for all four at once. A
prompt that asks for five jobs in one sentence gets five shallow
answers; five prompts get five usable ones, and each can be checked
before the next one runs.

## Part 3 — Test, iterate, save (Chapter 1 and Bonus Section 1)

### القاعدة 13
Test every prompt before it touches the business. The book's
pre-flight checklist is five steps: run the prompt several times,
verify the accuracy of the information it returns, modify it in light
of the results, save the variants that work, and note the limitations.
A prompt is not finished when it produces one good answer; it is
finished when it produces good answers repeatedly, on different days,
for different inputs. Run it at least three times before trusting it
with a customer, a client or a budget.

### القاعدة 14
Refine by iterating one change at a time. The loop the book teaches
is: start with a basic question, examine the response, add more
information or a restriction, and re-run — then save the version that
works. Change one element per round (add the audience, then the tone,
then the length cap) so you know which change caused the improvement.
The bonus section states the same rule as its fourth tip: if the first
output is not flawless, add more information or reword it — do not
rewrite the whole prompt and hope. Iteration is a discipline, not a
mood.

### القاعدة 15
Keep a library of the prompts that worked, with notes on why. The
book returns to this in every chapter's advice: keep copies of
successful versions, record the successful results, store the variants
that work. A saved prompt is an asset — it is a tested procedure the
whole team can reuse — and a saved prompt with a note ("this version
works because the audience and the length cap are explicit") is worth
more than the prompt alone, because the note is what lets the next
person adapt it without breaking it. A business that prompts every day
without a library re-pays the same learning cost every day.

## Part 4 — Marketing and brand (Chapter 2)

### القاعدة 16
Write the brand voice down before you prompt for any marketing copy.
The book's first marketing template is a brand voice manual — tone
traits, writing-style guidelines, vocabulary preferences, example
phrases, and communication blunders to avoid — and it is first for a
reason: every later prompt (product descriptions, campaigns, blog
posts, newsletters) is supposed to carry those guidelines inside it.
A brand voice that lives only in someone's head cannot be copied by a
model; a brand voice written as a list of traits, examples and
forbidden phrases can be pasted into every prompt and obeyed.

### القاعدة 17
Ask for the same content in more than one length. The book's product
description pattern is a condensed 50-word version, a comprehensive
200-word version, three selling points and an optimised title — four
outputs from one prompt, each for a different surface. The rule is
that one piece of copy never fits every placement: a marketplace
listing, a social post and a product page need different lengths of
the same message. Prompting for all the lengths at once keeps them
consistent with each other, which prompting for them separately does
not.

### القاعدة 18
Structure marketing prompts around the funnel, not around the
channel. The book's funnel template asks for the top, the middle and
the bottom separately — awareness content, consideration content,
conversion content — each with its own follow-up steps and its own
metrics. A prompt that asks only for "content" produces content with
no job; a prompt that asks for the content for one funnel stage, with
the metric that stage is judged by, produces content that can be
measured. Name the stage and the metric in the prompt, or the output
cannot be evaluated.

## Part 5 — Sales (Chapter 3)

### القاعدة 19
Research before you sell, and prompt for the research as its own
step. The sales chapter opens with prospect research — company size,
industry, decision-makers, recent news, competitors, pain points,
technology stack, financial performance — and only then moves to
emails, scripts and proposals. The rule is that a sales prompt is only
as good as the facts fed into it: a cold email written from a
researched brief names the prospect's real problem, while a cold email
written from nothing names a generic problem the prospect does not
have. Prompt for the brief first, check it, then prompt for the email.

### القاعدة 20
Personalise every sales output with named facts, and make the prompt
demand them. The book's sales templates are built from placeholders —
prospect name, company name, industry, specific challenge, product,
goal — and the pattern is the lesson: a sales prompt must force the
writer to supply the specifics before the model writes a word. A
template with unfilled placeholders is not a prompt, it is a form
waiting to be filled, and sending its output as-is is how a business
ends up emailing "Dear {{prospect name}}" to a real person. Fill every
placeholder, then run the prompt.

### القاعدة 21
Prompt for the whole sales motion, not just the first email: the
follow-up, the call script, the meeting agenda, the proposal, the
negotiation, the report. The book walks the same deal through eight
stages — research, email, script, meeting, proposal, negotiation,
data analysis, upsell — and each stage's prompt feeds on the previous
stage's output. The lesson is that a deal is a chain of prompts, and
the chain is only as strong as its handoffs: the proposal prompt
should receive the meeting's discovered needs as its context, and the
negotiation prompt should receive the proposal's terms as its
parameters. Design the chain before you run the first prompt.

## Part 6 — Customer service (Chapter 4)

### القاعدة 22
Prompt for service replies in the customer's emotional register, not
the company's. The book's service templates separate the jobs — answer
a question, troubleshoot a problem, handle a complaint, process an
order, collect feedback — and the complaint and delay templates all
share one instruction: acknowledge the frustration first, then explain
what is being done. The rule is that empathy is a prompt parameter,
not a personality trait of the model: write "respond calmly, explain
we are working to solve the problem, and make things right" into the
prompt, or the model will answer a furious customer with a cheerful
form letter.

### القاعدة 23
Turn service conversations into reusable knowledge. The chapter ends
with documentation, collaboration and feedback prompts — record the
inquiry and its resolution in the CRM, summarise the interaction for a
colleague, feed common complaints to the product team, build an FAQ
from real chat transcripts. The lesson is that every resolved ticket
is a prompt waiting to be written: the transcript is the context, the
resolution is the example, and the FAQ entry is the output. A service
team that prompts this way gets better answers every month, because
its prompt library grows out of its own real conversations.

## Part 7 — Social media (Chapter 5)

### القاعدة 24
Treat "context is king" as the working rule for social prompts. The
book's longest teaching passage is in this chapter: more context about
the goal and the audience produces content closer to what was wanted,
and it illustrates the point with an ordering analogy — you would not
phone a pizzeria and say "give me one of those pizzas"; you would name
the topping, the cheese and the crust. A social prompt must name the
platform, the audience, the event or product, the date, the hashtag
and the tone, or the model will invent all six and get most of them
wrong.

### القاعدة 25
Give the model a draft to work from instead of a blank page. The
chapter's most practical pattern is the rewrite prompt: paste a draft
post and ask for three versions in a more inspiring tone, or a
professional tone, or a funnier one; paste a blog snippet and ask for a
post based on it; paste a YouTube script and ask for a thread from it.
The model is far better at improving existing words than at inventing
from nothing, and a draft anchors the facts — the product name, the
price, the date — so the rewrite cannot hallucinate them. When you are
stuck, the fastest prompt is "here is what I have so far — make it
better, in this tone, in three versions".

### القاعدة 26
Design social prompts around the hook and the call to action, and put
both in the prompt explicitly. Across all fifty of the chapter's
prompts, the two elements that recur are the opening hook ("the first
sentence should include a hook that makes me want to read on") and the
closing call to action ("include a call to action directing people to
the website"). The rule is that a post without a hook is not read and
a post without a call to action is not acted on, so a prompt that does
not demand both will reliably produce a post that does neither. Name
the hook's job and the action's destination in the prompt itself.

## Part 8 — Operations, people, money and law (Chapters 6, 11–13)

### القاعدة 27
Prompt for operations as templates with named owners and deadlines.
The operations chapter is built from SOPs, project charters, risk
registers, status reports and meeting agendas — documents whose value
is that they are repeatable. The rule is that an operations prompt
must produce a reusable artefact, not a one-off answer: a template
with blanks for the owner, the deadline and the acceptance criteria,
so the same prompt serves the next project too. And the chapter's
closing advice applies to every operations prompt: personalise it with
the industry, the company size, the team structure and the tools
actually in use, or the SOP it produces will describe a company that
does not exist.

### القاعدة 28
Prompt for people-work with the same structure as any other business
prompt, but with the human stakes named. Recruitment, training,
performance reviews, culture and engagement prompts all follow the
four-part structure — role, context, instructions, format — and the
difference is only in the parameters: a job description needs the
role's real responsibilities, a feedback script needs the tone of
constructive honesty, a review template needs the criteria it will be
judged by. The lesson is that HR prompts are not softer than other
prompts; they are stricter, because their output is read by a person
about their own job, and a vague or careless prompt produces a vague
or careless message to a real employee.

### القاعدة 29
Prompt for finance with numbers in and numbers out. The finance
chapter's templates are budgets, forecasts, ROI calculations,
break-even analyses, cash-flow trackers and cost audits — outputs that
are wrong if a single number is wrong. The rule is to give the model
the real figures as context (revenue, costs, time period, currency)
and to demand a counted output (a monthly table, a five-year
projection, a list of the top ten customers by revenue), then to check
the arithmetic yourself. A model will produce a confident budget from
invented numbers without warning; the prompt's job is to make
invention unnecessary by supplying the numbers, and the human's job is
to verify the sums.

## Part 9 — Strategy, innovation and prediction (Chapters 7, 9–10)

### القاعدة 30
Prompt for strategy by forcing a change of viewpoint. The strategy
chapter's most useful pattern is not a template but a move: look at
the business through a different lens — a futurist's, a competitor's,
a behavioural psychologist's, a Generation Z adviser's, an
anthropologist's — or work backward from an imagined future ("imagine
the company grows ten times by 2027; work backward to the decisions
that caused it"). The rule is that a strategy prompt that asks for
"a plan" gets a generic plan, while a prompt that imposes a viewpoint
or a future forces the model to generate ideas it would not otherwise
reach. The viewpoint is a parameter; choose it deliberately.

### القاعدة 31
Prompt for innovation by removing something, not adding it. The
chapter's strongest exercises are constraint prompts: remove a key
resource and force new thinking; eliminate industry-standard features
on purpose; serve exactly the customers competitors reject; design for
a market downturn instead of a boom. The lesson is that abundance
produces clichés and scarcity produces ideas — a prompt that says
"with only $100 and 5 days, validate this business idea" will return
something more original than a prompt that says "validate this
business idea". Constraints are the cheapest source of creativity in
prompting, and the book uses them everywhere once you notice.

### القاعدة 32
Prompt for prediction by naming the signal you want detected, not by
asking for "insights". The data chapter's prompts are built from named
patterns — decision cascades, micro-moments of truth, habit loops,
trend embryos, friction points, loyalty inflection points — and each
one tells the model exactly what to look for in the data. The rule is
that "analyse this data" is a prompt that invites a summary, while
"identify the three moments in this customer journey where satisfaction
drops most sharply, and name the cause of each" is a prompt that
invites an answer. Prediction prompts need a target pattern, a
timeframe and a decision the answer will feed, or they produce
interesting observations nobody can act on.

## Part 10 — Crisis, responsibility and adoption (Chapters 14–18 and the bonus sections)

### القاعدة 33
Prompt for a crisis with honesty first and the next step second. The
crisis chapter's templates — response emails, press releases, apology
letters, stakeholder updates — all share one shape: state what
happened, state what is being done, state what the reader should do
next. The rule is that a crisis prompt must forbid the two things a
model reaches for under pressure: blame language and empty
reassurance. Write "acknowledge the issue, outline the steps being
taken, and give a timeframe" into the parameters, and write "do not
minimise the problem" alongside it. Trust is built by the prompt's
constraints as much as by the words it produces.

### القاعدة 34
Prompt for responsibility as a constraint, not as an afterthought. The
AI-integration and ESG chapters put ethics, bias checks, privacy law
and transparency into the prompt itself: a code of ethics for AI use,
a checklist that AI complies with data-protection law, a framework for
detecting algorithmic bias, a plan for telling staff and customers how
AI is used. The lesson is that a prompt that asks for a customer list
without a privacy constraint, or a hiring prompt without a bias check,
is a prompt that will quietly produce the harmful output. Put the
guardrail in the parameters part, where it cannot be skipped.

### القاعدة 35
Adopt AI by prompting for the adoption itself. The integration
chapter's sequence is a prompt plan: assess readiness, evaluate the
return on investment, pick the business areas AI can improve, write
the implementation roadmap, train the staff, monitor performance with
KPIs, and record the lessons learned. The rule is that adopting AI is
a project like any other, and it should be prompted like one — one
prompt per stage, each with its own output, checked before the next
stage runs. A business that jumps straight to "use AI everywhere"
without a readiness prompt has no baseline to measure against, and no
way to know whether the AI is helping.

### القاعدة 36
Treat the book's case studies as the test for every other rule, not
as proof. The bonus case studies claim a boutique store raised
customer satisfaction by 30% by automating inquiries, a startup halved
its hiring time by screening résumés with prompts, and an e-commerce
company raised revenue by 20% by forecasting seasonal sales with AI
prompts. The lesson is not the numbers — the book gives no method, no
baseline and no sample size for any of them, so the numbers cannot be
verified — but the pattern: each case is a prompt applied to one
business function, measured against one metric, over time. Copy the
pattern (one function, one metric, measured before and after), not
the percentages, and your own case study will be worth more than all
three of the book's.

---

## التمارين

### التمرين 1
Take the book's failing example "Help me with marketing" and rewrite
it as a full four-part prompt (context, specific instructions, output
format, additional parameters) for a real business you know — a local
coffee shop, a bakery, an auto-parts warehouse. Then score both
versions with the demo's `score_business_prompt()` and record which
check moved the score most.

### التمرين 2
Pick one template-shaped prompt from Chapter 2 (brand voice, product
description, content strategy or funnel) and fill in every placeholder
with real values for a real business. Run the demo's
`placeholder_audit()` before and after filling, and write one
paragraph on what the unfilled version would have produced if sent
as-is.

### التمرين 3
Write three sales prompts for the same deal — a cold email, a call
script and a meeting agenda — where each prompt's context is the
output of the previous one (research brief → email → agenda). Check
that no fact in the agenda contradicts a fact in the brief, and note
which handoff would break first if the research prompt were run
carelessly.

### التمرين 4
Write a customer-service reply prompt for an angry customer whose
order arrived late, in two versions: one with no tone parameter and
one with "respond calmly, acknowledge the frustration first, explain
what is being done, give a timeframe". Compare the two prompts with
the demo scorer and explain in two sentences why the tone parameter
changes the answer more than any other single element.

### التمرين 5
Take one social-media prompt and write it twice: once with no
platform limit ("write a tweet about our sale") and once with the
limit stated ("each tweet no more than 280 characters, first tweet
must contain a hook"). Explain why the book warns against assuming the
model knows the platform's limits, and name one limit from the book
that is itself out of date (see Honesty Note).

### التمرين 6
Build a prompt library entry for one business function: the prompt
itself, the role, the four parts, one note on why this version works,
and one note on its limitation. Then write a second version of the
same prompt adapted to a different industry, and list exactly what
changed and what stayed the same.

### التمرين 7
Write a crisis-communication prompt for a product recall using the
book's shape (what happened, what is being done, what the reader
should do next), with an explicit parameter forbidding blame language
and minimising language. Then deliberately remove that parameter and
describe, in one paragraph, what kind of reply the model would be
free to produce without it.

### التمرين 8
Write a strategy prompt that forces a change of viewpoint: take your
own business (or a business you know) and prompt the model to look at
it as a competitor planning to disrupt it, then as a customer it
currently rejects. Compare the two outputs you would expect and write
down one idea from each viewpoint that the ordinary "write a growth
strategy" prompt would never have produced.

### التمرين 9
Write a finance prompt for a monthly budget that supplies real
numbers as context (revenue, costs, currency, time period) and
demands a counted output (a 12-row table plus a yearly total). Then
write the same prompt with the numbers removed and explain, in two
sentences, why the model would invent figures in the second version
and why you must check the arithmetic in the first.

### التمرين 10
Design a measurement plan for one prompt you use regularly: name the
business function, the single metric it should move (conversion rate,
response time, satisfaction, cost per lead), how you will measure
before and after, and how many runs you will test before trusting it.
Then write the book's five-step pre-flight checklist (test several
times, verify accuracy, modify, save working variants, note
limitations) as a one-page procedure your team could actually follow.

---

## قواعد مقترحة للمخرج (Director rules proposed)

The Living Pen Director (`pen_director.py`) writes image-generation
prompts and critiques them. These rules from this lesson map onto that
job — the book's four-part structure applies to a Director brief as
directly as to a business prompt, because a marketing image is a
business deliverable with a brand, an audience and a format:

1. **Rule:** "Every Director prompt for a business or marketing image
   must name the four parts: the business context (brand, audience,
   industry), the specific instruction (what the image must show), the
   output format (medium, aspect ratio, resolution), and the
   parameters (tone, limits, must-include / must-exclude)."
   **Critique check:** the prompt contains a brand/audience context
   clause, an action verb describing the scene, a format token
   (photorealistic / illustration / 9:16 / aspect ratio) and a
   parameter clause (tone word or a limit); fail naming the first
   missing part.

2. **Rule:** "A Director prompt must state the platform limit it is
   made for: a 9:16 vertical for a story/reel, a square for a feed
   post, a 16:9 for a banner — never assume the generator knows the
   placement."
   **Critique check:** the prompt contains an explicit aspect-ratio
   token matching the stated placement; fail if the ratio is missing
   or contradicts the placement.

3. **Rule:** "A Director prompt must ask for one clear hook element —
   the single thing the eye meets first — and one call to action or
   focal message, stated in the prompt itself."
   **Critique check:** the prompt names a focal subject and a focal
   message or action; fail if the image has no stated focal point.

4. **Rule:** "When a Director prompt is revised, change one element at
   a time and re-check: never rewrite the whole prompt in one revision
   pass — the book's iterate loop applies to image prompts too."
   **Critique check:** a revision must list the single element changed
   and keep all other elements identical; fail a revision that changes
   two or more elements at once.

---

## القدرة المدمجة (Integrated capability — proposal, NOT yet applied)

**Target file:** `engine/pen_director.py` (Living Pen engine, Director mode
— `direct()` / `critique()`).

**New rule to add to the Director registry (exact text):**

> "DIRECTOR-RULE-BUSINESS-PROMPT-4PART: Build every Director prompt
> for a business or marketing image from Wright's four parts — (1)
> context: the brand, the audience and the industry the image serves;
> (2) specific instructions: one action verb stating what the image
> must show and what it must achieve; (3) output format: medium,
> style, aspect ratio and resolution stated in numbers; (4)
> additional parameters: tone, a single hook/focal element, one focal
> message or call to action, and at most one negative constraint.
> State the platform placement (story/reel 9:16, feed square, banner
> 16:9) and make the aspect ratio match it. Fill every placeholder
> before use — a prompt with an unfilled [bracket] or {{placeholder}}
> is rejected. When revising, change one element at a time and
> re-check."

**Critique check to add (exact behaviour):** in `critique()`, after the
existing checks, add a check named `business_prompt_4part` that (a)
verifies the prompt contains a context clause naming a brand, audience
or industry, (b) verifies it contains an action verb stating what the
image must show, (c) verifies it contains a format token (medium or
aspect ratio or resolution in numbers), (d) verifies it contains a
parameter clause (a tone word, a limit, or a must-include / must-
exclude), (e) fails if the stated aspect ratio contradicts the stated
placement (9:16 for story/reel, 1:1 for feed, 16:9 for banner), and
(f) fails if any unfilled placeholder (`[ ... ]` or `{{ ... }}`) is
still present. The check returns a violation message naming the first
missing part or the offending placeholder so `direct()` can revise the
prompt.

**Test that proves it (to be added in the engine test suite):**

- `test_director_business_prompt_4part_complete()` — calls `direct()`
  on a marketing request ("a launch image for a local coffee shop's
  new cold brew, for Instagram stories") and asserts the returned
  prompt (1) names a brand/audience context, (2) contains an action
  verb, (3) contains a format token with aspect ratio "9:16", and
  (4) contains a tone word and a focal message.
- `test_critique_rejects_prompt_missing_context()` — calls
  `critique()` on a prompt with no brand, audience or industry
  ("a photorealistic coffee cup on a table, 9:16") and asserts it
  reports a `business_prompt_4part` violation naming the missing
  context part.
- `test_critique_rejects_ratio_placement_mismatch()` — calls
  `critique()` on a prompt that says "for an Instagram story" with
  aspect ratio "16:9" and asserts it reports a
  `business_prompt_4part` violation for the mismatch.
- `test_critique_rejects_unfilled_placeholder()` — calls
  `critique()` on a prompt containing "[brand name]" or
  "{{audience}}" and asserts it reports a `business_prompt_4part`
  violation for the unfilled placeholder.
- `test_critique_rejects_two_negative_constraints()` — calls
  `critique()` on a prompt containing two negative constraints ("no
  text", "without people") and asserts it reports a
  `business_prompt_4part` violation.

**Why this is the right integration:** the book's single most reusable
teaching is its four-part structure plus its insistence that every
placeholder be filled and every platform limit be stated — together
they turn "write a marketing image prompt" from taste into a checklist
the engine can enforce on every generation. Encoding that as one
registry rule plus one critique check turns the whole lesson into a
capability the Pen applies on every business image prompt, instead of
leaving it as text in a lesson file.

---

## Honesty Note

- **What was read:** the complete text of *500+ AI Business Growth
  Templates* (Alex Wright MBA, 2025) as served on Scribd document
  895519544 — all 4,449 lines of the fetched text, lines 0–4449, read
  in 10 sequential `browser.open` passes over the same document page
  (0–526, 526–978, 978–1434, 1434–1900, 1900–2372, 2372–2846,
  2846–3326, 3326–3824, 3824–4326, 4326–4449). Coverage: title page
  and copyright (2025), table of contents (20 chapters), Chapter 1
  (introduction and prompt structure), Chapter 2 (marketing and
  branding), Chapter 3 (sales and conversion), Chapter 4 (customer
  service), Chapter 5 (social media and engagement, including the 50
  social prompts), Chapter 6 (business operations), Chapter 7
  (strategy and growth), Chapter 8 (email and communication), Chapter
  9 (predictive analysis), Chapter 10 (innovation and product
  development), Chapter 11 (team building and HR), Chapter 12 (legal
  and compliance), Chapter 13 (financial planning), Chapter 14
  (crisis management and recovery), Chapter 15 (sustainability and
  ESG), Chapter 16 (AI integration and implementation), Chapter 17
  (training and knowledge management), Chapter 18 (international
  business and expansion), Bonus Section 1 (how to write powerful
  prompts), Bonus Section 2 (leading business AI tools), Bonus Section
  3 (case studies), Bonus Section 4 (FAQs), Bonus Section 5
  (industry-specific templates), and the Z-Library download footer
  with the document description and a 5.0 rating (3 ratings).
- **What was NOT read / what is missing from the rendering:** chapters
  19 and 20, listed in the table of contents, do not appear in the
  Scribd text — the rendering jumps from the end of Chapter 18
  (line 4267) straight to Bonus Section 1 (line 4285). Whether those
  chapters exist in the print book and were dropped from this upload,
  or were never written, cannot be determined from the Scribd page;
  no rule in this lesson depends on them. The book's figures and
  screenshots (Chapter 5 says 10 of its 50 prompts "included a
  screenshot") are not present in the text rendering — only the
  placeholder glyph (￼) where an image sat; no rule depends on those
  images. The table of contents gives no page numbers, so no print
  page count is asserted.
- **The "500+" claim is not verified by the rendering:** the book's
  title promises 500+ templates and its Chapter 10 author's note says
  the innovation section "eventually reaches 100 distinct prompts",
  but the Scribd text renders numbered lists per chapter whose totals
  I did not count template-by-template, and some chapters repeat or
  renumber their lists (Chapter 8 restarts its numbering; Chapter 6
  runs 75 numbered items across five 15-prompt groups). I do not
  assert an exact template count. The lesson's rules are drawn from
  the recurring patterns and the advice passages, not from a count of
  templates.
- **Factual errors inside the book, noted not repeated:** the book's
  platform limits are out of date in places — Chapter 5 says a
  LinkedIn post has a "140-character limit" and that the "see more"
  button appears after 140 characters (LinkedIn posts allow far more),
  and it treats a 280-character tweet limit as current while elsewhere
  saying tweets may exceed 500 characters. These errors are the
  book's, and Rule 10's lesson (state the limit yourself, do not trust
  the model — or the book — to know it) is drawn from them. The three
  case-study percentages (30% satisfaction, hiring halved, 20%
  revenue) are given without method, baseline or sample size and are
  not verified; Rule 36 says so. The text itself is rough in places
  (typos and garbled lines such as "Development of no Brand Voice",
  "Exp Question", "shading board", a stray "498" in Chapter 10), which
  is consistent with a quickly assembled template collection and does
  not affect the general rules extracted.
- **This book is a template collection, not a textbook:** most of its
  text is the templates themselves, grouped by business function, with
  short advice passages in Chapters 1 and 5, author notes at the end
  of most chapters, and the bonus sections. This lesson therefore
  extracts the general rules for writing business prompts from the
  patterns the templates repeat (four-part structure, placeholders,
  roles, counted formats, tone, limits, iteration) and does not list
  or reproduce the templates. Where a template's wording is echoed
  (for example the failing example "Help me with marketing"), it is a
  short functional phrase used as the lesson's subject matter, not a
  copied passage.
- **No 429 / no block:** the document fetched cleanly on every pass; no
  rate-limit error occurred at any point.
- **Originality:** all rules, exercises and code in this lesson are
  written in my own words. No template of the book is reproduced
  verbatim; template patterns (role + context + instruction + format)
  are described in general terms. Short functional phrases from the
  book ("context is king", "Help me with marketing", the four part
  names context / specific instructions / output format / additional
  parameters) are facts and short phrases reused as the lesson's
  subject matter, not copied passages.
- **Counts:** 36 numbered rules, 10 exercises, demo executed with exit 0,
  2 figures generated by the demo code.
