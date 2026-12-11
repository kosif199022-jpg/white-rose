"""Living Pen — film_camera: camera moves on still frames and layers.

A virtual camera that never moves a real camera: it crops, scales and
shifts frames and layered depth planes, deterministically. Given the
same (t, params) it always returns the same frame.

Moves
-----
- ``pan`` / ``tilt`` — shift the view window by a fraction of the frame.
- ``push_in`` / ``pull_out`` — zoom toward / away from a focus point.
- ``dolly_parallax`` — layered depth planes shift at different rates:
  near planes move more than far ones (factor ``1 / (1 + depth)``,
  the same rule as ``camera.camera_frame``).
- ``handheld_shake`` — small deterministic micro-shake from summed
  sines (no RNG, so it is repeatable frame to frame).

All moves can be driven by a ``motion_tracks`` keyframe track
(``sample``), so a move eases in and out instead of jumping. Frames
are NumPy ``uint8`` RGB or RGBA arrays; the transform is done with
Pillow (cv2 is not required here, so the camera works identically
with or without it).
"""

from __future__ import annotations

import math

import numpy as np
from PIL import Image

from motion_tracks import sample as _sample_track
from motion_tracks import settle as _settle
from motion_tracks import wander as _wander

__all__ = [
    "camera_transform",
    "pan",
    "tilt",
    "zoom",
    "dolly_parallax",
    "handheld_shake",
    "apply_move",
    # Directing numbers (video-editor-skills / video-talkcraft studies).
    "ZOOM_ALTERNATION",
    "PUNCH_IN_SCALE",
    "PUSH_IN_FRACTION",
    "PUSH_IN_MIN_S",
    "PUSH_IN_MAX_S",
    "PUNCH_OUT_SCALE",
    "PUNCH_IN_SCALE_CUT",
    "SLOW_PUSH_RANGE",
    "MAX_STATIC_HOLD_FRAMES",
    "DOF_TABLE",
    "zoom_alternation",
    "alternate_zoom",
    "punch_in_scale",
    "push_in_12pct",
    "punch_scale",
    "slow_push_scale",
    "ease_out_burst_scale",
    "creeping_hold_ok",
    "continuous_camera_ok",
    "dof_blur",
    "log_space_zoom",
    "om_space_focus",
    "om_space_camera",
    # Audit 2026-12-09: live public functions that were missing from
    # __all__ -- `from film_camera import *` silently dropped them.
    "camera_solve_plan",
    "control_bundle_plan",
    # Camera-move + transition taxonomy (2026-12-09, papercut model).
    "CAMERA_MOVES_17",
    "SCENE_TRANSITIONS_10",
    "CAMERA_TRANSITION_MIN_S",
    "CAMERA_TRANSITION_MAX_S",
    "camera_moves_coverage",
    "camera_moves_plan",
    "camera_moves_check",
    "camera_moves_report",
    "camera_moves_text",
]

# Jump cuts alternate 100% / 107.5%; a new scene always starts at 100%.
ZOOM_ALTERNATION = (1.00, 1.075)
# Punch-in 115% — for the punchline line only, nowhere else.
PUNCH_IN_SCALE = 1.15
# Push-in 12% over 16–20 s (far/close optimised Ken Burns numbers).
PUSH_IN_FRACTION = 0.12
PUSH_IN_MIN_S = 16.0
PUSH_IN_MAX_S = 20.0
# Cut punch: 1.28x out / 1.50x in.
PUNCH_OUT_SCALE = 1.28
PUNCH_IN_SCALE_CUT = 1.50
# One extremely slow push/pull per scene: 1.00 -> 1.04–1.06 (or reverse).
SLOW_PUSH_RANGE = (1.04, 1.06)
# Creeping holds: no static hold may last 4 frames or more — the frame
# must always be creeping, even if only by the slow push.
MAX_STATIC_HOLD_FRAMES = 4

# Depth-of-field table: (focus distance band) -> blur radius in px and
# the aperture that reads with it. Own numbers for the Pen's DOF model.
DOF_TABLE = {
    "near": {"focus_frac": 0.25, "blur_px": 10.0, "aperture": "f/1.8"},
    "mid": {"focus_frac": 0.50, "blur_px": 5.0, "aperture": "f/2.8"},
    "far": {"focus_frac": 0.75, "blur_px": 2.0, "aperture": "f/5.6"},
    "deep": {"focus_frac": 0.50, "blur_px": 0.0, "aperture": "f/11"},
}


def zoom_alternation(shot_index):
    """Jump-cut zoom for shot *shot_index*: 1.00, 1.075, 1.00, ...

    A new scene always starts at 100% (shot index 0 -> 1.00).
    """
    if int(shot_index) < 0:
        raise ValueError("shot_index must be non-negative")
    return ZOOM_ALTERNATION[int(shot_index) % 2]


def alternate_zoom(previous_scale):
    """The other zoom of the alternation: 1.00 <-> 1.075."""
    prev = float(previous_scale)
    if abs(prev - ZOOM_ALTERNATION[0]) < 1e-9:
        return ZOOM_ALTERNATION[1]
    if abs(prev - ZOOM_ALTERNATION[1]) < 1e-9:
        return ZOOM_ALTERNATION[0]
    raise ValueError("previous scale %.3f is not part of the "
                     "100%% / 107.5%% alternation" % prev)


