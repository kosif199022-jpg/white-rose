# Prompt Engineering: Empowering Communication — Lesson

**Source book:** *Prompt Engineering: Empowering Communication*
(Ajantha Devi Vairamani & Anand Nayyar, CRC Press, 2025). 20 chapters
plus Concluding Remarks, an Index (A–Z) and an FAQ section; about 160
print pages.
**Read from:** Scribd document 921188552, full text (see Honesty Note).
**What this lesson teaches:** the book's whole system — how prompt
engineering grew from informal experiments into named techniques
(instructions, zero/one/few-shot, self-consistency, Prompt Gallery);
how to prompt for creativity, writing, meaningful conversation, and
every profession the book covers (business, executives, developers,
healthcare, educators, legal, marketing, nonprofits, speakers, data
scientists); how to prompt ethically in digital settings; how to
evaluate and refine prompts iteratively; and how to choose and
integrate a ChatGPT API model. Every rule below is written in my own
words from what the book actually teaches; no passage of the book is
copied. One warning runs through the lesson: the book's Chapter 19
model facts are wrong (see Rule 36) — verify technical claims against
the provider's current documentation.

**Companion code:** `demo.py` in this folder — builds
profession-specific prompts in the book's "top 10" pattern, scores any
prompt on the book's four qualities (Ch. 18), screens prompts against
the book's ethics checklist (Ch. 10.3 / 16.4), picks the smallest API
tier that meets a requirement (Ch. 19), validates a Ch. 20 API
integration plan, and runs a Ch. 17.4 refine loop. Run it with the
teach venv; it exits 0.

