# Examples — what each one proves

Run everything from the program root. All three were verified on
2026-12-03 (see AGENT_BOOTSTRAP.md for the exact outputs).

## 1. draw_scene.py — draw a scene with the engine
    python3 examples/draw_scene.py
Renders the bundled sample rig scene with `LivingPen` and saves two
frames as PNG, through the deterministic job runner (JSON in, files
out, SHA-256 manifest). Output: `examples/output/draw-scene/`
(`rig-frame-000.png`, `rig-frame-012.png`, `manifest.json`).

## 2. teach_from_book.py — start a lesson from a book (scaffolding)
    python3 examples/teach_from_book.py examples/sample-text.txt
Reads a plain-text book, measures it, and writes a lesson SKELETON.
It does NOT teach anything by itself: the agent must read the book in
full, write rules in its own words, write and run code, and pass QA
before the lesson counts. Output: `examples/output/lessons/*.md`.

## 3. make_reel.py — minimal vertical title-cards reel (starter demo)
    python3 examples/make_reel.py
Renders Arabic lines as 1080x1920 gold title cards (PIL + raqm,
bundled Amiri-Bold) and assembles them into an H.264 MP4 with ffmpeg.
`--audio file.m4a` muxes audio with `-c:a copy` (never re-encoded).
Output: `examples/output/reel.mp4`.

This is a starter demo only. The real dua-reel pipeline needs the
private Red Rose repository, the approved footage library, the
reference's own audio, the V69 dua gate, and the owner's avatar for
the outro — none of those are in this package.
