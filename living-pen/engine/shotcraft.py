"""Shotcraft — motion-graphics shot recipes as data (Living Pen engine).

Re-implementation, in our own words and code, of the *ideas* taught by
Vincentwei1021/video-shotcraft (Apache-2.0): a library of tuned motion
recipes ("shot cards") for cinematic product videos, an 8-stage production
pipeline, and a case-law aesthetic QA list. No code was copied from that
repository; the recipes below are our own data structures capturing the
same *parameters* (durations, easings, camera moves, holds) so the Living
Pen can plan a shot, render explanatory Pillow frames, and hand a timed
plan to a renderer (Remotion, ffmpeg, or the Pen's own frame functions).

What works here, now (no extra installs):
    - shot recipes as plain data + validation
    - plan_shot(): a timed, frame-accurate shot plan (phases, holds, beats)
    - easing functions (linear / smooth / ease-in cubic / ease-out quint)
    - render_shot_frame(): Pillow illustration frames for a plan
What needs something else:
    - Real Remotion rendering needs Node.js + the Remotion project from
      the video-shotcraft repo (see the lesson in
      teach/repos/video-shotcraft.md). This module plans and previews;
      it does not render the final MP4 by itself. ffmpeg (present on
      this machine) can assemble the Pillow frames into a video.

Run the self-test / demo:
    python3 engine/shotcraft.py
"""

import json
import math
import os

from PIL import Image, ImageDraw

FPS_DEFAULT = 30

# ---------------------------------------------------------------- easings
# Each maps t in [0, 1] to progress in [0, 1]. These are the standard
# easing curves the shot cards rely on; written here from their maths,
# not copied from any source file.


def linear(t):
    """Constant speed. Reads as cheap/automatic — avoid for hero moves."""
    return max(0.0, min(1.0, float(t)))


def smooth(t):
    """Ease-in-out (3t^2 - 2t^3): still at both ends, fastest in the middle."""
    t = max(0.0, min(1.0, float(t)))
    return 3 * t * t - 2 * t * t * t


def ease_in_cubic(t):
    """Accelerating start (t^3): the dive that gets faster as it falls."""
    t = max(0.0, min(1.0, float(t)))
    return t * t * t


def ease_out_quint(t):
    """Long decelerating tail (1-(1-t)^5): the air-cushion landing."""
    t = max(0.0, min(1.0, float(t)))
    return 1.0 - (1.0 - t) ** 5


def ease_out_cubic(t):
    """Gentle landing (1-(1-t)^3)."""
    t = max(0.0, min(1.0, float(t)))
    return 1.0 - (1.0 - t) ** 3


EASINGS = {
    "linear": linear,
    "smooth": smooth,
    "ease-in-cubic": ease_in_cubic,
    "ease-out-quint": ease_out_quint,
    "ease-out-cubic": ease_out_cubic,
}

# ------------------------------------------------------------- shot recipes
# One recipe = one shot card, distilled to numbers. Fields:
#   category / energy / duration_frames / fps: identity + timing budget
#   camera: the single camera move (one move per shot, one progress value)
#   phases: [(name, start_frame, end_frame, easing, share_of_travel)]
#           shares sum to 1.0 across all phases (negative shares are the
#           small backward breaths: pre-lift, pre-pull, overshoot/settle);
#           hold phases have share 0.0 and exist so the eye can breathe.
#   notes: what the shot is for and its known pitfalls, in our own words.

