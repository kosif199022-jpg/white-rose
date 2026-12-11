"""Demo for the video-shotcraft lesson (teach/repos/video-shotcraft.md).

Applies one shot recipe — drone-dive-landing, from the
space-camera-moves card of Vincentwei1021/video-shotcraft — using the
Living Pen engine module (engine/shotcraft.py). The recipe is our own
data; the demo renders Pillow preview frames (not the Remotion render,
which needs Node.js + the source repo) and checks the timing numbers
the card prescribes: pre-lift, an ease-in dive eating 82% of the
travel, an ease-out cushion for the last 18%, and a 36-frame hold.

Run:  python3 video_shotcraft_demo.py
Exit 0 on success. Outputs go to video_shotcraft_demo_out/ next to
this file.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "engine"))

from shotcraft import (  # noqa: E402
    get_recipe, list_recipes, plan_shot, render_shot_frame,
    render_shot_gif, shot_progress,
)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "video_shotcraft_demo_out")
SHOT = "drone-dive-landing"


def _gold_bbox(img):
    """Bounding box of the gold hero card in a rendered frame."""
    pixels = img.load()
    w, h = img.size
    xs, ys = [], []
    for y in range(h):
        for x in range(w):
            r, g, b = pixels[x, y][:3]
            if r > 180 and 150 < g < 200 and b < 110:  # gold (212,175,55)
                xs.append(x)
                ys.append(y)
    if not xs:
        return None
    return min(xs), min(ys), max(xs), max(ys)


def main():
    os.makedirs(OUT, exist_ok=True)
    print("recipes known: %s" % ", ".join(list_recipes()))
    recipe = get_recipe(SHOT)
    plan = plan_shot(SHOT)
    print("shot: %s (%s, %s energy)" % (SHOT, recipe["category"],
                                        recipe["energy"]))
    print("duration: %d frames = %.2fs @ %dfps"
          % (plan["total_frames"], plan["duration_s"], plan["fps"]))
    for ph in plan["phases"]:
        print("  %-22s frames %3d-%3d  %-15s share %+0.3f" % (
            ph["phase"], ph["start_frame"], ph["end_frame"],
            ph["easing"], ph["share_of_travel"]))

    # Timing assertions from the shot card itself.
    assert abs(shot_progress(SHOT, 0)) < 1e-9, "starts at rest"
    assert shot_progress(SHOT, 12) < 0, "pre-lift dips backwards first"
    assert abs(shot_progress(SHOT, 49) - 0.8155) < 0.02, "dive ate ~82%"
    assert abs(shot_progress(SHOT, 69) - 1.0) < 1e-9, "cushion completes"
    assert abs(shot_progress(SHOT, 104) - 1.0) < 1e-9, "hold stays put"
    print("timing checks OK: pre-lift <0, dive ~0.82 @f49, 1.0 @f69, hold to f104")

    # Rendered frames: the hero card must grow as the camera dives in.
    first = render_shot_frame(SHOT, 0)
    last = render_shot_frame(SHOT, 69)
    first.save(os.path.join(OUT, "frame_000.png"))
    last.save(os.path.join(OUT, "frame_069.png"))
    b0, b1 = _gold_bbox(first), _gold_bbox(last)
    assert b0 and b1, "hero card not found in a rendered frame"
    w0, w1 = b0[2] - b0[0], b1[2] - b1[0]
    assert w1 > w0 * 1.4, "hero did not grow on the dive (%d -> %d)" % (w0, w1)
    print("frame checks OK: hero width %d px @f0 -> %d px @f69 (dive-in)" % (w0, w1))

    gif = os.path.join(OUT, "drone-dive-landing.gif")
    n = render_shot_gif(SHOT, gif)
    print("rendered %d frames -> %s" % (n, gif))
    print("DEMO OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