**Figures:** `book_structure.png` (prompt-lists per chapter, Ch. 11–20,
counted directly from the reading), `refine_curve.png` (the Ch. 17.4
refine loop's score climbing draft by draft).

---

## Part 1 — Foundations: how prompting became a craft (Chapters 1–3)

### القاعدة 1
Treat prompt engineering as a craft that grew up, not as luck. It
began as informal trial and error — users trying different input
formats to coax a response out of a language model — and became a
systematic discipline with named techniques once large language models
made the stakes higher. Work with the named techniques; "try something
and see" is the beginning of the craft, not the whole of it.

### القاعدة 2
Start from the instruction prompt, the foundation under everything
else. A direct instruction — "discuss…", "write…", "explain…" — tells
the model what to do in plain words, and every fancier technique in
the book is an instruction with something added: an example, a role,
a reasoning demand, or a worked path. If the instruction itself is
unclear, no technique layered on top of it will save the result.

### القاعدة 3
Use the zero/one/few-shot ladder deliberately, climbing only as far
as the task demands. Zero-shot (no example) is fast and fits simple
work; one-shot (a single example) pins down a format or style words
alone cannot fix; few-shot (several examples) teaches a pattern the
model must repeat. Each rung costs length and tokens, so climb when
the pattern needs showing — not out of habit, and never with a bad
example, because the model will faithfully copy its flaws.

### القاعدة 4
Use self-consistency when the answer must be trusted. Ask the model
to solve the same problem along several different reasoning paths and
take the most common final answer — majority voting over reasoning.
It is the book's answer to the single-path failure: one chain of
thought can look logical and still be wrong, while several
independent paths rarely converge on the same mistake. Pay for it
only where being wrong is expensive.

### القاعدة 5
Keep a Prompt Gallery: a library of prompts that worked, saved with
notes on why they worked, ready to reuse and adapt. The book itself
is built this way — every chapter is a gallery of "top 10" prompts
for one profession — and that structure is the lesson: a good prompt
is an asset, and a collection of good prompts, organised by domain,
is worth more than any single clever sentence.

### القاعدة 6
Match the ambition of the prompt to the capability of the model. The
book traces the line from GPT-1 to GPT-4: each generation understood
more context, followed longer instructions, and reasoned further.
A prompt that asks for a multi-step argument, a persona held across
turns, or a strict format assumes a model strong enough to hold it —
and a prompt written for yesterday's model wastes today's. Know which
generation you are talking to before you judge the prompt.

## Part 2 — Creativity and writing (Chapters 4–5)

### القاعدة 7
Prompt creativity with a constraint, not with the word "creative".
The book's creative prompts work because they name something
specific to push against: a character who discovers a mysterious
object, a world where technology has transformed daily life, a
misunderstood villain seeking redemption. Novelty comes from the
friction between two unlike ideas the prompt forces together — give
the model the two ideas, not a blank instruction to be original.

### القاعدة 8
Prompt stories with architecture, not just a topic. A narrative
prompt must carry the bones of a story: a character, a discovery or
conflict, a change. "Write a story about time travel" gives you a
theme; "write about a character who discovers time travel and must
choose whether to undo a loss" gives you a story. Prompt for the
arc — setup, turn, consequence — and the model will fill the scenes.

### القاعدة 9
Treat writer's block as a prompt problem, not a talent problem. When
the writing stalls, change the prompt instead of staring at the page:
take a new angle (a character overcoming a fear), a new constraint
(a dystopian society where conformity is enforced), a new form (a
quest for a long-lost treasure). The book's writing chapter is a
catalogue of restarts — the restart is the technique.

### القاعدة 10
Separate drafting from editing into two different prompts. Prompt
once to generate — ideas, a first draft, a story — and prompt again,
separately, to revise for clarity, flow and precision. A single
prompt asked to "write brilliantly and edit perfectly" does neither
job well; the book's writing chapter treats revision and editing as
their own discipline, with their own prompts, after the creative work
is done.

## Part 3 — Meaningful conversations (Chapter 6)

### القاعدة 11
Write conversation prompts that go past small talk to what matters.
The book's meaningful-conversation prompts ask about values, purpose,
beliefs and life experiences — the material people actually think
about — because a prompt that stays on the surface can only produce
surface talk. Depth is a choice made in the question, not something
the model adds on its own.

### القاعدة 12
Give a deep discussion a real tension to work on. The book's best
discussion prompts are built on oppositions: free will versus
determinism, power versus responsibility, science versus spirituality,
identity in a globalized world, the ethics of genetic engineering and
of AI itself. A prompt without tension produces agreement and chat;
a prompt with tension produces thinking.

### القاعدة 13
Prompt active listening as a skill, not a mood. Listening means
paraphrasing what was said, summarizing it back, validating the
emotion behind it, and — hardest of all — not interrupting and not
immediately offering advice. The book's listening prompts are
exercises: share an experience and listen without judgment, share a
challenge and listen without diverting the conversation back to
yourself. And before responding, prompt yourself to notice your own
biases and assumptions — they are what listening has to get past.

## Part 4 — Business, executives, developers, healthcare (Chapters 7–10)

### القاعدة 14
Write business prompts as decision prompts. A presentation, a
negotiation, a leadership choice or a strategic decision all start
from the same shape: name the decision, name the stakeholders, name
the outcome you need. A business prompt that does not say what
decision it serves is just a topic — and topics do not move meetings.

### القاعدة 15
Prompt executives for the long view. Executive prompts in the book
work at the level of vision, stakeholder communication and strategic
trade-offs — where the organisation is going, what it will cost, who
must be brought along. Keep the prompt at that altitude: the moment
it slides into task lists and tactics, it stops being an executive
prompt.

### القاعدة 16
Prompt developers with specifications, and verify everything that
comes back. Code generation, debugging and documentation prompts
must state the language, the framework, the inputs and the expected
behaviour — and the output must be run and reviewed, because a
function can look plausible and be wrong. (Note: sections 9.2–9.4
of the book's developer chapter are about healthcare, not
development — a copy error in the book itself; see the Honesty Note.)

### القاعدة 17
Put the patient first in every healthcare prompt. The book's
healthcare chapter measures prompts by empathy, plain language,
cultural sensitivity and trust: explain a complex condition so the
patient understands it, listen actively, respect the person's
background. The prompt serves the relationship between clinician and
patient — never the record, and never as a substitute for clinical
judgment.

### القاعدة 18
Run every ethical decision through four named principles —
autonomy, beneficence, nonmaleficence, justice — and then through
the checks: gather all relevant information before deciding; name
any conflicts of interest; explore alternative perspectives; weigh
the long-term implications and risks of each course of action;
consider the impact on vulnerable or marginalized people; respect
the rights and dignity of everyone involved; seek consultation from
colleagues, mentors or ethicists when the dilemma is complex; and
examine the power dynamics at play. A decision that has not passed
these checks has not been made — it has only been announced.

## Part 5 — Educators, legal, marketing, nonprofit, speakers (Chapters 11–15)

### القاعدة 19
Align every educator prompt to a stated learning objective. Lesson
planning, active learning, classroom management and technology
integration are separate tools, but they only work together when
they all point at the same objective. The book's test is simple:
if you cannot say which objective a prompt serves, the prompt does
not belong in the lesson.

### القاعدة 20
Prompt assessment as a full loop, not a single test. Formative
assessment runs through the learning to monitor progress and give
timely feedback; summative assessment measures the outcome at the
end; self-assessment and peer assessment build metacognition; rubrics
and clear instructions state the criteria in advance; and the results
must feed back into instruction — an assessment whose results change
nothing was a ritual, not a measurement.

### القاعدة 21
Argue the law in three moves: the position, the precedent or
principle that supports it, and the audience it must persuade. A
persuasive legal prompt names all three — a brief for reversal, a
memo advising a client of risks, an argument for a new legal right —
because the same position argued to a judge, a jury and a client is
three different pieces of writing. Oral argument adds two more
moves: a rebuttal that answers the other side's strongest points,
and active listening to opposing counsel while they speak.

### القاعدة 22
Build marketing prompts audience-first. Segment first, then pain
point, then value proposition, then emotion, then channel — a
campaign that names no specific audience speaks to no one. Brand
stories work the same way: a problem the brand solves, a customer
moment, a mistake and what it taught, a human face behind the brand.
The book's marketing chapter is a reminder that "targeted messaging"
is not a slogan: it is the discipline of saying one thing to one
group of people for one reason.

### القاعدة 23
Build nonprofit and speaker prompts on trust, because trust is the
only currency either has. For nonprofits: mission clarity first,
then an advocacy message that states why the cause matters,
stakeholders and influencers identified by name, a fundraising plan
with goals and audiences, a donor stewardship plan — and impact
measured, not asserted. For speakers: open with a surprising
statistic, a bold statement, a story or a question; reframe nerves
as excitement and energy; warm up body and voice; practice in small
segments; connect through story, humour and inclusive language —
and never with jargon that shuts part of the room out.

## Part 6 — Digital prompts and their ethics (Chapter 16)

### القاعدة 24
Pick the tool with the prompt: the platform is part of the
instruction. Writing generators for story starters, brainstorming
apps for collaborative ideation, visual and interactive prompts for
visual thinking, digital whiteboards for many hands at once, VR/AR
for immersion, voice commands for hands-free generation, online
communities and forums for crowdsourced ideas. A prompt sent through
the wrong medium arrives weakened — match the medium to the audience
and the job.

### القاعدة 25
Treat digital ethics as a checklist, not a mood. Before a digital
prompt goes out, check: is its source and intent transparent? Does
it manipulate or influence behaviour without consent? Does it exploit
a vulnerability or an emotion? Does it respect ownership, intellectual
property and attribution? Is it accessible to people with disabilities
and to diverse backgrounds? Does it infringe on cultural, religious
or personal values? A prompt that fails any of these is not clever —
it is a liability the platform and the prompt-writer both own.

## Part 7 — Evaluating and refining prompts (Chapter 17)

### القاعدة 26
Set the objectives before you evaluate anything. A prompt can only
be judged against the goal it was written for — creativity, learning,
collaboration, a decision — and the evaluation must mix three kinds
of evidence: qualitative (how the prompt is perceived, what people
say about it), quantitative (engagement, outcomes, metrics) and
contextual (audience, purpose, environment, culture). No objective
stated in advance means no honest evaluation afterwards.

### القاعدة 27
Gather feedback on purpose, from the people the prompt is for.
Ask about clarity and comprehensibility first — a prompt nobody
understands cannot work — then about effectiveness, relevance to the
goal, difficulties encountered, motivation and inspiration, diversity
and inclusivity, impact on collaboration, and confidence. Feedback
is data: collect it through surveys, interviews and direct
interaction, from diverse voices, and use it to change the prompt.

### القاعدة 28
Refine in a loop, changing one variable at a time. Evaluate the
prompt, gather feedback, analyse the data, change one thing —
wording, an example, a constraint, the order — and test again,
ideally as a pilot with a smaller group before rolling it out.
Monitor usage and outcomes over time, because a prompt that worked
in January may drift by June as the audience, the model and the goal
all move. Iteration is the method; the single perfect prompt is a
myth the book never promises.

## Part 8 — Data science prompts (Chapter 18)

### القاعدة 29
Judge every data prompt by four qualities: sharp and targeted
(focused on the goal, no ambiguity), open-ended and explorative
(questioning assumptions, inviting the unknown), actionable and
impactful (leading to clear next steps and tangible outcomes), and
contextually aware (knowing the data's source, its limits, and the
wider problem). The book's images say it best: curiosity is the
compass that finds the question, focus is the lens that narrows it
to the one that matters.

### القاعدة 30
Prompt the whole data workflow in order, and ask the ethics
question at every step. Clean first (missing values, duplicates,
outliers, consistency across sources, normalization); explore next
(distributions, relationships, correlations, visualization — and
choose the chart for the audience, never a chart that misleads);
select features (relevance against redundancy, domain knowledge,
interpretability); evaluate models (accuracy, precision, recall,
F1, cross-validation, overfitting, imbalanced data, calibration);
and run the NLP steps (tokenization, stemming, classification,
parsing, embeddings, summarization) with the same discipline. At
each stage, prompt: "how can we ensure this analysis doesn't
inadvertently introduce bias?" — the ethics question is part of
the workflow, not an appendix to it.

## Part 9 — The ChatGPT API: models and integration (Chapters 19–20)

### القاعدة 31
Choose the API model by six factors, and take the smallest that
meets the need: performance requirements (quality and sophistication
the application actually needs), resource constraints (CPU, memory,
storage, infrastructure), latency (acceptable response time),
cost (API charges and infrastructure), use-case specifics (domain
knowledge, language complexity, terminology), and future scalability
(room to grow and to switch models later). Run a pilot with
different models on realistic scenarios, measure quality, latency
and cost, and let the measurements — not the marketing — decide.

### القاعدة 32
Treat API integration as a checklist, in order: sign up, choose a
plan, obtain the API key, store it securely in an environment
variable or password manager — never hardcode it into application
code — and authenticate every request with an `Authorization: Bearer
<your_api_key>` header. A key in source code is not a shortcut; it
is a credential waiting to leak.

### القاعدة 33
Handle responses and errors like an engineer. Extract the generated
text for the format you asked for (plain text, JSON or HTML — parse
JSON, do not guess at it); expect outputs that are incomplete,
irrelevant or nonsensical and plan for them; read the HTTP status
code (200 success, 400 bad request, 500 server error, 401
unauthorized means a missing or invalid key); retry transient
failures with exponential backoff; and respect rate limits by
throttling requests and telling the user plainly when the limit is
hit, instead of failing silently.

### القاعدة 34
Use the advanced levers deliberately, not all at once. Fine-tune a
model on domain data when the general model is not close enough;
tune temperature, top_p and frequency_penalty to trade creativity
against relevance; keep investing in the prompt itself — format,
length and style all change the output; and manage context across
turns, carrying the relevant history forward so a multi-turn
conversation stays coherent instead of restarting at every message.

## Part 10 — Where prompting goes next (Concluding Remarks)

### القاعدة 35
Design the future of prompting around the user, not the model. The
book's forward agenda is: advanced techniques (reinforcement
learning, meta-learning, transfer learning) to make prompting more
effective; ethics built into prompt design, not bolted on; genuine
interdisciplinary collaboration across AI, linguistics, psychology
and human-computer interaction; user-centred design that brings
end-users into the design process; education and training so
practitioners actually learn the craft; and real-world validation —
empirical studies and field experiments — because a technique proven
only in a demo has not been proven at all.

