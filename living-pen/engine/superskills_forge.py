"""Planning and checking forge distilled from 100-superskills.

Source: kosif199022-jpg/100-superskills (public, MIT) — the eight
verified animation-direction adaptations: ``kinetic-typography-arabic``,
``character-animation-2d``, ``claude-animation-studio``,
``trend-animation-styles``, ``cinema-director-7layers``,
``storyboard-shotlist``, ``hyperframes-animation-studio`` and
``pro-video-editor-ffmpeg`` (see
``teach/repos/100-superskills-animation-direction.md`` and
``teach/repos/100-superskills-verification-eval.md``).

Written from scratch, no code copied. These are original planning and
checking functions that re-implement the *ideas* (the seven scene
layers, the body test, the 60/20/20 camera budget, duration growing
with distance, kinetic-typography timing at 2.5 words/second, the
ffmpeg delivery gate) as deterministic stdlib code. Nothing here runs
ffmpeg, renders video, or installs anything: it plans and validates.

Run:  PYTHONPATH=engine python3 engine/superskills_forge.py
"""

from __future__ import annotations

import math
import re

# --- constants distilled from the lesson rules ---------------------------

WORDS_PER_SECOND = 2.5          # narration speed (rule 29)
MAX_WORDS_PER_FRAME = 8         # no frame carries more than 8 words (rule 31)
MIN_SCENES_FILM = 4             # 4-7 scenes is a film; 10 is slides (rule 3)
MAX_SCENES_FILM = 7
CAMERA_BUDGET = (0.60, 0.20, 0.20)  # bodies/geometry, surface/light, camera (rule 8)
BASE_DURATION_S = 0.35          # duration grows with distance (rule 11)
DURATION_PER_PX_S = 0.00135
LUFS_TARGET = -14.0             # delivery audio (rule 32 / rule 18)
LUFS_TOLERANCE = 1.5
PEAK_DB_MAX = -1.0

SEVEN_LAYERS = (
    "identity", "world", "action_physics", "camera_lens",
    "lighting", "materials_atmosphere", "colour_story",
)

SHOT_TYPES = ("wide", "medium", "close_up", "extreme_close_up", "over_shoulder",
              "aerial", "tracking")

# Words that can never be a "body" in the body test (rule 6): the phrase
# itself, a mood, or a bare abstraction is not a body.
_NON_BODY_WORDS = {
    "word", "words", "text", "phrase", "feeling", "mood", "nostalgia",
    "sadness", "joy", "love", "hope", "الكلمة", "النص", "شعور", "حنين",
}


