"""Living Pen -- film_painting_reveal: the painting-reveal cluster.

Extracted from film_pipeline.py 2026-12-10 (dev-10min run 2 of the
next cycle): a deterministic painting that draws itself -- the
reveal plan, the frame draw, the frame hash and the MP4 render.
The small shared helpers the cluster needs travel with it through
the film_word_timeline import: the JSON-number and colour guards,
the smoothstep easing, the cached DejaVu fonts, the caption wrap
and the reel caption chip, plus the frame-hash helper and the
reel-output guard. film_pipeline re-exports everything here, so
``from film_pipeline import painting_reveal_plan`` style imports
keep working.
"""

from __future__ import annotations

from film_word_timeline import (_CEL_INK, _CEL_SAFE,
                                _anatomy_wrap_caption, _cached_font,
                                _cached_font_bold,
                                _draw_reel_captions_chip,
                                _frame_sha256, _scene_json_colour,
                                _scene_json_number, _smoothstep,
                                _validate_reel_output)

__all__ = [
    "painting_reveal_plan",
    "draw_painting_reveal_frame",
    "painting_reveal_frame_hash",
    "render_painting_reveal_reel",
]

# Painting reveal (framewright painting mode)
#
# Model only (smwbev/framewright, MIT, 2026-12-06 — nothing
# cloned, installed or copied; the Pen stays Pillow/NumPy/
# ffmpeg): the painting mode of a deterministic short-video
# skill — a pencil drawing appears in growing islands
# top-first, oil colour rises from the bottom, the pencil
# lines dissolve, the painting comes alive, and the camera
# pushes in.  Re-built from scratch in 2D: the painting is
# a set of pencil strokes, colour washes and living shapes
# on a paper canvas, timed to narration lines, every frame
# a pure function of (plan, t).
# ---------------------------------------------------------------------------

_PR_LOOKS = {
    "paper": {"paper": (250, 244, 230), "grain": (212, 202, 184),
              "pencil": (58, 52, 48), "ink": (40, 34, 30),
              "gold": (176, 124, 24), "dim": (120, 110, 96)},
    "canvas": {"paper": (238, 228, 205), "grain": (200, 186, 158),
               "pencil": (52, 46, 40), "ink": (36, 30, 26),
               "gold": (168, 116, 20), "dim": (112, 102, 86)},
    "night": {"paper": (38, 42, 54), "grain": (58, 64, 80),
              "pencil": (210, 204, 190), "ink": (232, 226, 212),
              "gold": (224, 178, 80), "dim": (140, 144, 158)},
}
_PR_WASH_KINDS = ("rect", "ellipse", "polygon")
_PR_LIVING_KINDS = ("sway", "shimmer", "drift")




def _pr_shape_bbox(shape):
    """(x0, y0, x1, y1) of a wash/living shape."""
    if shape["kind"] in ("rect", "ellipse"):
        x0, y0, x1, y1 = shape["rect"]
        return (float(x0), float(y0), float(x1), float(y1))
    pts = shape["points"]
    xs = [float(p[0]) for p in pts]
    ys = [float(p[1]) for p in pts]
    return (min(xs), min(ys), max(xs), max(ys))


def _pr_draw_shape(draw, shape, fill):
    """Draw one wash/living shape with an RGBA fill."""
    kind = shape["kind"]
    if kind == "rect":
        draw.rectangle([float(v) for v in shape["rect"]],
                       fill=fill)
    elif kind == "ellipse":
        draw.ellipse([float(v) for v in shape["rect"]],
                     fill=fill)
    else:
        draw.polygon([(float(p[0]), float(p[1]))
                      for p in shape["points"]], fill=fill)


def _pr_polyline_length(points):
    """Arc length of a polyline of (x, y) points."""
    import math

    total = 0.0
    for a, b in zip(points, points[1:]):
        total += math.hypot(float(b[0]) - float(a[0]),
                            float(b[1]) - float(a[1]))
    return total


def _pr_partial_points(points, frac):
    """The first ``frac`` of a polyline, by arc length.

    A stroke draws itself along its own length, so a half
    drawn stroke is the first half of its line, not a faded
    whole line.
    """
    import math

    if frac <= 0.0:
        return [tuple(points[0])]
    if frac >= 1.0:
        return [tuple(p) for p in points]
    target = frac * _pr_polyline_length(points)
    out = [tuple(points[0])]
    walked = 0.0
    for a, b in zip(points, points[1:]):
        seg = math.hypot(float(b[0]) - float(a[0]),
                         float(b[1]) - float(a[1]))
        if seg <= 0:
            continue
        if walked + seg >= target:
            u = (target - walked) / seg
            out.append((float(a[0])
                        + u * (float(b[0]) - float(a[0])),
                        float(a[1])
                        + u * (float(b[1]) - float(a[1]))))
            return out
        walked += seg
        out.append(tuple(b))
    return out


