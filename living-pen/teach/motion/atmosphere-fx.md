# Atmosphere, decor and visual effects drawn by code — lesson for the Living Pen

Field: the world *behind* and *around* the lyric. Rain, lamps, reflections, petals, dust, lanterns,
mashrabiya shadows, stars, watercolour, paper, grain, parallax depth, and a colour script that follows
the song's feeling over time. All recipes are numpy / PIL / OpenCV, 30 fps.

Demo (runs, checked by eye): `demos/atmosphere-fx/demo_atmosphere.py`
→ `rain_lyric_3s.mp4` (540×960, 90 frames), stills `rain_f05.png`, `rain_f45.png`, `rain_f80.png`,
`mashrabiya_dust.png`. Run: `/root/.dua-venv/bin/python -I demos/atmosphere-fx/demo_atmosphere.py`.

Honesty key used below:
- **[S]** = the source says this (quoted or paraphrased from a page I actually read).
- **[P]** = my own practice / numbers chosen and tested in the demo; not claimed by any source.

---

## 0. Sources actually read (and what could not be read)

| # | Source | URL | What I read |
|---|---|---|---|
| 1 | Better Posters review of Bruce Block, *The Visual Story* | https://betterposters.blogspot.com/2022/07/review-visual-story.html?m=0 | Contrast/affinity, the quote "Contrast increases visual intensity, but affinity decreases visual intensity", the seven components, rhythm = "how often something changes as you look across an image" |
| 2 | Inigo Quilez, "Better fog" | https://iquilezles.org/articles/fog/ | `fogAmount = 1.0 - exp(-t*b)`; sun-aware fog colour `mix(vec3(0.5,0.6,0.7), vec3(1.0,0.9,0.7), pow(sunAmount,8.0))`; separate extinction/inscattering per channel; height fog `(a/b)*exp(-ro.y*b)*(1.0-exp(-t*rd.y*b))/rd.y` |
| 3 | Inigo Quilez, "Soft shadows in raymarched SDFs" | https://iquilezles.org/articles/rmshadows/ | `res = min(res, k*h/t)`; k = 8 soft, 32, 128 sharp; k ≈ inverse of light size |
| 4 | Inigo Quilez, "2D distance functions" | https://iquilezles.org/articles/distfunctions2d/ | `sdCircle = length(p)-r`, `sdBox`, onion `abs(sdf)-r`, rounding `sdf-r`; sdStar / sdHexagram signatures |
| 5 | Shiffman, *The Nature of Code* ch. 0 Randomness | https://natureofcode.com/random/ | noise() returns 0..1; `t += 0.01`; bigger steps = rougher; 2D noise xoff/yoff += 0.01 per pixel |
| 6 | Shiffman, ch. 4 Particle Systems | https://natureofcode.com/particles/ | position/velocity/acceleration; lifespan 255 → −2.0 per frame, used as alpha; gravity (0, 0.1); applyForce divides by mass; emitter adds 1 particle per frame; remove dead iterating backwards |
| 7 | Shiffman, ch. 5 Autonomous Agents (flow field part; first 100k chars) | https://natureofcode.com/autonomous-agents/ | resolution 10; noise offsets +0.1; angle = map(noise, 0..1, 0..TWO_PI); noise favours angles near π so a 0..4π range is used; desired = field·maxspeed, steer = desired − velocity, limit maxforce |
| 8 | Animation Obsessive, "What Kazuo Oga Thinks About When He Thinks About Backgrounds" | https://animationobsessive.substack.com/p/what-kazuo-oga-thinks-about-when | ~21 Nicker poster colours; base coat (ji-nuri) on soaked paper before it dries ("30 minutes to 1 hour"); thin paint gives watercolour-like gradations; "He's not rendering everything. But he *is* rendering the little things"; seasons through small details; "Backgrounds don't express the artist's inner world" |
| 9 | /Film, "Lou Romano's Color Script for Pixar's Up" | https://www.slashfilm.com/503975/cool-stuff-lou-romanos-color-script-for-pixars-up/ | colour script = overview of colour keys showing colour arcs vs story; Up: Ellie brings colour, after her death life is dull, colour returns with memories and the journey; bright = adventure, dark = danger |
| 10 | Search summary of MoMA / CGW / Hyperallergic on Pixar colour scripts | https://www.moma.org/audio/playlist/192/2575 , https://hyperallergic.com/610771/the-art-of-pixar-chronicle-books/ | Eggleston started colour scripts on *Toy Story* as small pastel drawings of each scene's basic colour; Hyperallergic page read: scripts are "mapping out the emotional beats of each story in lush hues" |
| 11 | Wikipedia, Multiplane camera | https://en.wikipedia.org/wiki/Multiplane_camera | up to seven glass layers; "the further away from the camera, the slower the speed"; transparent areas show layers behind; opposite motion of fore/background reads as rotation; *The Old Mill* (1937) |
| 12 | greentec, "Rain drops" Shadertoy breakdown | https://greentec.github.io/rain-drops-en | per-cell grid, per-cell random, `fract(iTime*(d.b+.1)+d.g)` timing, fake refraction by sampling background at `uv - v.xy*.3` using a drop normal, background blurred by mip bias 1.5 |
| 13 | Eric Broug — search results: Broug's talk captions (amara) and book contents | https://amara.org/subtitles/i8dRY4NeYP4I/ , https://www.thamesandhudson.com/products/islamic-geometric-design | (through search snippets only) every pattern is built on a grid of construction lines; 8-fold starts from a circle in a square divided into eight; 4-fold → square grid, 6-fold → hexagonal grid |

