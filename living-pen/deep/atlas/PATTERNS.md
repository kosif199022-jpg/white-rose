# kosif-atlas — Reusable Patterns Distilled from the Sample (PATTERNS.md)

- **Repo:** `kosif199022-jpg/kosif-atlas`
- **Date:** 2026-12-02
- **Basis:** the 26-skill sample in `SAMPLE_DEEP_READS.md` (9 montage, 8 thinking, 9 programming),
  plus the atlas's own structure (`README.md`, `index-copyleft.json`, `tools/export_atlas_graph.py`,
  `SOURCE.md` spot-check). All patterns below are distilled **in my own words** from that sample;
  no skill text is reproduced verbatim beyond short identifying phrases. Skill codes (M1, T3, P1…)
  refer to `SAMPLE_DEEP_READS.md`.

## 1. Skill-file structure (what a good SKILL.md looks like)

1. **Frontmatter as a contract.** `name`, one-sentence `description` (the trigger: *when* to use
   it), and often `allowed-tools`, `user-invocable`, `license`, `version`, `author`, dates
   (`created/modified/reviewed`). The description is written to be matched against the user's
   words — several skills list literal trigger phrases. *Take:* living-pen's own skill docs should
   carry the same frontmatter (name + trigger description + licence + dates); a skill without a
   trigger description is undiscoverable.
2. **Trigger / do-not-trigger tables.** The best files state both when to use them *and* what to
   use instead (M9's use-this/ use-that table; P1's skip conditions; P4's do-not-use list; T8's
   trigger/do-not-trigger). *Take:* every living-pen skill should name its boundary, not just its
   purpose.
3. **Router + siblings, not mega-files.** M6 (Remotion), P6 (Go), T5/T6 (references/…) keep the
   SKILL.md thin and point at sibling/reference files loaded on demand. *Take:* progressive
   disclosure — the SKILL.md is the index; depth lives one hop away. (This is also the boris
   tip "progressive disclosure over front-loading", T7.)
4. **Scoring diagnostics.** T5 and T6 score the work against a short diagnostic (8 rows / 5 rows),
   state the score, name the failing rows, and give the fix for each. *Take:* a scored checklist
   beats a prose review — living-pen can score its own video/render plans the same way.
