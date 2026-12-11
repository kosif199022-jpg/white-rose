# Transparent PixVec animation

```sh
python -m white_rose.pixvec_apng scene.json sprite.apng --scale 8
```

Use the PixVec compiler inputs: `title`, `layers`, `palette`, `duration_s`,
and `frames` (optionally `captions` and `min_merge_ratio`). The frame spans
must join without overlaps or gaps from zero to the declared duration, on
whole milliseconds in the compiled plan. Each frame uses its declared integer
offsets; the exporter does not interpolate. Offsets that clip pixels are
rejected. Opaque and translucent layers stack in their declared z order.

The new APNG loops, keeps alpha, and is enlarged by exact nearest-neighbor
replication only. Consecutive pixel-identical frames are stored as a single
longer hold. The CLI decodes the entire file and compares every RGBA frame
and delay before writing the destination. Existing files are never replaced.

No GIF conversion, audio, drawing editor, or external tool is included. The
preview accepts at most 16 layers, 60 declared frames and 128×128 grid cells,
with a combined output budget of 16 million pixels across frames.
