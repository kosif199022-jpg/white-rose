# Arabic Typography Guidance for Living Pen (القلم الحي)

Specialist note for the living-pen build. Sources read 2026-12-02:
`~/workspace/living-pen-build/docs/verified-vs-prose.md`,
`~/workspace/living-pen-build/docs/living-pen-skill.md`, and
`~/workspace/instagram-reel-DgFPM9JtQHK/assemble_v3.py` (the lyric-video v3
builder). Anything marked UNVERIFIED below was not confirmed from those
sources or from this machine.

## 1. Why typography is the top priority

The user's standing rule for lyric/song videos: beautiful Arabic
writing/typography is the top priority, above graphics. The lyric video v3
(2026-12-02) was built on exactly that decision — the user ordered all
motion graphics removed (particles, stars, hearts, petals, light sweep,
Living Pen draw-on overlays, animated decorations) and typography alone
carries the video. The same priority applies to Living Pen work: a
beautifully set Arabic line beats any decorative effect. Do not add
animated overlays or effects to "improve" Arabic text; refine the type
itself. Creativity, not guesswork — self-critique the style before
delivering.

Consequences for the engine:
- Arabic text is rendered as **type**, not as qalam strokes. The Living Pen
  stroke engine (Stage 1: Catmull-Rom centreline, nib law, minimum-jerk
  smoothing) draws lines; it does not shape Arabic letters.
- Any Living Pen scene that carries Arabic words must budget its design
  around the text block first (placement, size, contrast, legibility) and
  fit the illustration around it — never the reverse.

## 2. Script styles: Naskh vs Diwani / Thuluth

### What is actually available on this machine (verified 2026-12-02)

`fc-list` on this machine shows:
- **Noto Naskh Arabic** (Regular, Medium, Semi Bold, **Bold**) —
  `/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf`
- **Noto Kufi Arabic** (Thin through Black) — a geometric Kufi, usable for
  short headings and display words, not for running lyric lines.
- **Noto Sans Arabic** (many weights/widths) — a clean sans, usable for
  captions and UI, not for calligraphic display.

### What is NOT available

`fc-list` returns **zero** matches for Diwani, Thuluth, Amiri, or
Scheherazade. No real Diwani or Thuluth font is bundled on this machine,
and no such font is bundled in the Living Pen repo (verified-vs-prose.md:
no calligraphy.py; the skill doc lists no calligraphy fonts). Therefore:

- **Do not claim a Diwani or Thuluth rendering.** If a design calls for
  Diwani/Thuluth, that is a font-acquisition task (licence, download,
  install, verify shaping) — UNVERIFIED whether any suitable licensed
  font exists for this project, and it is out of scope for Stage 1.
- **Default display face: Noto Naskh Arabic Bold.** It is the proven face
  from lyric video v3: traditional, readable, elegant at large sizes, and
  it shapes correctly with raqm (see §4).
- Kufi is an acceptable second display face for single words or titles
  (its geometry reads as decorative without pretending to be calligraphy).
  Do not set long lyric lines in Kufi — UNVERIFIED for readability at
  video sizes, and Kufi's angular forms tire the eye over a full line.

## 3. RTL rules

- Arabic reads right-to-left. **Anchor text to the right edge**, not the
  left. In v3 the text is right-anchored at `x = W − 60` with Pillow
  `anchor="rm"`, so the right edge stays fixed as words arrive one by one.
- Words reveal **right-to-left, one word at a time**, in reading order.
  Never reveal left-to-right and never centre-grow a line (the anchor
  would drift).
- Keep the logical string in normal reading order in the source
  (e.g. `"أظلم الكون لفرقاك ولاح"`); the shaping engine handles visual
  order. Do not manually reverse strings.
- Numbers, Latin words, or punctuation inside an Arabic line follow
  Unicode bidi rules — let raqm/the shaper decide; do not hand-place
  mixed-direction fragments. UNVERIFIED: no mixed-direction line has been
  tested in this project.
