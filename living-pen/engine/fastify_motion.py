"""Motion-bro pipeline for the Living Pen engine.

Re-implements the *ideas* of fastify-motion-bro
(``teach/repos/fastify-motion-bro.md`` — owner repo, **MIT**, Copyright
(c) 2026 KOSIF Motion Bro contributors) written from scratch, no code copied:
a motion graph with keyframe interpolation, a contiguous storyboard
planner, and an export gate. No code is copied from the source
repository; every parameter below is our own choice.

Ideas taken (lesson rules):
- rule 1: fixed pipeline — intake once -> plan -> preview -> explicit
  approval -> export -> QA report. Skipping a stage forfeits the claim
  that the film is "approved".
- rule 3: the storyboard is a contiguous time contract — a scene's end
  is exactly the next scene's start, the last scene ends exactly at
  the film duration; beat counts are arithmetic (3 / 5 / one per ~6 s,
  max 12), bounds rounded to milliseconds.
- rule 4: motion is a pure function of absolute time ``t``, never of
  frame number — so preview and export agree at any fps.
- rule 5: local progress ``p = clamp((t - start) / (end - start), 0, 1)``;
  a time past the end falls back to the last scene.
- rule 6: entries ease out cubic — ``1 - (1-t)^3`` — fast arrival, soft
  landing; every ``t`` is clamped to [0, 1] first.
- rule 7: Arabic text wraps on word boundaries, RTL, centred, lines
  staggered in (0.18 progress offset per line).
- rule 9: export takes exactly one of ``--smoke`` / ``--approved``.
- rule 10: validate the numbers before any render (even height 144-3840,
  fps 1-60, aspect in {9:16, 16:9, 1:1}, duration 0.1-600 s).
- rule 13: the QA report says what was NOT checked — manual visual
  review and audio/word alignment are recorded, never claimed.

Related engine modules (not duplicated): ``motion_tracks.py`` samples a
single keyframe track; ``toon_timeline.py`` holds a toon timeline;
``storyboard.py`` builds storyboards. This module is the *motion graph*:
nodes (keyframes) joined by eased transitions, sampled as a pure
function of time, plus the fastify intake->export pipeline around it.

Run:  PYTHONPATH=engine python3 engine/fastify_motion.py
Output: a report line; exit 0.
"""
from __future__ import annotations

import math
import sys

ASPECTS = ("9:16", "16:9", "1:1")
EASES = ("linear", "ease_out_cubic", "ease_in_out_cubic", "ease_out_back",
         "smoothstep")
LINE_STAGGER = 0.18
MAX_LINES = 4


def _clamp(t, lo=0.0, hi=1.0):
    if not isinstance(t, (int, float)) or isinstance(t, bool):
        raise ValueError("t must be a number, got %r" % (t,))
    return max(lo, min(hi, float(t)))


def linear(t):
    return _clamp(t)