def punch_in_scale(is_punchline):
    """115% punch-in — only when *is_punchline* is true, else 1.00.

    The punch-in belongs to the punchline line only; any other line
    stays at 100%.
    """
    return PUNCH_IN_SCALE if is_punchline else 1.0


def push_in_12pct(t, duration):
    """Ken Burns push-in: scale 1.00 -> 1.12 over *duration* seconds.

    *duration* must be in [16, 20] s (the far/close-optimised window);
    the move eases in and out (smoothstep), so the midpoint is 1.06.
    """
    duration = float(duration)
    if not (PUSH_IN_MIN_S <= duration <= PUSH_IN_MAX_S):
        raise ValueError("push-in duration must be in [%.0f, %.0f] s, "
                         "got %.1f" % (PUSH_IN_MIN_S, PUSH_IN_MAX_S,
                                       duration))
    phase = max(0.0, min(1.0, float(t) / duration))
    u = phase * phase * (3.0 - 2.0 * phase)
    return 1.0 + PUSH_IN_FRACTION * u


def punch_scale(direction):
    """Cut punch scale: ``"out"`` -> 1.28x, ``"in"`` -> 1.50x."""
    if direction == "out":
        return PUNCH_OUT_SCALE
    if direction == "in":
        return PUNCH_IN_SCALE_CUT
    raise ValueError("punch direction must be 'out' or 'in'")


def slow_push_scale(t, duration, target=1.05, direction="in"):
    """One extremely slow push/pull: 1.00 -> *target* over *duration*.

    *target* must be in [1.04, 1.06] for a push (``direction="in"``)
    or the same range reversed for a pull (``"out"``: 1.06 -> 1.00
    style, i.e. start at *target*, end at 1.00). Only ONE such move
    per scene; the move is linear in log space so it never lunges.
    """
    target = float(target)
    lo, hi = SLOW_PUSH_RANGE
    if not (lo <= target <= hi):
        raise ValueError("slow push target must be in [%.2f, %.2f], "
                         "got %.3f" % (lo, hi, target))
    if float(duration) <= 0:
        raise ValueError("duration must be positive")
    phase = max(0.0, min(1.0, float(t) / float(duration)))
    if direction == "in":
        return math.exp(phase * math.log(target))
    if direction == "out":
        return math.exp((1.0 - phase) * math.log(target))
    raise ValueError("direction must be 'in' or 'out'")


def ease_out_burst_scale(t, duration, peak=0.06):
    """Ease-out burst move: fast start, settle — scale 1 -> 1+peak.

    Cubic ease-out: most of the move happens in the first third, then
    it settles. At t = 0 the scale is 1.0, at t = duration it is
    exactly 1 + *peak*.
    """
    if float(duration) <= 0:
        raise ValueError("duration must be positive")
    phase = max(0.0, min(1.0, float(t) / float(duration)))
    u = 1.0 - (1.0 - phase) ** 3
    return 1.0 + float(peak) * u


def creeping_hold_ok(hold_frames):
    """True when a hold is shorter than 4 frames.

    A hold of 4 frames or more is a static hold: the frame has gone
    dead. Holds must creep (the slow push covers them).
    """
    return int(hold_frames) < MAX_STATIC_HOLD_FRAMES


def continuous_camera_ok(shots):
    """One continuous camera over one board: all shots share one rig.

    *shots* is a list of shot dicts (or Shot objects) whose ``camera``
    dicts carry a ``"rig"`` id. Returns ``{"ok": bool, "rigs": [...]}``;
    ok only when every shot names the same rig.
    """
    rigs = []
    for s in shots:
        cam = s.get("camera", {}) if isinstance(s, dict) else \
            getattr(s, "camera", {})
        rigs.append(cam.get("rig", "default"))
    return {"ok": len(set(rigs)) <= 1, "rigs": rigs}


def dof_blur(depth):
    """Depth-of-field blur radius (px) for a depth in [0, 1].

    Interpolates the DOF table: near (depth 0) blurs most, far
    (depth 1) least. Depth 0 -> 10 px, 0.5 -> 5 px, 1 -> 2 px
    (piecewise linear through the table's near/mid/far points).
    """
    d = max(0.0, min(1.0, float(depth)))
    near = DOF_TABLE["near"]["blur_px"]
    mid = DOF_TABLE["mid"]["blur_px"]
    far = DOF_TABLE["far"]["blur_px"]
    if d <= 0.5:
        return near + (mid - near) * (d / 0.5)
    return mid + (far - mid) * ((d - 0.5) / 0.5)


def log_space_zoom(t, duration, start=1.0, end=1.12):
    """Zoom in log space: scale = exp(lerp(log start, log end, phase)).

    Linear interpolation of the scale makes the camera translate and
    then lunge; interpolating the logarithm keeps the perceived speed
    constant. At t = 0 the scale is *start*, at t = duration it is
    *end*; the midpoint is sqrt(start * end).
    """
    if float(duration) <= 0:
        raise ValueError("duration must be positive")
    if float(start) <= 0 or float(end) <= 0:
        raise ValueError("zoom scales must be positive")
    phase = max(0.0, min(1.0, float(t) / float(duration)))
    return math.exp((1.0 - phase) * math.log(float(start))
                    + phase * math.log(float(end)))


