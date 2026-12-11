# Living Pen demos

Both demos render the same bundled rig scene,
`engine/living_pen/sample_rig_scene.json` (96×128, `magic_ink` style,
24 frames at 12 fps, `stretch` rig clip), through the `LivingPen`
API (`living_pen.scene.LivingPen.render_frame`). They differ in
scope: demo #1 is the end-to-end smoke test, demo #2 is the
API-only three-frame animation check.

## Demo #1 — `examples/demo_draw.py` (original)

- Renders frames **0 and 12** and saves them as
  `examples/output/demo_frame_0.png` and `demo_frame_12.png`.
- Also draws a stroke PNG through the `rose.py pen stroke` CLI
  (`examples/output/demo_stroke.png`, from
  `living_pen/sample_salam.json`) and prints its exit code.
- Prints each frame's shape and SHA-256 prefix, and whether the
  two frames differ.
- Run: `python3 examples/demo_draw.py` from the build root.

## Demo #2 — `demo_scene.py` (this directory)

- API-only: no CLI call. Renders frames **0, 6 and 12** — start,
  midpoint and end of the first half of the 24-frame timeline —
  and saves them as `output/demo_scene_frame_0.png`,
  `output/demo_scene_frame_6.png` and `output/demo_scene_frame_12.png`
  next to this script.
- Prints each frame's shape and SHA-256 prefix, and whether any
  frames differ (all three pairwise-distinct hashes prove the
  rig actually animates, not just that the endpoints differ).
- Run: `PYTHONDONTWRITEBYTECODE=1 python3 demo_scene.py` from
  this directory. It locates the build root from its own path
  (`parents[3]`), so it works regardless of the working directory
  as long as it stays under `living-pen-build/stage/specialists/demo-app/`.

Verified run (2026-12-02):

```
frame  0: shape=(128, 96, 3) sha=efd75553ee9c8435
frame  6: shape=(128, 96, 3) sha=33cb46d57c120ee0
frame 12: shape=(128, 96, 3) sha=569b8c7bb6585da4
frames differ (animation is real): True
Demo OK — rig scene renders frames 0, 6, 12.
```

Requirements for both: numpy, Pillow (see `requirements.txt`).
Nothing here pushes to GitHub; outputs are local PNGs only.
