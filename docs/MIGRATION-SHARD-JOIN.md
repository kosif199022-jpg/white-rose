# Join pre-rendered frame ranges

The local White Rose CLI can assemble MP4 chunks from separate machines or jobs.
It copies the compressed video stream rather than re-encoding it. Before publishing
it decodes every input and compares all output frame hashes in presentation order.
This is decoded-pixel verification, not a claim that MP4 container bytes are identical.

Run `python -m white_rose.shard_join manifest.json assembled.mp4` with FFmpeg and ffprobe.
The manifest contains an integer `fps` (12–30) and a `shards` list. Each row contains:

- `file`: a distinct local MP4 path relative to the manifest.
- `start_frame` and `end_frame_exclusive`: zero-based frame interval, beginning at 0.
- `sha256`: lowercase SHA-256 of that MP4 (for example from `sha256sum`).

Ranges must already be ordered and contiguous. All parts must be video-only H.264
yuv420p at matching dimensions and frame rate. The tool writes a receipt with file
hashes and a digest of the decoded frame sequence. It refuses missing/changed frames,
mixed formats, gaps, and existing output paths. Limits: 2–16 parts, 30 seconds,
360 MB in total. It neither launches remote workers nor joins audio; add approved
audio using the existing audio/video pipeline after the join if needed.

Independent implementation of the frame-range assembly phase described in
[KOSIF Render Lab](https://github.com/kosif199022-jpg/kosif-render-lab/blob/1e0b9d9a692da26aadadfcbc843043459d67e498/README.md).
