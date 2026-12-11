# 101 Best Funnel Prompts — Lesson

**Source book:** *101 Best Funnel Prompts To Help You Become Millionaire*
(FREEDOM FUNNELS™). Scribd document 854150851, full text (see Honesty
Note). No named author on the cover rendering; the author describes
having built 500+ sales funnels for clients.
**What this lesson teaches:** how to write prompts that produce
high-converting sales-funnel copy — not by copying the book's 101
example prompts, but by extracting the general rules behind them: the
book's 8-step framework (framework → context → role → brainstorm →
prompts → engineer → formulas → reverse engineer), how to feed context,
how to assign roles, how to work a prompt in a chain from brainstorm to
finished asset, how to turn finished copy into reusable templates
(niche + framework + topics + examples), and the fifteen copywriting
formulas the book collects (PAS, AIDA, Before-After-Bridge and the rest)
and which funnel stage each one fits. Every rule below is written in my
own words from what the book actually teaches; no prompt or passage of
the book is copied.

**Companion code:** `demo.py` in this folder — builds a funnel prompt
from the book's 8-step framework, scores any funnel prompt against a
checklist drawn from this lesson, maps copywriting formulas to funnel
stages, and reverse-engineers a reusable template from a finished piece
of copy. Run it with the teach venv; it exits 0.

**Figures:** `funnel_framework.png` (the book's 8-step framework as a
pipeline from asking to reverse engineering), `formula_stage_map.png`
(which copywriting formula fits which funnel stage).

---

## Part 1 — What this book is, and what it is not (Rules 1–3)

### القاعدة 1
Treat a prompt collection as a pattern book, not a textbook. This book
is mostly lists of example prompts plus a framework around them; it
teaches no theory of language models and proves nothing about
conversion rates. The durable value is not any single example sentence
— those are generic starters — but the repeated shapes underneath them:
context first, role second, brainstorm third, then the writing prompt,
then engineering and repurposing. Learn the shapes; do not memorise the
sentences.

### القاعدة 2
Think of a funnel as one journey with many assets, not as many separate
pieces of copy. The book's whole premise is that ads, landing pages,
sales pages, order forms, product pages, launch campaigns, video sales
letters and emails are stages of one system that moves a stranger toward
a purchase. A prompt that writes one asset well but ignores where that
asset sits in the journey — what the reader already knows, what they
must believe next, what action comes after — is a prompt for a fragment,
not for a funnel.

### القاعدة 3
Use AI as leverage on your own funnel skill, not as a substitute for
it. The book's opening argument is that AI changes how funnels are
built and that the people who learn to direct it will out-produce those
who fear it. The honest reading of that claim is narrower: the model
can draft fast, vary angles fast and repurpose fast, but it cannot know
your customers, your proof or your offer. The prompt writer's job is to
supply the judgement — the offer, the audience, the proof — and let the
model supply the volume.

## Part 2 — The vocabulary: prompts, engineering, two kinds of intelligence (Rules 4–6)

### القاعدة 4
Keep four acts distinct, because the book uses four different words for
them and they are four different skills. A *prompt* is the input you
feed the model. *Prompting* is the act of feeding inputs to get outputs.
*Prompt engineering* is optimising and expanding the inputs based on the
outputs you get — the iterative work after the first answer. *Reverse
prompt engineering* is feeding finished text back to the model and
asking for the prompt template or formula behind it. Most beginners only
do the first act; the book's system lives mostly in the third and
fourth.

### القاعدة 5
Separate factual intelligence from generative intelligence and use each
only for its own job. Factual intelligence draws answers from a
knowledge base — search results, databases, stored facts — and is the
mode for anything verifiable. Generative intelligence writes brand-new
text from trained patterns — sales letters, emails, headlines — and is
the mode for copy. The practical rule: never ask the generative mode to
supply facts (a price, a result, a testimonial, a statistic) and never
ask the factual mode to write persuasively. When a prompt mixes the two
jobs, say which parts are facts you supply and which parts are copy to
invent.