**Could not read:** Bruce Block's book text itself (O'Reilly chapter pages returned 403; only the review and
publisher blurbs were readable — no intensity-graph details are claimed). Broug's talk transcript (amara 403) and
his book — only search snippets. Ralph Eggleston interview transcript (not opened). Kazuo Oga Japanese interviews (not opened).
"Heartfelt" by BigWings (Shadertoy ltffzl) code was not opened, only named in search results. No archive.org full texts were found for these titles.

---

## 1. The rules (each = idea · source · numbers @30 fps · code)

### R1 — Contrast raises intensity, affinity lowers it: map it to the song's energy
- **Idea [S1]:** "Contrast increases visual intensity, but affinity decreases visual intensity." Components: space, line, shape, tone, colour, movement, rhythm.
- **Numbers [P]:** keep a per-section `intensity ∈ [0,1]` from the song (verse 0.3, pre-chorus 0.55, chorus 0.9, bridge 0.2).
  Drive *several* components from it at once: tone range (`black_point = 40 − 35·I`, `white_point = 200 + 55·I`), saturation ×(0.6+0.6·I),
  camera/particle speed ×(0.5+1.5·I), cut/beat rhythm (accent every 2 beats at I>0.7, every 8 beats at I<0.3).
- **Code:** `img = (img - bp) / (wp - bp) * 255` per section, blended over 15 frames at section edges.
- **Arabic lyric note:** the chorus word gets the *only* full-white tone in frame; everything else stays ≤ 220 so the lyric is the maximum-contrast element.

### R2 — Rhythm of the frame = how often things change across it
- **Idea [S1]:** rhythm is "how often something changes as you look across an image".
- **Numbers [P]:** calm verse: ≤ 5 strong vertical breaks across a 1080-wide frame (window bars, lamp posts). Chorus: 12–20 (rain streaks, lattice bars, bokeh). Use the same count for the time rhythm (events per bar of music).
- **Code:** set the mashrabiya `cell` size from the section: `cell = 1080 / breaks`.

### R3 — Colour script: one palette keyframe per emotional beat, blended through the song (demo ✔)
- **Idea [S9, S10]:** a colour script shows how colour arcs relate to the story; in *Up* colour arrives with Ellie, drains after her death, returns with memories and the journey; bright = adventure, dark = danger. Eggleston did small pastel thumbnails of each scene's basic colour.
- **Numbers [P]:** before rendering, write one row per lyric section: `(frame, sky_top, sky_bottom, fog, key_light, intensity)`. Blend between rows with smoothstep over **≥ 30 frames** (1 s) for moods, **6–10 frames** only on a hard musical hit. Hue shift between neighbouring sections ≤ 40°; reserve the biggest jump (cold→warm, ~180°) for the turn of the song.
- **Code (demo `SCRIPT`, `palette(f)`):** list of keyframes, `k = smoothstep(f0, f1, f)`, lerp each colour. Demo goes longing blue (12,18,38) → hope mauve/amber (40,22,48)/(150,86,70) in 90 frames; the stills `rain_f05` vs `rain_f80` show it.
- **Thumbnail check [P]:** render every 15th frame at 64×114 into one strip (`np.hstack`) and look at it as a colour script before the full render.

