# Draw timed ink on a moving picture

Set `stroke_overlay` to a local JSON path on a production `clip` shot:

```json
{"kind":"clip","source":"plate.mp4","frames":96,"stroke_overlay":"ink.json"}
```

The JSON uses the same `strokes`, `source`, `params` and `ink` fields as
[TIMED-PRESSURE-INK.md](TIMED-PRESSURE-INK.md), but not `paper`: the
background stays transparent. Coordinates and timing are shot-local. Use
12–96 frames and a square-pixel plate already matching the project canvas.
The shot must have fixed timing and cannot use other picture overlays,
reframing, point-of-view masks or handheld effects. Grade and edit cuts
still work on the composited picture. Ink remains screen-fixed; this does
not track objects or reconstruct handwriting from an image.

Both this and plain clip shots take their soundtrack from the project's
independent `sound` setting, not the clip's embedded sound. For unmodified
AAC, supply the separate, duration-matched M4A under `sound`; the same
packet-verifying route is used. The receipt records the exact stroke IR
hash, first visible frame and the number of distinct alpha images.
