# Graphviz flowcharts for motion graphics

An explicit production timeline can now turn a short process diagram into a shot. Graphviz positions the boxes, lays out branches, routes the arrows, and rasterizes the original Arabic or Latin labels with its Cairo/Pango build. White Rose gives all stages the same canvas and changes the active highlights at the authored frames. No arbitrary DOT source is accepted.

```json
{"nodes":["الفكرة","التنفيذ","الفحص"],"edges":[[0,1],[1,2]],
 "stages":[{"frame":0,"active":[0]},{"frame":12,"active":[1]},{"frame":24,"active":[2]}]}
```

Use that project-local JSON as the source of a `"kind":"diagram"` shot. It supports 2–12 labels, 1–24 directed edges (no cycles), 1–8 stages starting at frame zero, and plain text only. It does not infer a workflow or timings from a prompt. Stage receipts include exact ranges, Graphviz version, and native PNG digests.

Try `python -m white_rose.produce examples/process-diagram/production.json diagram.mp4`. Requirements: Pillow, FFmpeg/ffprobe, and an already-installed Graphviz `dot` with the Cairo PNG plugin and DejaVu Sans. Verified on Linux only. This is an optional production tool, not a new programming language.

Source notes: independent interpretation of the explicit staged plans in [Living Pen's pinned workflow](https://github.com/kosif199022-jpg/living-pen/blob/66e7ca7872ac763009a977b6e198fbaaaed33e44/engine/living_pen/story_workflow.py#L8-L24), using the native [Graphviz dot layout](https://graphviz.org/docs/layouts/dot/) and [PNG output](https://graphviz.org/docs/outputs/png/).