### R4 — Multiplane parallax: farther layer = slower (demo ✔)
- **Idea [S11]:** up to seven glass layers; "the further away from the camera, the slower the speed"; transparent areas let layers behind show; opposite motion of foreground and background reads as rotation.
- **Numbers [P]:** 3–7 layers. Speed factor `s = 1/d` normalised so the nearest layer = 1.0; demo uses sky 0, far 0.15, mid 0.35, near 0.70, bokeh 1.0. Camera pan 40–80 px per 3 s on a 540-wide frame (≈ 1.5–3 % of width per second) with ease-in-out, so it reads as breathing, not travelling.
- **Code:** each layer is an RGBA strip wider than the frame by `pan·s + margin`; `layer[:, off:off+W]`, `off = int(cam*s)`.
- **Rotation trick [S11]:** to "orbit" a singer silhouette, move foreground +x and background −x at the same time.

### R5 — Exponential fog per layer, coloured by the light (demo ✔)
- **Idea [S2]:** `fogAmount = 1 − exp(−t·b)`; mix(col, fogColor, fogAmount). Make fog colour depend on the light: `mix(blue(0.5,0.6,0.7), yellow(1.0,0.9,0.7), pow(sunAmount, 8))`. Per-channel extinction/inscattering gives tinted depth. Height fog: density `a·e^(−b·y)` has a closed form.
- **Numbers [P]:** depth units: far 9, mid 5, near 2.2, `b = 0.22` → fog 0.86 / 0.67 / 0.38. In 2D, `sunAmount = clamp(1 − dist(pixel, lamp)/(0.9·H), 0, 1)`, exponent **8** from the source.
- **Code:** see `background()` in the demo: `fog = 1 - exp(-d*0.22)`, `fogcol = fog_c*(1-sun) + lamp*0.9*sun`.
- **Height fog for a street [S2 formula, P use]:** ground mist: `fog_y = (a/b)·exp(−b·(H−y)/H)` with a = 0.8, b = 4 → thick at the pavement, gone by mid-frame.

### R6 — Bokeh lamps: SDF discs, soft edge, additive, nearest layer (demo ✔)
- **Idea [S4 for sdCircle]:** `d = length(p) − r`; any outline is `abs(d) − w` (onion).
- **Numbers [P]:** radius 14–46 px at 540 wide (≈ 2.5–8.5 % of width), opacity 0.25–0.7, edge feather ±2 px, rim boost 0.5 (`exp(−(d+1.5)²/4)`). Add (screen) them, never alpha-over. 20–30 discs; drift with the nearest parallax speed. For hexagonal "lens" bokeh, replace sdCircle by a hexagon SDF.
- **Code:** `disc = 1 − smoothstep(−2, 2, d)`; `img += a*(0.6*disc + rim)*lamp_rgb`.

### R7 — Rain on glass: the glass is sharp, the world is not; drops refract the world (demo ✔)
- **Idea [S12]:** cells with random per-cell values; time ramp `fract(time·speed + phase)` so each drop has its own cycle; fake refraction by reading the background at `uv − normal.xy·0.3`; background blurred (mip bias 1.5) while drops show a sharper sample.
- **Numbers [P]:** background blur σ = 9 px (540 wide), sample inside drops from σ = 2 px version; refraction offset 14 px × height-field gradient; 200–300 static beads r = 2–6 px, 6–10 sliding drops r = 7–13 px, slide speed 0.25–0.6 screen heights per second, side wobble 6 px·sin(0.02·y); trail = 8 beads behind each slider, radius shrinking from 0.28·r. Dark rim ×0.65 and a specular dot on the up-left normal.
- **Code:** `h = max(dome_i)`, `gx, gy = Sobel(h)`, `cv2.remap(bg_sharp, x − gx·k, y − gy·k)`, blend by `smoothstep(0.02, 0.15, h)`.
- **Lyric pairing:** text sits *on* the glass plane (sharp), so it shares the drops' focus; never put the lyric in the blurred street.