SHOT_RECIPES = {
    "drone-dive-landing": {
        "category": "camera",
        "energy": "high",
        "duration_frames": 105,
        "fps": 30,
        "description": (
            "God's-eye view of a page lying flat, then a drone-style dive "
            "that lands on the hero card close-up. One progress value drives "
            "tilt, scale and position together, so it reads as one camera "
            "move, not three animations fighting."
        ),
        "camera": {
            "move": "dive",
            "tilt_deg": (72, 0),
            "scale": (0.42, 1.35),
            "hero_center": (518, 335),
        },
        "phases": [
            ("establish+pre-lift", 0, 24, "smooth", -0.025),
            ("dive", 24, 49, "ease-in-cubic", 0.8405),
            ("cushion", 49, 69, "ease-out-quint", 0.1845),
            ("hold", 69, 105, "linear", 0.0),
        ],
        "notes": (
            "The 82/18 split matters more than the frame counts: the dive "
            "eats 82% of the travel (from the -2.5% pre-lift to full "
            "travel), the cushion the last 18%. A big move like this may "
            "be used at most twice in one film."
        ),
    },
    "crash-zoom-punch": {
        "category": "effects",
        "energy": "high",
        "duration_frames": 90,
        "fps": 30,
        "description": (
            "One hard punch from the wide shot to a close-up in 6 frames, "
            "then a settle. Slow push says 'look at this'; a crash zoom "
            "says 'look at THIS'."
        ),
        "camera": {"move": "crash-zoom", "scale": (1.0, 2.6)},
        "phases": [
            ("hold-wide", 0, 30, "linear", 0.0),
            ("pre-pull", 30, 38, "smooth", -0.035),
            ("punch", 38, 44, "ease-in-cubic", 1.035),
            ("overshoot", 44, 47, "ease-out-cubic", 0.05),
            ("settle", 47, 52, "ease-out-cubic", -0.05),
            ("hold-close", 52, 90, "linear", 0.0),
        ],
        "notes": (
            "Longer than ~10 frames and the punch reads as an ordinary "
            "push-in. Motion blur belongs only on the punch frames."
        ),
    },
    "spotlight-hero-card": {
        "category": "camera",
        "energy": "low",
        "duration_frames": 90,
        "fps": 30,
        "description": (
            "A slow, calm push-in on one hero card while the rest of the "
            "scene dims. One subject, one complete arc: focus, approach, "
            "settle."
        ),
        "camera": {"move": "push-in", "scale": (1.0, 1.6)},
        "phases": [
            ("dim-surround", 0, 20, "smooth", 0.25),
            ("push-in", 20, 60, "smooth", 0.75),
            ("hold", 60, 90, "linear", 0.0),
        ],
        "notes": "Opening rule: one hero only. A crowd of dancing elements "
        "never carries a first impression.",
    },
    "card-stack-deal": {
        "category": "ui-entrance",
        "energy": "medium",
        "duration_frames": 75,
        "fps": 30,
        "description": (
            "A fanned stack of cards deals itself into place, each card "
            "landing faster than the last (hard acceleration), then a half "
            "second of stillness."
        ),
        "camera": {"move": "static", "scale": (1.0, 1.0)},
        "phases": [
            ("deal", 0, 60, "ease-in-cubic", 1.0),
            ("hold", 60, 75, "linear", 0.0),
        ],
        "notes": (
            "Group entrances must accelerate, never run at constant speed; "
            "constant speed reads as a cheap slide deck. Stagger the cards "
            "so the last one lands fastest."
        ),
    },
    "text-as-mask": {
        "category": "opening",
        "energy": "medium",
        "duration_frames": 60,
        "fps": 30,
        "description": (
            "The product shows through giant title letters: the title is a "
            "window, not a label on top of the picture."
        ),
        "camera": {"move": "static", "scale": (1.0, 1.0)},
        "phases": [
            ("reveal", 0, 30, "smooth", 1.0),
            ("hold", 30, 60, "linear", 0.0),
        ],
        "notes": "The wordmark must hold a full second once it lands, so "
        "the audience remembers it.",
    },
}


def list_recipes():
    """Names of the shot recipes this module knows, sorted."""
    return sorted(SHOT_RECIPES)


def get_recipe(name):
    """Return a deep copy of one recipe, or raise ValueError."""
    if name not in SHOT_RECIPES:
        raise ValueError(
            "unknown shot recipe %r; known: %s" % (name, ", ".join(list_recipes()))
        )
    return json.loads(json.dumps(SHOT_RECIPES[name]))


