# Colour strip from a finished local video

```sh
python -m white_rose.moviebarcode_video cut.mp4 strip.png --report strip.json --rate 4
```

White Rose reads the first video stream with FFmpeg, averages each downscaled
RGB sample, then feeds those samples to its existing `film.moviebarcode`
compiler. It writes a PNG for visual review and an optional JSON track. Input
is not rewritten; select new output filenames. No internet access, upload,
third-party barcode software, caption inference, or colour grading is used.

Samples are on a new zero-based grid (1–8 per second, at most 480). The last
bin is rounded to that grid. A sharp transition is a change in the colour
samples, not a frame-accurate edit marker. Fast edits can be missed. HDR and
colour-managed grading need a separate review. This is an FFmpeg/Pillow tool;
it needs no NumPy or Blender. MP4/MOV, Matroska/WebM, AVI and MPEG-TS are
supported by the input demuxer allowlist.

Source: the in-tree moviebarcode contract as reviewed on
`a87755258bce3384c64ffc2b6ede96c444eaa703`, independently implemented in White
Rose after study of Living Pen run149. This adapter uses no upstream
moviesigdb code or assets.