### R8 — Wet street reflections under a warm lamp [P, built on R5/R6]
- **Recipe:** mirror the layer above the kerb line (`np.flipud`), squash vertically ×0.6, blur vertically more than horizontally (`cv2.GaussianBlur(..., (1, 31))` or σx = 2, σy = 12), multiply by 0.45, then break it with horizontal ripple: `x += 3·sin(0.18·y + 0.25·f)` via `cv2.remap`. Lamps become long vertical streaks — that is the "wet" read.
- **Puddle mask:** threshold value noise (R10) at 0.55 → reflection only inside puddles, plain asphalt outside.

### R9 — Particles with a life: petals, rain streaks, embers, lantern sparks
- **Idea [S6]:** each particle = position, velocity, acceleration; forces are added to acceleration after dividing by mass; lifespan starts at 255 and drops 2.0 per frame and is used as alpha; emitter adds a particle every frame; dead particles removed iterating backwards.
- **Numbers @30 fps [S6 base, P per effect]:** lifespan 255/2 = 127 frames ≈ 4.2 s.
  - Petals: gravity (0, 0.03) px/f², mass 1–3, wind from noise (R10), spin 1–4°/frame, flip by scaling the x-axis with `cos(phase)` to fake 3D; 40–80 petals on screen.
  - Rain streaks: gravity 0 but initial velocity 28–40 px/f, draw as a 1 px line of length = velocity, alpha 0.15–0.35, angle 8–12° from wind.
  - Embers/lantern sparks: gravity (0, −0.05) (they rise), lifespan −4 per frame (≈ 2 s), additive colour (255,170,80).
- **Code:** vectorise: arrays `pos (N,2)`, `vel (N,2)`; `vel += acc; pos += vel; life -= 2; keep = life > 0`.

### R10 — Noise for wind, drift and organic edges
- **Idea [S5]:** noise returns 0..1; stepping time by 0.01 gives smooth change; bigger steps give rougher motion; for 2D fields step xoff/yoff by 0.01 per pixel.
- **Numbers [P from S5]:** time step 0.005–0.01 per frame for slow sway (petals, lantern swing), 0.03–0.05 for nervous flicker (candle, neon). Spatial step 0.01/px for big soft fields, 0.05/px for paper grain.
- **Code (no library):** fBm value noise = sum of 4 octaves of random grids resized with `cv2.INTER_CUBIC` (`value_noise()` in the demo). For time, sample a 3rd axis by blending two noise frames: `n = (1−u)·N_k + u·N_{k+1}`.

### R11 — Flow fields steer dust, smoke and petals into currents
- **Idea [S7]:** a grid of vectors (resolution 10); angle = noise mapped to 0..2π (Shiffman notes noise clusters near π, so map to 0..4π for an even spread); agent: `desired = field·maxspeed`, `steer = desired − velocity`, limited to `maxforce`.
- **Numbers [P]:** resolution 10 px at 540 wide (20 at 1080); maxspeed 0.6–1.5 px/f for dust, 2–3 for petals in a chorus gust; maxforce 0.05–0.1.
- **Code:** `ang = noise_grid*4π`; `fx, fy = cos, sin`; per particle `d = field[iy, ix]*maxspeed; steer = clip(d − v, maxforce)`.
- Demo uses one flow-field displacement step (25 px along the noise angle) to scatter the dust motes.

