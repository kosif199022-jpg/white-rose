"""Living Pen -- film_pov_shot: the first-person POV cartoon-shot cluster.

Extracted from film_pipeline.py 2026-12-10 (dev-10min run 6 of the
next cycle, audit/refactor run): the camera IS the character -- the
facing face reacts on the spoken word, the viewer's own hands hold
a prop at the bottom of the frame, and captions appear word by word
(the toon-pov study, MIT -- model only, no code copied). The
safe-area/grip check the plan reuses travels with it: heads,
hands and props must stay inside the safe area and hands must grip
what they hold. The small shared helpers the cluster needs travel
with it through the film_word_timeline import: the JSON-number
guard, the cached DejaVu fonts, the frame-hash helper and the
reel-output guard. film_pipeline re-exports everything here, so
``from film_pipeline import pov_shot_plan`` style imports keep
working.
"""

from __future__ import annotations

from film_word_timeline import (_cached_font, _cached_font_bold,
                                _frame_sha256, _scene_json_number,
                                _validate_reel_output)

__all__ = [
    "safe_area_grip_plan",
    "pov_shot_plan",
    "draw_pov_shot_frame",
    "pov_shot_frame_hash",
    "render_pov_shot_reel",
]


def safe_area_grip_plan(elements, grips, width, height, margin=0.05):
    """Check heads/hands/props stay in frame and hands grip props.

    Model only (toon-pov study): after their engine update, hands
    grip what they hold and heads, hands and props stay inside the
    safe area in both formats. Coordinates are fractions of the
    frame; anything outside the margin, or a grip pair farther
    apart than its limit, is rejected with the offending id named.
    """
    if width <= 0 or height <= 0 or not 0 <= margin < 0.5:
        raise ValueError("frame size positive, margin in [0, 0.5)")
    kinds = {"head", "hand", "prop", "caption"}
    pos = {}
    for el in elements:
        eid = str(el.get("id", "")).strip()
        kind = str(el.get("kind", "")).strip()
        x, y = el.get("x"), el.get("y")
        if not eid or eid in pos or kind not in kinds:
            raise ValueError("element ids unique, kind known")
        if not all(isinstance(v, (int, float)) for v in (x, y)):
            raise ValueError("element coordinates must be numbers")
        if not (margin <= x <= 1 - margin and margin <= y <= 1 - margin):
            raise ValueError(f"element outside safe area: {eid}")
        pos[eid] = (kind, float(x), float(y))
    if not pos:
        raise ValueError("need at least one element")
    checked = []
    for hand, prop, max_dist in grips:
        if hand not in pos or prop not in pos or hand == prop:
            raise ValueError("grip endpoints must be distinct elements")
        if pos[hand][0] != "hand" or pos[prop][0] != "prop":
            raise ValueError("grip must join a hand to a prop")
        if not isinstance(max_dist, (int, float)) or max_dist <= 0:
            raise ValueError("grip max distance must be positive")
        dx = (pos[hand][1] - pos[prop][1]) * width
        dy = (pos[hand][2] - pos[prop][2]) * height
        dist = round((dx * dx + dy * dy) ** 0.5, 2)
        if dist > max_dist:
            raise ValueError(f"grip too far: {hand}->{prop} {dist}px")
        checked.append({"hand": hand, "prop": prop, "distance_px": dist})
    return {"ok": True, "elements": len(pos), "grips": checked,
            "margin": margin, "local_only": True}


# First-person POV cartoon shots (haiderfarooq3/toon-pov study,
# MIT -- studied 2026-12-07, model only, no code copied): the
# camera IS the character. The viewer sees the facing
# character's big expressive face react on the spoken word,
# the viewer's own hands at the bottom of the frame holding a
# prop, and captions appearing word by word mid-frame.
_POV_LOOKS = {
    "day": {"sky_top": (122, 178, 222), "sky_bottom": (214, 232, 240),
            "ground": (118, 148, 92), "glow": (255, 244, 200),
            "glow_xy": (0.78, 0.16)},
    "morning": {"sky_top": (150, 190, 222),
                "sky_bottom": (232, 226, 205),
                "ground": (130, 150, 100), "glow": (255, 230, 170),
                "glow_xy": (0.72, 0.20)},
    "golden": {"sky_top": (226, 158, 82),
               "sky_bottom": (250, 212, 148),
               "ground": (138, 108, 66), "glow": (255, 214, 120),
               "glow_xy": (0.76, 0.18)},
    "dusk": {"sky_top": (72, 70, 120),
             "sky_bottom": (214, 140, 110),
             "ground": (88, 76, 80), "glow": (255, 170, 110),
             "glow_xy": (0.74, 0.22)},
    "night": {"sky_top": (14, 22, 46), "sky_bottom": (46, 58, 94),
              "ground": (22, 28, 42), "glow": (198, 208, 255),
              "glow_xy": (0.78, 0.16)},
    "lamp": {"sky_top": (20, 18, 34), "sky_bottom": (56, 44, 40),
             "ground": (38, 30, 26), "glow": (255, 188, 88),
             "glow_xy": (0.22, 0.24)},
    "fridge": {"sky_top": (28, 38, 46),
               "sky_bottom": (88, 118, 128),
               "ground": (48, 58, 62), "glow": (188, 228, 233),
               "glow_xy": (0.80, 0.30)},
    "storm": {"sky_top": (58, 70, 84),
              "sky_bottom": (108, 120, 132),
              "ground": (68, 76, 82), "glow": (218, 223, 233),
              "glow_xy": (0.76, 0.14)},
}