- Line breaking: break only between words (split on spaces), never inside
  a word — Arabic letters join, and a mid-word break destroys the word.
  v3 fits a whole line by shrinking the point size until
  `font.getlength(text) ≤ 960` on a 1080-wide canvas; never wrap a lyric
  line onto two lines mid-phrase unless the design explicitly calls for it.

## 4. Shaping and diacritics

- **Render Arabic with Pillow + libraqm, never with ffmpeg drawtext.**
  v3 states this explicitly, and raqm is confirmed present on this machine
  (`PIL.features.check('raqm')` → True, 2026-12-02). raqm performs
  joining, ligatures, and correct mark placement. Without it, letters
  appear isolated and diacritics misplace.
- Always verify raqm is enabled before a render run; if a Pillow build
  lacks raqm, the output is wrong, not merely ugly.
- **Diacritics (tashkīl):** keep them only where the source text has them
  and they aid reading (e.g. poetry where a vowel changes meaning).
  Noto Naskh Arabic places marks correctly via raqm, but marks add visual
  height — allow extra line height and do not let a fatha collide with a
  rule or ornament above the line. UNVERIFIED: no fully vocalised
  (tashkīl-heavy) line has been rendered and frame-checked in this project.
- Ligatures: let the font form them (e.g. لا). Do not insert presentation
  forms (U+FB50–U+FDFF) manually — they bypass shaping and break joining
  with neighbours.
- Test every new line at full size before assembly: shaping bugs are
  invisible at thumbnail scale. v3 frame-checks at 2.7s, 4.8s, 8.1s, 10.2s,
  13.5s, 18.9s, 24.4s, 29.8s exist as `v3_frame_*.jpg` — follow that
  practice.

## 5. Gold-on-burgundy palette (from v3, verified in code)

| Role | Value | Notes |
|---|---|---|
| Gold | RGB (232, 197, 94) | Rules, glow, ornaments |
| Cream (text face) | RGB (255, 244, 214) | The letterforms themselves |
| Deep burgundy | RGB (32, 13, 26) | Gradient band base |
| Dark outline | RGB (46, 12, 28) | Text stroke |
| Gold-brown glow edge | RGB (120, 70, 10) | Soft glow under cream |

Layering (v3 `gold_text_layer`, exact):
1. Gold glow copy of the text, stroke width 7 in gold-brown, Gaussian
   blur radius 8.
2. Cream face on top, stroke width 3 in dark burgundy (46, 12, 28).
3. The cream face is what the eye reads; the glow is atmosphere, never
   a substitute for contrast. The dark outline is what keeps cream
   legible over a bright scene.

Rules:
- Gold on burgundy, cream on burgundy: always. Never set gold or cream
  text directly on a bright or busy image without the burgundy band
  behind it (see §6).
- Keep the palette to these values across Living Pen Arabic work so
  scenes, reels, and covers read as one family. Do not invent new
  "gold" hex values per scene.

## 6. Sizing and placement — lessons from lyric video v3

Canvas: 1080 × 1920 (9:16 vertical). All numbers below are v3 values,
verified in `assemble_v3.py`.

- **Raise the text off the bottom edge.** Band top at y = 1400, text
  centred at ~y = 1590, with ~270 px clear below the text. Text sitting
  on the bottom edge looks pasted-on and collides with player UI.
  In Living Pen scenes, reserve the same lower band for text before
  composing the illustration — do not draw important figures into the
  text zone.
- **Fit by shrinking, not by squeezing.** Start at 118 pt, step down by
  4 pt until the full line fits within 960 px width (60 px margins each
  side). Minimum observed floor in the code is 48 pt; below that, shorten
  the line instead of shrinking further.
- **Generous margins:** 60 px on each side at 1080 width. Never let
  Arabic touch the frame edge — descenders and final forms need air.
