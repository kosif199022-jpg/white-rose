# v3 Tools Reference

Six small modules under `scripts/` (stdlib + numpy; OpenCV only for PNG masks, video
luminance and the event board). Every CLI reads one JSON job, prints one JSON report,
and exits `0` pass, `1` gate failed, `2` bad job. `--example` prints a working job:

```sh
python3 scripts/contact_track.py --example > job.json && python3 scripts/contact_track.py job.json
```

All code here is original to this skill. The "Idea from" line names the owner repo whose
approach and thresholds were studied.

## 1. `contact_track.py` (hand/prop contact slip)

- **Checks**: a follower marker stays at a declared offset from an anchor marker over a
  frame window. Reports `max_error`, `worst_frame`, `slip_ranges`, `missing_ranges`,
  `checked_frames` per check.
- **Thresholds**: `tolerance` in pixels, set per check (no default; 1.5 px matches the
  ground-lock budget). Any missing marker in the window fails the check.
- **Job**:
  ```json
  {"first_frame": 0,
   "tracks": {"palm": [[x, y], null, ...], "star": [...], "wrist": [...]},
   "checks": [{"id": "star_in_palm", "anchor": "palm", "follower": "star",
               "start": 0, "end": 24, "offset": [0.5, -0.25], "tolerance": 1.5,
               "direction": "wrist"}]}
  ```
  `end` is exclusive. Without `direction`, `offset` is pixels on the image axes. With
  `direction` (a third marker), `offset` is in the anchor's frame: x along
  anchor→direction with that vector's length as the unit, y perpendicular. The expected
  point therefore rotates and scales with the hand.
- **Limits**: 2D, one view. Tracks come from the rig projection or your tracker.
- **Idea from**: White Rose (`contact_track.py`).

## 2. `two_view.py` (second-angle gate)

- **Checks**: per-bone angle per frame from a front and a side reading agree.
- **Thresholds**: warn > 5°, fail > 10° on any bone and frame; RMS over all bones and
  frames must be ≤ 3°. Differences are taken on the circle (359° vs 1° = 2°). A bone in
  one view only, or unequal frame counts, fails.
- **Job** (angles): `{"front": {"bones": {"forearm": [deg, ...]}}, "side": {"bones": {...}}}`
- **Job** (joint tracks): `{"front_tracks": {"elbow": [[x, y], ...], "wrist": [...]},
  "side_tracks": {"elbow": [[z, y], ...], ...}, "bones": {"forearm": ["elbow", "wrist"]}}`.
  `angles_from_views` turns these into elevation angles: each view's own vertical
  reading over the shared horizontal length `hypot(dx_front, dz_side)`. `bone_angles`
  gives plain in-plane angles from one set of tracks.
- **Limits**: track mode assumes two orthographic views at right angles, same scale,
  same vertical axis. No perspective correction. It compares readings; it cannot create
  a side view of a flat plate.
- **Idea from**: White Rose (`gates_motion.two_view`) and Living Pen
  (`film_check.two_view_agreement_*`).

## 3. `visible_weights.py` (visibility-aware skin weights)

- **Checks / does**: `grid_mesh(mask, step)` builds a triangle mesh from grid cells
  fully inside the mask. `visible_weights(V, T, bones, mask, eps=1, passes=3, lam=0.5)`:
  weight `1/(d+eps)^2` to each bone segment, set to 0 when the straight line from the
  vertex to the nearest bone point leaves the mask, fallback to the nearest bone for a
  vertex that sees none, then Laplacian smoothing over mesh edges with hidden bones held
  at 0. Rows are non-negative and sum to 1. `skin(V, W, transforms)` is linear blend
  skinning with 3x3 matrices; `pose_transforms(bones, pose)` does forward kinematics;
  `rigidity(V, T, Q)` is the mean relative edge-length change (0 = rigid).
- **Thresholds**: `max_rigidity` default 0.08; each `forbid` entry default
  `max_weight` 0.01.
- **Job**:
  ```json
  {"mask": {"size": [w, h], "rects": [[x0, y0, x1, y1]]},
   "step": 5, "passes": 3,
   "bones": [{"name": "palm", "head": [x, y], "tail": [x, y]},
             {"name": "index", "parent": "palm", "head": [x, y], "tail": [x, y]}],
   "pose": {"index": 0.35}, "max_rigidity": 0.08,
   "forbid": [{"region": [x0, y0, x1, y1], "bone": "middle", "max_weight": 0.01}]}
  ```
  Use `"mask_png": "hand.png"` (alpha channel, or grey) instead of `mask` for real art.
  Bones are listed parents first; `pose` is radians about each bone's head.
- **Measured on the example** (two fingers, 9 px gap): the neighbour's bone has max
  weight 0.0 in each finger; plain distance weights give 0.236.
- **Limits**: 2D texture mesh, not a 3D hand. Needs a real gap in the mask. Dense
  adjacency matrix, so keep meshes to a few thousand vertices.
- **Idea from**: Living Pen (`skin.py` bone-heat weights, whose docstring lists the
  visibility step as not done, and `animate.py` `rigidity`).

## 4. `clearance.py` (proxy clearance and silhouette overlap)

- **Checks (a) `spheres`**: per declared pair, gap = centre distance − both radii.
  Reports `min_gap`, `worst_frame`, `failed_ranges` (gap < `min_gap`), `overlap_ranges`
  (gap < 0). `substeps` N adds linearly interpolated samples between frames.