def _pr_validate_shape(shape, stag, width, height, errors):
    """Validate a wash/living shape; returns a resolved copy.

    A shape is ``{"kind": "rect"|"ellipse", "rect": [x0, y0,
    x1, y1], "fill": colour}`` or ``{"kind": "polygon",
    "points": [[x, y], ...], "fill": colour}``.  Returns
    ``None`` (with ``errors`` appended) when it is not one.
    """
    if not isinstance(shape, dict):
        errors.append(stag + " must be a dict")
        return None
    kind = shape.get("kind")
    if kind not in _PR_WASH_KINDS:
        errors.append(stag + " kind " + repr(kind)
                      + " must be one of "
                      + ", ".join(_PR_WASH_KINDS))
        return None
    resolved = {"kind": kind}
    if kind in ("rect", "ellipse"):
        rect = shape.get("rect")
        if not isinstance(rect, (list, tuple)) \
                or len(rect) != 4:
            errors.append(stag + " needs a rect "
                          "[x0, y0, x1, y1]")
            return None
        vals = []
        for v in rect:
            if not _scene_json_number(v):
                errors.append(stag + " rect must hold "
                              "numbers")
                return None
            vals.append(float(v))
        if not vals[0] < vals[2] and vals[1] < vals[3]:
            errors.append(stag + " rect must satisfy "
                          "x0 < x1 and y0 < y1")
            return None
        if vals[0] < 0 or vals[1] < 0 \
                or vals[2] > width or vals[3] > height:
            errors.append(stag + " rect must sit inside "
                          "the canvas")
            return None
        resolved["rect"] = [round(v, 3) for v in vals]
    else:
        pts_in = shape.get("points")
        if not isinstance(pts_in, (list, tuple)) \
                or len(pts_in) < 3:
            errors.append(stag + " polygon needs at "
                          "least 3 points")
            return None
        pts = []
        for pi, pt in enumerate(pts_in):
            if not isinstance(pt, (list, tuple)) \
                    or len(pt) != 2 \
                    or not _scene_json_number(pt[0]) \
                    or not _scene_json_number(pt[1]):
                errors.append(stag + " point " + str(pi)
                              + " must be [x, y] numbers")
                return None
            if not 0 <= float(pt[0]) <= width \
                    or not 0 <= float(pt[1]) <= height:
                errors.append(stag + " point " + str(pi)
                              + " must sit inside the "
                              "canvas")
                return None
            pts.append([round(float(pt[0]), 3),
                        round(float(pt[1]), 3)])
        resolved["points"] = pts
    fill = _scene_json_colour(shape.get("fill"))
    if fill is None:
        errors.append(stag + " fill must be a colour")
        return None
    resolved["fill"] = [int(c) for c in fill]
    return resolved


