# Changelog

## v3 (2026-12-12)

Closes the gaps v2 listed, with six new stdlib + numpy modules under `scripts/`. Each
has a JSON-job CLI (`--example` prints a working job; exit 1 when a gate fails).

Added
- `scripts/visible_weights.py`: visibility-aware skin weights for a 2D mesh inside a
  mask, `grid_mesh`, `skin`, `pose_transforms`, and the `rigidity` anti-stretch gate.
  On the two-finger example the neighbouring finger's bone drops from weight 0.236
  (plain distance) to 0.0.
- `scripts/two_view.py`: second-angle bone agreement gate (warn > 5°, fail > 10°,
  RMS ≤ 3°, wrap-around safe) plus helpers that derive angles from joint tracks.
- `scripts/contact_track.py`: hand/prop contact slip audit with an optional rotating
  and scaling contact frame; missing markers fail.
- `scripts/clearance.py`: 3D sphere-proxy clearance with sub-steps, and silhouette
  overlap on two alpha-mask sequences (arrays or PNG folders).
- `scripts/chain_kit.py`: N-joint `fabrik`, closed-form `critically_damped_follow`,
  Verlet `Strand` with pins and circle colliders.
- `scripts/review_tools.py`: `flash_rate` (WCAG 2.3.1-style), `seek_gate` /
  `seek_compare`, and `event_board` (offline HTML with before/at/after thumbnails).
- `tests/test_v3.py`: 35 tests, each gate with a passing case and a failing case.
- `references/v3-tools.md`: what each tool checks, thresholds, job formats, idea source.

Changed
- `SKILL.md`: description, honesty rules, curves step, QA step, gotchas, a new
  "Known Limits" section and the resource table.
- `references/v6-field-report.md`: note that two of its "not done" items are now covered.

Still not covered
- A modelled 3D hand with real bones. The skill remains a 2.5D projected textured-mesh
  method and must be described that way.
- `two_view.py` track mode assumes orthographic views; `flash_rate` screens mean
  luminance only; the new tools were tested on generated fixtures, not on a finished film.

## v2

StarParcel V6 merge: independent two-joint finger chains, ground lock on moving plates,
masked cuts, BT.709 gate, White Rose cadence/temporal engines, `mmd_kit` (21 tests).