# The face expressions toon-pov draws on the spoken word.
_POV_EXPRESSIONS = ("neutral", "smile", "sad", "cry", "shock",
                    "awe", "tired", "determined")

# Props the viewer's own hands can hold; each is drawn from
# shapes at the prop point, with the hands closing over it.
_POV_PROPS = ("pan", "letter", "mug", "lantern", "pick")

_POV_SKIN = (232, 196, 158)
_POV_SKIN_DARK = (214, 172, 132)
_POV_HAIR = (70, 48, 32)
_POV_COAT = (96, 52, 72)
_POV_INK = (18, 20, 26)
_POV_CAPTION = (255, 255, 255)
_POV_CAPTION_WORD = (255, 210, 31)
_POV_SAFE = (120, 120, 120)


def _pov_word_key(word):
    return str(word).strip(".,!?;:'\"()").lower()


def pov_shot_plan(lines, duration_s, fps=24, width=540, height=960,
                  margin=0.05, grip_max_px=None,
                  min_pace_wps=1.5, max_pace_wps=5.0,
                  min_reaction_gap_frames=6, max_lines=40):
    """Plan first-person POV cartoon shots for spoken lines.

    The haiderfarooq3/toon-pov model (MIT -- studied
    2026-12-07, model only, no code copied): one shot per
    spoken line, the camera is the character, the facing
    character's face reacts on the spoken word, the viewer's
    own hands hold a prop at the bottom of the frame, and the
    caption appears word by word mid-frame. The plan checks
    the shot geometry with the toon-pov check step:

    - lines tile the shot with hard cuts on line boundaries:
      the first starts at 0, each starts where the previous
      ends, the last ends at the duration.
    - the speaking pace stays inside ``min_pace_wps`` ..
      ``max_pace_wps`` words per second, so a line is neither
      mumbled nor rushed.
    - the facing character's face is a circle fully inside
      the frame -- a face cut by a frame edge is refused --
      and its centre, the hands, the prop and the caption all
      sit inside the safe area, with every held prop gripped:
      each grip point must lie within ``grip_max_px`` of its
      hand (a two-handed prop puts each hand on its own
      handle). This reuses ``safe_area_grip_plan``; the face
      circle and the reaction rules below are this plan's own.
    - a reaction changes the face on a spoken word: the word
      must occur in the line (``occurrence`` picks which one),
      the face may change at most 3 frames before the word
      starts and never after it, two changes stay at least
      ``min_reaction_gap_frames`` apart (faces act, they
      never snap), and a change must actually change the
      expression the face already wears.

    A line is ``{"id", "text", "t0", "t1", "look", "face":
    {"expression", "x", "y", "r"}, "hands": [{"x", "y"}],
    "prop": {"name", "x", "y", "grip": "left"|"right"|"both",
    "grip_points": [[x, y], ...]}, "caption": {"x", "y"},
    "reactions": [{"word", "at", "expression", "occurrence"}]}``;
    only ``id``, ``text``, ``t0``, ``t1``, ``face``, ``hands``,
    ``prop`` and ``caption`` are required (``look`` defaults
    to "day", ``reactions`` to no change). Coordinates are
    fractions of the frame; ``r`` is the face radius as a
    fraction of the width. Returns ``{"ok": True,
    "fingerprint": ...}`` or ``{"ok": False, "errors": [...]}``.
    """
    import hashlib
    import json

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
    if not _scene_json_number(margin) \
            or not 0 <= float(margin) < 0.5:
        errors.append("margin must be a number in [0, 0.5)")
        return plan
    margin = float(margin)
    if grip_max_px is None:
        grip_max_px = round(width * 0.10)
    if not _scene_json_number(grip_max_px) \
            or float(grip_max_px) <= 0:
        errors.append("grip_max_px must be a positive number")
        return plan
    grip_max_px = float(grip_max_px)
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
    if not isinstance(min_reaction_gap_frames, int) \
            or isinstance(min_reaction_gap_frames, bool) \
            or not 1 <= min_reaction_gap_frames <= 60:
        errors.append("min_reaction_gap_frames must be an "
                      "integer 1..60")
        return plan
    if not isinstance(max_lines, int) \
            or isinstance(max_lines, bool) \
            or not 1 <= max_lines <= 100:
        errors.append("max_lines must be an integer 1..100")
        return plan
    if not isinstance(lines, (list, tuple)) or not lines:
        errors.append("lines must be a non-empty list")
        return plan
    if len(lines) > max_lines:
        errors.append(str(len(lines)) + " lines over max_lines "
                      + str(max_lines))
        return plan
    try:
        lines_in = json.loads(json.dumps(lines))
    except (TypeError, ValueError):
        errors.append("lines must be JSON-serialisable")
        return plan
    computed = []
    seen_ids = set()
    cursor = 0.0
    reaction_count = 0
    for li, line in enumerate(lines):
        ltag = "line " + str(li)
        if not isinstance(line, dict):
            errors.append(ltag + " must be a dict")
            return plan
        lid = line.get("id")
        if not isinstance(lid, str) or not lid.strip():
            errors.append(ltag + " needs a non-empty id")
            return plan
        if lid in seen_ids:
            errors.append("duplicate line id " + repr(lid))
            return plan
        seen_ids.add(lid)
        text = line.get("text")
        if not isinstance(text, str) or not text.strip():
            errors.append(ltag + " " + repr(lid)
                          + " needs non-empty spoken text")
            return plan
        t0 = line.get("t0")
        t1 = line.get("t1")
        if not _scene_json_number(t0) \
                or not _scene_json_number(t1):
            errors.append(ltag + " " + repr(lid)
                          + " needs numeric t0/t1")
            return plan
        t0, t1 = float(t0), float(t1)
        if not 0.0 <= t0 < t1 <= duration_s:
            errors.append(ltag + " " + repr(lid)
                          + " must satisfy 0 <= t0 < t1 "
                          + "<= shot duration "
                          + str(round(duration_s, 3)))
            return plan
        if abs(t0 - cursor) > 1e-9:
            errors.append(ltag + " " + repr(lid)
                          + " starts at " + str(t0)
                          + " s but the previous line ends at "
                          + str(round(cursor, 3))
                          + " s -- lines must tile the shot "
                          + "with hard cuts, no gaps")
            return plan
        cursor = t1
        words = text.split()
        pace = len(words) / (t1 - t0)
        if pace < min_pace_wps - 1e-9 \
                or pace > max_pace_wps + 1e-9:
            errors.append(ltag + " " + repr(lid)
                          + " speaks at "
                          + str(round(pace, 2))
                          + " words/s, outside "
                          + str(min_pace_wps) + ".."
                          + str(max_pace_wps)
                          + " -- a line is neither mumbled "
                          + "nor rushed")
            return plan
        look = line.get("look", "day")
        if look not in _POV_LOOKS:
            errors.append(ltag + " " + repr(lid)
                          + " look must be one of "
                          + ", ".join(sorted(_POV_LOOKS)))
            return plan
        face = line.get("face")
        if not isinstance(face, dict):
            errors.append(ltag + " " + repr(lid)
                          + " needs a face dict")
            return plan
        expression = face.get("expression")
        if expression not in _POV_EXPRESSIONS:
            errors.append(ltag + " " + repr(lid)
                          + " face expression must be one of "
                          + ", ".join(_POV_EXPRESSIONS))
            return plan
        fx, fy, fr = face.get("x"), face.get("y"), face.get("r")
        if not all(_scene_json_number(v)
                   for v in (fx, fy, fr)):
            errors.append(ltag + " " + repr(lid)
                          + " face needs numeric x/y/r")
            return plan
        fx, fy, fr = float(fx), float(fy), float(fr)
        if not 0 < fr <= 0.3:
            errors.append(ltag + " " + repr(lid)
                          + " face radius must be in (0, 0.3]")
            return plan
        if fx - fr < 0 or fx + fr > 1 or fy - fr < 0 \
                or fy + fr > 1:
            errors.append(ltag + " " + repr(lid)
                          + " face is cut by the frame edge "
                          + "-- the whole face must stay in "
                          + "frame")
            return plan
        hands = line.get("hands")
        if not isinstance(hands, (list, tuple)) \
                or not 1 <= len(hands) <= 2:
            errors.append(ltag + " " + repr(lid)
                          + " needs 1 or 2 viewer hands")
            return plan
        hand_pts = []
        for hi, hand in enumerate(hands):
            if not isinstance(hand, dict):
                errors.append(ltag + " " + repr(lid)
                              + " hand " + str(hi)
                              + " must be a dict")
                return plan
            hx, hy = hand.get("x"), hand.get("y")
            if not all(_scene_json_number(v)
                       for v in (hx, hy)):
                errors.append(ltag + " " + repr(lid)
                              + " hand " + str(hi)
                              + " needs numeric x/y")
                return plan
            hand_pts.append((float(hx), float(hy)))
        prop = line.get("prop")
        if not isinstance(prop, dict):
            errors.append(ltag + " " + repr(lid)
                          + " needs a prop dict")
            return plan
        pname = prop.get("name")
        if pname not in _POV_PROPS:
            errors.append(ltag + " " + repr(lid)
                          + " prop name must be one of "
                          + ", ".join(_POV_PROPS))
            return plan
        px, py = prop.get("x"), prop.get("y")
        if not all(_scene_json_number(v) for v in (px, py)):
            errors.append(ltag + " " + repr(lid)
                          + " prop needs numeric x/y")
            return plan
        px, py = float(px), float(py)
        grip = prop.get("grip", "right")
        if grip not in ("left", "right", "both"):
            errors.append(ltag + " " + repr(lid)
                          + " prop grip must be 'left', "
                          + "'right' or 'both'")
            return plan
        if grip == "both" and len(hand_pts) != 2:
            errors.append(ltag + " " + repr(lid)
                          + " a two-handed prop needs exactly "
                          + "2 viewer hands")
            return plan
        grip_points = prop.get("grip_points")
        if grip_points is None:
            if grip == "both":
                grip_points = [[round(px - 0.07, 6), py],
                               [round(px + 0.07, 6), py]]
            else:
                grip_points = [[px, py]]
        if not isinstance(grip_points, (list, tuple)) \
                or len(grip_points) != (2 if grip == "both"
                                        else 1):
            errors.append(ltag + " " + repr(lid)
                          + " grip 'both' needs exactly 2 grip "
                          + "points, a one-handed grip needs 1")
            return plan
        grip_pts = []
        for gi, gp in enumerate(grip_points):
            if not isinstance(gp, (list, tuple)) \
                    or len(gp) != 2 \
                    or not all(_scene_json_number(v)
                               for v in gp):
                errors.append(ltag + " " + repr(lid)
                              + " grip point " + str(gi)
                              + " needs numeric [x, y]")
                return plan
            grip_pts.append((float(gp[0]), float(gp[1])))
        # Grip points pair by x order: the left hand takes the
        # left grip point, the right hand the right one.
        grip_pts.sort(key=lambda p: p[0])
        caption = line.get("caption")
        if not isinstance(caption, dict):
            errors.append(ltag + " " + repr(lid)
                          + " needs a caption dict")
            return plan
        capx, capy = caption.get("x"), caption.get("y")
        if not all(_scene_json_number(v) for v in (capx, capy)):
            errors.append(ltag + " " + repr(lid)
                          + " caption needs numeric x/y")
            return plan
        capx, capy = float(capx), float(capy)
        # The toon-pov check step, reused: face centre, hands,
        # prop, grip points and caption inside the safe area,
        # and every grip point within reach of its hand.
        ordered_hands = sorted(hand_pts, key=lambda p: p[0])
        elements = [{"id": "face", "kind": "head",
                     "x": fx, "y": fy},
                    {"id": "prop", "kind": "prop",
                     "x": px, "y": py},
                    {"id": "caption", "kind": "caption",
                     "x": capx, "y": capy}]
        for hi, (hx, hy) in enumerate(hand_pts):
            elements.append({"id": "hand" + str(hi),
                             "kind": "hand", "x": hx, "y": hy})
        for gi, (gx, gy) in enumerate(grip_pts):
            elements.append({"id": "grip" + str(gi),
                             "kind": "prop", "x": gx, "y": gy})
        if grip == "both":
            # Pair by x order: the left hand takes the left
            # grip point, the right hand the right one.
            left_hand = "hand" + str(
                hand_pts.index(ordered_hands[0]))
            right_hand = "hand" + str(
                hand_pts.index(ordered_hands[-1]))
            grips = [(left_hand, "grip0", grip_max_px),
                     (right_hand, "grip1", grip_max_px)]
        elif grip == "left":
            hand_id = "hand" + str(
                hand_pts.index(ordered_hands[0]))
            grips = [(hand_id, "grip0", grip_max_px)]
        else:
            hand_id = "hand" + str(
                hand_pts.index(ordered_hands[-1]))
            grips = [(hand_id, "grip0", grip_max_px)]
        try:
            safe_area_grip_plan(elements, grips, width, height,
                                margin=margin)
        except ValueError as exc:
            errors.append(ltag + " " + repr(lid) + ": " + str(exc))
            return plan
        # Word timing: words run evenly at the line's pace.
        word_times = []
        for wi, word in enumerate(words):
            word_times.append(
                {"word": word,
                 "t0": round(t0 + wi / pace, 6),
                 "t1": round(t0 + (wi + 1) / pace, 6)})
        reactions_in = line.get("reactions", [])
        if not isinstance(reactions_in, (list, tuple)):
            errors.append(ltag + " " + repr(lid)
                          + " reactions must be a list")
            return plan
        reactions = []
        for ri, reaction in enumerate(reactions_in):
            rtag = ltag + " reaction " + str(ri)
            if not isinstance(reaction, dict):
                errors.append(rtag + " must be a dict")
                return plan
            word = reaction.get("word")
            if not isinstance(word, str) or not word.strip():
                errors.append(rtag + " needs a non-empty word")
                return plan
            rexpr = reaction.get("expression")
            if rexpr not in _POV_EXPRESSIONS:
                errors.append(rtag + " expression must be one "
                              "of " + ", ".join(_POV_EXPRESSIONS))
                return plan
            at = reaction.get("at")
            if not _scene_json_number(at):
                errors.append(rtag + " needs a numeric at")
                return plan
            at = float(at)
            if not t0 <= at <= t1:
                errors.append(rtag + " " + repr(word)
                              + " must fall inside its line "
                              + str(round(t0, 3)) + ".."
                              + str(round(t1, 3)) + " s")
                return plan
            occurrence = reaction.get("occurrence", 1)
            if not isinstance(occurrence, int) \
                    or isinstance(occurrence, bool) \
                    or occurrence < 1:
                errors.append(rtag + " occurrence must be a "
                              "positive integer")
                return plan
            key = _pov_word_key(word)
            hits = [wi for wi, entry in enumerate(word_times)
                    if _pov_word_key(entry["word"]) == key]
            if occurrence > len(hits):
                errors.append(rtag + " word " + repr(word)
                              + " occurs " + str(len(hits))
                              + " time(s) in the line, so "
                              + "occurrence " + str(occurrence)
                              + " does not exist")
                return plan
            wi = hits[occurrence - 1]
            word_start = word_times[wi]["t0"]
            lead = word_start - at
            if lead < -1e-9 or lead > 3.0 / fps + 1e-9:
                errors.append(rtag + " word " + repr(word)
                              + " is spoken at "
                              + str(word_start) + " s, but the "
                              + "face changes at " + str(at)
                              + " s -- a reaction may lead its "
                              + "word by at most 3 frames and "
                              + "never follow it")
                return plan
            reactions.append(
                {"word": word, "occurrence": occurrence,
                 "at": round(at, 6), "expression": rexpr,
                 "word_t": word_start,
                 "lead_frames": int(round(lead * fps))})
        reactions.sort(key=lambda entry: entry["at"])
        current = expression
        prev_at = None
        for entry in reactions:
            if entry["expression"] == current:
                errors.append(ltag + " " + repr(lid)
                              + " reaction at "
                              + str(entry["at"]) + " s repeats "
                              + "the expression the face "
                              + "already wears (" + current
                              + ") -- a reaction must change "
                              + "the face")
                return plan
            current = entry["expression"]
            if prev_at is not None \
                    and entry["at"] - prev_at \
                    < min_reaction_gap_frames / fps - 1e-9:
                errors.append(ltag + " " + repr(lid)
                              + " reactions at "
                              + str(prev_at) + " s and "
                              + str(entry["at"])
                              + " s are closer than "
                              + str(min_reaction_gap_frames)
                              + " frames -- faces act, they "
                              + "never snap")
                return plan
            prev_at = entry["at"]
        reaction_count += len(reactions)
        timeline = [{"at": round(t0, 6),
                     "expression": expression}]
        for entry in reactions:
            timeline.append({"at": entry["at"],
                             "expression": entry["expression"]})
        computed.append(
            {"id": lid, "text": text, "t0": round(t0, 6),
             "t1": round(t1, 6), "look": look,
             "pace_wps": round(pace, 3),
             "face": {"expression": expression,
                      "x": fx, "y": fy, "r": fr,
                      "cx_px": round(fx * width, 2),
                      "cy_px": round(fy * height, 2),
                      "r_px": round(fr * width, 2)},
             "hands": [{"x": hx, "y": hy,
                        "x_px": round(hx * width, 2),
                        "y_px": round(hy * height, 2)}
                       for hx, hy in hand_pts],
             "prop": {"name": pname, "x": px, "y": py,
                      "grip": grip,
                      "x_px": round(px * width, 2),
                      "y_px": round(py * height, 2),
                      "grip_points": [
                          {"x": gx, "y": gy,
                           "x_px": round(gx * width, 2),
                           "y_px": round(gy * height, 2)}
                          for gx, gy in grip_pts]},
             "caption": {"x": capx, "y": capy,
                         "x_px": round(capx * width, 2),
                         "y_px": round(capy * height, 2)},
             "words": word_times,
             "reactions": reactions,
             "expression_timeline": timeline})
    if abs(cursor - duration_s) > 1e-9:
        errors.append("lines end at " + str(round(cursor, 3))
                      + " s but the shot is "
                      + str(round(duration_s, 3))
                      + " s -- the last line must end at the "
                      + "duration")
        return plan
    total_frames = int(round(duration_s * fps))
    fingerprint = hashlib.sha256(json.dumps(
        {"lines_in": lines_in,
         "params": {"fps": fps, "width": width, "height": height,
                    "margin": margin, "grip_max_px": grip_max_px,
                    "min_pace_wps": min_pace_wps,
                    "max_pace_wps": max_pace_wps,
                    "min_reaction_gap_frames":
                        min_reaction_gap_frames,
                    "max_lines": max_lines},
         "lines": computed,
         "duration_s": round(duration_s, 6),
         "total_frames": total_frames},
        sort_keys=True, ensure_ascii=False).encode(
            "utf-8")).hexdigest()
    return {"ok": True, "lines_in": lines_in, "lines": computed,
            "fps": fps, "width": width, "height": height,
            "margin": margin, "grip_max_px": grip_max_px,
            "min_pace_wps": min_pace_wps,
            "max_pace_wps": max_pace_wps,
            "min_reaction_gap_frames": min_reaction_gap_frames,
            "max_lines": max_lines,
            "duration_s": round(duration_s, 6),
            "total_frames": total_frames,
            "line_count": len(computed),
            "reaction_count": reaction_count,
            "fingerprint": fingerprint,
            "local_only": True, "paid_routes": False,
            "network_routes": False}