def ease_out_cubic(t):
    t = _clamp(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_out_cubic(t):
    t = _clamp(t)
    if t < 0.5:
        return 4.0 * t ** 3
    return 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0


def ease_out_back(t, overshoot=1.70158):
    t = _clamp(t)
    c3 = overshoot + 1.0
    return 1.0 + c3 * (t - 1.0) ** 3 + overshoot * (t - 1.0) ** 2


def smoothstep(t):
    t = _clamp(t)
    return t * t * (3.0 - 2.0 * t)


_EASE_FNS = {
    "linear": linear,
    "ease_out_cubic": ease_out_cubic,
    "ease_in_out_cubic": ease_in_out_cubic,
    "ease_out_back": ease_out_back,
    "smoothstep": smoothstep,
}


def ease(name, t):
    if name not in _EASE_FNS:
        raise ValueError("unknown ease %r; use one of %s"
                         % (name, sorted(_EASE_FNS)))
    return _EASE_FNS[name](t)


def beat_count(duration_s):
    """Number of scenes from the duration (lesson rule 3)."""
    if duration_s <= 12:
        return 3
    if duration_s <= 35:
        return 5
    return min(12, math.ceil(duration_s / 6.0))


def make_storyboard(brief):
    """Build a contiguous storyboard from an intake brief.

    ``brief``: dict with ``title`` (non-empty), ``duration_seconds``,
    ``aspect``. Scenes tile the duration with no gaps or overlaps, the
    last ends exactly at the duration, bounds rounded to milliseconds.
    """
    if not isinstance(brief, dict):
        raise ValueError("brief must be a dict")
    title = brief.get("title")
    if not isinstance(title, str) or not title.strip():
        raise ValueError("brief needs a non-empty title")
    duration = brief.get("duration_seconds")
    if not isinstance(duration, (int, float)) or duration < 0.1 \
            or duration > 600:
        raise ValueError("duration_seconds must be in [0.1, 600]")
    aspect = brief.get("aspect", "9:16")
    if aspect not in ASPECTS:
        raise ValueError("aspect must be one of %s" % (ASPECTS,))
    n = beat_count(duration)
    step = duration / n
    scenes = []
    for i in range(n):
        start = round(i * step, 3)
        end = float(duration) if i == n - 1 else round((i + 1) * step, 3)
        scenes.append({
            "id": "scene-%02d" % (i + 1),
            "title": "%s — %d/%d" % (title.strip(), i + 1, n),
            "start": start,
            "end": end,
            "actions": ["enter", "drift", "settle"],
        })
    return {
        "version": 1,
        "title": title.strip(),
        "duration_seconds": float(duration),
        "aspect": aspect,
        "fps": 30,
        "scenes": scenes,
        "approval": {"final_render": False},
    }


def validate_storyboard(story):
    """Check the storyboard is a contiguous time contract."""
    errors = []
    scenes = story.get("scenes", [])
    if not scenes:
        return ["no scenes"]
    prev_end = 0.0
    for scene in scenes:
        if abs(scene["start"] - prev_end) > 0.001:
            errors.append("scene %s starts at %s, expected %s"
                          % (scene["id"], scene["start"], prev_end))
        if scene["end"] <= scene["start"]:
            errors.append("scene %s has no duration" % scene["id"])
        prev_end = scene["end"]
    if abs(prev_end - story["duration_seconds"]) > 0.001:
        errors.append("last scene ends at %s, expected %s"
                      % (prev_end, story["duration_seconds"]))
    return errors


def scene_at(story, t):
    """The scene containing time ``t``; past the end, the last scene."""
    if t < 0:
        raise ValueError("t must be >= 0")
    for scene in story["scenes"]:
        if scene["start"] <= t < scene["end"]:
            return scene
    return story["scenes"][-1]


def local_progress(scene, t):
    """Local progress p in [0, 1] within a scene (lesson rule 5)."""
    span = max(0.001, scene["end"] - scene["start"])
    return _clamp((t - scene["start"]) / span)


class MotionGraph:
    """A motion graph: keyframe nodes joined by eased transitions.

    Each node is ``{"t": seconds, "props": {name: value}}``; sampling at
    time ``t`` interpolates every shared property between the two
    surrounding nodes with the transition's easing. Sampling is a pure
    function of ``t`` — no frame counter, no wall clock.
    """

    def __init__(self, nodes, transitions=None):
        if not isinstance(nodes, list) or len(nodes) < 2:
            raise ValueError("motion graph needs at least 2 nodes")
        times = []
        for node in nodes:
            if not isinstance(node, dict) or "t" not in node \
                    or "props" not in node \
                    or not isinstance(node["props"], dict):
                raise ValueError("each node needs t and props: %r" % (node,))
            if not isinstance(node["t"], (int, float)) or node["t"] < 0:
                raise ValueError("node t must be a non-negative number")
            times.append(node["t"])
        if times != sorted(times) or len(set(times)) != len(times):
            raise ValueError("node times must be strictly increasing")
        self.nodes = nodes
        self.transitions = transitions or {}
        for (a, b), ease_name in self.transitions.items():
            if ease_name not in _EASE_FNS:
                raise ValueError("unknown ease %r" % (ease_name,))
            if not (0 <= a < b < len(nodes)):
                raise ValueError("bad transition edge (%s, %s)" % (a, b))

    def duration(self):
        return self.nodes[-1]["t"] - self.nodes[0]["t"]

    def sample(self, t):
        """Interpolated properties at absolute time ``t``."""
        nodes = self.nodes
        if t <= nodes[0]["t"]:
            return dict(nodes[0]["props"])
        if t >= nodes[-1]["t"]:
            return dict(nodes[-1]["props"])
        for i in range(len(nodes) - 1):
            a, b = nodes[i], nodes[i + 1]
            if a["t"] <= t < b["t"]:
                p = _clamp((t - a["t"]) / (b["t"] - a["t"]))
                ease_name = self.transitions.get((i, i + 1), "ease_out_cubic")
                e = _EASE_FNS[ease_name](p)
                out = {}
                for key in set(a["props"]) | set(b["props"]):
                    va = a["props"].get(key)
                    vb = b["props"].get(key)
                    if va is None:
                        out[key] = vb
                    elif vb is None:
                        out[key] = va
                    elif isinstance(va, (int, float)) \
                            and isinstance(vb, (int, float)):
                        out[key] = va + (vb - va) * e
                    else:
                        out[key] = vb if e >= 0.5 else va
                return out
        return dict(nodes[-1]["props"])


def wrap_arabic_lines(text, max_chars=16, max_lines=MAX_LINES):
    """Wrap Arabic text on word boundaries, RTL, centred (rule 7).

    Never splits a word; at most ``max_lines`` lines. Returns the list
    of lines.
    """
    if not isinstance(text, str) or not text.strip():
        raise ValueError("text must be a non-empty string")
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = (current + " " + word).strip()
        if len(trial) <= max_chars or not current:
            current = trial
        else:
            lines.append(current)
            current = word
        if len(lines) >= max_lines:
            break
    if current and len(lines) < max_lines:
        lines.append(current)
    return lines


def line_opacity(progress, line_index, stagger=LINE_STAGGER):
    """Staggered line entry: each line fades in after the previous."""
    return _clamp(progress * 4.0 - line_index * stagger)


def validate_export(height, fps, duration_s, aspect="9:16"):
    """Validate export numbers before any render (lesson rule 10)."""
    errors = []
    if not isinstance(height, int) or height % 2 or height < 144 \
            or height > 3840:
        errors.append("height must be an even int in 144..3840, got %r"
                      % (height,))
    if not isinstance(fps, int) or fps < 1 or fps > 60:
        errors.append("fps must be an int in 1..60, got %r" % (fps,))
    if not isinstance(duration_s, (int, float)) or duration_s < 0.1 \
            or duration_s > 600:
        errors.append("duration must be in [0.1, 600] s, got %r"
                      % (duration_s,))
    if aspect not in ASPECTS:
        errors.append("aspect must be one of %s" % (ASPECTS,))
    return errors


def render(story, smoke=False, approved=False, fps=30, height=1080):
    """Export gate + frame-time plan (lesson rules 9-10).

    Exactly one of ``smoke`` / ``approved`` must be set. Approved
    (final) renders require explicit approval recorded in the
    storyboard itself. Smoke caps the duration at 2 s.
    Returns ``{"frames": [...], "qa": {...}}``.
    """
    if smoke == approved:
        raise ValueError("choose exactly one: --smoke or --approved")
    if approved and not story.get("approval", {}).get("final_render"):
        raise ValueError("final render requires explicit user approval "
                         "recorded in the storyboard (approval.final_render)")
    duration = story["duration_seconds"]
    if smoke:
        duration = min(duration, 2.0)
    errors = validate_export(height, fps, duration, story.get("aspect", "9:16"))
    if errors:
        raise ValueError("export validation failed: %s" % "; ".join(errors))
    width = int(round(height * {"9:16": 9 / 16, "16:9": 16 / 9,
                                "1:1": 1.0}[story["aspect"]]))
    width -= width % 2  # force even width (h264)
    n_frames = int(round(duration * fps))
    frames = [{"index": i, "t": round(i / fps, 6),
               "scene": scene_at(story, i / fps)["id"],
               "p": local_progress(scene_at(story, i / fps), i / fps)}
              for i in range(n_frames)]
    qa = {
        "ok": True,
        "issues": [],
        "frames": n_frames,
        "width": width,
        "height": height,
        "fps": fps,
        "duration": duration,
        "codec": "png-frames (mp4 requires ffmpeg; not bundled here)",
        "manual_visual_review": "NOT_DONE",
        "audio_word_alignment": "NOT_VERIFIED",
    }
    return {"frames": frames, "qa": qa}


def _demo():
    # Storyboard arithmetic: 3 / 5 / ~6 s per scene, max 12.
    assert beat_count(8) == 3 and beat_count(30) == 5
    assert beat_count(60) == 10 and beat_count(90) == 12
    story = make_storyboard({"title": "فيلم تجريبي", "duration_seconds": 30,
                             "aspect": "9:16"})
    assert len(story["scenes"]) == 5
    assert validate_storyboard(story) == []
    assert story["scenes"][-1]["end"] == 30.0
    # Scene lookup + local progress (pure function of t).
    assert scene_at(story, 15.0)["id"] == "scene-03"
    assert scene_at(story, 99.0)["id"] == "scene-05"  # past end -> last
    assert local_progress(story["scenes"][2], 15.0) == 0.5
    # Easing: endpoints exact, ease-out-cubic ahead of linear mid-way.
    assert ease("ease_out_cubic", 0) == 0.0 and ease("ease_out_cubic", 1) == 1.0
    assert ease("ease_out_cubic", 0.5) > 0.5
    assert ease("linear", 0.5) == 0.5
    # Motion graph: pure function of t, fps-independent.
    graph = MotionGraph(
        [{"t": 0.0, "props": {"x": 0.0, "opacity": 0.0, "scale": 1.0}},
         {"t": 2.0, "props": {"x": 100.0, "opacity": 1.0, "scale": 1.5}},
         {"t": 4.0, "props": {"x": 100.0, "opacity": 1.0, "scale": 1.0}}],
        transitions={(0, 1): "ease_out_cubic", (1, 2): "smoothstep"})
    assert graph.sample(0.0)["x"] == 0.0
    assert graph.sample(4.0)["scale"] == 1.0
    mid = graph.sample(1.0)
    assert 50.0 < mid["x"] < 100.0  # ease-out-cubic ahead of linear
    assert graph.sample(1.0) == graph.sample(1.0)  # deterministic
    # Arabic line wrap: word boundaries, max 4 lines, stagger.
    lines = wrap_arabic_lines("هذا نص عربي طويل للاختبار والتأكد من التقسيم")
    assert len(lines) <= 4 and all(len(line) <= 16 for line in lines)
    assert line_opacity(0.3, 0) > line_opacity(0.3, 3)  # stagger
    assert line_opacity(1.0, 3) == 1.0
    # Export gate: exactly one of smoke/approved; approval recorded.
    try:
        render(story)
        raise AssertionError("gate did not reject smoke==approved")
    except ValueError:
        pass
    try:
        render(story, approved=True)
        raise AssertionError("gate did not require recorded approval")
    except ValueError:
        pass
    smoke = render(story, smoke=True, fps=5, height=360)
    assert smoke["qa"]["frames"] == 10  # 2 s smoke cap at 5 fps
    assert smoke["qa"]["manual_visual_review"] == "NOT_DONE"
    assert smoke["qa"]["audio_word_alignment"] == "NOT_VERIFIED"
    story["approval"]["final_render"] = True
    final = render(story, approved=True, fps=5, height=360)
    assert final["qa"]["frames"] == 150
    # Early validation catches bad numbers.
    assert validate_export(1081, 30, 10)  # odd height
    assert validate_export(1080, 0, 10)   # fps out of range
    assert validate_export(1080, 30, 601)  # duration out of range
    print("storyboard: 30 s -> %d scenes, contiguous, last ends at 30.0"
          % len(story["scenes"]))
    print("scene at t=15: %s (p=0.5); t=99 falls back to last scene"
          % scene_at(story, 15.0)["id"])
    print("motion graph: x at t=1.0 is %.1f (ease-out-cubic, ahead of 50)"
          % mid["x"])
    print("arabic wrap: %d lines, staggered opacity OK" % len(lines))
    print("smoke render: %d frames (2 s cap); approved render: %d frames"
          % (smoke["qa"]["frames"], final["qa"]["frames"]))
    print("qa: manual_visual_review=NOT_DONE, audio_word_alignment="
          "NOT_VERIFIED")
    print("checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(_demo())
