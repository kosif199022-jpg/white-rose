# Move the camera over a still

Use a `"kind":"photo"` shot to pan or zoom over a project-local opaque RGB or grayscale PNG/JPEG. This is practical for still drawings and storyboards; it does not animate objects or reconstruct 3D depth. The finite camera moves are independently implemented from the [Living Pen smooth push-in principle](https://github.com/kosif199022-jpg/living-pen/blob/66e7ca7872ac763009a977b6e198fbaaaed33e44/engine/film_camera.py#L140-L153).

Point the shot's `source` to a JSON file with `image` (relative to the **production JSON** directory) and `camera`:

```json
{"image":"plate.jpg","camera":{"easing":"smoothstep","keyframes":[
 {"frame":0,"x":0.5,"y":0.5,"scale":1},
 {"frame":83,"x":0.60,"y":0.39,"scale":0.73}
]}}
```

The camera uses the centered aspect-ratio cover of the EXIF-oriented image. The normalized center `x,y` and window size `scale` are relative to that cover. `scale:1` is the whole cover; smaller values push in. The first frame is zero, the last key must match the shot's last frame, and camera windows must stay inside the cover throughout. The aspect ratio stays constant. Lanczos sampling renders each fractional crop directly, so camera moves don't rely on integer crop coordinates. Images above 24 MB or 20 million pixels, animated inputs, and transparent inputs are rejected. This uses Pillow and FFmpeg, not a 3D runtime.

Run from the project root:

```sh
python examples/poster-palette/generate_art.py  # once, to generate the original test plate
python -m white_rose.produce examples/photo-camera-demo.json last-light-camera.mp4
```

The receipt records the source hash, oriented source size, centered cover, first and last source windows, and a hash of the complete sampled trajectory before video encoding.