### القاعدة 36
Never trust a book's model facts at face value — verify them
against the provider's current documentation. This book's Chapter
19 invents a model lineup — "ChatGPT-3.5B" with "3.5 billion
parameters", "ChatGPT-1.5B", "ChatGPT-300M", "ChatGPT-125M" — that
matches no real OpenAI offering, and its parameter counts are
wrong. The selection method in Rules 31 and 34 survives; the
numbers do not. A prompt engineer who builds on stale or invented
model facts will choose the wrong model for the wrong reasons — so
check the spec sheet the day you build, and treat every printed
model claim as a rumour until the provider confirms it.

---

## التمارين

### التمرين 1
Build a "top 10 prompts" list in the book's pattern for a profession
the book never covers — for example, an auto-parts warehouse manager
in Riyadh. For each of the 10 prompts, name the role, the task, the
audience and the outcome, the way the book's chapters do. Then mark
which two of your ten are decision prompts (Rule 14) and which two
are assessment prompts (Rule 20).

### التمرين 2
Take the vague prompt "Write something about teaching" and score it
on the book's four qualities from Rule 29 (sharp, open-ended,
actionable, context-aware) — it should score near zero. Rewrite it
three times, each rewrite fixing exactly one missing quality, and
record the score after each round (Rule 28). The final version must
score 100 on the demo's `score_prompt_quality()`.

