"""Motion-style library for the Living Pen engine.

Re-implements the *ideas* of kosif-tool (``teach/repos/kosif-tool.md`` —
owner repo, **MIT**, Copyright (c) 2026 kosif199022-jpg) written from scratch, no code copied:
named motion styles as parameter sets (ease,
overshoot, settle), a style picker, and a validator. No code is copied
from the source repository; every style below is our own parameter
choice, written in our own words.

Ideas taken (lesson rules):
- rule 2: a style is a documented record — name, categories, motion
  rules written as numbers, and explicit prohibitions.
- rule 12/13: motion rules are numbers (angles, durations, easing), and
  the forbidden list is written out, not implied.
- rule 9: a frame is a pure function of time ``frame = f(t)`` with a
  fixed seed — so a style's easing curve is reproducible.
- rule 21: claim the lowest honest evidence badge — these styles are
  *parameter sets*, not footage of the referenced videos.

Related engine modules (not duplicated): ``shotcraft.py`` holds shot
recipes (camera moves per shot); ``motion_tracks.py`` samples a single
keyframe track. This module is the *style library*: named looks a
director picks by brief, each resolving to easing + overshoot + settle.

Run:  PYTHONPATH=engine python3 engine/tool_motion_styles.py
Output: a report line; exit 0.
"""
from __future__ import annotations

import math
import sys

EASES = ("linear", "ease_in_quad", "ease_out_cubic", "ease_in_out_cubic",
         "ease_out_back", "ease_out_quint", "smoothstep")


def _clamp01(t):
    if not isinstance(t, (int, float)) or isinstance(t, bool):
        raise ValueError("t must be a number, got %r" % (t,))
    return max(0.0, min(1.0, float(t)))


def linear(t):
    return _clamp01(t)


def ease_in_quad(t):
    t = _clamp01(t)
    return t * t


