# Wave-3 Discovery Scout — Programming Graphics / Creative Coding on Scribd

- **Scout date:** 2026-12-02
- **Scope:** computer graphics textbooks, Processing / p5.js, OpenGL, shaders, generative art, creative coding, data visualization, game graphics, WebGL, canvas/SVG programming.
- **Method:** 8 site-restricted `browser.search` queries (`site:scribd.com/document` + topic terms), then each candidate document page opened with `browser.open` **sequentially with ~10 s pauses** between opens (one pause call failed with a session-metadata timeout; the run continued after the wall-clock gap — no rate-limit or block was hit at any point). All page fetches were fresh crawls dated 2026-12-02.
- **Verdict scale:** READABLE = real instructional text/code in the fetch (line count = total lines of fetched page text) · PARTIAL = only front matter / contents / index in the fetch, body not confirmed · METADATA-ONLY = title/description only · NOT FOUND = page missing.
- **Skip-list check:** none of the 16 verified candidates overlaps the waves 1–3 taught/assigned list.

## Counts

| Outcome | Count |
|---|---|
| Candidates verified by opening the page | **16** |
| READABLE | **14** |
| PARTIAL (contents/index only in fetch) | **2** |
| METADATA-ONLY | 0 |
| NOT FOUND | 0 |
| Target (≥ 12 verified) | ✅ exceeded |

## Ranked table