def validate_recipe(recipe):
    """Check a recipe's numbers are self-consistent; raise ValueError."""
    if recipe["duration_frames"] <= 0:
        raise ValueError("duration_frames must be positive")
    phases = recipe["phases"]
    if not phases:
        raise ValueError("recipe needs at least one phase")
    if phases[0][1] != 0:
        raise ValueError("first phase must start at frame 0")
    if phases[-1][2] != recipe["duration_frames"]:
        raise ValueError("last phase must end at duration_frames")
    for i in range(1, len(phases)):
        if phases[i][1] != phases[i - 1][2]:
            raise ValueError("phases must be contiguous, gap at phase %d" % i)
    for _name, _s, _e, easing, _share in phases:
        if easing not in EASINGS:
            raise ValueError("unknown easing %r" % easing)
    moving = sum(share for (_n, _s, _e, _e2, share) in phases)
    if not 0.99 <= moving <= 1.01:
        raise ValueError("phase shares must sum to 1.0, got %.3f" % moving)
    return True


def plan_shot(name, fps=30, width=1920, height=1080):
    """Build a timed, frame-accurate plan for one shot recipe.

    Returns a dict: recipe name, category, energy, fps, frame size,
    total duration in seconds, and a per-phase table with start/end
    frames and seconds. Raises ValueError on an unknown recipe.
    """
    recipe = get_recipe(name)
    validate_recipe(recipe)
    total_frames = recipe["duration_frames"]
    phases = []
    for pname, start, end, easing, share in recipe["phases"]:
        phases.append({
            "phase": pname,
            "start_frame": start,
            "end_frame": end,
            "start_s": round(start / fps, 3),
            "end_s": round(end / fps, 3),
            "easing": easing,
            "share_of_travel": share,
        })
    return {
        "shot": name,
        "category": recipe["category"],
        "energy": recipe["energy"],
        "fps": fps,
        "width": width,
        "height": height,
        "total_frames": total_frames,
        "duration_s": round(total_frames / fps, 3),
        "description": recipe["description"],
        "camera": recipe["camera"],
        "phases": phases,
        "notes": recipe["notes"],
    }


def shot_progress(name, frame):
    """Camera travel progress p in [0, 1] for `frame` of recipe `name`.

    Follows the recipe's phases: the pre-lift dips slightly negative,
    the moving phases consume their share with their easing, and the
    hold phase stays at 1.0. Frames outside the range are clamped.
    """
    recipe = get_recipe(name)
    validate_recipe(recipe)
    frame = max(0, min(int(frame), recipe["duration_frames"]))
    p = 0.0
    for _pname, start, end, easing, share in recipe["phases"]:
        if frame < start:
            break
        span = max(1, end - start)
        local = max(0.0, min(1.0, (frame - start) / span))
        eased = EASINGS[easing](local)
        # Every phase adds its (possibly negative) share: pre-lift and
        # overshoot/settle are small backward breaths, not replacements.
        p = p + share * eased if frame < end else p + share
        if frame < end:
            break
    return max(-0.05, min(1.05, p))


