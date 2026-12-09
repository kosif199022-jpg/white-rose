# Timed SVG compositing over video
A project-local SVG can now be composited onto an existing clip with transparency. This is the same restricted geometric SVG vocabulary as the standalone Inkscape path, not general SVG/CSS/text execution.

```json
{
  "kind": "clip", "source": "scene.mp4", "frames": 84,
  "vector_overlay": {
    "source": "frame-art.svg", "start_frame": 14, "end_frame_exclusive": 70
  }
}
```

Frames are relative to the shot and numbered from zero after project FPS normalization. Frame 14 shows the art and frame 70 no longer does. The clip must already match the project's coded canvas dimensions with square pixels. Bake rotation into the footage before importing. SVG art is rasterized once by Inkscape against a transparent page; the overlay preserves the moving footage in transparent areas and blends semi-transparent artwork. FFmpeg encodes the image; the clip's embedded audio is not included, as with other imported clips. Set project sound separately. The shot receipt contains the exact authored range and source/PNG fingerprints.

Requirements: local Inkscape, FFmpeg and ffprobe. No trim inference, generated masks, fade, camera tracking, auto-reframe, reading holds or automatic beat-cut snapping. The normal project caption and montage stages run after compositing. Already-encoded colors may vary slightly due to video compression and color conversion.

Independent implementation informed by the separation of geometry and alpha compositing in [Living Pen, pinned README § nib math](https://github.com/kosif199022-jpg/living-pen/blob/66e7ca7872ac763009a977b6e198fbaaaed33e44/engine/living_pen/README.md#L17). This is an additional production use of existing Inkscape, not a newly integrated language.