5. **Reference files as the real content.** Many skills are mostly pointers (`references/*.md`,
   sibling skills, example files). A SKILL.md-only read therefore *understates* a skill.
   *Take:* when living-pen adopts a skill, fetch the references too — the SKILL.md is the map,
   not the territory (T7's unknowns frame, §96).

## 2. Prompting / thinking patterns (the thinking sample's core)

6. **Assumptions are the unit of analysis.** Map every load-bearing assumption; triage by blast
   radius (foundational / enabling / preference — T1); ask "what would make this false?" for each;
   test the riskiest first (T6); never let a challenge be waved off without engagement (T1).
7. **Judge options by disconfirmation, not support.** Generate 3–5 competing approaches and keep
   the one that best *survives disconfirmation* (T1, Analysis of Competing Hypotheses); list what
   is *inconsistent* with each option, not just what supports it (T2's assumption testing).
8. **Pre-mortem as a design step.** Assume the plan failed in 6 months; work backwards; generate
   ≥3 failure narratives; update the plan (T1). Cheap, and it finds failure modes no checklist does.
9. **Five-line decision review.** First principle / non-negotiables / assumptions to drop / smallest
   sufficient path / escalation signal (P4). Two minutes, before any directional choice. If it
   doesn't change the decision surface, return to work immediately — the review earns its keep or
   gets out of the way.
10. **Diverge before you converge — with a provoke step.** Frame → diverge → provoke → converge →
    capture (T2). The provoke questions ("strongest argument against this?", "who would hate this
    and why?", "what if the opposite were true?") are the difference between brainstorming and
    listing. Capture what was *set aside*, not just what was chosen.
11. **Invisible method.** T1's phases are never named to the user; the method is behaviour, not
    labels. *Take:* living-pen's rigour should be felt in the questions asked, not announced.
12. **Mental-model catalogue with a lookup device.** T4 lists ~70 models uniformly as
    model → mechanism → application, plus a challenge→model table. The pattern (uniform entries +
    lookup table) matters more than any single model. *Take:* if living-pen keeps a model
    catalogue, give it the same uniform shape and a lookup table — otherwise it is unnavigable.
13. **Clarify before fixing.** Expectation vs reality, investigated with evidence, taxonomy of
    confusion (memory gap / project mixing / outdated model / real issue…); "about half of
    confusion cases are real bugs" — investigate before concluding either way (T3). *Take:* this
    is a behaviour pattern for Muse itself in long builds.

## 3. Video / montage patterns (the montage sample's core)

14. **Deterministic time is the foundation.** Frame number (M6 Remotion: `useCurrentFrame()` +
    `interpolate()`) or a single authored time axis `T` (M4 Emulo: `OM_SCENES` + `CUES`). No CSS
    animations, no `setTimeout`/`requestAnimationFrame` painting visible state, no wall clock.
    Everything renders from time, so any frame is reproducible. *Take:* living-pen's renderer
    already aims at determinism — these two skills agree on *how* (one time axis, pure function
    of time).
15. **Gates before rendering.** Stills at first frame / each action / transition midpoints / final
    frame before full export (M3); build the first 5–8 seconds, render, look at a contact sheet,
    only then continue (M4); watch the render muted (M3); per-composition self-review (M5);
    lint + validate before delivery (M5). *Take:* living-pen's video jobs should have the same
    staged gates — cheap checks early, expensive renders late.
16. **Durations come from the real signal, not guessing.** From narration timestamps (M5); from
    the song's bar grid (M7: BPM chosen so one bar = a whole number of 60fps frames); reading
    time computed from the real text (M1). *Take:* lyric-video timing comes from the audio/lyrics.
17. **Kit before prompt; real assets or nothing.** Isolated parts, never a screenshot of a whole
    screen; the mark split into layers that stack back pixel-perfect; every defect logged; name
    what's missing, never invent a substitute (M4); the real app is the authority, never invent
    controls/results (M3). *Take:* living-pen's "never invent assets" rule, stated as a method.
18. **One object carries the film.** Every scene inherits one visible object/shape/motion vector
    from the previous scene (M4's transformation chain); incoming beat visible while outgoing is
    still 25–50% visible; zero cuts as the default. *Take:* continuity-by-anchor-object is a
    stronger rule than "use transitions".
19. **Motion floor, measured.** Motion energy / near-still % / luminance measured off the export,
    never estimated (M4); cut count via `ffmpeg` scene detection; loudness −14 LUFS (M7).
    *Take:* quality claims need numbers from the artefact, not impressions.
20. **Style gate before build (Arabic typography).** Propose 3–5 styles with reasons/trade-offs,
    ask, stop, never choose automatically (M1); keep letter connections/dots/diacritics intact,
    animate word/line as a unit (M1). *Take:* the lyric-video flow — style choice is a user
    decision, and Arabic-script integrity is a checklist, not a hope.
21. **Music as the timeline.** Cut on the bar grid; edit hits listed in the cue; shots tile the
    grid exactly (M7). *Take:* for lyric videos, the song's bar grid is the edit grid; lyrics are
    the captions.
22. **Lossless-first media handling.** Snap cuts to I-frame boundaries; `-avoid_negative_ts
    make_zero`; `-map 0` to keep secondary tracks; test one file before batch; preserve originals
    with `-path` (M8, M9). *Take:* a short ffmpeg/ImageMagick checklist for living-pen's media
    prep steps.

## 4. Programming patterns (the programming sample's core)

23. **Ground before generating.** Codebase map tagged `[KNOWN]` / `[INFERRED]` / `[UNKNOWN]`;
    never write code depending on an UNKNOWN (P3); retrieve a scaffold before generating (P9);
    read the project instructions before assuming conventions (P1). *Take:* grounding is a
    *phase*, not a vibe.
24. **The Ponytail ladder (delete before you write).** Before any story: does it need to exist
    (YAGNI) → stdlib → native platform → installed dependency → one-liner → minimum that works
    (P3). Never on the chopping block: validation at trust boundaries, error handling for data
    loss, security, accessibility, data integrity. *Take:* the most transferable single idea in
    the programming sample.
25. **Loop first, hypothesise second.** Build a fast, deterministic pass/fail signal before
    theorising (P1); 10 loop-construction strategies in preference order; a 2-second deterministic
    loop beats a 30-second flaky one; iterate on the loop itself. *Take:* debugging discipline
    for the pen engine.
26. **Diagnose at the failure point.** A zero/default identifier in an error is usually an
    uninitialised sentinel, not a real entity — verify it came from a real success (P2); for
    exhaustion symptoms, read the actual resource at the failing call site (P2). Evidence at the
    failure point > inherited framing > plausible mechanism. *Take:* two rules of thumb worth
    posting above the workbench.
27. **Falsifiable ranked hypotheses.** 3–5 hypotheses, each stating its prediction, ranked on real
    repo state, shown to the user before testing (P1). Single-hypothesis debugging anchors and
    wastes the next hour.
28. **No correct seam = architectural finding.** Write the regression test *before* the fix, at a
    seam where it exercises the real bug pattern; if no correct seam exists, that absence is the
    finding — file it, don't force a test in the wrong place (P1, P7). Tests live at public
    seams, never internals; expected values come from an independent source of truth (P7).
29. **Vertical slices, not horizontal.** One test → one implementation → repeat; each test a tracer
    bullet (P7). Refactoring belongs to review, not the red→green loop.
30. **Independent verification.** The outcome verdict should come from an agent that did *not*
    produce the fix (P1); adversarial verification as a workflow pattern (T7, §83).
31. **Keep learnings trustworthy.** Classify every doc Keep/Update/Consolidate/Replace/Delete;
    contradiction outranks staleness; accuracy and *worth* are separate judgements; check
    discoverability every time (P8). *Take:* a discipline for living-pen's own docs store.
32. **Runs, not piles.** Isolated run directories + registry + snapshot manifest + published
    mirror + stale-marking on carry-over (T8). *Take:* the pattern for managing living-pen's own
    deep-read programme artefacts.
33. **Diff as ground truth; parallel specialists.** PR review from `git diff`/`git log` only; two
    parallel agents (architecture/risk/hygiene + security/dependency); hygiene scoped to changed
    lines; confirm before creating (P5). *Take:* a usable PR discipline for the public living-pen
    repo.

## 5. Cross-cutting meta-patterns

34. **Verification is the #1 tip.** "Did it actually work?" — with output, not a green command
    (T7 §14; P1 phase 6; M4 §12). A green command is not visual approval; a passing test is
    necessary but not sufficient — re-run the original scenario.
35. **Write it down, don't re-prompt.** Every mistake → CLAUDE.md or a skill, so it runs forever
    (T7 §89); move fixes from prompts into code (lint rules, CI, routines) (T7 §108); encode
    domain knowledge as infrastructure (T7 §109). *Take:* living-pen's build should leave rules
    behind, not just artefacts.
36. **Judgement, not rules; interfaces, not examples.** A rule right 90% of the time is wrong the
    rest; expressive parameters teach usage better than examples (T7 §110–111). *Take:* prefer
    sharp interfaces and judgement calls over ever-longer rule lists in living-pen's own docs.
37. **Stop rules.** Stop after 3 failed fix attempts and discuss architecture (P6); don't push a
    fifth/sixth hypothesis-test cycle (P1); if the five-line review doesn't change the decision
    surface, return to work (P4). *Take:* every loop needs a stop condition — including this
    deep-read programme.
38. **Small and opinionated beats big and vague.** The shortest skill in the sample (M3, 315
    words) is among the most disciplined; the longest (T7, ~23,500 words) works because it is a
    *catalogue with a lookup device*, not an essay. *Take:* living-pen's own skill docs should
    aim for M3's density or T4/T7's catalogue shape — never the middle (long prose, no lookup).

## 6. What NOT to take from the sample

- **No verbatim skill text** is adopted by this report. Patterns are distilled; any future
  adoption must fetch the skill folder, read its SOURCE.md/licence, and review scripts first.
- **No copyleft content** (see ATLAS_MAP.md §4 / SAMPLE_DEEP_READS.md §G). The empirical-analysis
  trio (CC-BY-SA-4.0) is the tempting case — rigorous analysis workflows — but the licence
  bars embedding; use as *reading* only, and rebuild any adopted idea from scratch in
  living-pen's own words.
- **No external-service dependencies** (P9's ejentum MCP + API key). The retrieval-before-
  generation pattern is sound; the paid dependency is not taken.
- **No time-bound claims** (T7's model names/versions, benchmark figures). Treat as dated
  mid-2026 reporting, not facts about the present.
- **No unreviewed scripts.** M8's `keyframe_slicer.py` and any other bundled script must be read
  before running (INDEX-ONLY rule), however reasonable they look.
