---
id: gold-amiri-title
title: Gold Amiri Title
category: faceless
genre: lyric-video
technique: dom
difficulty: 2
aspect: 9:16
duration_s: 8.0
narration: false
---

# Gold Amiri Title

## 1. One line
Gold Amiri title card: one gold keyword blooms inside a cream title over 8 seconds.

## 2. Fits which content
Fits:
- dua reels with one short line
- lyric videos with a single keyword per line
- title cards over a plain paper background
Does not fit:
- talking-head footage with a moving face

## 3. Content slots
| name | required | limits | type | example |
| --- | --- | --- | --- | --- |
| title | yes | ≤ 2 lines, ≤ 24 chars/line | text | يا رب |
| subtitle | no | ≤ 40 chars | text | دعاء الصباح |
| keyword | yes | 1 word | text | النور |

## 4. Visual style
Palette:
- `#C9A227` — gold (keyword)
- `#F5EBD7` — cream (paper)
- `#1A1A1A` — ink (title)
Font: Amiri Bold
Texture: paper grain at 2% opacity
Line: 2 px gold rule under the keyword
Light: soft top light, no hard shadow
Grain: 0.02
Depth: title floats 8 px over the paper

## 5. Layout
| zone | x% | y% | w% | h% |
| --- | --- | --- | --- | --- |
| title | 8 | 10 | 84 | 25 |
| subtitle | 12 | 38 | 76 | 8 |
| keyword | 30 | 55 | 40 | 12 |
Safe margins: top 5%, bottom 5%, left 5%, right 5%

## 6. Timeline
| second | what happens | element in | element out | easing | length_s | flags |
| --- | --- | --- | --- | --- | --- | --- |
| 0.0 | title scales in from 96% | title | — | ease-out cubic | 1.0 | hook |
| 1.0 | subtitle fades in | subtitle | — | ease-out | 1.0 | — |
| 4.0 | keyword turns gold and pulses | keyword | — | ease-in-out | 1.0 | climax |
| 7.0 | full title held for the end | — | — | linear | 1.0 | end_frame |

## 7. Motion rules
- A new element arrives at least every 3.0 s.
- Signature easing: ease-out cubic.
- Background motion: paper grain drifts slowly.
- Camera: static 9:16, no pan.
- Never stands still: grain and keyword shimmer move on every frame.

## 8. How to build in code
Parts:
- title: dom
- keyword: dom
- grain: canvas2d
Procedural texture tricks:
- paper grain: seeded value noise at 2% opacity
- gold shimmer: sine pulse on keyword opacity
Formulas:
- keyword scale = 1 + 0.06 * sin(2π t / 2)
- title y = 10% + 2% * ease_out(t)

## 9. Sound
Music: soft oud pad, −20 LUFS bed
SFX:
- paper rustle at 0.0 s
- soft chime at 4.0 s
Voice: none — on-screen text only

## 10. When content runs longer than 8 s
Repeat scenes:
- (none — not needed at 8.0 s)
Stays:
- title + keyword
Transitions:
- crossfade 0.3 s

## 11. Don'ts
- never put the keyword in a second colour
- never let the title exceed 2 lines
- never freeze the grain — a still frame is a broken frame
- never use a font without Arabic glyphs

## 12. Self-check
1. Does the gold keyword appear in the first 1 s?
2. Is the title 2 lines or fewer?
3. Does the grain move on every frame?
4. Is the keyword the only gold element?
5. Does the end frame hold the full title?
6. Is every letter inside the 5% safe margins?