def painting_reveal_plan(painting, title="A morning in the hills",
                         look="paper", duration_s=None, fps=24,
                         width=540, height=960, seed=7,
                         min_pace_wps=1.5, max_pace_wps=5.0,
                         cover_s=1.0, tail_s=0.45, max_lines=12,
                         pencil_frac=0.35, colour_frac=0.35,
                         dissolve_frac=0.15, zoom_end=1.12):
    """Plan a framewright-style painting-reveal reel.

    The smwbev/framewright painting mode (MIT -- studied
    2026-12-07, model only, no code copied): a pencil
    drawing appears in growing islands top-first, oil colour
    rises from the bottom, the pencil lines dissolve, the
    painting comes alive, and the camera pushes in.

    ``painting`` is a dict with ``lines`` (each ``{"text":
    "..."}`` -- the narration, timed by the plan), ``strokes``
    (pencil strokes: ``{"points": [[x, y], ...], "width":
    px}`` in canvas pixels), ``washes`` (colour washes:
    ``{"kind": "rect"|"ellipse"|"polygon", ...geometry...,
    "fill": colour, "order": int}``) and optional ``living``
    (shapes that move once the painting is alive: ``{"kind":
    "sway"|"shimmer"|"drift", ...shape..., "amplitude": px,
    "period_s": s}``).

    The story runs [cover_s, duration_s - tail_s] in four
    phases: pencil (``pencil_frac`` of the story), colour
    (``colour_frac``), dissolve (``dissolve_frac``) and
    living (the rest). Strokes reveal top-first, one island
    after another, each drawing itself along its own length;
    washes rise bottom to top, staggered by ``order``; pencil
    dissolves top-first; living shapes sway, shimmer or drift
    as pure functions of t while the camera pushes in from
    1.0x to ``zoom_end``. Lines tile the story with hard
    cuts at one even pace (1.5..5.0 words/s); captions sit on
    the top paper margin (y 0.05..0.13), wrapped into at most
    two lines. Returns ``{"ok": True, "fingerprint": ...}``
    or ``{"ok": False, "errors": [...]}``.
    """
    import hashlib
    import json
    import math

    errors = []
    plan = {"ok": False, "errors": errors, "local_only": True,
            "paid_routes": False, "network_routes": False}
    if not isinstance(fps, int) or isinstance(fps, bool) \
            or not 12 <= fps <= 60:
        errors.append("fps must be an integer 12..60")
        return plan
    if not isinstance(width, int) or isinstance(width, bool) \
            or not 270 <= width <= 1080:
        errors.append("width must be an integer 270..1080")
        return plan
    if not isinstance(height, int) or isinstance(height, bool) \
            or not 480 <= height <= 1920:
        errors.append("height must be an integer 480..1920")
        return plan
    if not _scene_json_number(duration_s) \
            or float(duration_s) <= 0:
        errors.append("duration_s must be a positive number")
        return plan
    duration_s = float(duration_s)
    if not isinstance(seed, int) or isinstance(seed, bool):
        errors.append("seed must be an integer")
        return plan
    if not _scene_json_number(min_pace_wps) \
            or not 0.5 <= float(min_pace_wps) <= 10.0:
        errors.append("min_pace_wps must be a number "
                      "0.50..10.00")
        return plan
    if not _scene_json_number(max_pace_wps) \
            or not float(min_pace_wps) <= float(max_pace_wps) \
            <= 10.0:
        errors.append("max_pace_wps must be a number "
                      ">= min_pace_wps and <= 10.00")
        return plan
    min_pace_wps = float(min_pace_wps)
    max_pace_wps = float(max_pace_wps)
    if not _scene_json_number(cover_s) \
            or not 0.0 <= float(cover_s) <= 2.0:
        errors.append("cover_s must be a number 0.00..2.00")
        return plan
    cover_s = float(cover_s)
    if not _scene_json_number(tail_s) \
            or not 0.0 <= float(tail_s) <= 1.0:
        errors.append("tail_s must be a number 0.00..1.00")
        return plan
    tail_s = float(tail_s)
    if cover_s + tail_s >= duration_s:
        errors.append("cover + tail must leave time for "
                      "the lines")
        return plan
    if not isinstance(title, str) or not title.strip():
        errors.append("title must be a non-empty string")
        return plan
    title = " ".join(title.split())
    if look not in _PR_LOOKS:
        errors.append("look " + repr(look) + " must be one of "
                      + ", ".join(sorted(_PR_LOOKS)))
        return plan
    if not isinstance(max_lines, int) \
            or isinstance(max_lines, bool) \
            or not 1 <= max_lines <= 40:
        errors.append("max_lines must be an integer 1..40")
        return plan
    for fname, fval in (("pencil_frac", pencil_frac),
                        ("colour_frac", colour_frac),
                        ("dissolve_frac", dissolve_frac)):
        if not _scene_json_number(fval) \
                or not 0.05 <= float(fval) <= 0.8:
            errors.append(fname + " must be a number "
                          "0.05..0.80")
            return plan
    pencil_frac = float(pencil_frac)
    colour_frac = float(colour_frac)
    dissolve_frac = float(dissolve_frac)
    if pencil_frac + colour_frac + dissolve_frac > 0.95:
        errors.append("pencil + colour + dissolve fractions "
                      "must leave at least 0.05 of the story "
                      "for the living phase")
        return plan
    if not _scene_json_number(zoom_end) \
            or not 1.0 <= float(zoom_end) <= 1.3:
        errors.append("zoom_end must be a number 1.00..1.30")
        return plan
    zoom_end = float(zoom_end)
    if not isinstance(painting, dict):
        errors.append("painting must be a dict")
        return plan
    try:
        painting_in = json.loads(json.dumps(painting))
    except (TypeError, ValueError):
        errors.append("painting must be JSON-serialisable")
        return plan
    story = duration_s - cover_s - tail_s
    # ---- strokes: pencil islands, top-first -----------------
    strokes_in = painting.get("strokes")
    if not isinstance(strokes_in, (list, tuple)) \
            or not strokes_in:
        errors.append("painting.strokes must be a non-empty "
                      "list")
        return plan
    resolved_strokes = []
    for si, stroke in enumerate(strokes_in):
        stag = "stroke " + str(si)
        if not isinstance(stroke, dict):
            errors.append(stag + " must be a dict")
            return plan
        pts_in = stroke.get("points")
        if not isinstance(pts_in, (list, tuple)) \
                or len(pts_in) < 2:
            errors.append(stag + " needs at least 2 points")
            return plan
        pts = []
        for pi, pt in enumerate(pts_in):
            if not isinstance(pt, (list, tuple)) \
                    or len(pt) != 2 \
                    or not _scene_json_number(pt[0]) \
                    or not _scene_json_number(pt[1]):
                errors.append(stag + " point " + str(pi)
                              + " must be [x, y] numbers")
                return plan
            if not 0 <= float(pt[0]) <= width \
                    or not 0 <= float(pt[1]) <= height:
                errors.append(stag + " point " + str(pi)
                              + " must sit inside the "
                              "canvas")
                return plan
            pts.append([round(float(pt[0]), 3),
                        round(float(pt[1]), 3)])
        sw = stroke.get("width", 2)
        if not _scene_json_number(sw) \
                or not 1.0 <= float(sw) <= 12.0:
            errors.append(stag + " width must be a number "
                          "1..12")
            return plan
        top = min(p[1] for p in pts)
        left = min(p[0] for p in pts)
        resolved_strokes.append(
            {"index": si, "points": pts, "width": float(sw),
             "top": top, "left": left,
             "length": round(_pr_polyline_length(pts), 3)})
    resolved_strokes.sort(key=lambda s: (s["top"], s["left"],
                                         s["index"]))
    pencil_start = cover_s
    pencil_dur = pencil_frac * story
    dissolve_start = cover_s + (pencil_frac + colour_frac) \
        * story
    dissolve_dur = dissolve_frac * story
    n_strokes = len(resolved_strokes)
    for rank, stroke in enumerate(resolved_strokes):
        stroke["reveal_t0"] = round(
            pencil_start + rank / n_strokes * pencil_dur, 6)
        stroke["reveal_t1"] = round(
            pencil_start + (rank + 1) / n_strokes * pencil_dur,
            6)
        stroke["dissolve_t0"] = round(
            dissolve_start + rank / n_strokes * dissolve_dur,
            6)
        stroke["dissolve_t1"] = round(
            dissolve_start + (rank + 1) / n_strokes
            * dissolve_dur, 6)
    # ---- washes: oil colour rising from the bottom ----------
    washes_in = painting.get("washes")
    if not isinstance(washes_in, (list, tuple)) \
            or not washes_in:
        errors.append("painting.washes must be a non-empty "
                      "list")
        return plan
    resolved_washes = []
    for wi, wash in enumerate(washes_in):
        wtag = "wash " + str(wi)
        if not isinstance(wash, dict):
            errors.append(wtag + " must be a dict")
            return plan
        shape = _pr_validate_shape(wash, wtag, width, height,
                                   errors)
        if shape is None:
            return plan
        order = wash.get("order", 0)
        if not isinstance(order, int) \
                or isinstance(order, bool):
            errors.append(wtag + " order must be an integer")
            return plan
        shape["order"] = order
        shape["index"] = wi
        shape["bbox"] = [round(v, 3) for v in
                         _pr_shape_bbox(shape)]
        resolved_washes.append(shape)
    resolved_washes.sort(key=lambda w: (w["order"],
                                        w["index"]))
    colour_start = cover_s + pencil_frac * story
    colour_dur = colour_frac * story
    n_washes = len(resolved_washes)
    for rank, wash in enumerate(resolved_washes):
        wash["rise_t0"] = round(
            colour_start + rank / n_washes * colour_dur * 0.5,
            6)
        wash["rise_t1"] = round(
            wash["rise_t0"] + colour_dur * 0.5, 6)
    # ---- living: shapes that move once the painting wakes ---
    living_in = painting.get("living", [])
    if not isinstance(living_in, (list, tuple)):
        errors.append("painting.living must be a list")
        return plan
    resolved_living = []
    for li, live in enumerate(living_in):
        ltag = "living " + str(li)
        if not isinstance(live, dict):
            errors.append(ltag + " must be a dict")
            return plan
        kind = live.get("kind")
        if kind not in _PR_LIVING_KINDS:
            errors.append(ltag + " kind " + repr(kind)
                          + " must be one of "
                          + ", ".join(_PR_LIVING_KINDS))
            return plan
        shape = _pr_validate_shape(live.get("shape"), ltag,
                                   width, height, errors)
        if shape is None:
            return plan
        amp = live.get("amplitude", 4.0)
        if not _scene_json_number(amp) \
                or not 0.0 <= float(amp) <= 40.0:
            errors.append(ltag + " amplitude must be a "
                          "number 0..40")
            return plan
        period = live.get("period_s", 2.0)
        if not _scene_json_number(period) \
                or not 0.5 <= float(period) <= 8.0:
            errors.append(ltag + " period_s must be a "
                          "number 0.50..8.00")
            return plan
        resolved_living.append(
            {"kind": kind, "shape": shape,
             "amplitude": float(amp),
             "period_s": float(period),
             # Golden-angle phase spacing: each living shape
             # moves on its own beat, deterministically.
             "phase": round((li * 2.399963) % (2.0 * math.pi),
                            6),
             "index": li})
    # ---- lines: one even pace tiles the story --------------
    lines_in = painting.get("lines")
    if not isinstance(lines_in, (list, tuple)) \
            or not lines_in:
        errors.append("painting.lines must be a non-empty "
                      "list")
        return plan
    if len(lines_in) > max_lines:
        errors.append(str(len(lines_in)) + " lines over "
                      "max_lines " + str(max_lines))
        return plan
    texts = []
    for li, line in enumerate(lines_in):
        ltag = "line " + str(li)
        if not isinstance(line, dict):
            errors.append(ltag + " must be a dict")
            return plan
        text = line.get("text")
        if not isinstance(text, str) or not text.strip():
            errors.append(ltag + " needs non-empty spoken "
                          "text")
            return plan
        texts.append(" ".join(text.split()))
    total_words = sum(len(t.split()) for t in texts)
    pace = total_words / story
    if pace < min_pace_wps - 1e-9 \
            or pace > max_pace_wps + 1e-9:
        errors.append("lines speak at "
                      + str(round(pace, 2))
                      + " words/s over the story, outside "
                      + str(min_pace_wps) + ".."
                      + str(max_pace_wps)
                      + " -- shorten the lines or lengthen "
                      "the film")
        return plan
    cap_size = max(16, round(height * 0.027))
    cap_font = _cached_font_bold(cap_size, bold=True)
    shots = []
    cursor = cover_s
    for li, text in enumerate(texts):
        words = text.split()
        t0 = cursor
        t1 = t0 + len(words) / pace
        word_times = []
        for wi, word in enumerate(words):
            word_times.append(
                {"word": word,
                 "t0": round(t0 + wi / pace, 6),
                 "t1": round(t0 + (wi + 1) / pace, 6)})
        cap = {"x": 0.5, "y": 0.10,
               "x_px": int(round(0.5 * width)),
               "y_px": int(round(0.10 * height))}
        cap_lines = _anatomy_wrap_caption(
            word_times, cap_font, int(width * 0.86))
        if len(cap_lines) > 2:
            errors.append("line " + str(li)
                          + " caption needs "
                          + str(len(cap_lines))
                          + " lines at this size -- shorten "
                          "the spoken line")
            return plan
        cap_line_h = int(cap_size * 1.3)
        cap_top = cap["y_px"] \
            - (len(cap_lines) - 1) * cap_line_h / 2.0 \
            - cap_size * 0.8
        cap_bottom = cap["y_px"] \
            + (len(cap_lines) - 1) * cap_line_h / 2.0 \
            + cap_size * 0.25
        if cap_top < 0.02 * height \
                or cap_bottom > 0.16 * height:
            errors.append("line " + str(li)
                          + " caption block would leave the "
                          "top paper margin")
            return plan
        shots.append({"line_index": li, "text": text,
                      "t0": round(t0, 6), "t1": round(t1, 6),
                      "word_times": word_times,
                      "caption": cap,
                      "caption_lines": [[a, b]
                                        for (a, b) in
                                        cap_lines]})
        cursor = t1
    phases = {
        "pencil": [round(pencil_start, 6),
                   round(pencil_start + pencil_dur, 6)],
        "colour": [round(colour_start, 6),
                   round(colour_start + colour_dur, 6)],
        "dissolve": [round(dissolve_start, 6),
                     round(dissolve_start + dissolve_dur, 6)],
        "living": [round(dissolve_start + dissolve_dur, 6),
                   round(duration_s - tail_s, 6)],
    }
    plan.update({
        "ok": True, "look": look, "title": title,
        "duration_s": duration_s, "fps": fps,
        "width": width, "height": height, "seed": seed,
        "min_pace_wps": min_pace_wps,
        "max_pace_wps": max_pace_wps,
        "cover_s": cover_s, "tail_s": tail_s,
        "max_lines": max_lines,
        "pencil_frac": pencil_frac,
        "colour_frac": colour_frac,
        "dissolve_frac": dissolve_frac,
        "zoom_end": zoom_end,
        "painting_in": painting_in,
        "phases": phases, "pace_wps": round(pace, 6),
        "shots": shots, "strokes": resolved_strokes,
        "washes": resolved_washes,
        "living": resolved_living,
        "shot_count": len(shots),
        "line_count": len(shots),
        "stroke_count": len(resolved_strokes),
        "wash_count": len(resolved_washes),
        "living_count": len(resolved_living),
        "total_frames": int(round(duration_s * fps)),
    })
    fingerprint_src = {
        "look": look, "title": title,
        "duration_s": duration_s, "fps": fps,
        "width": width, "height": height, "seed": seed,
        "min_pace_wps": min_pace_wps,
        "max_pace_wps": max_pace_wps,
        "cover_s": cover_s, "tail_s": tail_s,
        "max_lines": max_lines,
        "pencil_frac": pencil_frac,
        "colour_frac": colour_frac,
        "dissolve_frac": dissolve_frac,
        "zoom_end": zoom_end,
        "painting_in": painting_in, "phases": phases,
        "shots": shots, "strokes": resolved_strokes,
        "washes": resolved_washes,
        "living": resolved_living,
    }
    plan["fingerprint"] = hashlib.sha256(
        json.dumps(fingerprint_src, sort_keys=True,
                   ensure_ascii=False).encode("utf-8")
    ).hexdigest()
    return plan