def _pov_expression_at(line, t):
    """The face expression a POV line wears at time ``t``."""
    current = line["face"]["expression"]
    for step in line["expression_timeline"]:
        if step["at"] <= t + 1e-9:
            current = step["expression"]
        else:
            break
    return current


def _pov_draw_prop(draw, name, x, y, s):
    """Draw a held prop from shapes at (x, y), size ``s``."""
    if name == "pan":
        draw.ellipse([x - s, y - s * 0.55, x + s, y + s * 0.55],
                     fill=(58, 58, 64), outline=_POV_INK, width=2)
        draw.ellipse([x - s * 0.7, y - s * 0.35,
                      x + s * 0.7, y + s * 0.35],
                     fill=(120, 120, 128))
        draw.rectangle([x + s * 0.7, y - s * 0.12,
                        x + s * 2.1, y + s * 0.12],
                       fill=(70, 48, 32))
    elif name == "letter":
        draw.rectangle([x - s * 0.8, y - s * 0.55,
                        x + s * 0.8, y + s * 0.55],
                       fill=(246, 242, 228), outline=_POV_INK,
                       width=2)
        draw.line([(x - s * 0.6, y - s * 0.15),
                   (x + s * 0.6, y - s * 0.15)],
                  fill=(150, 148, 140), width=2)
        draw.line([(x - s * 0.6, y + s * 0.15),
                   (x + s * 0.6, y + s * 0.15)],
                  fill=(150, 148, 140), width=2)
    elif name == "mug":
        draw.rounded_rectangle(
            [x - s * 0.55, y - s * 0.6, x + s * 0.55, y + s * 0.6],
            radius=int(s * 0.18), fill=(178, 58, 48),
            outline=_POV_INK, width=2)
        draw.arc([x + s * 0.45, y - s * 0.3, x + s * 1.05,
                  y + s * 0.3], 270, 90, fill=_POV_INK, width=3)
    elif name == "lantern":
        draw.rounded_rectangle(
            [x - s * 0.5, y - s * 0.7, x + s * 0.5, y + s * 0.7],
            radius=int(s * 0.15), fill=(44, 40, 52),
            outline=_POV_INK, width=2)
        draw.ellipse([x - s * 0.28, y - s * 0.42,
                      x + s * 0.28, y + s * 0.42],
                     fill=(255, 196, 96))
    elif name == "pick":
        draw.line([(x - s * 0.5, y + s * 0.9),
                   (x + s * 0.5, y - s * 0.9)],
                  fill=(96, 70, 44), width=max(3, int(s * 0.12)))
        draw.arc([x - s, y - s * 0.9, x + s, y + s * 0.1],
                 180, 360, fill=(90, 90, 96), width=max(3, int(s * 0.12)))


