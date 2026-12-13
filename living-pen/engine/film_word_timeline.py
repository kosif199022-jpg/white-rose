"""Living Pen -- film_word_timeline: the word-timeline reel cluster.

Extracted from film_pipeline.py 2026-12-09 (dev-10min audit run 6):
one word-level timeline drives a whole 9:16 explainer reel -- the
spine plan, the alignment check against measured timings, the reel
plan, the frame draw, the frame hash and the MP4 render. The small
shared helpers the cluster needs travel with it: the JSON-number
guard, the reel-output guard, the reading-font family (Naskh for
Arabic lines, DejaVu for Latin ones), the centred line layout, the
ambience backdrop and the frame-hash helper. film_pipeline re-exports
everything here, so ``from film_pipeline import word_timeline_plan``
style imports keep working, and the reading reel keeps its fonts and
backdrop through the same re-export.
"""

from __future__ import annotations

import os

__all__ = [
    "word_timeline_spine_plan",
    "check_word_alignment",
    "word_timeline_reel_plan",
    "draw_word_timeline_frame",
    "word_timeline_frame_hash",
    "render_word_timeline_reel",
]

def _scene_json_number(value):
    """True for a JSON number (int/float, not bool)."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _validate_out_dir(out_dir):
    """Raise unless out_dir is a non-empty string (shared render guard)."""
    if not isinstance(out_dir, str) or not out_dir.strip():
        raise ValueError("out_dir must be a non-empty string")


def _validate_reel_output(out_dir, filename, ext=".mp4"):
    """Raise unless out_dir is a non-empty string and filename is a plain
    file name ending in ext (shared render guard; one copy replaces the
    same block that used to be pasted into every render function)."""
    _validate_out_dir(out_dir)
    if not isinstance(filename, str) or not filename.strip() \
            or os.path.basename(filename) != filename \
            or not filename.endswith(ext):
        raise ValueError(
            "filename must be a plain %s file name" % ext)


_READING_AMBIENCES = {
    "desert-night": {
        "stops": [(13, 17, 38), (52, 40, 70), (128, 96, 58)],
        "glow": (255, 176, 92),
        "stars": True,
    },
    "forest-mist": {
        "stops": [(14, 30, 26), (36, 62, 50), (112, 130, 102)],
        "glow": (190, 220, 170),
        "stars": False,
    },
    "ocean-dawn": {
        "stops": [(14, 28, 46), (48, 88, 116), (226, 164, 104)],
        "glow": (255, 200, 140),
        "stars": True,
    },
}


_READING_FONT_REGULAR = \
    "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf"


_READING_FONT_BOLD = \
    "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf"


_READING_FONT_FALLBACK = \
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


_READING_FONT_FALLBACK_BOLD = \
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


_READING_CMAPS = {}


def _reading_font(size, bold=False):
    """Load the Arabic reading font; fall back to DejaVu."""
    from PIL import ImageFont

    path = _READING_FONT_BOLD if bold else _READING_FONT_REGULAR
    try:
        return ImageFont.truetype(path, size)
    except (OSError, IOError):
        fallback = _READING_FONT_FALLBACK_BOLD if bold \
            else _READING_FONT_FALLBACK
        try:
            return ImageFont.truetype(fallback, size)
        except (OSError, IOError):
            return ImageFont.load_default()


def _reading_font_for(text, size, bold=False):
    """Naskh for an Arabic line, DejaVu for a Latin one.

    The reading font has no Latin letters, so a Latin line drawn
    with it would come out as tofu boxes -- each line uses the
    font that actually holds its script.
    """
    if _reading_is_arabic(text):
        return _reading_font(size, bold=bold)
    from PIL import ImageFont

    path = _READING_FONT_FALLBACK_BOLD if bold \
        else _READING_FONT_FALLBACK
    try:
        return ImageFont.truetype(path, size)
    except (OSError, IOError):
        return ImageFont.load_default()


def _reading_font_path(bold=False):
    """Path of the font :func:`_reading_font` would load."""
    import os

    path = _READING_FONT_BOLD if bold else _READING_FONT_REGULAR
    if os.path.exists(path):
        return path
    return _READING_FONT_FALLBACK_BOLD if bold \
        else _READING_FONT_FALLBACK


def _reading_font_path_for(text, bold=False):
    """Path of the font :func:`_reading_font_for` would load."""
    import os

    if _reading_is_arabic(text):
        return _reading_font_path(bold=bold)
    path = _READING_FONT_FALLBACK_BOLD if bold \
        else _READING_FONT_FALLBACK
    if os.path.exists(path):
        return path
    return _reading_font_path(bold=bold)


def _reading_cmap(path):
    """Best cmap of ``path`` via fontTools, or None if unavailable.

    None means the glyph check is skipped (recorded in the plan) --
    a missing glyph is never silently passed as present.
    """
    if path not in _READING_CMAPS:
        try:
            from fontTools.ttLib import TTFont

            _READING_CMAPS[path] = TTFont(path).getBestCmap()
        except Exception:
            _READING_CMAPS[path] = False
    return _READING_CMAPS[path] or None


def _reading_is_arabic(text):
    """True when ``text`` holds any Arabic-script character."""
    return any(0x0600 <= ord(ch) <= 0x06FF
               or 0x0750 <= ord(ch) <= 0x077F
               or 0x08A0 <= ord(ch) <= 0x08FF
               or 0xFB50 <= ord(ch) <= 0xFDFF
               or 0xFE70 <= ord(ch) <= 0xFEFF
               for ch in text)


def _reading_line_layout(draw, words, font, cx):
    """``(slots, rtl, total)`` for one line, centred on ``cx``.

    Each slot is ``(word, x_left, width)``; RTL lines flow right to
    left, LTR lines left to right. Words are laid out one by one so
    the sounding word can be coloured on its own -- spaces break
    Arabic shaping, so per-word drawing keeps every word joined
    correctly.
    """
    rtl = _reading_is_arabic(" ".join(words))
    direction = "rtl" if rtl else "ltr"
    language = "ar" if rtl else None
    widths = [draw.textlength(word, font=font, direction=direction,
                              language=language) for word in words]
    space_w = draw.textlength(" ", font=font)
    total = sum(widths) + space_w * (len(words) - 1)
    slots = []
    if rtl:
        cursor = cx + total / 2.0
        for word, w in zip(words, widths):
            slots.append((word, cursor - w, w))
            cursor -= w + space_w
    else:
        cursor = cx - total / 2.0
        for word, w in zip(words, widths):
            slots.append((word, cursor, w))
            cursor += w + space_w
    return slots, rtl, total


def _reading_backdrop(plan, t):
    """Ambience backdrop: 3-stop gradient + stars + drifting glow.

    A pure function of ``(plan, t)``: the stars are seeded from the
    plan fingerprint (same every frame) and the glow drifts on a
    slow sine of the reel duration, so the same ``t`` always draws
    the same backdrop.
    """
    import math
    import random

    import numpy as np
    from PIL import Image, ImageDraw

    width, height = plan["width"], plan["height"]
    stops = _READING_AMBIENCES[plan["ambience"]]["stops"]
    top = np.array(stops[0], dtype=float)
    mid = np.array(stops[1], dtype=float)
    bottom = np.array(stops[2], dtype=float)
    rows = np.arange(height, dtype=float) / max(height - 1, 1)
    first = np.clip(rows / 0.45, 0.0, 1.0)
    second = np.clip((rows - 0.45) / 0.55, 0.0, 1.0)
    grad = top[None, :] * (1.0 - first)[:, None] \
        + mid[None, :] * first[:, None]
    grad = grad * (1.0 - second)[:, None] \
        + bottom[None, :] * second[:, None]
    img = Image.fromarray(
        np.repeat(grad[:, None, :].astype(np.uint8), width,
                  axis=1), "RGB").convert("RGBA")
    if _READING_AMBIENCES[plan["ambience"]]["stars"]:
        seed = int(plan["fingerprint"][:8], 16)
        rng = random.Random(seed)
        stars = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(stars)
        for _ in range(48):
            x = rng.randrange(width)
            y = rng.randrange(int(height * 0.62))
            a = rng.randrange(40, 120)
            r = 1 if rng.random() < 0.7 else 2
            draw.ellipse([x, y, x + r, y + r],
                         fill=(255, 244, 214, a))
        img.alpha_composite(stars)
    glow_rgb = _READING_AMBIENCES[plan["ambience"]]["glow"]
    glow_r = int(width * 0.42)
    yy, xx = np.mgrid[0:2 * glow_r, 0:2 * glow_r]
    dist = np.sqrt((xx - glow_r) ** 2 + (yy - glow_r) ** 2) / glow_r
    fall = np.clip(1.0 - dist, 0.0, 1.0) ** 2 * 30.0
    glow_arr = np.zeros((2 * glow_r, 2 * glow_r, 4), dtype=np.uint8)
    glow_arr[..., 0] = glow_rgb[0]
    glow_arr[..., 1] = glow_rgb[1]
    glow_arr[..., 2] = glow_rgb[2]
    glow_arr[..., 3] = fall.astype(np.uint8)
    glow = Image.fromarray(glow_arr, "RGBA")
    gx = int(width / 2.0 + width * 0.10
             * math.sin(2 * math.pi * t / plan["duration"])
             - glow_r)
    gy = int(height * 0.28 + height * 0.04
             * math.sin(math.pi * t / plan["duration"] + 1.0)
             - glow_r)
    glow_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    glow_layer.paste(glow, (gx, gy))
    img.alpha_composite(glow_layer)
    return img


def _frame_sha256(frame):
    """SHA-256 hex digest of one rendered frame's raw pixels.

    Single home for the ``hashlib.sha256(frame.tobytes())`` idiom that
    the thirty ``*_frame_hash`` wrappers used to repeat inline.
    """
    import hashlib

    return hashlib.sha256(frame.tobytes()).hexdigest()


def word_timeline_spine_plan(scenes):
    """Plan one word-level timeline as the spine of an explainer.

    Model only (bobobo2026/explainer-video study, MIT -- nothing
    copied; original code): a single timeline record per scene
    (scene, say, start, end, words, mouth) drives captions,
    animation cues, sound effects and mouth shapes, so swapping
    the voice track re-aligns everything from this one record.
    Words must sit inside their scene in spoken order and spell
    the scene line. Returns a plan; renders nothing.
    """
    if not scenes:
        raise ValueError("at least one scene is required")
    rows, seen, cursor = [], set(), 0.0
    for scene in scenes:
        sid = str(scene.get("scene", "")).strip()
        if not sid or sid in seen:
            raise ValueError("scene ids must be unique and non-empty")
        seen.add(sid)
        say = str(scene.get("say", "")).strip()
        if not say:
            raise ValueError(f"scene {sid} say line is required")
        start, end = float(scene.get("start", -1)), float(scene.get("end", -1))
        if start < 0 or end <= start:
            raise ValueError(f"scene {sid} needs 0 <= start < end")
        if abs(start - cursor) > 0.001:
            raise ValueError(f"scene {sid} must start where the "
                             "previous scene ended (one spine)")
        words = scene.get("words") or []
        if not words:
            raise ValueError(f"scene {sid} needs word timings")
        wrows, wcursor = [], start
        for word in words:
            text = str(word.get("w", "")).strip()
            ws, we = float(word.get("start", -1)), float(word.get("end", -1))
            if not text or ws < wcursor - 0.001 or we <= ws or we > end + 0.001:
                raise ValueError(f"scene {sid} words must be ordered "
                                 "inside the scene")
            wrows.append({"w": text, "start": round(ws, 3),
                          "end": round(we, 3)})
            wcursor = we
        if " ".join(w["w"] for w in wrows) != say:
            raise ValueError(f"scene {sid} words must spell the say line")
        mouth = str(scene.get("mouth", "")).strip()
        if not mouth:
            raise ValueError(f"scene {sid} mouth shape is required")
        rows.append({"scene": sid, "say": say, "start": round(start, 3),
                     "end": round(end, 3), "words": wrows,
                     "mouth": mouth})
        cursor = end
    return {"ok": True, "scenes": rows,
            "total_seconds": round(cursor, 3),
            "drives": ["captions", "animation_cues", "sfx",
                       "mouth_shapes"],
            "voice_swap_realigns": True, "local_only": True,
            "paid_routes": False}


def check_word_alignment(spine_plan, measured, tolerance=0.04):
    """Score measured word timings against a word-timeline spine.

    Modelled on the explainer-video measured bar
    (bobobo2026/explainer-video study, MIT -- nothing copied;
    original code): faster-whisper word alignment is reported as
    ~95% of words matched with a median error of ~0.04 s.
    ``measured`` is a list of ``{"w", "start", "end"}`` rows in
    spoken order -- the shape a word-level aligner returns. The
    planned and measured word sequences must match word for word,
    or the first divergence is named. Returns the match rate, the
    median absolute start error, the worst word and a verdict
    against the bar (match rate >= 0.95 and median error <= 0.04 s).
    """
    import statistics

    if not isinstance(spine_plan, dict) or not spine_plan.get("ok") \
            or "scenes" not in spine_plan:
        raise ValueError(
            "spine_plan must be a word_timeline_spine_plan")
    planned = []
    for scene in spine_plan["scenes"]:
        for wi, word in enumerate(scene["words"]):
            planned.append({"scene": scene["scene"], "index": wi,
                            "w": word["w"], "start": word["start"],
                            "end": word["end"]})
    if not isinstance(measured, list) or not measured:
        raise ValueError("measured must be a non-empty list of words")
    if len(measured) != len(planned):
        raise ValueError(
            "measured has " + str(len(measured)) + " words, the spine "
            "has " + str(len(planned)))
    rows = []
    for i, (want, got) in enumerate(zip(planned, measured)):
        text = str(got.get("w", "")).strip()
        if text != want["w"]:
            raise ValueError(
                "word " + str(i) + " differs: measured "
                + repr(text) + ", spine " + repr(want["w"])
                + " (scene " + want["scene"] + ")")
        try:
            mstart = float(got["start"])
            mend = float(got["end"])
        except (TypeError, ValueError):
            raise ValueError(
                "word " + str(i) + " needs numeric start/end")
        start_err = abs(mstart - want["start"])
        end_err = abs(mend - want["end"])
        rows.append({"scene": want["scene"], "index": want["index"],
                     "w": want["w"],
                     "start_error_s": round(start_err, 4),
                     "end_error_s": round(end_err, 4),
                     "matched": bool(start_err <= tolerance)})
    matched = sum(1 for row in rows if row["matched"])
    total = len(rows)
    median = statistics.median(
        row["start_error_s"] for row in rows)
    worst = max(rows, key=lambda row: row["start_error_s"])
    rate = round(matched / total, 4)
    verdict = "matches-bar" if rate >= 0.95 and median <= 0.04 \
        else "below-bar"
    return {"ok": True, "total": total, "matched": matched,
            "match_rate": rate,
            "median_abs_start_error_s": round(median, 4),
            "worst": worst, "tolerance_s": tolerance,
            "bar": {"match_rate": 0.95, "median_error_s": 0.04},
            "verdict": verdict, "per_word": rows,
            "local_only": True, "paid_routes": False}


def _word_timeline_wrap(draw, words, font, max_width):
    """Greedy word wrap: a list of word-lists, each fitting max_width.

    Widths are measured with the real font, direction-aware, so
    the plan preflight and the frame draw agree on every line.
    """
    rtl = _reading_is_arabic(" ".join(words))
    direction = "rtl" if rtl else "ltr"
    language = "ar" if rtl else None
    widths = [draw.textlength(word, font=font, direction=direction,
                              language=language) for word in words]
    space_w = draw.textlength(" ", font=font)
    lines, current, current_w = [], [], 0.0
    for word, w in zip(words, widths):
        extra = w if not current else space_w + w
        if current and current_w + extra > max_width:
            lines.append(current)
            current, current_w = [word], w
        else:
            current.append(word)
            current_w += extra
    if current:
        lines.append(current)
    return lines


def word_timeline_reel_plan(spine, cues=None, fps=24, width=540,
                            height=960):
    """Turn a word-timeline spine into a renderable 9:16 reel plan.

    The spine from :func:`word_timeline_spine_plan` is recomputed
    from its own scenes and must reproduce itself -- a tampered
    spine is refused here, not in the finished MP4. ``cues``
    anchors sound/animation cues to words the way the studied
    skill anchors SFX to "word *k* of scene *i*": each cue names
    a scene, a word index inside it and a short label. Every
    scene's say line must wrap to at most three lines at the real
    font size, and every character must be in the reading font's
    cmap. Returns ``{"ok": True, "fingerprint": ...}`` with the
    resolved spec, or ``{"ok": False, "errors": [...]}``.
    """
    import hashlib
    import json

    from PIL import Image, ImageDraw

    errors = []
    plan = {"ok": False, "errors": errors, "local_only": True,
            "paid_routes": False, "network_routes": False}
    if not isinstance(spine, dict) or not spine.get("ok") \
            or "scenes" not in spine:
        errors.append("spine must be a word_timeline_spine_plan")
        return plan
    try:
        fresh = word_timeline_spine_plan(spine["scenes"])
    except (ValueError, TypeError, KeyError) as exc:
        errors.append("spine is not a valid word timeline: " + str(exc))
        return plan
    if fresh["scenes"] != spine["scenes"] \
            or fresh["total_seconds"] != spine.get("total_seconds"):
        errors.append("spine scenes do not match a fresh plan")
        return plan
    scenes = spine["scenes"]
    duration = float(spine["total_seconds"])
    if not 0.5 <= duration <= 600.0:
        errors.append("spine duration must be 0.5..600.0 s")
        return plan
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
    scene_by_id = {}
    for scene in scenes:
        scene_by_id[scene["scene"]] = scene
        if len(scene["mouth"]) > 24:
            errors.append(
                "scene " + scene["scene"] + " mouth shape must be at "
                "most 24 characters")
            return plan
    clean_cues = []
    seen_cues = set()
    for ci, cue in enumerate(cues or []):
        if not isinstance(cue, dict):
            errors.append("cue " + str(ci) + " must be a dict")
            return plan
        sid = str(cue.get("scene", "")).strip()
        if sid not in scene_by_id:
            errors.append(
                "cue " + str(ci) + " names unknown scene "
                + repr(sid))
            return plan
        wi = cue.get("word_index")
        if not isinstance(wi, int) or isinstance(wi, bool) \
                or not 0 <= wi < len(scene_by_id[sid]["words"]):
            errors.append(
                "cue " + str(ci) + " word_index must be 0.."
                + str(len(scene_by_id[sid]["words"]) - 1)
                + " in scene " + sid)
            return plan
        label = str(cue.get("label", "")).strip()
        if not label or len(label) > 40:
            errors.append(
                "cue " + str(ci) + " label must be a non-empty string "
                "of at most 40 characters")
            return plan
        if (sid, wi) in seen_cues:
            errors.append(
                "cue " + str(ci) + " repeats the cue on scene "
                + sid + " word " + str(wi))
            return plan
        seen_cues.add((sid, wi))
        clean_cues.append({"scene": sid, "word_index": wi,
                           "label": label})
    # Typography preflight with the real fonts, shared with the
    # frame draw: a say line wider than three lines, a single
    # word wider than the safe width, or a character missing
    # from the reading font's cmap is refused here.
    margin = max(18, round(width * 0.067))
    safe_width = width - 2 * margin
    line_px = max(28, round(width * 0.07))
    scratch = Image.new("RGB", (width, height), (0, 0, 0))
    scratch_draw = ImageDraw.Draw(scratch)
    glyph_check = "ok"
    for scene in scenes:
        words = [word["w"] for word in scene["words"]]
        font = _reading_font_for(scene["say"], line_px)
        lines = _word_timeline_wrap(scratch_draw, words, font,
                                    safe_width)
        if len(lines) > 3:
            errors.append(
                "scene " + scene["scene"] + " say line wraps to "
                + str(len(lines)) + " lines, at most 3")
            return plan
        rtl = _reading_is_arabic(scene["say"])
        direction = "rtl" if rtl else "ltr"
        language = "ar" if rtl else None
        for word in words:
            if scratch_draw.textlength(
                    word, font=font, direction=direction,
                    language=language) > safe_width:
                errors.append(
                    "word " + repr(word) + " in scene "
                    + scene["scene"]
                    + " is wider than the safe width")
                return plan
        cmap = _reading_cmap(
            _reading_font_path_for(scene["say"], False))
        if cmap is None:
            glyph_check = "skipped (fontTools unavailable)"
        else:
            for word in words:
                for ch in word:
                    if ord(ch) not in cmap and ord(ch) != 0x20:
                        errors.append(
                            "character " + repr(ch) + " in scene "
                            + scene["scene"]
                            + " is missing from the reading font cmap")
                        return plan
    flat = []
    for scene in scenes:
        for wi, word in enumerate(scene["words"]):
            flat.append({"scene": scene["scene"],
                         "scene_index": wi,
                         "global_index": len(flat),
                         "w": word["w"], "start": word["start"],
                         "end": word["end"]})
    fingerprint = hashlib.sha256(json.dumps(
        {"scenes": scenes, "cues": clean_cues, "fps": fps,
         "width": width, "height": height},
        sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
    plan.update({"ok": True, "errors": [],
                 "fingerprint": fingerprint,
                 "scenes": scenes, "words": flat,
                 "cues": clean_cues, "duration": duration,
                 "fps": fps, "width": width, "height": height,
                 "ambience": "desert-night",
                 "word_count": len(flat),
                 "scene_count": len(scenes),
                 "glyph_check": glyph_check})
    return plan


def draw_word_timeline_frame(plan, t):
    """One word-timeline frame: scene chip + say line + cue flash.

    The current scene's say line is drawn word by word over the
    desert-night ambience: spoken words in white, the sounding
    word in gold with an underline, words still to come dimmed.
    A cue anchored to the sounding word flashes its label in a
    gold chip. A pure function of ``(plan, t)`` -- the same ``t``
    always draws the same frame.
    """
    from PIL import Image, ImageDraw

    if not isinstance(plan, dict) or not plan.get("ok") \
            or "fingerprint" not in plan:
        raise ValueError("word timeline reel plan must be an ok plan")
    if not _scene_json_number(t) or not 0.0 <= float(t) \
            <= plan["duration"]:
        raise ValueError("t must be within the reel duration")
    t = float(t)
    width, height = plan["width"], plan["height"]
    frame = _reading_backdrop(plan, t)
    draw = ImageDraw.Draw(frame, "RGBA")
    margin = max(18, round(width * 0.067))
    safe_width = width - 2 * margin
    line_px = max(28, round(width * 0.07))
    chip_px = max(16, round(width * 0.035))
    gold = (255, 176, 92)
    white = (235, 235, 225)
    dim = (120, 120, 130)
    scene = plan["scenes"][-1]
    for candidate in plan["scenes"]:
        if candidate["start"] <= t:
            scene = candidate
    active = None
    spoken = 0
    for word in plan["words"]:
        if word["scene"] != scene["scene"]:
            continue
        if word["start"] <= t < word["end"]:
            active = word
    spoken = sum(1 for word in plan["words"] if word["end"] <= t)
    chip_font = _reading_font_for("SCENE", chip_px, bold=True)
    scene_label = "SCENE " + scene["scene"]
    mouth_label = "mouth: " + scene["mouth"]
    chip_y = margin
    chip_h = chip_px + 14
    left_w = draw.textlength(scene_label, font=chip_font) + 24
    draw.rounded_rectangle(
        [margin, chip_y, margin + left_w, chip_y + chip_h],
        radius=8, fill=(0, 0, 0, 140), outline=gold, width=2)
    draw.text((margin + 12, chip_y + 7), scene_label,
              font=chip_font, fill=white)
    right_w = draw.textlength(mouth_label, font=chip_font) + 24
    draw.rounded_rectangle(
        [width - margin - right_w, chip_y,
         width - margin, chip_y + chip_h],
        radius=8, fill=(0, 0, 0, 140), outline=gold, width=2)
    draw.text((width - margin - right_w + 12, chip_y + 7),
              mouth_label, font=chip_font, fill=white)
    cue = None
    if active is not None:
        cue = next((c for c in plan["cues"]
                    if c["scene"] == scene["scene"]
                    and c["word_index"] == active["scene_index"]),
                   None)
    if cue is not None:
        cue_font = _reading_font_for(cue["label"], chip_px + 4,
                                     bold=True)
        cue_label = cue["label"]
        cue_w = draw.textlength(cue_label, font=cue_font) + 28
        cue_y = chip_y + chip_h + 16
        draw.rounded_rectangle(
            [(width - cue_w) / 2, cue_y,
             (width + cue_w) / 2, cue_y + chip_h + 6],
            radius=8, fill=gold + (255,))
        draw.text(((width - cue_w) / 2 + 14, cue_y + 8),
                  cue_label, font=cue_font, fill=(20, 20, 30))
    words = [word["w"] for word in scene["words"]]
    font = _reading_font_for(scene["say"], line_px)
    lines = _word_timeline_wrap(draw, words, font, safe_width)
    line_h = round(line_px * 1.5)
    block_h = line_h * len(lines)
    top = round(height * 0.45) - block_h // 2
    global_base = next(word["global_index"]
                       for word in plan["words"]
                       if word["scene"] == scene["scene"])
    for li, line_words in enumerate(lines):
        slots, _rtl, _total = _reading_line_layout(
            draw, line_words, font, width / 2)
        y = top + li * line_h
        for slot_i, (word, x_left, w) in enumerate(slots):
            gi = global_base + sum(len(lines[j])
                                   for j in range(li)) + slot_i
            if active is not None and gi == active["global_index"]:
                colour = gold
            elif plan["words"][gi]["end"] <= t:
                colour = white
            else:
                colour = dim
            draw.text((x_left, y), word, font=font, fill=colour)
            if active is not None \
                    and gi == active["global_index"]:
                draw.line([(x_left, y + line_px + 6),
                           (x_left + w, y + line_px + 6)],
                          fill=gold, width=3)
    bar_y = height - 90
    draw.rectangle([margin, bar_y, width - margin, bar_y + 8],
                   fill=(255, 255, 255, 60))
    fill_w = (width - 2 * margin) * (t / plan["duration"])
    if fill_w > 0:
        draw.rectangle([margin, bar_y,
                        margin + fill_w, bar_y + 8], fill=gold)
    count = spoken + (1 if active is not None else 0)
    counter = "word " + str(count) + "/" + str(plan["word_count"])
    counter_font = _reading_font_for(counter, chip_px)
    draw.text((margin, bar_y - chip_px - 12), counter,
              font=counter_font, fill=white)
    return frame.convert("RGB")


def word_timeline_frame_hash(plan, t):
    """SHA-256 of one word-timeline frame's raw pixels."""
    return _frame_sha256(draw_word_timeline_frame(plan, t))