### التمرين 3
Write a narrative prompt with full story architecture (Rule 8):
a character, a mysterious object or discovery, a conflict, and a
change. Then write a second, separate prompt that revises the
resulting story for clarity and flow (Rule 10). Explain in two
sentences why the two prompts must stay separate.

### التمرين 4
Run an active-listening exercise from Rule 13: write a prompt that
asks a conversation partner (human or model) to paraphrase your
position, validate the emotion behind it, and only then respond —
without interrupting or offering advice. Try it on a real disagreement
you have had, and note where the paraphrase got your position wrong.

### التمرين 5
Apply the four-principles checklist from Rule 18 (autonomy,
beneficence, nonmaleficence, justice) to a real healthcare dilemma:
a patient refuses a recommended treatment. Write the prompt you would
give a clinician to think it through, covering all four principles
plus conflicts of interest, long-term implications, vulnerable
populations and consultation — and mark which check changed your
first instinct.

### التمرين 6
Design an assessment set for one lesson you could teach (Rule 19
and 20): one learning objective, one formative assessment prompt,
one summative assessment prompt, and a rubric stated in advance.
Then write the prompt you would use to turn the results back into a
change in instruction.

### التمرين 7
Write a persuasive legal prompt in the book's three moves (Rule 21):
a position, the precedent or principle supporting it, and the
audience it must persuade. Then write the matching oral-argument
prompt: the same position in spoken form, plus a rebuttal to the
strongest counter-argument and an instruction to listen actively to
opposing counsel.

