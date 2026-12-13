# StarParcel V6 field report (2026-12-12)

Two independent V6 builds upgraded the StarParcel V5 film ("طرد من السما", 7 shots,
384 frames, 24 fps, 1920x1080) using the owner's four repositories: Red Rose,
Golden Dragon, White Rose and Living Pen. This skill merges both.

## Build A: rendered film (measured on the real V5 project)

| Change | Source idea | Measured result |
|---|---|---|
| Independent two-joint finger chains with IK cup pose and spring roll | Living Pen `science/ik.py` and `integrators.critically_damped_follow`; White Rose `rig.two_bone` | Bone error < 1e-9; close onset frames 351, 353, 356, 358 (little → index); max PIP 0.58 rad |
| Ground lock of the walking actor against the dollying plate | White Rose `rig.contact_qa` (foot-slip measurement) | Max slip 10.03 px → 0.86 px |
| Rain coupled to camera pan and tinted inside the key light | Living Pen `vfx rain_light` | Visual check only |
| Cadence and planned-cut review | White Rose `video_cadence` and `temporal_review` @29a171e | Cadence error 0 ms; cuts 48, 96, 204, 240 and 312 detected; 132 masked by the planned white pulse (edges at 130 and 135). The live package and the bundled port gave identical output |
| BT.709 conversion and tags, x264 High, preset slow, CRF 16, AAC 320k | Owner export standard (kosif-tool) | ffprobe: High, bt709/bt709/bt709, audio 320 kb/s |

The film itself stays 2.5D: the character, forest and palm images are inherited
paintings projected on meshes. Motion, camera, star, rain, particles, light and the
whole score are code.

## Build B: stdlib upgrade layer (tested on generated fixtures)

`mmd_kit/` comes from this build: closed-form springs and spring sequences, Penner eases,
squash and stretch, anticipation, arcs, jerk metric, two-bone IK, gait phase, parallax,
handheld shake, log zoom, cage Jacobians, beat snap, reduced-motion tokens; QA gates
for rational cadence, temporal events, audio packet-hash stream-copy proof, framemd5
and container checks; mesh preflight, notan value balance, a Director critique board,
canonical-hash EDL, capture manifest, sample approval and movelib contracts. Its tests
used a generated 48 fps clip with stream-copied AAC, not the StarParcel film.

## Provenance and limits

- White Rose and Living Pen ideas are re-implemented here; `whiterose_qa.py` is the
  owner's own White Rose code, kept with its commit for cross-checking.
- Red Rose and Golden Dragon contributed patterns (two-bone IK, gait phase, cage
  Jacobian, media verification), not copied files.
- Not done: modelled 3D hand with real bones (needs Blender), visibility-aware finger
  weights (Pinocchio-style) to stop stretching between touching fingers, second-angle
  contact test. (v3 update: the last two are now covered by `visible_weights.py` and
  `two_view.py`, see `v3-tools.md`. The modelled 3D hand is still not done.)