def render_shot_frame(name, frame, width=640, height=360):
    """Render one explanatory Pillow frame of a shot plan.

    Draws a flat "page" (dark panel + hero card + side cards) and moves
    the camera over it: scale interpolates between the recipe's camera
    scale range by progress p, centred on the hero card. This is a
    preview of the plan's timing, not the final Remotion render.
    """
    recipe = get_recipe(name)
    p = shot_progress(name, frame)
    cam = recipe["camera"]
    s0, s1 = cam.get("scale", (1.0, 1.0))
    scale = s0 + (s1 - s0) * max(0.0, p)
    img = Image.new("RGB", (width, height), (16, 18, 28))
    d = ImageDraw.Draw(img)
    # The "page": a panel that grows/shrinks with the camera scale.
    pw, ph = int(width * 0.8 * scale), int(height * 0.8 * scale)
    cx, cy = width // 2, height // 2
    x0, y0 = cx - pw // 2, cy - ph // 2
    d.rounded_rectangle([x0, y0, x0 + pw, y0 + ph], radius=18,
                        fill=(38, 44, 62), outline=(212, 175, 55), width=3)
    # Hero card (left-top of the page) + two side cards.
    hw, hh = int(pw * 0.42), int(ph * 0.42)
    hx0, hy0 = x0 + int(pw * 0.06), y0 + int(ph * 0.08)
    d.rounded_rectangle([hx0, hy0, hx0 + hw, hy0 + hh], radius=12,
                        fill=(212, 175, 55))
    d.rounded_rectangle([hx0 + hw + int(pw * 0.05), hy0,
                         x0 + pw - int(pw * 0.06), hy0 + hh // 2],
                        radius=10, fill=(70, 90, 130))
    d.rounded_rectangle([hx0 + hw + int(pw * 0.05), hy0 + hh // 2 + 8,
                         x0 + pw - int(pw * 0.06), hy0 + hh],
                        radius=10, fill=(90, 70, 110))
    # Progress bar + label so the timing is visible on the frame itself.
    bar_w = width - 40
    d.rectangle([20, height - 26, 20 + bar_w, height - 14],
                fill=(40, 44, 58))
    d.rectangle([20, height - 26, 20 + int(bar_w * max(0.0, p)), height - 14],
                fill=(212, 175, 55))
    d.text((20, 12), "%s  frame %d/%d  p=%.3f" % (
        name, frame, recipe["duration_frames"], p), fill=(235, 235, 235))
    return img


def render_shot_gif(name, path, width=640, height=360, step=3):
    """Render a recipe's frames (every `step` frames) to an animated GIF."""
    recipe = get_recipe(name)
    frames = [render_shot_frame(name, f, width, height)
              for f in range(0, recipe["duration_frames"] + 1, step)]
    frames[0].save(path, save_all=True, append_images=frames[1:],
                   duration=100, loop=0)
    return len(frames)


def _self_test():
    out_dir = "/tmp/shotcraft_demo"
    os.makedirs(out_dir, exist_ok=True)
    for name in list_recipes():
        validate_recipe(get_recipe(name))
        plan = plan_shot(name)
        assert plan["total_frames"] == get_recipe(name)["duration_frames"]
        assert abs(shot_progress(name, 0)) <= 0.05
        assert abs(shot_progress(name, plan["total_frames"]) - 1.0) < 1e-9, name
    # The drone dive's signature numbers: 82% of travel by frame 49,
    # full travel by frame 69, still 1.0 at the end (hold).
    assert abs(shot_progress("drone-dive-landing", 49) - 0.82) < 0.02
    assert abs(shot_progress("drone-dive-landing", 69) - 1.0) < 1e-9
    assert abs(shot_progress("drone-dive-landing", 104) - 1.0) < 1e-9
    # Crash zoom: nothing moves during the wide hold, punch lands by f49.
    assert abs(shot_progress("crash-zoom-punch", 10)) < 1e-9
    assert shot_progress("crash-zoom-punch", 44) > 0.9
    gif = os.path.join(out_dir, "drone-dive-landing.gif")
    n = render_shot_gif("drone-dive-landing", gif)
    plan = plan_shot("drone-dive-landing")
    print("shotcraft self-test OK")
    print("  recipes:", ", ".join(list_recipes()))
    print("  drone-dive-landing plan: %d frames = %.2fs @ %dfps" % (
        plan["total_frames"], plan["duration_s"], plan["fps"]))
    for ph in plan["phases"]:
        print("    %-22s frames %3d-%3d  %-15s share %+0.3f" % (
            ph["phase"], ph["start_frame"], ph["end_frame"],
            ph["easing"], ph["share_of_travel"]))
    print("  rendered %d frames -> %s" % (n, gif))
    return True


if __name__ == "__main__":
    _self_test()
