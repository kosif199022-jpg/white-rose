# kosif-atlas — Sample Deep Reads (SAMPLE_DEEP_READS.md)

- **Repo:** `kosif199022-jpg/kosif-atlas` (ref `99bb108dff169880dd531359f474a01b73c4b233`)
- **Date:** 2026-12-02
- **Status:** **SAMPLE — 26 of ~14,793 skills deeply read (0.18%). Nothing here implies the
  whole atlas was read.** Total source read for the sample: ~444,000 characters of SKILL.md
  text across the 26 files.
- **Blocked:** 0 skills. No HTTP 429 in this run; every fetch succeeded first time.

## How the sample was chosen

The atlas has no category directories — it is one flat `skills/<pid>-<plugin>/` tree plus
two CSV/JSON indexes. Sampling therefore went through **GitHub code search** (`search_code`,
`filename:SKILL.md`, `repo:kosif199022-jpg/kosif-atlas`), not through browsing:

| Search | Hits | Purpose |
|---|---|---|
| `ffmpeg video editing` | 6 | montage candidates |
| `storyboard animation motion` | 5 | montage candidates |
| `kinetic typography` | 6 | montage candidates |
| `critical thinking mental model` | 15 | thinking candidates |
| `code review refactor debugging` | 15 | programming candidates |
| `test-driven development TDD` | 10 | programming candidates |

From those hits, 26 were picked for balance across the owner's three priorities
(9 montage / 8 thinking / 9 programming), favouring skills whose descriptions matched
living-pen's actual work (Arabic typography, lyric/kinetic text, deterministic video,
structured thinking, disciplined coding). Search ranking, not curation, supplied the
candidate pool; the pick within it is the worker's judgement. A different search would
produce a different — equally valid — sample.

## Reading honesty

- **Read in full:** 24 of the 26 SKILL.md files (all except the two noted below).
- **Read in part:** `boris` (151,018 chars / ~23,500 words) — full topic list (127 tips, 115
  sections) and all 22 part-summaries read; individual tip bodies sampled, not all read.
  `xray-method` (33,327 chars) — head (~12 KB), all headings, and the run/snapshot model
  read; middle phase detail skimmed. `emulo video` (33,019 chars) — head (~14 KB) and tail
  (~6 KB) plus all headings read; middle sections (§8–§10) skimmed.
- **Not read:** each skill's `references/`, scripts, templates and assets were **not** fetched
  (SKILL.md only). Any "see references/…" pointer below is reported, not verified.
- **Licences:** only `101-video-skills` was licence-verified via its SOURCE.md (MIT, see
  ATLAS_MAP.md §7). Other licences below are reported as **frontmatter claims** where the
  SKILL.md states one, or **unverified** where it does not. Confirm via each plugin's
  `SOURCE.md` + `LICENSE` before any adoption.
- No secrets or credentials were encountered in any file read. Nothing was copied verbatim
  beyond short phrases needed to identify a concept; all analysis below is paraphrase.

---

## A. MONTAGE / VIDEO / ANIMATION (9 skills)

### M1. motion-typography — Arabic kinetic typography (the single most relevant find)
- **Source:** `kosif199022-jpg/kosif-atlas` — `skills/motion-graphics-ar/motion-typography/SKILL.md`
- **Plugin dir:** `motion-graphics-ar` (non-numeric pid — an exception to the `<pid>-<plugin>` pattern)
- **Licence:** unverified (no licence claim in the SKILL.md; check the plugin's SOURCE.md).
- **Size:** 385 words — short, but dense.
- **What it does:** Turns a motion-graphics/montage request into a *style choice first, then an
  execution plan*. Written in Arabic. Covers 10 kinetic-typography ideas (MG-011–MG-020) and
  14 styles (S01–S14). It is an instruction + reference pack, explicitly *not* a montage program
  and not a guarantee a video was rendered.
- **Key ideas:** (1) A **choice gate**: if no style was explicitly approved, propose 3–5 different
  styles with reasons and trade-offs, ask "which style do you choose?", and stop — never pick
  automatically, never build a timeline or code before the answer. (2) **Arabic-script integrity:**
  keep letter connections, dots and diacritics intact; animate the word or line as one unit;
  compute reading time from the real text; never change transcript words unprompted.
  (3) **Source safety:** original commands in the references are preserved verbatim for review;
  treat them as reference data, never execute before the style choice; never invent files,
  product features or program buttons; never claim an editor ran or a file exported without
  actually doing it and checking. (4) Ten named ideas: word slams and settles; lines behind a
  mask; word-colouring with narration; a word revealing its meaning; brush-mask writing;
  a title holding its centre; text on a circular path; fading typographic echo; a number
  becoming a title; typographic dialogue.
- **Reusable patterns:** style-gate-before-build; named idea catalogue (MG-011…020) as a
  choosable menu; script-integrity rules for Arabic text as a checklist.
- **What living-pen should take:** the choice-gate workflow and the Arabic-integrity rules map
  almost 1:1 onto living-pen's lyric-video work (typography-first, user picks the style, no
  invented words). Adopt the *pattern* (gate + integrity checklist + idea menu) as a design
  reference for the lyric-video flow; the skill's own `references/` (workflow, styles,
  quality-and-editors, examples) were not fetched and would need a follow-up read before any
  verbatim reuse. Highest-priority follow-up in this sample.

### M2. kinetic-inflated-hero — inflated soft-body kinetic type for web heroes
- **Source:** `kosif199022-jpg/kosif-atlas` — `skills/100-ui-motion/209-kinetic-inflated-hero/SKILL.md`
- **Licence:** unverified.
- **Size:** 748 words.
- **What it does:** Designs/builds a full-viewport hero whose main visual is kinetic typography —
  inflated, physical, pressurised letterforms that drift, collide, stretch, squash and settle
  (Matter.js-style physics), deflecting around copy, nav and CTAs. Reference pattern: Zine's
  electric-blue hero (saturated field, oversized inflated white type, quiet glass CTAs).
- **Key ideas:** letters as a *physical brand object*, not decoration; overlay text/buttons treated
  as obstacles the type flows around; a signature "invisible-word" effect (per-letter stagger →
  blur → opacity drop → tiny rotation/drift → hold → refocus); tool stack React/Next.js +
  Matter.js + opentype.js (real font-outline deformation) + SVG goo/blur filters; restraints
  (no SaaS-centred headline + screenshot, no generic AI sparkles/purple gradients, no stock
  imagery, motion must never drown the CTA); `prefers-reduced-motion` respected; contained
  single-file HTML demo as reference.
- **Reusable patterns:** physics-driven type with obstacle avoidance; one signature interaction
  per hero (the invisible-word effect); explicit "avoid" list as a design guardrail.
- **What living-pen should take:** the *restraint list* and the invisible-word effect choreography
  (stagger/blur/fade/drift/hold/refocus) are directly reusable as kinetic-text recipes; the
  physics-type approach (opentype.js outline deformation) is a technique reference for
  living-pen's own text animation, not something to copy wholesale (web-hero context, React).

