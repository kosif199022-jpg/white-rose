# Six Thinking Hats — Method Explained (study-notes version)

**Source:** Edward de Bono, *Six Thinking Hats*, as summarised in the Scribd study-notes
compilation "Six Thinking Hats" (document 531745020).
**Read:** 2026-12-02, via the Scribd document page (text layer, lines 0–55).
**Code:** [`six_hats.py`](six_hats.py) — runnable facilitator/checklist, verified (see below).

## HONESTY NOTES — read this first

- This lesson is built from a **study-notes compilation, not de Bono's book itself**.
  Only **~55 lines** of the document are about Six Hats (lines 0–55 of ~3,354).
- The rest of the document is **unrelated summaries** — Sam Horn ("How to Avoid an
  Argument"), Gandhi's assassination, Indira Gandhi, Mark McCormack, Chinua Achebe,
  and more. **None of that was used here.**
- The notes give the six hats in one line each, with no worked examples, no hat
  sequences, and no detail beyond the one-line definitions. Everything beyond those
  lines — the meeting sequence, the timings, the facilitation tips — is standard
  practice for the method, written here in our own words, and is labelled as such
  in the rules below.
- The full method is better covered by the Harris and de Bono lessons (other workers).
  This is a **small, honest lesson**, not a padded one.

## KNOWLEDGE

- **The problem it solves:** argument — the thinking style inherited from Socrates,
  Plato and Aristotle. Each side defends its case and tries to prove the other wrong.
  It is excellent but unsophisticated: it mixes facts, feelings, criticism and ideas
  into one fight, and ego and aggression take over.
- **The alternative:** the six hats. Instead of arguing, everyone in the discussion
  "wears" the same hat at the same time and looks in the same direction. Thinking
  becomes parallel, not adversarial.
- **The core idea:** a hat is a *mode of thinking*, not a person or a role. You can
  switch hats in seconds, and asking for a hat ("let's do Black Hat for five minutes")
  lets anyone raise a criticism or a feeling without it becoming a personal attack.
- **The payoff (per the notes):** the group explores a subject thoroughly, switches
  thinking quickly, and the conversation improves — the notes call this developing
  "a beautiful mind".

### The six hats (from the notes, in our own words)

| Hat | Mode | One-line job |
|-----|------|--------------|
| White | Information | What do we know? What is missing? Facts only, verified later. |
| Red | Feelings | What is our gut feeling? Expressed freely, no justification needed. |
| Black | Caution | What could go wrong? Critical judgement — risks, dangers, mistakes. |
| Yellow | Value | What are the benefits and values? Why could this work? |
| Green | Creativity | What new ideas and alternatives exist? |
| Blue | Control | The organiser — sets the plan, keeps the sequence, summarises. |

## RULES

1. **Think in parallel, not in opposition.** Everyone wears the same hat at the same
   time. If one person is in Black Hat (criticising) while another is in Yellow Hat
   (praising), you are arguing again — stop and re-align.
2. **White Hat: facts only, no opinions.** State what is known, what is missing, and
   how the missing facts could be found. Facts "can be verified later" — do not
   argue about them now.
3. **Red Hat: feelings need no justification.** Anyone may state a gut feeling plainly
   ("I am uneasy about this") and nobody may demand reasons for it. The feeling
   itself is the data.
4. **Black Hat is the most powerful hat — and the most misused.** Use it to *avoid
   dangers and mistakes*, not to kill ideas. A Black Hat point must name a specific
   risk, not just dislike. *(Standard practice; the notes call it "very powerful".)*
5. **Yellow Hat must be deliberate.** Optimism does not come naturally in a group
   trained to criticise. Schedule Yellow Hat time explicitly, or benefits will never
   get a fair hearing. *(Standard practice.)*
6. **Green Hat forbids judgement.** Under Green, no criticism and no praise — only
   new ideas, alternatives and possibilities. Judgement returns later, under
   Black and Yellow. *(Standard practice.)*
7. **Blue Hat opens and closes.** Blue sets the agenda and the hat sequence at the
   start, watches the clock, and summarises the outcome at the end. Without Blue,
   the hats drift. *(Standard practice.)*
8. **Name the hat out loud.** Saying "Black Hat, please" or "let's switch to Green"
   is the whole mechanism: it gives everyone permission to think that way, and
   permission to stop thinking that way. *(Standard practice.)*
9. **Time-box every hat.** A few minutes per hat is enough — the notes promise a
   "quick method to switch thinking". If a hat runs long, Blue moves the group on.
   *(Standard practice; timings in the code are a starting suggestion.)*
10. **End with Blue: decision, owner, next step.** A hats session that ends in
    discussion and no decision has wasted its clarity. Record what was decided,
    who owns it, and by when. *(Standard practice.)*

## CODE

[`six_hats.py`](six_hats.py) — a runnable facilitator: the six hats with their
questions and prompts, a default meeting sequence (Blue → White → Green →
Yellow → Black → Red → Blue, ~35 minutes), note-taking per hat, a checklist,
and a timed agenda.

Verified 2026-12-02:

```
$ python3 six_hats.py --demo
TOPIC: Should we launch the new drawing course in June?
SEQUENCE: Blue -> White -> Green -> Yellow -> Black -> Red -> Blue
TIME: ~35 minutes
... (notes under each hat, then a checklist with all six hats ticked)
$ python3 -c "…checks…"
ALL CHECKS PASSED
```

Checks passed: six hats defined; default sequence opens and closes with Blue;
total time 35 minutes; unknown hat rejected; empty note rejected; checklist
marks a hat done once it has notes; summary flags hats with no notes yet.

## EXERCISES

1. Run `python3 six_hats.py --demo` and read the output. Which hat produced the
   note that changed the decision, and why?
2. Pick a real decision you face this week. Run the facilitator agenda
   (`python3 six_hats.py "your topic"`) and write one note under White Hat only.
   What facts are you still missing?
3. Take the same decision and write one Red Hat sentence — a gut feeling with no
   justification allowed. Does it agree with the facts?
4. List three Black Hat risks for your decision. Rewrite each one so it names a
   specific, checkable danger instead of a vague worry.
5. Force a Yellow Hat round: list three genuine benefits of the option you like
   least. Did anything surprise you?
6. Green Hat sprint: in five minutes, write five alternatives to your current plan
   — including one you consider silly. Keep the silly one; what is it good for?
7. Change the sequence in code (`Meeting(topic, sequence=[...])`) to put Black
   before Green. Run a short session on paper. What changes when criticism comes
   before creativity?
8. Facilitate a real 20-minute hats meeting with one other person (any topic).
   You play Blue Hat: set the sequence, keep time, summarise. What was hardest?
9. Find a recent argument you had (or watched). Replay it as hats: which hat was
   each person actually wearing at each moment? Where did the hats clash?
10. Write your own one-line definition of each hat, without looking at the table
    above. Compare with the table: where did you add something, and where did you
    lose something?
