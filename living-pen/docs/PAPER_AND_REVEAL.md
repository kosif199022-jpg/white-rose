# Paper surfaces and progressive strokes

The attachment review identified useful paper and progressive-stroke ideas in
the V2 prototype, staged marks in the Red Rose material, and the study
pack's recommendation to compare output with known conditions and to verify
every video frame. The implementation here is original and extends the
current renderer. It does not copy the archives, replace the existing package,
import external styles/runtimes, or claim V2's other advertised capabilities.

## Run

Open **مثال الورق والحبر** in Studio for an original floral demonstration.
The paper selector is saved in the project's scene JSON. In native API/CLI:

```sh
S=engine/living_pen/sample_paper_rose.json
PYTHONPATH=engine python engine/rose.py pen scene "$S" --frame 71 --out /tmp/pen-paper.png --approve-write
PYTHONPATH=engine python engine/rose.py pen scene "$S" --out /tmp/pen-paper.mp4 --approve-write
```

- Optional scene `paper`: `parchment`, `cold_press`, `washi`, `hot_press`, or
  `midnight_vellum`. No setting preserves the former renderer. An explicit
  scene background still determines the tint; the paper adds texture.
- Optional stroke `reveal: [start, end]` in frame indices. Invisible through
  `start`, fully revealed at `end`. Raster and geometry export share the
  same reveal, camera, motion and stroke identity. SVG/geometry JSON do not
  simulate paper texture or pigment, and an opening frame may have no paths.
- Paper's mobility map modifies the existing scalar pigment diffusion.
  Transfers between adjacent pixels are equal and opposite, with no flux at
  the edges. This preserves the scalar pigment sum, not physical fluid or
  spectral color. Presets are procedural approximations, not measured papers.
- The learning criterion for the included demo is simple: compare the same
  stroke and seed across two papers, compare frame 0, the middle, and the end,
  then verify full video decoding and the expected frame count.