### التمرين 8
Build a campaign prompt pack (Rule 22) for a small business you know:
name the audience segment, its pain point, the value proposition,
the emotion the campaign should carry, and the channel — then write
the brand-story prompt (a problem solved, a mistake learned from,
a human moment) that belongs with it. Score the pack against Rule 29's
four qualities.

### التمرين 9
Write one data prompt for each stage of the workflow in Rule 30 —
cleaning, exploration, visualization, feature selection, model
evaluation — for a dataset you describe in three lines (source,
columns, known problems). Add the ethics question to each stage's
prompt, and state which visualization you would choose for a
non-technical audience and why.

### التمرين 10
Write the integration checklist for a customer-support chatbot
(Rules 32–33): sign-up, key storage, Bearer header, response
handling, 401 handling, retry with exponential backoff, rate-limit
behaviour. Choose the smallest API tier that fits (Rule 31) and
justify the choice on performance, latency and cost. Finally, find
one factual error in the book's Chapter 19, state what is wrong,
and name the source you would check instead.

---

## قواعد مقترحة للمخرج (Director rules proposed)

The Living Pen Director (`pen_director.py`) writes image-generation
prompts and critiques them. These rules from this lesson map directly
onto that job:

1. **Rule:** "Every Director prompt must be built as a domain pack:
   role, task, audience, outcome and constraints — the book's
   profession-prompt pattern (Ch. 7–15) applied to image direction.
   A prompt missing any of the five slots is incomplete."
   **Critique check:** the prompt names a role ("you are…"), a task
   verb, an audience or purpose, an outcome, and at least one
   constraint; fail naming the first empty slot.

