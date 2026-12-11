# Export a layered character pose

```sh
python -m white_rose.layerforge_export job.json pose.png --at 2
```

Use the usual `layerforge_compile` inputs in the job's `scene` object
(`title`, `layers`, `canvas`, `duration_s`, and optionally `parameters`,
`poses`, `captions`, `min_confidence`, `max_binding_px`). The job's `assets`
object maps every declared layer ID to one existing PNG path relative to the job.
Each still PNG must include alpha and precisely match the width and height of
its declared crop. The crop origin and global pivot are taken from the scene.
For example, a bbox `[12, 20, 64, 48]` takes a 64×48 PNG, not a canvas-size PNG.

The command samples the LayerForge pose, composites in ascending z-order and
exports a transparent PNG. It prints the input plan hash and output PNG hash.
Existing outputs are not replaced. Canvas sides are capped at 2048 pixels with
a combined preview budget of 48 million layer-pixels. These are composited
poses, not an automated layer splitter, Live2D mesh, video, or audio process.