### القاعدة 6
Remember that a language model is a human-like text generator, not a
database and not a marketer. It predicts likely text; it does not know
whether your offer converts, whether your guarantee is real, or whether
your customers actually feel the pain you describe. Every factual claim
in funnel copy — a number, a client name, a result — must come from you
in the context, never from the model's imagination. A prompt that leaves
the proof blank invites the model to invent proof, and invented proof in
sales copy is a false claim.

## Part 3 — The 8-step framework (Rules 7–12)

### القاعدة 7
Run the book's eight steps in order and do not skip ahead to the writing
step. The framework is: (1) frameworks — ask what the model prefers to
be fed; (2) context — describe the business and the offer; (3) assign a
role — tell the model which specialist it is; (4) brainstorm — ask for
ideas, headlines, angles and stories; (5) prompts — feed the actual
writing prompts; (6) engineer — optimise and expand the responses;
(7) formulas — test new formulas on the same input; (8) reverse prompt
engineer — turn good outputs back into templates. Each step exists
because the next step depends on it: the role only works once the
context is loaded, and the formulas only help once there is a draft to
vary.

### القاعدة 8
Ask first. Before feeding any writing prompt, ask the model what it
would prefer you feed it to get the best outcome rather than generic
copy. This is the book's opening move and it is a real technique: it
surfaces the model's own preferences for specificity, context and
open-ended questions, and it turns a one-shot request into a
collaboration in which the model tells you what it is missing. Treat the
answer as a checklist for the context you are about to write, not as a
formality to skip.

### القاعدة 9
Follow the five prompting habits the model itself recommends in the
book: be clear and specific (exact words and details, not vague
requests); provide context (background about the topic and situation);
ask open-ended questions (questions that need detailed answers, not
yes/no); use natural language (phrase prompts like a conversation); and
be patient (expect several prompts and follow-ups before the answer is
right). These five are the whole of the book's explicit prompting
theory, and they are worth more than the 101 examples: any funnel prompt
that violates one of them will underperform no matter how clever its
wording.

### القاعدة 10
Never open with the immediate ask. The book's bad-prompt examples all
share one shape: a single sentence demanding finished copy with no
context, no role and no goal — "write sales copy for my business", "give
me ten emails", "rewrite this whole script better". The failure is not
rudeness or brevity; it is that the model has nothing to be specific
about, so it returns the most generic copy it knows. If your prompt
could be sent to a stranger who knows nothing about your business, it
is an immediate ask, and it will get a stranger's answer.

### القاعدة 11
Work in a chain, not in a single shot. The book never writes a finished
asset in one prompt: it feeds context, confirms understanding, asks for
ideas, picks one idea, drafts from it, expands the winners, repurposes
the result, rewrites it in another voice, and finally reverse-engineers
it. Each message does one job and hands its output to the next message.
A single giant prompt that tries to do all of that at once gives the
model no place to check its understanding and no way for you to steer
it mid-course.

### القاعدة 12
Keep each step to one job and expand gradually. The worked example in
the book asks for ideas, then picks the lead-magnet idea, then asks for
lead-magnet ideas specifically, then builds an ebook from one of them,
then asks for a checklist, then a title, then ten headlines, then picks
two and rewrites them. The pattern is narrowing, not widening: each step
takes the previous output and makes it smaller, sharper or more
specific. A prompt that asks for ten headlines and a full draft and a
rewrite in the same message is doing three steps at once and will do all
three badly.

## Part 4 — Feeding context (Rules 13–16)

### القاعدة 13
Feed the context before asking for anything, and feed it generously.
The book's context list is long on purpose: who you are, your business
name, the problems you solve, your customers' pain points, the solution
you sell, the benefits people get, the impact when the problem is
solved, the emotions people feel, your offers, how the offer has helped
people, what others said they liked, your backstory, your epiphany, your
mission, your guarantee, and the frequently asked questions. The rule is
simple: the more of these the model knows, the less generic the copy.
A funnel prompt with two lines of context will produce two-lines-of-
context copy.

