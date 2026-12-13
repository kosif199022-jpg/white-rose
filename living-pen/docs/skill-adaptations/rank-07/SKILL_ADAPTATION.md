# SKILL_ADAPTATION.md — rank 07: arabic-copywriting

Source: `SOURCE_SKILL.md` (verbatim fetch from `kosif199022-jpg/100-superskills`, `skills/arabic-copywriting/SKILL.md`, branch `main`, superskill 76, version 1.2.0). Fetch succeeded on retry — 1 GitHub call, no 429. This overwrites the earlier BLOCKED note.

## What the skill is

Arabic marketing copywriting: headlines, pages, messages, ads and posts in Modern Standard Arabic or dialect (Egyptian, Gulf, Levantine, Maghrebi), using proven formulas — PAS (problem), AIDA (journey), 4U (headlines) — plus brand voice and correct Arabic typography. Production line: one audience, one promise, one biggest objection → formula by goal → dialect/register by platform → 10 headlines, pick 3, short sentences, verbs, one call to action → typography check. Quality gates: no claim without proof, no literal translation from English, one clear call to action. Outputs: `copy.md`, `headlines.md`.

## How it adapts to Living Pen (live Arabic-first drawing/animation engine)

It contributes — as a **supporting text layer**, not a drawing/animation skill. Living Pen draws and animates; this skill decides **what Arabic words get drawn, and how they read on screen**:

1. **On-canvas titles and captions.** Reels, lyric videos and animated scenes need short on-screen text (titles, intro cards, end cards, captions). Use the skill's pipeline to generate that text: one audience, one promise, one objection; then 10 headline variants and pick 3 — those become title-card variants to render and compare for legibility at video size.
2. **Structure for animated sequences.** PAS fits a short problem→solution animated scene; AIDA fits a longer reel arc (attention → interest → desire → action); 4U fits the single headline drawn largest on the opening frame. Map each formula beat to a scene/frame, one beat per frame, so the copy drives the storyboard rather than being pasted over it.
3. **Dialect and register choice.** The skill's dialect rule (Fusha vs. Egyptian/Gulf/Levantine/Maghrebi by platform) applies directly to lyric-video and reel text: the drawn words must match the song's/audience's dialect, and the brand-voice glossary becomes Living Pen's text-style dictionary (terms the engine always renders the same way).
4. **Arabic typography — the highest-value transfer.** The skill's typography rules (Arabic punctuation, no space before the comma, consistent numerals) matter more in a drawing engine than in plain text: a misplaced comma or mixed numerals drawn as strokes is visible, expensive to fix, and breaks the "beautiful Arabic writing is the top priority" rule. Apply these rules as a pre-render gate on every text element before strokes are generated.
5. **Quality gates as render gates.** No claim without proof (no on-screen claim the scene doesn't show), no literal translation from English (lyrics/captions re-written, not transliterated), one clear call to action per end card. Add the Living Pen check: short sentences and verbs only — long clauses do not fit animated timing or 9:16 title space.
6. **Marketing Living Pen itself.** The same pipeline writes the engine's own README, release notes, reel captions and demo titles in Arabic-first voice.

## What it does NOT contribute

- No stroke, calligraphy, painting, motion-plan or timing knowledge; it cannot choose a pen, a ductus, a frame rate or an easing.
- No layout, kerning, letter-spacing or stroke-clarity rules for drawn Arabic — typography here is punctuation/spelling level only. Legibility at render size must still be judged visually.
- Copy must never override drawing quality: if a headline is too long to draw elegantly in the frame, shorten the copy — do not shrink the lettering into illegibility.

## Verdict

**Useful supporting skill — adopt for the text layer.** Keep it out of the drawing/animation core; wire it in as: headline-variant generation → typography/quality gate → text handed to the renderer. Priority: medium.