| # | Title | Author(s) | Scribd URL | Verdict | Approx. lines | Teaching notes |
|---|---|---|---|---|---|---|
| 1 | Introduction to Computer Graphics: A Practical Learning Approach (CRC Press, 2015) | Fabio Ganovelli, Massimiliano Corsini, Sumanta Pattanaik, Marco Di Benedetto | https://www.scribd.com/document/391257291/Introduction-to-Computer-Graphics-A-Practical-Learning-Approach | READABLE | ~26,508 | **Best single textbook for the Pen.** Modern, WebGL-based, code throughout: color/HVS, rasterization vs ray tracing, meshes, transforms/quaternions, pipeline, shading, NVMC framework with a running client project. Directly maps to the Living Pen drawing engine. |
| 2 | 3D Computer Graphics, 3rd ed. (Addison-Wesley, 2000) | Alan Watt | https://www.scribd.com/doc/269170952/3D-Computer-Graphics-Alan-Watt-3th-Edition-Selected-Chapters | READABLE | ~19,387 | Deep theory: math foundations, Bézier/B-spline/NURBS, pipeline, Gouraud/Phong, BRDF, texture/bump/environment mapping, shadows, radiosity, ray/path tracing, animation. OCR is noisy in places (scanned). |
| 3 | How to Design 3D Games with Web Technology — Book 01: Three.js, HTML5 and WebGL (2017) | Jordi Josa | https://www.scribd.com/document/486546817/How-to-design-3D-games-with-web-technolology-book-01-Three-js-HTML5-and-WebGL-PDFDrive | READABLE | ~9,800 | Practical WebGL/Three.js: scenes, geometries, materials, lights/shadows, loaders, skybox, fog, first-person controls, raycasting, gamepad, webcam control — while building an RPG ("The Five Planets"). Most directly buildable graphics code in the set. |
| 4 | Creative Coding for Beginners | (author not stated in fetch; "Make Your Own Algorithmic Art") | https://www.scribd.com/document/482628394/Creative-Coding-for-beginners | READABLE | ~6,269 | Gentle p5.js course: shapes, coordinates, random, variables, functions, loops, colour, noise, circles, classes/objects. Short projects with "try it yourself" challenges. Ideal beginner creative-coding lesson source. |
| 5 | Processing — Generative Design Tutorial (2016) | Manuel Kretzer | https://www.scribd.com/document/508919875/tutorial-04-processing-introduction2 | READABLE | ~1,185 | Compact generative-art patterns with code: circle/square grids, birds nest, network, wiggle lines, noise spiral, polygon scribble. Draws on Shiffman, Pearson, Reas & Fry. High rule-density per page for the Pen. |
| 6 | Computer Graphics: Principles and Practice in C, 2nd ed. (1996) | James D. Foley, Andries van Dam, Steven K. Feiner, John F. Hughes | https://www.scribd.com/document/600752688/Computer-Graphics-Principles-and-Practice-in-C-Etc-Z-lib-org | READABLE | ~2,631 (1,250 pp) | The canonical reference: SRGP, SPHIGS, scan conversion, clipping, splines, illumination, ray tracing, radiosity, NURBS, fractals, particle systems, animation. Older (C/PHIGS-era) so less directly applicable to modern WebGL, but unmatched breadth. Fetch line count is low relative to page count — reader should confirm body depth in the Scribd reader. |
| 7 | GPU Pro 7: Advanced Rendering Techniques (CRC Press, 2016) | Wolfgang Engel (ed.), 30+ contributors | https://www.scribd.com/document/647555867/bc77afac-6a0d-4863-80c5-0ea339ea8f4e | READABLE | ~18,816 | Expert-level game rendering: deferred snow deformation, Catmull-Clark subdivision, clustered shading, volumetric cloudscapes, virtual textures, mobile PBR deferred shading, cinematic particles, BC6H compression. Advanced follow-up, not a first lesson. |
| 8 | Creative Coding v4 (LMU Munich class book, 2020 ed.) | Beat Rossmy, Albrecht Schmidt | https://www.scribd.com/document/707192180/Creative-Coding-v4 | READABLE | ~909 | Short course book (29 pp): random Mondrian, pixel art/pointillism, virtual brushes, lines, fractals/recursion, input/output. Real Processing code + tasks. Thin but very teachable. |
| 9 | Introduction to P5.js Workshop Guide (Univ. of Twente, Creative Technology) | (workshop manual; author not stated in fetch) | https://www.scribd.com/document/544661043/P5-Manual | READABLE | ~2,059 | p5.js from zero: editor, setup/draw, shapes, colour, loops, variables, random, functions, arrays, objects, events, text, images, sound — taught by building a reaction game. Good p5.js companion to #4. |
| 10 | WebGL Tutorial (Tutorials Point, 2015) | Tutorials Point | https://www.scribd.com/document/398061880/Webgl-Tutorial | READABLE | ~1,200 | Step-by-step WebGL: canvas/context, buffers, shaders, attributes, drawArrays/drawElements, points/triangles/quads, colours, transforms. Elementary but complete with worked examples. |
| 11 | Intro to OpenGL, GLSL, and WebGL (course slides) | (course deck; adapted from Ed Angel / Dave Shreiner SIGGRAPH slides) | https://www.scribd.com/document/382234233/Opengl-intro-5542-new-pdf | READABLE | ~929 | Slide deck with full code: pipeline evolution (fixed-function → programmable), GLSL vertex/fragment shaders, VBOs, shader setup. Best shader primer in the set; pair with #10. |
| 12 | Real-Time Rendering: Computer Graphics with Control Engineering (CRC Press, 2014) | Gabriyel Wong, Jianliang Wang | https://www.scribd.com/document/466112061/9781315215853-preview | READABLE | ~2,377 | Niche angle: rendering-time modelling/control (linear/non-linear models, PID control, neural/fuzzy models). NOT the Akenine-Möller "Real-Time Rendering". Useful only for the Pen's performance/adaptive-rendering thinking. |
| 13 | Mastering D3.js Data Visualization — Lecture 12 | (lecture deck; author not stated in fetch) | https://www.scribd.com/document/365503684/Lecture-12-D3 | READABLE | ~290 | 30-slide deck: D3 = data-driven documents, DOM → SVG binding, scales, transitions, replicate-an-example workflow. Thin; only data-viz candidate verified readable. |
| 14 | Understanding Generative Art (Wikipedia-style article) | (article compilation) | https://www.scribd.com/document/121065935/Generative-Art | READABLE | ~306 | Theory only, no code: definitions, history (Nees, Nake, LeWitt, Cohen/AARON, Sims, Draves), ordered/disordered/complex systems, Galanter's complexity theory, L-systems, cellular automata, swarm behaviour. Good concepts lesson, not a coding lesson. |
| 15 | Processing: A Programming Handbook for Visual Designers and Artists (MIT Press, 2007) | Casey Reas, Ben Fry | https://www.scribd.com/document/435773735/Processing-Contents-070603-pdf | PARTIAL | ~1,712 | Fetch contains only front matter + the full detailed contents (700+ pp book: shape, colour, image, typography, motion, simulation, 3D, vision, sound...). Body chapters NOT confirmed in this fetch — the assigned reader must open it in the Scribd reader and confirm body text before teaching from it. |
| 16 | OpenGL Programming Guide (Wikibooks) | Wikibooks contributors | http://scribd.com/document/725137606/OpenGL-Programming-Wikibooks-open-books-for-an-open-world | PARTIAL | ~660 | Fetch is the wikibook's contents/index page only (basics/lighting/scientific/post-processing arcs, mini-portal, Glescraft, legacy 1.x). The actual tutorial chapters live on linked Wikibooks pages, not in this Scribd doc. Use as a map, not a lesson source. |

## Best 5 to assign first

1. **Ganovelli et al. — Introduction to Computer Graphics: A Practical Learning Approach** — the core graphics textbook; modern WebGL pipeline + code; highest line count; maps straight onto the Living Pen engine.
2. **Alan Watt — 3D Computer Graphics** — the theory depth (curves/surfaces, BRDF, global illumination, shadows) that #1 moves through quickly.
3. **Jordi Josa — How to Design 3D Games with Web Technology, Book 01 (Three.js)** — the practical build: real Three.js/WebGL game code the Pen can execute and learn from.
4. **Creative Coding for Beginners (p5.js)** — the gentle creative-coding on-ramp; short projects, immediate visual results.
5. **Manuel Kretzer — Generative Design in Processing** — compact generative-art pattern library (grids, noise, networks, scribbles) the Pen can turn into drawing rules fast.

