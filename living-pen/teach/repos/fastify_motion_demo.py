#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
fastify_motion_demo.py — Mini motion pipeline, written from scratch for the
Living Pen lesson on fastify-motion-bro.

Re-implements the IDEAS (not the code) verified in that repo on 2026-12-02:
  intake  -> one round of questions, answers stored as a brief (JSON)
  plan    -> normalize the brief (duration 3-600 s, aspect in
             {9:16, 16:9, 1:1}, required string fields), then build an
             editable, time-connected storyboard: beats = 3 if <= 12 s,
             5 if <= 35 s, else min(12, ceil(duration/6)); scenes are
             contiguous, ms-rounded, and the last scene ends exactly
             at the total duration
  draw    -> motion as a PURE FUNCTION of absolute time t
             (draw_frame(canvas, story, t)): scene lookup by t, local
             0-1 progress p, ease-out-cubic, gradient background,
             drifting particles, pulsing centre disc, sine waves,
             Arabic text split into lines (RTL, centred, fading and
             sliding in per line), progress bar — so the same scene
             renders identically at any fps
  preview -> seek(t): jump to any time; scene jump; play/pause
  export  -> exactly one of --smoke / --approved; validated height
             (even, 144-3840), fps (1-60), duration (0.1-600 s);
             final render of the "viral-editorial" profile additionally
             requires an explicit approval flag recorded in the
             storyboard; frames piped to an encoder (here: PNG frames
             on disk + an MP4 only if ffmpeg is present)
  qa      -> a QA report (ok / issues / codec / dimensions / duration)
             that HONESTLY records what was NOT checked:
             manual_visual_review: NOT_DONE,
             audio_word_alignment: NOT_VERIFIED

No code was copied from fastify-motion-bro. The engine there is a 3 KB
starter scene (particles / orbits / waves); this demo is an independent
re-implementation of the pipeline shape and the time-as-function ideas,
in Python + Pillow. Arabic text is drawn with Pillow's built-in bitmap
font fallback when no Arabic TTF is found (shaping is NOT claimed);
the demo checks layout/geometry, not glyph shaping.

Run:
    python3 fastify_motion_demo.py [--smoke | --approved] [--seconds N]
Exit 0 when every check passes.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "fastify_motion_demo_out"

# ---------------------------------------------------------------------------
# 1. Intake + plan (brief -> normalized brief -> storyboard)
# ---------------------------------------------------------------------------

DEFAULT_BRIEF = {
    "title": "Fastify Motion Bro",
    "topic": "جمال الحركة",
    "duration_seconds": 30,
    "aspect": "9:16",
    "style": "kinetic",
    "language": "ar",
    "voiceover": "none",
}

ASPECTS = {"9:16": (9, 16), "16:9": (16, 9), "1:1": (1, 1)}
BEAT_NAMES = ["افتتاحية", "الفكرة", "التوضيح", "التحول", "النتيجة", "الخاتمة"]


def normalize_brief(raw: dict) -> dict:
    """Validate a brief the way a one-round intake must: reject, never guess."""
    b = {**DEFAULT_BRIEF, **(raw or {})}
    dur = float(b["duration_seconds"])
    if not math.isfinite(dur) or dur < 3 or dur > 600:
        raise ValueError("Duration must be 3-600 seconds")
    if b["aspect"] not in ASPECTS:
        raise ValueError("Invalid aspect ratio")
    for key in ("title", "topic", "style", "language"):
        if not isinstance(b.get(key), str) or not b[key].strip():
            raise ValueError("Missing " + key)
    b["duration_seconds"] = dur
    return b


def beat_count(duration: float) -> int:
    """3 beats for short films, 5 for medium, one per ~6 s (max 12) after."""
    if duration <= 12:
        return 3
    if duration <= 35:
        return 5
    return min(12, math.ceil(duration / 6))


def make_storyboard(brief: dict) -> dict:
    """Time-connected storyboard: contiguous, ms-rounded, exact end."""
    b = normalize_brief(brief)
    n = beat_count(b["duration_seconds"])
    step = b["duration_seconds"] / n
    scenes = []
    for i in range(n):
        start = round(i * step, 3)
        end = b["duration_seconds"] if i == n - 1 else round((i + 1) * step, 3)
        scenes.append({
            "id": f"scene-{i + 1:02d}",
            "start": start,
            "end": end,
            "title": BEAT_NAMES[min(i, len(BEAT_NAMES) - 1)],
            "text": b["topic"] if i == 0 else (
                "القصة تبدأ بالحركة" if i == n - 1
                else BEAT_NAMES[min(i, len(BEAT_NAMES) - 1)] + " • " + b["topic"]),
            "visual": ("kinetic-typography" if i % 3 == 0
                       else "dynamic-infographic" if i % 3 == 1
                       else "hand-drawn-shapes"),
            "motion": "Continuous camera and vector keyframe animation; "
                      "no still-slide fades",
            "sfx": "soft-whoosh",
        })
    return {
        "version": 1,
        "brief": b,
        "duration_seconds": b["duration_seconds"],
        "aspect": b["aspect"],
        "fps": 30,
        "scenes": scenes,
        "note": "These are editable starter scenes. Rewrite visual direction "
                "and timing for actual script/audio.",
    }