def ease_out_cubic(t):
    t = _clamp01(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_out_cubic(t):
    t = _clamp01(t)
    if t < 0.5:
        return 4.0 * t ** 3
    return 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0


def ease_out_back(t, overshoot=1.70158):
    """Overshoots the target, then settles back (spring-like entry)."""
    t = _clamp01(t)
    c1 = overshoot
    c3 = c1 + 1.0
    return 1.0 + c3 * (t - 1.0) ** 3 + c1 * (t - 1.0) ** 2


def ease_out_quint(t):
    t = _clamp01(t)
    return 1.0 - (1.0 - t) ** 5


def smoothstep(t):
    t = _clamp01(t)
    return t * t * (3.0 - 2.0 * t)


_EASE_FNS = {
    "linear": linear,
    "ease_in_quad": ease_in_quad,
    "ease_out_cubic": ease_out_cubic,
    "ease_in_out_cubic": ease_in_out_cubic,
    "ease_out_back": ease_out_back,
    "ease_out_quint": ease_out_quint,
    "smoothstep": smoothstep,
}

# Named motion styles. Each is a parameter set, not footage:
#   ease      — easing curve name (see EASES)
#   overshoot — 0.0 = no overshoot; > 0 adds a spring past the target
#   settle_ms — time to settle after the move (ms)
#   duration_scale — multiplier on the base move duration
#   max_tilt_deg — largest allowed tilt for the style
#   keywords  — Arabic + English, for the picker
#   forbidden — what the style must never do
STYLES = {
    "smooth_glide": {
        "name_ar": "انزلاق ناعم",
        "ease": "ease_in_out_cubic", "overshoot": 0.0, "settle_ms": 120,
        "duration_scale": 1.0, "max_tilt_deg": 5.0,
        "keywords": ("smooth", "glide", "calm", "ناعم", "هادئ", "انزلاق"),
        "forbidden": ("overshoot", "bounce", "flash"),
    },
    "spring_pop": {
        "name_ar": "قفزة نابضة",
        "ease": "ease_out_back", "overshoot": 0.35, "settle_ms": 400,
        "duration_scale": 0.8, "max_tilt_deg": 10.0,
        "keywords": ("pop", "spring", "bounce", "playful", "نابض", "قفزة",
                     "مرح"),
        "forbidden": ("slow fade", "static hold"),
    },
    "gentle_settle": {
        "name_ar": "هبوط هادئ",
        "ease": "ease_out_cubic", "overshoot": 0.0, "settle_ms": 600,
        "duration_scale": 1.25, "max_tilt_deg": 3.0,
        "keywords": ("gentle", "settle", "soft", "elegant", "هادئ",
                     "أنيق", "لطيف"),
        "forbidden": ("snap", "shake", "overshoot"),
    },
    "snappy_cut": {
        "name_ar": "قطع حاد",
        "ease": "ease_out_quint", "overshoot": 0.0, "settle_ms": 60,
        "duration_scale": 0.6, "max_tilt_deg": 0.0,
        "keywords": ("snappy", "fast", "cut", "sharp", "سريع", "حاد",
                     "قطع"),
        "forbidden": ("slow ease", "drift", "fade"),
    },
    "cinematic_drift": {
        "name_ar": "انجراف سينمائي",
        "ease": "smoothstep", "overshoot": 0.0, "settle_ms": 900,
        "duration_scale": 1.6, "max_tilt_deg": 2.0,
        "keywords": ("cinematic", "drift", "slow", "film", "سينمائي",
                     "بطيء", "فيلم"),
        "forbidden": ("jump cut", "bounce", "fast zoom"),
    },
    "bounce_in": {
        "name_ar": "دخول مرتد",
        "ease": "ease_out_back", "overshoot": 0.55, "settle_ms": 500,
        "duration_scale": 0.9, "max_tilt_deg": 8.0,
        "keywords": ("bounce", "enter", "fun", "مرتد", "دخول", "ممتع"),
        "forbidden": ("linear entry", "no motion"),
    },
    "soft_fade": {
        "name_ar": "تلاشٍ ناعم",
        "ease": "linear", "overshoot": 0.0, "settle_ms": 200,
        "duration_scale": 1.1, "max_tilt_deg": 0.0,
        "keywords": ("fade", "soft", "dissolve", "تلاشي", "ذوبان", "ناعم"),
        "forbidden": ("hard cut", "shake", "tilt"),
    },
}


def list_styles():
    return sorted(STYLES)


def get_style(name):
    if name not in STYLES:
        raise ValueError("unknown motion style %r; use one of %s"
                         % (name, sorted(STYLES)))
    return dict(STYLES[name])


def validate_style(name, style=None):
    """Check a style record is well-formed; returns a list of errors."""
    style = STYLES.get(name) if style is None else style
    errors = []
    if style is None:
        return ["unknown style %r" % (name,)]
    if style.get("ease") not in EASES:
        errors.append("ease %r not in %s" % (style.get("ease"), EASES))
    ov = style.get("overshoot")
    if not isinstance(ov, (int, float)) or ov < 0 or ov > 1:
        errors.append("overshoot must be a number in 0..1, got %r" % (ov,))
    sm = style.get("settle_ms")
    if not isinstance(sm, (int, float)) or sm < 0 or sm > 5000:
        errors.append("settle_ms must be in 0..5000, got %r" % (sm,))
    ds = style.get("duration_scale")
    if not isinstance(ds, (int, float)) or ds <= 0 or ds > 4:
        errors.append("duration_scale must be in (0, 4], got %r" % (ds,))
    tilt = style.get("max_tilt_deg")
    if not isinstance(tilt, (int, float)) or tilt < 0 or tilt > 45:
        errors.append("max_tilt_deg must be in 0..45, got %r" % (tilt,))
    if not style.get("keywords"):
        errors.append("style needs at least one keyword")
    if "ease_out_back" in str(style.get("ease")) and (ov or 0) <= 0:
        errors.append("ease_out_back needs overshoot > 0")
    return errors


def pick_style(brief, default="smooth_glide"):
    """Pick the best style for a brief by keyword evidence.

    Returns ``(name, evidence)``; ties break alphabetically so the
    pick is deterministic. The default wins when nothing matches.
    """
    if not isinstance(brief, str) or not brief.strip():
        raise ValueError("brief must be a non-empty string")
    # Normalise Arabic hamza forms so أ/إ/آ match bare ا in keywords.
    text = (brief.lower().replace("أ", "ا").replace("إ", "ا")
            .replace("آ", "ا"))
    scored = []
    for name, style in STYLES.items():
        hits = [k for k in style["keywords"]
                if k.lower().replace("أ", "ا") in text]
        scored.append((len(hits), name, hits))
    scored.sort(key=lambda s: (-s[0], s[1]))
    best_n, best_name, best_hits = scored[0]
    if best_n == 0:
        return default, []
    return best_name, best_hits


def apply_style(name, t, base_duration_s=1.0):
    """Eased progress of a move under a style at normalised time ``t``.

    Returns ``(progress, move_duration_s)``; progress may exceed 1.0
    while the overshoot is active, then settles back to 1.0.
    """
    style = get_style(name)
    fn = _EASE_FNS[style["ease"]]
    if style["ease"] == "ease_out_back":
        progress = fn(_clamp01(t), overshoot=1.0 + style["overshoot"] * 2.0)
    else:
        progress = fn(_clamp01(t))
    return progress, base_duration_s * style["duration_scale"]


def style_summary(name):
    s = dict(get_style(name))
    s["name"] = name
    return ("%(name)s [%(name_ar)s]: ease=%(ease)s overshoot=%(overshoot)s "
            "settle=%(settle_ms)sms duration x%(duration_scale)s "
            "tilt<=%(max_tilt_deg)s deg; forbidden: %(forbidden)s" % s)


def _demo():
    # Every style validates clean.
    for name in list_styles():
        errors = validate_style(name)
        assert errors == [], (name, errors)
    # Bad records are caught.
    bad = dict(get_style("smooth_glide"))
    bad["overshoot"] = 2.0
    assert validate_style("smooth_glide", bad)
    bad2 = dict(get_style("spring_pop"))
    bad2["ease"] = "no_such_ease"
    assert validate_style("spring_pop", bad2)
    # Picker: keyword evidence decides, deterministically.
    name, hits = pick_style("فيديو سينمائي بطيء وانجراف هادئ")
    assert name == "cinematic_drift", name
    name2, _ = pick_style("a fast snappy cut")
    assert name2 == "snappy_cut", name2
    name3, hits3 = pick_style("something with no matching words at all")
    assert name3 == "smooth_glide" and hits3 == []
    # Easing curves: endpoints exact, overshoot exceeds 1 mid-flight.
    p, d = apply_style("spring_pop", 0.0)
    assert abs(p) < 1e-9, p  # ease_out_back lands on 0 (float epsilon)
    p, d = apply_style("spring_pop", 1.0)
    assert abs(p - 1.0) < 1e-9
    mid = max(apply_style("spring_pop", t / 20.0)[0] for t in range(21))
    assert mid > 1.0, mid  # overshoot really overshoots
    assert apply_style("smooth_glide", 0.5)[0] == 0.5  # symmetric cubic
    assert apply_style("gentle_settle", 1.0, base_duration_s=2.0)[1] == 2.5
    print("styles (%d): %s" % (len(STYLES), ", ".join(list_styles())))
    for name in list_styles():
        print("  " + style_summary(name))
    print("picker: cinematic brief -> %s; snappy brief -> %s; "
          "no match -> %s (default)" % (
              pick_style("فيديو سينمائي بطيء")[0],
              pick_style("a fast snappy cut")[0],
              pick_style("zzz")[0]))
    print("spring_pop peak progress: %.3f (overshoot > 1.0)" % mid)
    print("checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(_demo())