def _pr_living_offset(live, t, living_start):
    """(dx, dy, alpha) for a living shape at ``t``.

    At rest before the living phase; afterwards a pure
    function of t -- sway slides sideways, drift bobs up
    and down, shimmer breathes its alpha.  Nothing here
    reads the wall clock.
    """
    import math

    if t <= living_start:
        return (0.0, 0.0, 255)
    u = 2.0 * math.pi * (t - living_start) / live["period_s"] \
        + live["phase"]
    kind = live["kind"]
    amp = live["amplitude"]
    if kind == "sway":
        return (amp * math.sin(u), 0.0, 255)
    if kind == "drift":
        return (0.0, amp * 0.5 * math.sin(u), 255)
    return (0.0, 0.0,
            int(round(255 * (0.72 + 0.28 * math.sin(u)))))


def _pr_stroke_alpha(stroke, t):
    """Pencil alpha at ``t``: 0 before its island, 255 while
    the colour rises, fading to 0 across its dissolve
    window, 0 once dissolved."""
    if t < stroke["reveal_t0"]:
        return 0
    if t < stroke["dissolve_t0"]:
        return 255
    if t >= stroke["dissolve_t1"]:
        return 0
    span = stroke["dissolve_t1"] - stroke["dissolve_t0"]
    u = 0.0 if span <= 0 else \
        (t - stroke["dissolve_t0"]) / span
    return int(round(255 * (1.0 - _smoothstep(u))))