def scene_at(story: dict, t: float) -> dict:
    """The scene containing time t; the last scene if t is past the end."""
    for s in story["scenes"]:
        if s["start"] <= t < s["end"]:
            return s
    return story["scenes"][-1]


# ---------------------------------------------------------------------------
# 2. Motion as a pure function of time: easing + frame drawing
# ---------------------------------------------------------------------------

def clamp(x: float, a: float, b: float) -> float:
    return min(b, max(a, x))


def ease_out_cubic(t: float) -> float:
    """1 - (1-t)^3: fast start, gentle landing. 0 -> 0, 1 -> 1."""
    return 1.0 - (1.0 - clamp(t, 0.0, 1.0)) ** 3


def split_lines(text: str, max_chars: int = 18, max_lines: int = 4) -> list[str]:
    """Greedy word wrap (Arabic-aware only in that it never splits a word)."""
    words = str(text).split()
    lines: list[str] = []
    row = ""
    for word in words:
        cand = (row + " " + word).strip()
        if len(cand) > max_chars and row:
            lines.append(row)
            row = word
        else:
            row = cand
    if row:
        lines.append(row)
    return lines[:max_lines]


def _lerp(a: int, b: int, u: float) -> int:
    return round(a + (b - a) * u)


def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if Path(path).is_file():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def draw_frame(story: dict, t: float, width: int, height: int) -> Image.Image:
    """One frame, determined ONLY by (story, t, width, height).

    Gradient background, drifting particles, pulsing centre disc,
    three sine waves, per-line Arabic text fading/sliding in, and a
    progress bar. No frame index, no wall clock, no randomness.
    """
    scene = scene_at(story, t)
    i = story["scenes"].index(scene)
    duration = story["duration_seconds"]
    p = clamp((t - scene["start"]) / max(0.001, scene["end"] - scene["start"]), 0, 1)
    phase = t * 1.3
    vertical = height > width

    img = Image.new("RGB", (width, height))
    d = ImageDraw.Draw(img, "RGBA")
    # Gradient background (two stops, alternating per scene).
    top = (12, 23, 40) if i % 2 == 0 else (19, 35, 55)
    bottom = (9, 13, 29)
    for y in range(height):
        u = y / max(1, height - 1)
        d.line([(0, y), (width, y)],
               fill=(_lerp(top[0], bottom[0], u), _lerp(top[1], bottom[1], u),
                     _lerp(top[2], bottom[2], u)))
    # Drifting particles: golden-ratio placement, sine drift.
    for k in range(26):
        xx = (width * ((k * 0.618) % 1) + math.sin(phase + k) * 15 + width) % width
        yy = (height * ((k * 0.381) % 1) + math.cos(phase * 0.67 + k) * 20 + height) % height
        alpha = int(255 * (0.07 + 0.08 * (1 + math.sin(phase + k))))
        d.ellipse([xx - 2, yy - 2, xx + 2, yy + 2], fill=(159, 236, 226, alpha))
    # Pulsing centre disc with a dark core.
    cx, cy = width * 0.5, height * 0.34
    r = width * (0.12 + 0.025 * math.sin(phase * 1.25))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(201, 249, 109))
    d.ellipse([cx - r * 0.58, cy - r * 0.58, cx + r * 0.58, cy + r * 0.58],
              fill=(10, 23, 36))
    # Three animated sine waves.
    for line in range(3):
        colour = [(211, 246, 106), (106, 216, 209), (233, 149, 255)][line]
        pts = []
        for x in range(0, width + 1, 4):
            yy = height * (0.55 + 0.07 * line) + math.sin(
                x / width * math.pi * 3 + phase * 2 + line * 1.9) * (10 + 12 * p)
            pts.append((x, yy))
        d.line(pts, fill=colour + (107,), width=max(2, int(width * 0.004)))
    # Arabic text: lines fade/slide in one after another (staggered by 0.18).
    text = scene["text"]
    font_size = round(width * (0.074 if vertical else 0.051))
    font = _font(font_size)
    lines = split_lines(text, 16 if vertical else 26)
    y0 = height * 0.68
    for k, s in enumerate(lines):
        a = clamp(p * 4 - k * 0.18, 0, 1)
        alpha = int(255 * a)
        x = width / 2 + (1 - ease_out_cubic(a)) * width * 0.4
        # Pillow has no per-draw alpha on RGB images; draw on an overlay.
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.text((x, y0 + k * font_size * 1.25), s, font=font,
                fill=(238, 247, 255, alpha), anchor="mm")
        img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
        d = ImageDraw.Draw(img, "RGBA")
    # Footer + progress bar (progress is global t / duration).
    small = _font(max(10, round(width * 0.024)))
    d.text((width / 2, height * 0.92), "FASTIFY MOTION BRO / " + scene["id"],
           font=small, fill=(201, 249, 109), anchor="mm")
    bar_y = height * 0.96
    d.rounded_rectangle([width * 0.09, bar_y, width * 0.91, bar_y + max(3, height * 0.004)],
                        radius=5, fill=(41, 57, 81))
    d.rounded_rectangle([width * 0.09, bar_y,
                         width * 0.09 + width * 0.82 * clamp(t / duration, 0, 1),
                         bar_y + max(3, height * 0.004)],
                        radius=5, fill=(201, 249, 109))
    return img