def om_space_focus(scale):
    """OM.space camera model: focus is proportional to 1 / scale.

    As the camera pushes in, the focus plane tightens in inverse
    proportion — the subject stays sharp while the background melts.
    """
    s = float(scale)
    if s <= 0:
        raise ValueError("scale must be positive")
    return 1.0 / s


def om_space_camera(t, duration, end_scale=1.05, drift_px=6.0,
                    frame_size=(1080, 1920)):
    """OM.space camera model at time *t*: one slow log-space push plus
    a tiny constant drift, so the frame never goes dead.

    Returns ``{"scale", "focus", "dx", "dy"}`` — scale from
    ``log_space_zoom`` (1.00 -> *end_scale*), focus = 1 / scale, and a
    drift offset in pixels (sine drift, *drift_px* amplitude, one
    full sway per shot).
    """
    if float(duration) <= 0:
        raise ValueError("duration must be positive")
    phase = max(0.0, min(1.0, float(t) / float(duration)))
    scale = log_space_zoom(t, duration, 1.0, end_scale)
    angle = 2.0 * math.pi * phase
    return {
        "scale": scale,
        "focus": om_space_focus(scale),
        "dx": float(drift_px) * math.sin(angle),
        "dy": float(drift_px) * 0.5 * math.sin(angle + 1.1),
        "frame_size": tuple(frame_size),
    }

# Keyframe-track easing names understood by motion_tracks.sample.
_EASES = ("linear", "smooth", "hold")


def _to_pil(frame):
    arr = np.asarray(frame)
    if arr.ndim != 3 or arr.shape[2] not in (3, 4):
        raise ValueError("frame must be an HxWx3 or HxWx4 uint8 array")
    return Image.fromarray(arr.astype(np.uint8))


def _affine(frame, scale=1.0, dx=0.0, dy=0.0, cx=None, cy=None):
    """Scale about (cx, cy) and translate by (dx, dy), same-size output.

    Pillow's affine maps output pixels back to input pixels, so the
    inverse transform is built here.
    """
    img = _to_pil(frame)
    w, h = img.size
    cx = w / 2.0 if cx is None else float(cx)
    cy = h / 2.0 if cy is None else float(cy)
    s = float(scale)
    if s <= 0:
        raise ValueError("scale must be positive")
    inv = 1.0 / s
    # out = (in - c) * s + c + d  =>  in = (out - c - d) / s + c
    a = inv
    coeffs = (a, 0.0, cx - a * (cx + float(dx)),
              0.0, a, cy - a * (cy + float(dy)))
    mode = "RGBA" if img.mode == "RGBA" else "RGB"
    out = img.transform((w, h), Image.AFFINE, coeffs,
                        resample=Image.BICUBIC)
    return np.asarray(out.convert(mode))


def pan(frame, dx_frac=0.0, dy_frac=0.0):
    """Shift the view by fractions of the frame width / height."""
    img = _to_pil(frame)
    w, h = img.size
    return _affine(frame, dx=float(dx_frac) * w, dy=float(dy_frac) * h)


def tilt(frame, dy_frac=0.0):
    """Tilt the view vertically (a pan in y only)."""
    return pan(frame, 0.0, dy_frac)


def zoom(frame, scale=1.0, cx=None, cy=None):
    """Push in (scale > 1) or pull out (scale < 1) about (cx, cy)."""
    return _affine(frame, scale=float(scale), cx=cx, cy=cy)


def handheld_shake(t, amplitude_px=3.0, freq_x=1.7, freq_y=2.3):
    """Deterministic micro-shake offset (dx, dy) in pixels at time *t*.

    Summed sines with irrational-ish frequency ratios: smooth, never
    repeating exactly within a shot, and identical on every run.
    """
    t = float(t)
    a = float(amplitude_px)
    dx = a * (0.6 * math.sin(2 * math.pi * freq_x * t)
              + 0.4 * math.sin(2 * math.pi * freq_x * 2.7 * t + 1.3))
    dy = a * (0.6 * math.sin(2 * math.pi * freq_y * t + 0.7)
              + 0.4 * math.sin(2 * math.pi * freq_y * 3.1 * t + 2.1))
    return dx, dy


def dolly_parallax(layers, t, duration, pan_frac=0.16, zoom_frac=0.08):
    """Shift / scale layered planes for a dolly-style parallax move.

    *layers* is a list of dicts ``{"image": RGBA array, "depth": float,
    "x": px, "y": px}`` (depth 0 = nearest). Returns a list of the
    same dicts with per-layer ``dx`` / ``dy`` / ``scale`` applied for
    time *t* in [0, duration]. Near planes move and grow more than
    far ones: factor ``1 / (1 + depth)``.
    """
    if float(duration) <= 0:
        raise ValueError("duration must be positive")
    phase = max(0.0, min(1.0, float(t) / float(duration)))
    out = []
    for layer in layers:
        depth = float(layer.get("depth", 0.0))
        if not (0.0 <= depth <= 10.0):
            raise ValueError("depth must be in [0, 10]")
        factor = 1.0 / (1.0 + depth)
        img = np.asarray(layer["image"])
        h, w = img.shape[:2]
        dx = (phase - 0.5) * float(pan_frac) * w * factor
        scale = 1.0 + float(zoom_frac) * phase * factor
        out.append({
            "image": img,
            "depth": depth,
            "x": float(layer.get("x", 0.0)) + dx,
            "y": float(layer.get("y", 0.0)),
            "scale": scale,
        })
    return out


