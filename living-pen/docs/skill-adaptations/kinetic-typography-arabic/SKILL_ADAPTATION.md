# SKILL_ADAPTATION — kinetic-typography-arabic (Superskill 03)

- **Skill:** `kinetic-typography-arabic` — تايبوغرافي عربية متحركة (Arabic Kinetic Typography), version 1.2.0
- **Source repo:** `kosif199022-jpg/100-superskills`, path `skills/kinetic-typography-arabic/SKILL.md`
  (plus `skills/kinetic-typography-arabic/references/sources.md`, fetched as a second file)
- **Target repo:** `kosif199022-jpg/living-pen` ("القلم الحي" / Living Pen)
- **Source snapshot:** commit `af7a5dc3778c0e68ef935349a5c1650d15688277` (SKILL.md SHA `c9de49a74cf74a839c3c3a933712d6e000305668`)
- **Date staged:** 2026-12-02
- **Status:** NOT BLOCKED — both GitHub fetches succeeded (3 of max 4 calls used, no HTTP 429).

## 1. What the skill teaches

Arabic kinetic typography for short vertical videos (quotes, slogans, numbers, song lyrics),
with correct Arabic fonts, RTL direction, sound diacritics (تشكيل), and a rhythm that follows
speech or music, output 9:16 for reels.

Production pipeline (in order):

1. **Text first:** split into meaning units (max 5 words per appearance), mark the keyword of each unit.
2. **Rhythm:** from the audio (BPM or speech timings) or from reading time (0.35 s per word).
3. **Font:** Cairo, Tajawal, Amiri, or Changa, with widely spaced weights (300 vs 900); test
   diacritics and kashida before animating.
4. **Motion:** the keyword enters differently (scale or letter-tracking), the rest fades quietly;
   never animate separate Arabic letters except with a mask technique (connected letters must
   never be broken apart).
5. **Produce** with claude-animation-studio and check for broken connected letters in the
   verification panel.

Quality gates (no delivery before passing):

- No breaking apart connected Arabic letters.
- Entry direction respects RTL (from the right).
- Every word stays on screen long enough to be read twice.

Declared outputs: `script.json` (units + timings), `index.html`, vertical `mp4`.

The skill is composed from KOSIF Atlas skills (open licences, excerpts in
`references/sources.md`, read-only reference): `web-typography` (3438-ux-design, MIT),
`font-opt` (564-font-optimizer, MIT), `kinetic-inflated-hero` (100-ui-motion, MIT),
`captions` (3613-youtube-skills, MIT), `remotion-captions` (2712-remotion, MIT),
`geist` (2722-vercel, Apache-2.0), `design-tokens` (1394-stark, Apache-2.0).

## 2. How living-pen adopts it

Living Pen is the Arabic-first drawing/animation engine ("القلم الحي"); this skill becomes
its **lyric-video typography module** — the rules for rendering Arabic song lyrics as
beautiful moving type inside 9:16 vertical videos, synced to the song's audio.

Adoption mapping:

| Skill element | Living Pen adoption |
|---|---|
| Meaning units (≤ 5 words), keyword per unit | Lyric segmentation: split each song line into timed lyric units; keyword = the emotionally stressed word of the line |
| Rhythm from audio (BPM / speech timings) or 0.35 s/word | Lyric timing comes from the extracted song audio (segmented clips per lyric line); 0.35 s/word is the fallback when no audio timings exist |
| Fonts Cairo / Tajawal / Amiri / Changa, weights 300 vs 900 | Living Pen's Arabic type palette; Amiri/Naskh preferred for the classical lyric look, Cairo/Tajawal for modern quotes |
| Keyword enters differently, rest fades quietly; mask-only letter animation | Keyword emphasis via scale or tracking; connected letters are never split — whole-word shaping only |
| RTL entry from the right | All entrances originate from the right side of the frame |
| Quality gates (no broken letters, RTL, readable twice) | Adopted verbatim as Living Pen's pre-delivery checklist for every lyric video |
| Outputs `script.json` + `index.html` + vertical mp4 | `script.json` becomes the lyric timing plan; the mp4 is the assembled final lyric video with audio and lyrics on it |

### User constraint that overrides the skill's motion defaults

The user has explicitly ruled **NO motion graphics at all** for lyric videos: no animated
overlays or effects — the typography itself must be refined and elegant, not primitive.
Beautiful Arabic writing/typography is the top priority, above graphics. So in Living Pen,
this skill is applied in its **restrained mode**: static, elegant type (large gold Naskh
script, raised from the edge with a double gold base, all words solid and clear) with only
the minimal word-appearance timing the lyrics require — no kinetic flourishes, no inflated
hero letterforms, no physics. The skill's keyword-entry and mask rules still apply, but the
"kinetic" part is dialled down to quiet fades/appearances per the user's standing preference.

This is consistent with the already-delivered lyric video v3 (2026-12-02): clean 1080×1920
vertical 9:16, 32 seconds, no motion graphics at all — typography only.

## 3. Implemented vs spec-only

**Implemented (prior work, already delivered 2026-12-02):**

- Lyric video v3: 1080×1920 vertical 9:16, 32 s, typography-only, large gold Naskh script,
  double gold base, no motion graphics. This demonstrates the restrained-mode rendering
  this adaptation specifies.
- Lyric-video workflow (standing preference): download audio from a user-sent Instagram
  clip/link, generate segmented clips of the two characters matching the song, write lyrics
  on the video, assemble into one single final video with audio + lyrics.

**Spec-only (defined here, not yet implemented as Living Pen code in this staging):**

- A reusable lyric-segmentation + timing module producing `script.json` (units, keywords,
  timings) from lyrics + audio timings.
- Font test step (diacritics/kashida check) as an automated pre-render check.
- The three quality gates as an automated verification panel (connected-letter check,
  RTL entry check, read-twice duration check).
- `claude-animation-studio` production step — no such tool exists in the Living Pen repo;
  rendering is done by Living Pen's own engine instead.
- The Atlas reference excerpts (`references/sources.md`: web-typography, font-opt,
  kinetic-inflated-hero, captions, remotion-captions, geist) are read-only background;
  their code is not to be executed without reading it first, per the skill's own rule.

No Living Pen code was written or modified in this staging step; this file is documentation
only, for later implementation in `kosif199022-jpg/living-pen`.

## 4. Sources

- `SOURCE_SKILL.md` — verbatim copy of `skills/kinetic-typography-arabic/SKILL.md`
  (SHA `c9de49a74cf74a839c3c3a933712d6e000305668`).
- Second file fetched: `skills/kinetic-typography-arabic/references/sources.md`
  (SHA `9ad9cdacd491a520a16a303acfd9b7e50280b0da`) — Atlas composition excerpts; not copied
  into staging (summary above covers it; full text remains in the source repo).
- GitHub calls used: 3 of 4 allowed (repo root listing, SKILL.md, references/sources.md).
  No rate limiting encountered.