def _pr_stroke_frac(stroke, t):
    """How much of a stroke is drawn at ``t`` (0..1)."""
    if t <= stroke["reveal_t0"]:
        return 0.0
    if t >= stroke["reveal_t1"]:
        return 1.0
    span = stroke["reveal_t1"] - stroke["reveal_t0"]
    u = 0.0 if span <= 0 else \
        (t - stroke["reveal_t0"]) / span
    return _smoothstep(u)


def _pr_wash_frac(wash, t):
    """How much of a wash has risen at ``t`` (0..1)."""
    if t <= wash["rise_t0"]:
        return 0.0
    if t >= wash["rise_t1"]:
        return 1.0
    span = wash["rise_t1"] - wash["rise_t0"]
    u = 0.0 if span <= 0 else \
        (t - wash["rise_t0"]) / span
    return _smoothstep(u)


def _pr_zoom(plan, t):
    """Camera push-in: 1.0x until the living phase, easing
    to ``zoom_end`` across it, holding after."""
    living_start, living_end = plan["phases"]["living"]
    if t <= living_start:
        return 1.0
    if t >= living_end:
        return plan["zoom_end"]
    span = living_end - living_start
    u = 0.0 if span <= 0 else \
        (t - living_start) / span
    return 1.0 + (plan["zoom_end"] - 1.0) * _smoothstep(u)


