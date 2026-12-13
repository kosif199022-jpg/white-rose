"""Living Pen — film_character: procedural character animation.

Simple original figures (a walker, a bird) animated as NumPy RGBA
sprites, built from the engine's own rules:

- walk cycle: legs and arms swing on a sine phase (two steps per cycle),
  the body bobs on the same phase — the action line of the walk is the
  S-curve from ``gesture.sigmoid_action_line``.
- gait solver: a walk *solved* from leg reach instead of posed by sine
  swing — hip height from the stance leg's reach, two-bone knee IK,
  heel peel (heel strike / flat / toe-off foot pitch), so a walk with
  the wrong stride or a foot under the floor fails the check instead
  of rendering wrong.
- idle breathing: squash & stretch with area preserved, using
  ``squash_stretch.deform_axes`` — the body stretches tall on the
  in-breath and settles on the out-breath.
- head turn: the head is squeezed horizontally and its features
  re-seated, so the turn reads without redrawing the figure.
- arm wave: one arm raised and swung on a sine.
- blink: the eyes close for a short window on a schedule.

All drawing is from scratch with Pillow on an RGBA canvas; figures are
deliberately simple geometric originals — no likeness of any real
person or of the user's two characters. Everything is deterministic:
the same (t, params) always gives the same sprite.
"""

from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw

from gesture import sigmoid_action_line
from motion_tracks import sample as _sample_track
from motion_tracks import underdamped_spring as _underdamped_spring
from squash_stretch import deform_axes

__all__ = [
    "WALKER_PALETTE",
    "draw_walker",
    "walk_cycle_phase",
    "walk_position",
    "breathing_stretch",
    "apply_squash_stretch",
    "head_turn_offset",
    "draw_bird",
    "bird_on_c_curve",
    "blink_open",
    "arm_wave_angle",
    # Pose-grid spring player (open-3d-skills cursor-rig model).
    "BEAN_HEAD",
    "POSE_GRID",
    "bean_head_ellipse",
    "pose_spring_settle",
    "pose_at_time",
    "pose_grid_player",
    "live_blink_schedule",
    "blink_open_live",
    # Live-face recipe (rossark-motion-skill study, MIT — model only).
    "LIVE_FACE",
    "LIVE_FACE_FEELINGS",
    "live_face_plan",
    "live_face_check",
    "live_face_sample",
    "live_face_report",
    "live_face_text",
    # Follow-through by delay (rossark-motion-skill study, MIT — model).
    "FOLLOW_THROUGH",
    "follow_through_plan",
    "follow_through_check",
    "follow_through_sample",
    "follow_through_report",
    "follow_through_text",
    "weight_prune_plan",
    "bounded_profile_plan",
    "semantic_layer_plan",
    "drawing_order_plan",
    # Gait solver (JDhruv14/line-art-animation study, MIT -- model
    # only, no code copied): solved walk from leg reach.
    "GAIT_STANCE_FRACTION",
    "GAIT_HEEL_STRIKE_PITCH_DEG",
    "GAIT_TOE_OFF_PITCH_DEG",
    "GAIT_FOOT_CLEARANCE",
    "GAIT_KNEE_SOFTNESS",
    "GAIT_HIP_MIN_FRACTION",
    "GAIT_HIP_WARN_FRACTION",
    "GAIT_PITCH_LIMIT_DEG",
    "GAIT_MAX_KNEE_FLEX_DEG",
    "GAIT_FOOT_PITCH_KEYS",
    "gait_solver_plan",
    "gait_solve",
    "gait_solver_check",
    "gait_solver_report",
    "gait_solver_text",
    # Audit 2026-12-09: live public functions that were missing from
    # __all__ -- `from film_character import *` silently dropped them.
    "avatar_idle_pose",
    "avatar_output_plan",
    "avatar_part_plan",
    "blend1d_weights",
    "coedit_conflict_plan",
    "coordinate_accuracy_check",
    "duplicate_frame_plan",
    "editable_scene_plan",
    "face_anchor_check",
    "history_stack_plan",
    "illustration_layer_plan",
    "inbetween_plan",
    "layer_state_at",
    "layer_timeline_plan",
    "mesh_weight_plan",
    "nine_slice_plan",
    "pose_review_plan",
    "shared_timeline_plan",
    "shot_cache_plan",
    "silhouette_iou",
    "solo_visibility_plan",
    "state_machine_plan",
    "symbol_swap_plan",
    "timeline_motion_value",
]

# A plain, original walker: teal tunic, ochre head, dark legs.
WALKER_PALETTE = {
    "skin": (232, 190, 150, 255),
    "tunic": (38, 120, 118, 255),
    "legs": (52, 52, 60, 255),
    "shoes": (120, 60, 40, 255),
    "outline": (28, 28, 32, 255),
}

# Sprite canvas is 200x260 (w x h); the walker's feet sit at y=250.
_SPRITE_W, _SPRITE_H = 200, 260
_GROUND_Y = 250
_HIP = (100, 150)
_SHOULDER = (100, 100)
_HEAD_C = (100, 62)
_HEAD_R = 26


def walk_cycle_phase(t, steps_per_second=2.0):
    """Walk phase in [0, 1): one full cycle is two steps."""
    return (float(t) * float(steps_per_second) / 2.0) % 1.0


def walk_position(t, start_x, speed_px_s):
    """Horizontal position of a walker moving at constant speed."""
    return float(start_x) + float(speed_px_s) * float(t)


def breathing_stretch(t, breaths_per_second=0.25, amount=0.06):
    """Squash-and-stretch factor for idle breathing at time *t*.

    1.0 is neutral; >1 is stretched tall (in-breath), <1 is settled.
    Uses the area-preserving rule: the companion width factor is
    ``1 / stretch`` (see ``squash_stretch.deform_axes``).
    """
    return 1.0 + float(amount) * math.sin(
        2.0 * math.pi * float(breaths_per_second) * float(t))


def _limb_points(origin, angle_deg, length):
    """End point of a limb of *length* swung *angle_deg* from vertical."""
    a = math.radians(float(angle_deg))
    return (origin[0] + length * math.sin(a),
            origin[1] + length * math.cos(a))