### القاعدة 14
Put the customer's inner world in the context, not just the product
facts. The book's list spends most of its items on feelings — pain
points, internal emotions, the impact of the problem being solved, what
people said they liked — and only a few on the offer itself. That is the
point: funnel copy persuades by naming what the reader already feels,
and the model cannot name it unless you told it. A context block that
lists features and prices but no pain, no emotion and no stakes will
produce copy that lists features and prices.

### القاعدة 15
Confirm understanding before you proceed. The book's worked context
ends with a check — in effect, "does that make sense so far?" — and the
next step only starts after the model confirms. Treat that checkpoint as
mandatory in a chain: after feeding context, ask the model to restate
the offer, the audience and the goal in its own words, and correct it
before any copy is written. A misunderstanding caught at the context
stage costs one message; the same misunderstanding caught after a full
draft costs the whole draft.

### القاعدة 16
Write the context once and reuse it for every asset in the funnel. The
same context block feeds the lead magnet, the ebook, the landing page,
the social post and the email newsletter in the book's worked example —
the prompt for each new asset says, in effect, "use the context above".
That reuse is what keeps a funnel consistent: the same offer, the same
audience, the same voice across assets. Save your context block as a
standing document and paste it at the start of every new funnel
conversation instead of re-explaining the business each time.

## Part 5 — Assigning roles (Rules 17–19)

### القاعدة 17
Assign a role before writing, because the role tells the model which
knowledge to draw on. The book's reasoning is that a role selects a
knowledge base: a copywriter pulls from copywriting patterns, a
financial analyst from financial patterns, a teacher from teaching
patterns. Without a role the model averages across all of them and
produces average copy. With the wrong role — a poet asked to write an
order form — it produces the wrong kind of good copy. The role is not
decoration; it is the single cheapest way to steer the model's
expertise.

### القاعدة 18
Choose the role from a category that matches the job, not from a
favourite title. The book organises roles into seven categories —
business consulting, writing and editing, marketing and advertising,
design and multimedia, education and instruction, entertainment, and
others — and lists several roles inside each. The category is the
decision: a landing page needs a marketing or writing role, a case study
needs a writing or consulting role, a video script needs a writing or
entertainment role. Pick the category first, then the sharpest role
inside it, and say why that role fits this asset.

### القاعدة 19
Make the role specific and senior, not generic. "Act as a copywriter"
is a weak role; the book's worked example uses a much sharper one — a
highly experienced copywriter from a successful funnel agency, writing
a checklist of conversion improvements. Specificity in the role does
three things at once: it sets the level of expertise, it sets the
standard of the output, and it sets the vocabulary. Add the domain
("for course creators"), the seniority ("highly experienced") and the
deliverable ("as a checklist") to the role, and the output tightens
accordingly.

## Part 6 — Brainstorm before you write (Rules 20–21)

### القاعدة 20
Brainstorm first and commit later. The book's sequence asks for ideas,
headlines, angles and stories before any finished copy is requested,
and it asks for them in quantity — ten headlines, several lead-magnet
ideas, a few content ideas. The purpose is selection: you cannot pick
the best angle if the model only ever offered you one. Generate broadly,
then judge the options against your audience and your offer, then build
only from the winner. A prompt chain that skips brainstorming goes
straight from context to a finished draft of an unexamined idea.

### القاعدة 21
Let the brainstorm choose the asset. In the worked example the model
suggests a free lead magnet, the user picks that idea, and everything
after it — the ebook, the checklist, the headlines, the post, the email
— grows out of that one choice. The lesson is to treat brainstorming as
a decision point, not as entertainment: when the model offers several
good directions, choose one explicitly, name it back to the model, and
let the rest of the chain build on the chosen one. A chain that never
chooses drifts between ideas and finishes none of them.

## Part 7 — Engineering: expand, vary, repurpose, restyle (Rules 22–26)