def render_word_timeline_reel(plan, out_dir,
                              filename="word_timeline.mp4",
                              overwrite=False):
    """Render a word-timeline reel to MP4.

    The render is refused unless the plan is ``ok`` and a fresh
    recomputation from its inputs reproduces its fingerprint.
    Before encoding, the mid-time frame hash is computed twice
    and compared, proving the render path is deterministic.
    Frames stream to a local ffmpeg (libx264, yuv420p, 4 Mbps,
    faststart, no audio). Returns a JSON-serialisable report.
    Refuses to overwrite an existing MP4 unless
    ``overwrite=True``.
    """
    import hashlib
    import os
    import shutil
    import subprocess

    import numpy as np

    if not isinstance(plan, dict) or not plan.get("ok") \
            or "fingerprint" not in plan:
        errors = plan.get("errors") \
            if isinstance(plan, dict) \
            else ["word timeline reel plan must be a dict"]
        raise ValueError("word timeline reel plan not ok: "
                         + "; ".join(errors))
    expect = word_timeline_reel_plan(
        spine=word_timeline_spine_plan(plan["scenes"]),
        cues=plan["cues"], fps=plan["fps"], width=plan["width"],
        height=plan["height"])
    if not expect["ok"] or expect["fingerprint"] \
            != plan["fingerprint"]:
        raise ValueError(
            "word timeline reel plan fingerprint mismatch: "
            "the embedded inputs do not match the plan")
    if expect["words"] != plan["words"]:
        raise ValueError(
            "word timeline reel plan words mismatch: "
            "the embedded word list does not match the plan")
    _validate_reel_output(out_dir, filename)
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg not found on PATH")

    width = plan["width"]
    height = plan["height"]
    fps = plan["fps"]
    duration = plan["duration"]
    total_frames = int(round(duration * fps))
    out_mp4 = os.path.join(out_dir, filename)
    if os.path.exists(out_mp4) and not overwrite:
        raise ValueError(str(out_mp4) + " exists; pass overwrite=True")
    os.makedirs(out_dir, exist_ok=True)

    def _draw(t):
        arr = np.asarray(draw_word_timeline_frame(plan, t))
        if arr.shape != (height, width, 3) \
                or arr.dtype != np.uint8:
            raise ValueError(
                "draw_word_timeline_frame must return a uint8 "
                "array of shape (" + str(height) + ", " + str(width)
                + ", 3), got shape " + str(arr.shape)
                + " dtype " + str(arr.dtype))
        return arr

    mid = duration / 2
    # The hash helper is the determinism proof, as in every other
    # renderer in this module: the same frame drawn twice must hash
    # the same, so a drifting draw is caught here instead of in the
    # encoded bytes.
    deterministic = (word_timeline_frame_hash(plan, mid)
                     == word_timeline_frame_hash(plan, mid))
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
           "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-b:v", "4000k", "-maxrate", "8000k",
           "-bufsize", "8000k",
           "-movflags", "+faststart", out_mp4]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stderr=subprocess.PIPE)
    try:
        for frame in range(total_frames):
            proc.stdin.write(_draw(frame / fps).tobytes())
        proc.stdin.close()
        stderr = proc.stderr.read().decode("utf-8", "replace")
        if proc.wait() != 0:
            raise RuntimeError(
                "ffmpeg failed: " + stderr.strip()[-500:])
    except BaseException:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
        if os.path.exists(out_mp4):
            os.remove(out_mp4)
        raise

    digest = hashlib.sha256()
    with open(out_mp4, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return {"ok": True, "out_mp4": str(out_mp4),
            "sha256": digest.hexdigest(),
            "bytes": os.path.getsize(out_mp4),
            "frames": total_frames,
            "duration": float(duration), "fps": fps,
            "width": width, "height": height,
            "word_count": plan["word_count"],
            "scene_count": plan["scene_count"],
            "cues": len(plan["cues"]),
            "deterministic": bool(deterministic),
            "fingerprint": plan["fingerprint"],
            "local_only": True, "paid_routes": False,
            "network_routes": False}


# --- Shared reel helpers (moved from film_pipeline.py ---------
# 2026-12-10, painting-reveal extraction: the caption/font/colour/
# ink helpers several reel families share -- the painting,
# easing helpers several reel families share -- the painting,
# anatomy and evidence-wall reels -- live here now, next to
# _scene_json_number, so the reel clusters can import them
# without a film_pipeline cycle. film_pipeline re-exports them.

# The cel-story ink colours the painting cluster also draws with
# (moved here 2026-12-10 so both clusters share one definition).
_CEL_SAFE = (120, 120, 120)
_CEL_INK = (24, 18, 24)
_FONT_CACHE = {}
_FONT_CACHE_BOLD = {}


def _cached_font(size):
    """DejaVuSans at ``size`` (clamped to >= 1), cached per size."""
    from PIL import ImageFont

    size = max(1, int(round(size)))
    if size not in _FONT_CACHE:
        try:
            _FONT_CACHE[size] = ImageFont.truetype(_READING_FONT_FALLBACK, size)
        except (OSError, ValueError):
            _FONT_CACHE[size] = ImageFont.load_default()
    return _FONT_CACHE[size]


def _cached_font_bold(size, bold=False):
    """DejaVuSans (or DejaVuSans-Bold) at ``size``, cached per (size, bold)."""
    from PIL import ImageFont

    size = max(1, int(round(size)))
    key = (size, bold)
    if key not in _FONT_CACHE_BOLD:
        path = _READING_FONT_FALLBACK_BOLD \
            if bold else _READING_FONT_FALLBACK
        try:
            _FONT_CACHE_BOLD[key] = ImageFont.truetype(path, size)
        except (OSError, ValueError):
            _FONT_CACHE_BOLD[key] = ImageFont.load_default()
    return _FONT_CACHE_BOLD[key]


def _scene_json_colour(value):
    """Normalise a colour to an ``(r, g, b)`` tuple, or ``None``.

    Accepts a 3-item ``[r, g, b]`` list/tuple of ints 0-255 or a
    ``"#RRGGBB"`` string; anything else is not a colour.
    """
    if isinstance(value, str):
        text = value.strip()
        if len(text) == 7 and text.startswith("#"):
            try:
                return tuple(int(text[i:i + 2], 16) for i in (1, 3, 5))
            except ValueError:
                return None
        return None
    if isinstance(value, (list, tuple)) and len(value) == 3:
        if all(isinstance(c, int) and not isinstance(c, bool)
               and 0 <= c <= 255 for c in value):
            return tuple(value)
    return None


def _smoothstep(x):
    """Smoothstep easing: 0 at the ends, 1 in the middle.

    Single canonical copy (audit 2026-12-07): the walkthrough, doodle,
    evidence-wall and PR sections each carried a byte-identical copy
    (_walkthrough_smoothstep, _doodle_smoothstep, _ew_smoothstep,
    _pr_smoothstep); all call sites now use this one. Moved
    here from film_pipeline.py 2026-12-10 (painting-reveal
    extraction); film_pipeline re-exports it.
    """
    x = max(0.0, min(1.0, float(x)))
    return x * x * (3.0 - 2.0 * x)


def _anatomy_wrap_caption(word_times, font, max_w):
    """Greedy-wrap caption words into lines at most ``max_w`` wide.

    Returns a list of (first, last) word-index spans, one per
    line. A single word wider than ``max_w`` still gets its
    own line -- the plan refuses it there instead of drawing
    off the frame.
    """
    lines = []
    start = 0
    width = 0.0
    space = font.getlength(" ")
    for wi, entry in enumerate(word_times):
        w = font.getlength(entry["word"])
        add = w if wi == start else width + space + w
        if wi > start and add > max_w:
            lines.append((start, wi - 1))
            start = wi
            width = w
        else:
            width = add
    lines.append((start, len(word_times) - 1))
    return lines


def _draw_reel_captions_chip(img, draw, shot, t, cover_s, width,
                              height, gold, ink, dim, chip):
    """Draw wrapped word-by-word captions on the top paper margin
    (anatomy / evidence-wall / painting-reveal reel family).

    The spoken word is ``gold``, words already spoken are ``ink``, words
    still to come are ``dim``. When ``chip`` is an RGB tuple, each caption
    line first gets a rounded paper chip (alpha 215) on an overlay that is
    composited under the text. Nothing is drawn before ``cover_s``.

    Returns ``(img, draw)``: the draw object is re-created after the chip
    overlay is composited, so callers must use the returned pair.
    """
    from PIL import Image, ImageDraw
    if t < cover_s:
        return img, draw
    size = max(16, round(height * 0.027))
    font = _cached_font_bold(size, bold=True)
    entries = shot["word_times"]
    spoken = -1
    for wi, entry in enumerate(entries):
        if entry["t0"] <= t < entry["t1"]:
            spoken = wi
        elif t >= entry["t1"]:
            spoken = wi
    line_h = int(size * 1.3)
    space = draw.textlength(" ", font=font)
    nlines = len(shot["caption_lines"])
    if chip is not None:
        cap_overlay = Image.new("RGBA", (width, height),
                                (0, 0, 0, 0))
        cap_draw = ImageDraw.Draw(cap_overlay)
        for li, (first, last) in enumerate(shot["caption_lines"]):
            total = 0.0
            for wi in range(first, last + 1):
                total += draw.textlength(entries[wi]["word"],
                                         font=font)
            total += space * max(0, last - first)
            x = shot["caption"]["x_px"] - total / 2.0
            cy_cap = shot["caption"]["y_px"] \
                + (li - (nlines - 1) / 2.0) * line_h
            cap_draw.rounded_rectangle(
                [x - 10, cy_cap - 4, x + total + 10,
                 cy_cap + size + 6],
                radius=8, fill=chip + (215,))
        img = Image.alpha_composite(img, cap_overlay)
        draw = ImageDraw.Draw(img)
    for li, (first, last) in enumerate(shot["caption_lines"]):
        total = 0.0
        for wi in range(first, last + 1):
            total += draw.textlength(entries[wi]["word"],
                                     font=font)
        total += space * max(0, last - first)
        x = shot["caption"]["x_px"] - total / 2.0
        cy_cap = shot["caption"]["y_px"] \
            + (li - (nlines - 1) / 2.0) * line_h
        for wi in range(first, last + 1):
            if wi == spoken:
                colour = gold
            elif wi < spoken:
                colour = ink
            else:
                colour = dim
            draw.text((x, cy_cap), entries[wi]["word"],
                      font=font, fill=colour)
            x += draw.textlength(entries[wi]["word"],
                                 font=font) + space
    return img, draw
