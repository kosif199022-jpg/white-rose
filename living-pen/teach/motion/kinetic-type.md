# Kinetic typography and lyric videos — rules for the Living Pen
# الكتابة المتحركة وفيديوهات كلمات الأغاني: قواعد القلم الحي

Scope: writing Arabic (Egyptian) song lyrics on screen, in sync with the voice, with
beautiful lettering and motion. Every rule below names the source it came from, gives
numbers at **30 fps**, and says how to code it in Python (numpy / PIL with raqm / OpenCV).
Where a number is my own engineering choice rather than something a source states, the
rule says **(own choice)**.

Demo that proves KT-01, KT-03, KT-05, KT-08, KT-09, KT-11:
`teach/motion/demos/kinetic-type/kinetic_demo.py` → `kinetic_demo.mp4` (4 s, 1080×1920,
30 fps, a click on every vocal onset so you can hear the sync) + 4 stills.
Run: `/root/.dua-venv/bin/python -I teach/motion/demos/kinetic-type/kinetic_demo.py`

---

## 0. Arabic hard rules (apply before every other rule)

* **A1. Never split a word into letters.** Arabic letters join; per-letter animation
  breaks the joining and the word becomes unreadable. The smallest animated unit is the
  **whole shaped word** (rendered by PIL with `layout_engine=RAQM`, `direction="rtl"`,
  `language="ar"`). Spaces do not join, so shaping a line word-by-word is identical to
  shaping it whole. This lets each word be its own layer.
* **A2. Reveal by mask, not by letters.** To "write" a word, render it whole and reveal it
  with a soft mask moving **right → left** (`rtl_wipe()` in the demo), or with a stroke
  wipe along the pen path. Letters stay joined at every frame (checked in still 02).
* **A3. Layout is right-anchored.** First word sits at the right. Lay out words from
  `x_right` leftwards: `x = x_right - width(word)`, then `x_right = x - space`.
* **A4. Tashkeel and dots belong to the shaped glyph.** Do not animate diacritics on a
  separate layer — their positions come from the shaping engine. Follow-through and lag
  (KT-09) go on ornaments, underlines, shadows, not on tashkeel.
* **A5. The Arabic "elastic" is the kashida (tatweel U+0640),** not per-letter scaling —
  see KT-11. Probe the font first: some fonts (measured: Aref Ruqaa Bold) give tatweel
  zero width.

---

## 1. Timing rules (when a word lives on screen)

### KT-01 Reading floor — a word needs time
* **Source:** Whitaker & Halas, *Timing for Animation* (p. 56 caption F): "Allow about 16
  frames for each word of a title card for reading time" (the book works at 24 fps).
  Netflix *Arabic Timed Text Style Guide*: adult interlingual subtitles up to **17 cps**,
  max **42 characters per line**, max **2 lines**.
* **Numbers @30 fps:** 16 f @24 = 0.67 s → **≥ 20 frames per word** of on-screen life
  (lead-in to exit). Characters per second over the phrase ≤ 17.
* **Code:** `assert (end - lead_in) >= 20 * n_words` and
  `len(phrase.replace(" ", "")) / ((end - lead_in) / 30) <= 17`. If a fast verse fails,
  merge it with the next phrase's display or let the ghost (KT-03) appear earlier.
  The demo prints this check (`timing checks: PASS`).
* Caveat: these are title/subtitle numbers; in a lyric video the voice also carries the
  words, so the floor is a safety net, not a target.

### KT-02 A phrase = the words sung together
* **Source:** Ma et al. 2023, *Automated Conversion of Music Videos into Lyric Videos*,
  DG1 "A lyric phrase should consist of words sung closely together" (from sheet-music
  phrase marks); §4.1.1: consecutive words join one phrase if the gap between the previous
  word's out time and the next word's in time is within a threshold, **default = one
  beat** (librosa beat tracking). Phrase starts at its first word's in time and ends at
  its last word's out time.