### القاعدة 22
Expand in rounds and let the user pick the winners. The book's
engineering step is: get a first response, praise the good part, pick
the best items, and ask for more of those — ten headlines, then pick a
few, then expand on the picked ones. This is human-in-the-loop
selection, and it is the engine of the whole method: the model
generates, you select, the model expands your selection. A chain that
accepts the first draft as final wastes the model's real strength,
which is generating options cheaply, and a chain that never selects
wastes yours, which is judgement.

### القاعدة 23
Vary one dimension at a time. The worked rewrite takes two chosen
headlines and changes only their emotional frame — to a fear-based
frame, showing what the reader is missing — while keeping the topic,
the audience and the promise the same, and it adds one fixed
requirement to both. That is the correct way to test a variation: hold
everything else constant so you can tell whether the new frame helped.
Changing the frame, the audience, the offer and the length in one
rewrite tells you nothing about which change mattered.

### القاعدة 24
Repurpose one finished piece into many assets instead of writing each
asset from scratch. The book turns one ebook into a social-media post
and then into an email newsletter, each time saying "use the context
above" and naming only the new format and the new audience. The
repurposing prompt is short because the context and the content already
exist; only the container changes. Plan your funnel prompts this way:
write the core piece once, then write one short repurposing prompt per
asset (post, email, ad, script), each naming the new format, the new
audience and the new call to action.

### القاعدة 25
Rewrite in a named voice for a named audience — always as a pair. The
book rewrites the same post in two famous voices, but each rewrite also
names its audience: one for friends and followers, in a conversational
voice that does not sound like selling; the other direct and salesy,
for busy business owners of a stated age group, on a stated platform.
Voice without audience is an imitation exercise; audience without voice
is a generic draft. The pair is what makes the rewrite work: the voice
sets the tone, the audience sets the bluntness, the vocabulary and the
length. And remember the limit: imitating a named person's voice is a
style tool for your own copy, never a claim that the person wrote or
endorsed it.

### القاعدة 26
Add your personal touch last, after the AI draft exists. The book's
final content step is a set of first-person openings only the author
could write: a client meeting yesterday, a pattern noticed among course
creators, a decision to create the ebook and why. No prompt can generate
those, because they are your experience, and no funnel converts on
generic copy alone — the personal story is what makes the copy yours
and believable. The rule for the chain is therefore: let the model
draft the structure and the options, then write the story yourself and
let the model polish it. Never ask the model to invent your backstory,
your client meeting or your epiphany.

## Part 8 — Templates: niche, framework, topics, examples (Rules 27–28)

### القاعدة 27
Build every reusable template from the same four slots: niche, framework,
topics, examples. The book's template section defines them plainly: the
*niche* is the general topic and the audience it targets; the *framework*
is the format or medium (a blog series, a podcast, a webinar, a sales
page) that sets the style and structure; the *topics* are the subtopics
inside the niche; the *examples* are ready-made prompts that show the
shape of what you want. A prompt built from all four slots is complete;
a prompt missing the niche drifts, missing the framework has no shape,
missing the topics has no depth, and missing the examples has no model
to follow.

### القاعدة 28
Treat a template as a formula with blanks, and test it across niches.
The book demonstrates the same four-slot template on four different
niches — entrepreneurship, mental health, restaurant operations, sleep
coaching — each time with the same shape and different contents. That is
the test of a good template: change the niche and the topics, keep the
framework and the example shape, and the output should still be good.
If a template only works for one niche, it is not a template, it is a
single prompt. Keep your working templates in a library with the slots
labelled, so a new funnel starts from a proven shape rather than from a
blank page.

## Part 9 — The copywriting formulas (Rules 29–33)

### القاعدة 29
Pick a copywriting formula the way you pick a tool: by the job, not by
fashion. The book collects fifteen formulas — among them
Problem-Agitate-Solve, AIDA, Before-After-Bridge, a credibility-first
framework, story-selling, unique selling proposition, social proof,
scarcity, pain-pleasure, customer journey, features-advantages-benefits,
solution-focus, value proposition, future pacing and transformational —
and presents them as interchangeable options for the same input. The
skill is not knowing the list; it is matching one formula to one funnel
stage and one reader state, and then testing another formula on the same
input to compare.

