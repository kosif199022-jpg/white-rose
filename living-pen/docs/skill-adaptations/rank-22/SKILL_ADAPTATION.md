# SKILL_ADAPTATION — rank 22: comics-picture-books

Source: `skills/comics-picture-books/SKILL.md` in `kosif199022-jpg/100-superskills` (main), copied verbatim to `SOURCE_SKILL.md` in this directory. Superskill 22, v1.2.0, Arabic title «القصص المصوّرة وكتب الأطفال».

## Verdict: directly useful — a storyboarding and panel discipline for Living Pen

This skill is not about drawing technique; it is about turning a story into
sequenced, identity-locked panels. That maps almost one-to-one onto Living
Pen's job as a live Arabic-first drawing/animation engine.

## What adapts

1. **Story arc as a motion plan.** Problem → three attempts → solution →
   implicit lesson (12–32 pages for children) becomes Living Pen's
   storyboard spine: each attempt is one animated scene/beat, with the
   lesson carried by the final image, not by a lecture.
2. **Page/panel breakdown as shot list.** A page-turn cliffhanger at the
   end of every right-hand page becomes a beat/cliffhanger at the end of
   every animated scene — the pause before the next panel is where Living
   Pen holds, zooms, or lets a character react.
3. **Character sheets with locks.** "Same clothes in every panel" is
   exactly Living Pen's identity lock: the two fixed characters (girl with
   long brown braid, burgundy/red coat, red boots; boy with curly brown
   hair, black glasses, maroon scarf, grey coat) must stay visually
   identical across panels/scenes. The skill's `character-sheets.md`
   becomes Living Pen's per-character lock sheet, checked before any
   panel is drawn.
4. **One prompt/plan per panel, in seven layers.** Living Pen should
   keep this: one deterministic drawing + motion plan per panel, rather
   than one loose prompt for a whole story. Panel prompts become
   panel motion plans (stroke order, camera, timing, expression).
5. **Dialogue bubbles added by code, not by generation.** This is a
   core Living Pen principle already: Arabic text/typography is rendered
   by code (clean, correct, RTL), never baked into generated imagery.
   The skill confirms it — bubbles, captions and on-screen words are a
   typography layer on top of the drawing, in simplified Fusha or a
   clear dialect per audience.
6. **Quality gates to adopt.** No more than 25 words per children's
   page; identity constant across all panels; Arabic in → Arabic out.
   For Living Pen, add the timing twin: no more than one idea per
   animated beat, so a child can follow the drawing as it happens.
7. **Outputs to keep.** `script.md`, `character-sheets.md`,
   `panels-prompts.md`, `book.html` — Living Pen can produce the same
   four, with `book.html` (print CSS, safe margins) as the static
   export and the animated version as the live performance of the
   same panels.

## What does NOT transfer as-is

- The skill's HTML layout is for **print** (static pages, safe margins).
  Living Pen must translate panel layout into **time**: panel order,
  reading direction (RTL for Arabic comics — right-to-left page and
  panel flow, which the skill implies but does not spell out), pacing,
  and transitions, not just a printable grid.
- The skill assumes generated panel images; Living Pen draws with
  deterministic strokes, so "prompt per panel" must be rewritten as a
  stroke/motion specification, not an image-generation prompt.
- Manga/comic conventions (speed lines, panel shapes, SFX) are only
  hinted at; Living Pen should treat them as optional visual vocabulary,
  not as defaults for a children's picture book.

## Recommendation

Adopt as a **storyboard/panel module**: use its arc, page-break,
character-lock and code-rendered-text rules whenever Living Pen tells a
story in panels or scenes; do not adopt its print-HTML as the animation
format — derive the timed storyboard from it instead.