def draw_painting_reveal_frame(plan, t):
    """Draw one painting-reveal frame at time ``t``.

    Paper first (seeded grain), then the colour washes
    clipped below their own rising waterline, then the
    living shapes at rest or in motion, then the pencil
    strokes -- each drawing itself along its length while
    its island is up, fading across its dissolve window --
    then the camera push-in (a centre crop of the scene
    scaled up), and finally the captions word by word on
    the top paper margin with the spoken word gold, the
    dashed safe-zone guide and the shot label. The cover
    shows the first shot settled and the tail holds the
    last, so the film's last frame is the still. Pure
    function of (plan, t). Returns a uint8 NumPy array
    (height, width, 3).
    """
    import random

    import numpy as np
    from PIL import Image, ImageChops, ImageDraw

    if not isinstance(plan, dict) or not plan.get("ok") \
            or "fingerprint" not in plan:
        errors = plan.get("errors") \
            if isinstance(plan, dict) \
            else ["painting reveal plan must be a dict"]
        raise ValueError("painting reveal plan not ok: "
                         + "; ".join(errors))
    if not _scene_json_number(t):
        raise ValueError("t must be a number")
    width = plan["width"]
    height = plan["height"]
    duration = plan["duration_s"]
    t = max(0.0, min(float(t), duration - 1e-6))
    theme = _PR_LOOKS[plan["look"]]
    paper = theme["paper"]
    grain = theme["grain"]
    pencil = theme["pencil"]
    ink = theme["ink"]
    dim = theme["dim"]
    gold = theme["gold"]
    cover_s = plan["cover_s"]
    tail_s = plan["tail_s"]
    shots = plan["shots"]
    if t < cover_s:
        shot = shots[0]
    elif t >= duration - tail_s:
        shot = shots[-1]
    else:
        shot = next(s for s in shots
                    if s["t0"] <= t < s["t1"])
    scene = Image.new("RGBA", (width, height), paper + (255,))
    draw = ImageDraw.Draw(scene)
    # Paper grain, seeded, in scene space so it pushes in
    # with the camera.
    rng = random.Random(plan["seed"] * 104729 + 23)
    for _ in range(240):
        gx = rng.uniform(0, width)
        gy = rng.uniform(0, height)
        tone = grain if rng.random() < 0.5 else paper
        draw.ellipse([gx, gy, gx + 2, gy + 2],
                     fill=tone + (110,))
    # Oil colour rises from the bottom: each wash is drawn
    # whole on its own layer, then kept only below its
    # waterline.
    for wash in plan["washes"]:
        frac = _pr_wash_frac(wash, t)
        if frac <= 0.0:
            continue
        x0, y0, x1, y1 = wash["bbox"]
        waterline = y1 - frac * (y1 - y0)
        layer = Image.new("RGBA", (width, height),
                          (0, 0, 0, 0))
        ldraw = ImageDraw.Draw(layer)
        _pr_draw_shape(ldraw, wash,
                       tuple(wash["fill"]) + (255,))
        mask = Image.new("L", (width, height), 0)
        mdraw = ImageDraw.Draw(mask)
        mdraw.rectangle([0, waterline, width, height],
                        fill=255)
        # Keep only the wash below the waterline: multiply
        # the layer's own alpha by the mask, then composite.
        # A plain paste with the mask would stamp the
        # layer's transparent-black pixels onto the paper.
        layer.putalpha(ImageChops.multiply(
            layer.split()[3], mask))
        scene = Image.alpha_composite(scene, layer)
    # Living shapes: hidden until the painting wakes --
    # before that the washes carry the colour, and a living
    # shape appearing early would pre-colour its patch
    # during the pencil phase. They fade in over the first
    # 0.4 s of the living phase, so a shape that coincides
    # with its wash appears seamlessly and a shape with no
    # wash appears gently instead of popping in.
    living_start = plan["phases"]["living"][0]
    for live in plan["living"]:
        if t < living_start:
            continue
        dx, dy, alpha = _pr_living_offset(live, t,
                                          living_start)
        fade = min(1.0, (t - living_start) / 0.4)
        alpha = int(round(alpha * fade))
        if alpha <= 0:
            continue
        layer = Image.new("RGBA", (width, height),
                          (0, 0, 0, 0))
        ldraw = ImageDraw.Draw(layer)
        moved = dict(live["shape"])
        if moved["kind"] in ("rect", "ellipse"):
            rx0, ry0, rx1, ry1 = moved["rect"]
            moved["rect"] = [rx0 + dx, ry0 + dy,
                             rx1 + dx, ry1 + dy]
        else:
            moved["points"] = [[p[0] + dx, p[1] + dy]
                               for p in moved["points"]]
        _pr_draw_shape(ldraw, moved,
                       tuple(moved["fill"]) + (alpha,))
        scene = Image.alpha_composite(scene, layer)
    # Pencil strokes: each draws itself along its length,
    # then dissolves top-first.
    for stroke in plan["strokes"]:
        frac = _pr_stroke_frac(stroke, t)
        if frac <= 0.0:
            continue
        alpha = _pr_stroke_alpha(stroke, t)
        if alpha <= 0:
            continue
        pts = _pr_partial_points(stroke["points"], frac)
        if len(pts) < 2:
            pts = [pts[0], pts[0]]
        layer = Image.new("RGBA", (width, height),
                          (0, 0, 0, 0))
        ldraw = ImageDraw.Draw(layer)
        ldraw.line(pts, fill=pencil + (alpha,),
                   width=max(1, int(round(stroke["width"]))),
                   joint="curve")
        scene = Image.alpha_composite(scene, layer)
    # Camera push-in: scale the scene up and crop its
    # centre, so the painting grows towards the viewer.
    zoom = _pr_zoom(plan, t)
    if zoom > 1.0001:
        big_w = int(round(width * zoom))
        big_h = int(round(height * zoom))
        big = scene.resize((big_w, big_h), Image.BICUBIC)
        ox = (big_w - width) // 2
        oy = (big_h - height) // 2
        img = big.crop((ox, oy, ox + width, oy + height))
    else:
        img = scene
    draw = ImageDraw.Draw(img)
    # Captions appear word by word; the spoken word is gold.
    img, draw = _draw_reel_captions_chip(
        img, draw, shot, t, cover_s, width, height,
        gold, ink, dim, paper)
    # The Shorts safe-zone guide, dashed, and the shot label.
    m = int(round(width * 0.05))
    zx0, zy0 = m, m
    zx1, zy1 = width - m, height - m
    dash = 10
    for gx in range(zx0, zx1, dash * 2):
        draw.line([(gx, zy0), (min(gx + dash, zx1), zy0)],
                  fill=_CEL_SAFE, width=1)
        draw.line([(gx, zy1), (min(gx + dash, zx1), zy1)],
                  fill=_CEL_SAFE, width=1)
    for gy in range(zy0, zy1, dash * 2):
        draw.line([(zx0, gy), (zx0, min(gy + dash, zy1))],
                  fill=_CEL_SAFE, width=1)
        draw.line([(zx1, gy), (zx1, min(gy + dash, zy1))],
                  fill=_CEL_SAFE, width=1)
    label_font = _cached_font(max(11, round(height * 0.014)))
    label = ("painting_reveal \u00b7 " + plan["look"]
             + " \u00b7 " + plan["title"] + " \u00b7 shot "
             + str(shot["line_index"] + 1) + "/"
             + str(len(shots)) + " \u00b7 "
             + str(round(t, 2)) + "s")
    draw.text((m + 4, m + 4), label, font=label_font,
              fill=_CEL_INK, stroke_width=2,
              stroke_fill=(255, 255, 255))
    return np.asarray(img.convert("RGB"))