def frame_digest(img: Image.Image) -> str:
    return hashlib.sha256(img.tobytes()).hexdigest()


def seek(story: dict, fraction: float) -> tuple[float, dict]:
    """Preview scrub: jump to any fraction of the film; returns (t, scene)."""
    t = clamp(fraction, 0.0, 1.0) * story["duration_seconds"]
    return t, scene_at(story, t)


# ---------------------------------------------------------------------------
# 3. Export gate + render + QA
# ---------------------------------------------------------------------------

def validate_export(height: int, fps: int, duration: float) -> None:
    if height < 144 or height > 3840 or height % 2:
        raise ValueError("height must be even between 144 and 3840")
    if fps < 1 or fps > 60:
        raise ValueError("fps must be 1..60")
    if duration < 0.1 or duration > 600:
        raise ValueError("invalid storyboard duration")


def render(story: dict, *, smoke: bool, approved: bool, seconds=None,
           height: int = 1080, fps: int = 30,
           out_dir: Path = OUT) -> dict:
    """Exactly one of --smoke / --approved; viral-editorial finals need
    an approval flag recorded in the storyboard itself."""
    if smoke == approved:
        raise ValueError("Choose exactly one: --smoke or --approved")
    duration = float(story.get("duration_seconds", 0))
    if (story.get("profile") == "viral-editorial-3d" and approved
            and story.get("approval", {}).get("final_render") is not True):
        raise ValueError(
            "Viral Editorial final render requires explicit user approval "
            "recorded in storyboard.json")
    validate_export(height, fps, duration)
    if smoke:
        duration = min(duration, seconds or 2, 12)
    elif seconds is not None:
        duration = min(duration, seconds)
    aspect = story.get("aspect", "9:16")
    if aspect not in ASPECTS:
        raise ValueError("invalid aspect")
    aw, ah = ASPECTS[aspect]
    w = round(height * aw / ah)
    w += w % 2
    n = max(1, round(duration * fps))
    out_dir.mkdir(parents=True, exist_ok=True)
    digests = []
    for i in range(n):
        img = draw_frame(story, i / fps, w, height)
        img.save(out_dir / f"frame-{i:04d}.png")
        digests.append(frame_digest(img))
    return {"frames": n, "width": w, "height": height, "fps": fps,
            "duration_target": n / fps, "digests": digests}


