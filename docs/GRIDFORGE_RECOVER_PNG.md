# Recover the native pixels of upscaled sprite art

```sh
python -m white_rose.gridforge_png large.png palette.json native.png --cell 6
```

Supply one aligned PNG still, the known cell side in source pixels, and a
palette JSON object such as `{"ink":"#172439","gold":"#F9CA75"}`. The command
takes one representative sample per cell, uses the cell's mean alpha to decide
whether it is transparent, and maps opaque cells to the nearest locked color.
You can choose `--snap majority` (default) or `--snap centre`.

The command reports snap error, worst palette distance, and a hash of the
verified native-size file. Use `--max-snap-error` and
`--max-quantise-distance` to reject poor recoveries. The alpha threshold is
configurable and defaults to 128: resulting alpha is binary (0 or 255).

Both source dimensions must be exact multiples of the cell side. No implicit
crop, arbitrary screenshot extraction, guessing of the original cell size,
or overwriting existing files. The source is limited to 65,536 pixels.
