"""Living Pen — film_storyboard: the storyboard core (Shot / Storyboard).

Extracted from film_pipeline.py 2026-12-09 (dev-10min audit run 6):
the shot list is the film's first stage, and it is self-contained —
it depends only on the standard library. film_pipeline re-exports
everything here, so ``from film_pipeline import Shot`` keeps working.
"""

from __future__ import annotations

from dataclasses import dataclass, field

__all__ = [
    "Shot",
    "Storyboard",
    "TRANSITIONS",
    "animatic_plan",
    "make_shot",
    "make_storyboard",
    "total_duration",
    "validate_storyboard",
]


# Valid transitions between shots (see film_composite for the pixels).
TRANSITIONS = ("cut", "crossfade", "wipe-left", "wipe-right",
               "wipe-up", "wipe-down", "fade-black")


@dataclass
class Shot:
    """One shot: a single continuous camera setup.

    ``duration`` is in seconds; ``transition`` is how this shot *leaves*
    (the transition into the *next* shot). ``camera`` is a free-form
    dict understood by ``film_camera`` (e.g. ``{"kind": "push-in",
    "zoom": 0.12}``). ``notes`` is human-readable intent.
    """
    shot_id: str
    description: str
    duration: float
    transition: str = "cut"
    camera: dict = field(default_factory=dict)
    notes: str = ""
    # Frame 0 is the poster: when True this shot's first frame is the
    # film's cover frame (the loop-cover / frame-0-is-poster rule).
    poster: bool = False


@dataclass
class Storyboard:
    """A film's shot list plus its delivery format."""
    title: str
    fps: int = 24
    width: int = 1080
    height: int = 1920
    shots: list = field(default_factory=list)


def make_shot(shot_id, description, duration, transition="cut",
              camera=None, notes="", poster=False):
    """Build one validated Shot."""
    if not isinstance(shot_id, str) or not shot_id:
        raise ValueError("shot_id must be a non-empty string")
    if float(duration) <= 0:
        raise ValueError("shot duration must be positive")
    if transition not in TRANSITIONS:
        raise ValueError(f"unknown transition: {transition!r}")
    return Shot(shot_id=shot_id, description=str(description),
                duration=float(duration), transition=transition,
                camera=dict(camera or {}), notes=str(notes),
                poster=bool(poster))


def make_storyboard(title, shots, fps=24, width=1080, height=1920):
    """Build a Storyboard from a list of Shots (or shot dicts)."""
    built = []
    for s in shots:
        if isinstance(s, Shot):
            built.append(s)
        elif isinstance(s, dict):
            built.append(make_shot(**s))
        else:
            raise ValueError("shots must be Shot objects or dicts")
    if not built:
        raise ValueError("a storyboard needs at least one shot")
    if int(fps) <= 0 or int(width) <= 0 or int(height) <= 0:
        raise ValueError("fps, width and height must be positive")
    return Storyboard(title=str(title), fps=int(fps),
                      width=int(width), height=int(height), shots=built)


def validate_storyboard(board):
    """Check a storyboard: unique ids, positive durations, known transitions.

    Returns a dict ``{"valid": bool, "errors": [...]}``.
    """
    errors = []
    seen = set()
    for s in board.shots:
        if s.shot_id in seen:
            errors.append(f"duplicate shot id: {s.shot_id}")
        seen.add(s.shot_id)
        if s.duration <= 0:
            errors.append(f"shot {s.shot_id}: non-positive duration")
        if s.transition not in TRANSITIONS:
            errors.append(f"shot {s.shot_id}: bad transition "
                          f"{s.transition!r}")
    if board.fps <= 0:
        errors.append("fps must be positive")
    return {"valid": not errors, "errors": errors}


def total_duration(board):
    """Total film length in seconds (sum of shot durations)."""
    return float(sum(s.duration for s in board.shots))


def animatic_plan(board):
    """Time the storyboard out: frame counts and edit points per shot.

    Returns a list of dicts, one per shot, with ``start_s``, ``end_s``,
    ``start_frame``, ``end_frame`` (exclusive) and the shot's
    transition out. Frame counts are exact: the sum of all shot frame
    counts equals ``round(total_duration * fps)``.
    """
    total_frames = int(round(total_duration(board) * board.fps))
    plan = []
    frame = 0
    for s in board.shots:
        n = int(round(s.duration * board.fps))
        plan.append({
            "shot_id": s.shot_id,
            "description": s.description,
            "start_s": frame / board.fps,
            "end_s": (frame + n) / board.fps,
            "start_frame": frame,
            "end_frame": frame + n,
            "frames": n,
            "transition_out": s.transition,
            "camera": dict(s.camera),
        })
        frame += n
    # Fix any rounding drift on the last shot so the total is exact.
    drift = total_frames - frame
    if drift and plan:
        plan[-1]["frames"] += drift
        plan[-1]["end_frame"] += drift
        plan[-1]["end_s"] = plan[-1]["end_frame"] / board.fps
    return plan
