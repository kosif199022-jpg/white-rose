# Living Pen — Extra Examples

Three runnable examples, all driven by the same bundled rig scene
(`engine/living_pen/sample_rig_scene.json`: 96×128, 24 frames at
12 fps, clip `stretch`). Run each with
`PYTHONDONTWRITEBYTECODE=1 python3 <script>` from its own directory.
Requires: numpy, Pillow (see `requirements.txt`). Nothing here pushes
to GitHub; outputs land next to each script.

## 1. `examples/demo_draw.py` — end-to-end demo

The original demo. Renders frames 0 and 12 through the `LivingPen`
API (`living_pen/scene.py`), prints shape + SHA-256 prefix for each,
checks the two frames differ (the animation is real), then draws a
stroke PNG through the CLI (`rose.py pen stroke`, spec
`living_pen/sample_salam.json`) and reports its exit code.

Output: `examples/output/demo_frame_0.png`, `demo_frame_12.png`,
`demo_stroke.png`.

## 2. `stage/specialists/demo-app/demo_scene.py` — API-only, three frames

Renders frames 0, 6 and 12 through the `LivingPen` API only — no CLI
call — so the animation can be checked at start, middle and end.
Verifies frame 0 is deterministic (rendered twice, identical).

Verified run (2026-12-02):

```
frame  0: shape=(128, 96, 3) sha=efd75553ee9c8435
frame  6: shape=(128, 96, 3) sha=33cb46d57c120ee0
frame 12: shape=(128, 96, 3) sha=569b8c7bb6585da4
frames differ (animation is real): True
Demo OK — rig scene renders frames 0, 6, 12.
```

Output: `stage/specialists/demo-app/output/demo_scene_frame_{0,6,12}.png`.

## 3. `stage/specialists/examples/draw_rose.py` — rig frame + Magic Ink plan

Renders frame 0 of the rig scene through the `LivingPen` API (and
asserts it is deterministic), then exports a Magic Ink articulated
motion plan for the scene's own clip (`stretch`) through the
`motion_plan(clip, seconds, fps)` API in
`engine/living_pen/magic_ink.py` — the same function the CLI
`rose.py pen magic-ink <clip> --out plan.json --approve-write`
calls (registered in `living_pen/cli.py`). The plan is 2 seconds at
12 fps = 24 frames, matching the rig scene's own timeline. Each plan
frame carries joint positions plus `cloth`/`braid` spring values.

Verified run (2026-12-02):

```
frame 0: shape=(128, 96, 3) sha=efd75553ee9c8435
magic ink: style=magic-ink clip=stretch fps=12 frames=24 -> rose_magic_ink_stretch.json
pelvis first frame: [0.0, 200.0, 0.0] last frame: [0.0, 200.0, 0.0]
plan json: 18922 bytes
Draw OK — rig frame 0 rendered and Magic Ink plan exported.
```

Frame 0's SHA matches example #2's frame 0 (`efd75553ee9c8435`),
confirming both examples render the same scene identically.

Output: `stage/specialists/examples/output/rose_frame_0.png`,
`rose_magic_ink_stretch.json`.

Note: the rig scene has 24 frames, so valid frame indices are 0–23;
there is no frame 24. The Magic Ink plan's 24 frames are plan entries
(0–23), not scene frame 24.
