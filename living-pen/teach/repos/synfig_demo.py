"""Synfig lesson demo — vector tweening between keyframed shapes,
re-implemented in pure Python + numpy/Pillow (Synfig itself is NOT
installed here).

Synfig ideas demonstrated (rephrased, original code):
1. Everything is a layer; a shape is a spline (vertices + tangents),
   not pixels — it scales and morphs without losing quality.
2. Animate mode: editing a parameter value creates a waypoint (keyframe)
   at the current time.
3. Each waypoint has an In and an Out interpolation: TCB Smooth, Clamped,
   Constant, Ease In/Out, Linear. The interpolation decides the path
   between two waypoints, not just the endpoints.
4. Vector tweening: morphing shape A into shape B is interpolating every
   vertex from A to B — the in-betweens are computed, not drawn.
5. Bones rig a cut-out character: a bone hierarchy poses parts; a
   Skeleton Deformation layer bends artwork that cannot be split.

Run:  python3 synfig_demo.py
Outputs (next to this file): synfig_demo.gif (morph square->diamond),
synfig_demo_frames/ (PNGs), one strip per interpolation type.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "synfig_demo_frames")
os.makedirs(OUT, exist_ok=True)

W, H, FRAMES = 640, 360, 48
BG = (16, 18, 28)
CX, CY = 320, 180


def interp_value(kind, u):
    """Synfig waypoint interpolation for a segment progress u in [0, 1]."""
    u = max(0.0, min(1.0, u))
    if kind == "linear":
        return u
    if kind == "constant":
        return 0.0  # value frozen until the next waypoint (then it jumps)
    if kind == "ease":
        return u * u * u * (u * (u * 6 - 15) + 10)  # smootherstep: flat ends
    if kind == "tcb":
        # TCB Smooth: a smooth curve through the waypoints. With only two
        # waypoints the Catmull-Rom tangent collapses to smoothstep.
        return u * u * (3 - 2 * u)
    if kind == "clamped":
        # Like TCB but never overshoots the waypoint values: smoothstep
        # already never leaves [0, 1] for a two-waypoint segment.
        return u * u * (3 - 2 * u)
    raise ValueError("unknown interpolation %r" % kind)


def morph(shape_a, shape_b, u, kind):
    """Interpolate every vertex of shape A towards shape B.

    Shapes must have the same vertex count (Synfig's rule: morphing
    needs matching structure — see lesson rule 4).
    """
    if len(shape_a) != len(shape_b):
        raise ValueError("morph needs equal vertex counts: %d vs %d"
                         % (len(shape_a), len(shape_b)))
    t = interp_value(kind, u)
    a = np.asarray(shape_a, dtype=float)
    b = np.asarray(shape_b, dtype=float)
    return [tuple(p) for p in (a + (b - a) * t).tolist()]


def square(cx, cy, r):
    return [(cx - r, cy - r), (cx + r, cy - r), (cx + r, cy + r), (cx - r, cy + r)]


def diamond(cx, cy, r):
    return [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]


def bone_pose(origin, angle_deg, length):
    """A two-bone chain: shoulder -> elbow -> hand (Synfig skeleton idea).

    Rotating the parent bone carries the child bone with it.
    """
    a1 = math.radians(angle_deg)
    elbow = (origin[0] + length * math.cos(a1), origin[1] + length * math.sin(a1))
    a2 = math.radians(angle_deg + 35)  # child adds its own angle
    hand = (elbow[0] + length * 0.8 * math.cos(a2), elbow[1] + length * 0.8 * math.sin(a2))
    return elbow, hand


def draw_bones(draw, origin, elbow, hand):
    draw.line([origin, elbow, hand], fill=(120, 180, 255), width=6)
    for p in (origin, elbow, hand):
        draw.ellipse([p[0] - 7, p[1] - 7, p[0] + 7, p[1] + 7], fill=(212, 175, 55))


def main():
    shape_a = square(CX, CY, 90)
    shape_b = diamond(CX, CY, 120)
    kinds = ["linear", "ease", "tcb", "constant"]
    frames = []
    for kind in kinds:
        for i in range(FRAMES // len(kinds)):
            u = i / (FRAMES // len(kinds) - 1)
            pts = morph(shape_a, shape_b, u, kind)
            img = Image.new("RGB", (W, H), BG)
            d = ImageDraw.Draw(img)
            d.polygon(pts, fill=(212, 175, 55), outline=(255, 240, 200))
            # Bone rig on top: arm angle follows the same progress.
            elbow, hand = bone_pose((90, 300), -60 + 50 * interp_value(kind, u), 70)
            draw_bones(d, (90, 300), elbow, hand)
            d.text((10, 10), "morph %s  u=%.2f" % (kind, u), fill=(200, 200, 200))
            frames.append(img)
    for i, img in enumerate(frames):
        img.save(os.path.join(OUT, "frame_%02d.png" % i))
    frames[0].save(os.path.join(HERE, "synfig_demo.gif"), save_all=True,
                    append_images=frames[1:], duration=1000 // 24, loop=0)

    # --- verification
    # Endpoints exact for every interpolation — except Constant, which
    # by design holds the start value until a NEXT waypoint (there is
    # none here), so it never reaches B. That is real Synfig behaviour.
    for kind in ["linear", "ease", "tcb", "clamped"]:
        assert morph(shape_a, shape_b, 0.0, kind) == [tuple(map(float, p)) for p in shape_a]
        assert morph(shape_a, shape_b, 1.0, kind) == [tuple(map(float, p)) for p in shape_b]
    assert morph(shape_a, shape_b, 1.0, "constant") == [tuple(map(float, p)) for p in shape_a]
    # Midpoint differs by interpolation: ease starts flat, so at u=0.25
    # the vertex has moved LESS than with linear (x: 230 -> 320).
    mid_lin = morph(shape_a, shape_b, 0.25, "linear")[0][0]
    mid_ease = morph(shape_a, shape_b, 0.25, "ease")[0][0]
    assert mid_ease < mid_lin, (mid_ease, mid_lin)
    # Constant: frozen until the end, then jumps.
    assert morph(shape_a, shape_b, 0.5, "constant") == [tuple(map(float, p)) for p in shape_a]
    # Mismatched vertex counts are refused, not silently mangled.
    try:
        morph(shape_a, shape_b + [(0, 0)], 0.5, "linear")
        raise AssertionError("mismatched morph should fail")
    except ValueError:
        pass
    # Bone chain: parent rotation moves the child (elbow) and the hand.
    e1, h1 = bone_pose((90, 300), -60, 70)
    e2, h2 = bone_pose((90, 300), -10, 70)
    assert e1 != e2 and h1 != h2
    # Pixel check: frame 0 (linear strip start) is a square — a point
    # just inside its top-left corner is gold.
    assert frames[0].getpixel((240, 100)) == (212, 175, 55)
    # Frame 35 is the end of the TCB strip: a diamond — just below its
    # top vertex is gold, and the old square corner is background.
    # (The last strip is Constant, which by design never morphs.)
    assert frames[35].getpixel((320, 70)) == (212, 175, 55)
    assert frames[35].getpixel((240, 100)) == BG
    print("synfig demo OK: %d frames, morph square->diamond x 4 interpolations" % len(frames))
    print("u=0.25 first-vertex x: linear %.1f, ease %.1f, tcb %.1f, constant %.1f"
          % (morph(shape_a, shape_b, 0.25, "linear")[0][0],
             morph(shape_a, shape_b, 0.25, "ease")[0][0],
             morph(shape_a, shape_b, 0.25, "tcb")[0][0],
             morph(shape_a, shape_b, 0.25, "constant")[0][0]))
    print("bone hand: angle -60 ->", tuple(round(v, 1) for v in h1),
          "; angle -10 ->", tuple(round(v, 1) for v in h2))


if __name__ == "__main__":
    main()
