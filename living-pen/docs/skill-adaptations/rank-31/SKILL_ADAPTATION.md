# SKILL_ADAPTATION.md — diagrams-mermaid-architecture (rank 31)

Source: `skills/diagrams-mermaid-architecture/SKILL.md`, repo `kosif199022-jpg/100-superskills`, branch `main`
(superskill 15, «المخططات والرسوم الهندسية», v1.2.0). Fetched 2026-12-02, verbatim in `SOURCE_SKILL.md`. No 429 encountered (2 GitHub calls used).

## Verdict: real contribution — a structured-diagram mode for Living Pen

This skill is not just about static charts. Its core is a discipline for making
complex ideas legible, and that discipline maps directly onto Living Pen as a
live drawing/animation engine.

## What adapts

1. **Mermaid as a plan, not a picture.** Treat a `.mmd` file as the script for a
   Living Pen scene: choose the type from the question (flowchart / sequence /
   ER / decision tree), then convert nodes and edges into a deterministic stroke
   plan and motion plan — draw nodes first, then arrows in reading order, so the
   diagram is *built* in front of the viewer instead of appearing whole.
2. **The clarity rules become animation rules.**
   - One direction only (TB or LR) → one camera/reading direction for the whole
     animated diagram; never reverse mid-scene.
   - Verb labels on every arrow → each arrow is drawn with its verb spoken or
     captioned; an unlabeled arrow is an unfinished stroke.
   - Max 12 nodes per diagram, split anything larger → a hard pacing rule: a
     diagram that needs more than 12 nodes becomes a sequence of scenes, not a
     denser frame.
   - Role colours (source / processing / storage / external), measured contrast
     → the Living Pen palette for diagram mode, with roles kept consistent
     across scenes.
   - Quality gates (every arrow labelled, no unnecessary crossings, readable in
     black-and-white) → pre-animation checks before any motion plan runs.
3. **Diagram types Living Pen gains:** flowcharts for workflows and story logic,
   sequence diagrams for how characters/systems interact over time, ER diagrams
   for data relationships, decision trees for choices, and mindmaps for
   brainstorming and story planning — all drawn live with the pen.
4. **Export path:** keep `diagram.mmd` as the portable source and export via
   `mmdc` where available, or draw SVG directly for diagrams Mermaid cannot
   express — the same two outputs the skill already promises (`diagram.mmd`,
   `diagram.svg/png`), now with the animated pen version alongside.

## What does NOT transfer / cautions

- Mermaid is declarative and static; Living Pen is live and hand-drawn. Do not
  import a Mermaid render as a flat image and call it a Living Pen diagram —
  translate the layout into strokes, or the "living" quality is lost.
- Arabic labels need care: Mermaid nodes with Arabic text require correct
  shaping and RTL handling, and Arabic-first output (the skill's own rule:
  Arabic in → Arabic out) must survive the Mermaid → stroke-plan conversion.
  Verify Arabic rendering before shipping any diagram mode.
- The skill's Atlas table is provenance only; none of its referenced code is
  to be executed unread (per the skill itself).

## Suggested Living Pen capability

`draw_diagram(type, mmd_or_spec)`: parse/validate the spec (≤12 nodes, every
edge labelled, one direction), lay it out, produce a stroke + motion plan that
draws it node-by-node and arrow-by-arrow with Arabic verb labels, and export
`.mmd` + `.svg`/`.png` (plus the animation). Reuse the skill's quality gates
as the acceptance test for every diagram scene.