### القاعدة 30
Match the formula to how aware the reader already is. A reader who
feels the pain but has no solution needs Problem-Agitate-Solve: name the
problem, press on the pain points, then offer the solution. A cold
reader who has never heard of you needs AIDA: capture attention first,
build interest, create desire, then ask for action — in that order, with
no step skipped. A reader who can picture a better future needs
Before-After-Bridge: show the current state, show the desired state,
and present the product as the bridge between them. Prompt for the
formula by name and by its steps, so the model builds the argument in
the formula's order instead of drifting into a generic pitch.

### القاعدة 31
Use social proof and scarcity as layers on top of an argument, never as
the argument itself. Social proof (testimonials, reviews, case results)
builds credibility and scarcity (limited availability, urgency) creates
a reason to act now — but neither explains why the product is the right
solution, which is the job of PAS, AIDA or Before-After-Bridge. In a
prompt, that means: name the base formula first, then add one line
asking for a proof element or an urgency element in its place. And both
layers need real material from your context — a real testimonial, a real
limit — because a prompt that asks the model to invent proof or invent
scarcity produces false claims in your sales copy.

### القاعدة 32
Give each funnel stage its own formula, following the customer journey.
The book's customer-journey framework maps copy to the reader's
progress from awareness to purchase and beyond, and the implication is
direct: the ad that creates awareness (AIDA, story-selling), the landing
page that builds desire (Before-After-Bridge, value proposition), the
sales page that closes (PAS, transformational, future pacing) and the
follow-up email that retains (social proof, solution-focus) are four
different prompts with four different formulas. A funnel that uses one
formula everywhere sounds like one note played four times; a funnel that
matches formula to stage sounds like a conversation that moves forward.

### القاعدة 33
Prompt for benefits, not features. The features-advantages-benefits
framework makes the distinction explicit: a feature is what the product
has, an advantage is what the feature does, and a benefit is what the
customer gets. Funnel copy that lists features asks the reader to do
the translation work; copy that states benefits does the work for them.
In the prompt, therefore, ask for the benefit in the reader's words —
time saved, money kept, fear removed, status gained — and name the
feature only as the reason the benefit is true. The same discipline
applies to the unique-selling-proposition and value-proposition
formulas: the prompt must name what sets the offer apart and what value
the customer receives, not just what the offer contains.

## Part 10 — Reverse engineering, testing, and honest limits (Rules 34–36)

### القاعدة 34
Reverse engineer every good piece of copy you meet into a reusable
template. The book's final step feeds a finished ebook — its outline and
its headlines — back to the model and asks for a formula any business
can use, not just the original seller. That is the highest-leverage move
in the whole system: one good asset becomes a template that generates
the next ten assets. Make it a habit: whenever copy performs well, or
whenever you admire someone else's copy, feed it to the model and ask
for the outline, the formula and the prompt template behind it — then
save the template in your library with the niche slots blanked out.

### القاعدة 35
Test formulas against each other on the same input. The framework's
"formulas" step is an instruction to run new formulas on the same input
you already fed the model — the same offer, the same audience, the same
context — and compare the outputs. That is an A/B test conducted inside
prompting: hold the input constant, vary only the formula, and judge
which argument structure persuades best for that stage. Keep the
winning formula attached to the stage in your funnel notes, and re-test
it when the offer or the audience changes, because a formula that wins
for a cold audience may lose for a warm one.

### القاعدة 36
Know what this book cannot teach you. Its prompts are generic starters
written for any business, so they carry no proof, no numbers, no
testimonials and no knowledge of your customers; its style imitations
borrow famous voices without any endorsement; and its promise in the
title is marketing, not a measured result. A converting funnel still
needs four things no prompt can supply: a real offer people want, real
proof it works, a real understanding of the reader's pain, and your own
story. Treat the book as a system for drafting, varying and repurposing
copy fast — and treat the offer, the proof and the story as your job,
not the model's.

---

## التمارين

