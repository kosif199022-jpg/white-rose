# Render drawings from an exposure sheet

```sh
python -m white_rose.xsheet_render job.json transparent-master.mkv
```

Use `title`, `duration_s`, `fps`, `layers`, and `segments` from the
existing `film.xsheet` contract. Add a nested map of layer ID to drawing ID
to PNG path, for example:

```json
{"assets":{"background":{"room":"png/room.png"},"character":{"a":"png/a.png","b":"png/b.png"}}}
```

Paths are relative to the job directory. The layer list is ordered back
to front. All source drawings are single-frame PNGs with the same canvas.
The renderer uses compiled exposures exactly, makes a gap transparent,
and rounds pegbar offsets to whole pixels. Hold, sequence, cycle and boil
use prepared drawings; tween segments are refused rather than inventing
artwork. Use a sequence of prepared in-betweens instead.

The new silent output is lossless FFV1/Matroska with alpha. It is a
compositing master, not a mobile playback export. It requires FFmpeg and
Pillow and does not modify the sources or overwrite an existing file.
The local job limit is 720 frames, 16 layers, 256 used drawings and a
combined canvas pixel budget; use shorter shots for high resolutions.

Source: White Rose's in-tree exposure-sheet compiler, reviewed at
`66a3837ebfc6de15032a5f9e4586f8db4a8022d8`, inspired by Living Pen
run148. No external X-sheet host code, assets, or license assumptions.

## PNG image sequence (no FFmpeg required)

```sh
python -m white_rose.xsheet_render job.json transparent-frames.zip
```

Extract the ZIP and import `frames/frame-000001.png` as an image sequence.
Set the editor's sequence rate to the integer `fps` from `sequence.json`.
Every exposed frame is present, including repeats and clear gaps. Images
are straight-alpha RGBA PNG at the source canvas size, so the sequence
retains partial transparency and can be used without FFV1 support.
The archive contains rendered frames only, not individual layers, sources,
or audio. Existing output files are not overwritten.
