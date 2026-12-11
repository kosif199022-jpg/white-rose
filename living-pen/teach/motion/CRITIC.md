# Critic report: kinetic-type.md, arabic-motion.md, atmosphere-fx.md
Date: 2026-12-06. Method: (1) re-fetched the cited source for the 6 most load-bearing claims per lesson
and compared wording/numbers; (2) re-ran all three demos with `/root/.dua-venv/bin/python -I` and
looked at the stills; (3) checked every Arabic rule for joining safety (no joined word may be split
into separately animated letters).

## 1. Source checks

### kinetic-type.md
| Claim | Verdict | Evidence |
|---|---|---|
| KT-01 Whitaker & Halas "Allow about 16 frames for each word of a title card for reading time" | VERIFIED | archive.org djvu text, caption F ("Allow about 16 frames for each / word of a title card for reading / time.") |
| KT-01 Netflix *Arabic* guide: adult 17 cps | UNSUPPORTED (wrong source) | Cited URL `215600497-Arabic-Timed-Text-Style-Guide` actually serves the **Portuguese (Brazil)** guide (17 cps is the PT-BR number). The real Arabic guide (`215517947`) says **"Adult programs: Up to 20 characters per second"** (SDH 23). The `<=17` code check is stricter than the Arabic source, not wrong for safety, but mis-attributed. |
| KT-04 Netflix "Arabic guide I.11": do not separate noun from adjective / verb from negation, pyramid | UNSUPPORTED (wrong source) | Same PT-BR page. Arabic guide §13 has its own list (preposition + noun, vocative particle + addressee, avoid one word on line 2). Pyramid preference not found in either. |
| KT-02/03/04/05 Ma et al. DG1–DG7, one-beat grouping, median line-break threshold, 0.2 s padding, "fades in and out with individual words sliding up", "extra time to read the last few words", "runt" | VERIFIED | arxiv.org/html/2308.14922 (all quoted strings found). |
| KT-08/09/10/12 Whitaker & Halas quotes (anticipation 'squash', "beyond that in which they", "Avoid having all parts of the figure coming to a stop", "very fast indeed without them losing the thread", "main emphases and key words") | VERIFIED | djvu text lines ~2450, 2479, 2698–2709, 3252, 4747. "1/5 s" attention lag is OCR "Vs second": the lesson already flags this as its own reading. |
| KT-07 Wikipedia quote "an object's volume stays the same, so stretching…" | PARAPHRASE IN QUOTES | Wikipedia says "an object's volume does not change when squashed or stretched". Meaning holds, quotation marks do not. |
| KT-15 Psycho (Bass): "never once break formation or intersect", "every object has a path from which it does not deviate", on/off/left/right/up/down/black/white | VERIFIED | artofthetitle.com/title/psycho |
| KT-16 Se7en: "hand-etched into black-surface scratchboard", "smear and jitter", "hand-drawn [type] mixed with Helvetica" | VERIFIED | artofthetitle.com/title/se7en |
| KT-17 Brownie 2015: four categories, TV7 Ivanof colour floods, "transitional zone", "It is rarely the case that viewers need to focus on the legibility" | VERIFIED | pdftotext of the UHRA accepted manuscript. |

### arabic-motion.md
| Claim | Verdict | Evidence |
|---|---|---|
| R1 alreq §4.3.7.1 "Moving two joined characters closer…undesirable results", §4.3.7.2 transparency "which should be avoided" | VERIFIED | w3.org/TR/alreq |
| R2 Material v1: 225 ms enter, 300 ms mobile, 375 ms large, `cubic-bezier(0.0,0.0,0.2,1)` | VERIFIED | m1.material.io duration-easing |
| R5/R13 Sakkal notes 1, 6 (70°), 7, 8 | VERIFIED | pdftotext of sakkal_arabic_alphabet.pdf |
| R6 Wikipedia Kashida "for emphasis and…titles", "one word per line, and one letter per word"; alreq "avoiding multiple kashidas in a single word", "uneven color" | VERIFIED | en.wikipedia.org/wiki/Kashida; alreq §7.2.5 |
| R8/R11 Netflix Arabic (215517947): 20 cps, 42 chars, 2 lines, avoid one word on line 2, vocative/preposition breaks, diacritics required if absence changes meaning | VERIFIED | correct URL used here |
| R9 Yaghan (S2): al-Hiti nine dots, 7/5, al-Qalqashandi 6/7/8 | VERIFIED; **but** the quote "can be only tentatively reconstructed" | UNSUPPORTED: not present in the PMC full text (Europe PMC XML searched for "tentativ"/"reconstruct": 0 hits). Sakkal Fig. 5 caption (S3) VERIFIED. |

