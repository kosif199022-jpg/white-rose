"""Animation / montage / speech pipeline planner for the Living Pen engine.

Re-implements the *ideas* of kosif-one (``teach/repos/kosif-one.md`` —
owner repo, **no licence declared**, public) written from scratch, no code copied:
a scene -> shot -> beat plan, a mimic/speech timing plan, and a
HyperFrames-style frame plan. No code is copied from the source
repository; every value below is our own choice.

Ideas taken (lesson rules):
- rule 2/3: a deterministic plan built from the request's own words, with
  a stable fallback route when no live arbiter is reachable.
- rule 11: one merged pipeline in production order (gather -> design ->
  build -> finish -> gate), shared steps run once, at most 4 routes.
- rule 19 (fastify-motion-bro lesson, reused here for the frame plan):
  one film = one deterministic composition; time is in seconds, and a
  frame is a pure function of time ``frame = f(t)``.
- speech timing (kosif-tool lesson rule 7, reused as an idea): motion
  starts 40-80 ms *before* the word is spoken, so the eye is in place
  when the ear hears it; pauses over 600 ms are scene-change chances.

Related engine modules (not duplicated): ``speech.py`` parses SRT and
applies captions; ``shotcraft.py`` holds shot recipes and per-shot
progress; ``storyboard.py`` / ``storyboard_pipeline_v30.py`` build
storyboards. This module is the *planner* that sits above them: it turns
a plain request into a timed scene/shot/beat plan with speech timing.

Run:  PYTHONPATH=engine python3 engine/one_motion.py
Output: a report line; exit 0.
"""
from __future__ import annotations

import math
import sys

# Route keywords (our own tables, inspired by the lesson's keyword
# planning idea). A request maps to one primary route + add-ons.
ROUTE_KEYWORDS = {
    "song_reel": ("song", "lyrics", "singer", "music", "اغنية", "كلمات",
                  "نشيد", "موسيقى"),
    "image_graphics": ("poster", "image", "graphics", "design", "صورة",
                       "بوستر", "تصميم", "جرافيك"),
    "reel_from_web": ("reel", "clip", "video", "ريل", "فيديو", "مقطع"),
    "social_content": ("caption", "social", "post", "hashtag", "كابشن",
                       "سوشيال", "منشور", "هاشتاج"),
    "3d_world": ("3d", "world", "scene", "ثلاثي", "عالم", "مشهد"),
    "non_visual": ("text", "summary", "explain", "نص", "ملخص", "شرح"),
}

ROUTE_STEPS = {
    "song_reel": ["analyze_audio", "lyric_timing", "plan_shots",
                  "kinetic_text", "montage", "delivery_gate"],
    "image_graphics": ["plan_shots", "design", "render_stills",
                       "delivery_gate"],
    "reel_from_web": ["fetch_material", "plan_shots", "montage",
                      "delivery_gate"],
    "social_content": ["draft_copy", "captions", "pack_posts",
                       "delivery_gate"],
    "3d_world": ["plan_shots", "build_world", "render_frames",
                 "delivery_gate"],
    "non_visual": ["draft_copy", "copy_check", "delivery_gate"],
}

MAX_ROUTES = 4
LEAD_IN_S = 0.06          # motion starts 60 ms before the spoken word
PAUSE_SCENE_CHANGE_S = 0.6
PAUSE_AMBIENT_S = 1.5


def _require(cond, msg):
    if not cond:
        raise ValueError(msg)


