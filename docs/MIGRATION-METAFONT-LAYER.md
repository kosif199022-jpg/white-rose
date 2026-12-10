# METAFONT timed drawing layer

The `metafont` layer runs the local `mf` compiler on a bundled program for a nine-rib vault. The compiler samples 41 points per cubic rib, and White Rose paints the result as timed strokes. The seed varies the vault's lift and horizontal asymmetry. It works alongside other bundled workers and accepts the normal normalized `window` and camera options.

```json
{"width":360,"height":640,"background":"#171328",
 "layers":[{"language":"metafont","seed":74,"window":[0.04,0.95]}]}
```

Try `python -m white_rose.produce examples/metafont-vault/production.json vault.mp4`. The runtime needs a trusted existing `mf` on PATH (verified with Metafont 2.71828182 on Debian), Pillow and FFmpeg/ffprobe. No TeX font packages or network are needed for this program. Missing `mf` fails explicitly; there is no Python substitute or runtime installation. Arbitrary project `.mf` files, commands, or packages are not accepted. The renderer accepts only numeric seed and timing parameters and resamples the nine native paths through the existing brush engine; this is not a font editor.

The receipt records the compiler version, bundled source hash after numeric substitutions, sample count and final stroke hash. The independent test checks all 369 points against de Casteljau evaluation to within 0.004 logical pixels and decodes a rendered MP4 to check growth.

This implements a new drawing recipe informed by the [Living Pen native sampler](https://github.com/kosif199022-jpg/living-pen/blob/66e7ca7872ac763009a977b6e198fbaaaed33e44/engine/living_pen/workforce_extras.py#L67-L82). The working language-layer count becomes 18, not 173; this does not import all capabilities of the original tool.