* **Numbers:** beat in frames = `30 * 60 / BPM` (at 90 BPM: 20 f).
* **Code:** word timings from forced alignment (the pen's `audio_sync.py` / any aligner)
  → `group words while next.start - prev.end <= beat_frames`.

### KT-03 Lead-in ghost + highlight the word as it is sung
* **Source:** Ma et al. DG3 "Lyric text should be highlighted as it is sung", default
  "a phrase fades in and out with individual words sliding up when sung", and "extra
  padding time (0.2 seconds, adjustable) to the in and out times of a phrase".
  Whitaker & Halas p. 57: when one object moves, all eyes go to it about **1/5 s later**
  (OCR of the scan reads "Vs second"; 1/5 is my reading).
* **Numbers @30 fps:** phrase lead-in = **6 f** before the first onset (0.2 s), fading in
  over 6 f with easeOutCubic; unsung words show as a **ghost at 30 % opacity (own
  choice)**; each word's fill wipe starts **2 f before its onset** and lasts **6 f**
  (own choice built on the 1/5 s ≈ 6 f attention lag: the eye lands while the voice sings).
* **Code:** two layers per word — cream ghost and gold "sung" layer;
  `p = ease_out_cubic(clamp((f - (onset-2)) / 6))`, `rtl_wipe(gold, p, feather=28)`.
  The currently sung word also gets a soft glow (Gaussian blur 16 px of the gold layer).
  **Demo still 01** (ghost at lead-in) and **still 02** (خليك half-revealed right→left,
  joining intact).

### KT-04 Break long lines by breath, equal lengths, no runt
* **Source:** Ma et al. DG2: break long phrases "into two or more lines with consistent
  length", leaving no "runt" (a single or few words alone); §4.1.2: threshold = **median
  phrase length** in characters. Netflix Arabic guide I.11: one line unless > 42
  characters; break after punctuation / before conjunctions and prepositions; do not
  separate noun from adjective or verb from its negation; prefer bottom-heavy (pyramid)
  two-liners.
* **Code:** for a phrase over threshold, try every word-boundary split, score
  `abs(len(l1)-len(l2)) + 1000*(len(min_line_words)==1) + 50*(breaks_noun_adj)`, keep the
  best; prefer `len(l2) >= len(l1)` (pyramid). Line spacing ≈ 1.25× font size (own choice;
  leave room for tashkeel).

### KT-05 Exit before the next phrase; keep the next phrase close
* **Source:** Ma et al.: the 0.2 s out-padding "gives the viewer extra time to read the
  last few words"; DG7 "Sequential lyric phrases should be placed near each other".
* **Numbers:** hold ≥ 6 f after the last word ends; exit (rise 40 px + fade) over **8 f**
  with easeInOutSine; the phrase must be fully gone **≥ 2 f before** the next lead-in
  (own choice; avoids two phrases competing). Next phrase uses the same anchor point
  ±10 % of frame height.
* **Code:** demo `timing_checks()` asserts `next.lead_in - (exit_at + 8) >= 2`
  (prints `gap to next phrase 4f`).

---

## 2. Motion rules (how a word moves) — the 12 principles applied to type

### KT-06 Slow in / slow out — never linear for organic motion
* **Source:** Thomas & Johnston, *The Illusion of Life*: putting inbetweens close to the
  extremes gave "a very spirited result"… "Too much of this gave a mechanical feel".
  Wikipedia's summary: arcs are natural; "mechanical movement is the typical exception".
* **Easing table** (exact formulas from easings.net source code, Sitnik & Solovev):
  `easeOutCubic = 1-(1-x)^3`; `easeInOutSine = -(cos(pi x)-1)/2`;
  `easeOutBack = 1 + c3 (x-1)^3 + c1 (x-1)^2`, `c1 = 1.70158`, `c3 = c1+1`
  (≈10 % overshoot); `c4 = 2π/3` for easeOutElastic.
* **Use:** entrances easeOutCubic/Quart; exits easeInOutSine; linear only for mechanical
  things (ticker scroll, a clock hand) or a constant camera drift.

### KT-07 Squash & stretch with constant volume
* **Source:** Thomas & Johnston (Squash and Stretch); Wikipedia: "an object's volume
  stays the same, so stretching in one direction means narrowing in the others".
* **Code:** for a whole-word layer, `sx = 1+k`, `sy = 1/(1+k)`; k in [−0.12, +0.2]
  for lyrics (own choice; bigger kills legibility). On a beat impact: 2 f squash
  (sx 1.12, sy 0.89) → 3 f stretch back → settle.

### KT-08 Emphasis word: hold → anticipation → overshoot → hold
* **Source:** Whitaker & Halas p. 76 (surprise): start on a hold, "go down to an
  anticipation or 'squash' position", animate "up to a position beyond that in which
  they eventually come to rest" (overshoot), and "the hold at the end … is the drawing
  which the audience sees" (held ≈ 12 f @24). p. 50: with fast action "anticipation is
  very important indeed"; a fast hit may need a freeze "long enough for the audience to
  'catch up'". Wikipedia: anticipation is the preparatory move before the action.
* **Numbers @30 fps:** crouch **4 f** before the onset to scale **0.92** (easeInOutSine);
  at the onset pop with `easeOutBack(c1=2.4)` over **9 f** (peak ≈ 1.10) and settle to 1.0;
  final hold **≥ 15 f** (12 f @24).
* **Code:** demo lines `if emph:` … `s = 1 - 0.08*…` then `s = 0.92 + 0.08*ease_out_back(q, 2.4)`.
  **Demo still 03** (بيغني crouching, still ghost) and **still 04** (landed, stretched).

### KT-09 Follow-through and overlapping action — not everything stops together
* **Source:** Whitaker & Halas p. 50: "Avoid having all parts of the figure coming to a
  stop at the same time"; extremities "keep on moving then settle back". Wikipedia:
  "drag" — parts lagging behind.
* **Numbers:** secondary elements (underline flourish, ornament, shadow, sparkle) start
  **2–4 f after** the word lands and settle over 10–14 f.
* **Code:** demo draws a gold sine flourish under the emphasis word starting
  `FOLLOW_LAG = 3` f after the onset, drawn right→left over 14 f. Never apply lag to
  tashkeel (A4).

### KT-10 Fast moves need preparation; movement steals the eye
* **Source:** Whitaker & Halas p. 57: a preliminary movement attracts attention so the
  main move "can be very fast indeed without them losing the thread"; p. 50: "the faster
  the movement is, the more important it is to make sure the audience can follow".
  Ma et al. overarching goal: "unified focus of attention".
* **Rule:** a 2–3 f slam-in is allowed **only** after ≥ 3 f of anticipation or a ghost.
  Only **one** text element moves strongly at a time; background/decor motion stays
  low-amplitude (demo: stars drift 0.6 px/f and twinkle).

### KT-11 Arabic elastic = kashida stretch (squash & stretch the Arabic way)
* **Source:** Brownie, PhD thesis (*Fluid Characters in Temporal Typography*, ch. 1
  overview): kineticism splits into motion (global layout: scrolling typography, dynamic
  layout) and local change — "elastic characterforms (which exhibit distortion)" and
  "fluid characterforms". Squash & stretch (Thomas & Johnston). The Arabic-specific
  translation into tatweel is **my synthesis**, not a statement of these sources.
* **Numbers:** grow tatweel count 0 → 4 over **14 f** easeOutCubic, starting at the
  emphasis onset; insert between two letters that join (بيـــغني, not after a
  non-joining letter like ا د ذ ر ز و). Whole line re-flows every frame (re-layout with
  the new width).
* **Code:** `supports_kashida(font)` measures `getlength` with and without 3 tatweels;
  **measured: Amiri Bold +84 px per 3 kashidas @150 px; Aref Ruqaa Bold +0 px** (Ruqaa
  does not stretch). Fallback for non-stretching fonts: KT-07 whole-word `sx`/`sy` scale.
  **Demo still 04** shows بيـــغني stretched with the flourish following.

### KT-12 Emphasis comes from the voice, not from the designer's guess
* **Source:** Whitaker & Halas lip-sync pp. 124–127: "find the positions of the main
  emphases and key words"; "the voice rises on important syllables or words"; "the
  meaning of dialogue should be somewhat overemphasised".
* **Code:** per word compute RMS and pitch (librosa `pyin`) over its span; emphasis =
  top word per phrase by `z(rms) + z(pitch)`; **max one emphasis word per phrase**
  (own choice; KT-10 single focus). Long held notes (> 24 f) = kashida candidates.

---

## 3. Design rules (what it looks like)

### KT-13 Contrast always, with outline / shadow / box
* **Source:** Ma et al. DG4: "sufficient contrast against its background … adding
  outlines, drop shadow, or semi-transparent background boxes".
* **Code:** every word layer gets a soft dark shadow (offset 4,6 px, blur 7, alpha 170 —
  demo `word_img`). Before placing, measure mean luminance under the word box; if the
  luminance difference to the text colour is < 0.45 (own threshold on 0–1 scale), add a
  2–3 px stroke (`stroke_width` in `ImageDraw.text`) or a 40 % dark box.

### KT-14 Place near the focus, never on it
* **Source:** Ma et al. DG6: "near but not occluding the focus of attention" (singer's
  body); their pipeline composites the segmented foreground over the text.
* **Code:** saliency (`cv2.saliency.StaticSaliencySpectralResidual_create`) or a person
  mask → energy map; choose the text centre minimising `saliency + λ·contrast_penalty +
  μ·distance_to_previous_phrase` (DG7). Optional: paste the foreground mask over the text
  so lyrics pass *behind* the singer.

### KT-15 A small motion vocabulary on fixed paths (Saul Bass restraint)
* **Source:** Art of the Title, *Psycho* (Saul Bass): white bars carry the titles in and
  out; they "never once break formation or intersect"; "every object has a path from
  which it does not deviate"; movement limited to on/off, left/right, up/down,
  black/white.
* **Rule:** each song gets a vocabulary of **≤ 4 motion verbs** (e.g. wipe-RTL, rise-exit,
  pop, kashida) and one palette of ≤ 3 colours; all verses reuse them; the chorus may add
  **one** new verb. Bars/rules that carry words in and out must share one direction per
  section.

### KT-16 Hand-made texture for raw songs (Kyle Cooper, *Se7en*)
* **Source:** Art of the Title, *Se7en*: type "hand-etched into black scratchboard",
  "smeared and jittered" in the film transfer, cut up and reassembled; Cooper: "use
  hand-drawn [type] mixed with Helvetica"; edited in a staccato rhythm.
* **Pen recipe:** emphasis words drawn by the Living Pen's own stroke engine (calligraphy
  / magic ink) mixed with a clean font for the rest; "boil": ±1–2 px random offset and a
  new noise mask **every 2 frames**; occasional 1-frame scratch/dust overlays. Only for
  gritty / sad / mahraganat tracks — never for soft love songs.