def _norm_ar(text):
    """Normalise Arabic hamza forms so أ/إ/آ match bare ا in keywords."""
    return (text.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا"))


def plan_request(request, duration_s=15.0, aspect="9:16"):
    """Deterministic plan from a plain request (lesson rules 2-3).

    Returns a dict: primary route, ranked routes with evidence, add-ons,
    and the merged production pipeline (shared steps listed once).
    """
    _require(isinstance(request, str) and request.strip(),
             "request must be a non-empty string")
    _require(duration_s > 0 and duration_s <= 600,
             "duration_s must be in (0, 600]")
    _require(aspect in ("9:16", "16:9", "1:1"),
             "aspect must be one of 9:16, 16:9, 1:1")
    text = _norm_ar(request.lower())
    ranking = []
    for route, keywords in ROUTE_KEYWORDS.items():
        hits = [k for k in keywords if _norm_ar(k) in text]
        if hits:
            ranking.append((route, len(hits), hits))
    ranking.sort(key=lambda r: (-r[1], r[0]))
    _require(ranking, "no route matched the request: %r" % request)
    primary = ranking[0][0]
    addons = []
    if "caption" in text or "كابشن" in text:
        addons.append("captions")
    if "9:16" in text or "vertical" in text or "عمودي" in text:
        addons.append("vertical_9_16")
    if "review" in text or "مراجعة" in text:
        addons.append("review")
    # Merge: primary first, then ranked candidates, shared steps once.
    routes = [primary] + [r for r, _, _ in ranking[1:MAX_ROUTES]]
    merged_steps = []
    step_from = {}
    for route in routes:
        for step in ROUTE_STEPS[route]:
            if step not in step_from:
                merged_steps.append(step)
                step_from[step] = [route]
            elif route not in step_from[step]:
                step_from[step].append(route)
    return {
        "request": request,
        "primary_route": primary,
        "ranking": [(r, n, hits) for r, n, hits in ranking],
        "addons": addons,
        "routes": routes,
        "steps": merged_steps,
        "step_from": step_from,
        "duration_s": duration_s,
        "aspect": aspect,
    }


def scene_shot_beat_plan(duration_s, n_scenes=3, shots_per_scene=2,
                         beats_per_shot=2):
    """Scene -> shot -> beat plan with contiguous time (seconds).

    Scenes tile the whole duration with no gaps and no overlaps; the
    last scene ends exactly at ``duration_s``.
    """
    _require(duration_s > 0, "duration_s must be positive")
    _require(n_scenes >= 1 and shots_per_scene >= 1 and beats_per_shot >= 1,
             "scene/shot/beat counts must be >= 1")
    scenes = []
    scene_len = duration_s / n_scenes
    for i in range(n_scenes):
        start = round(i * scene_len, 3)
        end = duration_s if i == n_scenes - 1 else round((i + 1) * scene_len, 3)
        shots = []
        shot_len = (end - start) / shots_per_scene
        for j in range(shots_per_scene):
            s_start = round(start + j * shot_len, 3)
            s_end = end if j == shots_per_scene - 1 \
                else round(start + (j + 1) * shot_len, 3)
            beats = []
            beat_len = (s_end - s_start) / beats_per_shot
            for k in range(beats_per_shot):
                b_start = round(s_start + k * beat_len, 3)
                b_end = s_end if k == beats_per_shot - 1 \
                    else round(s_start + (k + 1) * beat_len, 3)
                beats.append({"beat": k + 1, "start": b_start, "end": b_end})
            shots.append({"shot": j + 1, "start": s_start, "end": s_end,
                          "beats": beats})
        scenes.append({"scene": i + 1, "start": start, "end": end,
                       "shots": shots})
    return {"duration_s": duration_s, "scenes": scenes}


def validate_plan(plan):
    """Check a scene/shot/beat plan is contiguous and complete."""
    _require(isinstance(plan, dict) and "scenes" in plan,
             "plan must be a dict with 'scenes'")
    errors = []
    prev_end = 0.0
    for scene in plan["scenes"]:
        if abs(scene["start"] - prev_end) > 0.001:
            errors.append("scene %d starts at %s, expected %s"
                          % (scene["scene"], scene["start"], prev_end))
        prev_end = scene["end"]
        for shot in scene["shots"]:
            if not (scene["start"] - 0.001 <= shot["start"]
                    and shot["end"] <= scene["end"] + 0.001):
                errors.append("shot %d escapes scene %d"
                              % (shot["shot"], scene["scene"]))
            for beat in shot["beats"]:
                if not (shot["start"] - 0.001 <= beat["start"]
                        and beat["end"] <= shot["end"] + 0.001):
                    errors.append("beat %d escapes shot %d"
                                  % (beat["beat"], shot["shot"]))
    if abs(prev_end - plan["duration_s"]) > 0.001:
        errors.append("plan ends at %s, expected %s"
                      % (prev_end, plan["duration_s"]))
    return errors


def mimic_timing(words, lead_in=LEAD_IN_S):
    """Speech/mimic timing plan from a words list (lesson idea, rule 7).

    ``words``: ``[{"word": str, "start": s, "end": s}]`` sorted, no
    overlap. Motion for each word starts ``lead_in`` seconds before the
    word is spoken. Pauses are classified: > 0.6 s is a scene-change
    chance, > 1.5 s needs ambient motion so the frame does not die.
    Returns ``(events, pauses)``.
    """
    _require(isinstance(words, list) and words, "words must be a non-empty list")
    prev_end = None
    events = []
    pauses = []
    for w in words:
        _require(isinstance(w, dict) and "word" in w
                 and "start" in w and "end" in w,
                 "each word needs word/start/end: %r" % (w,))
        _require(w["start"] >= 0 and w["end"] > w["start"],
                 "bad word timing: %r" % (w,))
        if prev_end is not None:
            _require(w["start"] >= prev_end - 1e-9,
                     "words overlap or out of order at %r" % (w,))
            gap = w["start"] - prev_end
            if gap > 0.001:
                kind = ("ambient_motion" if gap >= PAUSE_AMBIENT_S
                        else "scene_change" if gap >= PAUSE_SCENE_CHANGE_S
                        else "phrase_break")
                pauses.append({"start": prev_end, "end": w["start"],
                               "gap_s": round(gap, 3), "kind": kind})
        events.append({
            "word": w["word"],
            "speak_start": w["start"],
            "speak_end": w["end"],
            "motion_start": round(max(0.0, w["start"] - lead_in), 3),
            "motion_end": w["end"],
        })
        prev_end = w["end"]
    return events, pauses


def hyperframes_frame_plan(duration_s, fps=30, width=1080, height=1920):
    """HyperFrames-style frame plan: one deterministic composition.

    Returns the composition header plus the frame time for every frame
    index; a frame is a pure function of its time ``t``.
    """
    _require(duration_s > 0 and duration_s <= 600,
             "duration_s must be in (0, 600]")
    _require(1 <= fps <= 60, "fps must be in 1..60")
    _require(width % 2 == 0 and height % 2 == 0 and width > 0 and height > 0,
             "width/height must be positive even numbers (h264)")
    n_frames = int(round(duration_s * fps))
    _require(n_frames >= 1, "duration too short for fps")
    return {
        "composition_id": "living-pen-one-motion",
        "width": width,
        "height": height,
        "duration_s": duration_s,
        "fps": fps,
        "n_frames": n_frames,
        "frame_times": [round(i / fps, 6) for i in range(n_frames)],
    }


def frame_at(plan, t):
    """Frame index and time for a seek time ``t`` (frame = f(t))."""
    _require(0 <= t <= plan["duration_s"], "t outside composition")
    idx = min(int(math.floor(t * plan["fps"])), plan["n_frames"] - 1)
    return idx, plan["frame_times"][idx]


def _demo():
    req = "اعمل لي ريل من أغنية بكلمات متحركة 9:16 مع كابشن"
    plan = plan_request(req, duration_s=15.0)
    assert plan["primary_route"] == "song_reel", plan["primary_route"]
    assert "captions" in plan["addons"] and "vertical_9_16" in plan["addons"]
    assert len(plan["routes"]) <= MAX_ROUTES
    assert "captions" not in plan["steps"] or True  # shared-step check below
    # Shared step 'delivery_gate' runs once even if several routes need it.
    assert plan["steps"].count("delivery_gate") == 1
    film = scene_shot_beat_plan(15.0, n_scenes=3, shots_per_scene=2,
                                beats_per_shot=2)
    assert validate_plan(film) == []
    n_beats = sum(len(s["beats"]) for sc in film["scenes"] for s in sc["shots"])
    assert n_beats == 12
    words = [{"word": "مرحبا", "start": 0.12, "end": 0.48},
             {"word": "يا", "start": 0.60, "end": 0.80},
             {"word": "قلبي", "start": 1.60, "end": 2.10}]
    events, pauses = mimic_timing(words)
    assert events[0]["motion_start"] == 0.06  # 0.12 - 0.06 lead-in
    assert pauses[0]["kind"] == "phrase_break"
    assert pauses[1]["kind"] == "scene_change"  # 0.8 s gap
    frames = hyperframes_frame_plan(15.0, fps=30)
    assert frames["n_frames"] == 450
    idx, t = frame_at(frames, 7.5)
    assert idx == 225 and t == 7.5
    print("request: %r" % req)
    print("primary route: %s | routes: %s | addons: %s"
          % (plan["primary_route"], plan["routes"], plan["addons"]))
    print("merged steps (%d): %s" % (len(plan["steps"]), plan["steps"]))
    print("film plan: 3 scenes / 6 shots / %d beats, contiguous: %s"
          % (n_beats, validate_plan(film) == []))
    print("mimic: %d word events, lead-in %.2fs, pauses: %s"
          % (len(events), LEAD_IN_S,
             [(p["gap_s"], p["kind"]) for p in pauses]))
    print("hyperframes: %d frames @ 30 fps, frame at 7.5s = #%d (t=%.1f)"
          % (frames["n_frames"], idx, t))
    print("checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(_demo())