### atmosphere-fx.md
| Claim | Verdict | Evidence |
|---|---|---|
| R1/R2 Block via Better Posters: contrast/affinity quote, seven components, rhythm definition | VERIFIED | betterposters review |
| R5 Quilez fog: `1-exp(-t*b)`, blue/yellow mix with `pow(sunAmount,8)`, height-fog closed form | VERIFIED | iquilezles.org/articles/fog |
| R4 Multiplane: up to seven layers, "the further away…slower", opposite motion = rotation, The Old Mill | VERIFIED | Wikipedia |
| R9 Nature of Code ch.4: lifespan 255, −2/frame, gravity (0,0.1), one particle per frame, backward removal | VERIFIED | natureofcode.com/particles |
| R11 Nature of Code ch.5: resolution 10, offsets +0.1, noise favours π so 4π range | VERIFIED | natureofcode.com/autonomous-agents |
| R7 greentec rain drops: `fract(iTime*(d.b+.1)+d.g)`, `uv - v.xy*.3`, mip bias 1.5 | VERIFIED | greentec.github.io/rain-drops-en |
| R17/R20 Oga: 21 Nicker colours, ji-nuri "30 minutes to 1 hour", "He's not rendering everything", "Backgrounds don't express the artist's inner world", "do justice to the actual setting" | VERIFIED | animationobsessive substack |
| R3 Eggleston "small pastel drawings" (MoMA) | WEAK | the lesson admits it came from a search summary only; not re-verifiable from a read page. Hyperallergic "emotional beats" quote VERIFIED. |
| R12 Broug construction-grid facts | WEAK | search snippets only (lesson says so). Plausible, not read. |

## 2. Demos (re-run 2026-12-06)
| Demo | Result |
|---|---|
| `demos/kinetic-type/kinetic_demo.py` | OK, 18 s. Prints `timing checks: PASS`, `kashida supported: True`; mp4 1080×1920, 4.0 s, with audio. Still 02: يا ليل gold, خليك half gold right→left, joining intact. Still 04: بيـــغني stretched with tatweel between ي and غ (legal join), flourish under it. |
| `demos/arabic-motion/demo.py` | OK, 7 s. Contrast 11.4/12.5/12.7/13.0 :1. f089: «يا حبيـــبي» with yaa dots intact (R7 works). **Inconsistency:** the demo prints `(need >= 4.5)` while R10 sets the target at ≥ 7:1. f040 shows «أكتر» and «من» without their dots (by design of R4) — a reader sees أكر / مں for ~3–10 frames. |
| `demos/atmosphere-fx/demo_atmosphere.py` (output to scratch) | OK, 28 s. 540×960, 3.0 s. rain_f80: warm mauve palette, beads + bokeh, «ولسه المطر / بيكتب اسمك» whole words, readable. mashrabiya_dust: 8-fold star lattice in perspective, dust only in beam. Lyric contrast on rain is moderate (no measured number printed, unlike arabic-motion). |

## 3. Joining-safety audit
- SAFE: kinetic A1–A3, KT-03 (mask wipe on whole word), KT-07/08 (whole-word scale), KT-11 (tatweel only between joining letters, never after ا د ذ ر ز و), KT-13/14; arabic R1, R2, R3 (mask along ink path; strokes split only after non-joining letters, so no joined connection is cut), R6/R7, R12; atmosphere R18.
- CONTRADICTION: kinetic **A4** says "Do not animate diacritics on a separate layer"; arabic-motion **R4/R11** animates dots and harakat as separate drop-ins with ease-out-back overshoot. Dots are not joined letters, so joining is not broken, but the two lessons disagree. Resolution proposed: R4 is allowed only for slow, written-on titles; for fast lyric lines follow A4 (dots appear with the body). R4's dotless interval should be ≤ 4 f so «أكتر» is not read as «أكر».
- RISK: kinetic **KT-17 Construction** (raster cut into 5–8 vertical strips flying in) and **Parallax** (tops/bottoms of a word on different planes) visually separate joined letters while in flight. Not per-letter, but a joined word is shown broken. Keep only for the title/hook, land ≥ 20 f before the word must be read (KT-01), and cut strips through letter bodies, not along the connections, so no single letter flies alone.
- RISK: kinetic **KT-16 "boil" ±1–2 px** must be applied to the whole word image, never per glyph; the lesson does not say which. Clarify: one offset per word per 2 frames.

## 4. Summary
Unsupported/mis-attributed: 4 (Netflix 17 cps and line-break rules cited from the PT-BR page; Yaghan "tentatively reconstructed" quote; Wikipedia squash quote is a paraphrase in quotation marks). Weak (search-only): 2. Everything else re-checked as stated. All 3 demos run.
