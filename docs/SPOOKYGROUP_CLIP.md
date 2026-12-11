# Render procedural sprite movement

```sh
python -m white_rose.spookygroup_clip job.json preview.mp4
```

The `scene` object accepts the usual SpookyGroup compiler inputs: `title`,
`parts`, `groups`, `duration_s`, and optional `fps`. Give the job a `size`
of `[width, height]` with even sides, and an `assets` object with one entry
per part. Each entry gives a PNG `path` within the job directory and its
integer canvas `origin` as `[x, y]`. Place the part's pivot in canvas
coordinates. List parts back to front. An optional CSS hex `background`
color sets the opaque video backdrop.

The preview uses the compiler's parent-composed world channels, applying
rotation and scale about each part's declared pivot and translating it in
canvas space. As in the compiler, these are accumulated channels, not a
hierarchical skeletal matrix solver. Movement may leave the visible canvas.

Requires Pillow and FFmpeg with libx264. This is a silent H.264 preview,
not a tool for cutting sprites or burning captions. Existing files are never
replaced. Limits include 16 parts, 240 frames, and a 90-million layer-pixel
work budget. The terminal compiler sample at the end time is not encoded
as an additional frame.