def camera_transform(frame, t, duration, move):
    """Apply one camera move dict to *frame* at time *t*.

    ``move`` is ``{"kind": ..., ...}``:

    - ``{"kind": "pan", "dx": 0.2, "dy": 0.0}`` — total shift over
      the shot, eased by ``track`` if given (a motion_tracks track
      on phase 0..1, default smooth from 0 to 1).
    - ``{"kind": "tilt", "dy": 0.15}`` — vertical pan.
    - ``{"kind": "push-in", "zoom": 0.12, "cx": 540, "cy": 960}`` —
      zoom from 1.0 to ``1 + zoom`` over the shot.
    - ``{"kind": "pull-out", "zoom": 0.12}`` — zoom from ``1 + zoom``
      back to 1.0.
    - ``{"kind": "shake", "amplitude": 3.0}`` — handheld micro-shake
      added on top of the identity view.
    - ``{"kind": "wander", "amplitude": 6.0, "hz": 0.5, "key": "shot-1"}``
      — slow keyed drift from the riso motion kit (``motion_tracks.wander``):
      same key + same t always gives the same offset, different keys
      drift differently, and the drift is periodic in 1/hz so it loops.
    - ``{"kind": "settle-push", "zoom": 0.12, "bounces": 2, "damp": 0.65}``
      — push-in that lands with a damped overshoot
      (``motion_tracks.settle``) instead of a smooth stop: the scale
      passes 1 + zoom briefly, then settles on it.
    - ``{"kind": "punch-in", "punchline": True}`` — 115% punch-in,
      punchline line only (``punchline`` false -> identity).
    - ``{"kind": "slow-push", "target": 1.05}`` — one extremely slow
      log-space push 1.00 -> 1.04–1.06 over the shot.
    - ``{"kind": "log-push-in", "zoom": 0.12}`` — push-in in log
      space (constant perceived speed, no lunge).
    - ``{"kind": "burst", "peak": 0.06}`` — ease-out burst move.
    - ``{"kind": "static"}`` — no move.

    An optional ``"track"`` key (list of keyframes) replaces the
    default smooth 0→1 progress with the track's sampled value.
    """
    if float(duration) <= 0:
        raise ValueError("duration must be positive")
    kind = str(move.get("kind", "static"))
    phase = max(0.0, min(1.0, float(t) / float(duration)))
    track = move.get("track")
    if track is not None:
        progress = _sample_track(track, phase, 0.0)
    else:
        progress = phase * phase * (3.0 - 2.0 * phase)  # smoothstep
    progress = max(0.0, min(1.0, float(progress)))

    if kind == "static":
        return np.asarray(frame)
    if kind == "pan":
        return pan(frame, float(move.get("dx", 0.0)) * progress,
                   float(move.get("dy", 0.0)) * progress)
    if kind == "tilt":
        return tilt(frame, float(move.get("dy", 0.15)) * progress)
    if kind == "push-in":
        scale = 1.0 + float(move.get("zoom", 0.1)) * progress
        return zoom(frame, scale, move.get("cx"), move.get("cy"))
    if kind == "pull-out":
        scale = 1.0 + float(move.get("zoom", 0.1)) * (1.0 - progress)
        return zoom(frame, scale, move.get("cx"), move.get("cy"))
    if kind == "shake":
        dx, dy = handheld_shake(t, float(move.get("amplitude", 3.0)))
        return pan(frame, dx / frame.shape[1], dy / frame.shape[0])
    if kind == "wander":
        key = str(move.get("key", "shot-1"))
        hz = float(move.get("hz", 0.5))
        amp = float(move.get("amplitude", 6.0))
        dx = amp * _wander(key + ":x", t, hz=hz)
        dy = 0.5 * amp * _wander(key + ":y", t, hz=hz)
        return pan(frame, dx / frame.shape[1], dy / frame.shape[0])
    if kind == "settle-push":
        scale = 1.0 + float(move.get("zoom", 0.12)) * _settle(
            phase, bounces=int(move.get("bounces", 2)),
            damp=float(move.get("damp", 0.65)))
        return zoom(frame, scale, move.get("cx"), move.get("cy"))
    if kind == "punch-in":
        scale = punch_in_scale(bool(move.get("punchline", False)))
        return zoom(frame, scale, move.get("cx"), move.get("cy"))
    if kind == "slow-push":
        scale = slow_push_scale(t, duration,
                                float(move.get("target", 1.05)),
                                move.get("direction", "in"))
        return zoom(frame, scale, move.get("cx"), move.get("cy"))
    if kind == "log-push-in":
        scale = log_space_zoom(t, duration, 1.0,
                               1.0 + float(move.get("zoom", 0.12)))
        return zoom(frame, scale, move.get("cx"), move.get("cy"))
    if kind == "burst":
        scale = ease_out_burst_scale(t, duration,
                                     float(move.get("peak", 0.06)))
        return zoom(frame, scale, move.get("cx"), move.get("cy"))
    raise ValueError(f"unknown camera move kind: {kind!r}")


