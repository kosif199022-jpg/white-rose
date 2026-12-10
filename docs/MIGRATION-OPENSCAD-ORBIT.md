# A studio orbit around a native CAD model

A `"kind":"cad3d"` shot builds the same original medallion as the flat CAD stencil, but exports its actual 3D cut solid. The White Rose host validates the binary STL triangle count, extents and volume. A bundled Blender scene imports only that generated mesh, adds a display stand and studio lighting, and renders a camera move with real perspective, materials, and shadows. It does not simulate 3D with flat layers.

```json
{"petals":12,"finish":"brass","arc_deg":74}
```

Use 0 for a solid face or 4–14 for petal cutouts; choose `brass`, `copper` or `ceramic`; set a sweep of 24–84 degrees. The CPU preview is capped at 480×720, 12–72 frames, and 14 million frame pixels per shot. It accepts no user scripts, mesh paths, Blender files or arbitrary native flags.

Try `python -m white_rose.produce examples/cad-orbit/production.json medallion.mp4`. Requires trusted local OpenSCAD, Blender 4/5 and FFmpeg/ffprobe; exercised with OpenSCAD 2021.01 and Blender 4.3.2. The receipt identifies the native mesh by hash, contains its triangle count, dimensions and volume, and records the distinct rendered frame count. This is one original product-shot recipe, not support for any CAD import or a new timed-stroke language.

This extends the earlier [orthographic stencil workflow](MIGRATION-OPENSCAD-STENCIL.md) and applies the [Living Pen orbit/depth direction](https://github.com/kosif199022-jpg/living-pen/blob/66e7ca7872ac763009a977b6e198fbaaaed33e44/engine/film_camera.py#L557-L563) to a newly authored 3D scene.