def _require_str(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("%s must be a non-empty string" % name)
    return value.strip()


def _require_number(value, name, lo=None, hi=None):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("%s must be a number" % name)
    value = float(value)
    if lo is not None and value < lo:
        raise ValueError("%s must be >= %s" % (name, lo))
    if hi is not None and value > hi:
        raise ValueError("%s must be <= %s" % (name, hi))
    return value


# --- 1. kinetic typography ------------------------------------------------

def kinetic_typography_plan(text, words_per_second=WORDS_PER_SECOND,
                            max_words_per_frame=MAX_WORDS_PER_FRAME):
    """Plan kinetic-typography timings for a narration line.

    Each word enters from a partial state and settles on one constant;
    words are grouped into frames of at most ``max_words_per_frame``
    words, each word lasting ``1 / words_per_second`` seconds.
    Returns a dict with per-word timings and per-frame groups.
    """
    text = _require_str(text, "text")
    wps = _require_number(words_per_second, "words_per_second", lo=0.1, hi=10.0)
    maxw = int(_require_number(max_words_per_frame, "max_words_per_frame",
                               lo=1, hi=20))
    words = text.split()
    if not words:
        raise ValueError("text must contain at least one word")
    per_word = 1.0 / wps
    timed = []
    for i, word in enumerate(words):
        timed.append({
            "word": word,
            "index": i,
            "start_s": round(i * per_word, 3),
            "end_s": round((i + 1) * per_word, 3),
            "enter_from": "partial",   # 40% opacity / raised / blurred, settles
            "settle_at": 0.6,          # blur gone at 60% of the move (rule 29)
        })
    frames = [timed[i:i + maxw] for i in range(0, len(timed), maxw)]
    return {
        "words": len(words),
        "words_per_second": wps,
        "total_s": round(len(words) * per_word, 3),
        "frames": [[w["word"] for w in f] for f in frames],
        "timed_words": timed,
        "frame_count": len(frames),
        "max_words_per_frame": max(len(f) for f in frames),
    }


# --- 2. seven-layer cinema director plan ----------------------------------

def seven_layer_plan(scene):
    """Validate a scene written in the seven layers (rule 20).

    ``scene`` maps layer name -> non-empty text. Returns a dict with
    ``complete`` (bool), ``missing`` layers and the layer count.
    """
    if not isinstance(scene, dict):
        raise ValueError("scene must be a dict of layer name -> text")
    missing = []
    for layer in SEVEN_LAYERS:
        value = scene.get(layer)
        if not isinstance(value, str) or not value.strip():
            missing.append(layer)
    return {
        "layers_present": len(SEVEN_LAYERS) - len(missing),
        "layers_total": len(SEVEN_LAYERS),
        "missing": missing,
        "complete": not missing,
    }


# --- 3. storyboard / shotlist builder --------------------------------------

def body_test(beat):
    """The body test (rule 6): every beat needs a named body doing a
    named action on a named surface. The word itself is not a body.

    ``beat`` is a dict with ``line``, ``body``, ``action``, ``surface``.
    Returns ``{"passes": bool, "problems": [...]}``.
    """
    if not isinstance(beat, dict):
        raise ValueError("beat must be a dict")
    problems = []
    for key in ("line", "body", "action", "surface"):
        value = beat.get(key)
        if not isinstance(value, str) or not value.strip():
            problems.append("missing %s" % key)
    if problems:
        return {"passes": False, "problems": problems}
    body = beat["body"].strip().lower()
    line = beat["line"].strip().lower()
    if body in _NON_BODY_WORDS or body == line:
        problems.append("body is the phrase itself, not a body: %r" % beat["body"])
    if len(beat["action"].split()) > 4:
        problems.append("action must be a single named action")
    return {"passes": not problems, "problems": problems}


def storyboard_shotlist(scenes):
    """Build a shotlist from scene beats and apply the scene-count gate.

    Each scene: ``{"sentence": one-sentence physical event,
    "duration_s": float, "shot": one of SHOT_TYPES (default "medium")}``.
    4-7 scenes is a film; more is a slide deck (rule 3). Each scene
    sentence must name a physical event (checked loosely: at least
    three words and a verb-like token is not enforced — the caller
    supplies the body test per beat separately).
    """
    if not isinstance(scenes, (list, tuple)) or not scenes:
        raise ValueError("scenes must be a non-empty list")
    shots = []
    problems = []
    if len(scenes) < MIN_SCENES_FILM:
        problems.append("only %d scenes: below the %d-scene film minimum"
                        % (len(scenes), MIN_SCENES_FILM))
    if len(scenes) > MAX_SCENES_FILM:
        problems.append("%d scenes: above the %d-scene film maximum — "
                        "merge or cut" % (len(scenes), MAX_SCENES_FILM))
    total = 0.0
    for i, scene in enumerate(scenes, 1):
        if not isinstance(scene, dict):
            raise ValueError("scene %d must be a dict" % i)
        sentence = _require_str(scene.get("sentence", ""), "scene sentence")
        if len(sentence.split()) < 3:
            problems.append("scene %d: sentence names no event" % i)
        duration = _require_number(scene.get("duration_s", 0),
                                   "scene duration_s", lo=0.1, hi=120.0)
        shot = scene.get("shot", "medium")
        if shot not in SHOT_TYPES:
            raise ValueError("scene %d: unknown shot type %r" % (i, shot))
        total += duration
        shots.append({
            "shot_no": i, "sentence": sentence, "shot": shot,
            "duration_s": round(duration, 3),
            "start_s": round(total - duration, 3),
            "end_s": round(total, 3),
        })
    return {
        "shots": shots,
        "scene_count": len(scenes),
        "total_s": round(total, 3),
        "is_film": MIN_SCENES_FILM <= len(scenes) <= MAX_SCENES_FILM,
        "problems": problems,
    }


# --- 4. hyperframes motion planner -----------------------------------------

def dur_for(distance_px):
    """Duration grows with distance (rule 11): 0.35s + 1.35ms per px."""
    d = _require_number(distance_px, "distance_px", lo=0)
    return round(BASE_DURATION_S + DURATION_PER_PX_S * d, 3)


def camera_budget_check(bodies=0.60, surface_light=0.20, camera=0.20):
    """Check the 60/20/20 camera budget (rule 8): shares must sum to 1
    and no share may exceed its budget by more than 0.05."""
    shares = (bodies, surface_light, camera)
    for name, value in zip(("bodies", "surface_light", "camera"), shares):
        _require_number(value, name, lo=0.0, hi=1.0)
    problems = []
    if abs(sum(shares) - 1.0) > 1e-9:
        problems.append("budget shares must sum to 1.0, got %.3f" % sum(shares))
    for name, value, budget in zip(("bodies", "surface_light", "camera"),
                                   shares, CAMERA_BUDGET):
        if value > budget + 0.05:
            problems.append("%s share %.2f exceeds budget %.2f"
                            % (name, value, budget))
    return {"shares": shares, "passes": not problems, "problems": problems}


def spring_settle_time(stiffness=170.0, damping=26.0, target=1.0,
                       tolerance=0.01, dt=0.001, max_t=5.0):
    """Critically-damped-ish spring settle time (rule 10): integrate a
    mass-spring-damper from 0 towards ``target`` and report when it
    stays within ``tolerance``. Pure function of time, deterministic.
    """
    k = _require_number(stiffness, "stiffness", lo=1.0)
    c = _require_number(damping, "damping", lo=0.0)
    target = _require_number(target, "target")
    x, v = 0.0, 0.0
    t = 0.0
    overshoot = 0.0
    while t < max_t:
        a = k * (target - x) - c * v
        v += a * dt
        x += v * dt
        t += dt
        overshoot = max(overshoot, (x - target) / abs(target) if target else 0.0)
        if abs(x - target) <= tolerance * abs(target) and abs(v) <= tolerance:
            return {"settle_s": round(t, 3), "overshoot": round(overshoot, 4),
                    "settled": True}
    return {"settle_s": None, "overshoot": round(overshoot, 4), "settled": False}


# --- 5. ffmpeg edit-plan checker -------------------------------------------

def ffmpeg_edit_plan_check(plan):
    """Validate a pro-video-editor delivery plan (rule 32 gate).

    ``plan``: ``{"codec": "libx264", "pix_fmt": "yuv420p",
    "lufs": -14.0, "peak_db": -1.5, "black_frames": 0,
    "frozen_frames": 0, "duration_s": float}``. Returns pass/fail with
    a list of gate problems. This checks the plan only; it never runs
    ffmpeg.
    """
    if not isinstance(plan, dict):
        raise ValueError("plan must be a dict")
    problems = []
    if plan.get("codec") not in ("libx264", "h264"):
        problems.append("codec must be H.264 (libx264), got %r"
                        % (plan.get("codec"),))
    if plan.get("pix_fmt") != "yuv420p":
        problems.append("pix_fmt must be yuv420p, got %r" % (plan.get("pix_fmt"),))
    lufs = plan.get("lufs")
    if lufs is None:
        problems.append("lufs missing")
    else:
        lufs = _require_number(lufs, "lufs", lo=-70.0, hi=0.0)
        if abs(lufs - LUFS_TARGET) > LUFS_TOLERANCE:
            problems.append("loudness %.1f LUFS outside %.1f +/- %.1f"
                            % (lufs, LUFS_TARGET, LUFS_TOLERANCE))
    peak = plan.get("peak_db")
    if peak is None:
        problems.append("peak_db missing")
    else:
        peak = _require_number(peak, "peak_db", lo=-70.0, hi=0.0)
        if peak > PEAK_DB_MAX:
            problems.append("true peak %.1f dB above %.1f dB ceiling"
                            % (peak, PEAK_DB_MAX))
    for key in ("black_frames", "frozen_frames"):
        value = plan.get(key, 0)
        if not isinstance(value, int) or isinstance(value, bool) or value < 0:
            raise ValueError("%s must be a non-negative int" % key)
        if value:
            problems.append("%d %s present" % (value, key.replace("_", " ")))
    _require_number(plan.get("duration_s", 0), "duration_s", lo=0.1)
    return {"passes": not problems, "problems": problems,
            "deliverable": "MP4 + source + contact sheet + measurement report"}


# --- demo ------------------------------------------------------------------

def _demo():
    checks = []

    typo = kinetic_typography_plan("الفتاة تسقط الكرة ويلتقطها الفتى")
    checks.append(("kinetic typography: %d words, %.2fs, %d frames, "
                   "max %d words/frame"
                   % (typo["words"], typo["total_s"], typo["frame_count"],
                      typo["max_words_per_frame"]),
                   typo["max_words_per_frame"] <= MAX_WORDS_PER_FRAME
                   and abs(typo["total_s"] - 5 / WORDS_PER_SECOND) < 1e-9))

    full = {layer: "x" for layer in SEVEN_LAYERS}
    thin = dict(full)
    del thin["lighting"]
    del thin["colour_story"]
    checks.append(("7 layers: full passes, 5-layer misses %s"
                   % seven_layer_plan(thin)["missing"],
                   seven_layer_plan(full)["complete"]
                   and seven_layer_plan(thin)["missing"]
                   == ["lighting", "colour_story"]))

    good_beat = {"line": "الكرة تسقط", "body": "الفتاة",
                 "action": "تسقط", "surface": "الأرض"}
    bad_beat = {"line": "الكرة تسقط", "body": "الكلمة",
                "action": "تسقط", "surface": "الأرض"}
    checks.append(("body test: real beat passes, word-as-body fails",
                   body_test(good_beat)["passes"]
                   and not body_test(bad_beat)["passes"]))

    scenes = [
        {"sentence": "الفتاة تسقط الكرة على الأرض", "duration_s": 1.5,
         "shot": "wide"},
        {"sentence": "الكرة تتدحرج نحو الفتى", "duration_s": 1.5,
         "shot": "tracking"},
        {"sentence": "الفتى يلتقط الكرة بيده", "duration_s": 2.0,
         "shot": "close_up"},
        {"sentence": "الفتى يرمي الكرة عائدا", "duration_s": 2.0,
         "shot": "medium"},
        {"sentence": "الفتاة تمسك الكرة وتبتسم", "duration_s": 1.5,
         "shot": "close_up"},
        {"sentence": "الاثنان يمشيان معا نحو البيت", "duration_s": 1.5,
         "shot": "wide"},
    ]
    board = storyboard_shotlist(scenes)
    checks.append(("storyboard: %d scenes, %.1fs total, is_film=%s"
                   % (board["scene_count"], board["total_s"],
                      board["is_film"]),
                   board["is_film"] and not board["problems"]
                   and abs(board["total_s"] - 10.0) < 1e-9))

    checks.append(("dur_for: 100px -> %.3fs, 800px -> %.3fs"
                   % (dur_for(100), dur_for(800)),
                   abs(dur_for(100) - 0.485) < 1e-9
                   and abs(dur_for(800) - 1.430) < 1e-9))
    checks.append(("camera budget 60/20/20 passes; 50/10/40 fails",
                   camera_budget_check()["passes"]
                   and not camera_budget_check(0.50, 0.10, 0.40)["passes"]))

    spring = spring_settle_time()
    checks.append(("spring settles in %.3fs, overshoot %.3f"
                   % (spring["settle_s"], spring["overshoot"]),
                   spring["settled"] and spring["overshoot"] <= 0.03))

    good_plan = {"codec": "libx264", "pix_fmt": "yuv420p", "lufs": -14.0,
                 "peak_db": -1.5, "black_frames": 0, "frozen_frames": 0,
                 "duration_s": 10.0}
    bad_plan = dict(good_plan, lufs=-9.0, peak_db=-0.2, black_frames=3)
    gate = ffmpeg_edit_plan_check(good_plan)
    gate_bad = ffmpeg_edit_plan_check(bad_plan)
    checks.append(("ffmpeg gate: good plan passes, bad plan lists %d problems"
                   % len(gate_bad["problems"]),
                   gate["passes"] and len(gate_bad["problems"]) == 3))

    passed = 0
    for label, ok in checks:
        print("%s: %s" % (label, "PASS" if ok else "FAIL"))
        passed += bool(ok)
    print("RESULT: %d/%d checks passed" % (passed, len(checks)))
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(_demo())
