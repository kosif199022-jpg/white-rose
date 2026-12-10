# Render a recorded pen path as video

`python -m white_rose.produce examples/stroke_ir/project.json feather.mp4`

Add a `stroke_ir` shot to an explicit production timeline. The shot's JSON
contains `strokes` (lists of points `[x, y, seconds, pressure]`), a declared
`source` with engine, licence and weights_licence, and optional paper/ink
RGB hex colors and compiler parameters. Coordinates are canvas pixels. Times
are relative to the start of the shot; a nonzero first time leaves the paper
empty, and pauses between strokes remain pauses. A point object with
`pen_down:false` separates spans without drawing a connection. Pressure
ranges from 0 to 1; points without it use the compiler's speed-derived
width and the receipt labels the difference. Timeline time itself is not
scaled. The last point must occur by the last moving frame, before any
reading hold.

This extends the existing White Rose StrokeIR compiler
(`white_rose/strokeir.py` at `24a83301923a287022d486039fc880ef0ecc4f7d`),
whose documented lineage is Living Pen's temporal stroke representation.
The MP4 uses interpolated point widths, not the mean-width SVG preview.
The shot receipt records first and last contact frames, compiled IR hash,
pressure mode and distinct source pictures. This renders authored or
recorded coordinates; it does not recover stroke order from a photo or
recognize text.