def draw_pov_shot_frame(plan, t):
    """Draw one first-person POV cartoon frame at time ``t``.

    The facing character's big front-facing face (expression
    from the line's timeline at ``t``), the viewer's own hands
    at the bottom of the frame closing over the held prop, the
    spoken words appearing word by word at the caption point
    (the word being spoken is gold), the look's painted sky
    and ground with its glow, a gentle push-in over the line,
    and the dashed safe-area frame. Pure function of
    (plan, t). Returns a uint8 NumPy array (height, width, 3).
    """
    import numpy as np
    from PIL import Image, ImageDraw

    if not isinstance(plan, dict) or not plan.get("ok") \
            or "fingerprint" not in plan:
        errors = plan.get("errors") \
            if isinstance(plan, dict) \
            else ["pov shot plan must be a dict"]
        raise ValueError("pov shot plan not ok: "
                         + "; ".join(errors))
    if not _scene_json_number(t):
        raise ValueError("t must be a number")
    width = plan["width"]
    height = plan["height"]
    duration = plan["duration_s"]
    t = max(0.0, min(float(t), duration - 1e-6))
    line = plan["lines"][-1]
    for entry in plan["lines"]:
        if entry["t0"] - 1e-9 <= t < entry["t1"] - 1e-9:
            line = entry
            break
    look = _POV_LOOKS[line["look"]]
    # Painted set: sky gradient over the ground band.
    horizon = int(height * 0.62)
    top = np.array(look["sky_top"], dtype=np.float32)
    bottom = np.array(look["sky_bottom"], dtype=np.float32)
    sky_rows = np.linspace(0.0, 1.0, max(1, horizon),
                           dtype=np.float32)[:, None]
    sky = (top[None, :] * (1.0 - sky_rows)
           + bottom[None, :] * sky_rows)
    frame = np.zeros((height, width, 3), dtype=np.uint8)
    frame[:horizon, :] = np.clip(
        np.repeat(sky[:, None, :], width, axis=1), 0, 255
        ).astype(np.uint8)
    frame[horizon:, :] = look["ground"]
    img = Image.fromarray(frame)
    draw = ImageDraw.Draw(img)
    # The look's glow: a soft light that sets the mood.
    gx = int(look["glow_xy"][0] * width)
    gy = int(look["glow_xy"][1] * height)
    glow_r = int(width * 0.30)
    for step in range(3, 0, -1):
        rr = glow_r * step // 3
        shade = tuple(
            int(c * (0.40 + 0.15 * (4 - step)))
            for c in look["glow"])
        shade = tuple(min(255, v) for v in shade)
        draw.ellipse([gx - rr, gy - rr, gx + rr, gy + rr],
                     fill=shade)
    draw.ellipse([gx - glow_r // 3, gy - glow_r // 3,
                  gx + glow_r // 3, gy + glow_r // 3],
                 fill=look["glow"])
    # Gentle push-in over the line: the face grows a little.
    progress = (t - line["t0"]) / max(
        1e-9, line["t1"] - line["t0"])
    face = line["face"]
    fx = face["cx_px"]
    fy = face["cy_px"]
    fr = face["r_px"] * (1.0 + 0.03 * progress)
    # Shoulders first, so the head draws over them.
    shoulder_y0 = fy + fr * 0.72
    shoulder_y1 = fy + fr * 1.55
    draw.rounded_rectangle(
        [fx - fr * 1.15, shoulder_y0, fx + fr * 1.15,
         shoulder_y1], radius=int(fr * 0.25), fill=_POV_COAT)
    draw.line([(fx, shoulder_y0 + fr * 0.10),
               (fx - fr * 0.28, shoulder_y0 + fr * 0.42)],
              fill=_POV_INK, width=2)
    draw.line([(fx, shoulder_y0 + fr * 0.10),
               (fx + fr * 0.28, shoulder_y0 + fr * 0.42)],
              fill=_POV_INK, width=2)
    # Head, hair, and the face that acts on the spoken word.
    expression = _pov_expression_at(line, t)
    draw.ellipse([fx - fr, fy - fr, fx + fr, fy + fr],
                 fill=_POV_SKIN, outline=_POV_INK, width=2)
    draw.pieslice([fx - fr, fy - fr, fx + fr, fy + fr],
                  180, 360, fill=_POV_HAIR)
    draw.arc([fx - fr, fy - fr, fx + fr, fy + fr], 180, 360,
             fill=_POV_INK, width=2)
    blink = (t % 3.0) >= 2.88
    eye_w = fr * 0.30
    eye_h = fr * 0.19 if expression == "tired" else fr * 0.38
    for side in (-1, 1):
        ex = fx + side * fr * 0.36
        ey = fy - fr * 0.02
        if blink:
            draw.line([(ex - eye_w / 2, ey),
                       (ex + eye_w / 2, ey)],
                      fill=_POV_INK, width=2)
            continue
        draw.ellipse([ex - eye_w / 2, ey - eye_h,
                      ex + eye_w / 2, ey + eye_h],
                     fill=(255, 255, 255), outline=_POV_INK,
                     width=1)
        draw.ellipse([ex - fr * 0.075, ey - fr * 0.09,
                      ex + fr * 0.075, ey + fr * 0.09],
                     fill=_POV_INK)
    # Brows: sad lifts the inner ends, determined drops them,
    # shock and awe lift the whole brow.
    brow_y = fy - fr * 0.48
    brow_lift = {"shock": -fr * 0.10, "awe": -fr * 0.08}.get(
        expression, 0.0)
    brow_dy = {"sad": fr * 0.10, "cry": fr * 0.10,
               "determined": -fr * 0.10}.get(expression, 0.0)
    for side in (-1, 1):
        bx0 = fx + side * fr * 0.52
        bx1 = fx + side * fr * 0.20
        draw.line([(bx0, brow_y + brow_lift),
                   (bx1, brow_y + brow_lift + brow_dy)],
                  fill=_POV_INK, width=3)
    # Mouth: the expression's shape, at the chin.
    mx = fx
    my = fy + fr * 0.45
    mw = fr * 0.34
    if expression == "smile":
        draw.arc([mx - mw, my - mw * 0.45, mx + mw,
                  my + mw * 0.75], 20, 160, fill=_POV_INK,
                 width=3)
    elif expression in ("sad", "cry"):
        draw.arc([mx - mw, my - mw * 0.30, mx + mw,
                  my + mw * 0.90], 200, 340, fill=_POV_INK,
                 width=3)
        if expression == "cry":
            for side in (-1, 1):
                tx = fx + side * fr * 0.36
                ty = fy + fr * 0.30
                draw.ellipse([tx - fr * 0.05, ty,
                              tx + fr * 0.05, ty + fr * 0.14],
                             fill=(140, 190, 230))
    elif expression == "shock":
        draw.ellipse([mx - mw * 0.45, my - mw * 0.55,
                      mx + mw * 0.45, my + mw * 0.55],
                     fill=(60, 20, 24), outline=_POV_INK,
                     width=2)
    elif expression == "awe":
        draw.ellipse([mx - mw * 0.34, my - mw * 0.40,
                      mx + mw * 0.34, my + mw * 0.40],
                     fill=(60, 20, 24), outline=_POV_INK,
                     width=2)
    elif expression == "determined":
        draw.line([(mx - mw, my), (mx + mw, my)],
                  fill=_POV_INK, width=3)
    else:  # neutral, tired
        draw.line([(mx - mw * 0.7, my), (mx + mw * 0.7, my)],
                  fill=_POV_INK, width=2)
    # The viewer's own hands close over the held prop.
    prop = line["prop"]
    prop_s = width * 0.07
    _pov_draw_prop(draw, prop["name"], prop["x_px"],
                   prop["y_px"], prop_s)
    hand_w = width * 0.15
    hand_h = height * 0.055
    for hand in line["hands"]:
        hx = hand["x_px"]
        hy = hand["y_px"]
        draw.rounded_rectangle(
            [hx - hand_w / 2, hy - hand_h / 2,
             hx + hand_w / 2, hy + hand_h / 2],
            radius=int(hand_h * 0.45), fill=_POV_SKIN_DARK,
            outline=_POV_INK, width=2)
        for fi in range(3):
            fx0 = hx - hand_w * 0.22 + fi * hand_w * 0.22
            draw.line([(fx0, hy - hand_h * 0.18),
                       (fx0, hy + hand_h * 0.18)],
                      fill=_POV_INK, width=1)
    # Captions appear word by word; the spoken word is gold.
    words = line["words"]
    if words:
        size = max(12, round(height * 0.030))
        font = _cached_font_bold(size, bold=True)
        total = sum(draw.textlength(w["word"] + " ", font=font)
                    for w in words)
        while total > width * 0.90 and size > 10:
            size -= 1
            font = _cached_font_bold(size, bold=True)
            total = sum(draw.textlength(w["word"] + " ",
                                        font=font)
                        for w in words)
        cx = line["caption"]["x_px"]
        cy = line["caption"]["y_px"]
        x = cx - total / 2
        for entry in words:
            if t < entry["t0"] - 1e-9:
                break
            colour = _POV_CAPTION_WORD \
                if entry["t0"] - 1e-9 <= t < entry["t1"] - 1e-9 \
                else _POV_CAPTION
            draw.text((x, cy), entry["word"], font=font,
                      fill=colour, stroke_width=2,
                      stroke_fill=_POV_INK)
            x += draw.textlength(entry["word"] + " ", font=font)
    # Dashed safe-area frame + shot label.
    m = int(round(width * plan["margin"]))
    dash, gap = 8, 6
    for x0 in range(m, width - m, dash + gap):
        draw.line([(x0, m), (min(x0 + dash, width - m), m)],
                  fill=_POV_SAFE, width=1)
        draw.line([(x0, height - m),
                   (min(x0 + dash, width - m), height - m)],
                  fill=_POV_SAFE, width=1)
    for y0 in range(m, height - m, dash + gap):
        draw.line([(m, y0), (m, min(y0 + dash, height - m))],
                  fill=_POV_SAFE, width=1)
        draw.line([(width - m, y0),
                   (width - m, min(y0 + dash, height - m))],
                  fill=_POV_SAFE, width=1)
    label_font = _cached_font(max(11, round(height * 0.014)))
    draw.text((m + 4, m + 4),
              line["id"] + " · " + line["look"] + " · "
              + str(round(t, 2)) + "s", font=label_font,
              fill=_POV_INK, stroke_width=2,
              stroke_fill=(255, 255, 255))
    return np.asarray(img)


def pov_shot_frame_hash(plan, t):
    """SHA-256 of one POV shot frame's raw pixels."""
    return _frame_sha256(draw_pov_shot_frame(plan, t))


def render_pov_shot_reel(plan, out_dir,
                         filename="pov_shot.mp4",
                         overwrite=False, t0=None, t1=None):
    """Render the POV shots with reacting faces to MP4 + JSON.

    The render is refused unless the plan is ``ok`` and a fresh
    recomputation from its inputs reproduces its fingerprint
    and lines. ``t0``/``t1`` render one window (the skill's own
    workflow tests a short span before the full render) and
    default to the whole shot. Before encoding, the mid-window
    frame hash is computed twice and compared, proving the
    render path is deterministic. Frames stream to a local
    ffmpeg (libx264, yuv444p, crf 8, one thread, faststart, no
    audio). A ``pov_shot.json`` is written next to the MP4
    with every line, its words, reactions and expression
    timeline, for review without playing the video. Returns
    a JSON-serialisable report. Refuses to overwrite an
    existing MP4 unless ``overwrite=True``.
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
            else ["pov shot plan must be a dict"]
        raise ValueError("pov shot plan not ok: "
                         + "; ".join(errors))
    expect = pov_shot_plan(
        plan["lines_in"], plan["duration_s"], fps=plan["fps"],
        width=plan["width"], height=plan["height"],
        margin=plan["margin"], grip_max_px=plan["grip_max_px"],
        min_pace_wps=plan["min_pace_wps"],
        max_pace_wps=plan["max_pace_wps"],
        min_reaction_gap_frames=plan["min_reaction_gap_frames"],
        max_lines=plan["max_lines"])
    if not expect["ok"] or expect["fingerprint"] \
            != plan["fingerprint"]:
        raise ValueError(
            "pov shot plan fingerprint mismatch: "
            "the embedded inputs do not match the plan")
    if expect["lines"] != plan["lines"]:
        raise ValueError(
            "pov shot plan lines mismatch: "
            "the embedded lines do not match the plan")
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
        arr = np.asarray(draw_pov_shot_frame(plan, t))
        if arr.shape != (height, width, 3) \
                or arr.dtype != np.uint8:
            raise ValueError(
                "draw_pov_shot_frame must return "
                "a uint8 array of shape (" + str(height) + ", "
                + str(width) + ", 3), got shape " + str(arr.shape)
                + " dtype " + str(arr.dtype))
        return arr

    mid = (t0 + t1) / 2
    deterministic = (pov_shot_frame_hash(plan, mid)
                     == pov_shot_frame_hash(plan, mid))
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

    shot_json = os.path.join(out_dir, "pov_shot.json")
    with open(shot_json, "w", encoding="utf-8") as fh:
        json.dump({"ok": True,
                   "lines": plan["lines"],
                   "duration_s": plan["duration_s"],
                   "total_frames": plan["total_frames"],
                   "line_count": plan["line_count"],
                   "reaction_count": plan["reaction_count"],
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
    with open(shot_json, "rb") as fh:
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
            "pov_shot_json": str(shot_json),
            "pov_shot_json_sha256": json_digest.hexdigest(),
            "line_count": plan["line_count"],
            "reaction_count": plan["reaction_count"],
            "deterministic": bool(deterministic),
            "fingerprint": plan["fingerprint"],
            "local_only": True, "paid_routes": False,
            "network_routes": False}