### M3. silent-product-demo — silent demo films from real UI
- **Source:** `kosif199022-jpg/kosif-atlas` — `skills/101-video-skills/217-silent-product-demo/SKILL.md`
- **Licence:** **MIT — verified** via `skills/101-video-skills/SOURCE.md`
  (source `adamperlis/adam-plugins` @ `e41984f`, KOSIF inspection READ_ONLY_OK, 0 hooks/MCP/scripts).
- **Size:** 315 words — the shortest montage skill, and one of the most disciplined.
- **What it does:** Produces a designed, silent product demo from the real UI: camera moves and
  concise on-screen words carry the story; no narration.
- **Key ideas:** storyboard first (time, screen state, pointer action, camera focus, text); the
  real app is the authority — capture it directly or build a frame-accurate port, never invent
  controls/results/integrations; one subject per beat, remove old props/text as the story moves;
  camera moves to make the action legible, then settles; cursor only for a decision, tip touching
  the target on press; deterministic frame/time-based animation; render stills at first frame,
  each action, transition midpoints and final frame *before* full export; watch the render muted
  and check the feature is understandable, text readable at phone size, no missed interaction,
  aspect ratios preserved; a cover per format.
- **Reusable patterns:** storyboard-as-gate; "watch it muted" as the acceptance test; stills-first
  verification before committing to full renders.
- **What living-pen should take:** the muted-watch test and the stills-first gate are cheap,
  portable quality gates for any lyric/demo video. The "real UI is the authority / never invent
  controls" rule generalises to living-pen's "never invent assets" rule (see M4).

### M4. emulo video — brief-to-film directing system (animations-v3 engine)
- **Source:** `kosif199022-jpg/kosif-atlas` — `skills/2681-emulo/10272-video/SKILL.md`
- **Licence:** unverified.
- **Size:** 5,411 words (read in part — head + tail + headings; see honesty note).
- **What it does:** Turns a one-line brief into a *film folder* a person can upload to Claude
  Design and get a film: `PROMPT.md`, `START-HERE.md` (upload order), `ATTACH/` (every asset
  including the `animations-v3.jsx` runtime itself), `frames/` (reference stills whose
  **filenames carry the instruction**), `KIT.md` (manifest: every file, pixel size, known defects).
  Optionally a locally built `build/piece.jsx` + frames as verification.
- **Key ideas:** (1) **One time axis:** the animation is one element tree rendered as a pure
  function of one authored time `T`; `OM_SCENES` named sections with durations, `CUES` keying
  choreography; no `setTimeout`/`requestAnimationFrame`/CSS keyframes running on their own; render
  from `T` only or exports go stale. (2) **Reference roles, never averaged:** each reference gets
  one job + a do-not-copy list, with "do not average the references" written verbatim.
  (3) **Kit before prompt:** isolated parts, never a screenshot of a whole screen (one object per
  file, transparent, ≥1600px); the mark split into layers that stack back pixel-perfect
  (≤1/255 max pixel difference); every defect logged in `KIT.md`; name what's missing, never
  invent a substitute. (4) **Transformation chain:** every scene inherits one visible object/shape/
  motion vector from the previous scene; incoming beat visible while outgoing is still 25–50%
  visible; zero cuts as the default. (5) **Motion floor, measured:** motion energy, near-still %,
  luminance measured off the export, never estimated; 240fps → blend down for motion blur.
  (6) **Thirteen laws** (sample): never fix a concept problem with easing; a flash cannot replace
  geometry; camera moves ~3 times in a 12s film; objects must exceed the frame; nothing fades in —
  every entrance hits something; 2D flat compositing, not 3D; every number on screen is a real
  published figure, never invented or counted up from zero. (7) **Failure conditions are specific:**
  15–25 lines, each an observable defect for *this* film.
- **Reusable patterns:** deliverable-as-folder with upload order; filename-as-instruction;
  kit manifest with defect log; scene list written before the prompt; per-film failure-condition
  list; build-first-5–8-seconds-and-gate quality before continuing.
- **What living-pen should take:** this is the closest thing in the sample to a *directing
  methodology* for living-pen's video work — the single-time-axis model, the transformation
  chain, the kit discipline, and the "build 5–8s, gate, then continue" rule. The engine itself
  (`animations-v3.jsx`, Claude Design) is not living-pen's stack, so take the *method*, not the
  code. Worth a second, full read (including §8–§10) before any adoption.

### M5. website-to-hyperframes — URL-to-video pipeline in 7 gated steps
- **Source:** `kosif199022-jpg/kosif-atlas` — `skills/2702-hyperframes/10381-website-to-hyperframes/SKILL.md`
- **Licence:** unverified.
- **Size:** 687 words.
- **What it does:** Captures a website and produces a professional video from it, in 7 steps each
  producing an artefact that gates the next: capture & understand → DESIGN.md (brand cheat sheet)
  → SCRIPT (durations from narration, not guessing) → STORYBOARD (per-beat direction + asset audit)
  → voiceover + word-level timing → build compositions (with self-review per composition) →
  validate & deliver (lint + validate pass, Studio URL handed over first; MP4 only on request).
- **Key ideas:** gates are *artefacts*, not vibes (`DESIGN.md` exists; `narration.wav` +
  `transcript.json` exist; beat timings updated); video-type table (social ad 10–15s/3–4 beats …
  product demo 30–60s/5–8 beats); formats landscape 1920×1080 / portrait 1080×1920 / square;
  no static images without motion; deliver the Studio URL, not `index.html`.
- **Reusable patterns:** gated artefact pipeline (each step's output is the next step's input);
  timing derived from real narration timestamps, not estimates; validate-before-render.
- **What living-pen should take:** the gated-pipeline shape (capture → design → script →
  storyboard → timing → build → validate) is a clean template for living-pen's own video jobs;
  the "durations come from the narration" rule is directly applicable to lyric videos
  (durations come from the audio/lyrics, not from guessing).

### M6. remotion-markup — code-driven video in Remotion (React)
- **Source:** `kosif199022-jpg/kosif-atlas` — `skills/2712-remotion/10436-remotion-markup/SKILL.md`
- **Licence:** unverified.
- **Size:** 1,318 words.
- **What it does:** Guidance for writing Remotion React markup: frame-driven animation with
  `useCurrentFrame()` + `interpolate()`, easing via `Easing.bezier()` / `Easing.spring()`.
- **Key ideas:** drive everything from the frame number — CSS transitions/animations and Tailwind
  animation classes will not render correctly and must be refactored; keep `interpolate()` inline
  in the style prop; prefer `scale`/`translate`/`rotate` CSS properties over `transform` strings
  (editable keyframes in Studio); `from` / `durationInFrames` / `trimBefore` props for timing;
  `<Sequence>` as the fallback wrapper; media via `<Video>`/`<Audio>`/`CanvasImage`/`AnimatedImage`
  with `staticFile()`; a large reference tree (captions, voiceover via ElevenLabs, silence
  detection, audio visualisation, maps, Lottie, 3D via Three.js, parameters via Zod,
  `calculateMetadata`); preview in Studio, one-frame render check (`npx remotion still … --frame=30`).
