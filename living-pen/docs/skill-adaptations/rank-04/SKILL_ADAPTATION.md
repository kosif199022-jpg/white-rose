# Skill Adaptation — ad-creative-30s (rank 04)

- **Skill:** `ad-creative-30s` — 30-Second Ad Creative / الإعلان الإبداعي 30 ثانية (superskill 23, v1.2.0)
- **Source:** `SOURCE_SKILL.md` (verbatim fetch from `kosif199022-jpg/100-superskills`, `skills/ad-creative-30s/SKILL.md`, branch `main`)
- **Verdict:** Contributes directly — it gives Living Pen a ready-made 30-second commercial format to execute as a drawn animation.

## What the skill contributes

- **One provable promise:** a single benefit per ad. Living Pen should take this as the storyboard's thesis before drawing anything.
- **3 alternative hooks for the first 2 seconds** (question, visual shock, result). This is the most drawable idea in the skill: the hook is a visual moment, not just copy — e.g. a hand-drawn product appearing, a problem sketched in a few strokes, a result revealed.
- **Fixed timing structure:** 0–3s hook, 3–10s problem, 10–22s solution + proof, 22–30s call to action. This maps cleanly onto Living Pen motion plans / storyboard segments with per-segment durations.
- **Voiceover script ≤ 70 words, dialect or MSA, with a clear rhythm.** Living Pen is Arabic-first, so the script stays Arabic in / Arabic out; on-screen text must match or abbreviate the spoken words (a quality gate in the skill).
- **Shot list + generation prompts, or an animation version.** Living Pen *is* the animation version: each shot becomes a drawing scene — deterministic strokes, painting passes, and motion — instead of a generated-video prompt.
- **Quality gates:** no claim without proof, one call to action only. These become storyboard validation checks before rendering.

## How it adapts to Living Pen

1. **Input:** product/service, audience, one provable benefit, proof, single CTA, voiceover register (عامية / فصحى).
2. **Plan:** produce `hooks.md` (3 hooks), `ad-script.md` (≤70-word voiceover), `shotlist.md` (4 timed segments above), each shot specified as Living Pen drawing actions — what is drawn, in what stroke order, and what on-screen Arabic text appears.
3. **Draw:** execute the shot list as a live 30-second 9:16 drawing/animation: hook in the first 2 seconds, problem sketched 3–10s, solution + proof drawn 10–22s, CTA drawn/written 22–30s, with elegant Arabic typography as the on-screen text layer.
4. **Check:** verify timing adds to 30s, on-screen text matches the voiceover, exactly one CTA, and every claim in the script has its proof visible in the proof segment.

## What it does NOT contribute / limits

- Living Pen does not record voiceover, buy media, launch campaigns, or verify product claims — the launch-ad-campaign / paid-advertising parts of its Atlas sources are out of scope. The user supplies the product facts and proof; Living Pen only stages them.
- The skill's "generation prompts" path is superseded by Living Pen's own drawing/animation execution; prompts are useful only as fallback shot descriptions.
- No new drawing capability is needed — this skill is a *format and timing template* that organises existing Living Pen drawing, animation, and Arabic-typography capabilities into a commercial spot.
