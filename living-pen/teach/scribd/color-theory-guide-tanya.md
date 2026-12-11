# Color Theory Guide for Artists — Lesson

**Source:** *Color Theory Guide for Artists / Book of Color Theory*, by Tanya —
a short guide for NID / NIFT / UCEED / NATA design-exam aspirants.
Scribd doc 594429920 — https://www.scribd.com/document/594429920/Book-of-Color-Theory-Tanya

**What this lesson is:** a primer on the exam-guide basics — the 12-hue wheel,
five classic schemes plus four more, the three properties of a color
(hue, saturation, value), and warm/cool temperature. It is deliberately
short: this book is an introductory handout, not a deep treatise like
Hornung, Quiller, or Mollica. Everything below is paraphrased in our own
words; no passage is copied at length.

## RULES

1. **Build the wheel from three primaries.** Red, yellow, and blue cannot be
   mixed from any other colors; every other color on the wheel is derived
   from them.
2. **Secondaries sit between primaries.** Mixing any two primaries gives a
   secondary — orange, green, violet — placed between its two parents.
3. **Tertiaries fill the gaps.** A primary mixed with its adjacent secondary
   gives a tertiary: red-orange, red-violet, yellow-orange, yellow-green,
   blue-green, blue-violet. The 12 hues together complete the wheel.
4. **A scheme is a chosen relationship, not a random set.** Pick colors by
   their positions on the wheel; the geometry decides the harmony.
5. **Complementary = opposites.** Two hues 180° apart (red–green,
   orange–blue, yellow–violet). Side by side they make each other look
   brighter; mixed together they grey each other out.
6. **Triadic = an equilateral triangle.** Three hues 120° apart, e.g.
   blue-violet, red-orange, yellow-green. One hue dominates; the other two
   are subordinate — that is what keeps the strong contrast balanced.
7. **Tetradic = two complementary pairs.** Four hues forming a square or a
   rectangle, e.g. orange + blue and yellow-orange + blue-violet. Also
   called double-complementary.
8. **Analogous = neighbours.** Hues adjacent on the wheel, e.g. red,
   red-orange, orange (tight) or blue, violet, red (loose). Neighbours are
   already related, so the result reads as unified.
9. **Split-complementary = a hue plus its complement's neighbours.** E.g.
   red with yellow-green and blue-green. Nearly the contrast of a
   complementary pair, with less tension.
10. **Achromatic = black and white only.** Shades, tints, and tones of
    black–white: the easiest scheme, elegant and soothing, never loud.
11. **Monochromatic = one hue only.** One color plus its shades, tints, and
    tones (add black and white paint). Same virtues as achromatic, with a
    hue of your choice.
12. **Analogous-complementary = three neighbours plus the centre's
    complement.** E.g. red, blue-green, green, yellow-green — unity from
    the neighbours, spark from the complement.
13. **Neutral = greyed-down colors.** Desaturated, diffused palettes suit
    foggy landscapes, white-on-white subjects, and soft, mellow moods.
14. **Describe a color with three questions.** Hue: which family (orangey red
    or crimson red)? Saturation: brilliant or muted? Value: light or dark?
    Answer all three and you have identified any color.
15. **Saturation is a spotlight, not a floodlight.** A highly saturated color
    is vibrant, but a painting of only brilliant colors makes every color
    compete for attention. Use saturated color against unsaturated color and
    neutrals, so some areas demand attention and others play support.
16. **Every hue has its own value.** Yellow is the lightest hue, violet the
    darkest. Check it by viewing the wheel in grayscale, and keep a
    grayscale chart of your palette so you know how its values relate.
17. **Warm advances, cool recedes.** Yellows, oranges, and reds are warm;
    greens, blues, and purples are cool. Warm colors seem to come toward
    the viewer, cool colors to fall back — use that to suggest depth and
    to place the focus.
18. **Warmth is relative, not absolute.** Within one hue, the version leaning
    toward red is warmer than the version leaning toward blue. Divide the
    wheel in half — from between red and red-violet to between yellow-green
    and green — to split warm from cool.
19. **Color is perceived relatively.** A color looks warmer or cooler,
    lighter or darker, brighter or duller depending on what sits next to
    it. Contrast of temperature, value, and chroma against the neighbours
    is what changes how a color is seen.

## KNOWLEDGE

- **The 12-hue wheel, in order:** red, red-orange, orange, yellow-orange,
  yellow, yellow-green, green, blue-green, blue, blue-violet, violet,
  red-violet.
- **Hue** = the color family (rose, burgundy, magenta, and candy apple are
  all in the red family; chartreuse, leaf green, and sea-foam are all green).
  "Color" in everyday speech usually means hue.
- **Saturation** (also called intensity or chroma) = brilliance vs. dullness.
- **Value** = lightness vs. darkness within a hue: tints (toward white),
  shades (toward black), tones (toward grey).
- **Temperature split:** draw the dividing line from between red and
  red-violet to between yellow-green and green; one half is warm, the other
  cool.
- **Exam angle (NID/NIFT/UCEED/NATA):** this is a recall-and-apply topic.
  Expect questions that ask you to name a scheme from a palette, pick the
  complement of a hue, order hues by value, or choose a scheme for a stated
  mood (unity → analogous/monochromatic; drama → complementary/triadic;
  soft/foggy → neutral).

