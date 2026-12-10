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

## Depth layers

Add an optional `layers` array of one or two transparent RGBA PNG plates to the shot source, ordered back to front. Each uses the same oriented pixel dimensions as the base. Layer image paths are also relative to the production JSON. For example:

```json
"layers": [{"image":"shore.png","depth":1.18},{"image":"reeds.png","depth":1.72}]
```

Here `depth` means a camera-motion factor: the base is 1; 0 makes a static overlay; values above 1 move and zoom faster, up to 2. The factor scales the inset of each side of the camera window from the centered cover. Every sampled layer window must stay valid; if a close layer would overzoom, reduce its factor or the underlying move. Alpha is filtered in premultiplied form before compositing. The layers are authored cutouts, not inferred depth or automatic segmentation. Each layer's source and sampled trajectory get separate provenance in the receipt.

The approach adapts the [Living Pen layered dolly principle](https://github.com/kosif199022-jpg/living-pen/blob/66e7ca7872ac763009a977b6e198fbaaaed33e44/engine/film_camera.py#L361-L390), not its API or depth convention. For an original three-plane example, generate the base art as above, then run:

```sh
python examples/photo-parallax/generate_layers.py
python -m white_rose.produce examples/photo-parallax-demo.json last-light-depth.mp4
```