- **Reusable patterns:** frame-as-single-source-of-truth (same idea as M4's time axis, in React);
  inline editable keyframes; layered reference files loaded on demand (progressive disclosure).
- **What living-pen should take:** the frame-driven discipline is the transferable core — living-pen
  renders deterministically from time, and Remotion's rules (no CSS animations, interpolate inline,
  one-frame still checks) are a good checklist for any code-driven video path. The Remotion
  dependency itself is a stack decision, not taken here.

### M7. game-trailer — beat-synced trailers from real gameplay
- **Source:** `kosif199022-jpg/kosif-atlas` — `skills/1526-gamegen/4173-game-trailer/SKILL.md`
- **Licence:** unverified.
- **Size:** 1,197 words.
- **What it does:** Produces promo trailers from *real* Godot 4 gameplay: bots play under Movie
  Maker, a director script picks shot in-points and draws captions/cards, ffmpeg cuts shots onto
  the bar grid of a procedurally composed trailer cue. Deliverables: 16:9 1080p60 trailer,
  native 9:16 vertical cut, looping GIF, posters — all rebuilt from code in `marketing/`.
- **Key ideas:** **music-first editing:** pick a BPM where one bar is a whole number of 60fps frames
  (`14400/BPM`; 120 BPM → 120 frames/bar); shots tile the bar grid exactly; edit hits listed in
  the cue; loudness −14 LUFS, H.264 CRF 17. **Nothing faked:** no keyframed players, no screen
  recordings, no stock music; the game never depends on `marketing/`. **Scout before shooting:**
  contact sheets of what the bot actually does are the only footage available. **Review with
  evidence:** half-bar contact sheets inspected by eye (HUD leaks, blinking, cropped 9:16 text);
  re-render only changed shots; "do not call the trailer good on numbers alone" — the final watch
  with sound on and off belongs to the user.
- **Reusable patterns:** bar-grid editing (music as the timeline); scout-then-shoot; deterministic
  overlays as pure functions of the shot frame; re-render-only-what-changed.