def draw_walker(phase=0.0, blink=False, wave=False, head_turn=0.0,
                palette=None):
    """Draw the walker sprite at walk *phase* in [0, 1).

    *blink* closes the eyes, *wave* raises the right arm in a wave,
    *head_turn* in [-1, 1] turns the head (features shift, head
    squeezes). Returns a ``uint8`` RGBA array, 260 rows x 200 cols.
    The walker's ground contact point is the bottom centre.
    """
    pal = dict(WALKER_PALETTE)
    if palette:
        pal.update(palette)
    img = Image.new("RGBA", (_SPRITE_W, _SPRITE_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    out = pal["outline"]
    # The S-curve action line of the walk: body lean follows it.
    _, s_line = sigmoid_action_line(11)
    lean = (float(s_line[5]) - 0.5) * 8.0  # small, signed lean in px
    hip = (_HIP[0] + lean, _HIP[1])
    shoulder = (_SHOULDER[0] + lean, _SHOULDER[1])

    swing = math.sin(2.0 * math.pi * float(phase))
    leg_swing_deg = 28.0
    arm_swing_deg = 20.0
    bob = 3.0 * abs(math.cos(2.0 * math.pi * float(phase)))

    # Legs (back leg first so the front leg draws over it).
    for sign, colour in ((-1, pal["legs"]), (1, pal["legs"])):
        knee = _limb_points(hip, sign * swing * leg_swing_deg, 52)
        foot = _limb_points(knee, sign * swing * leg_swing_deg * 0.5, 48)
        d.line([hip, knee, foot], fill=colour, width=11)
        d.ellipse([foot[0] - 9, foot[1] - 5, foot[0] + 11, foot[1] + 5],
                  fill=pal["shoes"], outline=out, width=2)
    # Body: tunic, slightly bobbing.
    top = (shoulder[0], shoulder[1] - bob)
    d.line([top, hip], fill=pal["tunic"], width=34)
    d.ellipse([top[0] - 20, top[1] - 6, top[0] + 20, top[1] + 26],
              fill=pal["tunic"], outline=out, width=2)
    # Arms.
    if wave:
        # Right arm raised, waving; left arm rests.
        ang = arm_wave_angle(phase)
        hand = _limb_points((shoulder[0] + 16, top[1] + 8), -55 + ang, 46)
        d.line([(shoulder[0] + 16, top[1] + 8), hand], fill=pal["tunic"],
               width=10)
        d.ellipse([hand[0] - 6, hand[1] - 6, hand[0] + 6, hand[1] + 6],
                  fill=pal["skin"], outline=out, width=2)
        d.line([(shoulder[0] - 16, top[1] + 8),
                (shoulder[0] - 24, top[1] + 44)], fill=pal["tunic"],
               width=10)
    else:
        for sign in (-1, 1):
            hand = _limb_points(
                (shoulder[0] + sign * 16, top[1] + 8),
                -sign * swing * arm_swing_deg, 46)
            d.line([(shoulder[0] + sign * 16, top[1] + 8), hand],
                   fill=pal["tunic"], width=10)
            d.ellipse([hand[0] - 6, hand[1] - 6, hand[0] + 6, hand[1] + 6],
                      fill=pal["skin"], outline=out, width=2)
    # Head, turned by head_turn in [-1, 1].
    turn = max(-1.0, min(1.0, float(head_turn)))
    hc = (_HEAD_C[0] + turn * 6.0, _HEAD_C[1] - bob)
    rx = _HEAD_R * (1.0 - 0.18 * abs(turn))
    d.ellipse([hc[0] - rx, hc[1] - _HEAD_R, hc[0] + rx, hc[1] + _HEAD_R],
              fill=pal["skin"], outline=out, width=2)
    # Eyes: dots, or a line when blinking.
    for ex in (-9, 9):
        exx = hc[0] + ex + turn * 5.0
        ey = hc[1] - 4
        if blink:
            d.line([(exx - 5, ey), (exx + 5, ey)], fill=out, width=2)
        else:
            d.ellipse([exx - 3, ey - 3, exx + 3, ey + 3], fill=out)
    # Mouth.
    d.arc([hc[0] - 8 + turn * 3, hc[1] + 6, hc[0] + 8 + turn * 3,
           hc[1] + 16], start=0, end=180, fill=out, width=2)
    return np.asarray(img)


def apply_squash_stretch(sprite, stretch):
    """Deform an RGBA sprite vertically by *stretch*, area preserved.

    Uses ``squash_stretch.deform_axes`` for the factors, then a Pillow
    affine scale about the sprite's ground point (bottom centre), so
    the feet stay planted. Returns a new RGBA array, same size.
    """
    s = float(stretch)
    if s <= 0:
        raise ValueError("stretch must be positive")
    a, b = deform_axes(1.0, 1.0, s)
    sx, sy = a, b  # width factor, height factor (area preserved)
    img = Image.fromarray(np.asarray(sprite))
    w, h = img.size
    # Scale about the ground point: new = ground + (old - ground) * f.
    # Pillow affine maps output -> input, so invert the factors.
    gx, gy = w / 2.0, h - 1.0
    a11, a22 = 1.0 / sx, 1.0 / sy
    coeffs = (a11, 0.0, gx - a11 * gx,
              0.0, a22, gy - a22 * gy)
    out = img.transform((w, h), Image.AFFINE, coeffs,
                        resample=Image.BICUBIC)
    return np.asarray(out)


def head_turn_offset(head_turn, base_x=0.0):
    """Feature x-offset (px) for a head turn in [-1, 1]."""
    turn = max(-1.0, min(1.0, float(head_turn)))
    return base_x + turn * 5.0


def blink_open(t, blink_times, blink_duration=0.12):
    """True when the eyes are open at time *t*.

    *blink_times* is a list of blink start times (seconds); the eyes
    are closed for *blink_duration* after each start.
    """
    t = float(t)
    for start in blink_times:
        if float(start) <= t < float(start) + float(blink_duration):
            return False
    return True


def arm_wave_angle(phase):
    """Wave angle (degrees) of the raised hand at walk *phase*."""
    return 18.0 * math.sin(2.0 * math.pi * float(phase) * 2.0)


# ---------------------------------------------------------------------------
# Pose-grid spring player.
#
# Modelled on the cursor-rig pose-grid + spring player from the
# open-3d-skills study: whole contact poses are drawn first and held in
# a grid; the player springs a pose into place after each cut, and
# poses switch by CUT — never crossfade (a crossfade between two
# contact poses reads as a melt, not a move). Blinks are live: a
# deterministic schedule, not a fixed timer.
# ---------------------------------------------------------------------------

# Bean-head proportions: the head is a bean — taller than wide, with
# the cheek bulge low. Width/height ratio 0.84; the head is 1 unit of
# a 7.5-unit figure (head 1, neck 0.25, torso 2.5, legs 3.75).
BEAN_HEAD = {"width_height_ratio": 0.84, "cheek_bulge": 0.18,
             "head_units": 1.0, "neck_units": 0.25,
             "torso_units": 2.5, "legs_units": 3.75,
             "figure_units": 7.5}


def bean_head_ellipse(head_height):
    """Bean-head ellipse radii (rx, ry) for a head of *head_height* px.

    ry is half the height; rx is 0.84 * ry (the bean is taller than
    wide); the cheek bulge (0.18 of the height) sits below centre.
    """
    h = float(head_height)
    if h <= 0:
        raise ValueError("head_height must be positive")
    ry = h / 2.0
    rx = BEAN_HEAD["width_height_ratio"] * ry
    return rx, ry


# Pose grid: whole contact poses as joint-angle dicts (degrees).
# Keys are the pose's joints; values are the pose's angles.
POSE_GRID = {
    "idle": {"leg_l": 0.0, "leg_r": 0.0, "arm_l": 0.0, "arm_r": 0.0,
             "lean": 0.0, "head": 0.0},
    "walk-a": {"leg_l": 28.0, "leg_r": -28.0, "arm_l": -20.0,
               "arm_r": 20.0, "lean": 4.0, "head": 0.0},
    "walk-b": {"leg_l": -28.0, "leg_r": 28.0, "arm_l": 20.0,
               "arm_r": -20.0, "lean": 4.0, "head": 0.0},
    "wave": {"leg_l": 0.0, "leg_r": 0.0, "arm_l": 0.0, "arm_r": -125.0,
             "lean": 0.0, "head": 8.0},
    "point": {"leg_l": 0.0, "leg_r": 0.0, "arm_l": 0.0, "arm_r": -90.0,
              "lean": 6.0, "head": 12.0},
    "reach": {"leg_l": 10.0, "leg_r": -10.0, "arm_l": -70.0,
              "arm_r": -70.0, "lean": 10.0, "head": -6.0},
    "crouch": {"leg_l": 55.0, "leg_r": 55.0, "arm_l": 25.0,
               "arm_r": 25.0, "lean": 18.0, "head": -10.0},
    "look-up": {"leg_l": 0.0, "leg_r": 0.0, "arm_l": 0.0, "arm_r": 0.0,
                "lean": -8.0, "head": -18.0},
}


def pose_spring_settle(t_since_cut, stiffness=200.0, damping=12.0,
                       mass=0.6, overshoot=0.08):
    """Settle factor of a pose after a cut, at *t_since_cut* seconds.

    An under-damped spring from 1 + *overshoot* (the pose lands
    slightly big) settling to exactly 1.0. At t = 0 the factor is
    1 + overshoot; it overshoots below 1 once (under-damped) and then
    converges. Multiply the pose's scale by this factor — the pose
    itself never blends toward another pose.
    """
    if float(t_since_cut) < 0:
        raise ValueError("t_since_cut must be non-negative")
    # Spring from x0 = 1 + overshoot toward target 1.0.
    return _underdamped_spring(float(t_since_cut), 1.0, stiffness,
                               damping, mass, x0=1.0 + float(overshoot),
                               v0=0.0)


def pose_at_time(grid, schedule, t):
    """The pose active at time *t*, by CUT — never crossfade.

    ``grid`` maps pose names to joint dicts; ``schedule`` is a list of
    ``(start_s, pose_name)`` sorted by start. Returns ``(pose_name,
    joints, t_since_cut)``: the joints are the pose's own values
    exactly (a cut jumps, it does not blend). Raises KeyError for an
    unknown pose name and ValueError when *t* precedes the schedule.
    """
    t = float(t)
    if not schedule:
        raise ValueError("schedule must not be empty")
    current = None
    cut_at = None
    for start, name in sorted(schedule, key=lambda s: float(s[0])):
        if float(start) <= t:
            current = name
            cut_at = float(start)
        else:
            break
    if current is None:
        raise ValueError("time %.2f precedes the first pose" % t)
    if current not in grid:
        raise KeyError("unknown pose %r" % (current,))
    return current, dict(grid[current]), t - cut_at


def pose_grid_player(grid, schedule, t, stiffness=200.0, damping=12.0,
                     mass=0.6):
    """Play the pose grid at time *t*: cut to the pose, spring-settle it.

    Returns ``{"pose", "joints", "settle", "t_since_cut"}`` — the
    joints are the cut pose's exact values and ``settle`` is the
    spring factor from :func:`pose_spring_settle` (1.0 once settled).
    """
    name, joints, since = pose_at_time(grid, schedule, t)
    settle = pose_spring_settle(since, stiffness, damping, mass)
    return {"pose": name, "joints": joints, "settle": settle,
            "t_since_cut": since}


def live_blink_schedule(duration_s, seed=7, min_gap=2.5, max_gap=5.5):
    """Deterministic live blink schedule for *duration_s* seconds.

    Blink starts are drawn from a seeded RNG (uniform gaps between
    *min_gap* and *max_gap* seconds) — live, irregular blinks, but
    the same seed always gives the same schedule. Returns a list of
    start times in seconds.
    """
    import random

    total = float(duration_s)
    if total <= 0:
        raise ValueError("duration must be positive")
    if not (0 < float(min_gap) <= float(max_gap)):
        raise ValueError("blink gaps must satisfy 0 < min <= max")
    rng = random.Random(seed)
    times = []
    t = rng.uniform(float(min_gap), float(max_gap))
    while t < total:
        times.append(round(t, 3))
        t += rng.uniform(float(min_gap), float(max_gap))
    return times


def blink_open_live(t, duration_s, seed=7, blink_duration=0.12):
    """True when the eyes are open at time *t*, on the live schedule."""
    return blink_open(t, live_blink_schedule(duration_s, seed=seed),
                      blink_duration=blink_duration)


def draw_bird(wing_phase=0.0, size=64, colour=(40, 40, 48, 255)):
    """A small procedural bird sprite (body + two flapping wings).

    *wing_phase* in [0, 1) drives the flap: wings up at 0.25, down at
    0.75. Returns a ``uint8`` RGBA array, *size* x *size*.
    """
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = size / 2.0, size / 2.0
    flap = math.sin(2.0 * math.pi * float(wing_phase))
    # Wings first (behind the body).
    for sign in (-1, 1):
        tip_y = cy - 14 - sign * 0  # wings rise/fall together
        tip_y = cy - 10 - flap * 14
        d.polygon([(cx - 6 * sign, cy - 2),
                   (cx - 26 * sign, tip_y),
                   (cx - 4 * sign, cy + 6)],
                  fill=colour)
    # Body: a slim ellipse with a tail and a beak.
    d.ellipse([cx - 16, cy - 6, cx + 16, cy + 6], fill=colour)
    d.polygon([(cx - 16, cy - 2), (cx - 28, cy - 8), (cx - 28, cy + 4)],
              fill=colour)
    d.polygon([(cx + 16, cy - 2), (cx + 24, cy + 1), (cx + 16, cy + 3)],
              fill=(214, 148, 60, 255))
    d.ellipse([cx + 8, cy - 4, cx + 11, cy - 1], fill=(255, 255, 255, 255))
    return np.asarray(img)


def bird_on_c_curve(t, duration, frame_size, margin=0.08):
    """Bird position on a C-curve across the frame at time *t*.

    The flight path is the C-curve from ``gesture.c_curve_points``
    (one-signed curvature — a single smooth bend, like a bird rising
    then settling). Returns ``(x, y)`` in pixels and the path tangent
    angle in degrees. *frame_size* is ``(width, height)``.
    """
    from gesture import c_curve_points

    w, h = float(frame_size[0]), float(frame_size[1])
    frac = max(0.0, min(1.0, float(t) / float(duration)))
    xs, ys = c_curve_points(200, centre=(0.5, 0.42), radius=0.42,
                            start_deg=-160.0, end_deg=-20.0)
    # Map curve space to the frame: x sweeps left->right, y is sky band.
    x = margin * w + frac * (1.0 - 2.0 * margin) * w
    idx = min(199, max(0, int(frac * 199)))
    y = h * (0.08 + float(ys[idx]) * 0.5)
    # Tangent angle from neighbouring curve points.
    i0 = max(0, idx - 2)
    i1 = min(199, idx + 2)
    dx = xs[i1] - xs[i0]
    dy = ys[i1] - ys[i0]
    angle = math.degrees(math.atan2(-dy, dx)) if (dx or dy) else 0.0
    return x, y, angle


def shot_cache_plan(shots, cache=None):
    """Decide which shots must re-render (content-hash cache model).

    *shots* is a list of dicts each with ``id`` and JSON-able ``inputs``
    (script line, character, camera, timing...).  *cache* maps shot id
    to the hash stored from the previous render.  A shot re-renders
    only when its input hash differs from the cached one, so editing
    one line re-renders one shot, not the film.  Returns per-shot
    ``{id, hash, action}`` plus render/reuse counts.
    """
    import hashlib
    import json

    cache = cache or {}
    plan, render, reuse = [], 0, 0
    for shot in shots:
        blob = json.dumps(shot.get("inputs", {}), sort_keys=True,
                          default=str).encode()
        digest = hashlib.sha256(blob).hexdigest()[:16]
        action = "reuse" if cache.get(shot["id"]) == digest else "render"
        render += action == "render"
        reuse += action == "reuse"
        plan.append({"id": shot["id"], "hash": digest, "action": action})
    return {"plan": plan, "render": render, "reuse": reuse}


def silhouette_iou(mask_a, mask_b, warn_above=0.85):
    """Intersection-over-union of two character silhouettes.

    Two characters on screen together should read as different shapes;
    a high IoU means their outlines are near-identical and viewers may
    confuse them.  Masks are nested 0/1 (or bool) rows of equal shape.
    Returns the IoU score and whether it warns.
    """
    rows_a = [list(r) for r in mask_a]
    rows_b = [list(r) for r in mask_b]
    if len(rows_a) != len(rows_b) or any(
            len(a) != len(b) for a, b in zip(rows_a, rows_b)):
        raise ValueError("silhouette masks must have equal shape")
    inter = union = 0
    for ra, rb in zip(rows_a, rows_b):
        for a, b in zip(ra, rb):
            inter += bool(a) and bool(b)
            union += bool(a) or bool(b)
    iou = inter / union if union else 1.0
    return {"iou": round(iou, 4), "warn": iou > warn_above,
            "distinct": iou <= warn_above}


# --- Layered avatar parts + scripted idle (from-scratch model) ---
# A 2D avatar is separated parts (hair/eyes/mouth/clothing...) each with
# a measured anchor, drawn back-to-front and deformed per frame; when
# no driver (pointer/tracking) is present a scripted idle loop keeps
# it alive and must return exactly to its start pose to loop cleanly.
AVATAR_PARTS = ("back_hair", "body", "clothing", "face", "eyes",
                "mouth", "front_hair", "accessory")


def avatar_part_plan(parts, canvas=(1080, 1920)):
    """Validate/order layered avatar parts by their measured anchors.

    *parts* maps part name -> {anchor:(x,y) in 0..1 canvas fractions,
    sway:0..1 how much it follows head motion}. Required parts are
    body/face/eyes/mouth; unknown names, missing required parts and
    out-of-canvas anchors are errors. Returns draw order (back to
    front) with per-part anchor pixels and sway.
    """
    if not isinstance(parts, dict) or not parts:
        raise ValueError("parts must be a non-empty dict")
    unknown = sorted(set(parts) - set(AVATAR_PARTS))
    if unknown:
        raise ValueError(f"unknown avatar parts: {unknown}")
    missing = [p for p in ("body", "face", "eyes", "mouth")
               if p not in parts]
    if missing:
        raise ValueError(f"missing required avatar parts: {missing}")
    w, h = canvas
    if w <= 0 or h <= 0:
        raise ValueError("canvas must be positive")
    plan = []
    for name in AVATAR_PARTS:
        if name not in parts:
            continue
        spec = parts[name] or {}
        ax, ay = spec.get("anchor", (0.5, 0.5))
        sway = spec.get("sway", 0.0)
        if not (0 <= ax <= 1 and 0 <= ay <= 1 and 0 <= sway <= 1):
            raise ValueError(f"part {name}: anchor/sway out of range")
        plan.append({"part": name, "anchor_px": (round(ax * w, 2),
                                                 round(ay * h, 2)),
                     "sway": sway})
    return {"draw_order": [p["part"] for p in plan], "parts": plan,
            "canvas": (w, h)}


def avatar_idle_pose(t, loop_s=14.0):
    """Deterministic scripted idle pose at time *t* (seconds).

    Head turn/gaze/breath are whole-cycle sines over *loop_s*, so
    pose(0) == pose(loop_s) exactly and the loop never jumps; gaze
    leads the head slightly. Values are -1..1 (breath 0..1).
    """
    if loop_s <= 0 or not math.isfinite(t) or t < 0:
        raise ValueError("need finite t >= 0 and loop_s > 0")
    phase = 2 * math.pi * (t % loop_s) / loop_s
    return {
        "head_turn": round(0.6 * math.sin(phase), 6),
        "gaze_x": round(0.8 * math.sin(phase + 0.5), 6),
        "gaze_y": round(0.3 * math.sin(2 * phase), 6),
        "breath": round(0.5 + 0.5 * math.sin(4 * phase), 6),
        "sway": round(0.4 * math.sin(phase - 0.8), 6),
    }


# --- Manual face points + timeline motion events (from-scratch model) ---
# When automatic face layering fails, three hand-placed points (left
# eye, right eye, mouth) are enough to continue — but only if their
# geometry is plausible. Timeline motions (blink / lean / sway) are
# placed events that depart from and return to the natural pose.
TIMELINE_MOTIONS = ("blink", "lean", "sway")


def face_anchor_check(left_eye, right_eye, mouth):
    """Validate hand-placed face points (0..1 canvas fractions).

    Eyes must be roughly level and separated, the mouth below the eye
    line and between the eyes horizontally. Returns measured ratios
    (eye separation, mouth drop in eye-separations) for rig scaling.
    """
    pts = {"left_eye": left_eye, "right_eye": right_eye, "mouth": mouth}
    for name, (x, y) in pts.items():
        if not (0 <= x <= 1 and 0 <= y <= 1):
            raise ValueError(f"{name} outside canvas")
    (lx, ly), (rx, ry), (mx, my) = left_eye, right_eye, mouth
    if lx >= rx:
        raise ValueError("left eye must be left of right eye")
    sep = rx - lx
    if sep < 0.05:
        raise ValueError("eyes too close together")
    if abs(ly - ry) > 0.35 * sep:
        raise ValueError("eyes not roughly level")
    eye_y = (ly + ry) / 2
    if my <= eye_y:
        raise ValueError("mouth must be below the eye line")
    if not lx - 0.25 * sep <= mx <= rx + 0.25 * sep:
        raise ValueError("mouth not between the eyes")
    return {"eye_separation": round(sep, 4),
            "mouth_drop_ratio": round((my - eye_y) / sep, 4),
            "centre_x": round((lx + rx) / 2, 4)}


def timeline_motion_value(events, t):
    """Pose offsets at time *t* from placed timeline motion events.

    *events* is a list of {kind, at, duration, amount}; each event is
    a smooth bump (0 before, peak mid-event, 0 after) so the pose is
    natural outside events. Same-kind overlaps are an error (two
    blinks at once is a placement mistake, not a stronger blink).
    """
    if not math.isfinite(t) or t < 0:
        raise ValueError("need finite t >= 0")
    out = {k: 0.0 for k in TIMELINE_MOTIONS}
    spans = {k: [] for k in TIMELINE_MOTIONS}
    for ev in events:
        kind, at = ev.get("kind"), ev.get("at", 0.0)
        dur, amount = ev.get("duration", 0.3), ev.get("amount", 1.0)
        if kind not in TIMELINE_MOTIONS:
            raise ValueError(f"unknown timeline motion: {kind}")
        if at < 0 or dur <= 0 or not 0 < amount <= 1:
            raise ValueError(f"bad {kind} event timing/amount")
        for s, e in spans[kind]:
            if at < e and s < at + dur:
                raise ValueError(f"overlapping {kind} events")
        spans[kind].append((at, at + dur))
        if at <= t < at + dur:
            u = (t - at) / dur
            out[kind] = round(amount * math.sin(math.pi * u) ** 2, 6)
    return out


# --- Mesh-avatar rigging model (studied 2026-12-06, from scratch) ---
# Before rigging an illustration, prove the placer reads coordinates
# accurately on known grid points; after rigging, review fixed poses
# on one contact sheet before trusting the avatar.
POSE_REVIEW_POSES = ("rest", "blink", "talk", "head_left", "head_right",
                     "head_tilt", "breath", "hair_sway")


def coordinate_accuracy_check(readings, max_error=0.01):
    """Gate rig placement on measured coordinate-reading accuracy.

    *readings* is a list of (known, read) (x, y) canvas-fraction pairs
    from a zoomed grid. Returns mean/max error and whether every read
    is within *max_error*; a placer that cannot read the grid must not
    place rig points.
    """
    if not readings:
        raise ValueError("need at least one reading")
    if not 0 < max_error <= 0.25:
        raise ValueError("max_error must be in (0, 0.25]")
    errs = []
    for known, read in readings:
        for pt in (known, read):
            if not (0 <= pt[0] <= 1 and 0 <= pt[1] <= 1):
                raise ValueError("point outside canvas")
        errs.append(math.hypot(known[0] - read[0], known[1] - read[1]))
    return {"count": len(errs),
            "mean_error": round(sum(errs) / len(errs), 6),
            "max_error_seen": round(max(errs), 6),
            "passed": max(errs) <= max_error}


def pose_review_plan(poses=POSE_REVIEW_POSES, cols=4):
    """Contact-sheet plan for reviewing a rig in fixed poses.

    Each pose gets one cell (row, col) in reading order; unknown or
    duplicate poses are errors, and rest must be present as the
    comparison baseline.
    """
    if cols < 1:
        raise ValueError("cols must be >= 1")
    if "rest" not in poses:
        raise ValueError("rest pose is the required baseline")
    seen = set()
    cells = []
    for i, pose in enumerate(poses):
        if pose not in POSE_REVIEW_POSES:
            raise ValueError(f"unknown pose: {pose}")
        if pose in seen:
            raise ValueError(f"duplicate pose: {pose}")
        seen.add(pose)
        cells.append({"pose": pose, "row": i // cols, "col": i % cols})
    return {"cells": cells, "rows": (len(cells) + cols - 1) // cols,
            "cols": cols}


# --- Illustration-to-avatar scene model (studied 2026-12-06, from scratch) ---
# A full-scene illustration is split before rigging: clean background
# plate, character, foreground effects -- each layer rigged with its
# own motion, then composited back in that order. Outputs are an idle
# loop, a talk render against a voice track, or a packed web avatar.
ILLUSTRATION_LAYERS = ("background", "character", "foreground")
LAYER_MOTIONS = ("static", "drift", "sway", "rig", "particles")


def illustration_layer_plan(layers):
    """Validate a scene split into background/character/foreground.

    *layers* is a list of dicts {name, motion, clean_plate?}. Background
    and character are required, foreground optional; order must be
    back-to-front; a moving/rigged character needs a clean background
    plate behind it or the hole it leaves will show.
    """
    if not layers:
        raise ValueError("need at least background and character layers")
    names = [layer.get("name") for layer in layers]
    for name in names:
        if name not in ILLUSTRATION_LAYERS:
            raise ValueError(f"unknown layer: {name}")
    if len(set(names)) != len(names):
        raise ValueError("duplicate layer")
    for required in ("background", "character"):
        if required not in names:
            raise ValueError(f"missing {required} layer")
    order = [ILLUSTRATION_LAYERS.index(name) for name in names]
    if order != sorted(order):
        raise ValueError("layers must be back-to-front")
    plan = []
    for layer in layers:
        motion = layer.get("motion", "static")
        if motion not in LAYER_MOTIONS:
            raise ValueError(f"unknown motion: {motion}")
        plan.append({"name": layer["name"], "motion": motion,
                     "clean_plate": bool(layer.get("clean_plate", False))})
    char = plan[names.index("character")]
    back = plan[names.index("background")]
    if char["motion"] != "static" and not back["clean_plate"]:
        raise ValueError("moving character needs a clean background plate")
    return {"layers": plan, "composite_order": list(names)}


def avatar_output_plan(kind, duration_s=None, voice_s=None, loop_s=None):
    """Validate one avatar render output and its timing contract.

    idle_loop needs a positive seamless loop length; talk needs a
    voice track and renders exactly its length; packed_web is a
    duration-free packed avatar. Unknown kinds are errors.
    """
    if kind == "idle_loop":
        if not loop_s or loop_s <= 0:
            raise ValueError("idle_loop needs loop_s > 0")
        return {"kind": kind, "duration_s": float(loop_s), "seamless": True}
    if kind == "talk":
        if not voice_s or voice_s <= 0:
            raise ValueError("talk needs voice_s > 0")
        if duration_s is not None and abs(duration_s - voice_s) > 1e-9:
            raise ValueError("talk duration must equal the voice track")
        return {"kind": kind, "duration_s": float(voice_s),
                "seamless": False}
    if kind == "packed_web":
        if duration_s is not None or voice_s is not None or loop_s is not None:
            raise ValueError("packed_web takes no timing")
        return {"kind": kind, "duration_s": None, "seamless": False}
    raise ValueError(f"unknown output kind: {kind}")


INPUT_KINDS = ("bool", "number", "string", "trigger")


def state_machine_plan(inputs, states, transitions, entry):
    """Validate an interactive animation state machine (model only).

    *inputs*: {name: kind} with kind in INPUT_KINDS. *states*: list of
    names (or dicts {name, blend_input?} for a 1D blend state driven by
    a number input). *transitions*: dicts {from, to, when?, exit_time?,
    crossfade_s?} where *from* may be "any", *when* is (input, op,
    value) with op in ==/!=/>/>=/</<= (triggers only == True), and
    exit_time in [0,1] is the fraction of the source state that must
    play first. Entry must be a real state; every state must be
    reachable from entry or via an any-state transition.
    """
    if not inputs:
        raise ValueError("need at least one input")
    for name, kind in inputs.items():
        if kind not in INPUT_KINDS:
            raise ValueError(f"unknown input kind: {name}={kind}")
    names = []
    blends = {}
    for state in states:
        name = state["name"] if isinstance(state, dict) else state
        if name in names:
            raise ValueError(f"duplicate state: {name}")
        names.append(name)
        if isinstance(state, dict) and state.get("blend_input"):
            driver = state["blend_input"]
            if inputs.get(driver) != "number":
                raise ValueError(f"blend state {name} needs a number input")
            blends[name] = driver
    if entry not in names:
        raise ValueError(f"entry is not a state: {entry}")
    plan = []
    reachable = {entry}
    for tr in transitions:
        src, dst = tr.get("from"), tr.get("to")
        if src != "any" and src not in names:
            raise ValueError(f"unknown from-state: {src}")
        if dst not in names:
            raise ValueError(f"unknown to-state: {dst}")
        when = tr.get("when")
        if when is not None:
            inp, op, _val = when
            if inp not in inputs:
                raise ValueError(f"condition on unknown input: {inp}")
            if op not in ("==", "!=", ">", ">=", "<", "<="):
                raise ValueError(f"unknown condition op: {op}")
            if inputs[inp] == "trigger" and not (op == "==" and _val is True):
                raise ValueError("trigger condition must be == True")
            if inputs[inp] in ("bool", "string") and op not in ("==", "!="):
                raise ValueError(f"{inputs[inp]} input only supports ==/!=")
        exit_time = tr.get("exit_time")
        if exit_time is not None and not 0.0 <= exit_time <= 1.0:
            raise ValueError("exit_time must be a fraction in [0,1]")
        crossfade = float(tr.get("crossfade_s", 0.0))
        if crossfade < 0:
            raise ValueError("crossfade_s cannot be negative")
        plan.append({"from": src, "to": dst, "when": when,
                     "exit_time": exit_time, "crossfade_s": crossfade})
        if src == "any":
            reachable.add(dst)
    changed = True
    while changed:
        changed = False
        for tr in plan:
            if tr["from"] in reachable and tr["to"] not in reachable:
                reachable.add(tr["to"]); changed = True
    unreachable = [n for n in names if n not in reachable]
    if unreachable:
        raise ValueError(f"unreachable states: {unreachable}")
    return {"inputs": dict(inputs), "states": names, "blends": blends,
            "entry": entry, "transitions": plan}


def blend1d_weights(thresholds, value):
    """Weights for a 1D blend state: piecewise-linear between sorted
    thresholds, clamped at the ends, always summing to 1."""
    if len(thresholds) < 2:
        raise ValueError("need at least two blend thresholds")
    if list(thresholds) != sorted(thresholds) or len(set(thresholds)) != len(thresholds):
        raise ValueError("thresholds must be strictly increasing")
    weights = [0.0] * len(thresholds)
    if value <= thresholds[0]:
        weights[0] = 1.0
    elif value >= thresholds[-1]:
        weights[-1] = 1.0
    else:
        for i in range(len(thresholds) - 1):
            lo, hi = thresholds[i], thresholds[i + 1]
            if lo <= value <= hi:
                frac = (value - lo) / (hi - lo)
                weights[i], weights[i + 1] = 1.0 - frac, frac
                break
    return weights


def duplicate_frame_plan(frames, source_id, new_id):
    """Duplicate one frame as a fully independent copy (model only).

    *frames*: list of dicts {id, layers:{name: payload}}. The copy is
    inserted right after the source with a deep-copied layer map, so
    editing the duplicate never edits the original. Unknown source,
    duplicate ids, or a taken new_id are errors.
    """
    import copy as _copy
    ids = [f.get("id") for f in frames]
    if len(set(ids)) != len(ids) or None in ids:
        raise ValueError("frame ids must be present and unique")
    if source_id not in ids:
        raise ValueError(f"unknown source frame: {source_id}")
    if new_id in ids:
        raise ValueError(f"new frame id already taken: {new_id}")
    out = []
    for frame in frames:
        out.append({"id": frame["id"],
                    "layers": _copy.deepcopy(frame.get("layers", {}))})
        if frame["id"] == source_id:
            out.append({"id": new_id,
                        "layers": _copy.deepcopy(frame.get("layers", {}))})
    return out


def history_stack_plan(actions, capacity=50):
    """Simulate a bounded undo/redo history (model only).

    *actions*: list of ("push", label) / ("undo",) / ("redo",). A push
    after undo truncates the redo branch; capacity drops the oldest
    entries. Undo/redo past the ends are no-ops, reported as such.
    Returns {entries, cursor, current, log}.
    """
    if capacity < 1:
        raise ValueError("history capacity must be >= 1")
    entries, cursor, log = [], -1, []
    for action in actions:
        kind = action[0]
        if kind == "push":
            if len(action) != 2 or not action[1]:
                raise ValueError("push needs a label")
            entries = entries[:cursor + 1] + [action[1]]
            if len(entries) > capacity:
                entries = entries[-capacity:]
            cursor = len(entries) - 1
            log.append(("push", action[1]))
        elif kind in ("undo", "redo"):
            step = -1 if kind == "undo" else 1
            nxt = cursor + step
            if 0 <= nxt < len(entries):
                cursor = nxt
                log.append((kind, entries[cursor]))
            else:
                log.append((kind, None))
        else:
            raise ValueError(f"unknown history action: {kind}")
    return {"entries": entries, "cursor": cursor,
            "current": entries[cursor] if cursor >= 0 else None,
            "log": log}


def layer_timeline_plan(layers, duration_s):
    """Validate a layer-based timeline composition (model only).

    *layers*: list of dicts {name, start_s, end_s, visible=True,
    opacity=1.0, transform={x,y,z,rx,ry,rz,scale}}. Names unique;
    each window inside [0, duration_s] with end>start; opacity in
    0..1; scale > 0. Returns layers back-to-front (list order) with
    defaults filled and transform zero-filled. Invisible layers are
    kept and flagged, never dropped.
    """
    if duration_s <= 0:
        raise ValueError("duration_s must be > 0")
    if not layers:
        raise ValueError("need at least one layer")
    names = [l.get("name") for l in layers]
    if None in names or len(set(names)) != len(names):
        raise ValueError("layer names must be present and unique")
    out = []
    for layer in layers:
        start, end = layer.get("start_s", 0.0), layer.get("end_s", duration_s)
        if not (0 <= start < end <= duration_s):
            raise ValueError(f"layer {layer['name']}: bad window {start}..{end}")
        opacity = layer.get("opacity", 1.0)
        if not 0 <= opacity <= 1:
            raise ValueError(f"layer {layer['name']}: opacity must be 0..1")
        tr = dict(layer.get("transform") or {})
        unknown = set(tr) - {"x", "y", "z", "rx", "ry", "rz", "scale"}
        if unknown:
            raise ValueError(f"layer {layer['name']}: unknown transform {sorted(unknown)}")
        transform = {k: float(tr.get(k, 1.0 if k == "scale" else 0.0))
                     for k in ("x", "y", "z", "rx", "ry", "rz", "scale")}
        if transform["scale"] <= 0:
            raise ValueError(f"layer {layer['name']}: scale must be > 0")
        out.append({"name": layer["name"], "start_s": float(start),
                    "end_s": float(end), "visible": bool(layer.get("visible", True)),
                    "opacity": float(opacity), "transform": transform})
    return {"duration_s": float(duration_s), "layers": out}


def layer_state_at(plan, t):
    """Active visible layers at time *t*, back-to-front (model only).

    A layer is active on the half-open window [start_s, end_s), except
    the final instant duration_s where layers ending there still show.
    Returns [{name, opacity, transform, local_t}] with local_t the
    seconds since the layer started.
    """
    duration = plan["duration_s"]
    if not 0 <= t <= duration:
        raise ValueError("t outside timeline duration")
    active = []
    for layer in plan["layers"]:
        if not layer["visible"]:
            continue
        inside = layer["start_s"] <= t < layer["end_s"]
        final = t == duration and layer["end_s"] == duration and t >= layer["start_s"]
        if inside or final:
            active.append({"name": layer["name"], "opacity": layer["opacity"],
                           "transform": dict(layer["transform"]),
                           "local_t": float(t - layer["start_s"])})
    return active


def solo_visibility_plan(nodes, solo_names=()):
    """Effective visibility with Solo parents (model only).

    *nodes*: [{name, parent=None, visible=True}]. With no solo, a node
    shows only if it and every ancestor are visible. With solo names,
    a solo node and ALL its descendants show (descendants must never
    go missing under a solo parent), ancestors of a solo node show as
    containers, everything else hides; an explicit visible=False on a
    node itself still hides that node unless it is solo/descendant.
    Cycles, unknown parents/solos and duplicate names are errors.
    """
    names = [n.get("name") for n in nodes]
    if not nodes or None in names or len(set(names)) != len(names):
        raise ValueError("node names must be present and unique")
    by_name = {n["name"]: n for n in nodes}
    for n in nodes:
        parent = n.get("parent")
        if parent is not None and parent not in by_name:
            raise ValueError(f"node {n['name']}: unknown parent {parent}")
    solo = set(solo_names or ())
    unknown = solo - set(names)
    if unknown:
        raise ValueError(f"unknown solo nodes {sorted(unknown)}")

    def ancestors(name):
        seen, out, cur = set(), [], by_name[name].get("parent")
        while cur is not None:
            if cur in seen:
                raise ValueError(f"cycle at {cur}")
            seen.add(cur); out.append(cur)
            cur = by_name[cur].get("parent")
        return out

    anc = {name: ancestors(name) for name in names}
    shown = []
    for n in nodes:
        name = n["name"]
        if not solo:
            ok = bool(n.get("visible", True)) and all(
                by_name[a].get("visible", True) for a in anc[name])
        else:
            in_solo = name in solo or any(a in solo for a in anc[name])
            container = any(name in anc[s] for s in solo)
            ok = in_solo or (container and bool(n.get("visible", True)))
        if ok:
            shown.append(name)
    return {"shown": shown, "hidden": [n for n in names if n not in shown],
            "solo": sorted(solo)}


def editable_scene_plan(scene):
    """Validate a portable editable scene (model only).

    *scene*: {duration_s, layers:[{name, parent=None,
    keyframes:[{t, property, value}]}]}. Layer names unique, parents
    known, keyframe times inside the duration, properties from a
    known set, no duplicate (t, property) on a layer, and the whole
    scene must be JSON-serialisable so it can be saved and reopened
    elsewhere. Returns normalised layers (keyframes sorted by t)
    with layer/keyframe counts.
    """
    import json as _json
    duration = scene.get("duration_s")
    if not duration or duration <= 0:
        raise ValueError("duration_s must be > 0")
    layers = scene.get("layers") or []
    names = [l.get("name") for l in layers]
    if not layers or None in names or len(set(names)) != len(names):
        raise ValueError("layer names must be present and unique")
    known = {"x", "y", "rotation", "scale", "opacity"}
    out, total = [], 0
    for layer in layers:
        parent = layer.get("parent")
        if parent is not None and parent not in names:
            raise ValueError(f"layer {layer['name']}: unknown parent {parent}")
        seen, keys = set(), []
        for kf in layer.get("keyframes") or []:
            t, prop = kf.get("t"), kf.get("property")
            if t is None or not 0 <= t <= duration:
                raise ValueError(f"layer {layer['name']}: keyframe t outside duration")
            if prop not in known:
                raise ValueError(f"layer {layer['name']}: unknown property {prop}")
            if (t, prop) in seen:
                raise ValueError(f"layer {layer['name']}: duplicate keyframe {t}/{prop}")
            seen.add((t, prop))
            keys.append({"t": float(t), "property": prop, "value": kf.get("value")})
        keys.sort(key=lambda k: (k["t"], k["property"]))
        total += len(keys)
        out.append({"name": layer["name"], "parent": parent, "keyframes": keys})
    plan = {"duration_s": float(duration), "layers": out,
            "layer_count": len(out), "keyframe_count": total}
    try:
        _json.dumps(plan)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"scene is not portable JSON: {exc}") from exc
    return plan


def inbetween_plan(key_frames, total_frames):
    """Frame-by-frame inbetween schedule from hand-drawn keys (model only).

    *key_frames*: sorted unique 0-based frame numbers that are drawn
    by hand. Every other frame inside the key span is an inbetween
    with its neighbouring keys and blend t in (0,1); frames before
    the first / after the last key hold that key (reported as hold,
    never invented motion).
    """
    keys = list(key_frames or [])
    if not keys or keys != sorted(set(keys)):
        raise ValueError("key_frames must be non-empty, sorted and unique")
    if not isinstance(total_frames, int) or total_frames <= 0:
        raise ValueError("total_frames must be a positive int")
    if any(not isinstance(k, int) or not 0 <= k < total_frames for k in keys):
        raise ValueError("key frame outside total_frames")
    frames = []
    for f in range(total_frames):
        if f in keys:
            frames.append({"frame": f, "kind": "key", "from": f, "to": f, "t": 0.0})
        elif f < keys[0]:
            frames.append({"frame": f, "kind": "hold", "from": keys[0], "to": keys[0], "t": 0.0})
        elif f > keys[-1]:
            frames.append({"frame": f, "kind": "hold", "from": keys[-1], "to": keys[-1], "t": 0.0})
        else:
            lo = max(k for k in keys if k < f); hi = min(k for k in keys if k > f)
            frames.append({"frame": f, "kind": "inbetween", "from": lo, "to": hi,
                           "t": (f - lo) / (hi - lo)})
    return {"frames": frames, "key_count": len(keys),
            "inbetween_count": sum(1 for x in frames if x["kind"] == "inbetween"),
            "hold_count": sum(1 for x in frames if x["kind"] == "hold")}


def shared_timeline_plan(tracks, duration_s, fps):
    """Keyframe + drawing tracks sharing one timeline (model only).

    *tracks*: [{name, kind: keyframe|drawing, frames:[...]}] where
    frame numbers are on the shared fps grid inside duration_s.
    Both kinds may coexist in one document; names unique, kinds
    known, frames sorted/unique/in-range. Returns counts per kind
    and the shared total frame count.
    """
    if not duration_s or duration_s <= 0 or not fps or fps <= 0:
        raise ValueError("duration_s and fps must be > 0")
    total = int(round(duration_s * fps))
    names = [t.get("name") for t in tracks or []]
    if not tracks or None in names or len(set(names)) != len(names):
        raise ValueError("track names must be present and unique")
    out, counts = [], {"keyframe": 0, "drawing": 0}
    for track in tracks:
        kind = track.get("kind")
        if kind not in counts:
            raise ValueError(f"track {track['name']}: unknown kind {kind}")
        frames = list(track.get("frames") or [])
        if frames != sorted(set(frames)) or any(
                not isinstance(f, int) or not 0 <= f < total for f in frames):
            raise ValueError(f"track {track['name']}: frames must be sorted unique ints in range")
        counts[kind] += 1
        out.append({"name": track["name"], "kind": kind, "frames": frames})
    return {"duration_s": float(duration_s), "fps": float(fps),
            "total_frames": total, "tracks": out, "counts": counts}


def symbol_swap_plan(library, instances, swaps=None):
    """Reusable library symbols + swap-symbol keeping transform (model only).

    *library*: {symbol: {w, h}}; *instances*: [{name, symbol, x, y,
    scale}] placed on stage; *swaps*: {instance_name: new_symbol}.
    A swap changes only the artwork: x/y/scale are preserved exactly,
    and the size ratio new/old is reported so a mismatched symbol is
    visible before render. Unknown symbols/instances and duplicate
    instance names are errors.
    """
    if not library:
        raise ValueError("library must be non-empty")
    for sym, size in library.items():
        if not size or size.get("w", 0) <= 0 or size.get("h", 0) <= 0:
            raise ValueError(f"symbol {sym}: w/h must be > 0")
    names = [i.get("name") for i in instances or []]
    if not instances or None in names or len(set(names)) != len(names):
        raise ValueError("instance names must be present and unique")
    swaps = dict(swaps or {})
    unknown = set(swaps) - set(names)
    if unknown:
        raise ValueError(f"swap for unknown instance {sorted(unknown)}")
    out = []
    for inst in instances:
        old = inst.get("symbol")
        if old not in library:
            raise ValueError(f"instance {inst['name']}: unknown symbol {old}")
        new = swaps.get(inst["name"], old)
        if new not in library:
            raise ValueError(f"instance {inst['name']}: unknown swap symbol {new}")
        scale = float(inst.get("scale", 1.0))
        if scale <= 0:
            raise ValueError(f"instance {inst['name']}: scale must be > 0")
        out.append({"name": inst["name"], "symbol": new, "swapped_from": old,
                    "x": float(inst.get("x", 0.0)), "y": float(inst.get("y", 0.0)),
                    "scale": scale,
                    "w": library[new]["w"] * scale, "h": library[new]["h"] * scale,
                    "size_ratio": (library[new]["w"] / library[old]["w"],
                                   library[new]["h"] / library[old]["h"])})
    return {"instances": out, "instance_count": len(out),
            "swap_count": sum(1 for o in out if o["symbol"] != o["swapped_from"])}


def nine_slice_plan(src, margins, dst):
    """9-slice scaling regions for a symbol (model only).

    *src*/*dst*: (w, h); *margins*: (left, top, right, bottom) guide
    insets in source pixels. Corners keep their size, edges stretch
    on one axis, centre on both. Margins must leave a positive centre
    in the source and fit inside the destination (a destination
    smaller than the margins would crush the corners -- an error,
    never a silent squash).
    """
    sw, sh = src; dw, dh = dst; left, top, right, bottom = margins
    if min(sw, sh, dw, dh) <= 0 or min(margins) < 0:
        raise ValueError("sizes must be > 0 and margins >= 0")
    if left + right >= sw or top + bottom >= sh:
        raise ValueError("margins must leave a positive source centre")
    if left + right > dw or top + bottom > dh:
        raise ValueError("destination smaller than margins would crush corners")
    xs_src = [(0, left), (left, sw - right), (sw - right, sw)]
    ys_src = [(0, top), (top, sh - bottom), (sh - bottom, sh)]
    xs_dst = [(0, left), (left, dw - right), (dw - right, dw)]
    ys_dst = [(0, top), (top, dh - bottom), (dh - bottom, dh)]
    kinds = [["corner", "edge", "corner"], ["edge", "centre", "edge"],
             ["corner", "edge", "corner"]]
    regions = []
    for row in range(3):
        for col in range(3):
            regions.append({"kind": kinds[row][col], "row": row, "col": col,
                            "src": (xs_src[col][0], ys_src[row][0],
                                    xs_src[col][1], ys_src[row][1]),
                            "dst": (xs_dst[col][0], ys_dst[row][0],
                                    xs_dst[col][1], ys_dst[row][1])})
    return {"regions": regions, "src": (sw, sh), "dst": (dw, dh),
            "centre_scale": ((dw - left - right) / (sw - left - right),
                             (dh - top - bottom) / (sh - top - bottom))}


def coedit_conflict_plan(edits, base_revision=0):
    """Human+agent co-editing one model: conflicts, never silent overwrite.

    *edits*: [{actor, param, value, base}] where *base* is the model
    revision the editor saw. Two edits to the same param from the same
    base with different values conflict (both kept, reported); edits to
    different params, or a later edit based on a newer revision, apply
    cleanly in order. Same value from same base is a duplicate, not a
    conflict. Revision advances once per applied edit.
    """
    if base_revision < 0 or not edits:
        raise ValueError("base_revision >= 0 and edits non-empty required")
    applied, conflicts, duplicates, seen = [], [], [], {}
    revision = int(base_revision)
    for e in edits:
        actor, param = e.get("actor"), e.get("param")
        if not actor or not param or "value" not in e or "base" not in e:
            raise ValueError("each edit needs actor, param, value, base")
        if e["base"] < base_revision or e["base"] > revision:
            raise ValueError(f"edit base {e['base']} outside known revisions")
        key = (param, e["base"])
        if key in seen:
            prev = seen[key]
            if prev["value"] == e["value"]:
                duplicates.append(dict(e))
            else:
                conflicts.append({"param": param, "base": e["base"],
                                  "kept": prev, "rejected": dict(e)})
            continue
        seen[key] = dict(e)
        revision += 1
        applied.append({**e, "revision": revision})
    return {"applied": applied, "conflicts": conflicts,
            "duplicates": duplicates, "revision": revision,
            "clean": not conflicts}


def mesh_weight_plan(vertices, max_influences=4, tol=1e-6):
    """Deformer weight sanity for a dense 2D mesh (model only).

    *vertices*: [{id, weights: {deformer: w}}]. Every vertex must have
    1..*max_influences* positive weights summing to 1 within *tol*;
    zero/negative weights and duplicate ids are errors. Reports the
    deformers used and the heaviest influence per vertex.
    """
    if not vertices or max_influences < 1:
        raise ValueError("vertices non-empty and max_influences >= 1 required")
    ids = [v.get("id") for v in vertices]
    if None in ids or len(set(ids)) != len(ids):
        raise ValueError("vertex ids must be present and unique")
    deformers, out = set(), []
    for v in vertices:
        w = v.get("weights") or {}
        if not w or len(w) > max_influences:
            raise ValueError(f"vertex {v['id']}: 1..{max_influences} weights required")
        if any(float(x) <= 0 for x in w.values()):
            raise ValueError(f"vertex {v['id']}: weights must be > 0")
        total = sum(float(x) for x in w.values())
        if abs(total - 1.0) > tol:
            raise ValueError(f"vertex {v['id']}: weights sum {total}, not 1")
        deformers.update(w)
        top = max(w, key=lambda k: float(w[k]))
        out.append({"id": v["id"], "influences": len(w),
                    "top_deformer": top, "top_weight": float(w[top])})
    return {"vertices": out, "vertex_count": len(out),
            "deformers": sorted(deformers)}


def weight_prune_plan(vertices, threshold=0.01, max_influences=4):
    """Prune tiny deformer weights, then renormalise (model only).

    Weights below *threshold* are removed and the rest rescaled to sum
    to 1; the heaviest influence is always kept, even if every weight
    is below threshold. If pruning still leaves more than
    *max_influences*, only the heaviest ones survive. Removed weight
    is reported per vertex — pruning is never silent.
    """
    if not vertices or not (0.0 <= threshold < 1.0) or max_influences < 1:
        raise ValueError("vertices, 0<=threshold<1, max_influences>=1 required")
    ids = [v.get("id") for v in vertices]
    if None in ids or len(set(ids)) != len(ids):
        raise ValueError("vertex ids must be present and unique")
    out, total_removed = [], 0.0
    for v in vertices:
        w = {k: float(x) for k, x in (v.get("weights") or {}).items()}
        if not w or any(x <= 0 for x in w.values()):
            raise ValueError(f"vertex {v['id']}: positive weights required")
        ranked = sorted(w.items(), key=lambda kv: (-kv[1], kv[0]))
        kept = [kv for kv in ranked if kv[1] >= threshold][:max_influences]
        if not kept:
            kept = ranked[:1]
        kept_names = {k for k, _ in kept}
        removed = {k: x for k, x in ranked if k not in kept_names}
        s = sum(x for _, x in kept)
        pruned = {k: x / s for k, x in kept}
        total_removed += sum(removed.values())
        out.append({"id": v["id"], "weights": pruned, "removed": removed,
                    "removed_weight": sum(removed.values())})
    return {"vertices": out, "vertex_count": len(out),
            "total_removed_weight": total_removed}


def bounded_profile_plan(structures, supported):
    """Bounded compatibility profile: unsupported stays inspection-only.

    *structures*: [{name, kind}]; *supported*: iterable of kinds this
    profile can edit/export. Supported structures are editable;
    unsupported ones are kept, named, and marked inspection-only —
    never discarded and never silently exported. ``exportable`` is
    True only when nothing is inspection-only.
    """
    if not structures:
        raise ValueError("structures non-empty required")
    sup = set(supported or ())
    names = [s.get("name") for s in structures]
    if None in names or len(set(names)) != len(names):
        raise ValueError("structure names must be present and unique")
    editable, inspection = [], []
    for s in structures:
        if not s.get("kind"):
            raise ValueError(f"structure {s['name']}: kind required")
        (editable if s["kind"] in sup else inspection).append(
            {"name": s["name"], "kind": s["kind"]})
    return {"editable": editable, "inspection_only": inspection,
            "exportable": not inspection,
            "coverage": len(editable) / len(structures)}


def semantic_layer_plan(parts, required=()):
    """Plan decomposing one character image into semantic layers.

    Model only (see-through-style): *parts* is [{name,
    visible_fraction, occluded_by=[names]}]. Every part becomes its
    own transparent layer; a part that is not fully visible needs its
    occluded region completed (inpainted) before it can move
    independently, and that need is reported, never hidden. Parts in
    *required* that are absent are listed as missing — the plan is
    ``complete`` only when nothing required is missing. Unknown
    occluders, duplicates and out-of-range fractions are rejected.
    """
    if not parts:
        raise ValueError("parts non-empty required")
    names = [p.get("name") for p in parts]
    if None in names or len(set(names)) != len(names):
        raise ValueError("part names must be present and unique")
    known = set(names)
    layers = []
    for part in parts:
        frac = part.get("visible_fraction")
        if frac is None or not (0.0 <= float(frac) <= 1.0):
            raise ValueError(f"part {part['name']}: visible_fraction 0..1")
        occluders = list(part.get("occluded_by") or ())
        unknown = [o for o in occluders if o not in known]
        if unknown or part["name"] in occluders:
            raise ValueError(f"part {part['name']}: bad occluders {unknown}")
        layers.append({"name": part["name"],
                       "visible_fraction": float(frac),
                       "occluded_by": occluders,
                       "needs_completion": float(frac) < 1.0,
                       "hidden_fraction": 1.0 - float(frac)})
    missing = [r for r in (required or ()) if r not in known]
    return {"layers": layers, "layer_count": len(layers),
            "needs_completion": [l["name"] for l in layers
                                 if l["needs_completion"]],
            "missing_required": missing, "complete": not missing}


def drawing_order_plan(parts):
    """Infer back-to-front drawing order from per-part depth.

    Model only: *parts* is [{name, depth}] where larger depth means
    nearer the viewer. Layers are ordered farthest first so nearer
    parts paint over farther ones. Equal depths are ambiguous — the
    tie is broken by name for determinism but every tied pair is
    reported in ``ambiguous_pairs`` instead of being silently
    decided.
    """
    if not parts:
        raise ValueError("parts non-empty required")
    names = [p.get("name") for p in parts]
    if None in names or len(set(names)) != len(names):
        raise ValueError("part names must be present and unique")
    for part in parts:
        if part.get("depth") is None:
            raise ValueError(f"part {part['name']}: depth required")
    ordered = sorted(parts, key=lambda p: (float(p["depth"]), p["name"]))
    ambiguous = []
    for i, a in enumerate(ordered):
        for b in ordered[i + 1:]:
            if float(a["depth"]) == float(b["depth"]):
                ambiguous.append([a["name"], b["name"]])
    return {"order_back_to_front": [p["name"] for p in ordered],
            "ambiguous_pairs": ambiguous,
            "unambiguous": not ambiguous}


# ---------------------------------------------------------------------------
# Live-face recipe.
#
# Model only, from the rossark-motion-skill study (MIT — no code
# copied): a face stays alive on a short loop — blink every 3-4 s
# (close ~110 ms, hold 30-50 ms, reopen ~190 ms, reopen slower than
# close; the lower lid rises ~15% to meet the upper; the lid clip
# shape is 2 units LARGER than the eye white, else an anti-aliased
# "glasses" ring shows), gaze glides ~500 ms and holds >= 1 s, a
# talking mouth runs 8-14 syllables at ~180 ms each, the loop is
# 6-9 s with its last key equal to its first, head tilt 3-6 degrees,
# breathing 1-2 units over 3-5 s. Feelings: tired lid rests 0.3-0.4
# (the lid never fully opens), sad 0.1, happy cheek rises once per
# loop, focused blinks rarely with small saccades.
#
# This EXTENDS the existing live blink machinery above
# (``live_blink_schedule`` / ``blink_open_live``): those give a
# binary open/closed blink on a schedule; the live face gives the
# full asymmetric lid curve, gaze, mouth, tilt and breath as one
# sampled state, so a character face can be driven frame by frame.
# ---------------------------------------------------------------------------

# Recipe numbers (seconds / fractions / degrees / drawing units).
LIVE_FACE = {
    "blink_gap_s": (3.0, 4.0),
    "blink_close_s": 0.11,
    "blink_hold_s": (0.03, 0.05),
    "blink_reopen_s": 0.19,
    "lower_lid_rise": 0.15,
    "lid_clip_margin": 2.0,
    "gaze_glide_s": 0.5,
    "gaze_hold_s": 1.0,
    "syllable_s": 0.18,
    "syllables": (8, 14),
    "loop_s": (6.0, 9.0),
    "head_tilt_deg": (3.0, 6.0),
    "breath_units": (1.0, 2.0),
    "breath_s": (3.0, 5.0),
}

# Feeling table: lid_rest is how far the lid never opens past
# (0 = fully open); blink_gap_mult stretches the blink gap;
# cheek_up_per_loop counts happy cheek rises; saccades is the gaze
# size ("normal" or "small" for focused).
LIVE_FACE_FEELINGS = {
    "neutral": {"lid_rest": 0.0, "blink_gap_mult": 1.0,
                "cheek_up_per_loop": 0, "saccades": "normal"},
    "tired": {"lid_rest": 0.35, "blink_gap_mult": 1.0,
              "cheek_up_per_loop": 0, "saccades": "normal"},
    "sad": {"lid_rest": 0.1, "blink_gap_mult": 1.0,
            "cheek_up_per_loop": 0, "saccades": "normal"},
    "happy": {"lid_rest": 0.0, "blink_gap_mult": 1.0,
              "cheek_up_per_loop": 1, "saccades": "normal"},
    "focused": {"lid_rest": 0.0, "blink_gap_mult": 2.0,
                "cheek_up_per_loop": 0, "saccades": "small"},
}


def _live_face_rng(seed):
    import random

    return random.Random(seed)


def live_face_plan(seed=7, feeling="neutral", talking=False,
                   syllables=None, head_tilt_deg=None,
                   breath_units=None, breath_s=None):
    """Plan one live-face loop for a character face.

    Returns a plan dict: ``loop_s`` (6-8 s, derived from the blink
    tiling so every blink gap, including the wrap gap across the
    loop seam, stays in 3-4 s — 6-8 s for focused, one blink per
    loop), ``blinks`` (each {start, close_s 0.11, hold_s 0.04,
    reopen_s 0.19}), ``gaze`` (targets {t, x, y}: glide 0.5 s into
    each target, hold >= 1 s, last target at loop end equals the
    first), ``mouth`` (talking syllables, 8-14 x 0.18 s from t=0.5),
    ``head_tilt_deg`` (3-6, seeded sign), ``breath_units`` (1-2)
    and ``breath_s`` (3-5, free-running: breathing is not a loop
    key, so it is sampled on absolute time and never pops the loop),
    plus ``lid_clip_margin`` 2.0 and ``lower_lid_rise`` 0.15.
    Seeded inputs (head tilt, breath, syllables) default to a seeded
    draw inside their range. Raises ValueError for an unknown
    feeling, syllables outside 8-14, or any number outside its
    recipe range.
    """
    if feeling not in LIVE_FACE_FEELINGS:
        raise ValueError("unknown feeling %r" % (feeling,))
    felt = LIVE_FACE_FEELINGS[feeling]
    rng = _live_face_rng(seed)
    gap_lo, gap_hi = LIVE_FACE["blink_gap_s"]
    mult = float(felt["blink_gap_mult"])
    loop_s = round(rng.uniform(6.0, 8.0), 3)
    # Blink tiling: gaps in [3, 4] x mult, including the wrap gap.
    if mult > 1.0:
        # Focused: one blink per loop; the gap IS the loop.
        t1 = round(rng.uniform(0.5, loop_s - 0.34), 3)
        starts = [t1]
    else:
        g_a = round(rng.uniform(max(gap_lo, loop_s - gap_hi),
                                min(gap_hi, loop_s - gap_lo)), 3)
        t1 = round(rng.uniform(0.5, loop_s - g_a - 0.34), 3)
        starts = [t1, round(t1 + g_a, 3)]
    blinks = [{"start": s, "close_s": LIVE_FACE["blink_close_s"],
               "hold_s": 0.04,
               "reopen_s": LIVE_FACE["blink_reopen_s"]} for s in starts]
    # Gaze targets: first at (0, 0), then seeded holds of 1-2 s,
    # last at loop end back at (0, 0) — last key equals first.
    gaze = [{"t": 0.0, "x": 0.0, "y": 0.0}]
    t = 0.0
    span = 0.6 if felt["saccades"] == "small" else 1.0
    while t <= loop_s - 2.0:
        hold = rng.uniform(1.0, 2.0)
        nxt = round(t + LIVE_FACE["gaze_glide_s"] + hold, 3)
        # The final target glides in over the last 0.5 s, so this
        # target must also leave a >= 1 s hold before that glide.
        if nxt > loop_s - 1.5:
            break
        gaze.append({"t": nxt,
                     "x": round(rng.uniform(-span, span), 3),
                     "y": round(rng.uniform(-0.6 * span, 0.6 * span), 3)})
        t = nxt
    gaze.append({"t": loop_s, "x": 0.0, "y": 0.0})
    # Talking mouth: 8-14 syllables of 0.18 s from t = 0.5.
    mouth = {"talking": bool(talking), "syllables": 0,
             "syllable_s": LIVE_FACE["syllable_s"], "start_s": 0.5}
    if talking:
        n = (rng.randint(*LIVE_FACE["syllables"]) if syllables is None
             else int(syllables))
        if not (LIVE_FACE["syllables"][0] <= n <=
                LIVE_FACE["syllables"][1]):
            raise ValueError("syllables must be 8..14")
        mouth["syllables"] = n
    elif syllables is not None:
        raise ValueError("syllables given but talking is False")
    tilt = (rng.uniform(*LIVE_FACE["head_tilt_deg"]) *
            rng.choice((-1.0, 1.0)) if head_tilt_deg is None
            else float(head_tilt_deg))
    if not (LIVE_FACE["head_tilt_deg"][0] <= abs(tilt) <=
            LIVE_FACE["head_tilt_deg"][1]):
        raise ValueError("head_tilt_deg must be 3..6 in magnitude")
    units = (rng.uniform(*LIVE_FACE["breath_units"])
             if breath_units is None else float(breath_units))
    if not (LIVE_FACE["breath_units"][0] <= units <=
            LIVE_FACE["breath_units"][1]):
        raise ValueError("breath_units must be 1..2")
    period = (rng.uniform(*LIVE_FACE["breath_s"])
              if breath_s is None else float(breath_s))
    if not (LIVE_FACE["breath_s"][0] <= period <=
            LIVE_FACE["breath_s"][1]):
        raise ValueError("breath_s must be 3..5")
    return {"seed": seed, "feeling": feeling,
            "lid_rest": felt["lid_rest"],
            "blink_gap_mult": mult, "loop_s": loop_s,
            "blinks": blinks, "gaze": gaze, "mouth": mouth,
            "head_tilt_deg": round(tilt, 3),
            "breath_units": round(units, 3),
            "breath_s": round(period, 3),
            "lid_clip_margin": LIVE_FACE["lid_clip_margin"],
            "lower_lid_rise": LIVE_FACE["lower_lid_rise"],
            "cheek_up_per_loop": felt["cheek_up_per_loop"]}


def live_face_check(plan):
    """Check a live-face plan against the recipe; [] means it passes.

    Every number is checked: loop 6-9 s, blink gaps (including the
    wrap gap across the loop seam) in 3-4 s x gap_mult, close 0.11
    s, hold 0.03-0.05 s, reopen 0.19 s and slower than close, lower
    lid rise 0.15, lid clip margin 2.0, gaze glide 0.5 s, gaze holds
    >= 1 s, last gaze key equals first, syllables 8-14 at 0.18 s
    when talking, head tilt 3-6 deg, breath 1-2 units over 3-5 s,
    lid rest in its feeling range (tired 0.3-0.4, sad 0.1, else 0).
    """
    issues = []
    try:
        loop_s = float(plan["loop_s"])
    except (KeyError, TypeError, ValueError):
        return ["loop_s missing or not a number"]
    lo, hi = LIVE_FACE["loop_s"]
    if not (lo <= loop_s <= hi):
        issues.append("loop_s %.3f outside 6..9 s" % loop_s)
    mult = float(plan.get("blink_gap_mult", 1.0))
    gap_lo, gap_hi = LIVE_FACE["blink_gap_s"]
    starts = sorted(float(b["start"]) for b in plan.get("blinks", []))
    if not starts:
        issues.append("no blinks in plan")
    else:
        gaps = [b - a for a, b in zip(starts, starts[1:])]
        gaps.append(loop_s - starts[-1] + starts[0])
        for g in gaps:
            if not (gap_lo * mult - 1e-9 <= g <= gap_hi * mult + 1e-9):
                issues.append("blink gap %.3f outside %.1f..%.1f s"
                              % (g, gap_lo * mult, gap_hi * mult))
        for b in plan["blinks"]:
            if abs(float(b["close_s"]) - LIVE_FACE["blink_close_s"]) > 1e-9:
                issues.append("blink close %.3f != 0.11 s"
                              % float(b["close_s"]))
            hold = float(b["hold_s"])
            if not (LIVE_FACE["blink_hold_s"][0] - 1e-9 <= hold <=
                    LIVE_FACE["blink_hold_s"][1] + 1e-9):
                issues.append("blink hold %.3f outside 0.03..0.05 s"
                              % hold)
            if abs(float(b["reopen_s"]) - LIVE_FACE["blink_reopen_s"]) > 1e-9:
                issues.append("blink reopen %.3f != 0.19 s"
                              % float(b["reopen_s"]))
            if float(b["reopen_s"]) <= float(b["close_s"]):
                issues.append("blink reopen must be slower than close")
            if float(b["start"]) + float(b["close_s"]) + hold + \
                    float(b["reopen_s"]) > loop_s + 1e-9:
                issues.append("blink at %.3f overruns the loop"
                              % float(b["start"]))
    if abs(float(plan.get("lower_lid_rise", -1)) -
           LIVE_FACE["lower_lid_rise"]) > 1e-9:
        issues.append("lower_lid_rise != 0.15")
    if abs(float(plan.get("lid_clip_margin", -1)) -
           LIVE_FACE["lid_clip_margin"]) > 1e-9:
        issues.append("lid_clip_margin != 2.0")
    gaze = plan.get("gaze", [])
    if len(gaze) < 2:
        issues.append("gaze needs at least first + last target")
    else:
        if gaze[0]["t"] != 0.0 or gaze[-1]["t"] != loop_s:
            issues.append("gaze must start at 0 and end at loop_s")
        if (gaze[0]["x"], gaze[0]["y"]) != (gaze[-1]["x"], gaze[-1]["y"]):
            issues.append("last gaze key must equal first (loop closure)")
        for a, b in zip(gaze, gaze[1:]):
            hold = float(b["t"]) - float(a["t"]) - \
                LIVE_FACE["gaze_glide_s"]
            if hold < LIVE_FACE["gaze_hold_s"] - 1e-9:
                issues.append("gaze hold %.3f < 1 s before t=%.3f"
                              % (hold, float(b["t"])))
    mouth = plan.get("mouth", {})
    if mouth.get("talking"):
        n = mouth.get("syllables", 0)
        if not (LIVE_FACE["syllables"][0] <= n <=
                LIVE_FACE["syllables"][1]):
            issues.append("talking syllables %s outside 8..14" % (n,))
        if abs(float(mouth.get("syllable_s", -1)) -
               LIVE_FACE["syllable_s"]) > 1e-9:
            issues.append("syllable_s != 0.18 s")
    tilt = abs(float(plan.get("head_tilt_deg", 0.0)))
    if not (LIVE_FACE["head_tilt_deg"][0] - 1e-9 <= tilt <=
            LIVE_FACE["head_tilt_deg"][1] + 1e-9):
        issues.append("head tilt %.2f outside 3..6 deg" % tilt)
    units = float(plan.get("breath_units", 0.0))
    if not (LIVE_FACE["breath_units"][0] - 1e-9 <= units <=
            LIVE_FACE["breath_units"][1] + 1e-9):
        issues.append("breath_units %.2f outside 1..2" % units)
    period = float(plan.get("breath_s", 0.0))
    if not (LIVE_FACE["breath_s"][0] - 1e-9 <= period <=
            LIVE_FACE["breath_s"][1] + 1e-9):
        issues.append("breath_s %.2f outside 3..5 s" % period)
    rest = float(plan.get("lid_rest", -1.0))
    feeling = plan.get("feeling")
    if feeling == "tired":
        if not (0.3 - 1e-9 <= rest <= 0.4 + 1e-9):
            issues.append("tired lid_rest %.2f outside 0.3..0.4" % rest)
    elif feeling == "sad":
        if abs(rest - 0.1) > 1e-9:
            issues.append("sad lid_rest %.2f != 0.1" % rest)
    elif feeling in LIVE_FACE_FEELINGS:
        if abs(rest) > 1e-9:
            issues.append("%s lid_rest %.2f != 0" % (feeling, rest))
    else:
        issues.append("unknown feeling %r" % (feeling,))
    return issues


def live_face_sample(plan, t):
    """The live-face state at time *t* (seconds).

    Time wraps into the loop (``t % loop_s``), so the loop plays
    seamlessly: gaze last key equals first, blinks never straddle
    the seam. Returns ``lid_open`` 0..1 (asymmetric blink curve:
    close 0.11 s, hold 0.04 s, reopen 0.19 s; capped at
    1 - lid_rest for tired/sad lids), ``lower_lid_rise`` 0.15
    while a blink is running else 0.0, ``gaze`` (x, y) gliding 0.5
    s between targets, ``mouth_open`` 0..0.7 (one syllable pulse
    per 0.18 s while talking, else 0.0), ``head_tilt_deg``,
    ``breath`` 0..breath_units (free-running sinusoid on absolute
    time, period breath_s), ``cheek_up`` 0..1 (happy cheek rise
    once per loop).
    """
    loop_s = float(plan["loop_s"])
    tau = float(t) % loop_s
    lid_open = 1.0
    lower_rise = 0.0
    for b in plan["blinks"]:
        local = round(tau - float(b["start"]), 9)
        close = float(b["close_s"])
        hold = float(b["hold_s"])
        reopen = float(b["reopen_s"])
        if local < 0.0 or local >= close + hold + reopen:
            continue
        lower_rise = float(plan["lower_lid_rise"])
        if local < close:
            lid_open = 1.0 - local / close
        elif local < close + hold:
            lid_open = 0.0
        else:
            lid_open = (local - close - hold) / reopen
        break
    lid_open = min(lid_open, 1.0 - float(plan["lid_rest"]))
    gaze = plan["gaze"]
    gx, gy = gaze[-1]["x"], gaze[-1]["y"]
    for prev, cur in zip(gaze, gaze[1:]):
        ct = float(cur["t"])
        if tau < ct - LIVE_FACE["gaze_glide_s"]:
            gx, gy = prev["x"], prev["y"]
            break
        if tau < ct:
            f = (tau - (ct - LIVE_FACE["gaze_glide_s"])) / \
                LIVE_FACE["gaze_glide_s"]
            f = f * f * (3.0 - 2.0 * f)  # smoothstep
            gx = prev["x"] + (cur["x"] - prev["x"]) * f
            gy = prev["y"] + (cur["y"] - prev["y"]) * f
            break
        # else tau is in cur's hold (or later): keep scanning.
    mouth_open = 0.0
    mouth = plan["mouth"]
    if mouth.get("talking"):
        rel = tau - float(mouth["start_s"])
        syl = float(mouth["syllable_s"])
        idx = int(rel // syl) if rel >= 0 else -1
        if 0 <= idx < int(mouth["syllables"]):
            mouth_open = 0.7 * math.sin(math.pi * (rel - idx * syl) / syl)
    cheek = 0.0
    if plan.get("cheek_up_per_loop"):
        centre = 0.25 * loop_s
        if abs(tau - centre) < 0.25:
            cheek = 1.0 - abs(tau - centre) / 0.25
    breath = float(plan["breath_units"]) * (
        1.0 - math.cos(2.0 * math.pi * float(t) /
                       float(plan["breath_s"]))) / 2.0
    return {"lid_open": round(float(lid_open), 4),
            "lower_lid_rise": round(float(lower_rise), 4),
            "gaze": (round(float(gx), 4), round(float(gy), 4)),
            "mouth_open": round(float(mouth_open), 4),
            "head_tilt_deg": float(plan["head_tilt_deg"]),
            "breath": round(float(breath), 4),
            "cheek_up": round(float(cheek), 4)}


def live_face_report(plan):
    """Report for a live-face plan: issues, pass/fail, counts."""
    issues = live_face_check(plan)
    mouth = plan["mouth"]
    return {"plan": plan, "issues": issues, "passes": not issues,
            "loop_s": float(plan["loop_s"]),
            "blink_count": len(plan["blinks"]),
            "gaze_targets": len(plan["gaze"]),
            "talking": bool(mouth.get("talking")),
            "syllables": int(mouth.get("syllables", 0)),
            "talk_s": round(int(mouth.get("syllables", 0)) *
                            float(mouth.get("syllable_s", 0.0)), 3),
            "feeling": plan["feeling"]}


def live_face_text(plan):
    """One-line summary of a live-face plan."""
    rep = live_face_report(plan)
    talk = ("%d syllables, %.2f s talk"
            % (rep["syllables"], rep["talk_s"])) if rep["talking"] \
        else "silent"
    verdict = "passes" if rep["passes"] else \
        "fails: " + "; ".join(rep["issues"])
    return ("live face: %.2f s loop, %d blinks, %d gaze targets, "
            "%s, feeling %s — %s"
            % (rep["loop_s"], rep["blink_count"], rep["gaze_targets"],
               talk, rep["feeling"], verdict))


# Follow-through by delay (rossark-motion-skill study, MIT — model
# only, no code copied): a child part reads its parent's motion
# 60-150 ms earlier, at 0.3-0.6 strength, so motion ripples down
# the body instead of the figure moving as one rigid block. The
# study's head rule: head(t) = own(t) - 0.45 * lean(t - 110 ms).
FOLLOW_THROUGH = {
    "delay_ms": (60.0, 150.0),
    "strength": (0.3, 0.6),
    "default_delay_ms": 110.0,
    "default_strength": 0.45,
}


def _seconds_track(track, duration_s, what):
    """Validate a seconds-keyed track; return normalised keyframes.

    *track* is a list of {"t": seconds, "value": number}, first key
    at t=0, last at t=duration_s, times strictly increasing. Raises
    ValueError on any violation.
    """
    if not isinstance(track, list) or len(track) < 2:
        raise ValueError("%s needs >= 2 keyframes" % what)
    keys = []
    prev = None
    for key in track:
        if not isinstance(key, dict):
            raise ValueError("%s keyframe must be an object" % what)
        t, v = key.get("t"), key.get("value")
        if not isinstance(t, (int, float)) or not isinstance(v, (int, float)):
            raise ValueError("%s time and value must be numbers" % what)
        if not (math.isfinite(float(t)) and math.isfinite(float(v))):
            raise ValueError("%s time and value must be finite" % what)
        t, v = float(t), float(v)
        if not (0.0 <= t <= duration_s):
            raise ValueError("%s time %.3f outside 0..%.3f"
                             % (what, t, duration_s))
        if prev is not None and t <= prev:
            raise ValueError("%s times must strictly increase" % what)
        keys.append({"t": round(t, 6), "value": round(v, 6)})
        prev = t
    if keys[0]["t"] != 0.0 or keys[-1]["t"] != duration_s:
        raise ValueError("%s must start at t=0 and end at t=%.3f"
                         % (what, duration_s))
    return keys


def _interp_seconds_track(keys, t):
    """Linear interpolation of a validated seconds track; clamps."""
    if t <= keys[0]["t"]:
        return keys[0]["value"]
    if t >= keys[-1]["t"]:
        return keys[-1]["value"]
    for left, right in zip(keys, keys[1:]):
        if left["t"] <= t <= right["t"]:
            span = right["t"] - left["t"]
            u = (t - left["t"]) / span
            return left["value"] + (right["value"] - left["value"]) * u
    raise AssertionError("no segment")


def follow_through_plan(parent, children, duration_s,
                        delay_ms=None, strength=None, loop=False):
    """Plan follow-through: children lag their parent by a delay.

    *parent* is a seconds-keyed track (e.g. body lean in degrees)
    covering [0, duration_s]. *children* is a list of dicts {name,
    own}: ``own`` is the child's own motion — a constant number or
    a seconds-keyed track over the same span — and each child may
    override ``delay_ms`` / ``strength``. Defaults: delay 110 ms,
    strength 0.45, the study's head numbers. Delay must be 60-150
    ms and strength 0.3-0.6 (recipe range); anything outside raises
    ValueError, as do bad tracks, duplicate child names, or a
    non-positive duration.
    """
    if not isinstance(duration_s, (int, float)) or duration_s <= 0:
        raise ValueError("duration_s must be positive")
    duration_s = float(duration_s)
    lo_d, hi_d = FOLLOW_THROUGH["delay_ms"]
    lo_s, hi_s = FOLLOW_THROUGH["strength"]
    delay = (FOLLOW_THROUGH["default_delay_ms"] if delay_ms is None
             else float(delay_ms))
    streng = (FOLLOW_THROUGH["default_strength"] if strength is None
              else float(strength))
    if not (lo_d <= delay <= hi_d):
        raise ValueError("delay_ms must be %.0f..%.0f" % (lo_d, hi_d))
    if not (lo_s <= streng <= hi_s):
        raise ValueError("strength must be %.1f..%.1f" % (lo_s, hi_s))
    parent_keys = _seconds_track(parent, duration_s, "parent track")
    if not isinstance(children, list) or not children:
        raise ValueError("children needs >= 1 child")
    seen = set()
    kids = []
    for child in children:
        if not isinstance(child, dict):
            raise ValueError("child must be an object")
        name = child.get("name")
        if not isinstance(name, str) or not name:
            raise ValueError("child needs a non-empty name")
        if name in seen:
            raise ValueError("duplicate child %r" % name)
        seen.add(name)
        c_delay = (delay if child.get("delay_ms") is None
                   else float(child["delay_ms"]))
        c_streng = (streng if child.get("strength") is None
                    else float(child["strength"]))
        if not (lo_d <= c_delay <= hi_d):
            raise ValueError("child %r delay_ms must be %.0f..%.0f"
                             % (name, lo_d, hi_d))
        if not (lo_s <= c_streng <= hi_s):
            raise ValueError("child %r strength must be %.1f..%.1f"
                             % (name, lo_s, hi_s))
        own = child.get("own")
        if isinstance(own, (int, float)):
            if not math.isfinite(float(own)):
                raise ValueError("child %r own must be finite" % name)
            own_norm = {"constant": round(float(own), 6)}
        elif isinstance(own, list):
            own_norm = {"track": _seconds_track(
                own, duration_s, "child %r own track" % name)}
        else:
            raise ValueError("child %r own must be a number or a track"
                             % name)
        kids.append({"name": name, "own": own_norm,
                     "delay_ms": round(c_delay, 3),
                     "strength": round(c_streng, 3)})
    return {"parent": parent_keys, "children": kids,
            "duration_s": round(duration_s, 6),
            "delay_ms": round(delay, 3),
            "strength": round(streng, 3),
            "loop": bool(loop)}


def _follow_through_own(child, t):
    own = child["own"]
    if "constant" in own:
        return own["constant"]
    return _interp_seconds_track(own["track"], t)


def follow_through_sample(plan, t):
    """Sample a follow-through plan at time *t* (seconds).

    Returns {"t": t, "values": {child: value}} with
    value = own(t) - strength * parent(t - delay). Before the delay
    has elapsed the child reads the parent's starting pose (the
    parent track clamps to its first keyframe).
    """
    if not (0.0 <= t <= plan["duration_s"]):
        raise ValueError("t must be in 0..%.3f" % plan["duration_s"])
    values = {}
    for child in plan["children"]:
        delayed = t - child["delay_ms"] / 1000.0
        if plan.get("loop"):
            # A looping parent wraps: at t=0 the child reads the
            # parent's pose just before the seam, so sample(0) ==
            # sample(duration) and the loop has no pop.
            delayed %= plan["duration_s"]
        parent_v = _interp_seconds_track(plan["parent"], delayed)
        values[child["name"]] = round(
            _follow_through_own(child, t)
            - child["strength"] * parent_v, 6)
    return {"t": round(float(t), 6), "values": values}


def follow_through_check(plan):
    """Check a follow-through plan against the recipe; [] passes.

    Delay 60-150 ms and strength 0.3-0.6 per child, a parent that
    actually moves (a constant parent makes the delay dead), and —
    for a looping plan — a clean seam: parent and every child own
    track must end where they started, so sample(0) == sample(end).
    """
    issues = []
    lo_d, hi_d = FOLLOW_THROUGH["delay_ms"]
    lo_s, hi_s = FOLLOW_THROUGH["strength"]
    for child in plan["children"]:
        if not (lo_d <= child["delay_ms"] <= hi_d):
            issues.append("child %r delay %.1f ms outside %.0f..%.0f"
                          % (child["name"], child["delay_ms"], lo_d, hi_d))
        if not (lo_s <= child["strength"] <= hi_s):
            issues.append("child %r strength %.2f outside %.1f..%.1f"
                          % (child["name"], child["strength"], lo_s, hi_s))
    parent_vals = [k["value"] for k in plan["parent"]]
    if max(parent_vals) - min(parent_vals) < 1e-9:
        issues.append("dead delay: parent never moves, so the delay "
                      "changes nothing")
    if plan.get("loop"):
        dur = plan["duration_s"]
        if abs(parent_vals[0] - parent_vals[-1]) > 1e-9:
            issues.append("loop seam: parent ends %.3f but starts %.3f"
                          % (parent_vals[-1], parent_vals[0]))
        for child in plan["children"]:
            own = child["own"]
            if "track" in own:
                vals = [k["value"] for k in own["track"]]
                if abs(vals[0] - vals[-1]) > 1e-9:
                    issues.append("loop seam: child %r own ends %.3f "
                                  "but starts %.3f"
                                  % (child["name"], vals[-1], vals[0]))
        s0 = follow_through_sample(plan, 0.0)["values"]
        s1 = follow_through_sample(plan, dur)["values"]
        for name in s0:
            if abs(s0[name] - s1[name]) > 1e-6:
                issues.append("loop seam: child %r samples %.3f at t=0 "
                              "but %.3f at t=%.3f"
                              % (name, s0[name], s1[name], dur))
    return issues


def follow_through_report(plan):
    """Report for a follow-through plan: issues, pass/fail, reach."""
    issues = follow_through_check(plan)
    dur = plan["duration_s"]
    steps = 40
    max_dev = 0.0
    for i in range(steps + 1):
        t = dur * i / steps
        got = follow_through_sample(plan, t)["values"]
        for child in plan["children"]:
            own = _follow_through_own(child, t)
            max_dev = max(max_dev, abs(got[child["name"]] - own))
    return {"plan": plan, "issues": issues, "passes": not issues,
            "duration_s": float(dur),
            "children": [c["name"] for c in plan["children"]],
            "delay_ms": float(plan["delay_ms"]),
            "strength": float(plan["strength"]),
            "max_deviation": round(max_dev, 6)}


def follow_through_text(plan):
    """One-line summary of a follow-through plan."""
    rep = follow_through_report(plan)
    verdict = "passes" if rep["passes"] else \
        "fails: " + "; ".join(rep["issues"])
    return ("follow-through: %d child(ren) (%s), delay %.0f ms, "
            "strength %.2f, max deviation %.2f — %s"
            % (len(rep["children"]), ", ".join(rep["children"]),
               rep["delay_ms"], rep["strength"],
               rep["max_deviation"], verdict))


# --- Gait solver: a walk solved from leg reach ---------------------------
# Model only (JDhruv14/line-art-animation study, MIT -- no code copied):
# in that repo a walk is *solved*, not posed -- the solver takes leg
# length, stride and cadence and derives hip height from how far the
# stance leg reaches, bends the knee with two-bone IK, and peels the
# heel (heel strike -> flat -> toe-off) from the foot's pitch. This is
# the Pen's version: ``draw_walker`` still poses a sprite by sine
# swing, but a gait-solved walk is checked before it ships -- a stride
# the legs cannot reach, a foot under the floor, a locked knee, or a
# foot pitched past its limit is an error, never a silent bad frame.
# Coordinates are y-up, ground at ``ground_y``, x forward, hip above
# the feet; the solver is a pure function of phase in [0, 1).

GAIT_STANCE_FRACTION = 0.6
GAIT_HEEL_STRIKE_PITCH_DEG = 25.0
GAIT_TOE_OFF_PITCH_DEG = -35.0
GAIT_FOOT_CLEARANCE = 0.08
GAIT_KNEE_SOFTNESS = 0.98
GAIT_HIP_MIN_FRACTION = 0.75
GAIT_HIP_WARN_FRACTION = 0.85
GAIT_PITCH_LIMIT_DEG = 45.0
GAIT_MAX_KNEE_FLEX_DEG = 150.0
# Foot pitch (deg, + toe up) at local phase u: heel strike, flat,
# toe-off, swing recovery, next strike.
GAIT_FOOT_PITCH_KEYS = ((0.0, 25.0), (0.3, 0.0), (0.6, -35.0),
                        (0.8, 5.0), (1.0, 25.0))


def _gait_fingerprint(inputs):
    """SHA-256 of the canonical plan inputs (plan tamper check)."""
    import hashlib
    import json

    return hashlib.sha256(json.dumps(inputs, sort_keys=True).encode(
        "utf-8")).hexdigest()


def _gait_plan_inputs(plan):
    return {"leg_length": float(plan["leg_length"]),
            "thigh": float(plan["thigh"]),
            "shin": float(plan["shin"]),
            "stride_length": float(plan["stride_length"]),
            "steps_per_second": float(plan["steps_per_second"]),
            "ground_y": float(plan["ground_y"]),
            "foot_lift": float(plan["foot_lift"])}


def _gait_validate_plan(plan):
    """Raise ValueError unless *plan* is a sound gait_solver_plan."""
    if not isinstance(plan, dict) or plan.get("kind") != "gait_solver":
        raise ValueError("not a gait_solver_plan dict")
    if not plan.get("ok") or "fingerprint" not in plan:
        errors = plan.get("errors") or ["gait solver plan not ok"]
        raise ValueError("gait solver plan not ok: " + "; ".join(errors))
    expect = gait_solver_plan(**_gait_plan_inputs(plan))
    if not expect["ok"] or expect["fingerprint"] != plan["fingerprint"]:
        raise ValueError(
            "gait solver plan fingerprint mismatch: the embedded "
            "inputs do not match the plan")
    return plan


def gait_solver_plan(leg_length=100.0, thigh=None, shin=None,
                     stride_length=60.0, steps_per_second=2.0,
                     ground_y=0.0, foot_lift=None):
    """Plan a gait-solved walk.

    ``leg_length`` is thigh + shin (defaults split the leg in half);
    ``stride_length`` is the full heel-strike to heel-strike distance
    of one leg and must be shorter than twice the leg length, or the
    legs could never reach it. ``steps_per_second`` is the cadence
    (two steps per cycle). ``foot_lift`` is the peak swing-foot
    clearance and defaults to 8% of the leg length. A plan with
    ``ok`` False names the broken input instead of raising, like
    :func:`film_pipeline.surface_detail_bible_plan`; the check and
    the solver raise on it.
    """
    errors = []
    plan = {"ok": False, "errors": errors, "kind": "gait_solver"}
    if not isinstance(leg_length, (int, float)) \
            or isinstance(leg_length, bool) or leg_length <= 0:
        errors.append("leg_length must be a positive number")
        return plan
    leg_length = float(leg_length)
    if thigh is None:
        thigh = leg_length / 2.0
    if shin is None:
        shin = leg_length - thigh
    if not isinstance(thigh, (int, float)) \
            or isinstance(thigh, bool) or thigh <= 0:
        errors.append("thigh must be a positive number")
        return plan
    if not isinstance(shin, (int, float)) \
            or isinstance(shin, bool) or shin <= 0:
        errors.append("shin must be a positive number")
        return plan
    thigh, shin = float(thigh), float(shin)
    if abs(thigh + shin - leg_length) > 1e-6:
        errors.append("thigh + shin (%.3f) must equal leg_length "
                      "(%.3f)" % (thigh + shin, leg_length))
        return plan
    if not isinstance(stride_length, (int, float)) \
            or isinstance(stride_length, bool) or stride_length <= 0:
        errors.append("stride_length must be a positive number")
        return plan
    stride_length = float(stride_length)
    if stride_length >= 2.0 * leg_length:
        errors.append("stride_length %.3f is unreachable: the legs "
                      "can reach at most %.3f"
                      % (stride_length, 2.0 * leg_length))
        return plan
    if not isinstance(steps_per_second, (int, float)) \
            or isinstance(steps_per_second, bool) \
            or not 0.0 < steps_per_second <= 6.0:
        errors.append("steps_per_second must be in (0, 6]")
        return plan
    if not isinstance(ground_y, (int, float)) \
            or isinstance(ground_y, bool):
        errors.append("ground_y must be a number")
        return plan
    if foot_lift is None:
        foot_lift = GAIT_FOOT_CLEARANCE * leg_length
    if not isinstance(foot_lift, (int, float)) \
            or isinstance(foot_lift, bool) or foot_lift < 0:
        errors.append("foot_lift must be a non-negative number")
        return plan
    inputs = {"leg_length": leg_length, "thigh": thigh, "shin": shin,
              "stride_length": stride_length,
              "steps_per_second": float(steps_per_second),
              "ground_y": float(ground_y),
              "foot_lift": float(foot_lift)}
    plan.update({"ok": True,
                 "fingerprint": _gait_fingerprint(inputs),
                 "kind": "gait_solver",
                 "stance_fraction": GAIT_STANCE_FRACTION,
                 "local_only": True, "paid_routes": False})
    plan.update(inputs)
    return plan


def _gait_smoothstep(v):
    """Smoothstep in [0, 1]: eases the swing foot out and in."""
    v = max(0.0, min(1.0, float(v)))
    return v * v * (3.0 - 2.0 * v)


def _gait_foot_pitch(u):
    """Foot pitch in degrees at local phase *u* in [0, 1].

    Piecewise linear through :data:`GAIT_FOOT_PITCH_KEYS`: heel
    strike toe-up (+25), flat at mid-stance (0), toe-off heel-up
    (-35), then the swing recovers toward the next strike.
    """
    keys = GAIT_FOOT_PITCH_KEYS
    if u <= keys[0][0]:
        return float(keys[0][1])
    for (u0, p0), (u1, p1) in zip(keys, keys[1:]):
        if u <= u1:
            f = (u - u0) / (u1 - u0) if u1 > u0 else 0.0
            return p0 + (p1 - p0) * f
    return float(keys[-1][1])


def _gait_leg(plan, u):
    """Solve one leg at local phase *u* in [0, 1].

    Returns stance flag, foot position, knee position, foot pitch
    and knee flex -- but not hip height, which is shared by both
    legs and solved from the stance leg(s) in :func:`gait_solve`.
    The foot's x is relative to the hip; y is absolute (ground at
    ``ground_y``). The knee comes from two-bone IK with the knee
    forward of the hip-to-foot line.
    """
    leg = float(plan["leg_length"])
    thigh = float(plan["thigh"])
    shin = float(plan["shin"])
    stride = float(plan["stride_length"])
    ground_y = float(plan["ground_y"])
    stance = u < GAIT_STANCE_FRACTION
    half = stride / 2.0
    if stance:
        # Planted: the hip travels over the foot, so the foot goes
        # from +stride/2 ahead at heel strike to -stride/2 behind
        # at toe-off.
        fx = half - stride * (u / GAIT_STANCE_FRACTION)
        fy = ground_y
    else:
        v = (u - GAIT_STANCE_FRACTION) / (1.0 - GAIT_STANCE_FRACTION)
        fx = -half + stride * _gait_smoothstep(v)
        fy = ground_y + float(plan["foot_lift"]) * math.sin(math.pi * v)
    pitch = _gait_foot_pitch(u)
    return {"u": round(float(u), 6), "stance": bool(stance),
            "foot": (round(fx, 6), round(fy, 6)),
            "pitch_deg": round(pitch, 6),
            "knee": None, "knee_flex_deg": None, "reach": None}


def gait_solve(plan, phase):
    """Solve the walk at cycle *phase* in [0, 1).

    The hip height comes from the stance leg's reach -- the hip sits
    as high as the longest-reaching planted leg allows, with a 2%
    knee softness so the knee is never locked straight:
    ``h = 0.98 * sqrt(L^2 - d^2)`` where ``d`` is the furthest
    stance foot from under the hip. The hip also descends early
    enough for the swing foot to reach its next heel strike: the
    hip is the lower of the stance height and the height the swing
    foot allows (``fy + sqrt((0.98L)^2 - fx^2)``), which is the
    weight transfer into the strike -- so the foot never snaps
    forward at the strike and every solved pose is geometrically
    possible. Each knee is placed by two-bone IK. Returns hip
    height, hip y, and per-leg stance, foot, knee, pitch and flex.
    A pure function: the same phase always solves the same pose.
    """
    _gait_validate_plan(plan)
    phase = float(phase) % 1.0
    leg = float(plan["leg_length"])
    thigh = float(plan["thigh"])
    shin = float(plan["shin"])
    ground_y = float(plan["ground_y"])
    legs = {}
    for name, offset in (("left", 0.0), ("right", 0.5)):
        legs[name] = _gait_leg(plan, (phase + offset) % 1.0)
    reaches = [abs(leg_d["foot"][0]) for leg_d in legs.values()
               if leg_d["stance"]]
    d_max = max(reaches) if reaches else 0.0
    hip_height = GAIT_KNEE_SOFTNESS * math.sqrt(
        max(leg * leg - d_max * d_max, 0.0))
    # Weight transfer: the swing foot must be able to reach its
    # next heel strike at this hip height, so the hip descends
    # toward the strike instead of the foot snapping forward.
    reach_limit = GAIT_KNEE_SOFTNESS * leg
    for leg_d in legs.values():
        if leg_d["stance"]:
            continue
        fx, fy = leg_d["foot"]
        allowed = (fy - ground_y) + math.sqrt(max(
            reach_limit * reach_limit - fx * fx, 0.0))
        hip_height = min(hip_height, allowed)
    hip_y = ground_y + hip_height
    for leg_d in legs.values():
        fx, fy = leg_d["foot"]
        dist = math.hypot(fx, hip_height - (fy - ground_y))
        dist = min(dist, leg)
        theta = math.atan2((fy - ground_y) - hip_height, fx)
        cos_a = (thigh * thigh + dist * dist - shin * shin) \
            / (2.0 * thigh * dist) if dist > 0 else 1.0
        alpha = math.acos(max(-1.0, min(1.0, cos_a)))
        kx = thigh * math.cos(theta + alpha)
        ky = hip_height + thigh * math.sin(theta + alpha)
        cos_i = (thigh * thigh + shin * shin - dist * dist) \
            / (2.0 * thigh * shin)
        interior = math.acos(max(-1.0, min(1.0, cos_i)))
        leg_d["knee"] = (round(kx, 6), round(ground_y + ky, 6))
        leg_d["knee_flex_deg"] = round(
            180.0 - math.degrees(interior), 6)
        leg_d["reach"] = round(dist, 6)
    return {"phase": round(phase, 6),
            "hip_height": round(hip_height, 6),
            "hip_y": round(hip_y, 6),
            "legs": legs}


def _gait_finding(code, severity, phase, message, hint):
    return {"code": code, "severity": severity, "phase": phase,
            "message": message, "hint": hint}


def _gait_check_sample(plan, sample, findings):
    """Apply the per-sample gait rules; appends at most one finding
    per code (worst value, first phase it appears at)."""
    leg = float(plan["leg_length"])
    ground_y = float(plan["ground_y"])
    phase = sample["phase"]
    hip = sample["hip_height"]
    worst = {}
    for name, leg_d in sample["legs"].items():
        fx, fy = leg_d["foot"]
        if fy < ground_y - 1e-6:
            worst["gait-foot-below-ground"] = (
                "error", "%s foot at y %.2f is below the ground "
                "(%.2f) at phase %.2f" % (name, fy, ground_y, phase),
                "lift the swing foot or shorten the stride so the "
                "foot never goes under the floor")
        pitch = leg_d["pitch_deg"]
        if abs(pitch) > GAIT_PITCH_LIMIT_DEG:
            worst["gait-foot-pitch"] = (
                "error", "%s foot pitched %.1f deg at phase %.2f, "
                "past the %.0f deg limit" % (name, pitch, phase,
                                            GAIT_PITCH_LIMIT_DEG),
                "keep the heel-peel pitch inside -45..+45 deg")
        flex = leg_d["knee_flex_deg"]
        if flex is not None and not 0.0 < flex <= GAIT_MAX_KNEE_FLEX_DEG:
            worst["gait-knee-flex"] = (
                "error", "%s knee flex %.1f deg at phase %.2f is "
                "outside (0, %.0f]" % (name, flex, phase,
                                       GAIT_MAX_KNEE_FLEX_DEG),
                "a locked (0 deg) or over-bent knee means the "
                "stride is unreachable for these legs")
        reach = leg_d["reach"]
        if reach is not None and reach > leg + 1e-6:
            worst["gait-overreach"] = (
                "error", "%s foot %.2f from the hip at phase %.2f "
                "is further than the leg (%.2f)" % (name, reach,
                                                    phase, leg),
                "shorten the stride so the hip-to-foot distance "
                "never exceeds the leg length")
    if hip < GAIT_HIP_MIN_FRACTION * leg:
        worst["gait-hip-too-low"] = (
            "error", "hip %.2f at phase %.2f is below %.0f%% of the "
            "leg (%.2f) -- the walker is crouching through the "
            "stride" % (hip, phase, GAIT_HIP_MIN_FRACTION * 100,
                        GAIT_HIP_MIN_FRACTION * leg),
            "shorten the stride so the hip stays above 75% of the "
            "leg length")
    elif hip > leg + 1e-6:
        worst["gait-hip-too-high"] = (
            "error", "hip %.2f at phase %.2f is above the leg "
            "length (%.2f)" % (hip, phase, leg),
            "the hip can never sit higher than the leg is long")
    elif hip < GAIT_HIP_WARN_FRACTION * leg:
        worst["gait-hip-low"] = (
            "warning", "hip %.2f at phase %.2f is below %.0f%% of "
            "the leg (%.2f) -- a deep crouch" % (
                hip, phase, GAIT_HIP_WARN_FRACTION * 100,
                GAIT_HIP_WARN_FRACTION * leg),
            "shorten the stride a little so the walk stays tall")
    for code, (severity, message, hint) in worst.items():
        if code not in findings:
            findings[code] = _gait_finding(code, severity, phase,
                                           message, hint)


def gait_solver_check(plan, samples=None, phases=41):
    """Check a gait-solved walk.

    With no ``samples`` the walk is solved at *phases* evenly spaced
    phases in [0, 1) and every sample is checked. With ``samples`` --
    a list of :func:`gait_solve` dicts, e.g. from another solver --
    those samples are checked instead, so a broken solver's output
    fails here rather than rendering wrong. Rules: no foot below the
    ground (``gait-foot-below-ground``); hip between 75% and 100%
    of the leg (``gait-hip-too-low`` / ``gait-hip-too-high``, warning
    below 85%); knee flex in (0, 150] (``gait-knee-flex``); foot
    pitch within +/-45 deg (``gait-foot-pitch``); hip-to-foot reach
    within the leg (``gait-overreach``). Returns ``ok``, counts,
    findings (one per code), hip range and peak foot lift.
    Structural problems (a plan that is not ok, a fingerprint
    mismatch, a malformed sample) raise ValueError.
    """
    _gait_validate_plan(plan)
    if samples is None:
        if not isinstance(phases, int) or isinstance(phases, bool) \
                or phases < 2:
            raise ValueError("phases must be an int >= 2")
        samples = [gait_solve(plan, i / float(phases))
                   for i in range(phases)]
    if not isinstance(samples, (list, tuple)) or not samples:
        raise ValueError("samples must be a non-empty list of "
                         "gait_solve dicts")
    for i, sample in enumerate(samples):
        if not isinstance(sample, dict) \
                or "phase" not in sample \
                or "hip_height" not in sample \
                or not isinstance(sample.get("legs"), dict) \
                or set(sample["legs"]) != {"left", "right"}:
            raise ValueError("sample %d is not a gait_solve dict" % i)
        for name, leg_d in sample["legs"].items():
            if not isinstance(leg_d, dict) \
                    or "foot" not in leg_d \
                    or "pitch_deg" not in leg_d \
                    or "knee_flex_deg" not in leg_d \
                    or "reach" not in leg_d:
                raise ValueError(
                    "sample %d leg %r is not a solved leg" % (i, name))
    findings = {}
    hip_min = min(s["hip_height"] for s in samples)
    hip_max = max(s["hip_height"] for s in samples)
    max_lift = 0.0
    for sample in samples:
        for leg_d in sample["legs"].values():
            max_lift = max(max_lift,
                           leg_d["foot"][1] - float(plan["ground_y"]))
        _gait_check_sample(plan, sample, findings)
    found = list(findings.values())
    errors = sum(1 for f in found if f["severity"] == "error")
    warnings = sum(1 for f in found if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors, "warnings": warnings,
            "samples": len(samples), "findings": found,
            "hip_min": round(hip_min, 6), "hip_max": round(hip_max, 6),
            "max_foot_lift": round(max_lift, 6)}


def gait_solver_report(plan, samples=None, phases=41):
    """Report for a gait-solved walk: findings, pass/fail, hip range
    and peak foot lift."""
    result = gait_solver_check(plan, samples, phases)
    return {"plan": plan, "issues": result["findings"],
            "passes": result["ok"], "errors": result["errors"],
            "warnings": result["warnings"],
            "samples": result["samples"],
            "hip_min": result["hip_min"],
            "hip_max": result["hip_max"],
            "max_foot_lift": result["max_foot_lift"],
            "leg_length": float(plan["leg_length"]),
            "stride_length": float(plan["stride_length"]),
            "steps_per_second": float(plan["steps_per_second"])}


def gait_solver_text(plan, samples=None, phases=41):
    """One-line summary of a gait-solved walk."""
    rep = gait_solver_report(plan, samples, phases)
    verdict = "passes" if rep["passes"] else \
        "fails: " + "; ".join(f["message"] for f in rep["issues"])
    return ("gait: leg %.0f, stride %.0f, %.1f steps/s, hip "
            "%.1f..%.1f, peak lift %.1f, %d sample(s) -- %s"
            % (rep["leg_length"], rep["stride_length"],
               rep["steps_per_second"], rep["hip_min"], rep["hip_max"],
               rep["max_foot_lift"], rep["samples"], verdict))