### KT-17 Fluid typography for hooks and titles (Brownie's four transformations)
* **Source:** Brownie 2015, "Fluid typography: transforming letterforms in television
  idents": **construction** (parts move independently then converge into the word),
  **parallax** (parts at different depths align only from one viewpoint), **revelation**
  (identities already present but hidden, revealed by rotation, colour-shift or
  illumination — e.g. colour floods revealing number silhouettes in Ivanof's TV7 ident),
  **metamorphosis** (continuous deformation; the first identity must be lost for the next
  to appear). Brownie: "It is rarely the case that viewers need to focus on the legibility" of an ident, so these are
  for the song title / chorus hook, not for every verse line (KT-01 still applies after
  the transformation lands).
* **Arabic-safe recipes:**
  * Construction: render the shaped word, cut the **raster** into 5–8 vertical strips or
    Voronoi shards, fly them in on arcs (KT-06) and converge on the beat; the word is
    whole only when the pieces meet — letters were never separated as letters.
  * Parallax: paint the word onto 2–3 depth planes (e.g. tops on far rooftops, bottoms on
    near balconies); a slow dolly makes them align at the chorus downbeat.
  * Revelation: the word is carved into the scene (a wall, sea foam, clouds); a light
    sweep or colour flood (mask = word ∧ light cone) reveals it.
  * Metamorphosis: moon → word: signed-distance-field interpolation
    `sdf = (1-t)·sdf_moon + t·sdf_word` with `cv2.distanceTransform`, threshold at 0;
    pass through the asemic "transitional zone" in 10–16 f (own choice).

---

## 4. Per-song pipeline (the order the pen runs these rules)

1. Word timings (aligner) → phrases (KT-02) → line breaks (KT-04).
2. Emphasis words from audio (KT-12); kashida candidates (KT-11, probe font).
3. Choose the motion vocabulary + palette + one fluid hook (KT-15, KT-16, KT-17).
4. Place each phrase (KT-13, KT-14); lead-in, wipe, exit (KT-03, KT-05).
5. Emphasis animation (KT-07, KT-08, KT-09); single-focus check (KT-10).
6. Checks before render: KT-01 reading floor, KT-05 gap, every word rendered with RAQM
   and never split (A1), mean onset error between wipe start + 2 f and vocal onset ≤ 2 f
   (≈ 0.07 s).

---

## 5. Sources (what was actually read)

| # | Source | URL | What was read |
|---|---|---|---|
| 1 | Barbara Brownie, "Fluid typography: transforming letterforms in television idents", *Arts and the Market* 5(2), 2015 (accepted manuscript) | https://uhra.herts.ac.uk/id/eprint/5066/1/Accepted_Manuscript.pdf | Full text: the four categories construction / parallax / revelation / metamorphosis, Channel 4 / DMAX / TV7 / Five examples, the "transitional zone" |
| 2 | Barbara Brownie, PhD thesis *Fluid Characters in Temporal Typography* (Univ. of Hertfordshire) | https://uhra.herts.ac.uk/id/eprint/16446/1/00005917%20Brownie%20Barbara%20-%20final%20PhD%20submission.pdf | Chapter-overview section: serial presentation vs kinetic typography; motion (scrolling, dynamic layout) vs elastic vs fluid; sub-types of construction/metamorphosis/revelation; case-study list (Kyle Cooper *True Lies*) |
| 3 | Brownie, *Transforming Type: New Directions in Kinetic Typography* (Bloomsbury 2014), repository record | https://uhra.herts.ac.uk/id/eprint/21839/ | Abstract only (repository says full text not available) |
| 4 | Ma, Rao, Wei, Kazi, Shin, Agrawala, "Automated Conversion of Music Videos into Lyric Videos", UIST 2023 | https://arxiv.org/abs/2308.14922 | Full PDF: guidelines DG1–DG7, phrase grouping by beat, median-length line break, 0.2 s padding, default highlight animations |
| 5 | Harold Whitaker & John Halas, *Timing for Animation* (Focal Press) | https://archive.org/details/timingforanimation | Full text (djvu OCR): timing fast action, getting into/out of holds, holds captions (16 f per title word), anticipation and attention, surprise overshoot, lip-sync emphasis |
| 6 | Frank Thomas & Ollie Johnston, *Disney Animation: The Illusion of Life* | https://archive.org/details/disney-animation-the-illusion-of-life | Full text (OCR): Squash and Stretch and Slow In and Slow Out passages |
| 7 | Wikipedia, "Twelve basic principles of animation" | https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation | Definitions of all 12 principles (no frame numbers given) |
| 8 | Art of the Title, *Psycho* (Saul Bass) | https://www.artofthetitle.com/title/psycho/ | Description of the bars, fixed paths, restricted motion vocabulary |
| 9 | Art of the Title, *Se7en* (Kyle Cooper) | https://www.artofthetitle.com/title/se7en/ | Making-of: scratchboard type, jitter, hand-assembled optical, Cooper quotes |
| 10 | Netflix, Arabic Timed Text Style Guide | https://partnerhelp.netflixstudios.com/hc/en-us/articles/215600497-Arabic-Timed-Text-Style-Guide | 42 chars/line, 2 lines, 17 cps adult, line-break rules, song-lyric rules |
| 11 | easings.net source code (Sitnik & Solovev) | https://github.com/ai/easings.net/blob/master/src/easings/easingsFunctions.ts | Exact easing formulas and constants c1–c5 |
| 12 | CMU Kinetic Typography Engine page (Lee, Forlizzi, Hudson, UIST 2002) | https://www.cs.cmu.edu/~johnny/kt | Definition of kinetic typography, composite effects from a 30+ example corpus (no timing numbers on the page) |

**Could not read:**
* Matt Woolman & Jeff Bellantoni, *Type in Motion* — archive.org copy
  (`typeinmotioninno0000bell`) is lending-only (HTTP 401 on the text); no other free text.
* Jon Krasner, *Motion Graphic Design: Applied History and Aesthetics* — archive.org copy
  (`motiongraphicdes0000kras`) is lending-only; O'Reilly/Routledge behind paywall. Only
  the chapter titles ("Kinetic Images and Typography") were seen in listings.
* Brownie's *Transforming Type* book itself — no free full text; I used her open article
  and thesis instead.
* BBC subtitle guidelines — the fetch tool could not reach bbc.co.uk.
* Lee/Forlizzi/Hudson UIST 2002 paper PDF — not found; only the project page.
No rule above is attributed to the unread books.

---

## 6. Ten strongest ideas (one line each)

1. Animate whole RAQM-shaped words only; "write" them with a right-to-left soft mask wipe so joining never breaks.
2. Group words into a phrase when the gap between them is ≤ one beat (30·60/BPM frames), and break long phrases into equal-length lines with no lone-word runt.
3. Bring the phrase in 6 f (0.2 s) before the first vocal onset as a 30 % ghost, then fill each word gold over 6 f starting 2 f before its onset.
4. Give every word ≥ 20 f of screen life and keep ≤ 17 characters/second; fail the render if not.
5. Emphasis word: 4 f crouch to 0.92 → easeOutBack pop to ≈1.10 over 9 f → hold ≥ 15 f.
6. Stretch Arabic the Arabic way: grow kashida 0→4 over 14 f on long held notes, after probing that the font's tatweel has width (Aref Ruqaa doesn't; Amiri does).
7. Follow-through on ornaments, never on tashkeel: flourishes and shadows land 2–4 f after the word.
8. Pick emphasis words from the voice (RMS + pitch peak), max one per phrase, and keep only one strong mover on screen.
9. Restrict each song to ≤ 4 motion verbs on fixed paths and ≤ 3 colours (Bass), adding one new verb only at the chorus.
10. Save Brownie's fluid transformations (construction from raster shards, parallax alignment, light-sweep revelation, SDF moon→word metamorphosis) for the title and the chorus hook.

---

## Verified / Unsupported (critic pass, 2026-12-06 — see CRITIC.md)
- **Verified:** Whitaker & Halas 16 f per title word and all quoted anticipation/follow-through/lip-sync lines; Ma et al. DG1–DG7, one-beat grouping, median break, 0.2 s padding and its "extra time to read" reason, "runt"; Psycho and Se7en quotes; Brownie 2015 four categories and legibility quote. Demo re-run: PASS.
- **Unsupported:** the Netflix URL in source 10 is the **Portuguese (Brazil)** guide. The Arabic guide (articles/215517947) says adult **20 cps**, not 17; and its line-break list is preposition+noun, vocative+addressee, no lone word on line 2 (not noun/adjective, negation, pyramid). The 17 cps check stays as a stricter house choice, not a Netflix Arabic rule.
- **Paraphrase:** KT-07 Wikipedia text is "an object's volume does not change when squashed or stretched".
- **Joining:** KT-17 construction strips / parallax split a joined word in flight: hook only, land before reading time starts. KT-16 boil = one offset per whole word. A4 conflicts with arabic-motion R4 (dots dropping in separately).