### التمرين 1
Write down the book's 8-step framework from memory (frameworks →
context → role → brainstorm → prompts → engineer → formulas → reverse
engineer), then explain in one sentence each what breaks if you skip
step 2 (context) and what breaks if you skip step 4 (brainstorm).

### التمرين 2
Write a context block for a real or invented business using at least
ten items from Rule 13 (who you are, business name, problem, pain,
solution, benefits, impact, emotions, offers, backstory, epiphany,
mission, guarantee, FAQs, testimonials). Then delete the pain points
and the emotions and read the block again: describe in two sentences
what kind of copy it would now produce.

### التمرين 3
Take the immediate-ask prompt "write sales copy for my business" and
rewrite it as a three-message chain: message 1 feeds context and asks
for confirmation, message 2 assigns a specific senior role, message 3
asks for a brainstorm of five angles before any draft. Mark which of
the five habits from Rule 9 each message satisfies.

### التمرين 4
Pick one funnel asset (a landing page, an email, a video script) and
write three role assignments for it, one from each of three different
categories in Rule 18 (for example writing, marketing and consulting).
Explain in two sentences how the copy would differ between the three
roles, and choose the best one with a reason.

### التمرين 5
Run the book's brainstorm-then-commit pattern: ask (on paper, or with a
model) for ten headlines for a lead magnet, pick two, and expand only
those two — first by rewriting them in a fear-based frame, then by
rewriting them for a different audience. Record which single change
(frame or audience) moved the headlines more, and why.

### التمرين 6
Take one finished piece of short copy (a social post or an email) and
repurpose it twice using Rule 24: once as a post for a different
audience, once as an email newsletter intro for subscribers. Each
repurposing prompt may name only the new format, the new audience and
the new call to action — nothing else. Compare the two results.

### التمرين 7
Build a four-slot template (niche + framework + topics + examples)
for a niche you know, following Rule 27. Then test it the way Rule 28
requires: change only the niche and the topics to a completely
different field, keep the framework and the example shape, and judge
whether the template still produces usable prompts. If it does not,
name the slot that failed.

### التمرين 8
Write three prompts for the same offer and the same audience, one per
formula: PAS, AIDA and Before-After-Bridge. Each prompt must name the
formula and its steps in order. Then decide which of the three fits a
cold audience best and which fits a pain-aware audience best, with one
reason each.

### التمرين 9
Reverse engineer a piece of sales copy you admire (an ad, a sales page,
a launch email): feed it to a model (or analyse it by hand) and ask for
its outline, its formula and a prompt template with the niche slots
blanked out. Save the template and use it to draft one new asset for a
different niche. Note one place where the template needed a slot the
original copy did not reveal.

### التمرين 10
Audit a funnel prompt you wrote recently against the checklist in the
demo code (context present, specific role, brainstorm before draft,
one formula named, one call to action, no invented proof, no immediate
ask, personal story supplied by you). Score it, fix the lowest-scoring
item, and re-score. Record the before/after scores and the single fix
that moved the total most.

---

## قواعد مقترحة للمخرج (Director rules proposed)

The Living Pen Director (`pen_director.py`) writes image-generation
prompts and critiques them. These rules from this lesson map onto that
job — a funnel image (ad creative, landing-page hero, lead-magnet
cover) is not a pretty picture, it is one stage of a sales argument, so
its prompt must carry the argument:

1. **Rule:** "Every Director prompt for a marketing/funnel image must
   name the audience, the audience's pain or desire, and the benefit the
   image promises — a funnel image without a named audience and a named
   benefit is decoration, not persuasion."
   **Critique check:** the prompt contains an audience token (for
   course creators / busy parents / small-business owners / …), a pain
   or desire word, and a benefit word; fail naming the first missing
   element.

2. **Rule:** "A funnel image prompt must name the copywriting formula
   its visual argument follows (AIDA, PAS or Before-After-Bridge) and
   show exactly one focal action or contrast — one thing for the eye to
   do first."
   **Critique check:** the prompt contains a formula token (AIDA / PAS
   / before-after) and exactly one focal action; fail if the formula is
   missing or if two or more competing focal actions are named.