Suggested order: 4 → 5 (creative coding fluency) → 1 → 2 (graphics foundations) → 3 (applied WebGL/game) — or run 1 and 4 in parallel since they serve different tracks (engine theory vs creative coding).

## Also found in search (snippet only — NOT opened, not counted above)

- Computer Graphics — Atul P. Godse & Deepali A. Godse (Technical Publications, 2008/09): https://www.scribd.com/document/936303864/Computer-Graphics-Godse-Mrs-Deepali-a-Godse-Mr-Atul-P-2008-01-01-Technical-Publications-9788184313352-41bf6375fd0166b99d5829997320 — snippet shows long OCR text (syllabus-style textbook).
- Computer Graphics & Image Processing — Bindiya Patel (Biyani's Think Tank, 2009): https://www.scribd.com/document/245894293/Computer-Graphics-Image-Processing — snippet shows full notes text.
- GLSL Shader Programming Tutorial — Daniel Wesslén & Stefan Seipel (14 pp, per-pixel lighting, Mandelbrot, volume rendering): https://www.scribd.com/document/261522047/GLSL-tutorial-9-shader-introduction
- OpenGL Shader Fundamentals Overview: https://www.scribd.com/document/560794982/Shader-Fundamentals
- Introduction to Modern OpenGL (Ed Angel / Dave Shreiner slides): https://www.scribd.com/document/267980786/OpenGL
- p5.js DOM Integration Guide (CS106 slides): https://www.scribd.com/document/544661044/05JavaScript-p5-and-the-DOM
- p5.js 3D Menger Sponge Example (WEBGL shapes workbook): https://www.scribd.com/document/544661034/Coding-3-d-Shapes
- Creative Coding on the Web in P5.js (thesis): https://www.scribd.com/document/544661069/Creative-Coding-on-the-Web-in-P5-js
- Generative Art with Processing and p5.js (design report, Taylor's University, 2016): https://www.scribd.com/document/544661059/Generative-Art-with-Processing-and-P5js
- Exercise 11 — D3 Bar Chart (hands-on D3 + SVG + local server): https://www.scribd.com/document/838256659/Exercise-11-D3-Bar-Chart
- Understanding D3.js Basics and Syntax: https://www.scribd.com/document/468422445/Must-know-in-D3js-rtf
- Interactive Data Visualization slides (D3, Plotly, ParaView): https://www.scribd.com/document/753614581/5-Interactive-Visualization
- EECS 351-1 Intro to Computer Graphics course page (Northwestern; cites WebGL Programming Guide + Lengyel math book): https://www.scribd.com/document/379809921/EECS-351-1-Intro-to-Computer-Graphics-Electrical-Engineering-Computer-Science-Northwestern-Engineering

## Gaps — not found as readable full text on Scribd in this sweep

- **Learning Processing (Daniel Shiffman)** and **The Nature of Code (Shiffman)** — no full-text Scribd copy surfaced; only excerpts inside Kretzer (#5) and the Reas & Fry contents (#15). Highest-value missing creative-coding books.
- **Generative Art (Matt Pearson, 2011)** and **Generative Design (Benedikt Gross et al.)** — no full book found; only the theory article (#14) and a student design report (above).
- **The Book of Shaders / LearnOpenGL (Joey de Vries) / WebGL Programming Guide (Matsuda & Lea)** — no full text; only short shader decks and tutorials (#10, #11, GLSL tutorial above).
- **Real-Time Rendering (Akenine-Möller et al.)** — only Wong & Wang's same-titled control-engineering book (#12) exists on Scribd.
- **Fundamentals of Computer Graphics (Marschner/Shirley)** and **Interactive Computer Graphics (Edward Angel)** — named in course syllabi but no readable Scribd copy found.
- **Data visualization books** (e.g. Murray, Interactive Data Visualization for the Web) — only thin slide decks (#13 and D3 items above); no full D3/dataviz book verified.
- **Canvas/SVG programming books** (e.g. HTML5 Canvas, SVG Essentials) — nothing surfaced; SVG appears only inside D3 material.
- **Game-graphics math** (e.g. Lengyel, Mathematics for 3D Game Programming and Computer Graphics) — cited in a course page, no copy found.
- **Game-engine / Unity-Unreal graphics programming books** — nothing in scope surfaced beyond GPU Pro 7 (#7) and Josa (#3).

## Notes for the teaching coordinator

- The two PARTIAL items (#15 Reas & Fry, #16 Wikibooks OpenGL) need a reader-side check in the Scribd reader before assignment; the fetch may under-represent them (Foley's fetch line count also looks low vs its 1,250 pages — same caveat).
- Most books here are scanned PDFs with noisy OCR (Watt, Foley); the reader should expect garbled characters in formulas/code and cross-check against the rendered pages.
- No Scribd 429/blocks encountered during this sweep; every opened page returned a fresh crawl.
- Suggested follow-up scout: internal Scribd search (signed-in reader) for "Learning Processing", "Nature of Code", "Generative Design", "Book of Shaders", "Learn OpenGL" — general web search does not index Scribd well, so these may exist but be invisible to `site:` queries.