## CODE

All code is in `color-theory-guide-tanya/color_demos.py` (Python 3 + Pillow,
no network). Run it from that directory:

```
python3 color_demos.py
```

It builds, from first principles (HSV → RGB), every figure the book teaches
and prints the numbers that verify the book's claims:

- `figures/wheel_12.png` — the 12-hue wheel.
- `figures/wheel_<scheme>.png` + `figures/scheme_<scheme>.png` — each of the
  five named schemes, as a ringed wheel and as swatches. The members
  reproduce the book's own examples exactly:
  complementary red/green; triadic red-orange/yellow-green/blue-violet;
  tetradic orange/blue/yellow-orange/blue-violet; analogous
  red-violet/red/red-orange; split-complementary red/yellow-green/blue-green.
- `figures/hsv_blue_grid.png` — one hue (blue) across saturation (columns)
  and value (rows): tints, shades, and tones in a single grid.
- `figures/value_grayscale.png` — the book's grayscale test: each hue above
  its luminance grey. Measured luminances: yellow 207, orange 188, green
  157, blue 117, red 76, violet 61 — yellow lightest, violet darkest, as
  the book says.
- `figures/warm_cool.png` — the wheel split into warm and cool halves.

Console-verified claims (run output):

```
complementary        ['red', 'green']
triadic              ['red-orange', 'yellow-green', 'blue-violet']
tetradic             ['orange', 'blue', 'yellow-orange', 'blue-violet']
analogous            ['red-violet', 'red', 'red-orange']
split-complementary  ['red', 'yellow-green', 'blue-green']
yellow luminance 207 ... violet luminance 61
red #FF0000 + cyan #00FFFF -> #7F7F7F (saturation 0.00 = neutral grey)
```

One honest modelling note, also printed by the script: the grey-out proof
above uses the additive (light) complement, red + cyan = exact grey. The
book's claim is about paint — RYB complements (red + green) greying each
other as pigment. The light-model mix is the computable analogue of
"opposites cancel", not a literal simulation of paint mixing.

## EXERCISES

1. Mix (on paper or in code) a 12-hue wheel from red, yellow, and blue
   only. Label every secondary and tertiary; check each sits between its
   two parents.
2. Reproduce the book's five scheme examples from memory, then verify them
   against `color_demos.py` output. Which scheme did you misremember, and
   why?
3. Take any photograph and sample five colors from it. Name each color's
   hue family, saturation (high/medium/low), and value (light/medium/dark)
   using Rule 14's three questions.
4. Build a triadic palette with a different dominant hue than the book's
   example (e.g. dominate with yellow-green instead of blue-violet).
   Render it with the script's `scheme_members("triadic", ...)` and judge
   whether the balance still works.
5. Make a grayscale chart of a 6-color palette of your choice (use the
   script's luminance formula). Reorder the palette from lightest to
   darkest value — does the order match what your eye expected?
6. Paint (or render) the same simple landscape twice: once in a warm
   palette, once in a cool palette. Which elements advance and which
   recede in each version?
7. Design a foggy-morning scene using only a neutral scheme. Then add one
   small saturated accent — where does the eye go, and why?
8. Take a complementary pair (orange/blue) and mix them in five steps from
   pure orange to pure blue (in code or paint). At which step does the
   mixture look most neutral?
9. Find a painting or poster you like. Identify its scheme (or combination
   of schemes) from the nine in this lesson and argue your identification
   from the hues actually present.
10. Exam drill: for each of these briefs, pick a scheme and justify it in
    one sentence — (a) a calm hospital waiting-room mural, (b) a loud
    street-food festival poster, (c) a luxury black-and-white brand mark
    with one accent color, (d) a misty mountain landscape.

## HONESTY NOTES

- **What was read:** the full body of the book, fetched from Scribd
  (browser.open, 2026-12-02): cover and title page, table of contents,
  the color-wheel section, primary/secondary/tertiary colors, all nine
  color schemes (complementary, triadic, tetradic, analogous,
  split-complementary, achromatic, monochromatic, analogous-complementary,
  neutral), the three color properties (hue, saturation, value), and the
  color-temperature section, through "The End". The book is a short
  exam-guide handout; the fetched text (696 lines) is its complete text.
- **What was NOT read:** nothing was skipped — there is no further content
  in this document beyond what is covered above. The fetch also surfaced a
  repeated boilerplate sidebar ("Presentations are communication tools…",
  "WHAT YOU NEED TO KNOW") that appears to be template filler from the
  document's slide-deck origin; it carries no color-theory content and was
  ignored.
- **What was verified by execution, not just by reading:** the scheme
  memberships (all five reproduce the book's examples exactly), the
  yellow-lightest / violet-darkest value ordering (luminances 207 → 61),
  and the "opposites cancel" claim in its additive form (red + cyan =
  #7F7F7F, saturation 0.00). The pigment-mixing claim (complements grey
  each other as paint) is the book's teaching, stated as such; the code
  demonstrates its light-model analogue and says so.
- **Model caveat:** the code renders the wheel in HSV (a light model),
  while the book teaches RYB pigment primaries. Hue names and wheel
  positions match the book; exact RGB hex values are illustrative, not
  paint swatches.
