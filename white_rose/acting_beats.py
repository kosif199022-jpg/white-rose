"""Acting channels re-implemented from Living Pen's disney_acting exercises: a gaze shift hidden
under a blink, a held attitude, and beat frames computed with exact rationals (no drift).
Original code; numeric limits are engineering choices, not artistic certification.
"""
from fractions import Fraction
import math

from .drawing_dynamics import integer, number


def _ease(t):
    t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)


def beat_frames(bpm, fps, count, offset=0):
    """Frame index of each beat from exact arithmetic: frame_k = round(offset + k*60*fps/bpm)."""
    step = Fraction(60) * Fraction(fps) / Fraction(bpm)
    return [int(math.floor(Fraction(offset) + step * k + Fraction(1, 2))) for k in range(count)], step


def acting(payload):
    """Per-frame eye, lid and head channels for one look: anticipation blink, gaze move under the
    closed lid, a held attitude, and beat-locked accents."""
    fps = integer(payload.get("fps", 30), "fps", 12, 120)
    frames = integer(payload.get("frames", 60), "frames", 12, 1800)
    start = integer(payload.get("look_at", 12), "look_at", 1, frames - 8)
    direction = number(payload.get("direction", 1.0), "direction", -1, 1)
    bpm = number(payload.get("bpm", 96), "bpm", 30, 240)
    blink = max(3, round(fps * .12))                     # ~120 ms closed-lid window
    move = blink                                         # the eyes jump only while the lid is down
    beats, step = beat_frames(Fraction(str(bpm)), fps, 1 + int(frames / (60 * fps / bpm)))
    chan = []
    for f in range(frames):
        t_close = (f - (start - blink)) / blink           # lid closes just before the eyes move
        lid = 0.0
        if start - blink <= f < start:
            lid = _ease(t_close)
        elif start <= f < start + blink:
            lid = 1 - _ease((f - start) / blink)
        gaze = direction * _ease((f - start + blink / 2) / move)
        head = direction * .35 * _ease((f - start) / (blink * 3))   # head follows the eyes
        accent = 1.0 if f in beats else 0.0
        chan.append({"frame": f, "lid": round(lid, 6), "gaze": round(gaze, 6), "head": round(head, 6), "accent": accent})
    # the eyes must travel mostly while the lid is closed (the blink hides the jump)
    moving = [abs(b["gaze"] - a["gaze"]) for a, b in zip(chan, chan[1:])]
    hidden = sum(m for m, c in zip(moving, chan[1:]) if c["lid"] > .5)
    total = sum(moving) or 1.0
    hold = chan[-1]["gaze"] == chan[-2]["gaze"] and abs(chan[-1]["gaze"] - direction) < 1e-6
    drift = abs(beats[-1] - float(step * (len(beats) - 1)))
    return {"fps": fps, "frames": chan, "beat_frames": beats, "beat_step_frames": str(step),
            "gaze_hidden_by_blink": hidden / total, "head_lags_eyes": chan[start + blink]["head"] * direction < chan[start + blink]["gaze"] * direction,
            "ends_in_hold": hold, "beat_drift_frames": drift,
            "principles": ["anticipation", "secondary action", "timing", "staging (one clear look)"]}


HANDLERS = {"motion.acting_beats": acting}
INFO = {"motion.acting_beats": ("تمثيل نظرة واحدة: رمشة تخفي انتقال العين ثم الرأس يتبع ثم ثبات، ونبضات إيقاع بأعداد كسرية دقيقة بلا انجراف",
                                "fps?, frames?, look_at?, direction?, bpm?")}