def apply_move(frame, move, t=0.0, duration=1.0):
    """Alias for :func:`camera_transform` (short name for pipelines)."""
    return camera_transform(frame, t, duration, move)


# --- Previs control-bundle model (2026-12-06, from-scratch) ---
# Model studied: wassermanproductions/motion-previs-studio (Apache-2.0):
# subject-masked background camera solve + control-layer bundle. The
# AI-video generation route is excluded; only the planning model is kept.

CONTROL_LAYERS = ("pose", "depth", "edges", "mask", "animatic",
                  "contact_sheet")


def camera_solve_plan(frames, min_inlier_ratio=0.5):
    """Plan a subject-masked camera solve from per-frame flow stats.

    Each frame is a dict with ``background_points`` (flow samples outside
    the subject mask), ``inliers`` (RANSAC similarity-fit inliers) and
    optional ``pan``/``tilt``/``zoom``/``roll`` recovered values. Frames
    with no background points or an inlier ratio below the gate are
    reported unsolved -- never invented.
    """
    if not 0.0 < float(min_inlier_ratio) <= 1.0:
        raise ValueError("min_inlier_ratio must be in (0, 1]")
    solved, unsolved = [], []
    for i, fr in enumerate(frames):
        pts = int(fr.get("background_points", 0))
        inl = int(fr.get("inliers", 0))
        if pts < 0 or inl < 0 or inl > pts:
            raise ValueError(f"frame {i}: inliers must be within points")
        ratio = (inl / pts) if pts else 0.0
        if pts and ratio >= float(min_inlier_ratio):
            solved.append({"frame": i, "inlier_ratio": round(ratio, 4),
                           "pan": float(fr.get("pan", 0.0)),
                           "tilt": float(fr.get("tilt", 0.0)),
                           "zoom": float(fr.get("zoom", 1.0)),
                           "roll": float(fr.get("roll", 0.0))})
        else:
            unsolved.append({"frame": i, "inlier_ratio": round(ratio, 4),
                             "reason": "no background points" if not pts
                             else "inlier ratio below gate"})
    return {"solved": solved, "unsolved": unsolved,
            "coverage": round(len(solved) / len(frames), 4) if frames else 0.0}


def control_bundle_plan(available, required=CONTROL_LAYERS):
    """Check a previs control bundle: required layers present or named."""
    have = [str(a) for a in available]
    if len(set(have)) != len(have):
        raise ValueError("duplicate layers in bundle")
    unknown = [a for a in have if a not in required]
    missing = [r for r in required if r not in have]
    return {"ready": not missing, "present": [r for r in required
            if r in have], "missing": missing, "unknown": unknown}


# --- Camera-move + transition taxonomy (2026-12-09, from-scratch) ---
# Model studied: 0xS4N4TG/papercut-explainer (MIT): 17 camera moves +
# 10 scene transitions for cut-paper explainer reels. Names, families,
# when-to-use rules and parameter ranges are modelled; no code is
# copied. Each move records its honest Pen render status: "rendered"
# (a Pen function draws it today), "partial" (part of it renders),
# "recipe" (a written recipe only — the Pen cannot draw it yet). A
# plan using a recipe-only move ships with a warning, never silently.
#
# Param specs: a (low, high) pair is a numeric range (int bounds mean
# an int param); ("choice", (...)) is one of the listed choices;
# ("layer",) names a depth layer and must be a non-empty string.

