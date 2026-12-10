# MetaPost timed drawing layer

Use the `metapost` preset for an originally authored tidal fern. The actual local `mpost` interpreter uses arc length to place 41 nearly equidistant samples on each of 13 curves, then White Rose paints the resulting stem and six paired leaves as timed strokes. A seed varies the silhouette and the usual normalized `window` schedules it alongside other workers.

```json
{"width":288,"height":512,"background":"#0b2931",
 "layers":[{"language":"metapost","seed":37,"window":[0.04,0.92]}]}
```

Run `python -m white_rose.produce examples/metapost-fern/production.json tidal-fern.mp4`. Needs the trusted local `mpost` runtime on PATH (verified MetaPost 2.10), Pillow, and FFmpeg/ffprobe. It runs a fixed project-owned recipe in restricted mode and does not open user scripts or load TeX text/packages. The compiler hash evidence refers to the generated recipe text, while the receipt records the compiler version and final stroke hash.

Tests verify the leaf attachments, closed contours, equal-step geometry, and seed-dependent shape. The render proof decodes the final MP4. This is a new timed-stroke worker, not a full MetaPost editor or proof that all 173 inventory entries are connected.

Inspired by the [Living Pen native MetaPost sampling proof](https://github.com/kosif199022-jpg/living-pen/blob/66e7ca7872ac763009a977b6e198fbaaaed33e44/engine/living_pen/workforce_extras.py#L67-L82), with a new arc-length algorithm and artwork.
