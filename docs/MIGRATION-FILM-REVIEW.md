# Review sheet from the final film

Implements the sampling part of [Living Pen Video Shotcraft lesson rule 12](https://github.com/kosif199022-jpg/living-pen/blob/715b1cc20ac8b69e0d5b54ecbd67f4d5ed856bf0/teach/repos/video-shotcraft.md).
It supplies actual frames from the export for human review rather than declaring
the edit aesthetically approved.

After a local `white_rose.produce` run:
```sh
python -m white_rose.film_review film.mp4 film.receipt.json review.png
```

The tool checks that the MP4 matches the production receipt's hash and frame count,
then extracts exact frame indices: first, middle and last per shot. The sheet
labels each thumbnail with its frame and time. `review.qa.json` records the
source and sheet hashes, each thumbnail hash and the sampled positions.
The output is a preview, not a full-resolution or frame-by-frame approval.
Use FFmpeg, ffprobe and Pillow locally; no source repository is needed at runtime.