CAMERA_MOVES_17 = {
    "orbit-depth": {
        "family": "orbit", "status": "rendered",
        "pen_render": "motion_v27.camera_at('orbit_2_5d')",
        "when": "circle the subject while depth layers separate",
        "params": {"degrees": (0.0, 180.0), "radius": (0.0, 0.5)}},
    "snap-zoom": {
        "family": "zoom", "status": "rendered",
        "pen_render": "film_camera.zoom",
        "when": "punch to a detail in one fast snap",
        "params": {"factor": (1.0, 2.0), "snap_s": (0.05, 0.5)}},
    "crane": {
        "family": "vertical", "status": "rendered",
        "pen_render": "film_camera.pan (dy)",
        "when": "rise or fall over the scene like a crane",
        "params": {"travel_frac": (0.0, 1.0),
                   "direction": ("choice", ("up", "down"))}},
    "crab-track": {
        "family": "lateral", "status": "rendered",
        "pen_render": "motion_v27.camera_at('dolly_left'/'dolly_right')",
        "when": "slide sideways with the subject, parallax intact",
        "params": {"distance": (0.0, 1.0),
                   "direction": ("choice", ("left", "right"))}},
    "dolly-zoom": {
        "family": "zoom", "status": "partial",
        "pen_render": "film_camera.zoom (counter-parallax not wired)",
        "when": "the background breathes while the subject stays put",
        "params": {"zoom": (1.0, 2.0), "counter": (0.0, 1.0)}},
    "rack-focus": {
        "family": "focus", "status": "rendered",
        "pen_render": "motion_v27.camera_at('focus_pull')",
        "when": "hand the eye from one layer to another",
        "params": {"from_layer": ("layer",), "to_layer": ("layer",),
                   "max_blur": (0.0, 200.0)}},
    "foreground-pass": {
        "family": "depth", "status": "rendered",
        "pen_render": "film_camera.dolly_parallax",
        "when": "let a near object sweep past the lens",
        "params": {"pass_frac": (0.0, 1.0)}},
    "pull-back": {
        "family": "zoom", "status": "rendered",
        "pen_render": "film_camera.pull-out (camera_transform)",
        "when": "reveal the whole scene from a detail",
        "params": {"zoom": (0.0, 0.5)}},
    "freeze-frame": {
        "family": "time", "status": "rendered",
        "pen_render": "frame repeat (pipeline hold)",
        "when": "stop time on one frame to let a line land",
        "params": {}},
    "pov-mask": {
        "family": "mask", "status": "recipe",
        "pen_render": None,
        "when": "see through the character's eyes, masked",
        "params": {"mask": ("choice", ("circle", "keyhole",
                                       "binoculars")),
                   "feather": (0.0, 1.0)}},
    "time-ramp": {
        "family": "time", "status": "recipe",
        "pen_render": None,
        "when": "slow down or speed up inside one shot",
        "params": {"speed": (0.1, 4.0)}},
    "dutch-tilt": {
        "family": "angle", "status": "recipe",
        "pen_render": None,
        "when": "tilt the horizon to make a moment uneasy",
        "params": {"angle_deg": (-30.0, 30.0)}},
    "tilt-shift": {
        "family": "focus", "status": "partial",
        "pen_render": "film_camera.dof_blur (no band gradient)",
        "when": "make a scene look miniature with a blur band",
        "params": {"blur_px": (0.0, 40.0), "band_frac": (0.1, 0.9)}},
    "focus-pulse": {
        "family": "focus", "status": "rendered",
        "pen_render": "motion_v27.camera_at('focus_pull')",
        "when": "breathe the focus in and out on a beat",
        "params": {"pulses": (1, 5), "max_blur": (0.0, 200.0)}},
    "focus-hunt": {
        "family": "focus", "status": "rendered",
        "pen_render": "motion_v27.camera_at('focus_pull')",
        "when": "the lens searches, then finds the subject",
        "params": {"hunts": (1, 5), "max_blur": (0.0, 200.0)}},
    "handheld": {
        "family": "shake", "status": "rendered",
        "pen_render": "film_camera.handheld_shake",
        "when": "a human, breathing camera on a real moment",
        "params": {"amplitude_px": (0.0, 50.0),
                   "frequency_hz": (0.1, 30.0)}},
    "camera-push": {
        "family": "zoom", "status": "rendered",
        "pen_render": "film_camera.push-in (camera_transform)",
        "when": "lean slowly into the subject",
        "params": {"zoom": (0.0, 0.5)}},
}

SCENE_TRANSITIONS_10 = {
    "whip": {"status": "recipe", "pen_render": None,
             "when": "a fast pan blur wipes to the next scene"},
    "zoom-through": {"status": "recipe", "pen_render": None,
                     "when": "dive through the frame into the next scene"},
    "page-turn": {"status": "recipe", "pen_render": None,
                  "when": "the scene turns like a book page"},
    "tear-away": {"status": "recipe", "pen_render": None,
                  "when": "the paper tears away to reveal the next scene"},
    "tape-pull": {"status": "recipe", "pen_render": None,
                  "when": "a tape strip pulls the scene off"},
    "stamp-cut": {"status": "recipe", "pen_render": None,
                  "when": "the next scene stamps in over the old one"},
    "infinite-zoom": {"status": "recipe", "pen_render": None,
                      "when": "zoom forever into the next scene"},
    "pop-up-book": {"status": "recipe", "pen_render": None,
                    "when": "the next scene pops up like a paper book"},
    "keyhole": {"status": "recipe", "pen_render": None,
                "when": "peek through a keyhole into the next scene"},
    "burn-away": {"status": "recipe", "pen_render": None,
                  "when": "the scene burns away to the next one"},
}

CAMERA_TRANSITION_MIN_S = 0.1
CAMERA_TRANSITION_MAX_S = 2.0

# Moves that fight when they overlap: two scale moves, two focus
# moves, or any move overlapping a freeze-frame (time is stopped).
_SCALE_MOVES = frozenset({"snap-zoom", "camera-push", "pull-back",
                          "dolly-zoom"})
_FOCUS_MOVES = frozenset({"rack-focus", "focus-pulse", "focus-hunt"})


def camera_moves_coverage():
    """Catalogue totals: 17 moves by Pen render status + 10 transitions."""
    counts = {"rendered": 0, "partial": 0, "recipe": 0}
    for entry in CAMERA_MOVES_17.values():
        counts[entry["status"]] += 1
    return {"total": len(CAMERA_MOVES_17),
            "rendered": counts["rendered"],
            "partial": counts["partial"],
            "recipe": counts["recipe"],
            "transitions": len(SCENE_TRANSITIONS_10)}


