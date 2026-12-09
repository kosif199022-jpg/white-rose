# ImageMagick palette poster shots

Choose a limited palette and give still art a flat illustrated or print-like treatment without redrawing the composition. White Rose stages a source PNG and multiple color treatments inside one video. [ImageMagick](https://imagemagick.org/script/command-line-options.php#remap) remaps the pixels to the authored swatches without dithering; White Rose verifies that the raster contains only those colors before video compression.

Use a project-local JSON file as the source of a `"kind":"poster"` shot:

```json
{"image":"art.png","stages":[{"frame":0,"palette":null},
 {"frame":24,"palette":["#182540","#556184","#e8b47c","#ffe6ba"]}]}
```

The input must be a single opaque RGB PNG already at the project size. Include 2–8 increasing stages starting at frame 0 within the shot; `null` uses the source colors and a palette uses 2–16 distinct hex colors. Adjacent stages must differ. This applies discrete looks, not gradual transitions or exact filters recovered from a reference. RGB is checked before compression; the MP4 may shift slightly from the exact swatches. It accepts no ImageMagick flags, shaders, or URLs.

Try `python examples/poster-palette/generate_art.py` (creates the original example PNG) and `python -m white_rose.produce examples/poster-palette/production.json last-light.mp4`. Needs ImageMagick 7, Pillow, and FFmpeg/ffprobe. Verified natively on Linux. This is a tool integration, not a new programming language.

Independently extends the authored-palette idea described in [Living Pen Palette Lab](https://github.com/kosif199022-jpg/living-pen/blob/66e7ca7872ac763009a977b6e198fbaaaed33e44/engine/palette_lab.py#L1-L11).