def painting_reveal_frame_hash(plan, t):
    """SHA-256 of one painting-reveal frame's raw pixels."""
    return _frame_sha256(draw_painting_reveal_frame(plan, t))


def render_painting_reveal_reel(plan, out_dir,
                               filename="painting_reveal.mp4",
                               overwrite=False, t0=None, t1=None):
    """Render the painting-reveal reel to MP4 + JSON.

    The render is refused unless the plan is ``ok`` and a fresh
    recomputation from its inputs reproduces its fingerprint
    and shots. ``t0``/``t1`` render one window (the skill's own
    workflow tests a short span before the full render) and
    default to the whole story. Before encoding, the mid-window
    frame hash is computed twice and compared, proving the
    render path is deterministic. Frames stream to a local
    ffmpeg (libx264, yuv444p, crf 8, one thread, faststart, no
    audio). A ``painting_reveal.json`` is written next to the
    MP4 with every shot, stroke, wash and living shape, for
    review without playing the video. Returns a JSON-serialisable
    report. Refuses to overwrite an existing MP4 unless
    ``overwrite=True``.
    """
    import hashlib
    import json
    import os
    import shutil
    import subprocess

    import numpy as np

    if not isinstance(plan, dict) or not plan.get("ok") \
            or "fingerprint" not in plan:
        errors = plan.get("errors") \
            if isinstance(plan, dict) \
            else ["painting reveal plan must be a dict"]
        raise ValueError("painting reveal plan not ok: "
                         + "; ".join(errors))
    expect = painting_reveal_plan(
        plan["painting_in"], title=plan["title"],
        look=plan["look"], duration_s=plan["duration_s"],
        fps=plan["fps"], width=plan["width"],
        height=plan["height"], seed=plan["seed"],
        min_pace_wps=plan["min_pace_wps"],
        max_pace_wps=plan["max_pace_wps"],
        cover_s=plan["cover_s"], tail_s=plan["tail_s"],
        max_lines=plan.get("max_lines", 12),
        pencil_frac=plan["pencil_frac"],
        colour_frac=plan["colour_frac"],
        dissolve_frac=plan["dissolve_frac"],
        zoom_end=plan["zoom_end"])
    if not expect["ok"] or expect["fingerprint"] \
            != plan["fingerprint"]:
        raise ValueError(
            "painting reveal plan fingerprint mismatch: "
            "the embedded inputs do not match the plan")
    if expect["shots"] != plan["shots"]:
        raise ValueError(
            "painting reveal plan shots mismatch: "
            "the embedded shots do not match the plan")
    _validate_reel_output(out_dir, filename)
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg not found on PATH")

    width = plan["width"]
    height = plan["height"]
    fps = plan["fps"]
    duration = plan["duration_s"]
    t0 = 0.0 if t0 is None else t0
    t1 = duration if t1 is None else t1
    if not _scene_json_number(t0) or not _scene_json_number(t1) \
            or not 0.0 <= float(t0) < float(t1) <= duration:
        raise ValueError("render window must satisfy "
                         "0 <= t0 < t1 <= duration ("
                         + str(round(duration, 3)) + " s)")
    t0, t1 = float(t0), float(t1)
    window = t1 - t0
    total_frames = int(round(window * fps))
    out_mp4 = os.path.join(out_dir, filename)
    if os.path.exists(out_mp4) and not overwrite:
        raise ValueError(str(out_mp4) + " exists; pass overwrite=True")
    os.makedirs(out_dir, exist_ok=True)

    def _draw(t):
        arr = np.asarray(draw_painting_reveal_frame(plan, t))
        if arr.shape != (height, width, 3) \
                or arr.dtype != np.uint8:
            raise ValueError(
                "draw_painting_reveal_frame must return "
                "a uint8 array of shape (" + str(height) + ", "
                + str(width) + ", 3), got shape " + str(arr.shape)
                + " dtype " + str(arr.dtype))
        return arr

    mid = t0 + window / 2.0
    deterministic = (painting_reveal_frame_hash(plan, mid)
                     == painting_reveal_frame_hash(plan, mid))
    # One encoder thread: libx264's threaded lookahead /
    # rate-control decisions vary with thread scheduling on a
    # shared-CPU machine, so a multi-threaded encode of the
    # same frames can land on different bytes run to run.
    # The Pen promises same input = same bytes, so every
    # render in this module encodes single-threaded.
    cmd = [ffmpeg, "-y", "-v", "error", "-f", "rawvideo",
           "-pix_fmt", "rgb24", "-s", str(width) + "x" + str(height),
           "-r", str(fps), "-i", "-", "-an",
           "-threads", "1",
           "-c:v", "libx264", "-pix_fmt", "yuv444p", "-crf", "8",
           "-movflags", "+faststart", out_mp4]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stderr=subprocess.PIPE)
    try:
        for frame_i in range(total_frames):
            t = t0 + frame_i / fps
            proc.stdin.write(_draw(t).tobytes())
        proc.stdin.close()
        stderr = proc.stderr.read()
        if proc.wait() != 0:
            raise RuntimeError(
                "ffmpeg failed: " + stderr.decode(
                    "utf-8", "replace").strip()[-500:])
    except BaseException:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
        if os.path.exists(out_mp4):
            os.remove(out_mp4)
        raise

    reveal_json = os.path.join(out_dir, "painting_reveal.json")
    with open(reveal_json, "w", encoding="utf-8") as fh:
        json.dump({"ok": True,
                   "shots": plan["shots"],
                   "strokes": plan["strokes"],
                   "washes": plan["washes"],
                   "living": plan["living"],
                   "phases": plan["phases"],
                   "look": plan["look"],
                   "title": plan["title"],
                   "duration_s": plan["duration_s"],
                   "total_frames": plan["total_frames"],
                   "shot_count": plan["shot_count"],
                   "line_count": plan["line_count"],
                   "stroke_count": plan["stroke_count"],
                   "wash_count": plan["wash_count"],
                   "living_count": plan["living_count"],
                   "pace_wps": plan["pace_wps"],
                   "cover_s": plan["cover_s"],
                   "tail_s": plan["tail_s"],
                   "fps": fps, "width": width, "height": height,
                   "fingerprint": plan["fingerprint"],
                   "local_only": True, "paid_routes": False,
                   "network_routes": False},
                  fh, indent=2, sort_keys=True,
                  ensure_ascii=False)
    digest = hashlib.sha256()
    with open(out_mp4, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    json_digest = hashlib.sha256()
    with open(reveal_json, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            json_digest.update(chunk)
    return {"ok": True, "out_mp4": str(out_mp4),
            "sha256": digest.hexdigest(),
            "bytes": os.path.getsize(out_mp4),
            "frames": total_frames,
            "duration": float(window),
            "full_duration": float(duration), "fps": fps,
            "width": width, "height": height,
            "t0": t0, "t1": t1,
            "painting_reveal_json": str(reveal_json),
            "painting_reveal_json_sha256": json_digest.hexdigest(),
            "shot_count": plan["shot_count"],
            "line_count": plan["line_count"],
            "stroke_count": plan["stroke_count"],
            "wash_count": plan["wash_count"],
            "living_count": plan["living_count"],
            "look": plan["look"],
            "title": plan["title"],
            "cover_s": plan["cover_s"],
            "tail_s": plan["tail_s"],
            "deterministic": bool(deterministic),
            "fingerprint": plan["fingerprint"],
            "local_only": True, "paid_routes": False,
            "network_routes": False}
