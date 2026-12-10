# Project a CAD stencil into the timeline

A `"kind":"cad"` shot builds an original bevelled medallion in a fixed OpenSCAD program. The program subtracts full-depth petal and center cuts, then [projects the resulting solid into a 2D plane](https://files.openscad.org/documentation/manual/The_OpenSCAD_Language.html). White Rose validates the contour count and vertices, strips everything except numeric contours, reconstructs the colored SVG, and uses the existing frame-accurate Inkscape renderer.

```json
{"metal":"#e9bd77","background":"#142438","stages":[
  {"frame":0,"petals":0},{"frame":18,"petals":4},{"frame":39,"petals":8}
]}
```

Stage slots are zero-based. Use 2–5 increasing stage boundaries, starting at frame 0; adjacent stages must differ. A value of 0 produces a solid disc; 4–14 cut that many petals plus the center. The camera fits the stencil without stretching it. This renders a clean, flat projection for titles or set graphics, not a shaded 3D render or a general-purpose CAD editor. No project-provided scripts, CLI flags, remote files, or external SVG references are accepted.

Run `python -m white_rose.produce examples/cad-stencil/production.json rosette.mp4`. Requires existing trusted OpenSCAD, Inkscape and FFmpeg/ffprobe; worked headless on Linux with OpenSCAD 2021.01. The receipt records the compiler, native projection hashes, point and hole counts, and raster stage boundaries. This verifies a separate **OpenSCAD** production tool and not the **ExtOpenSCAD** inventory entry or a new timed-stroke language.