def _camera_move_param_default(spec):
    if isinstance(spec, tuple) and spec and spec[0] == "choice":
        return spec[1][0]
    if isinstance(spec, tuple) and spec and spec[0] == "layer":
        return None
    low, high = spec
    if isinstance(low, int) and isinstance(high, int):
        return (low + high) // 2
    return round((low + high) / 2.0, 3)


def _camera_moves_normalise(shots):
    rows = []
    for raw in shots or []:
        raw = raw or {}
        moves = []
        for m in raw.get("moves", ()) or ():
            m = m or {}
            kind = str(m.get("kind", ""))
            entry = CAMERA_MOVES_17.get(kind)
            params = {}
            if entry is not None:
                given = m.get("params") or {}
                for name, spec in entry["params"].items():
                    params[name] = given.get(
                        name, _camera_move_param_default(spec))
            else:
                params = dict(m.get("params") or {})
            moves.append({"kind": kind,
                          "start_s": float(m.get("start_s", 0.0)),
                          "end_s": float(m.get(
                              "end_s", raw.get("duration_s", 0.0))),
                          "params": params})
        trans = raw.get("transition_out")
        if trans is not None:
            trans = {"kind": str(trans.get("kind", "")),
                     "duration_s": float(trans.get("duration_s", 0.0))}
        rows.append({"id": str(raw.get("id", "")),
                     "duration_s": float(raw.get("duration_s", 0.0)),
                     "moves": moves, "transition_out": trans})
    return rows


def _camera_moves_findings(rows):
    findings = []

    def add(code, severity, message, hint):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint})

    seen_ids = set()
    for idx, shot in enumerate(rows):
        if not shot["id"]:
            add("camera-shot-no-id", "error",
                "shot %d has no id" % (idx + 1),
                "give every shot an id so moves and transitions name it")
        elif shot["id"] in seen_ids:
            add("camera-move-duplicate-shot", "error",
                "shot id %r is used twice" % shot["id"],
                "shot ids must be unique in a camera-moves plan")
        else:
            seen_ids.add(shot["id"])
        duration = shot["duration_s"]
        duration_ok = duration > 0
        if not duration_ok:
            add("camera-shot-no-duration", "error",
                "shot %r has duration %.2f s"
                % (shot["id"] or idx + 1, duration),
                "a shot needs a positive duration before moves range it")
        if not shot["moves"]:
            add("camera-move-static-shot", "warning",
                "shot %r has no camera move" % shot["id"],
                "a locked-off shot is a choice; the Pen's cinema rule "
                "wants the camera to move, slowly")
        for move in shot["moves"]:
            kind = move["kind"]
            entry = CAMERA_MOVES_17.get(kind)
            if entry is None:
                add("camera-move-unknown-kind", "error",
                    "shot %r uses unknown move %r"
                    % (shot["id"], kind),
                    "pick one of the 17 catalogue moves")
                continue
            if duration_ok and (move["start_s"] < 0
                                or move["end_s"] > duration):
                add("camera-move-out-of-shot", "error",
                    "shot %r %s runs %.2f-%.2f s in a %.2f s shot"
                    % (shot["id"], kind, move["start_s"],
                       move["end_s"], duration),
                    "keep every move inside its shot")
            if move["start_s"] >= move["end_s"]:
                add("camera-move-empty-span", "error",
                    "shot %r %s spans %.2f-%.2f s"
                    % (shot["id"], kind, move["start_s"],
                       move["end_s"]),
                    "a move needs start_s before end_s")
            for name, spec in entry["params"].items():
                value = move["params"].get(name)
                if isinstance(spec, tuple) and spec and spec[0] == "layer":
                    if not isinstance(value, str) or not value.strip():
                        add("camera-move-missing-param", "error",
                            "shot %r %s names no %s layer"
                            % (shot["id"], kind, name),
                            "name the layer the focus travels from/to")
                    continue
                if isinstance(spec, tuple) and spec and spec[0] == "choice":
                    if value not in spec[1]:
                        add("camera-move-param-out-of-range", "error",
                            "shot %r %s %s is %r, not one of %s"
                            % (shot["id"], kind, name, value,
                               ", ".join(spec[1])),
                            "pick one of the listed choices")
                    continue
                low, high = spec
                if isinstance(low, int) and isinstance(high, int):
                    ok = isinstance(value, int) and low <= value <= high
                else:
                    ok = (isinstance(value, (int, float))
                          and low <= float(value) <= high)
                if not ok:
                    add("camera-move-param-out-of-range", "error",
                        "shot %r %s %s is %s, outside %.3g-%.3g"
                        % (shot["id"], kind, name, value, low, high),
                        "keep every move parameter inside its range")
            if entry["status"] == "recipe":
                add("camera-move-recipe-only", "warning",
                    "shot %r %s has no Pen renderer yet"
                    % (shot["id"], kind),
                    "recipe only: %s" % entry["when"])
            elif entry["status"] == "partial":
                add("camera-move-partial-render", "warning",
                    "shot %r %s renders only in part"
                    % (shot["id"], kind),
                    "renders via %s" % entry["pen_render"])
        moves = shot["moves"]
        for i in range(len(moves)):
            for j in range(i + 1, len(moves)):
                a, b = moves[i], moves[j]
                if a["kind"] not in CAMERA_MOVES_17 \
                        or b["kind"] not in CAMERA_MOVES_17:
                    continue
                if not (a["start_s"] < b["end_s"]
                        and b["start_s"] < a["end_s"]):
                    continue
                if a["kind"] in _SCALE_MOVES and b["kind"] in _SCALE_MOVES:
                    reason = "two scale moves"
                elif a["kind"] in _FOCUS_MOVES \
                        and b["kind"] in _FOCUS_MOVES:
                    reason = "two focus moves"
                elif "freeze-frame" in (a["kind"], b["kind"]):
                    reason = "a freeze-frame with a moving move"
                else:
                    continue
                add("camera-move-conflict", "error",
                    "shot %r: %s overlaps %s (%s)"
                    % (shot["id"], a["kind"], b["kind"], reason),
                    "one move per channel at a time; sequence them")
        trans = shot["transition_out"]
        if trans is not None:
            tentry = SCENE_TRANSITIONS_10.get(trans["kind"])
            if tentry is None:
                add("camera-transition-unknown-kind", "error",
                    "shot %r transitions out with unknown %r"
                    % (shot["id"], trans["kind"]),
                    "pick one of the 10 catalogue transitions")
            if not (CAMERA_TRANSITION_MIN_S
                    <= trans["duration_s"] <= CAMERA_TRANSITION_MAX_S):
                add("camera-transition-duration", "error",
                    "shot %r transition lasts %.2f s, outside %.1f-%.1f s"
                    % (shot["id"], trans["duration_s"],
                       CAMERA_TRANSITION_MIN_S, CAMERA_TRANSITION_MAX_S),
                    "keep transitions between 0.1 s and 2.0 s")
            if idx == len(rows) - 1:
                add("camera-transition-no-next", "error",
                    "shot %r is the last shot but has a transition out"
                    % shot["id"],
                    "a transition needs a next shot to arrive in")
            elif tentry is not None and tentry["status"] == "recipe":
                add("camera-transition-recipe-only", "warning",
                    "shot %r transition %r has no Pen renderer yet"
                    % (shot["id"], trans["kind"]),
                    "recipe only: %s" % tentry["when"])
    return findings