- **Checks (b) `silhouettes`**: overlap pixel count per frame between two mask
  sequences, `overlap_ranges` above `allowed_overlap`, `missing_visibility_ranges`
  where a mask is empty inside a `require_visible` range (inclusive frames).
- **Thresholds**: `min_gap` default 0; alpha `threshold` default 128;
  `allowed_overlap` default 0 pixels.
- **Job**:
  ```json
  {"spheres": {"first_frame": 0, "substeps": 4,
               "radii": {"hand": 0.09, "star": 0.05},
               "positions": {"hand": [[x, y, z], ...], "star": [[x, y, z], ...]},
               "checks": [{"id": "hand_star", "a": "hand", "b": "star", "min_gap": 0.01}]},
   "silhouettes": {"a": "masks/hand", "b": "masks/star", "threshold": 128,
                   "allowed_overlap": 0, "require_visible": [[0, 23]]}}
  ```
  Folders hold PNG frames read in name order (alpha channel if present). In Python,
  `silhouettes(a, b)` also takes lists of 2D numpy arrays.
- **Limits**: spheres are proxies, sampled, with straight-line motion between frames.
  A pass is not a mesh-intersection proof.
- **Idea from**: White Rose (`frame_clearance.py`, `silhouette_audit.py`).

## 5. `chain_kit.py` (chains and secondary motion)

- **Does**: `fabrik(points, target, tol=1e-6, max_iter=50)` returns `(points, iterations)`;
  root fixed, bone lengths preserved, an unreachable target gives a straight chain.
  `critically_damped_follow(current, velocity, target, half_life, dt)` returns
  `(position, velocity)` in closed form: no overshoot, one step of `dt` equals two steps
  of `dt/2`. `Strand(root, n, length, direction, damping, iterations)` with `pin`,
  `add_collider(center, radius)`, `step(dt, gravity, wind)`, `length_error()`,
  `penetration()`. Gravity defaults to +y (image coordinates).
- **Thresholds (CLI)**: reachable target must be hit within `tol`; bone length change
  ≤ 1e-9; strand `max_length_error` default 0.02 (2 %); penetration ≤ 1e-6.
- **Job**:
  ```json
  {"fabrik": {"points": [[x, y], ...], "target": [x, y], "tol": 1e-6, "max_iter": 60},
   "strand": {"root": [x, y], "n": 12, "length": 1.0, "direction": [0, 1],
              "fps": 24, "substeps": 2, "gravity": [0, 9.81], "anchor": [[x, y], ...],
              "colliders": [{"center": [x, y], "radius": 0.2}],
              "max_length_error": 0.02, "out": "strand.json"}}
  ```
  `anchor` is the pin position of point 0 per frame; `out` (optional) saves all frames.
- **Limits**: the strand is a simulation, so it must be played forward from frame 0 and
  baked; it is not seekable on its own. FABRIK has no joint-angle limits.
- **Idea from**: Living Pen (`science/ik.py`, `science/integrators.py`,
  `science/verlet_rope.py`).

## 6. `review_tools.py` (flash, seek, event board)

- **`flash_rate(luma_series, fps, max_per_second=3, min_change=0.10)`**: a flash is a
  pair of opposing mean-luminance transitions of at least `min_change` (0..1 scale).
  Fails when any one-second window holds more than 3. Screen only: no flash-area or
  saturated-red test.
- **`seek_gate(render_frame, frames, fresh=None)`**: hashes each frame rendered forward,
  in reverse and cold; all three must be byte-identical. Pass `fresh` (a factory that
  builds a new renderer) for a true cold pass; without it the cold pass reuses the same
  renderer from the middle frame and the report says so. `seek_compare(forward,
  reverse, cold)` compares hash lists you computed yourself (this is what the CLI uses).
- **`event_board(video, events, out_html, limit=40, width=256)`**: `events` is a
  `whiterose_qa.review()` report, a `director_qa.py` JSON, or a list of
  `{kind, frame, last_frame?}`. Writes one HTML file with before/at/after JPEG
  thumbnails embedded as base64, each stamped `f<number>` on the picture and captioned
  with the frame number. Frames are decoded in order, so numbers are exact. Missed
  planned cuts and flash-masked cuts get a row too.
- **Job**:
  ```json
  {"flash": {"luma": [0.2, 0.6, ...], "fps": 24},
   "seek": {"forward": ["sha", ...], "reverse": ["sha", ...], "cold": ["sha", ...]},
   "board": {"video": "out.mp4", "report": "director-qa.json", "out": "events.html"}}
  ```
  `"flash": {"video": "out.mp4"}` measures luminance from the file instead.
- **Idea from**: Living Pen (`film_check.flash_audit`, `seek_gates`) and White Rose
  (`temporal_board.py`).

## Where they sit in the pipeline

| Step | Tool | When |
|---|---|---|
| 2 Curves | `chain_kit.py`, `visible_weights.py` | Long chains, hair/scarf, touching fingers |
| 2 Curves | `review_tools.seek_gate` | Before parallel or partial re-renders |
| 5 QA | `contact_track.py`, `clearance.py` | Any hand/prop or body/prop contact |
| 5 QA | `two_view.py` | Whenever a second reading of the motion exists |
| 5 QA | `review_tools.flash_rate`, `event_board` | Every film with flashes; every flagged event |

## Not covered

A modelled 3D hand with real bones and skin. These tools make the 2.5D texture rig
cleaner and better checked; they do not turn it into 3D geometry.