- **What living-pen should take:** the bar-grid idea generalises beautifully to lyric videos —
  cut on the beat/bar grid of the song, with lyrics as the "captions in the game's own fonts"
  (here: the song's own typography). The loudness/encoding spec (−14 LUFS, CRF 17, faststart) is
  a usable delivery checklist. The Godot-specific machinery is not transferable.

### M8. losslesscut — lossless trimming via keyframe/GOP discipline
- **Source:** `kosif199022-jpg/kosif-atlas` — `skills/235-mas-video-lab/756-losslesscut/SKILL.md`
- **Licence:** unverified.
- **Size:** 903 words, incl. a full Python `keyframe_slicer.py` (ffprobe + ffmpeg `-c copy`).
- **What it does:** Trims/joins media losslessly with LosslessCut/ffmpeg stream-copying, diagnosing
  freezes caused by cutting on non-keyframes.
- **Key ideas:** cuts must snap to I-frame/IDR keyframe boundaries or the decoder freezes (black
  first 2–5s); Smart Cut re-encodes only the fractional GOP for frame-exact trims; `-avoid_negative_ts
  make_zero` prevents frozen video after export; `-map 0` preserves secondary audio/subtitle tracks;
  troubleshooting matrix mapping symptom → root cause → fix (freeze, audio-only, stripped tracks,
  corrupt ingest → remux first).
- **Reusable patterns:** symptom→cause→fix matrix; mandatory operational directive ("snap cuts to
  I-frame boundaries"); programmatic `.llc` segment JSON for batch cutting.
- **What living-pen should take:** a practical ffmpeg checklist for any trimming/joining step in
  living-pen's pipeline (keyframe snap, `make_zero`, `-map 0`, faststart). Small, concrete,
  immediately usable — but verify the bundled Python script before running it (INDEX-ONLY rule).

### M9. imagemagick-conversion — image batch processing cookbook
- **Source:** `kosif199022-jpg/kosif-atlas` — `skills/2173-tools-plugin/7919-imagemagick-conversion/SKILL.md`
- **Licence:** unverified.
- **Size:** 996 words.
- **What it does:** ImageMagick cookbook: format conversion, resizing, quality/compression,
  thumbnails, batch ops, rotate/flip/crop, EXIF auto-orient, metadata stripping.
- **Key ideas:** `magick` vs `mogrify` (new files vs in-place; always `-path` to preserve originals);
  `-thumbnail` faster than `-resize` for previews; JPEG quality 85–90 as the sweet spot; format
  recommendations (JPEG photos / PNG transparency / WebP modern / TIFF archival); safety rules —
  test on a copy first, test one file before batch, quote wildcards; web-optimisation and
  multi-format export workflows.
- **Reusable patterns:** test-one-then-batch; preserve-originals-by-default; per-format decision table.
- **What living-pen should take:** a ready reference for living-pen's image-prep steps (thumbnails,
  WebP export, batch resize of frames/assets). Low-risk, high-utility; the safety rules
  (test on copies, `-path`) should be adopted as habit.

---

## B. THINKING (8 skills)

### T1. heuer-planning — structured adversarial planning (Heuer intelligence analysis)
- **Source:** `kosif199022-jpg/kosif-atlas` — `skills/3243-heuer-planning/13679-heuer-planning/SKILL.md`
- **Licence:** unverified.
- **Size:** 2,110 words.
- **What it does:** A rigorous co-thinking mode grounded in Richard J. Heuer Jr.'s intelligence
  analysis: produces a plan that has survived structured scrutiny, through collaborative
  back-and-forth — not quick answers, not comfort.
- **Key ideas:** six non-negotiable behaviours (no empathic filler; never accept a premise
  untested; collaborator *and* devil's advocate in parallel; externalise reasoning; never
  converge prematurely; flag uncertainty explicitly). Five invisible phases (never named to the
  user): context excavation (map the user's mental model; watch for perceptual set, mirror
  imaging, vividness bias) → assumption mapping (Key Assumptions Check; foundational / enabling /
  preference assumptions; "what would make this false?") → hypothesis expansion (Analysis of
  Competing Hypotheses; judge options by what *eliminates* them, not what supports them; the
  survivor is what best survives disconfirmation) → structural design + flaw injection (sensitivity
  analysis + pre-mortem: assume the plan failed in 6 months, work backwards, ≥3 failure narratives)
  → alignment lock (full restatement, positive/negative indicators, pivot triggers, open-questions
  log). Mutual-understanding protocol: restate the other's position to their satisfaction before
  disagreeing. Anti-pattern table (confirmation pull, scope-creep anchoring, vagueness as safety,
  complexity as confidence, mirror imaging, premature closure).
- **Reusable patterns:** assumption triage by blast radius; disconfirmation-first option selection;
  pre-mortem as a design step; invisible phases (method is behaviour, not labels).
- **What living-pen should take:** this is the strongest *thinking* pattern in the sample — adopt
  its shape (assumption map → competing hypotheses → pre-mortem → indicators) as living-pen's
  planning discipline for any significant build decision. Directly relevant to the owner's
  "tremendous capabilities in thinking" goal.

### T2. product-brainstorming — sharp sparring-partner brainstorming
- **Source:** `kosif199022-jpg/kosif-atlas` — `skills/332-product-management/1087-product-brainstorming/SKILL.md`
- **Licence:** unverified.
- **Size:** 2,574 words.
- **What it does:** A product thinking partner that challenges assumptions and pushes ideas further
  *before* anyone converges — thinking alongside, not deliverable generation.
- **Key ideas:** four modes (problem exploration → solution ideation → assumption testing → strategy
  exploration); seven frameworks used as tools, not templates (How Might We, Jobs-to-be-Done,
  Opportunity Solution Trees, First Principles Decomposition, SCAMPER, OODA loop, reverse
  brainstorming); session rhythm frame → diverge → provoke → converge → capture; "the first 3–5
  ideas are the obvious ones — keep going"; include one "do the opposite" option and one option
  that *removes* something; anti-patterns (solutioning before framing, feature-parity trap,
  anchoring on constraints, one-idea brainstorm, analysis paralysis, brainstorming when you
  should be researching).
- **Reusable patterns:** mode-switching by situation; diverge-before-converge rhythm with an
  explicit provoke step; capture what was set aside, not just what was chosen.
- **What living-pen should take:** the session rhythm + the provoke question bank ("strongest
  argument against this?", "who would hate this and why?", "what if the opposite were true?")
  as a brainstorming template for feature/design decisions. Pairs naturally with T1 (Heuer):
  brainstorm to generate, Heuer to pressure-test.

### T3. clarify — handling user confusion without guessing
- **Source:** `kosif199022-jpg/kosif-atlas` — `skills/3234-workflow/13652-clarify/SKILL.md`
- **Licence:** unverified.
- **Size:** 1,294 words.
- **What it does:** Triggered by confusion/frustration signals ("I don't understand", "this doesn't
  make sense", "I thought X did Y"). Verifies intent, explains actual behaviour, determines
  whether a real issue exists — clarify and explain, not fix.
- **Key ideas:** confusion taxonomy (memory gap, project mixing, outdated mental model,
  architectural, behavioural, configuration, documentation, conceptual, implementation);
  "about half of confusion cases point to actual issues" — investigate before concluding either
  way; five phases (identify → investigate with evidence → explain gently → assess → plan the
  fix only for real issues); scope categories for fixes (trivial → architectural); always offer
  "do nothing" as an option when relevant; never dismiss confusion as "user error"; back every
  explanation with evidence from the actual codebase.
- **Reusable patterns:** expectation-vs-reality response format; investigate-first-then-conclude;
  confusion taxonomy as a diagnostic checklist.
- **What living-pen should take:** the expectation/reality format and the "half are real bugs"
  prior are directly useful for Muse's own behaviour when the owner is confused or frustrated
  (frequent in a long build like living-pen). Adopt as an interaction pattern, not code.

### T4. marketing-psychology — a ~70-model mental-model catalogue
- **Source:** `kosif199022-jpg/kosif-atlas` — `skills/1446-marketing-skills/3512-marketing-psychology/SKILL.md`
- **Licence:** unverified.
- **Size:** 3,044 words.
- **What it does:** Applies psychological principles and mental models to marketing decisions:
  five groups — foundational thinking models (first principles, JTBD, circle of competence,
  inversion, Occam, Pareto, local vs global optima, theory of constraints, opportunity cost,
  diminishing returns, second-order thinking, map ≠ territory, probabilistic thinking, barbell);
  buyer psychology (attribution error, mere exposure, availability, confirmation bias, Lindy,
  mimetic desire, sunk cost, endowment, IKEA effect, zero-price, present bias, status-quo,
  default effect, paradox of choice, goal-gradient, peak-end, Zeigarnik, pratfall, curse of
  knowledge, mental accounting, regret aversion, social proof); persuasion (reciprocity,
  commitment/consistency, authority, liking, unity, scarcity, foot-in-the-door, door-in-the-face,
  loss aversion, anchoring, decoy, framing, contrast); pricing psychology (charm pricing,
  rounded-price, rule of 100, good-better-best, mental accounting); design/delivery (Hick's law,
  AIDA, rule of 7, nudge theory, Fogg B=MAP, EAST, COM-B, activation energy, North Star metric,
  cobra effect); growth (feedback loops, compounding, network effects, flywheel, switching costs,
  explore/exploit, tipping point, survivorship bias). Each model: one-line psychology + one
  marketing application. Ends with a challenge→model quick-reference table.
- **Key ideas:** models are *thinking tools*, explained with their mechanism and an application,
  not just named; ethics noted (influence "ethically", scarcity "only when genuine");
  task-specific questions first (what behaviour, what does the customer believe, where in the
  journey, what's blocking, tested with real customers?).
- **Reusable patterns:** model → mechanism → application → example, repeated uniformly; the
  challenge→model lookup table as a retrieval device.
- **What living-pen should take:** as a *reference catalogue* of thinking models, not as marketing
  doctrine. The foundational-models group (14 models) overlaps the owner's thinking priority and
  is the most reusable part; the persuasion/pricing groups are marketing-specific and mostly
  out of scope for the pen engine. Note the catalogue's breadth is its value — and its risk:
  it asserts ~70 models in one file, none sourced to primary literature in the SKILL.md itself.

### T5. system-design — structured distributed-systems design (Alex Xu method)
- **Source:** `kosif199022-jpg/kosif-atlas` — `skills/3436-systems-architecture/14112-system-design/SKILL.md`
- **Licence:** **MIT (frontmatter claim — unverified against SOURCE.md)**; author wondelai, v1.4.1.
- **Size:** 2,251 words.
- **What it does:** A six-area framework for designing scalable distributed systems, with a
  self-scoring diagnostic.
- **Key ideas:** start with requirements, not solutions; four-step process (scope → high-level
  design → deep dive on 2–3 hardest components → tradeoffs); back-of-the-envelope estimation
  (powers of two, latency table — memory ~100ns, SSD ~100µs, disk ~10ms, cross-continent ~150ms;
  nines → downtime; QPS = DAU×actions/86,400, peak 2–5× average; round aggressively, order of
  magnitude not precision); building blocks introduced only when their bottleneck appears
  (cache trades freshness for speed, queue trades latency for decoupling); DB scaling (vertical
  first, then replicas, sharding last; hotspot/celebrity problem); a library of common designs
  (URL shortener, rate limiter, news feed fanout, chat, autocomplete trie, crawler, Snowflake IDs);
  reliability as first-class (liveness vs readiness, observability pillars, rolling/blue-green/
  canary, RPO/RTO). **Scoring:** 8-row quick diagnostic, score = passed/8×10, always state the
  score + failing rows + specific fix. Common-mistakes table (architecture before requirements,
  no estimation, single point of failure, premature sharding, caching without invalidation…).
- **Reusable patterns:** numeric self-scoring against a diagnostic; estimation-before-architecture;
  "introduce a block only when its bottleneck appears".
- **What living-pen should take:** the estimation discipline and the self-scoring diagnostic are
  directly usable when living-pen's engine grows (rendering pipelines, queues for frame jobs,
  caching). The specific distributed-systems content is reference material for scale decisions.

### T6. lean-startup — Build-Measure-Learn with a validation ladder
- **Source:** `kosif199022-jpg/kosif-atlas` — `skills/3432-product-innovation/14092-lean-startup/SKILL.md`
- **Licence:** **MIT (frontmatter claim — unverified against SOURCE.md)**; author wondelai, v1.4.0.
- **Size:** 2,396 words.
- **What it does:** Eric Ries's Lean Startup as an operable skill: hypotheses to falsify, MVPs as
  learning vehicles, innovation accounting, pivot-or-persevere.
- **Key ideas:** plan the loop *backwards* (what to learn → how to know → minimum to build);
  **validation ladder** (opinion → stated preference → signup → paid deposit → active use;
  target level 4–5 before scaling); MVP types (concierge, Wizard of Oz, smoke test, single
  feature, piecemeal); leap-of-faith assumptions ranked by risk, riskiest tested first;
  actionable vs vanity metrics (signups→% signup-to-active; page views→time on page; revenue→
  revenue per cohort; three tests: actionable, accessible, auditable); cohort analysis as the
  only way to see real improvement; 10 pivot types (zoom-in/out, segment, need, platform,
  architecture, value capture, engine, channel, technology); three engines of growth (sticky:
  growth = acquisition − churn; viral: coefficient >1.0; paid: LTV/CAC >3×); five whys with
  *proportional* investment at every level; small batches / continuous deployment as the ultimate
  small batch. Self-scoring diagnostic (5 rows, evidence-backed answers score double).
- **Reusable patterns:** reverse-planned experiment loop; validation ladder as an evidence bar;
  pivot criteria set *before* building.
- **What living-pen should take:** the validation ladder + "cheapest test of the riskiest
  assumption" is the right discipline for living-pen's own open questions (e.g. testing a new
  video approach with a smoke test before building the pipeline). Same author/series as T5 —
  the two share the scoring-diagnostic pattern.

### T7. boris — 127 Claude Code workflow tips from Boris Cherny (Anthropic)
- **Source:** `kosif199022-jpg/kosif-atlas` — `skills/2462-playbooks/9544-boris/SKILL.md`
- **Licence:** unverified.
- **Size:** ~23,500 words / 151,018 chars — by far the largest file in the sample. **Read in part:**
  full topic list + all 22 part-summaries; tip bodies sampled.
- **What it does:** A living playbook of Claude Code practice, Jan–Jul 2026, sourced from Boris
  Cherny (creator of Claude Code) and the Claude Code team: 127 tips across 115 sections in
  22 parts.
- **Key ideas (from the topic list + part summaries):** parallel execution via worktrees;
  plan mode, then auto mode retiring plan mode (Opus 4.6+); CLAUDE.md best practices and
  `@.claude` in PRs; skills/slash commands/subagents/hooks/permissions/MCP; verification as
  the #1 tip ("Did it actually work?"); dynamic workflows (hundreds of parallel subagents;
  three failure modes they fix: agentic laziness, self-preferential bias, goal drift; six
  patterns: classify-and-act, fan-out-and-synthesize, adversarial verification, generate-and-
  filter, tournament, loop-until-done); loops (turn-based, goal-based, time-based, proactive)
  and `/goal` / `/loop` / `/schedule`; context engineering for the Claude-5 generation
  (80%+ of the system prompt removed with no eval loss; *give judgement, not rules*; design
  interfaces, not examples; progressive disclosure over front-loading; auto-memory and rich
  references); the unknowns framework (known/unknown × known/unknown; blindspot pass, interviews,
  implementation-notes.md, quizzes — "merge only when you pass"); automation as the meta-skill
  (move fixes from prompts into code: lint rules/CI/routines; encode domain knowledge as
  infrastructure; "a rejected PR is a failure of automation"); `/checkup` (audit unused
  skills/MCPs, dedup CLAUDE.md — Boris's own run found 38 unused skills in 2,345 sessions and
  ~10k-token CLAUDE.md, saving ~5.5k tokens/session).
- **Reusable patterns:** the workflow patterns (esp. adversarial verification + generate-and-
  filter + loop-until-done); "write it down, don't re-prompt" (every mistake → CLAUDE.md or a
  skill); judgement-over-rules; progressive disclosure.
- **What living-pen should take:** the *meta-lessons* (verification-first, write-it-down,
  judgement-not-rules, progressive disclosure, automation-as-infrastructure) are directly
  applicable to how living-pen itself is built and operated — including this very deep-read
  programme (fan-out-and-synthesize is what it is). The Claude-Code-specific tips (model names,
  slash commands, Opus 4.8/Fable 5) are time-bound and mostly not transferable to Muse.
  Caveat: the file's claims about unreleased/future models are dated mid-2026 and were not
  verified here.

### T8. xray-method — mechanical + semantic codebase analysis ("ground truth")
- **Source:** `kosif199022-jpg/kosif-atlas` — `skills/21-codebase-xray/29-xray-method/SKILL.md`
- **Licence:** unverified.
- **Size:** 4,516 words (read in part — head + headings + run/snapshot model; middle phase detail skimmed).
- **What it does:** Fuses mechanical structure extraction (stdlib `ast` for Python; tree-sitter
  preferred for Java/JS/TS/Rust; regex DDL for SQL/PL-SQL; a stylesheet tokenizer for CSS/SCSS/LESS)
  with semantic reading, to produce a ground-truth account of WHAT, WHY, HOW and CONSEQUENCES
  for an unfamiliar codebase — before a refactor, a review, or when docs are stale.
- **Key ideas:** **evidence-anchored output** (mandatory rules; violation = failure); the method
  is the skill, commands (`analyze`, `team-analyze`) apply it; **concurrent-runs model** — every
  analysis is an isolated run under `.codebase-xray/runs/<run-id>/` with `runs.json` registry,
  snapshot manifest (files, symbols, hashes, git commit), publish step to a root mirror, resume
  support, legacy-layout migration; **incremental updates** — `snapshot.py diff` classifies files/
  symbols, resolves one-hop blast radius from import edges, scans parent phase files for claims
  citing touched symbols, recommends incremental/full/none; carried claims are renumbered and
  marked stale (`<!-- xray:stale … -->`); the final report is never carried, always regenerated;
  graceful degradation (tree-sitter optional; regex fallback still finds top-level declarations;
  parser reported in output); per-language extraction tables incl. the SQL-vs-PL/SQL
  disambiguation by content markers.
- **Reusable patterns:** run-registry + immutable run dirs + published mirror (exactly the pattern
  a long build like living-pen needs for its own analysis artefacts); snapshot/diff/carry for
  incremental re-analysis; stale-marking instead of silent carry-over; evidence-anchoring rules.
- **What living-pen should take:** the *runs model* (registry, immutable run directories, mirror,
  snapshot manifests, stale-marking) is the most transferable artefact in this sample for
  managing living-pen's own deep-read programme — it solves the "which analysis is current?"
  problem the build already has. The extraction machinery itself (parsers per language) is a
  reference for any future living-pen code-understanding work.

---

## C. PROGRAMMING (9 skills)

### P1. debug (debugging plugin) — six-phase disciplined debugging loop
- **Source:** `kosif199022-jpg/kosif-atlas` — `skills/2429-debugging/9410-debug/SKILL.md`
- **Licence:** unverified.
- **Size:** 2,959 words.
- **What it does:** Diagnoses broken behaviour via loop → reproduce → hypothesize → instrument →
  fix + regression test → cleanup. Starts from an *observed failure*; if the symptom is already
  a failing test, skip straight to cycling the test.
- **Key ideas:** **Phase 1 is the whole game:** build a fast, deterministic, agent-runnable
  pass/fail signal *before* hypothesising; 10 loop-construction strategies in order (failing
  test → curl script → CLI + fixture diff → headless browser → replay a captured trace →
  throwaway harness → property/fuzz loop → bisection harness → differential loop → HITL script);
  loop-recursion hazard (a test that re-invokes its own runner fork-bombs; guard with a
  re-entrancy sentinel env marker); iterate on the loop itself (faster, sharper, more
  deterministic — a 2-second deterministic loop is a superpower); non-deterministic bugs: raise
  the reproduction rate until debuggable; 3–5 ranked *falsifiable* hypotheses ("if X is the
  cause, changing Y will…"), shown to the user before testing; instrument with one variable at
  a time, debug logs tagged `[DEBUG-xxxx]` so cleanup is one grep; perf branch: measure first,
  baseline, bisect — never trust one datapoint after churn (cold-cache/contamination inflation);
  regression test written *before* the fix, at a correct seam — **if no correct seam exists, that
  absence IS the finding** (architectural recommendation, not a forced test); fix the root cause,
  not the symptom; no refactoring mid-fix; Phase 6: remove all instrumentation, state the correct
  hypothesis in the commit message, record recurring bug classes, and have the outcome verified
  by an agent that did *not* produce the fix. Secrets redacted in everything shown.
- **Reusable patterns:** feedback-loop-first; falsifiable ranked hypotheses; tagged debug logs;
  no-correct-seam = architectural finding; independent verification of the fix.
- **What living-pen should take:** adopt as the debugging discipline for the pen engine and the
  Red Rose CLI — especially Phase 1 (build the loop first) and the seam rule. Directly relevant
  to the owner's programming priority.

### P2. debugging-methodology — system-level debugging + diagnose-at-the-failure-point
- **Source:** `kosif199022-jpg/kosif-atlas` — `skills/2140-code-quality-plugin/7641-debugging-methodology/SKILL.md`
- **Licence:** unverified.
- **Size:** 1,071 words.
- **What it does:** Systematic debugging for memory, performance and system-level issues
  (strace/eBPF/perf, races), with a promoted rule: *diagnose at the failure point*.
- **Key ideas:** core principles (Occam's razor, binary search, preserve evidence, document
  hypotheses); 6-step workflow (understand → reproduce → locate → diagnose → fix → verify);
  bug-pattern table (null, off-by-one, race, import, type mismatch, flaky test). The distinctive
  contribution is the **sentinel-value rule**: an error naming a low/zero/default identifier
  (`page 0`, `id 0`, empty name, `-1`, `0.0.0.0`, null UUID) is usually reporting an
  *uninitialized sentinel default*, not a real misbehaving entity — verify the identifier came
  from a real success before theorising (worked example: cubecl CUDA "Memory page 0 doesn't
  exist" was a failed allocation leaving its handle at the zero default; the tell was mechanical
  — missing-handle count exactly equalled allocation-failure count). **Exhaustion rule:** for
  OOM/ENOSPC/EMFILE/pool-exhausted, read the actual resource *at the failing call site*
  (`cuMemGetInfo`, `df`, fd count vs `ulimit`); genuine exhaustion vs fragmentation vs allocator
  bug have different fixes, and one measurement discriminates them. "Evidence at the failure
  point > the framing you were handed > a plausible mechanism" — inherited framings (issues,
  trackers, handoffs) are inputs to verify, not conclusions.
- **Reusable patterns:** sentinel-value check; resource-reading at the failure point;
  count/ratio matching as a diagnostic tell.
- **What living-pen should take:** the two failure-point rules are compact, memorable, and
  directly applicable to engine debugging (rendering/GPU/memory failures especially). Adopt as
  rules of thumb; pair with P1's loop discipline.

### P3. zero-hallucination-coder — Discuss → Map → Decompose → Execute → Verify
- **Source:** `kosif199022-jpg/kosif-atlas` — `skills/188-zero-hallucination-coder/557-zero-hallucination-coder/SKILL.md`
- **Licence:** unverified.
- **Size:** 2,146 words.
- **What it does:** A disciplined coding loop that grounds code in verified structure — no invented
  APIs, no assumed imports, no placeholder code — synthesising four open-source projects
  (Ralph, GSD Core, Graphify, Ponytail), credited in the file.
- **Key ideas:** five phases (DISCUSS: end state, stack, existing code, constraints, "done" —
  all five questions in one message; MAP: codebase map tagged `[KNOWN]` / `[INFERRED]` /
  `[UNKNOWN]`, hard rule: never write code depending on an UNKNOWN; DECOMPOSE: atomic stories,
  one response each, ≤300 lines / ≤3 files / ≤2 acceptance criteria; **PONYTAIL CHECK before
  every story** — six-rung ladder: does it need to exist (YAGNI) → stdlib → native platform →
  installed dependency → one-liner → minimum that works; Ponytail claims 80–94% less code;
  EXECUTE: one story at a time, pre-check, self-review, handoff note; VERIFY: story-by-story
  gap report). Seven always-on anti-patterns (no invented APIs, no assumed imports, no
  placeholders, no skipping to the end, no silent assumptions, one story per turn, fresh
  reasoning per story). Context-engineering rules against "context rot" (update the map after
  each story; restate the end state each story; ask "is this the current version?"; say so when
  accuracy may be degrading). Short-circuit rules (full loop / abbreviated / just execute).
- **Reusable patterns:** KNOWN/INFERRED/UNKNOWN tagging; the Ponytail ladder; one-story-per-turn
  with handoff notes; verification report as the closing artefact.
- **What living-pen should take:** the MAP tagging + Ponytail ladder are the two most portable
  ideas for living-pen's build work (grounding before coding; deleting code before writing it).
  The full five-phase ceremony is opt-in by design — use it for high-stakes/multi-file work,
  not trivial edits.

### P4. first-principles-review — five-line decision review + falsification gates
- **Source:** `kosif199022-jpg/kosif-atlas` — `skills/1457-aegis/3566-first-principles-review/SKILL.md`
- **Licence:** unverified.
- **Size:** 1,422 words.
- **What it does:** A lightweight, compositional decision review run *before* another workflow
  makes a directional choice — cleaning the decision surface, not replacing brainstorming,
  debugging, planning or review.
- **Key ideas:** the **five-line review** (first principle; non-negotiables; assumptions to drop;
  smallest sufficient path; escalation signal) + optional "known prior art" line; minimality
  check for repairs (smallest *sufficient stable* repair, not smallest diff; correct owner;
  bug class fixed; new branches/fallbacks added; old path retired or scheduled). **Decision
  hygiene review** (escalation): invariants, bounded-preservation reminder, owner/retirement
  matrix, and a 7-gate **falsification matrix** (premise evidence → decidability → value →
  cost match → goal regression → minimise-then-classify → adoption trace). **Architecture
  integrity lens:** invariant, canonical owner/contract, responsibility overlap, higher-level
  simplification, retirement/falsifier, verdict (proceed / revise / split owner / return to
  baseline / needs ADR). Boundaries: evidence from current project files; mark unknowns as
  unknown; advisory only — no completion authority; if the five-line review doesn't change the
  decision surface, return to the active workflow immediately.
- **Reusable patterns:** five-line review as a cheap gate; owner/retirement matrix; falsification
  gates in order (stop at the first failing gate).
- **What living-pen should take:** the five-line review is a 2-minute discipline worth adopting
  before any directional decision in the living-pen build (it pairs with T1 Heuer: Heuer for
  deep planning, this for quick directional checks). The falsification matrix is heavier —
  reserve for architecture-level calls.

### P5. pr-review-workflow — PR risk assessment + description pipeline
- **Source:** `kosif199022-jpg/kosif-atlas` — `skills/85-senior-review/171-pr-review-workflow/SKILL.md`
- **Licence:** unverified.
- **Size:** 1,585 words.
- **What it does:** Turns a branch diff into a risk assessment, review checklist, lite dead-code
  and VCS-hygiene pass, and a PR description — optionally creating the PR via `gh`.
- **Key ideas:** phases in order, never skipped/reordered; **the diff is ground truth** (all
  analysis from `git diff`/`git log`); two parallel agents (architecture/risk/hygiene + security/
  dependency); risk factors scored (size >500 lines = high; complexity, test, dependency,
  security risk); lite hygiene pass scoped to changed lines only (ruff F401/F811/F841/ARG,
  vulture, knip/tsc; skip uninstalled tools rather than installing; never flag framework
  conventions); D3 artefact check (`dist/`, `__pycache__`, `.DS_Store`…) with `git check-ignore`
  to distinguish missing gitignore from pre-existing files; PR template (summary, risk level,
  what changed, why, type, how to test, risk table, hygiene, breaking changes, checklist);
  split suggestions >500 lines; confirm-before-create; never push without permission; strict mode
  blocks on critical risk; CLAUDE.md alignment check at the end.
- **Reusable patterns:** diff-as-ground-truth; parallel specialist reviewers; hygiene scoped to
  the diff; confirm-before-create.
- **What living-pen should take:** the risk table + checklist template is a usable PR discipline
  for the living-pen repo (which is public and owner-facing). The parallel-agent shape mirrors
  living-pen's own worker model. Note: generated by the "Daodan compiler for codex" — edit the
  kernel, never the file (a maintenance caveat if ever adopted).

### P6. go — idiomatic Go mentor with topic routing
- **Source:** `kosif199022-jpg/kosif-atlas` — `skills/1477-go-dev/3642-go/SKILL.md`
- **Licence:** unverified.
- **Size:** 946 words.
- **What it does:** A router skill for Go: matches intent to a sibling reference (interfaces,
  errors, concurrency, testing, organisation, debugging) and applies cross-cutting idiom rules.
- **Key ideas:** "Clear is better than clever"; anti-pattern list (empty interface, global mutable
  state, naked returns, stuttering `user.UserService`, `init()` for non-trivial setup, discarded
  errors, log-and-return, stringly-typed error matching — use sentinels/`errors.Is`/`errors.As`);
  **generate alternatives when designing:** if the design is new, durable and genuinely ambiguous,
  spawn 3+ parallel agents with different hard constraints (minimise surface / maximise
  flexibility / optimise the common call site / mimic stdlib) and compare; **debugging IRON LAW:**
  no fixes without root-cause investigation first; stop after 3 failed fix attempts and discuss
  whether the issue is architectural.
- **Reusable patterns:** topic-routing table (intent → sibling doc); alternatives-by-constraint
  for durable designs; stop-after-3 rule.
- **What living-pen should take:** a model for how a *language* skill should be structured
  (thin router + deep siblings + cross-cutting anti-patterns) — relevant if living-pen ever
  documents its own Python engine idioms the same way. The Go content itself is only useful
  if living-pen writes Go (it doesn't currently).

### P7. tdd — test-driven development, seams-first
- **Source:** `kosif199022-jpg/kosif-atlas` — `skills/2849-tdd/11557-tdd/SKILL.md`
- **Licence:** **MIT (frontmatter claim — unverified against SOURCE.md)**.
- **Size:** 760 words.
- **What it does:** Makes the red→green loop produce tests worth keeping: what a good test is,
  where tests go, anti-patterns, loop rules.
- **Key ideas:** tests verify behaviour through **public interfaces (seams)**, never internals —
  a good test reads like a specification and survives refactors; **agree the seams with the user
  before writing any test**; anti-patterns (implementation-coupled: mocks internals/tests privates
  — tell: breaks on refactor without behaviour change; tautological: expected value recomputed
  the way the code does — expected values must come from an independent source of truth;
  horizontal slicing: all tests first, then all implementation — work in **vertical slices**,
  one test → one implementation, each test a tracer bullet); loop rules (red before green; one
  slice at a time; refactoring belongs to review, not the loop); bug fixes regression-first
  (failing test encodes intended behaviour, fails *for the intended reason* before the fix;
  never weaken a test to match a wrong implementation; prefer no new test over a bad test —
  but say why, and use the closest executable check instead; report evidence, not just outcome).
- **Reusable patterns:** seam agreement up front; vertical slices / tracer bullets; independent
  source of truth for expected values.
- **What living-pen should take:** the seam concept + vertical slices + regression-first are
  directly applicable to living-pen's engine tests (the build already has `test_living_pen_*`
  suites). Short, sharp, adoptable as-is in spirit.

### P8. ce-compound-refresh — keeping a learnings store trustworthy
- **Source:** `kosif199022-jpg/kosif-atlas` — `skills/1391-compound-engineering/3285-ce-compound-refresh/SKILL.md`
- **Licence:** unverified.
- **Size:** 1,145 words.
- **What it does:** Audits a repo's captured learnings (`<root>/solutions/`) against the current
  codebase and delivers a per-doc report plus committed changes. "The store only compounds value
  if every doc can be trusted."
- **Key ideas:** every doc gets exactly one outcome — Keep / Update / Consolidate / Replace /
  Delete (never archive in place; version history is the archive); contradiction outranks
  individual staleness (it misleads actively); a claim about current mechanics follows current
  code, but independently supported guidance doesn't become false because implementation drifted
  (report the conflict as a potential product regression); accuracy vs **worth** are separate
  judgements — worth (delete accurate docs the codebase already explains) runs only when the
  user asked for it and confirmed it; vocabulary capture into `CONCEPTS.md` after actions;
  discoverability check every time (would the project's instructions lead an agent to the store?);
  failed writes recorded as *recommended*, run continues; never edit a skill/runbook/instruction
  file from this skill — report the contradiction instead.
- **Reusable patterns:** five-outcome classification; contradiction-first triage; accuracy/worth
  separation; discoverability check as a closing step.
- **What living-pen should take:** living-pen's own docs (engine docs, capability index, deep-read
  outputs) are a learnings store with exactly this drift problem — the classification + the
  discoverability check are worth adopting as a periodic docs-refresh discipline. The
  `<root>/solutions/` layout is specific to compound-engineering repos, not living-pen's.

### P9. code (ejentum) — MCP-backed engineering scaffold before coding
- **Source:** `kosif199022-jpg/kosif-atlas` — `skills/1640-ejentum-code/4626-code/SKILL.md`
- **Licence:** **MIT (frontmatter claim — unverified against SOURCE.md)**; author Ejentum.
- **Size:** 349 words — the shortest programming skill; a thin wrapper, not a method.
- **What it does:** Before generating/refactoring/reviewing/debugging code, call the `code` tool
  from the `ejentum` MCP server with a 1–2 sentence framing (what + failure risk to avoid); the
  tool returns a structured scaffold (failure pattern, engineering procedure, reasoning topology,
  correct-pattern example, verification step, amplify/suppress signals); absorb internally, apply
  its failure-pattern check to the draft, rewrite if the draft exhibits the named failure.
- **Key ideas:** retrieval-before-generation as a hallucination guard (same family as P3's MAP
  phase, outsourced to an MCP service); good query = specific framing + named failure risk;
  "the scaffold enhances; it is not a hard dependency" — if the API is unreachable, proceed
  natively; latency ~1s; catches silent contract violations and behaviour changes masked by
  passing tests.
- **Reusable patterns:** fetch-a-scaffold-before-generating; failure-pattern check against the
  draft as a final gate.
- **What living-pen should take:** the *pattern* (ground the model with a retrieved scaffold before
  generating) is sound and already echoes P3; the *dependency* (ejentum MCP server + API key,
  free/paid tiers) is not adopted — living-pen should not take a dependency on an external
  paid API for this. Note as a pattern reference only.

---

## D. What the sample does NOT cover

- **Copyleft skills:** none deep-read (by design). The 37 priority-overlapping copyleft skills
  (thinking/analysis, programming/infra, media/social) are listed by name + licence in §G
  below — reference only, DO-NOT-EMBED.
- **The other ~14,767 skills:** untouched. In particular the sample found no dedicated
  *drawing/calligraphy* skill, no *Arabic calligraphy* skill beyond M1, and no *song/lyric-video*
  skill by that name — those may exist in the unsearched remainder, or not at all.
- **Reference files, scripts, templates, assets** of the 26 skills: not fetched. Several skills
  are routers whose real content lives in siblings/references (M6 Remotion, P6 Go, T5/T6
  references, M1's styles/workflow references). The deep read is of the SKILL.md layer only.

## E. Cross-sample observations (detail in PATTERNS.md)

1. Montage skills converge on **deterministic time** (frame number / single time axis) and
   **gates before rendering** (stills first, 5–8s first, muted watch).
2. Thinking skills converge on **assumptions as the unit of analysis** (map them, rank them by
   blast radius, test the riskiest, pre-mortem them).
3. Programming skills converge on **grounding before generating** (map, seams, loop-first) and
   **verification by someone/something other than the author**.
4. The strongest skills are **small and opinionated** (M3: 315 words) or **catalogues with a
   lookup device** (T4's challenge→model table, T7's topic list). The weakest pattern is the
   thin wrapper around an external service (P9).

## F. Blocked / failed fetches

None. All 26 SKILL.md fetches, the SOURCE.md fetch, the `.github`/`reports`/`tools`/`skills`
listings, the 6 code searches and the index/exclusion fetches succeeded. The single
"failure" was expected: `skills/101-video-skills/LICENSE` does not exist (recorded in
ATLAS_MAP.md §7, not a block).

## G. Copyleft skills overlapping the owner's priorities — DO-NOT-EMBED (names + licences only)

All 85 copyleft skills are in `index-copyleft.json`; the 37 below are the ones whose
name/description touches thinking, programming/infra, or media/social. No content from any
of them was read or copied. **Do not embed any of these in living-pen.**

- **Thinking/analysis (3):** `x3354` empirical-analysis-python / Full-empirical-analysis-skill
  (CC-BY-SA-4.0, READ_ONLY_OK) · `x3355` empirical-analysis-r / Full-empirical-analysis-skill-R
  (CC-BY-SA-4.0, READ_ONLY_OK) · `x3356` empirical-analysis-stata /
  Full-empirical-analysis-skill-Stata (CC-BY-SA-4.0, READ_ONLY_OK).
- **Programming/infra (25):** `x4124` atomlane / accelerate-local-work (MPL-2.0,
  REVIEW_BEFORE_INSTALL) · `x4125` atomlane / optimize-python-parallelism (MPL-2.0,
  REVIEW_BEFORE_INSTALL) · `x6658–x6661` packer / aws-ami-builder, azure-image-builder,
  push-to-registry, windows-builder (MPL-2.0, READ_ONLY_OK) · `x6662–x6677` terraform /
  azure-verified-modules, new-terraform-provider, provider-actions, provider-configuration,
  provider-docs, provider-ephemeral-resources, provider-framework-migration, provider-resources,
  provider-test-patterns, refactor-module, run-acceptance-tests, terraform-policy,
  terraform-search-import, terraform-stacks, terraform-style-guide, terraform-test (MPL-2.0,
  REVIEW_BEFORE_INSTALL) · `x18437` sap-cloud-sdk-ai-python (GPL-3.0, READ_ONLY_OK) ·
  `x18442` sap-hana-cloud-data-intelligence (GPL-3.0, READ_ONLY_OK) · `x18443` sap-hana-ml
  (GPL-3.0, REVIEW_BEFORE_INSTALL).
- **Media/social (9, keyword bucket — 4 are false positives):** genuinely media-relevant:
  `x6309/x6310` postiz / postiz (AGPL-3.0, REVIEW_BEFORE_INSTALL) · `x20317` visual-gen /
  architecture-diagram (WTFPL, REVIEW_BEFORE_INSTALL) · `x20318` visual-gen / cover-image
  (WTFPL, REVIEW_BEFORE_INSTALL) · `x20319` visual-gen / process-infographic (WTFPL,
  REVIEW_BEFORE_INSTALL). Keyword false positives in the same bucket (SAP Analytics Cloud /
  Prisma, matched on the word "design" in their descriptions, not media work): `x18446`
  sap-sac-planning, `x18447` sap-sac-scripting, `x18448` sap-sac-test-automation (all GPL-3.0)
  · `x20314` ts-backend-dev / prisma-schema (WTFPL, READ_ONLY_OK).
- Remaining copyleft licences in the full set of 85 (for the record): GPL-3.0 35, MPL-2.0 22,
  WTFPL 10, GPL-3.0-or-later 7, AGPL-3.0-source/conflicting 5, CC-BY-SA-4.0 3, AGPL-3.0 2,
  GPL-3.0-only 1.