### R12 — Mashrabiya shadow: 8-fold star lattice as SDF, penumbra widens with distance (demo ✔)
- **Idea [S13]:** every Islamic geometric pattern is built from a grid of construction lines; 8-fold starts from a circle in a square divided into eight; 4-fold lives on a square grid, 6-fold on a hexagonal grid. **[S4]** box SDF, onion `abs(d) − w` turns a filled shape into a bar. **[S3]** shadow softness grows with how far the ray travels (`k·h/t`) and with the size of the light (k ≈ 1/size; 8 soft … 128 sharp).
- **Numbers [P]:** 8-fold star = `min(sdBox(p, 0.25·cell), sdBox(rot45(p), 0.25·cell))`; second star family on cell corners at 0.17·cell for the interlace. Bar width = cell/9 to cell/10. Project with `cv2.warpPerspective`. Penumbra: blur σ 1.2 px near the window → σ 6 px at the far end (smoothstep on distance). Sun colour (255,196,120) on a wall (58,40,34).
- **Motion [P]:** slide the warp destination 1–2 px per second (the sun moves) and breathe the blur ±0.5 px — the shadow is alive but never distracts from the lyric.
- **Decor use:** same SDF drawn as a gold line pattern (onion width 1.5 px, alpha 0.25) as a frame border for the chorus card; reveal it by growing the onion width from 0 over 18 frames.

### R13 — Dust in a light beam: visible only inside the beam (demo ✔)
- **Idea [P using S6/S7 tools]:** dust is lit, not drawn: particle brightness = beam mask at its position. Beam volume = convex hull of the window quad and the lit floor patch, blurred σ 25 px, fading with distance from the window (`exp(−r/1400)`), weaker where it lands (×(1−0.6·patch)).
- **Numbers [P]:** 600–900 motes per 540×960, radius 1–2 px, drift 0.2–0.6 px/f by flow field, brightness ×3.5 then clamp; beam itself adds 0.22 of the light colour.

### R14 — Lanterns (fanous) and their light
- **Recipe [P on S2/S4/S6/S10]:** body = SDF shapes (box + triangle cap + onion frame for the coloured-glass panes); light = additive radial `exp(−d²/(2σ²))`, σ = 1.5× lantern width; flicker = 1 + 0.06·(noise(t·0.04) − 0.5); swing = 4°·sin(2π·f/75) (2.5 s period) with the pivot on the chain; rope sways with half the angle and a 6-frame lag. Use fog colour (R5) around each lantern so far lanterns are smaller, dimmer and bluer.

### R15 — Starfield in layers
- **Recipe [P on S11]:** 3 star layers: 600 tiny (0.5–1 px, alpha 0.3), 150 small (1–1.5 px), 25 bright with a 4-point glint (two thin crossed lines, length 6–10 px). Parallax 0.05/0.1/0.2. Twinkle: alpha × (0.75 + 0.25·sin(2π f/period + φ)), period 45–120 frames, random φ — never all in phase. Milky-way band = value noise stretched 4:1 along a diagonal, alpha 0.12.

### R16 — Film grain, vignette and light leaks (demo ✔ grain/vignette)
- **Recipe [P]:** grain: Gaussian σ = 4–6 (8-bit) generated at half resolution and upscaled → 2 px clumps; **new grain every frame** (static grain looks like dirt). Vignette: multiply by `1 − 0.55·smoothstep(0.35, 1.0, r)`. Light leak: a big blurred blob (σ = 0.25·W) of (255,120,60) added at 0.25–0.4, entering from one edge over 8–12 frames and leaving over 20; only on transitions or chorus hits.
- Keep the lyric *above* the grain contrast: grain σ ≤ 6 so letter edges stay clean on a phone.

### R17 — Watercolour bleed reveal and paper/ink texture
- **Idea [S8]:** Ghibli backgrounds laid a base coat on wet paper before it dried, thin paint gives transparent watercolour-like gradations; detail is spent on "the little things", not everything.
- **Recipe [P]:** reveal mask `M = (dist_from_seed + 60·(noise − 0.5)) < R(t)`, `R(t)` grows with ease-out over 20–30 frames; soften with σ 3 px; edge darkening (pigment pooling) = `clip(M − blur(M, 6), 0, 1)·0.35` multiplied into the pigment; granulation = high-frequency noise (step 0.05/px) × 0.08. Paper: low-frequency noise ±6 % brightness + fibres (200 thin lines, alpha 0.03). Ink lines: multiply, never screen.
- **Oga rule applied [S8 → P]:** spend detail on 3–5 small things near the lyric (a leaf, a wet tile, a lit window) and keep the rest as broad wash.