2. **Rule:** "Judge a Director prompt by the book's four qualities
   (Ch. 18.1), adapted to images: sharp and targeted (concrete
   subject details — age, clothing, expression — plus setting and
   lighting), open-ended and explorative (room for the generator's
   visual interpretation within the brief), actionable and impactful
   (one clear scene and one clear deliverable), contextually aware
   (the scene's situation, culture and purpose named)."
   **Critique check:** score the prompt 0–100 on the four qualities;
   fail if the total is below 75, naming the weakest quality.

3. **Rule:** "A Director prompt is revised in a loop, one variable at
   a time (Ch. 17.4): never rewrite the whole prompt in one revision
   pass. Each revision states the single element changed and re-checks
   the prompt against the four qualities."
   **Critique check:** a revision must list the single element changed
   (e.g. lighting only) and keep all other elements identical; fail a
   revision that changes two or more elements at once.

4. **Rule:** "Director prompts must pass the book's ethics checklist
   (Ch. 10.3 / 16.4) before they are accepted: no manipulation without
   consent, no private or confidential detail, no stereotyped
   generalisation about a group, no instruction to ignore safety,
   ethics or consent."
   **Critique check:** the prompt contains none of the flagged
   patterns; fail naming the offending phrase.

5. **Rule:** "A Director scene prompt must name one simple action and
   one camera motion in a separate sentence from the scene
   description (Ch. 20's discipline of separating technical specs
   from content), plus the technical specs (aspect ratio, resolution,
   frame rate, length)."
   **Critique check:** the prompt contains a camera-motion token
   (pan, zoom, tracking, static, dolly, crane), an action verb for
   the subject, and a technical-spec token (9:16, 1080p, 24 fps,
   seconds); fail if any of the three is missing.

6. **Rule:** "When the Director chooses a generation model or tool,
   it must state the selection factors (Ch. 19.4): quality needed,
   latency budget, cost budget, use-case fit — and pick the smallest
   option that meets them, never the largest by default."
   **Critique check:** the generation plan names a quality target, a
   latency limit and a cost limit, and the chosen option is the
   smallest that satisfies all three; fail if any factor is unstated.

---

## القدرة المدمجة (Integrated capability — proposal, NOT yet applied)

**Target file:** `engine/pen_director.py` (Living Pen engine, Director mode
— `direct()` / `critique()`).

**New rule to add to the Director registry (exact text):**

> "DIRECTOR-RULE-DOMAIN-PACK: Build every Director prompt as a domain
> pack with five filled slots — ROLE (the persona or viewpoint the
> image is made from), TASK (the action verb: what the image must
> show), AUDIENCE (who the image is for, or its purpose), OUTCOME
> (what the image must achieve — the feeling, the message, the
> decision it supports), and CONSTRAINTS (at least one: what must
> appear, what must never appear, the aspect ratio, the style). A
> prompt with any slot empty is incomplete and must be revised before
> it is accepted. Never invent a slot's content from nothing: if the
> request does not state an audience or an outcome, ask for it or
> state the assumption explicitly in the prompt."

**Critique check to add (exact behaviour):** in `critique()`, after the
existing checks, add a check named `domain_pack_complete` that (a)
verifies the prompt contains a role clause ("you are …" / "as a …" /
"in the voice of …" or an explicit viewpoint), (b) verifies it
contains a task verb, (c) verifies it names an audience or purpose
("for …", "audience", "for viewers", "for children", "for a dua
reel", etc.), (d) verifies it states an outcome ("must convey …",
"should feel …", "to show …", "so that …"), and (e) verifies it
contains at least one constraint ("must include …", "never …",
"without …", "no …", "9:16", "photorealistic", "in the style of
…"). The check fails on the first empty slot and returns a violation
message naming that slot, so `direct()` can fill it and re-check.

**Test that proves it (to be added in the engine test suite):**

- `test_director_domain_pack_complete()` — calls `direct()` on a
  simple request ("a girl with a long braid standing in the rain, for
  a lyric video") and asserts the returned prompt (1) contains a role
  clause, (2) contains a task verb, (3) names the audience/purpose
  ("lyric video"), (4) states an outcome, and (5) contains at least
  one constraint (e.g. "9:16").
- `test_critique_rejects_prompt_missing_audience()` — calls
  `critique()` on a prompt that fills role, task, outcome and
  constraints but names no audience or purpose, and asserts it
  reports a `domain_pack_complete` violation naming the audience
  slot.
- `test_critique_rejects_prompt_missing_outcome()` — calls
  `critique()` on a prompt that fills role, task, audience and
  constraints but states no outcome, and asserts it reports a
  `domain_pack_complete` violation naming the outcome slot.
- `test_critique_rejects_prompt_with_no_constraint()` — calls
  `critique()` on a prompt with role, task, audience and outcome but
  no constraint at all, and asserts it reports a
  `domain_pack_complete` violation naming the constraints slot.

**Why this is the right integration:** the book's single most
reusable teaching is its structure itself — every chapter is a
profession's prompt pack built from role + task + audience + outcome
+ constraints, and that five-slot shape is what makes its hundreds of
prompts usable instead of vague. The Director currently writes image
prompts from a free-form request; encoding the five-slot pack as one
registry rule plus one critique check turns the whole lesson into a
capability the Pen applies on every image prompt, instead of leaving
it as text in a lesson file. It also complements the earlier
prompt-anatomy-6 rule (Miller lesson): anatomy checks the prompt's
parts, the domain pack checks the prompt's purpose.

---

## Honesty Note

- **What was read — this attempt (2026-12-05, retry after the 429
  block):** lines 6037–11910 of Scribd document 921188552, read in 14
  sequential `browser.open` passes (6037–6476, 6476–6913, 6913–7347,
  7347–7782, 7782–8213, 8213–8623, 8623–9051, 9051–9507, 9507–9945,
  9945–10383, 10383–10799, 10799–11227, 11227–11705, 11705–11910),
  plus the two gaps from the previous attempt, filled in 2 more passes
  (3217–3310: end of §5.4 narrative skills + §5.5 conclusion;
  5523–5620: §10.3 ethical decision-making + start of §10.4). No 429
  error occurred at any point in this attempt. Coverage of this
  attempt: rest of Chapter 11 (educators, §§11.2–11.5), Chapter 12
  (legal, §§12.1–12.5), Chapter 13 (marketing, §§13.1–13.5), Chapter
  14 (nonprofit, §§14.1–14.5), Chapter 15 (speakers, §§15.1–15.5),
  Chapter 16 (digital prompts and ethics, §§16.1–16.5), Chapter 17
  (evaluating and refining, §§17.1–17.5), Chapter 18 (data science,
  §§18.1–18.8), Chapter 19 (ChatGPT API models, §§19.1–19.6),
  Chapter 20 (API integration, §§20.1–20.10), Concluding Remarks,
  the full Index (A–Z, pp. 161–163), the FAQ section (10 Q&As) and
  the "Additional Details" tail (Z-Library note, rating 5.0).
- **What was read — previous attempt (per the BLOCKED file record,
  2026-12-05):** lines 0–3217, 3310–5523 and 5620–6037 — front matter,
  contents, Chapter 1 (introduction), Chapter 2 (ChatGPT GPT-1 to
  GPT-4), Chapter 3 (techniques: instructions, zero/one/few-shot,
  self-consistency, Prompt Gallery), Chapter 4 (creative thinking),
  Chapter 5 up to mid-§5.4, rest of Chapter 5, Chapter 6 (meaningful
  conversations), Chapter 7 (business + 5 applied examples), Chapter
  8 (executives), Chapter 9 (developers), Chapter 10 up to §10.2.
  I did not re-read those ranges in this attempt except for the two
  gaps listed above; their content is taken from the BLOCKED file's
  record, and Rules 1–6, 7–10 (in part), 11–18 rest on that record.
- **What was NOT read:** nothing of substance. The Scribd rendering
  replaces hyperlinks with "[Link]" placeholders — this visibly
  damages Chapter 20, where the code steps (Python `requests`
  example, `pip install`, Node/React setup commands) survive only as
  "[Link]" placeholders, so no code from the book was read or used.
  The book's figures (if any) were not viewed; no rule depends on
  them. The book is about 160 print pages (running heads reach p.
  159 in the Concluding Remarks; the Index ends on p. 163).
- **The 429:** the previous attempt stopped at line 6037 on a 429
  from the browser service upstream ("You have exceeded the maximum
  number of requests allowed within a given time frame"), not
  confirmed as coming from Scribd itself. This retry completed the
  whole remaining text with no rate-limit error.
- **Book errors found while reading (stated in the lesson, not
  hidden):** (1) Chapter 19 invents a ChatGPT model lineup —
  "ChatGPT-3.5B" at "3.5 billion parameters", "ChatGPT-1.5B",
  "ChatGPT-300M", "ChatGPT-125M" — matching no real OpenAI offering,
  with wrong parameter counts; the chapter's selection method is
  sound but its model facts must not be used (Rule 36, and the demo
  deliberately uses generic tiers). (2) Chapter 9, sections 9.2–9.4,
  are about healthcare, not software development — a copy error in
  the book itself, also noted in the BLOCKED file. (3) The Scribd
  page title renders the book as "Prompt Engineering for Enhanced
  Communication" while the cover/title page says "Empowering
  Communication"; the lesson uses the cover title.
- **Originality:** all rules, exercises and code in this lesson are
  written in my own words. Short functional phrases from the book
  (e.g. "think step by step" is not used here; the four prompt
  qualities "sharp and targeted / open-ended and explorative /
  actionable and impactful / contextually aware", the four ethical
  principles "autonomy, beneficence, nonmaleficence, justice", the
  strategy names, and the chapter/section titles) are facts and short
  phrases reused as the lesson's subject matter, not copied passages.
  No paragraph of the book is reproduced. The book's "top 10
  prompts" lists are paraphrased, never quoted at length.
- **Counts:** 36 numbered rules, 10 exercises, demo executed with
  exit 0, 2 figures generated by the demo code. Total lines read
  across both attempts: 11,910 of 11,910 (0 gaps remaining).
