"""Living Pen -- film_evidence_wall: the evidence-wall cluster.

Extracted from film_pipeline.py 2026-12-09 (dev-10min run 6 of the new
cycle, audit/refactor run): a cinematic-skill evidence-wall
documentary -- the plan, the frame draw, the frame hash and the MP4
render, plus the wall-item tile, stamp-pop, pen-circle and counter
helpers. The small shared helpers the cluster needs travel with it
through the film_word_timeline import: the JSON-number guard, the
frame-hash helper and the reel-output guard. The helpers that still
live in film_pipeline (font cache, cel shade, caption chip, caption
layout, smoothstep) are imported lazily inside the four functions
that use them -- the same deferred-import pattern film_check.py
uses -- because this module is re-exported by film_pipeline and a
top-level import would be circular. film_pipeline re-exports
everything here, so ``from film_pipeline import evidence_wall_plan``
style imports keep working.
"""

from __future__ import annotations

from film_word_timeline import (_frame_sha256, _scene_json_number,
                                _validate_reel_output)

__all__ = [
    "evidence_wall_plan",
    "draw_evidence_wall_frame",
    "evidence_wall_frame_hash",
    "render_evidence_wall_reel",
]

# ---------------------------------------------------------------------------
# Evidence-wall documentaries (Moh4696/cinematic-skill study, MIT --
# model only, no code copied): one continuous camera move over a
# cork evidence wall. Photos, torn clippings, typeset documents,
# clean cards, rolling counters, stamps, pen circles, highlighter
# swipes, red string between prints and maps are pinned to the
# wall; a spotlight follows the camera so each spoken line has
# one hero; the beat table is chronology-linted (hero years must
# not run backwards); counters roll and land, stamps pop and
# highlighters swipe exactly on the spoken word (doc.W timing).
# PIL-only -- the Pen draws with PIL/OpenCV, not Skia.
# ---------------------------------------------------------------------------
_EW_WALL_W = 1600.0
_EW_WALL_H = 2400.0
_EW_CAM_W = 720.0
_EW_CAM_H = 1280.0
_EW_EASE_S = 0.8
_EW_ITEM_KINDS = ("photo", "clipping", "document", "card",
                  "counter", "stamp", "map", "title")
_EW_MARK_KINDS = ("counter", "stamp", "highlight", "circle")
_EW_LOOKS = {
    "cork": {"wall": (174, 138, 92), "wall_dark": (148, 114, 72),
             "wall_light": (200, 164, 116),
             "paper": (250, 244, 230), "paper_dim": (232, 224, 206),
             "ink": (43, 38, 32), "dim": (120, 112, 100),
             "gold": (176, 124, 20), "red": (178, 52, 40),
             "string": (178, 52, 40), "highlight": (255, 235, 120),
             "photo_sky": (126, 146, 168), "photo_land": (96, 110, 78),
             "card_bg": (38, 36, 32), "sea": (198, 218, 234)},
    "slate": {"wall": (74, 78, 84), "wall_dark": (58, 62, 68),
              "wall_light": (94, 98, 104),
              "paper": (238, 238, 232), "paper_dim": (218, 218, 210),
              "ink": (38, 40, 44), "dim": (110, 112, 116),
              "gold": (200, 150, 60), "red": (200, 70, 60),
              "string": (220, 90, 80), "highlight": (255, 235, 120),
              "photo_sky": (110, 128, 148), "photo_land": (88, 100, 92),
              "card_bg": (30, 32, 36), "sea": (170, 196, 214)},
    "blueprint": {"wall": (32, 68, 128), "wall_dark": (24, 54, 104),
                  "wall_light": (44, 86, 152),
                  "paper": (235, 242, 250), "paper_dim": (214, 224, 236),
                  "ink": (20, 40, 80), "dim": (96, 118, 148),
                  "gold": (230, 180, 60), "red": (220, 80, 60),
                  "string": (240, 244, 250),
                  "highlight": (255, 240, 140),
                  "photo_sky": (120, 150, 190), "photo_land": (90, 120, 150),
                  "card_bg": (18, 38, 72), "sea": (170, 200, 230)},
    "night": {"wall": (24, 22, 20), "wall_dark": (16, 14, 12),
              "wall_light": (38, 34, 28),
              "paper": (240, 232, 214), "paper_dim": (220, 210, 190),
              "ink": (40, 36, 30), "dim": (120, 112, 96),
              "gold": (230, 180, 90), "red": (230, 110, 90),
              "string": (220, 90, 80), "highlight": (255, 235, 120),
              "photo_sky": (70, 80, 100), "photo_land": (60, 66, 56),
              "card_bg": (20, 18, 16), "sea": (120, 140, 160)},
}




def _ew_camera_centre(cx, cy):
    """Clamp a hero centre so the camera window stays on the wall."""
    return (round(max(_EW_CAM_W / 2.0,
                      min(_EW_WALL_W - _EW_CAM_W / 2.0, cx)), 6),
            round(max(_EW_CAM_H / 2.0,
                      min(_EW_WALL_H - _EW_CAM_H / 2.0, cy)), 6))


def _ew_item_seed(seed, item_id):
    """Stable per-item seed (never Python's randomised hash())."""
    import zlib

    return (int(seed) * 1000003
            + zlib.crc32(item_id.encode("utf-8"))) & 0x7FFFFFFF


def _ew_counter_value(rolls, item_id, t):
    """A counter's displayed value at ``t``.

    ``rolls`` is the plan's list of {item, land_t, value_from,
    value_to}: the counter sits at ``value_from`` until 0.6 s
    before its landing word, rolls to ``value_to`` over that
    0.6 s, and holds it afterwards -- it lands exactly on the
    spoken word.
    """
    # Shared helper lives in film_pipeline (deferred import:
    # this module is re-exported by film_pipeline, so a
    # top-level import would be circular -- same pattern as
    # film_check.py).
    from film_pipeline import _smoothstep

    value = 0
    for roll in rolls:
        if roll["item"] != item_id:
            continue
        land_t = roll["land_t"]
        if t < land_t - 0.6:
            return roll["value_from"]
        if t < land_t:
            u = _smoothstep((t - (land_t - 0.6)) / 0.6)
            return roll["value_from"] + (roll["value_to"]
                                         - roll["value_from"]) * u
        value = roll["value_to"]
    return value