- **Gradient band behind the text:** transparent at top → deep burgundy
  at bottom (alpha 18 → 196, exponent 1.5), 380 px tall. The band must
  fade into the scene, not sit as a hard rectangle.
- **Double gold rules:** a thin double rule above the text (2 px at
  alpha 215 + 1 px at alpha 110, 8 px apart) and below it, spanning
  x = 70 → 1010. The upper rule is split at the centre with a small
  diamond ornament (14 px) in the gap. Rules frame the line; they are
  the only decoration allowed.
- **Solid landing words:** each word fades in over 0.35 s and then stays
  fully solid — no ghosting, no partial opacity, no word that never quite
  arrives. A word that lands half-transparent reads as a rendering bug.
  (v3 word timing: first word at 0.3 s, then one word every 0.5 s.)
- **No motion graphics on the text.** The only movement in v3 is a very
  slow 4% camera drift on the background scene. The typography itself
  does not bounce, shimmer, or sweep. Keep it that way.

## 7. What the engine can and cannot do for calligraphy

Status is Stage 1 only, per verified-vs-prose.md and living-pen-skill.md.
Do not invent capabilities.

### Can (verified in code)
- Draw deterministic qalam strokes (Catmull-Rom centreline, nib law,
  minimum-jerk smoothing) and rasterize to PNG on CPU (NumPy + Pillow).
- Five-pass painting with exact replay from saved ordered marks.
- Scene render to PNG/MP4 via ffmpeg, with ffprobe frame-count checks.
- Render Arabic **type** with Pillow + raqm using installed fonts
  (Noto Naskh Arabic Bold) — this is a Pillow capability used alongside
  the engine, not an engine capability.

### Cannot (prose-only — spec, not code)
- **Arabic calligraphy shaping: no `calligraphy.py` exists.** Ibn Muqla
  dot proportions, reed-nib letter construction, and Arabic script
  calligraphy are prose-only. The only calligraphy artefact is a
  six-stroke `sample_salam.json`. Do not present any Living Pen output
  as "calligraphy" — it is typeset Naskh (or drawn strokes), not
  calligraphy.
- Ink/paper physics (wicking, drying, Kubelka-Munk): no `media.py` or
  `paper.py`.
- Inverse painting / differentiable rasterisation: no `inverse.py`.
- Full mesh animation (ARAP, optical flow): no `animate.py`.
- Audio sync with whisperx onsets: no `audio_sync.py`.
- Teacher/student/examiner multi-agent system: checklists and
  deterministic roles only. Continuous/autonomous learning: not in code.
- Stages 2–8, V78 fusion, and a main release: blocked (failed regression,
  Stroke type incompatibility, exact-head CI and owner sample review
  pending).

### Honest wording for deliverables
- Say "typeset in Noto Naskh Arabic Bold" — never "calligraphed" or
  "written in Diwani/Thuluth" unless a real font and a verified render
  exist.
- Say "Living Pen Stage 1 strokes" for drawn linework — never imply
  the engine shaped the letters.
- If a future stage adds a real calligraphy module, this file must be
  revised with the module name, the test that proves it, and the fonts
  it uses. Until then, calligraphy stays spec-only.

## 8. Checklist before delivering Arabic text in Living Pen work

1. Font is Noto Naskh Arabic Bold (or a named, verified alternative);
   raqm confirmed enabled.
2. Text right-anchored, reading order preserved, words split only on
   spaces.
3. Size fitted by the shrink-until-it-fits rule; line within margins.
4. Text band raised off the bottom edge; illustration keeps clear of
   the text zone.
5. Cream face + dark outline + gold glow, over the burgundy gradient
   band, framed by double gold rules.
6. Every word lands fully solid; frame-checks captured at several
   timestamps and inspected at full size.
7. No motion graphics on the text; no invented calligraphy claims.
8. Anything not verified is marked UNVERIFIED in the delivery note.
