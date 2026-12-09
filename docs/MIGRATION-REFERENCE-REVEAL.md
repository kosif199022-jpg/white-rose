# Painting a reference image into a shot

White Rose now executes a paint-on reveal from a still PNG directly in its local production timeline:

```json
{"mode":"pro","width":240,"height":416,"fps":16,"sound":null,
 "shots":[{"kind":"reveal","source":"illustration.png","frames":64}]}
```

Keep the PNG next to the timeline; run `python -m white_rose.produce timeline.json out.mp4`.
Pillow renders the original pixel colors over warm paper along a staggered moving edge, then holds the completed picture. PNG dimensions must be even and within the documented production bounds (maximum 1080×1920, 80 million pixel-frames per shot). For native size in the movie use matching timeline dimensions. Alpha is flattened onto paper.

The receipt compares the rendered final PNG canvas byte-for-byte against the input's RGB pixels (or the explicit paper composite). The MP4 can differ due to scaling, grading, or H.264 color conversion and compression. This does not vectorize the image, infer brush strokes, or promise bit-exact encoded video.

Independent implementation of the staged, exact-at-the-end reference replay capability described in
[KOSIF Studio](https://github.com/kosif199022-jpg/kosif-studio/blob/c9fce48e666335bf3b290697782db497cf3a9190/README.md).
No Studio code, AI dependencies, or runtime link is required.
