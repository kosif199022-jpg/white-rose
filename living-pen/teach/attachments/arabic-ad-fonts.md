# Lesson: Arabic Advertising Fonts — Lalezar & Cairo (Variable)

- **Source zip:** `arabic-ad-fonts`
- **Date:** 2026-12-03
- **Track:** Living Pen teaching program — attachments track
- **Licence:** SIL Open Font License, Version 1.1, for both fonts (verified from the
  licence texts: `OFL-Cairo.txt` states the font "is licensed under the SIL Open
  Font License, Version 1.1"; `OFL-Lalezar.txt` contains the full OFL 1.1 text).
  - Cairo: Copyright 2009 The Cairo Project Authors
    (https://github.com/Gue3bara/Cairo)
  - Lalezar: Copyright 2015 The Lalezar Project Authors
    (https://github.com/BornaIz/Lalezar)
  - Neither licence text declares a Reserved Font Name.
- **Fonts in the source (metadata only — binaries are NEVER committed to the
  public living-pen repo):**
  - `Cairo-Variable.ttf` — 599,548 bytes — family **Cairo**, version 3.130,
    1,956 glyphs, variable font, weight class 400, 1,000 units per em.
  - `Lalezar-Regular.ttf` — 290,016 bytes — family **Lalezar**, version 1.004,
    1,221 glyphs, static font, weight class 400, 1,000 units per em.

## RULES

### Arabic advertising font choice

1. Pick the display face for the headline before anything else; the headline
   carries the ad, and every other choice serves it.
2. Lalezar is a display face only: use it for short Arabic headlines, at large
   sizes, with few words.
3. Never set body copy, subtitles, or long dua and lyric lines in Lalezar;
   a display face stretched over long text becomes unreadable.
4. Cairo is the workhorse: body text, captions, subtitles, and secondary lines
   all belong to Cairo.
5. Judge an Arabic font by its letter joins, ligatures, and kashida behaviour,
   not by how its Latin letters look.
6. Test every font with the real headline text before committing to it,
   including alef, lam-alef ligatures, teh marbuta, and the Arabic question
   mark (؟).
7. Check both digit sets before use: Arabic-Indic digits (٠–٩) and Extended
   Arabic-Indic digits (۰–۹) must both render; both fonts in this source
   cover all ten of each.
8. Prefer fonts with strong presentation-form coverage (Arabic Presentation
   Forms-A and -B) so the shaping engine has the glyphs it needs; Cairo
   covers 106/688 and 89/144 of those ranges, Lalezar 182/688 and 89/144.
9. A font with no Arabic Supplement block (U+0750–077F) is fine for standard
   Arabic advertising, but must not be used for text that needs those extra
   letters — both fonts here cover 0/48 of that block.
10. Check Latin coverage too: ads mix Arabic with brand names, prices, and
    handles; Cairo covers 95/95 Basic Latin and 96/96 Latin-1 Supplement,
    Lalezar 95/95 and 86/96.
11. Give display faces generous line spacing; their tall ascenders and deep
    descenders collide at tight leading.
12. For vertical 9:16 lyric and dua video, the font must stay legible at small
    sizes on a phone — test at the actual render size, never only on a desktop
    preview.

### OFL use rules

13. Both fonts are under the SIL Open Font License 1.1: free to use, study,
    modify, and redistribute.
14. Never sell an OFL font by itself; the font file alone has no price.
15. OFL fonts may be bundled, embedded, and sold together with software or a
    video product.
16. Every copy you distribute must carry the copyright notice and the licence
    text.
17. Keep the OFL text file next to the font file wherever the font is shipped.
18. A modified version must stay under the OFL; it cannot be re-licensed under
    any other licence.
19. Do not use a Reserved Font Name for a modified version without written
    permission from the copyright holder; neither of these two fonts declares
    a Reserved Font Name in its licence text.
20. Do not use the authors' or copyright holders' names to promote or endorse
    a modified version, except to acknowledge their contribution.
21. Documents created with the font — videos, images, PDFs — are not bound by
    the OFL; only the font software itself is.
22. The OFL becomes void if any condition is broken; treat compliance as a
    hard gate, not a courtesy.

### Variable-font rules (Cairo)

23. Cairo is a variable font with two axes: `wght` 200–1000 (default 400) and
    `slnt` −11 to +11 (default 0).
24. One variable file replaces many static weights: ship one file and pick
    weights at render time.
25. Use `wght` 200–300 for captions and fine print, 400–600 for body,
    700–900 for bold headlines.
26. Never use the extreme `wght` 1000 for running text; it is for single-word
    impact only.
27. Use `slnt` only for short emphasis; never slant body text, and never slant
    a display headline that already carries its own character.
28. Always declare an explicit weight and slant at render time; never rely on
    a renderer's default axis position.
29. When a tool cannot handle variable fonts, instantiate a static weight
    first (for example `wght` 700) and render from that, instead of guessing.

### Pairing rules

30. Pair exactly one display face with one text face: Lalezar for headlines,
    Cairo for everything else.
31. Never pair two display faces in one frame; they fight for attention and
    the ad loses its hierarchy.
32. Keep the weight contrast clear: a heavy headline with a regular body, or a
    regular headline with a light body — never headline and body at the same
    weight.
33. Match the pair on rhythm: Cairo's clean sans geometry balances Lalezar's
    decorative display shapes.
34. Use at most two weights of Cairo in one frame plus Lalezar; more weights
    look like a catalogue, not an ad.
35. When the headline is Lalezar, let Cairo's captions sit smaller and quieter
    so the headline owns the frame.
36. Before delivery, render the final frame and read it as a viewer would:
    headline first, then body — if the eye lands anywhere else, re-balance
    the pair.

## KNOWLEDGE

- **Lalezar** is a static Arabic display face (version 1.004, 1,221 glyphs,
  908 cmap entries). It is built for large, short, attention-grabbing Arabic
  headlines — the kind of face an advertising poster needs — and it is the
  wrong tool for anything longer than a headline.
- **Cairo** is a variable Arabic sans (version 3.130, 1,956 glyphs, 699 cmap
  entries) with a weight axis spanning 200–1000 and a slant axis spanning
  −11° to +11°. One file covers the whole range from extra-light captions to
  black headlines, which makes it the Pen's single-file workhorse for Arabic
  text in lyric videos, dua reels, and ads.
- Both fonts cover the core Arabic block (U+0600–06FF) at about 102–108 of 256
  codepoints, all eight core Arabic letters tested (ا ب ت ث ل م ي ة), both
  Arabic digit sets in full, and full Basic Latin — so mixed Arabic/Latin ad
  copy (brand names, prices, handles) renders without fallback.
- Neither font covers the Arabic Supplement block (0/48), so neither is a
  choice for text that needs those letters.
- Both fonts carry GSUB/GPOS tables (real Arabic shaping: joining and
  ligatures), and Cairo additionally carries `fvar`, `gvar`, `HVAR`, `MVAR`,
  `STAT`, and `avar` tables — the full variable-font machinery.
- Both fonts are SIL OFL 1.1 with no Reserved Font Name declared. The Pen may
  use, embed, and bundle them freely, must ship the licence text with any
  copy, must never sell a font alone, and must keep any modified version
  under the OFL.
- The Pen records font metadata, OFL terms, and usage rules only. Font
  binaries are never committed to the public living-pen repo.

## CODE

Demo: `arabic_ad_fonts_demo.py` — a font-registry tool. It scans a fonts
directory, reads each font's name table with fontTools when available (falling
back to filename parsing), checks that an OFL licence text exists alongside
the fonts, checks basic Arabic coverage, and prints a usage report with a
display-role recommendation per font. Run:

```
python3 arabic_ad_fonts_demo.py /home/hatch/workspace/living-pen-build/attachments/arabic-ad-fonts
```

Real output (exit code 0):

```
Arabic ad-fonts registry report
directory: /home/hatch/workspace/living-pen-build/attachments/arabic-ad-fonts
fonts found: 2

[Cairo-Variable.ttf]
  family: Cairo | subfamily: Regular | full: Cairo Regular
  version: Version 3.130;gftools[0.9.24] | size: 599548 bytes | glyphs: 1956 | weight class: 400
  variable axes: wght 200..1000 (default 400); slnt -11..11 (default 0)
  Arabic block U+0600-06FF coverage: 102/256 codepoints
  core Arabic letters present: True
  licence file: OFL-Cairo.txt (mentions family: True, OFL text: True)
  licence file: OFL-Lalezar.txt (mentions family: False, OFL text: True)
  role: VARIABLE workhorse: use wght 200-300 for captions, 400-600 for body, 700-900 for bold headlines; slnt only for emphasis, never for body.

[Lalezar-Regular.ttf]
  family: Lalezar | subfamily: Regular | full: Lalezar Regular
  version: Version 1.004 | size: 290016 bytes | glyphs: 1221 | weight class: 400
  variable axes: none (static font)
  Arabic block U+0600-06FF coverage: 108/256 codepoints
  core Arabic letters present: True
  licence file: OFL-Cairo.txt (mentions family: False, OFL text: True)
  licence file: OFL-Lalezar.txt (mentions family: True, OFL text: True)
  role: DISPLAY headline face: use large, short Arabic headlines; never for body text.

Usage rules reminder:
  - OFL fonts may be used, embedded and bundled, but never sold alone.
  - Keep the OFL text next to any font you ship; never commit font
    binaries to the public living-pen repo (metadata and rules only).
  - Pair one display face (Lalezar) with one variable text face (Cairo).
```

## EXERCISES

1. Run `arabic_ad_fonts_demo.py` against a directory containing only
   `Lalezar-Regular.ttf` and no OFL text; confirm the report flags the
   missing licence and explain why that font must not be shipped as-is.
2. Extend the demo so it also reports coverage of Arabic Presentation
   Forms-B (U+FE70–FEFF) and prints a warning when coverage is below 50%.
3. Render the same Arabic headline in Lalezar at 120 pt and in Cairo at
   `wght` 900, and write down three visible differences in stroke, rhythm,
   and presence.
4. Set a three-line Arabic lyric caption in Cairo at `wght` 200, 400, and 700
   at the same size; pick the weight that stays readable on a phone screen
   and justify the choice.
5. Take a real dua-reel headline, set it in Lalezar, then deliberately set
   the body in Lalezar too; describe exactly where readability breaks and
   why rule 3 exists.
6. Write a pairing test: one frame with a Lalezar headline + Cairo body, one
   frame with two display faces; show both to a reader and record which
   frame they read first and in what order.
7. Instantiate Cairo at `wght` 1000 and at `wght` 700 for the same single
   word; decide which one earns the frame and write the rule you would add.
8. Check a font you have not seen before with the demo's coverage logic:
   does it cover both Arabic digit sets (0660–0669 and 06F0–06F9)? Record
   the result and the consequence for price tags in ads.
9. Draft the licence block that must travel with a shipped copy of Cairo:
   copyright line, licence name and version, and where the full text lives.
10. Build a three-font shortlist for a 9:16 Arabic ad (one display, one
    variable text, one fallback) using only OFL fonts, and write one
    sentence per font explaining its role and its licence status.

## Honesty Note

- **Files read in full (text):** `OFL-Cairo.txt` (249 bytes, short licence
  notice + copyright 2009 The Cairo Project Authors) and `OFL-Lalezar.txt`
  (4,383 bytes, full SIL OFL 1.1 text + copyright 2015 The Lalezar Project
  Authors).
- **Binaries inspected, not read as text:** `Cairo-Variable.ttf`
  (599,548 bytes) and `Lalezar-Regular.ttf` (290,016 bytes).
- **Inspection tool that worked:** Python 3.12.3 with fontTools 4.46.0
  (`TTFont` name table, `OS/2`, `maxp`, `cmap`, `fvar`). It reported the
  family names, versions, glyph counts, weight classes, Cairo's `wght`
  200–1000 and `slnt` −11–+11 axes, and the per-block coverage numbers quoted
  in this lesson. `fc-scan` and `strings` were also present on the machine
  but were not needed.
- **Licence verified from the texts:** both fonts are SIL Open Font License
  1.1; no Reserved Font Name is declared in either licence text.
- **Nothing unread:** all four files in the extracted zip were read or
  inspected. No font binary was copied into `teach/` or anywhere under the
  repo; only metadata, rules, and the original demo code are recorded here.
