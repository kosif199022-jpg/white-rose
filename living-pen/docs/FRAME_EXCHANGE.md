# تبادل إطارات القلم الحي / Living Pen frame exchange

Red Rose's unified-scene approach is the source model: camera and rig transforms
are evaluated by the existing scene renderer before export. A single versioned
geometry packet feeds SVG, JavaScript Canvas, and Blender without running code
from the scene or copying its raster pixels.

```sh
S=engine/living_pen/sample_unified_scene.json
PYTHONPATH=engine python engine/rose.py pen frame-exchange "$S" --frame 12 --out /tmp/pen-frame.json --approve-write
PYTHONPATH=engine python engine/rose.py pen frame-exchange "$S" --frame 12 --out /tmp/pen-frame.svg --approve-write
PYTHONPATH=engine python engine/rose.py pen frame-exchange "$S" --frame 12 --out /tmp/pen-frame.html --approve-write
node engine/living_pen/workers/stroke-frame.cjs < /tmp/pen-frame.json
blender -b --factory-startup --disable-autoexec --python-exit-code 1 \
  --python engine/living_pen/workers/stroke-frame-blender.py -- /tmp/pen-frame.json /tmp/pen-frame.blend --approve-write
```

Open HTML in an ordinary browser offline. Node runs the same Canvas adapter
against a recording context; it does not emulate browser raster output.
Blender creates editable beveled curves, not Grease Pencil. Python SVG is
static and contains no links, scripts, fonts or external assets. The native
PNG/MP4 render remains the visual reference and is not replaced.

## Data contract

`living-pen.stroke-frame.v1` stores the frame index/rate, original canvas and
background, unique persistent stroke IDs, layer order, transformed centerline
points (integer millipixels; x right, y down), nominal round width, RGB,
opacity (thousandths) and original medium label. This deliberately approximates
the centerline with round strokes. Rain, moon glow, finishing and pigment
physics are not transported; the packet explicitly lists such limits. Blender
maps 100 px to one unit, flips y, carries color and alpha as material metadata,
and uses a plane with a slight depth offset per stroke, not 2D compositing.

## Engineering and drawing references

- Use the existing unified scene contract instead of cloning private jobs or
  assets. Keep current source, canonical renderer, and external interchange separate.
- For learning, turn construction, negative space, gesture and animation
  principles into original exercises with numeric checks and correction notes.
  The existing book/animation schools and curricula are the starting points;
  source references are not permission to include textbook images or texts.
- Use exported stills from two frames to inspect consistent stroke IDs,
  camera motion and pose measurements. Record raster-layer limitations rather
  than certifying visual parity from geometry alone.
- The existing language and graphics ledgers track candidate runtimes. A
  listed executable, compiled probe, and production contribution are
  different levels of evidence. This change adds Python exports, a Node/Canvas
  consumer and an optional Blender curve importer only. It does not qualify
  every language or any unrelated repository.