def camera_moves_plan(shots):
    """Plan a film's camera moves on the 17-move + 10-transition
    catalogue.

    ``shots`` is a list of ``{id, duration_s, moves, transition_out}``;
    each move is ``{kind, start_s, end_s, params}`` and
    ``transition_out`` is ``{kind, duration_s}``. The plan derives
    the findings: every move is one of the 17 catalogue kinds with
    its parameters in range, moves stay inside their shot, two scale
    moves / two focus moves / a freeze-frame never overlap, every
    transition is one of the 10 kinds lasting 0.1-2.0 s and leads
    into a next shot. Errors block shipping; recipe-only and
    partial moves warn but ship.
    """
    rows = _camera_moves_normalise(shots)
    findings = _camera_moves_findings(rows)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    return {"kind": "camera_moves", "shots": rows,
            "findings": findings, "errors": errors,
            "warnings": warnings, "ok": errors == 0}


def camera_moves_check(plan):
    """Validate a :func:`camera_moves_plan` dict; findings are
    re-derived from the stored shots, never trusted from the plan's
    own findings list."""
    if not isinstance(plan, dict) or plan.get("kind") != "camera_moves":
        raise ValueError("not a camera_moves_plan dict")
    rows = _camera_moves_normalise(plan.get("shots", ()))
    findings = _camera_moves_findings(rows)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    moves_used = sorted({m["kind"] for s in rows for m in s["moves"]})
    transitions_used = sorted({s["transition_out"]["kind"]
                               for s in rows
                               if s["transition_out"] is not None})
    return {"ok": errors == 0, "errors": errors, "warnings": warnings,
            "findings": findings, "shots": rows,
            "coverage": camera_moves_coverage(),
            "moves_used": moves_used,
            "transitions_used": transitions_used}


def camera_moves_report(plan):
    """Check result + per-code counts for one camera-moves plan."""
    result = camera_moves_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = camera_moves_text(plan)
    return result


def camera_moves_text(plan):
    """One-line summary + one line per finding."""
    result = camera_moves_check(plan)
    coverage = result["coverage"]
    n_moves = sum(len(s["moves"]) for s in result["shots"])
    lines = ["camera moves: %d shot(s), %d move(s), %d transition(s) "
             "-- %s (%d error(s), %d warning(s)); catalogue %d "
             "rendered / %d partial / %d recipe of %d"
             % (len(result["shots"]), n_moves,
                len(result["transitions_used"]),
                "SHIPS" if result["ok"] else "BLOCKED",
                result["errors"], result["warnings"],
                coverage["rendered"], coverage["partial"],
                coverage["recipe"], coverage["total"])]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)
