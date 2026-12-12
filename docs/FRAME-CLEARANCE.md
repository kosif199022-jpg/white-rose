# Check per-frame clearance before rendering

This audit measures clearance between explicitly chosen **spherical proxies**.
Choose points and radii in scene units, for example the center of an eye and a
proxy sphere inside the shell. This is not an automatic mesh-intersection test;
choose proxies that suit the shot and review shapes they do not cover.

Use a trusted local scene and the Blender exporter from a source checkout:

```sh
blender --background --disable-autoexec shot.blend --python-exit-code 2 --python tools/blender_export_clearance.py -- spec.json sampled.json
python -m white_rose.frame_clearance sampled.json
```

Example `spec.json`:

```json
{"first_frame":1,"frame_count":36,"spheres":{"Eye":0.25,"Shell":1.0},
 "checks":[{"id":"eye-shell","a":"Eye","b":"Shell","min_gap":0.05}]}
```

Sphere names must match Blender object names; use empties if object origins
are unsuitable. Radii are constant in world units, not inferred from geometry,
local scale or animation. The exporter samples evaluated world transforms
(including parenting), requires an integer frame rate and writes a new
JSON without modifying the scene on disk. Other hosts can supply the same
spec with `fps` and `frames` added. Each frame entry declares its `frame`
number and `positions` mapping every sphere name to a world XYZ triple.

The report gives the worst frame, signed gap (distance minus both radii),
inclusive failed ranges, and actual proxy overlap ranges separately from
near misses. It returns 1 for a valid check that failed, 0 for a pass, and
2 for invalid input. A gap within 1e-9 scene units of the threshold passes.
Missing samples cause an error. By default only whole frames are checked.
For fast motion or a shot rendered with motion blur, add `"steps_per_frame":4` to the
spec to also evaluate at quarter-frame intervals. Valid values are 1, 2, 4 and 8;
the job is limited to 10,000 total samples. At subdivisions greater than 1,
each row has an integer `substep` from 0 to `steps_per_frame - 1`, and the
sequence ends on the last whole frame (substep 0). The report keeps the number of
whole frames in `frames_checked`, adds `samples_checked` and reports range
endpoints in frame units (e.g. 7.25). Each range covers consecutive **sampled**
times, not a proof of uninterrupted contact. Subdividing calls Blender at
fractional times; it is not interpolation of exported positions. It doesn't
check between sampled times, emulate a particular shutter, test arbitrary
meshes, install extensions, or render video.

Inspired by the shot-audit workflow in [First Rain by Khaled Al-Refay](https://joodframe.com/en/blog/first-rain-code-short) and the author’s
[source snapshot](https://github.com/drkhaledalrefay-coder/code-animation-film-skill/tree/74007016051542dd0c6ce48a13b9ca82af51bf41).
This tool is independent: it neither copies code/assets nor implements the
reference's vertex-versus-mesh method.
