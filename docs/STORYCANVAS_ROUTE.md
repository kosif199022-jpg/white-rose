# Export chapters for one storyboard branch

Prepare a JSON object with `scene` (the StoryCanvas compiler inputs) and `route`
(the ordered node IDs from start to end, including each selected decision).
Every hop must use a declared flow, branch, or merge edge. The export uses only
the chosen route, even when other branches exist on the same board.

```sh
python -m white_rose.storycanvas_route job.json chapters.ffmetadata
ffmpeg -i matched-cut.mp4 -f ffmetadata -i chapters.ffmetadata \
  -map 0:v:0 -map '0:a:0?' -map_chapters 1 -c copy chaptered.mp4
```

Shot and scene nodes need a nonblank label and a positive duration in whole
milliseconds. Start, decision, and end markers contribute no time. The chapter
clock begins at zero; titles are written in UTF-8. This does not make the edit
or choose a branch. Use it only on a cut whose timings match the selected route,
and verify with `ffprobe -show_chapters chaptered.mp4`.
