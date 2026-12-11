# Render an exposed cartoon timing chart

```sh
python -m white_rose.toontime_render job.json actor-frames.zip
```

Supply the existing `film.toontime` job fields: title, duration in seconds,
integer fps, and actions with integer start (inclusive), end (exclusive),
and phase frame counts. Use ones, twos or threes for exposure, with the
chart's easing, endpoints and optional arc. Add `"sprites":{"actor":"art.png"}`
with exactly one prepared, single-frame PNG per actor. Use a shared canvas
and position the artwork on that canvas before exporting. Distances in the
chart are pixel offsets from the artwork as drawn. Actors layer from back
to front by their first appearance **in the list of actions**.

The renderer places the actor at each exposed pose from the chart and holds
that exact position until the next exposure. It rounds offsets to whole
pixels, clips to the canvas, and leaves inactive pixels transparent. It
rejects overlapping actions for the same actor and failed timing probes.
Set `"moving_hold": true` on an action to keep its original artwork
while updating its position on every frame. Use this for a smooth glide
without extra drawings. Leave it off for stepped placement on twos or threes.
Squash and smears are not rendered; requesting them fails rather than silently
dropping the effect. Captions are timing references
only and are not burned in. This tool does not generate artwork or audio.

Extract the ZIP and import the PNGs in order, at the fps in `sequence.json`.
Pillow is required; FFmpeg is not. The job is limited to 720 frames, 64
actions, 16 actors and 512 exposed poses, as well as the existing exposure
renderer's combined canvas pixel budget. Files are read only inside the
job directory; the exporter never overwrites a prior delivery.

Source: the in-tree ToonTime contract (White Rose
`9798da92390b0cf47e30294bf586b38eaa29e7b5`), independently derived from
Living Pen run165. This adapter uses only White Rose and Pillow, without
third-party animation host code or sample assets.