def evidence_wall_plan(lines, items, strings=None,
                       title="Twelve seconds",
                       look="cork", duration_s=None, fps=24,
                       width=540, height=960, seed=7,
                       min_pace_wps=1.5, max_pace_wps=5.0,
                       cover_s=1.0, tail_s=0.45, max_lines=12):
    """Plan a cinematic-skill evidence-wall documentary reel.

    The Moh4696/cinematic-skill model (MIT -- studied
    2026-12-07, model only, no code copied): a narrated
    documentary built entirely from code -- "Nothing is
    generated video. Every frame is drawn by code". One
    continuous camera move over a single designed world, a
    cork evidence wall. Items are pinned to the wall:
    ``photo`` (a drawn print with a caption), ``clipping``
    (torn newspaper with a headline), ``document`` (a typeset
    page with a quote), ``card`` (a clean card with big text),
    ``counter`` (a rolling number), ``stamp`` (a red stamp),
    ``map`` (a simplified map with a route) and ``title`` (big
    distressed type). Red string links items pin to pin. A
    spotlight follows the camera so each spoken line has one
    hero: the camera eases to the hero's centre over the
    first 0.8 s of the shot and holds. The beat table is
    chronology-linted: when heroes carry a ``year``, the years
    must not run backwards across the lines. Marks land on
    the spoken word: ``{"word", "kind", "item", "value"}`` --
    a ``counter`` mark rolls its counter to ``value`` landing
    exactly on the word, a ``stamp`` mark pops its stamp on
    the word, a ``highlight`` mark swipes the document's
    quote across the word, a ``circle`` mark draws a red pen
    circle around its item across the word. Lines tile
    [cover_s, duration_s - tail_s] with hard cuts at the
    line's pace (1.5..5.0 words/s). Captions sit on the top
    paper margin (y 0.05..0.13), wrapped into at most two
    lines. Returns ``{"ok": True, "fingerprint": ...}`` or
    ``{"ok": False, "errors": [...]}``.
    """
    import hashlib
    import json
    import math

    from film_pipeline import (_PAPER_CAPTION_Y0, _PAPER_CAPTION_Y1,
                               _anatomy_wrap_caption, _cached_font,
                               _cached_font_bold)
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
    if look not in _EW_LOOKS:
        errors.append("look " + repr(look) + " must be one of "
                      + ", ".join(sorted(_EW_LOOKS)))
        return plan
    if not isinstance(max_lines, int) \
            or isinstance(max_lines, bool) \
            or not 1 <= max_lines <= 40:
        errors.append("max_lines must be an integer 1..40")
        return plan
    if not isinstance(lines, (list, tuple)) or not lines:
        errors.append("lines must be a non-empty list")
        return plan
    if len(lines) > max_lines:
        errors.append(str(len(lines)) + " lines over max_lines "
                      + str(max_lines))
        return plan
    if not isinstance(items, (list, tuple)) or not items:
        errors.append("items must be a non-empty list")
        return plan
    if strings is None:
        strings = []
    if not isinstance(strings, (list, tuple)):
        errors.append("strings must be a list")
        return plan
    try:
        lines_in = json.loads(json.dumps(lines))
        items_in = json.loads(json.dumps(items))
        strings_in = json.loads(json.dumps(strings))
    except (TypeError, ValueError):
        errors.append("lines, items and strings must be "
                      "JSON-serialisable")
        return plan
    scale = width / _EW_CAM_W
    # ---- items: validate, resolve wall geometry -------------
    by_id = {}
    resolved_items = []
    for ii, item in enumerate(items):
        itag = "item " + str(ii)
        if not isinstance(item, dict):
            errors.append(itag + " must be a dict")
            return plan
        iid = item.get("id")
        if not isinstance(iid, str) or not iid.strip():
            errors.append(itag + " needs a non-empty id")
            return plan
        if iid in by_id:
            errors.append("duplicate item id " + repr(iid))
            return plan
        kind = item.get("kind")
        if kind not in _EW_ITEM_KINDS:
            errors.append(itag + " " + repr(iid) + " kind "
                          + repr(kind) + " must be one of "
                          + ", ".join(_EW_ITEM_KINDS))
            return plan
        rect = {}
        for key in ("x", "y", "w", "h"):
            val = item.get(key)
            if not _scene_json_number(val):
                errors.append(itag + " " + repr(iid)
                              + " needs a numeric " + key)
                return plan
            rect[key] = float(val)
        if rect["x"] < 0.0 or rect["y"] < 0.0:
            errors.append(itag + " " + repr(iid)
                          + " must sit on the wall (x, y >= 0)")
            return plan
        if rect["x"] + rect["w"] > 1.0 + 1e-9 \
                or rect["y"] + rect["h"] > 1.0 + 1e-9:
            errors.append(itag + " " + repr(iid)
                          + " runs off the wall "
                          "(x + w, y + h <= 1)")
            return plan
        # A title is one line of big type, so it may be
        # shorter than a picture; every other item must be
        # big enough to read.
        min_h = 0.04 if kind == "title" else 0.06
        if rect["w"] < 0.06 or rect["h"] < min_h:
            errors.append(itag + " " + repr(iid)
                          + " is too small to read "
                          "(w >= 0.06, h >= "
                          + str(min_h) + " of the wall)")
            return plan
        rot = item.get("rot", 0)
        if not _scene_json_number(rot) \
                or not -12.0 <= float(rot) <= 12.0:
            errors.append(itag + " " + repr(iid)
                          + " rot must be a number -12..12")
            return plan
        rot = float(rot)
        year = item.get("year")
        if year is not None:
            if not isinstance(year, int) \
                    or isinstance(year, bool) \
                    or not 1800 <= year <= 2100:
                errors.append(itag + " " + repr(iid)
                              + " year must be an integer "
                              "1800..2100")
                return plan
        label = item.get("label", "")
        if not isinstance(label, str):
            errors.append(itag + " " + repr(iid)
                          + " label must be a string")
            return plan
        label = " ".join(label.split())
        resolved = {"id": iid, "kind": kind,
                    "x": rect["x"], "y": rect["y"],
                    "w": rect["w"], "h": rect["h"],
                    "rot": rot, "year": year, "label": label,
                    "rect": [round(rect["x"] * _EW_WALL_W, 6),
                             round(rect["y"] * _EW_WALL_H, 6),
                             round((rect["x"] + rect["w"])
                                   * _EW_WALL_W, 6),
                             round((rect["y"] + rect["h"])
                                   * _EW_WALL_H, 6)],
                    "cx": round((rect["x"] + rect["w"] / 2.0)
                                * _EW_WALL_W, 6),
                    "cy": round((rect["y"] + rect["h"] / 2.0)
                                * _EW_WALL_H, 6),
                    "pin": [round((rect["x"] + rect["w"] / 2.0)
                                  * _EW_WALL_W, 6),
                            round(rect["y"] * _EW_WALL_H, 6)]}
        if kind == "clipping":
            headline = item.get("headline")
            if not isinstance(headline, str) \
                    or not headline.strip():
                errors.append(itag + " " + repr(iid)
                              + " clipping needs a non-empty "
                              "headline")
                return plan
            resolved["headline"] = " ".join(headline.split())
            body = item.get("body", 3)
            if not isinstance(body, int) \
                    or isinstance(body, bool) \
                    or not 0 <= body <= 6:
                errors.append(itag + " " + repr(iid)
                              + " body must be an integer 0..6")
                return plan
            resolved["body"] = body
        elif kind == "document":
            quote = item.get("quote")
            if not isinstance(quote, str) or not quote.strip():
                errors.append(itag + " " + repr(iid)
                              + " document needs a non-empty "
                              "quote")
                return plan
            resolved["quote"] = " ".join(quote.split())
            source = item.get("source", "")
            if not isinstance(source, str):
                errors.append(itag + " " + repr(iid)
                              + " source must be a string")
                return plan
            resolved["source"] = " ".join(source.split())
            # The highlighter swipe covers the quote block:
            # lay it out now (same sizes the draw uses) so
            # the plan and the frame agree on its rect.
            q_size = max(13, round(17 * scale))
            q_font = _cached_font(q_size)
            inner_w = int(round(rect["w"] * _EW_WALL_W * scale)) \
                - int(round(28 * scale))
            q_lines = _anatomy_wrap_caption(
                [{"word": w} for w in resolved["quote"].split()],
                q_font, max(20, inner_w))
            q_line_h = int(q_size * 1.35)
            top = int(round(16 * scale))
            resolved["quote_rect"] = [
                round(rect["x"] * _EW_WALL_W
                      + 14 / scale, 6),
                round(rect["y"] * _EW_WALL_H
                      + top / scale, 6),
                round((rect["x"] + rect["w"]) * _EW_WALL_W
                      - 14 / scale, 6),
                round(rect["y"] * _EW_WALL_H
                      + (top + len(q_lines) * q_line_h)
                      / scale, 6)]
            resolved["quote_lines"] = [[a, b]
                                       for (a, b) in q_lines]
        elif kind == "card":
            big = item.get("big")
            if not isinstance(big, str) or not big.strip():
                errors.append(itag + " " + repr(iid)
                              + " card needs a non-empty big")
                return plan
            resolved["big"] = " ".join(big.split())
        elif kind == "counter":
            if not label:
                errors.append(itag + " " + repr(iid)
                              + " counter needs a label")
                return plan
        elif kind == "stamp":
            text = item.get("text")
            if not isinstance(text, str) or not text.strip():
                errors.append(itag + " " + repr(iid)
                              + " stamp needs a non-empty text")
                return plan
            resolved["text"] = " ".join(text.split())
        elif kind == "map":
            region = item.get("region")
            if not isinstance(region, str) or not region.strip():
                errors.append(itag + " " + repr(iid)
                              + " map needs a non-empty region")
                return plan
            resolved["region"] = " ".join(region.split())
            markers = item.get("markers", [])
            if not isinstance(markers, list):
                errors.append(itag + " " + repr(iid)
                              + " markers must be a list")
                return plan
            resolved_markers = []
            for mi, marker in enumerate(markers):
                if not isinstance(marker, dict):
                    errors.append(itag + " " + repr(iid)
                                  + " marker " + str(mi)
                                  + " must be a dict")
                    return plan
                mlabel = marker.get("label")
                if not isinstance(mlabel, str) \
                        or not mlabel.strip():
                    errors.append(itag + " " + repr(iid)
                                  + " marker " + str(mi)
                                  + " needs a non-empty label")
                    return plan
                mfx = marker.get("fx")
                mfy = marker.get("fy")
                if not _scene_json_number(mfx) \
                        or not 0.0 <= float(mfx) <= 1.0 \
                        or not _scene_json_number(mfy) \
                        or not 0.0 <= float(mfy) <= 1.0:
                    errors.append(itag + " " + repr(iid)
                                  + " marker " + str(mi)
                                  + " needs fx, fy in 0..1")
                    return plan
                resolved_markers.append(
                    {"label": " ".join(mlabel.split()),
                     "fx": float(mfx), "fy": float(mfy)})
            resolved["markers"] = resolved_markers
        elif kind == "title":
            text = item.get("text")
            if not isinstance(text, str) or not text.strip():
                errors.append(itag + " " + repr(iid)
                              + " title needs non-empty text")
                return plan
            resolved["text"] = " ".join(text.split())
        by_id[iid] = resolved
        resolved_items.append(resolved)
    # ---- strings: red string pin to pin ----------------------
    resolved_strings = []
    seen_pairs = set()
    for si, string in enumerate(strings):
        stag = "string " + str(si)
        if not isinstance(string, dict):
            errors.append(stag + " must be a dict")
            return plan
        a = string.get("a")
        b = string.get("b")
        if a not in by_id:
            errors.append(stag + " endpoint a " + repr(a)
                          + " is not a pinned item")
            return plan
        if b not in by_id:
            errors.append(stag + " endpoint b " + repr(b)
                          + " is not a pinned item")
            return plan
        if a == b:
            errors.append(stag + " cannot string an item to "
                          "itself")
            return plan
        pair = tuple(sorted((a, b)))
        if pair in seen_pairs:
            errors.append(stag + " duplicates the string "
                          + str(pair))
            return plan
        seen_pairs.add(pair)
        resolved_strings.append(
            {"a": a, "b": b,
             "a_pin": by_id[a]["pin"], "b_pin": by_id[b]["pin"]})
    # ---- lines: tile, pace, caption, hero, marks ------------
    computed = []
    seen_ids = set()
    cursor = cover_s
    prev_cam = None
    prev_hero_year = None
    counter_rolls = []
    stamp_pops = []
    highlight_swipes = []
    pen_circles = []
    counter_last = {}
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
        text = " ".join(text.split())
        t0 = line.get("t0")
        t1 = line.get("t1")
        if not _scene_json_number(t0) \
                or not _scene_json_number(t1):
            errors.append(ltag + " " + repr(lid)
                          + " needs numeric t0/t1")
            return plan
        t0, t1 = float(t0), float(t1)
        if not cover_s <= t0 < t1 <= duration_s - tail_s:
            errors.append(ltag + " " + repr(lid)
                          + " must satisfy cover_s <= t0 < t1 "
                          "<= duration - tail_s ("
                          + str(round(duration_s - tail_s, 3))
                          + " s)")
            return plan
        if abs(t0 - cursor) > 1e-9:
            errors.append(ltag + " " + repr(lid)
                          + " starts at " + str(t0)
                          + " s but the previous line ends at "
                          + str(round(cursor, 3))
                          + " s -- lines must tile the story "
                          "with hard cuts, no gaps")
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
                          "nor rushed")
            return plan
        word_times = []
        for wi, word in enumerate(words):
            word_times.append(
                {"word": word,
                 "t0": round(t0 + wi / pace, 6),
                 "t1": round(t0 + (wi + 1) / pace, 6)})
        caption = line.get("caption")
        if not isinstance(caption, dict):
            errors.append(ltag + " " + repr(lid)
                          + " needs a caption {\"x\", \"y\"}")
            return plan
        cap = {}
        for key in ("x", "y"):
            val = caption.get(key)
            if not _scene_json_number(val):
                errors.append(ltag + " " + repr(lid)
                              + " caption needs a numeric "
                              + key)
                return plan
            cap[key] = float(val)
        if not 0.05 <= cap["x"] <= 0.84 \
                or not _PAPER_CAPTION_Y0 <= cap["y"] \
                <= _PAPER_CAPTION_Y1:
            errors.append(ltag + " " + repr(lid)
                          + " caption must sit on the top "
                          "paper margin (x 0.05..0.84, y "
                          "0.05..0.13), clear of the wall "
                          "and inside the safe zone")
            return plan
        cap["x_px"] = int(round(cap["x"] * width))
        cap["y_px"] = int(round(cap["y"] * height))
        cap_size = max(16, round(height * 0.027))
        cap_font = _cached_font_bold(cap_size, bold=True)
        cap_lines = _anatomy_wrap_caption(
            word_times, cap_font, int(width * 0.86))
        if len(cap_lines) > 2:
            errors.append(ltag + " " + repr(lid)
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
            errors.append(ltag + " " + repr(lid)
                          + " caption block would leave the "
                          "top paper margin -- move the "
                          "caption down or shorten the line")
            return plan
        hero = line.get("hero")
        if hero not in by_id:
            errors.append(ltag + " " + repr(lid)
                          + " hero " + repr(hero)
                          + " is not a pinned item")
            return plan
        hero_item = by_id[hero]
        # Chronology lint (the beat table): hero years must
        # not run backwards across the lines.
        hero_year = hero_item["year"]
        if hero_year is not None \
                and prev_hero_year is not None \
                and hero_year < prev_hero_year:
            errors.append(ltag + " " + repr(lid)
                          + " hero year " + str(hero_year)
                          + " comes after a hero year "
                          + str(prev_hero_year)
                          + " -- the beat table must stay "
                          "chronological")
            return plan
        if hero_year is not None:
            prev_hero_year = hero_year
        cam = _ew_camera_centre(hero_item["cx"],
                                hero_item["cy"])
        if prev_cam is None:
            prev_cam = cam
        # Marks land on the spoken word (doc.W timing).
        marks_in = line.get("marks", [])
        if not isinstance(marks_in, list):
            errors.append(ltag + " " + repr(lid)
                          + " marks must be a list")
            return plan
        resolved_marks = []
        for mi, mark in enumerate(marks_in):
            mtag = ltag + " mark " + str(mi)
            if not isinstance(mark, dict):
                errors.append(mtag + " must be a dict")
                return plan
            mword = mark.get("word")
            if not isinstance(mword, str) or not mword.strip():
                errors.append(mtag + " needs a non-empty word")
                return plan
            mword = " ".join(mword.split())
            word_idx = None
            for wi, entry in enumerate(word_times):
                if entry["word"] == mword:
                    word_idx = wi
                    break
            if word_idx is None:
                errors.append(mtag + " word " + repr(mword)
                              + " is not spoken in this line")
                return plan
            mkind = mark.get("kind")
            if mkind not in _EW_MARK_KINDS:
                errors.append(mtag + " kind " + repr(mkind)
                              + " must be one of "
                              + ", ".join(_EW_MARK_KINDS))
                return plan
            mitem = mark.get("item")
            if mitem not in by_id:
                errors.append(mtag + " item " + repr(mitem)
                              + " is not a pinned item")
                return plan
            mitem_kind = by_id[mitem]["kind"]
            if mkind == "counter" and mitem_kind != "counter":
                errors.append(mtag + " counter mark needs a "
                              "counter item, not "
                              + repr(mitem_kind))
                return plan
            if mkind == "stamp" and mitem_kind != "stamp":
                errors.append(mtag + " stamp mark needs a "
                              "stamp item, not "
                              + repr(mitem_kind))
                return plan
            if mkind == "highlight" \
                    and mitem_kind != "document":
                errors.append(mtag + " highlight mark needs "
                              "a document item, not "
                              + repr(mitem_kind))
                return plan
            resolved_mark = {
                "word": mword, "kind": mkind, "item": mitem,
                "word_index": word_idx,
                "land_t": word_times[word_idx]["t0"],
                "word_t1": word_times[word_idx]["t1"]}
            if mkind == "counter":
                value = mark.get("value")
                if not _scene_json_number(value):
                    errors.append(mtag + " counter mark needs "
                                  "a numeric value")
                    return plan
                value = float(value)
                prev_value = counter_last.get(mitem, 0)
                counter_last[mitem] = value
                resolved_mark["value"] = value
                counter_rolls.append(
                    {"item": mitem,
                     "land_t": resolved_mark["land_t"],
                     "value_from": prev_value,
                     "value_to": value})
            elif mkind == "stamp":
                stamp_pops.append(
                    {"item": mitem,
                     "land_t": resolved_mark["land_t"]})
            elif mkind == "highlight":
                highlight_swipes.append(
                    {"item": mitem,
                     "land_t": resolved_mark["land_t"],
                     "word_t1": resolved_mark["word_t1"]})
            elif mkind == "circle":
                pen_circles.append(
                    {"item": mitem,
                     "land_t": resolved_mark["land_t"],
                     "word_t1": resolved_mark["word_t1"]})
            resolved_marks.append(resolved_mark)
        computed.append({
            "id": lid, "line_index": li, "text": text,
            "t0": t0, "t1": t1, "hero": hero,
            "hero_cx": hero_item["cx"], "hero_cy": hero_item["cy"],
            "camera": [cam[0], cam[1]],
            "prev_camera": [prev_cam[0], prev_cam[1]],
            "ease_t0": t0,
            "ease_t1": min(t1, t0 + _EW_EASE_S),
            "word_times": word_times,
            "caption": cap,
            "caption_lines": [[a, b] for (a, b) in cap_lines],
            "marks": resolved_marks,
            "hero_circle": {
                "item": hero, "t0": t0,
                "t1": min(t1, t0 + 0.5),
                "skip": any(m["kind"] == "circle"
                            and m["item"] == hero
                            for m in resolved_marks)},
        })
        prev_cam = cam
    # The first shot starts settled: the cover shows its
    # finished wall, so there is no jump when the first line
    # begins -- its previous camera is itself.
    computed[0]["prev_camera"] = computed[0]["camera"]
    if abs(cursor - (duration_s - tail_s)) > 1e-9:
        errors.append("lines must end at duration - tail_s ("
                      + str(round(duration_s - tail_s, 3))
                      + " s), last line ends at "
                      + str(round(cursor, 3)) + " s")
        return plan
    plan.update({
        "ok": True, "look": look, "title": title,
        "duration_s": duration_s, "fps": fps,
        "width": width, "height": height, "seed": seed,
        "min_pace_wps": min_pace_wps,
        "max_pace_wps": max_pace_wps,
        "cover_s": cover_s, "tail_s": tail_s,
        "max_lines": max_lines,
        "lines_in": lines_in, "items_in": items_in,
        "strings_in": strings_in, "shots": computed,
        "items": resolved_items, "strings": resolved_strings,
        "counter_rolls": counter_rolls,
        "stamp_pops": stamp_pops,
        "highlight_swipes": highlight_swipes,
        "pen_circles": pen_circles,
        "wall": {"w": _EW_WALL_W, "h": _EW_WALL_H},
        "camera_window": {"w": _EW_CAM_W, "h": _EW_CAM_H},
        "shot_count": len(computed),
        "item_count": len(resolved_items),
        "string_count": len(resolved_strings),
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
        "lines_in": lines_in, "items_in": items_in,
        "strings_in": strings_in, "shots": computed,
        "items": resolved_items, "strings": resolved_strings,
        "counter_rolls": counter_rolls,
        "stamp_pops": stamp_pops,
        "highlight_swipes": highlight_swipes,
        "pen_circles": pen_circles,
    }
    plan["fingerprint"] = hashlib.sha256(
        json.dumps(fingerprint_src, sort_keys=True,
                   ensure_ascii=False).encode("utf-8")
    ).hexdigest()
    return plan

def _ew_stamp_pop(plan, item_id, t):
    """(visible, pop-scale) for a stamp item at ``t``.

    A stamp with no pops is always there; a stamp with pops
    is hidden until its first pop lands, then scales in from
    1.3x over 0.15 s.
    """
    pops = [p for p in plan["stamp_pops"] if p["item"] == item_id]
    if not pops:
        return True, 1.0
    land_t = min(p["land_t"] for p in pops)
    if t < land_t:
        return False, 1.0
    if t < land_t + 0.15:
        return True, 1.0 + 0.3 * (1.0 - (t - land_t) / 0.15)
    return True, 1.0


def _ew_draw_item_tile(item, theme, scale, t, plan):
    """Render one wall item into an RGBA tile at screen size.

    Returns ``(tile, pop)`` or ``(None, 1.0)`` when the item
    is a stamp that has not popped yet. All content is drawn
    from the plan's own data -- a pure function of
    (item, t).
    """
    import math
    import random

    from film_pipeline import (_anatomy_wrap_caption, _cached_font,
                               _cached_font_bold, _cel_shade)
    from PIL import Image, ImageDraw

    if item["kind"] == "stamp":
        visible, pop = _ew_stamp_pop(plan, item["id"], t)
        if not visible:
            return None, 1.0
    else:
        pop = 1.0
    x0, y0, x1, y1 = item["rect"]
    sw = max(4, int(round((x1 - x0) * scale)))
    sh = max(4, int(round((y1 - y0) * scale)))
    tile = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    td = ImageDraw.Draw(tile)
    paper = theme["paper"]
    paper_dim = theme["paper_dim"]
    ink = theme["ink"]
    dim = theme["dim"]
    gold = theme["gold"]
    red = theme["red"]
    kind = item["kind"]
    rng = random.Random(_ew_item_seed(plan["seed"], item["id"]))
    pad = max(4, int(round(10 * scale)))
    if kind == "photo":
        td.rectangle([0, 0, sw - 1, sh - 1], fill=paper + (255,),
                     outline=ink + (255,),
                     width=max(1, int(round(2 * scale))))
        label_h = max(12, int(round(sh * 0.14)))
        inset = max(4, int(round(8 * scale)))
        photo = [inset, inset, sw - inset,
                 sh - label_h - inset]
        # The landscape is drawn on its own sub-image so the
        # hills are clipped to the photo rect and can never
        # run over the caption strip below it.
        pw = photo[2] - photo[0]
        ph = photo[3] - photo[1]
        landscape = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        ld = ImageDraw.Draw(landscape)
        ld.rectangle([0, 0, pw - 1, ph - 1],
                     fill=theme["photo_sky"] + (255,))
        sun_r = max(3, int(round(sh * 0.07)))
        sun_cx = int(round(pw * 0.76))
        sun_cy = int(round(ph * 0.26))
        ld.ellipse([sun_cx - sun_r, sun_cy - sun_r,
                    sun_cx + sun_r, sun_cy + sun_r],
                   fill=gold + (255,))
        ld.ellipse([-int(pw * 0.2), int(ph * 0.66),
                    int(pw * 0.6), int(ph * 1.5)],
                   fill=_cel_shade(theme["photo_land"], 1.15)
                   + (255,))
        ld.ellipse([int(pw * 0.4), int(ph * 0.78),
                    int(pw * 1.2), int(ph * 1.5)],
                   fill=_cel_shade(theme["photo_land"], 0.8)
                   + (255,))
        tile.paste(landscape, (photo[0], photo[1]), landscape)
        label = item["label"]
        if label:
            font = _cached_font(max(10, int(round(sh * 0.07))))
            tw = td.textlength(label, font=font)
            td.text(((sw - tw) / 2.0, sh - label_h + 2),
                    label, font=font, fill=ink + (255,))
    elif kind == "clipping":
        jag = max(2, int(round(5 * scale)))
        top = []
        steps = 8
        for i in range(steps + 1):
            top.append((i * sw / steps,
                        rng.uniform(0, jag)))
        bottom = []
        for i in range(steps + 1):
            bottom.append(((steps - i) * sw / steps,
                           sh - rng.uniform(0, jag)))
        td.polygon(top + bottom, fill=paper + (255,),
                   outline=dim + (255,))
        size = max(13, int(round(sw * 0.072)))
        font = _cached_font_bold(size, bold=True)
        lines = _anatomy_wrap_caption(
            [{"word": w}
             for w in item["headline"].split()],
            font, max(20, sw - 2 * pad))
        y = pad
        line_h = int(size * 1.25)
        for (first, last) in lines:
            words = item["headline"].split()[first:last + 1]
            td.text((pad, y), " ".join(words), font=font,
                    fill=ink + (255,))
            y += line_h
        y += max(3, int(round(4 * scale)))
        bar_h = max(3, int(round(5 * scale)))
        gap = max(3, int(round(6 * scale)))
        inner_w = sw - 2 * pad
        for _ in range(item["body"]):
            if y + bar_h > sh - pad:
                break
            bw = inner_w * rng.uniform(0.55, 0.92)
            td.rectangle([pad, y, pad + bw, y + bar_h],
                         fill=dim + (255,))
            y += bar_h + gap
    elif kind == "document":
        td.rectangle([0, 0, sw - 1, sh - 1], fill=paper + (255,),
                     outline=dim + (255,),
                     width=max(1, int(round(1 * scale))))
        q_size = max(13, round(17 * scale))
        q_font = _cached_font(q_size)
        inner_w = sw - 2 * pad - max(4, int(round(8 * scale)))
        q_lines = _anatomy_wrap_caption(
            [{"word": w} for w in item["quote"].split()],
            q_font, max(20, inner_w))
        q_line_h = int(q_size * 1.35)
        y = max(4, int(round(16 * scale)))
        words = item["quote"].split()
        for (first, last) in q_lines:
            td.text((pad + max(2, int(round(4 * scale))), y),
                    " ".join(words[first:last + 1]),
                    font=q_font, fill=ink + (255,))
            y += q_line_h
        source = item["source"]
        if source:
            s_font = _cached_font(max(10, round(11 * scale)))
            td.text((pad, sh - int(round(16 * scale))),
                    source, font=s_font, fill=dim + (255,))
    elif kind == "card":
        td.rectangle([0, 0, sw - 1, sh - 1], fill=paper + (255,),
                     outline=ink + (255,),
                     width=max(1, int(round(2 * scale))))
        size = max(14, int(round(sh * 0.30)))
        font = _cached_font_bold(size, bold=True)
        lines = _anatomy_wrap_caption(
            [{"word": w} for w in item["big"].split()],
            font, max(20, sw - 2 * pad))
        line_h = int(size * 1.2)
        total = len(lines) * line_h
        y = (sh - total) / 2.0 - int(round(sh * 0.08))
        words = item["big"].split()
        for (first, last) in lines:
            text = " ".join(words[first:last + 1])
            tw = td.textlength(text, font=font)
            td.text(((sw - tw) / 2.0, y), text, font=font,
                    fill=ink + (255,))
            y += line_h
        if item["label"]:
            l_font = _cached_font(max(10, int(round(sh * 0.09))))
            tw = td.textlength(item["label"], font=l_font)
            td.text(((sw - tw) / 2.0,
                     sh - int(round(sh * 0.16))),
                    item["label"], font=l_font,
                    fill=dim + (255,))
    elif kind == "counter":
        td.rectangle([0, 0, sw - 1, sh - 1],
                     fill=theme["card_bg"] + (255,),
                     outline=gold + (255,),
                     width=max(1, int(round(2 * scale))))
        l_font = _cached_font(max(10, int(round(sh * 0.11))))
        tw = td.textlength(item["label"], font=l_font)
        td.text(((sw - tw) / 2.0, int(round(sh * 0.10))),
                item["label"], font=l_font, fill=gold + (255,))
        value = _ew_counter_value(plan["counter_rolls"],
                                  item["id"], t)
        digits = "{:,}".format(int(round(value)))
        d_size = max(16, int(round(sh * 0.40)))
        d_font = _cached_font_bold(d_size, bold=True)
        tw = td.textlength(digits, font=d_font)
        td.text(((sw - tw) / 2.0, int(round(sh * 0.42))),
                digits, font=d_font, fill=gold + (255,))
    elif kind == "stamp":
        inset = max(3, int(round(6 * scale)))
        td.rounded_rectangle(
            [inset, inset, sw - inset, sh - inset],
            radius=max(2, int(round(8 * scale))),
            outline=red + (255,),
            width=max(3, int(round(4 * scale))))
        inner = inset + max(4, int(round(10 * scale)))
        td.rounded_rectangle(
            [inner, inner, sw - inner, sh - inner],
            radius=max(2, int(round(5 * scale))),
            outline=red + (255,), width=2)
        size = max(14, int(round(sh * 0.30)))
        font = _cached_font_bold(size, bold=True)
        tw = td.textlength(item["text"], font=font)
        td.text(((sw - tw) / 2.0,
                 (sh - size) / 2.0 - 1),
                item["text"], font=font, fill=red + (235,))
    elif kind == "map":
        td.rectangle([0, 0, sw - 1, sh - 1], fill=paper + (255,),
                     outline=dim + (255,),
                     width=max(1, int(round(1 * scale))))
        coast = []
        steps = 10
        for i in range(steps + 1):
            coast.append((i * sw / steps,
                          sh * 0.42
                          + math.sin(i * 0.9) * sh * 0.07
                          + rng.uniform(-sh * 0.03, sh * 0.03)))
        sea_poly = [(0, 0), (sw, 0)] + list(reversed(coast))
        td.polygon(sea_poly, fill=theme["sea"] + (255,))
        td.line(coast, fill=ink + (255,),
                width=max(1, int(round(2 * scale))))
        r_font = _cached_font_bold(max(12, int(round(sh * 0.11))),
                                   bold=True)
        td.text((pad, pad), item["region"], font=r_font,
                fill=ink + (255,))
        # A route through the land, dotted red.
        way = []
        for i in range(3):
            way.append((sw * (0.2 + 0.3 * i
                              + rng.uniform(-0.05, 0.05)),
                        sh * (0.62 + 0.12 * i
                              + rng.uniform(-0.04, 0.04))))
        for a, b in zip(way, way[1:]):
            seg = max(2, int(math.hypot(b[0] - a[0],
                                        b[1] - a[1]) / 12))
            for i in range(seg):
                u0 = i / seg
                u1 = min(1.0, (i + 0.55) / seg)
                td.line([(a[0] + (b[0] - a[0]) * u0,
                          a[1] + (b[1] - a[1]) * u0),
                         (a[0] + (b[0] - a[0]) * u1,
                          a[1] + (b[1] - a[1]) * u1)],
                        fill=red + (255,),
                        width=max(2, int(round(2 * scale))))
        for (wx, wy) in way:
            r = max(2, int(round(4 * scale)))
            td.ellipse([wx - r, wy - r, wx + r, wy + r],
                       fill=red + (255,))
        m_font = _cached_font(max(9, int(round(sh * 0.08))))
        for marker in item["markers"]:
            mx = marker["fx"] * sw
            my = marker["fy"] * sh
            r = max(2, int(round(4 * scale)))
            td.ellipse([mx - r, my - r, mx + r, my + r],
                       fill=red + (255,),
                       outline=paper + (255,), width=1)
            td.text((mx + r + 3, my - r - 2),
                    marker["label"], font=m_font,
                    fill=ink + (255,))
    elif kind == "title":
        size = max(20, int(round(sh * 0.52)))
        font = _cached_font_bold(size, bold=True)
        lines = _anatomy_wrap_caption(
            [{"word": w} for w in item["text"].split()],
            font, max(20, sw - 8))
        line_h = int(size * 1.15)
        total = len(lines) * line_h
        y = (sh - total) / 2.0
        words = item["text"].split()
        for (first, last) in lines:
            text = " ".join(words[first:last + 1])
            tw = td.textlength(text, font=font)
            x = (sw - tw) / 2.0
            td.text((x + 2, y + 2), text, font=font,
                    fill=theme["red"] + (110,))
            td.text((x - 2, y - 2), text, font=font,
                    fill=gold + (110,))
            td.text((x, y), text, font=font, fill=ink + (255,))
            y += line_h
    return tile, pop


def _ew_pen_circle(draw, rect, frac, colour, seed, width):
    """A hand-drawn red pen ellipse around ``rect``.

    ``frac`` 0..1 of the ellipse is drawn, starting at the
    top and sweeping clockwise; the radius wobbles a few
    pixels from a seeded rng so it reads as a hand, not a
    compass.
    """
    import math
    import random

    if frac <= 0.0:
        return
    x0, y0, x1, y1 = rect
    cx = (x0 + x1) / 2.0
    cy = (y0 + y1) / 2.0
    rx = (x1 - x0) / 2.0
    ry = (y1 - y0) / 2.0
    rng = random.Random(seed)
    wobbles = [rng.uniform(-2.0, 2.0) for _ in range(73)]
    steps = 72
    n = max(2, int(round(steps * frac)))
    pts = []
    for i in range(n + 1):
        a = -math.pi / 2.0 + 2.0 * math.pi * i / steps
        wob = wobbles[i % len(wobbles)]
        pts.append((cx + (rx + wob) * math.cos(a),
                    cy + (ry + wob) * math.sin(a)))
    draw.line(pts, fill=colour, width=width, joint="curve")

def draw_evidence_wall_frame(plan, t):
    """Draw one evidence-wall frame at time ``t``.

    The cork wall first (seeded grain), then the red string
    pin to pin, then every pinned item in list order (later
    items on top) with a soft shadow and a red pushpin, then
    the highlighter swipes and pen circles that have landed
    on their spoken word, then a spotlight centred on the
    hero (bright on the hero, dimmed towards the edges), and
    finally the captions word by word on the top paper
    margin with the spoken word gold, the dashed safe-zone
    guide and the shot label. The cover shows the first shot
    settled and the tail holds the last, so the film's last
    frame is the still. Pure function of (plan, t). Returns
    a uint8 NumPy array (height, width, 3).
    """
    import math
    import random

    import numpy as np
    from film_pipeline import (_CEL_INK, _CEL_SAFE, _cached_font,
                               _draw_reel_captions_chip, _smoothstep)
    from PIL import Image, ImageDraw

    if not isinstance(plan, dict) or not plan.get("ok") \
            or "fingerprint" not in plan:
        errors = plan.get("errors") \
            if isinstance(plan, dict) \
            else ["evidence wall plan must be a dict"]
        raise ValueError("evidence wall plan not ok: "
                         + "; ".join(errors))
    if not _scene_json_number(t):
        raise ValueError("t must be a number")
    width = plan["width"]
    height = plan["height"]
    duration = plan["duration_s"]
    t = max(0.0, min(float(t), duration - 1e-6))
    theme = _EW_LOOKS[plan["look"]]
    wall = theme["wall"]
    wall_dark = theme["wall_dark"]
    wall_light = theme["wall_light"]
    ink = theme["ink"]
    dim = theme["dim"]
    gold = theme["gold"]
    red = theme["red"]
    string_colour = theme["string"]
    highlight = theme["highlight"]
    img = Image.new("RGBA", (width, height), wall + (255,))
    draw = ImageDraw.Draw(img)
    cover_s = plan["cover_s"]
    tail_s = plan["tail_s"]
    shots = plan["shots"]
    if t < cover_s:
        shot = shots[0]
        eased = 1.0
    elif t >= duration - tail_s:
        shot = shots[-1]
        eased = 1.0
    else:
        shot = next(s for s in shots
                    if s["t0"] <= t < s["t1"])
        span = shot["ease_t1"] - shot["ease_t0"]
        u = 0.0 if span <= 0 else \
            (t - shot["ease_t0"]) / span
        eased = _smoothstep(u)
    cam_x = shot["prev_camera"][0] \
        + (shot["camera"][0] - shot["prev_camera"][0]) * eased
    cam_y = shot["prev_camera"][1] \
        + (shot["camera"][1] - shot["prev_camera"][1]) * eased
    scale = width / _EW_CAM_W
    win_x0 = cam_x - _EW_CAM_W / 2.0
    win_y0 = cam_y - _EW_CAM_H / 2.0

    def sx(wx):
        return (wx - win_x0) * scale

    def sy(wy):
        return (wy - win_y0) * scale

    def srect(item):
        x0, y0, x1, y1 = item["rect"]
        return (sx(x0), sy(y0), sx(x1), sy(y1))

    # Cork grain, seeded, in wall space so it moves with
    # the camera.
    rng = random.Random(plan["seed"] * 104729 + 23)
    for _ in range(240):
        wx = rng.uniform(0, _EW_WALL_W)
        wy = rng.uniform(0, _EW_WALL_H)
        px, py = sx(wx), sy(wy)
        if -4 <= px <= width + 4 and -4 <= py <= height + 4:
            tone = wall_dark if rng.random() < 0.5 \
                else wall_light
            draw.ellipse([px, py, px + 2, py + 2],
                         fill=tone + (255,))
    # Red string, pin to pin, sagging slightly.
    for string in plan["strings"]:
        p0 = (sx(string["a_pin"][0]), sy(string["a_pin"][1]))
        p2 = (sx(string["b_pin"][0]), sy(string["b_pin"][1]))
        dist = math.hypot(p2[0] - p0[0], p2[1] - p0[1])
        if dist < 1.0:
            continue
        mx = (p0[0] + p2[0]) / 2.0
        my = (p0[1] + p2[1]) / 2.0 + 0.06 * dist
        pts = []
        for i in range(25):
            u = i / 24.0
            pts.append(((1 - u) ** 2 * p0[0]
                        + 2 * (1 - u) * u * mx
                        + u * u * p2[0],
                        (1 - u) ** 2 * p0[1]
                        + 2 * (1 - u) * u * my
                        + u * u * p2[1]))
        draw.line(pts, fill=string_colour + (255,),
                  width=max(2, int(round(3 * scale))))
    # Items: shadows on the wall first, then the tiles on
    # top of them -- the shadow overlay must be composited
    # BEFORE the tiles are pasted, or it darkens the items
    # themselves. Tiles are collected first, then pasted.
    shadow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    to_paste = []
    drawn = {}
    for item in plan["items"]:
        tile, pop = _ew_draw_item_tile(item, theme, scale, t,
                                       plan)
        if tile is None:
            continue
        x0, y0, x1, y1 = srect(item)
        scx = (x0 + x1) / 2.0
        scy = (y0 + y1) / 2.0
        sw = x1 - x0
        sh = y1 - y0
        sdraw.rounded_rectangle(
            [x0 + 4 * scale, y0 + 5 * scale,
             x1 + 4 * scale, y1 + 5 * scale],
            radius=max(2, int(round(6 * scale))),
            fill=(0, 0, 0, 70))
        if pop != 1.0:
            tile = tile.resize(
                (max(2, int(round(tile.width * pop))),
                 max(2, int(round(tile.height * pop)))),
                Image.BICUBIC)
        if item["rot"]:
            tile = tile.rotate(item["rot"],
                               resample=Image.BICUBIC)
        to_paste.append((tile, scx, scy))
        theta = math.radians(item["rot"])
        pin_x = scx + (sh / 2.0) * math.sin(theta)
        pin_y = scy - (sh / 2.0) * math.cos(theta)
        drawn[item["id"]] = (scx, scy, sw, sh, pin_x, pin_y)
    img = Image.alpha_composite(img, shadow)
    for tile, scx, scy in to_paste:
        img.paste(tile,
                  (int(round(scx - tile.width / 2.0)),
                   int(round(scy - tile.height / 2.0))),
                  tile)
    draw = ImageDraw.Draw(img)
    # Pushpins on the items that are on the wall.
    for item in plan["items"]:
        rec = drawn.get(item["id"])
        if rec is None:
            continue
        pin_x, pin_y = rec[4], rec[5]
        r = max(3, int(round(5 * scale)))
        draw.ellipse([pin_x - r, pin_y - r,
                      pin_x + r, pin_y + r],
                     fill=red + (255,), outline=ink + (255,),
                     width=1)
    # Highlighter swipes that have landed on their word.
    hi_overlay = Image.new("RGBA", (width, height),
                           (0, 0, 0, 0))
    hi_draw = ImageDraw.Draw(hi_overlay)
    by_id = {it["id"]: it for it in plan["items"]}
    for swipe in plan["highlight_swipes"]:
        if t < swipe["land_t"]:
            continue
        item = by_id[swipe["item"]]
        qx0, qy0, qx1, qy1 = item["quote_rect"]
        frac = min(1.0, (t - swipe["land_t"])
                   / max(0.05, swipe["word_t1"]
                         - swipe["land_t"]))
        hi_draw.rectangle(
            [sx(qx0), sy(qy0),
             sx(qx0) + (sx(qx1) - sx(qx0)) * frac, sy(qy1)],
            fill=highlight + (140,))
    img = Image.alpha_composite(img, hi_overlay)
    draw = ImageDraw.Draw(img)
    # Pen circles: the hero's, then every mark's, drawn
    # across its word and kept afterwards.
    pad = max(6, int(round(10 * scale)))
    hero_item = by_id[shot["hero"]]
    if not shot["hero_circle"]["skip"] and t >= shot["t0"]:
        frac = min(1.0, (t - shot["t0"]) / 0.5)
        hx0, hy0, hx1, hy1 = srect(hero_item)
        _ew_pen_circle(draw, (hx0 - pad, hy0 - pad,
                              hx1 + pad, hy1 + pad),
                       frac, red + (255,),
                       _ew_item_seed(plan["seed"],
                                     hero_item["id"]),
                       max(2, int(round(3 * scale))))
    for circle in plan["pen_circles"]:
        if t < circle["land_t"]:
            continue
        frac = min(1.0, (t - circle["land_t"])
                   / max(0.05, circle["word_t1"]
                         - circle["land_t"]))
        item = by_id[circle["item"]]
        cx0, cy0, cx1, cy1 = srect(item)
        _ew_pen_circle(draw, (cx0 - pad, cy0 - pad,
                              cx1 + pad, cy1 + pad),
                       frac, red + (255,),
                       _ew_item_seed(plan["seed"],
                                     item["id"]),
                       max(2, int(round(3 * scale))))
    # Spotlight follows the hero: bright on the hero,
    # dimmed towards the edges.
    hero_cx = sx(hero_item["cx"])
    hero_cy = sy(hero_item["cy"])
    arr = np.asarray(img.convert("RGB")).astype(np.float32)
    yy, xx = np.mgrid[0:height, 0:width]
    d = np.sqrt((xx - hero_cx) ** 2 + (yy - hero_cy) ** 2)
    r0 = 0.40 * height
    r1 = 0.85 * height
    factor = 0.58 + 0.42 * np.clip((r1 - d) / (r1 - r0),
                                  0.0, 1.0)
    arr *= factor[..., None]
    img = Image.fromarray(
        np.clip(arr, 0, 255).astype(np.uint8),
        "RGB").convert("RGBA")
    draw = ImageDraw.Draw(img)
    # Captions appear word by word; the spoken word is gold.
    img, draw = _draw_reel_captions_chip(
        img, draw, shot, t, cover_s, width, height,
        gold, ink, dim, theme["paper"])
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
    label = ("evidence_wall \u00b7 " + plan["look"]
             + " \u00b7 " + plan["title"] + " \u00b7 shot "
             + str(shot["line_index"] + 1) + "/"
             + str(len(shots)) + " \u00b7 "
             + str(round(t, 2)) + "s")
    draw.text((m + 4, m + 4), label, font=label_font,
              fill=_CEL_INK, stroke_width=2,
              stroke_fill=(255, 255, 255))
    return np.asarray(img.convert("RGB"))


def evidence_wall_frame_hash(plan, t):
    """SHA-256 of one evidence-wall frame's raw pixels."""
    return _frame_sha256(draw_evidence_wall_frame(plan, t))


def render_evidence_wall_reel(plan, out_dir,
                              filename="evidence_wall.mp4",
                              overwrite=False, t0=None, t1=None):
    """Render the evidence-wall reel to MP4 + JSON.

    The render is refused unless the plan is ``ok`` and a fresh
    recomputation from its inputs reproduces its fingerprint
    and shots. ``t0``/``t1`` render one window (the skill's own
    workflow tests a short span before the full render) and
    default to the whole story. Before encoding, the mid-window
    frame hash is computed twice and compared, proving the
    render path is deterministic. Frames stream to a local
    ffmpeg (libx264, yuv444p, crf 8, one thread, faststart, no
    audio). An ``evidence_wall.json`` is written next to the
    MP4 with every shot, item, string and mark, for review
    without playing the video. Returns a JSON-serialisable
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
            else ["evidence wall plan must be a dict"]
        raise ValueError("evidence wall plan not ok: "
                         + "; ".join(errors))
    expect = evidence_wall_plan(
        plan["lines_in"], plan["items_in"], plan["strings_in"],
        title=plan["title"], look=plan["look"],
        duration_s=plan["duration_s"], fps=plan["fps"],
        width=plan["width"], height=plan["height"],
        seed=plan["seed"], min_pace_wps=plan["min_pace_wps"],
        max_pace_wps=plan["max_pace_wps"],
        cover_s=plan["cover_s"], tail_s=plan["tail_s"],
        max_lines=plan.get("max_lines", 12))
    if not expect["ok"] or expect["fingerprint"] \
            != plan["fingerprint"]:
        raise ValueError(
            "evidence wall plan fingerprint mismatch: "
            "the embedded inputs do not match the plan")
    if expect["shots"] != plan["shots"]:
        raise ValueError(
            "evidence wall plan shots mismatch: "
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
        arr = np.asarray(draw_evidence_wall_frame(plan, t))
        if arr.shape != (height, width, 3) \
                or arr.dtype != np.uint8:
            raise ValueError(
                "draw_evidence_wall_frame must return "
                "a uint8 array of shape (" + str(height) + ", "
                + str(width) + ", 3), got shape " + str(arr.shape)
                + " dtype " + str(arr.dtype))
        return arr

    mid = t0 + window / 2.0
    deterministic = (evidence_wall_frame_hash(plan, mid)
                     == evidence_wall_frame_hash(plan, mid))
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

    evidence_json = os.path.join(out_dir, "evidence_wall.json")
    with open(evidence_json, "w", encoding="utf-8") as fh:
        json.dump({"ok": True,
                   "shots": plan["shots"],
                   "items": plan["items"],
                   "strings": plan["strings"],
                   "counter_rolls": plan["counter_rolls"],
                   "stamp_pops": plan["stamp_pops"],
                   "highlight_swipes": plan["highlight_swipes"],
                   "pen_circles": plan["pen_circles"],
                   "look": plan["look"],
                   "title": plan["title"],
                   "duration_s": plan["duration_s"],
                   "total_frames": plan["total_frames"],
                   "shot_count": plan["shot_count"],
                   "item_count": plan["item_count"],
                   "string_count": plan["string_count"],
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
    with open(evidence_json, "rb") as fh:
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
            "evidence_wall_json": str(evidence_json),
            "evidence_wall_json_sha256": json_digest.hexdigest(),
            "shot_count": plan["shot_count"],
            "item_count": plan["item_count"],
            "string_count": plan["string_count"],
            "look": plan["look"],
            "title": plan["title"],
            "cover_s": plan["cover_s"],
            "tail_s": plan["tail_s"],
            "deterministic": bool(deterministic),
            "fingerprint": plan["fingerprint"],
            "local_only": True, "paid_routes": False,
            "network_routes": False}
