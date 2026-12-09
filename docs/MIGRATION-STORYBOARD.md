# Render a storyboard instead of retyping the cuts

White Rose accepts the Fastify Motion Bro v1 storyboard JSON shape. Map each scene ID
to a local asset and render through the existing White Rose pipeline. Timing comes from
the storyboard, not from descriptive notes. No external service or Fastify installation is needed.

```json
{"mode":"pro","width":144,"height":256,"fps":15,"sound":null,
 "storyboard_file":"storyboard.json",
 "scene_sources":{"scene-01":{"kind":"draw","source":"drawing.json"},
                  "scene-02":{"kind":"clip","source":"footage.mp4"},
                  "scene-03":{"kind":"reveal","source":"illustration.png"}}}
```

Run `python -m white_rose.produce project.json final.mp4`. Use either `storyboard_file`
with `scene_sources` or a direct `shots` array. Sources are relative to the project
JSON, not the storyboard. Scene boundaries must be contiguous; they snap once to the
project FPS (ties round forward). The FPS field in the original storyboard does not
override the production FPS. The receipt records the original milliseconds and rendered cuts
for every scene. The planned title and visual description don't generate assets or captions;
bind actual shot assets explicitly. Existing limits still apply: exact matching aspect,
1–6 scenes, at most 20 seconds, and 12–96 rendered frames per shot.

Independent implementation based on
[Fastify Motion Bro's storyboard contract](https://github.com/kosif199022-jpg/fastify-motion-bro/blob/cb7fbd2502e38f0c536c2be2e119e85663ec5995/scripts/planner.mjs).
