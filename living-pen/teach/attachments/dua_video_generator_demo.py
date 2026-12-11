#!/usr/bin/env python3
"""Config-driven dua-video plan builder (Living Pen lesson demo).

Original code written for the dua_video_generator lesson. It does NOT copy
render.py: instead of screenshotting a browser page frame by frame, it
validates a JSON dua config, derives per-word timings inside each segment,
and emits a JOB-like plan (shots + header + audio + typography) that a real
renderer -- the Pen's own gated dua pipeline -- can consume.

Usage: python3 dua_video_generator_demo.py
"""
import json
import re
import sys
from datetime import date

FPS_DEFAULT = 30
FRAME = 1.0 / FPS_DEFAULT
FADE_IN = 0.35   # seconds for a caption to fade in
FADE_OUT = 0.25  # seconds for a caption to fade out
CROSSFADE = 0.45  # seconds of scene crossfade between segments


def _words(text):
    """Split Arabic caption text into words, keeping line breaks as pauses."""
    return [w for w in re.split(r"[\s\n]+", text.strip()) if w]


def validate_config(cfg):
    """Check a dua config dict. Returns a list of error strings (empty = OK)."""
    errors = []
    if not isinstance(cfg, dict):
        return ["config must be a JSON object"]
    try:
        date.fromisoformat(str(cfg.get("date", "")))
    except ValueError:
        errors.append("date must be an ISO date like 2026-12-03")
    segs = cfg.get("segments")
    if not isinstance(segs, list) or not segs:
        errors.append("segments must be a non-empty list")
        return errors
    prev_end = 0.0
    for i, s in enumerate(segs):
        if not isinstance(s, dict):
            errors.append(f"segment {i}: not an object")
            continue
        start, end = s.get("start"), s.get("end")
        if not isinstance(start, (int, float)) or not isinstance(end, (int, float)):
            errors.append(f"segment {i}: start/end must be numbers")
            continue
        if start < 0 or end <= start:
            errors.append(f"segment {i}: need 0 <= start < end")
        if i == 0 and start != 0:
            errors.append("segment 0 must start at 0")
        if i > 0 and abs(start - prev_end) > 1e-9:
            errors.append(
                f"segment {i}: starts at {start} but previous ends at {prev_end} (gap/overlap)"
            )
        if not str(s.get("text", "")).strip():
            errors.append(f"segment {i}: text is empty")
        prev_end = end
    fps = cfg.get("fps", FPS_DEFAULT)
    if not isinstance(fps, (int, float)) or fps <= 0:
        errors.append("fps must be a positive number")
    return errors


def word_timings(segment):
    """Split a segment's span across its words, proportional to word length.

    Longer words get more time; every word gets at least one frame.
    Returns a list of dicts: {word, start, end}.
    """
    words = _words(segment["text"])
    span = segment["end"] - segment["start"]
    weights = [max(len(w), 1) for w in words]
    total = sum(weights)
    out, cursor = [], float(segment["start"])
    for w, wt in zip(words, weights):
        share = span * wt / total
        share = max(share, FRAME)
        out.append({"word": w, "start": round(cursor, 3), "end": round(cursor + share, 3)})
        cursor += share
    # Absorb rounding drift into the last word so words end exactly at segment end.
    if out:
        out[-1]["end"] = segment["end"]
    return out


def build_plan(cfg):
    """Build the JOB-like plan from a validated config."""
    errors = validate_config(cfg)
    if errors:
        raise ValueError("invalid config: " + "; ".join(errors))
    fps = cfg.get("fps", FPS_DEFAULT)
    duration = cfg["segments"][-1]["end"]
    total_frames = round(duration * fps)
    header = {
        "date": cfg["date"],
        "watermark": cfg.get("watermark", ""),
        "audio": cfg.get("audio"),
        "fps": fps,
        "duration": duration,
        "total_frames": total_frames,
        "format": "720x1280",
    }
    shots = []
    for i, seg in enumerate(cfg["segments"]):
        shots.append(
            {
                "shot": i + 1,
                "start": seg["start"],
                "end": seg["end"],
                "duration": round(seg["end"] - seg["start"], 3),
                "caption": seg["text"],
                "fade_in": FADE_IN,
                "fade_out": FADE_OUT,
                "crossfade_from_previous": CROSSFADE if i > 0 else 0.0,
                "words": word_timings(seg),
            }
        )
    return {"header": header, "shots": shots}


DEMO_CONFIG = {
    "date": "2026-12-03",
    "watermark": "elkosif",
    "audio": "ref_audio.m4a",
    "fps": 30,
    "segments": [
        {"start": 0, "end": 3.3, "text": "اللهم في صباح يوم الأربعاء"},
        {"start": 3.3, "end": 7.2, "text": "افتح لنا أبواب رحمتك\nوأبواب رزقك"},
        {"start": 7.2, "end": 9.2, "text": "واشرح صدورنا بنورك"},
        {"start": 9.2, "end": 13.3, "text": "ويسّر لنا أمورنا كلها"},
        {"start": 13.3, "end": 15.9, "text": "واكتب لنا الخير حيث كان"},
        {"start": 15.9, "end": 18.2, "text": "وارضَ عنا رضاً لا سخط بعده"},
        {"start": 18.2, "end": 20.73, "text": "يا أرحم الراحمين"},
    ],
}


def main():
    plan = build_plan(DEMO_CONFIG)
    h = plan["header"]
    print(f"dua plan: {h['date']}  {h['format']}  {h['fps']} fps")
    print(f"duration: {h['duration']}s  frames: {h['total_frames']}  watermark: {h['watermark']}")
    print(f"audio: {h['audio']} (reference audio, stream-copied, never regenerated)")
    for shot in plan["shots"]:
        first = shot["words"][0]
        last = shot["words"][-1]
        print(
            f"shot {shot['shot']}: {shot['start']}-{shot['end']}s "
            f"({shot['duration']}s, {len(shot['words'])} words, "
            f"first word '{first['word']}' {first['start']}-{first['end']}s, "
            f"last word '{last['word']}' {last['start']}-{last['end']}s)"
        )
    # Show the full plan for shot 1 as JSON so the shape is visible.
    print("shot 1 plan (JSON):")
    print(json.dumps(plan["shots"][0], ensure_ascii=False, indent=2))
    # Negative test: a broken config must be rejected, not silently rendered.
    bad = dict(DEMO_CONFIG)
    bad["segments"] = [{"start": 1.0, "end": 0.5, "text": "  "}]
    print("broken config errors:", validate_config(bad))
    return 0


if __name__ == "__main__":
    sys.exit(main())