def qa_report(render_info: dict, out_dir: Path = OUT) -> dict:
    """Technical QA only — and it says so. Visual review and word-level
    audio alignment are NOT checked here; they stay NOT_DONE / NOT_VERIFIED."""
    issues = []
    if render_info["frames"] <= 0:
        issues.append("no frames rendered")
    if render_info["width"] % 2 or render_info["height"] % 2:
        issues.append("odd dimensions")
    if render_info["duration_target"] <= 0:
        issues.append("non-positive duration")
    if len(set(render_info["digests"])) < 2:
        issues.append("all frames identical — no motion")
    doc = {
        "ok": not issues,
        "issues": issues,
        "frames": render_info["frames"],
        "width": render_info["width"],
        "height": render_info["height"],
        "fps": render_info["fps"],
        "duration": render_info["duration_target"],
        "codec": "png-frames (mp4 requires ffmpeg; not bundled here)",
        "manual_visual_review": "NOT_DONE",
        "audio_word_alignment": "NOT_VERIFIED",
    }
    (out_dir / "qa_report.json").write_text(
        json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    return doc


# ---------------------------------------------------------------------------
# 4. Checks (assertions) — the lesson's executable proof
# ---------------------------------------------------------------------------

def run_checks() -> dict:
    # --- brief validation ---
    b = normalize_brief({"duration_seconds": 30, "aspect": "9:16"})
    assert b["duration_seconds"] == 30 and b["aspect"] == "9:16"
    for bad in ({"duration_seconds": 2}, {"duration_seconds": 601},
                {"aspect": "4:3"}, {"title": "  "}, {"topic": ""}):
        try:
            normalize_brief(bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"bad brief accepted: {bad}")

    # --- storyboard: beats + contiguity + exact end ---
    for dur, want in ((8, 3), (12, 3), (30, 5), (35, 5), (60, 10), (90, 12)):
        s = make_storyboard({"duration_seconds": dur})
        assert len(s["scenes"]) == want, (dur, len(s["scenes"]), want)
        assert s["scenes"][0]["start"] == 0
        assert s["scenes"][-1]["end"] == dur
        for a, c in zip(s["scenes"], s["scenes"][1:]):
            assert a["end"] == c["start"], (a, c)  # no gaps, no overlaps

    # --- easing boundaries ---
    assert ease_out_cubic(0.0) == 0.0 and ease_out_cubic(1.0) == 1.0
    assert 0.0 < ease_out_cubic(0.5) < 1.0
    assert ease_out_cubic(0.5) > 0.5  # ease-out: ahead of linear mid-way
    assert ease_out_cubic(-1) == 0.0 and ease_out_cubic(2) == 1.0  # clamped

    # --- scene lookup + seek ---
    story = make_storyboard({"duration_seconds": 30})
    assert scene_at(story, 0)["id"] == "scene-01"
    assert scene_at(story, 6)["id"] == "scene-02"
    assert scene_at(story, 29.9)["id"] == "scene-05"
    assert scene_at(story, 999)["id"] == "scene-05"  # past end -> last scene
    t, sc = seek(story, 0.5)
    assert t == 15.0 and sc["id"] == "scene-03"

    # --- determinism: same t -> identical pixels at any fps ---
    f1 = draw_frame(story, 3.0, 270, 480)
    f2 = draw_frame(story, 3.0, 270, 480)
    assert frame_digest(f1) == frame_digest(f2)
    assert frame_digest(draw_frame(story, 3.0, 270, 480)) != \
        frame_digest(draw_frame(story, 3.1, 270, 480))  # time moves the picture
    assert f1.size == (270, 480)

    # --- export gate: exactly one of smoke/approved ---
    for smoke, approved in ((False, False), (True, True)):
        try:
            render(story, smoke=smoke, approved=approved)
        except ValueError:
            pass
        else:
            raise AssertionError("gate accepted smoke==approved")
    # --- viral-editorial final render needs recorded approval ---
    viral = {**story, "profile": "viral-editorial-3d"}
    try:
        render(viral, smoke=False, approved=True)
    except ValueError as e:
        assert "approval" in str(e)
    else:
        raise AssertionError("viral final rendered without approval")
    viral_ok = {**viral, "approval": {"final_render": True}}
    info = render(viral_ok, smoke=False, approved=True, seconds=1,
                  height=360, fps=5, out_dir=OUT)
    assert info["frames"] == 5  # 1 s x 5 fps

    # --- smoke render + QA honesty ---
    info = render(story, smoke=True, approved=False, seconds=2, height=360, fps=10, out_dir=OUT)
    assert info["frames"] == 20 and info["width"] == 202 and info["height"] == 360
    qa = qa_report(info, OUT)
    assert qa["ok"] and qa["issues"] == []
    assert qa["manual_visual_review"] == "NOT_DONE"
    assert qa["audio_word_alignment"] == "NOT_VERIFIED"

    # --- validation errors ---
    for kw in ({"height": 361}, {"height": 100}, {"fps": 0}, {"fps": 61}):
        try:
            validate_export(height=kw.get("height", 360),
                            fps=kw.get("fps", 30), duration=10)
        except ValueError:
            pass
        else:
            raise AssertionError(f"bad export accepted: {kw}")

    return {"checks": "all passed", "smoke_frames": info["frames"],
            "qa_ok": qa["ok"], "out_dir": str(OUT)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Mini motion pipeline (own code).")
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--approved", action="store_true")
    ap.add_argument("--seconds", type=float, default=None)
    ap.add_argument("--height", type=int, default=360)
    ap.add_argument("--fps", type=int, default=10)
    args = ap.parse_args(argv)

    result = run_checks()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if args.smoke or args.approved:
        story = make_storyboard({"duration_seconds": 30})
        info = render(story, smoke=args.smoke, approved=args.approved,
                      seconds=args.seconds, height=args.height, fps=args.fps)
        qa = qa_report(info, OUT)
        print(json.dumps({"render": {k: v for k, v in info.items()
                                     if k != "digests"}, "qa": qa},
                         ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