3. **Rule:** "Repurpose, don't re-shoot: one Director scene brief must
   generate its variants (hero image, social post, email header) by
   changing only the format and aspect ratio, keeping subject, audience
   and benefit identical."
   **Critique check:** a set of variant prompts derived from one brief
   shares the same subject, audience and benefit tokens and differs
   only in format/aspect-ratio tokens; fail a variant that changes the
   subject or the benefit.

4. **Rule:** "A funnel image prompt must never invent proof: no
   invented testimonial, number, badge or result in the image text or
   the scene — proof comes from the user's context, never from the
   prompt."
   **Critique check:** the prompt contains no invented-proof token
   (a specific percentage, a testimonial quote, a "No. 1" / "best"
   claim, a badge) unless the same token appears in the supplied
   context; fail and name the invented token.

5. **Rule:** "Direct funnel images in the book's chain order: context
   first (audience + offer), then role (the visual style), then the
   image prompt — never an immediate ask for a finished image with no
   brief."
   **Critique check:** the generation request carries a non-empty
   context block (audience + offer) before the image prompt is written;
   fail if the prompt was built from an immediate ask with no context.

---

## القدرة المدمجة (Integrated capability — proposal, NOT yet applied)

**Target file:** `engine/pen_director.py` (Living Pen engine, Director mode
— `direct()` / `critique()`).

**New rule to add to the Director registry (exact text):**

> "DIRECTOR-RULE-FUNNEL-IMAGE-BRIEF: Build every image-generation
> prompt for a marketing or funnel asset (ad creative, landing-page
> hero, lead-magnet cover, email header) from a funnel brief, not from
> a bare subject. The brief must name: (1) the audience, (2) the
> audience's pain or desire, (3) the benefit the image promises, (4)
> the copywriting formula the visual argument follows — AIDA, PAS or
> Before-After-Bridge — and (5) exactly one focal action or contrast
> for the eye to land on first. State the aspect ratio explicitly
> (9:16 vertical for a story/reel asset, 16:9 for a landing hero
> unless stated otherwise). Never invent proof in the image: no
> invented testimonial, percentage, badge or 'No. 1' claim unless it
> appears in the supplied context. One brief generates all its
> variants — hero, social post, email header — by changing only the
> format and aspect ratio, never the subject, audience or benefit."

**Critique check to add (exact behaviour):** in `critique()`, after the
existing checks, add a check named `funnel_image_brief` that applies
when the request is a marketing/funnel image and (a) fails if no
audience token is present, naming the missing audience; (b) fails if no
pain/desire word and no benefit word are present; (c) fails if no
formula token (AIDA, PAS, before-after) is present; (d) fails if two or
more competing focal actions are named in the same prompt; (e) fails if
an invented-proof token (a percentage, a testimonial quote, a "No. 1" /
"best" claim, a badge) appears without the same token in the supplied
context; and (f) fails if no aspect-ratio token is present. The check
returns a violation message naming the first missing element or the
offending phrase so `direct()` can revise the prompt.

**Tests that prove it (to be added in the engine test suite):**