### R18 — Arabic lyric over atmosphere: whole words, right-to-left wipe (demo ✔)
- **Rule (task constraint):** never split a word into letters (joining breaks). Each word is shaped as a whole with raqm (`direction="rtl", language="ar"`), placed from the right in logical order, and revealed by a feathered mask that moves right → left.
- **Numbers [P]:** wipe 12 frames, ease-out-cubic, feather 36 px; word onset = the sung syllable onset (from the word timing file) minus 2 frames; line width ≤ 86 % of frame; line height 1.35×font size; contrast pad = blurred alpha (σ 7) at 0.75 darkness under the letters + soft glow (σ 3, 0.35) in the ink colour; ink (255,236,205) warms with the colour script.
- **Code:** `text_over()` in the demo.

### R19 — The atmosphere obeys the song's time
- **Rule [P]:** every effect has one parameter bound to the audio: rain density to section intensity (R1), lamp flicker to vocal energy, petal gusts on downbeats (spawn 10–20 extra petals on the beat frame), light leaks only on section changes, colour-script keys on lyric section boundaries. Nothing big happens on a frame where no musical event happens.

### R20 — Decor serves the setting, not the painter
- **Idea [S8]:** Oga: "Backgrounds don't express the artist's inner world"; aim is to "do justice to the actual setting"; seasons shown through subtle details.
- **Rule [P]:** pick the place from the lyric (rain at a window, Cairo street at night, a rooftop under stars, a room with a mashrabiya) and let 2–3 concrete details carry the place and the season; never more than one hero effect per section.

---

## 2. Recipe index (what to call for each atmosphere)

| Atmosphere | Rules | Hero parameter tied to song |
|---|---|---|
| Rain on glass with bokeh | R6, R7, R4, R16 | rain density ← intensity |
| Warm lamp + wet street | R5, R6, R8, R9 (rain streaks) | reflection ripple speed ← tempo |
| Drifting petals | R9, R10, R11 | gusts on downbeats |
| Dust in light beams | R12/R13, R11 | beam brightness ← vocal energy |
| Lanterns | R14, R5, R9 (sparks) | swing period = 2 bars |
| Mashrabiya shadows | R12, R3 | sun slide during held notes |
| Starfield | R15, R4 | twinkle rate ← intensity |
| Watercolour reveal | R17 | reveal on the line's first word |
| Paper & ink | R17, R16 | — (texture constant) |
| Grain & light leaks | R16 | leaks on section change |
| Parallax depth | R4, R5 | pan speed ← intensity |
| Colour script | R3, R1 | keys on lyric sections |

## 3. Demo check (looked at with the Read tool)
- `rain_f05.png` → `rain_f80.png`: sky and fog move from cold blue to warm mauve (R3); skyline layers drift at different speeds (R4); far layers are foggier and warmer near the lamp (R5); street is blurred, beads and sliding drops are sharp with highlights and dark rims and show the sharper street inside them (R7); Arabic words appear whole, one by one, wiped right → left, readable over the bokeh (R18).
- `mashrabiya_dust.png`: interlaced 8-fold stars in perspective, crisp near the window and softer far away (R12), dust only inside the beam (R13), grain + vignette (R16).
- Known limits: 540×960 for speed (scale all px numbers ×2 for 1080×1920); bokeh discs could be brighter in a final; the beam is a 2D hull, not a volumetric raymarch.

---

## Verified / Unsupported (critic pass, 2026-12-06 — see CRITIC.md)
- **Verified:** Block/Better Posters contrast–affinity and rhythm quotes; Quilez fog formulas (incl. `pow(sunAmount,8)` and height fog); multiplane "up to seven", slower-when-farther, opposite motion = rotation; Nature of Code lifespan 255/−2, gravity (0,0.1), backward removal, flow-field resolution 10, +0.1, 4π; greentec `fract(...)`, `uv - v.xy*.3`, mip bias 1.5; Oga quotes and numbers; Hyperallergic "emotional beats". Demo re-run: OK (mp4 + 4 PNGs).
- **Weak (not re-verifiable from a read page):** Eggleston pastel thumbnails (search summary of MoMA); Broug grid facts (search snippets).
- **Unsupported:** none of the [S] claims checked; all numbers marked [P] are correctly labelled as own practice.
- **Joining:** R18 safe (whole raqm words, mask wipe). Add a printed contrast number for the lyric like arabic-motion R10.
