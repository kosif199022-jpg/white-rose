# Skill Adaptation — rank 12: `book-to-skill-knowledge`

- **Source:** `skills/book-to-skill-knowledge/SKILL.md` in `kosif199022-jpg/100-superskills` (main), superskill 95, «من الكتاب إلى مهارة», v1.2.0 — fetched verbatim to `SOURCE_SKILL.md` (3,418 chars). No 429 on retry.
- **Verdict: useful — as a knowledge-compilation pipeline for Living Pen, not as a drawing/animation capability in itself.**

## What the skill actually does

Turns a book or document into a load-on-demand skill: a small core (`SKILL.md`, < 4,000 tokens) holding named frameworks, principles and a chapter/topic index; one file per chapter (800–3,000 tokens); plus a glossary, patterns-with-tradeoffs, and a decision sheet. Pipeline: (1) check source, format and licence — never copy long protected text; (2) structural reading — named frameworks, principles, techniques, anti-patterns; (3) write the core; (4) write chapter files, glossary, patterns, decision sheet; (5) test with an applied question answerable from the core + one file only. Quality gates: no quotation longer than 15 words; core under 4,000 tokens; every framework points to its chapter.

## How it adapts to Living Pen (live Arabic-first drawing/animation engine)

1. **Turning art books into engine knowledge.** Living Pen's "book schools" need exactly this: take a treatise on Arabic calligraphy, drawing, composition, colour or animation and distil it — without copying protected text — into a usable skill: named frameworks (e.g. stroke order, proportion, composition, motion timing), principles, techniques and anti-patterns, each pointing to its chapter file. The core stays small and always loaded; chapter files load on demand during a drawing task.
2. **Direct fit with the user's books collection.** The user uploads books to Google Drive for Muse to learn their way of thinking ("Books for Muse"). This skill is the disciplined method for doing that for Living Pen: compile each book into core + chapters + glossary + decision sheet, instead of producing loose summaries that the engine cannot load or test.
3. **Glossary and decision sheet, in Arabic.** A glossary of Arabic art/calligraphy terms and a decision sheet (which school / script / style / motion approach for which brief, with tradeoffs) map directly onto Living Pen's Arabic-first briefs — e.g. choosing a script style, a composition pattern, or a motion plan — and the skill's rule "Arabic in means Arabic out" already matches Living Pen.
4. **Testable knowledge.** Its test — an applied question answered from the core + one file only — gives Living Pen a check that a compiled book-school actually works before it is used in a live drawing/animation, e.g. "draw this letterform following framework X" should be answerable from the core + the relevant chapter file alone.

## What it does NOT contribute

- No strokes, painting passes, motion plans, rendering or animation code; no new drawing technique of its own.
- Its Atlas sources (deep-learning-book, Obsidian second-brain, etc.) are generic knowledge-organisation material, not art-specific; the art content must come from the actual books Living Pen compiles.

## Recommendation for the build

Adopt as a **supporting pipeline skill**: use its 5-step pipeline and quality gates whenever Living Pen ingests a book or document (especially from the user's Drive books folder) to create or extend a book school. Do not treat it as a drawing skill; pair it with the drawing/animation skills that consume the compiled knowledge.