- `test_director_funnel_brief_complete()` — calls `direct()` on a
  funnel request ("a landing-page hero image for a funnel-building
  course for course creators who are leaving money on the table") and
  asserts the returned prompt (1) names an audience, (2) names a pain
  or desire and a benefit, (3) names a formula token (AIDA, PAS or
  before-after), (4) names exactly one focal action, and (5) contains
  an aspect-ratio token.
- `test_critique_rejects_funnel_prompt_without_audience()` — calls
  `critique()` on a funnel image prompt with no audience token and
  asserts it reports a `funnel_image_brief` violation naming the
  missing audience.
- `test_critique_rejects_funnel_prompt_without_formula()` — calls
  `critique()` on a funnel image prompt that names audience, pain and
  benefit but no formula token and asserts it reports a
  `funnel_image_brief` violation naming the missing formula.
- `test_critique_rejects_invented_proof_in_funnel_image()` — calls
  `critique()` on a funnel image prompt containing an invented proof
  token such as "97% success" or "No. 1 funnel course" with no such
  token in the supplied context, and asserts it reports a
  `funnel_image_brief` violation naming the invented token.
- `test_funnel_variants_share_brief()` — builds a hero variant and a
  social-post variant from one brief with the helper in the lesson demo
  and asserts both share the same subject, audience and benefit tokens
  and differ only in format/aspect-ratio tokens.

**Why this is the right integration:** the book's whole system is a
brief-first method — context, role, brainstorm, then the prompt — and
its copywriting formulas are argument structures, not slogans. A
Director that writes funnel images from a bare subject ("a happy
businessman") produces decoration; a Director that enforces a funnel
brief (audience + pain + benefit + formula + one focal action, no
invented proof) turns every marketing image into one stage of a sales
argument. Encoding that as one registry rule plus one critique check
turns the lesson into a capability the Pen applies on every funnel
image, instead of leaving it as text in a lesson file.

---

## Honesty Note

- **What was read:** the complete text of *101 Best Funnel Prompts To
  Help You Become Millionaire* (FREEDOM FUNNELS™) as served on Scribd
  document 854150851 — all 1,452 lines of the fetched text, lines
  0–1452, read in 3 sequential `browser.open` passes over the same
  document page (0–621, 621–1173, 1173–1452). Coverage: cover and
  subtitle ("Copy My 8-Step Framework for Generating High-Converting
  Sales Copy using AI"), ebook outline (10 sections), introduction
  (author's 500+ funnels background), terminology (prompt, prompting,
  prompt engineering, reverse prompt engineering, machine learning,
  language model), factual vs. generative intelligence, the 8-step
  implementation framework, the "ask first" frameworks section, the
  context-feeding section with its 16-item context list, the role
  categories and role lists, the 70 example prompts across the 7 role
  categories (10 per category), the prompt-engineering section with the
  bad-vs-good prompts and the 10-step worked chain (context →
  brainstorm → role + prompts → expand → finalise → social post →
  style rewrite → email newsletter → personal touch → reverse
  engineering), the prompt-template section (niche / framework / topics
  / examples with the entrepreneurship, mental-health, restaurant and
  sleep-coach examples), and the copywriting-formulas section (15
  formulas: PAS, EPIC, Before-After-Bridge, AIDA, story-selling, USP,
  social proof, scarcity, pain-pleasure, customer journey, FAB,
  solution-focus, value proposition, future pacing, transformational)
  through "End of Ebook" and the document's Additional Details block.
- **What was NOT read:** nothing of substance. The Scribd rendering is
  text-only: the book's cover graphics, section dividers and any
  diagrams were not viewed as images, and no rule in this lesson
  depends on them. The book states no author name, no publication date
  and no print page count in the rendered text, so none of those is
  asserted. The title's "101" is the book's own claim: the rendered
  text contains 70 numbered-style example prompts across the 7 role
  categories plus the template examples — the lesson does not assert
  that 101 distinct prompts were counted, and no rule depends on the
  exact count.
- **Nature of the source:** this book is a collection of sales-funnel
  prompt examples plus a framework, not a teaching textbook. This
  lesson therefore extracts the general rules of funnel-prompt writing
  from the patterns repeated across the collection (the framework, the
  context list, the role system, the worked chain, the template slots,
  the formulas) and does NOT reproduce the book's example prompts or
  passages. Short functional terms from the book (prompt, prompting,
  prompt engineering, reverse prompt engineering, factual/generative
  intelligence, the formula names PAS/AIDA/FAB, the eight framework
  step names) are reused as the lesson's subject matter, not copied
  passages.
- **No 429 / no block:** the document fetched cleanly on every pass; no
  rate-limit error occurred at any point.
- **Originality:** all rules, exercises and code in this lesson are
  written in my own words. No paragraph of the book is reproduced.
- **Counts:** 36 numbered rules, 10 exercises, demo executed with exit
  0, 2 figures generated by the demo code.
