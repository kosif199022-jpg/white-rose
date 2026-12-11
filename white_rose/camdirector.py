"""بوابة مخرج الكاميرا والأقنعة (film.camdirector).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``camdirector`` في القلم الحي (run141):
عناصر مسرح معلنة بموضع وارتفاع ونصف قطر، وأقنعة
تأطير متعددة النسب (2.39 و9:16 و1:1 مثلًا) تُجمَّع
إلى مستطيلات آمنة متمركزة داخل إطار التسليم،
ولقطات متسلسلة تبلّط الخط الزمني وكل لقطة بإطارات
كاميرا مفتاحية مخففة (موضع ونقطة نظر وبعد بؤري
بالمليمتر) تُستكمل وتُقاس مسارًا وسرعة ومعدل
بان ونسبة زوم، وإسقاط كل موضوع من إحداثيات
المسرح داخل الإطار وكل قناع معلن بهامش مقيس،
ومسار كاميرا لكل إطار قابل للتصدير JSON وCSV،
وتغطية تعليقات. نموذج ideasglow-studio مدروس
منها (ideasglow/ideasglow-studio رخصة غير موثقة
كما دوّن القلم؛ المضيف نفسه غير مضمّن) — عقد
فقط، لا مضيف ولا كود منسوخ، ولا يُدّعى أن محرر
بريفيز ثلاثي حقيقي نُفّذ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.blockingroom`` يجمّع ممثلين
بإطارات موقّتة وكاميرات ثابتة البعد وقائمة
لقطات؛ ``film.lensblock`` رسم بريفيز بعقد
وكاميرات مفتاحية؛ ``film.blockout`` حجب مسرحي
بمحور وخطوط نظر؛ ``film.camkey`` توقيت إطارات
كاميرا وحده؛ لا شيء قبلها جمّع إحداثيات مسرح
مع أقنعة تأطير متعددة النسب وإطارات كاميرا
مخففة ببعد بؤري إلى احتواء موضوع لكل قناع
ومسار كاميرا لكل إطار قابل للتصدير.

- :func:`camdirector_compile` تجميع الإخراج.
- :func:`camdirector_at` اللقطة والكاميرا عند زمن.
- :func:`camdirector_track_json_text` مسار JSON.
- :func:`camdirector_track_csv_text` مسار CSV.
- :func:`camdirector_png_bytes` ورقة مسرح وأقنعة PNG.
- :func:`camdirector_svg_text` مخطط مسرح وأقنعة SVG.
- :func:`camdirector_chapters_text` فصول اللقطات.
- :func:`camdirector_manifest_text` بيان التجميع.
- البوابة ``camdirector_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, stage, masks, shots, duration_s, fps,
  frame_aspect, captions, rendered, status,
  accepted} بسبع ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف ideasglow-studio (رخصة غير
موثقة، عقد فقط) ومنفذ العرض ثلاثي الأبعاد
والتصيير وكتابة ملفات المضيف يبقون خارجًا؛
البوابة تجمّع وتقيس وتحكم هنا محليًا.
"""

import csv
import hashlib
import io
import json
import math

from .gate_report import gate_plan as _gate_plan
from .gate_report import gate_check as _gate_check
from .gate_report import gate_report as _gate_report
from .gate_report import gate_text as _gate_text
from .gate_report import \
    gate_apply_accepted as _gate_apply_accepted
from .gate_report import \
    gate_evaluate as _gate_evaluate
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_finding_adder_declared as \
    _gate_finding_adder_declared
from .gate_report import \
    gate_normalise as _gate_normalise

CAPABILITY = "film.camdirector"

CAMDIRECTOR_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(ideasglow/ideasglow-studio licence unverified; "
     "host stays outside, no code copied)"),
    ("stage", "every stage item declares a position and "
     "height in stage coordinates; subjects are "
     "projected from those coordinates, never guessed"),
    ("camera", "each shot declares camera keyframes "
     "(time, position, look-at, focal_mm, easing); "
     "position, look-at and focal interpolate with "
     "the declared easing and path, speed, pan rate "
     "and zoom ratio are measured"),
    ("masks", "framing masks declare an aspect ratio "
     "and safe inset; each mask compiles to a centred "
     "rectangle inside the delivery frame and every "
     "subject extent is checked inside every mask "
     "the shot declares"),
    ("shots", "shots tile the timeline sequentially "
     "with no gap or overlap; each shot names its "
     "subjects, masks and duration and reference "
     "frames count at the declared fps"),
    ("track", "the compiled per-frame camera track "
     "exports deterministically as JSON text and CSV "
     "text with shot, position, look-at and focal "
     "per frame"),
    ("captioned", "caption coverage and reading speed "
     "are measured; captions under half block; sheet, "
     "SVG, chapters and manifest are compiled "
     "deterministically and hashed"),
)
CAMDIRECTOR_STATUSES = ("completed", "failed")
CAMDIRECTOR_MAX_ITEMS = 65536
CAMDIRECTOR_SENSOR_MM = (36.0, 24.0)
CAMDIRECTOR_FOCAL_RANGE = (8.0, 300.0)
CAMDIRECTOR_EASINGS = ("linear", "smooth", "ease_in",
                       "ease_out")
CAMDIRECTOR_FAST_WARN = 3.0
CAMDIRECTOR_PAN_WARN = 45.0
CAMDIRECTOR_ZOOM_WARN = 2.0
CAMDIRECTOR_MARGIN_WARN = 0.02
CAMDIRECTOR_SMALL_WARN = 0.1

_PALETTE_RGB = [(242, 194, 48), (120, 220, 160),
                (240, 130, 160), (130, 180, 250)]
_PALETTE_HEX = ["#f2c230", "#78dca0", "#f082a0",
                "#82b4fa"]


def _num(value, what):
    """A finite JSON number as float; bool/str refuse."""
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError(
            "%s must be a finite number" % what)
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(
            "%s must be a finite number" % what)
    return number


def _check_list(name, value):
    if value is not None and (
            not isinstance(value, (list, tuple))
            or len(value) > CAMDIRECTOR_MAX_ITEMS):
        raise ValueError("%s must be a list" % name)


def _vec(value, what):
    if isinstance(value, dict):
        raw = (value.get("x"), value.get("y"),
               value.get("z"))
    elif isinstance(value, (list, tuple)) \
            and len(value) == 3:
        raw = tuple(value)
    else:
        raise ValueError("%s must be a 3-vector" % what)
    return [round(_num(v, what), 6) for v in raw]


def _dist(a, b):
    return math.sqrt(sum((a[j] - b[j]) ** 2
                         for j in range(3)))


def _duplicates(rows):
    seen = {}
    for row in rows:
        seen[row["id"]] = seen.get(row["id"], 0) + 1
    return sorted(k for k, v in seen.items() if v > 1)


def _by_id(rows):
    out = {}
    for row in rows:
        out.setdefault(row["id"], row)
    return out


def _ease(name, frac):
    if name == "smooth":
        return frac * frac * (3.0 - 2.0 * frac)
    if name == "ease_in":
        return frac * frac
    if name == "ease_out":
        return 1.0 - (1.0 - frac) ** 2
    return frac


def _camera_at(keys, when):
    """Eased interpolation of position, look-at and
    focal between declared keyframes, clamped at
    the ends."""
    if when <= keys[0]["t"]:
        key = keys[0]
        return (list(key["position"]),
                list(key["look_at"]), key["focal_mm"])
    if when >= keys[-1]["t"]:
        key = keys[-1]
        return (list(key["position"]),
                list(key["look_at"]), key["focal_mm"])
    for i in range(1, len(keys)):
        if when <= keys[i]["t"]:
            span = keys[i]["t"] - keys[i - 1]["t"]
            frac = ((when - keys[i - 1]["t"]) / span
                    if span else 0.0)
            eased = _ease(keys[i - 1]["easing"], frac)
            pos = [round(
                keys[i - 1]["position"][j]
                + eased * (keys[i]["position"][j]
                           - keys[i - 1]["position"][j]),
                6) for j in range(3)]
            look = [round(
                keys[i - 1]["look_at"][j]
                + eased * (keys[i]["look_at"][j]
                           - keys[i - 1]["look_at"][j]),
                6) for j in range(3)]
            focal = round(
                keys[i - 1]["focal_mm"]
                + eased * (keys[i]["focal_mm"]
                           - keys[i - 1]["focal_mm"]), 6)
            return pos, look, focal
    key = keys[-1]
    return (list(key["position"]),
            list(key["look_at"]), key["focal_mm"])


def _stage_rows(stage):
    rows, bad = [], []
    for item in stage or []:
        if not isinstance(item, dict):
            raise ValueError("stage item must be a dict")
        sid = str(item.get("id") or "").strip()
        height = _num(item.get("height", 1.7),
                      "stage height")
        radius = _num(item.get("radius", 0.35),
                      "stage radius")
        if not sid or height <= 0 or radius < 0:
            bad.append(sid or "?")
        rows.append({
            "id": sid,
            "label": str(item.get("label") or "").strip(),
            "position": _vec(item.get("position"),
                             "stage position"),
            "height": round(height, 6),
            "radius": round(radius, 6)})
    return rows, bad


def _mask_rows(masks, frame_aspect):
    rows, bad = [], []
    for item in masks or []:
        if not isinstance(item, dict):
            raise ValueError("mask must be a dict")
        mid = str(item.get("id") or "").strip()
        raw = item.get("aspect")
        if isinstance(raw, str) and ":" in raw:
            left, _, right = raw.partition(":")
            try:
                mask_aspect = float(left) / float(right)
            except (ValueError, ZeroDivisionError):
                mask_aspect = -1.0
        else:
            mask_aspect = _num(raw, "mask aspect")
        inset = _num(item.get("inset", 0.0), "mask inset")
        if not mid or mask_aspect <= 0 \
                or not (0.0 <= inset < 0.5):
            bad.append(mid or "?")
        safe = mask_aspect if mask_aspect > 0 \
            else frame_aspect
        if safe >= frame_aspect:
            width, height = 1.0, frame_aspect / safe
        else:
            width, height = safe / frame_aspect, 1.0
        scale = max(0.0, 1.0 - 2.0 * inset)
        width, height = width * scale, height * scale
        rows.append({
            "id": mid,
            "label": str(item.get("label") or "").strip(),
            "aspect": round(mask_aspect, 6),
            "inset": round(inset, 6),
            "rect": [round((1.0 - width) / 2, 6),
                     round((1.0 - height) / 2, 6),
                     round((1.0 + width) / 2, 6),
                     round((1.0 + height) / 2, 6)],
            "area_fraction": round(width * height, 6)})
    return rows, bad


def _key_rows(item, sid, span, issues):
    """Declared camera keyframes of one shot; bad
    entries are named in ``issues``, never guessed."""
    raw_keys = item.get("camera_keyframes") or []
    if not isinstance(raw_keys, (list, tuple)):
        raise ValueError("camera_keyframes must be a list")
    keys = []
    for entry in raw_keys:
        if not isinstance(entry, dict):
            issues["bad_keyframes"].append(
                "%s:?" % (sid or "?"))
            continue
        try:
            when = _num(entry.get("t",
                                  entry.get("time_s")),
                        "keyframe t")
            position = _vec(entry.get("position"),
                            "keyframe position")
            look_at = _vec(entry.get("look_at"),
                           "keyframe look_at")
            focal = _num(entry.get("focal_mm",
                                   entry.get("fovMm")),
                         "focal_mm")
        except ValueError:
            issues["bad_keyframes"].append(
                "%s:?" % (sid or "?"))
            continue
        easing = str(entry.get("easing")
                     or "linear").strip().lower()
        if easing not in CAMDIRECTOR_EASINGS:
            issues["bad_keyframes"].append(
                "%s:easing-%s" % (sid, easing))
            easing = "linear"
        if position == look_at:
            issues["bad_keyframes"].append(
                "%s:look-at-self" % sid)
        if not (CAMDIRECTOR_FOCAL_RANGE[0] <= focal
                <= CAMDIRECTOR_FOCAL_RANGE[1]):
            issues["bad_focal"].append(
                "%s@%s" % (sid, round(when, 6)))
        if when < 0 or when > span:
            issues["timeline_outside"].append(
                "%s@%s" % (sid, round(when, 6)))
        keys.append({"t": round(when, 6),
                     "position": position,
                     "look_at": look_at,
                     "focal_mm": round(focal, 6),
                     "easing": easing})
    keys.sort(key=lambda k: k["t"])
    if not keys:
        issues["bad_keyframes"].append(
            "%s:none" % (sid or "?"))
    for i in range(1, len(keys)):
        if keys[i]["t"] <= keys[i - 1]["t"]:
            issues["bad_keyframes"].append(
                "%s@%s" % (sid, keys[i]["t"]))
    return keys


def _move_metrics(keys, span, fps):
    """Path length, peak sampled speed, peak pan
    rate and zoom ratio of one shot's camera."""
    path, max_pan = 0.0, 0.0
    for i in range(1, len(keys)):
        path += _dist(keys[i]["position"],
                      keys[i - 1]["position"])
        forwards = []
        for key in (keys[i - 1], keys[i]):
            fwd = [key["look_at"][j]
                   - key["position"][j]
                   for j in range(3)]
            flen = math.sqrt(
                sum(v * v for v in fwd)) or 1.0
            forwards.append([v / flen for v in fwd])
        dot = max(-1.0, min(1.0, sum(
            forwards[0][j] * forwards[1][j]
            for j in range(3))))
        dt = keys[i]["t"] - keys[i - 1]["t"]
        if dt > 0:
            max_pan = max(
                max_pan,
                math.degrees(math.acos(dot)) / dt)
    focals = [k["focal_mm"] for k in keys
              if k["focal_mm"] > 0]
    zoom = max(focals) / min(focals) if focals else 1.0
    frame_count = max(0, int(round(span * fps)))
    max_speed, prev = 0.0, None
    if keys and frame_count > 1 and span > 0:
        for index in range(frame_count + 1):
            pos, _, _ = _camera_at(
                keys, span * index / frame_count)
            if prev is not None:
                max_speed = max(
                    max_speed, _dist(pos, prev) * fps)
            prev = pos
    return path, max_speed, max_pan, zoom, frame_count


def _framing(subject, actor, keys, span, start,
             shot_masks, masks_by_id, frame_aspect,
             issues, sid):
    """Project one subject at sampled times and
    measure frame/mask containment per sample."""
    sample_times = sorted(set(
        [0.0, span / 2, max(0.0, span - 1e-6)]
        + [k["t"] for k in keys
           if 0.0 <= k["t"] <= span]))
    samples = []
    for when in sample_times:
        pos, look, focal = _camera_at(keys, when)
        fwd = [look[j] - pos[j] for j in range(3)]
        flen = math.sqrt(sum(v * v for v in fwd)) or 1.0
        fwd = [v / flen for v in fwd]
        right = [-fwd[2], 0.0, fwd[0]]
        rlen = math.sqrt(sum(v * v for v in right))
        if rlen <= 0:
            right, rlen = [1.0, 0.0, 0.0], 1.0
        right = [v / rlen for v in right]
        up = [right[1] * fwd[2] - right[2] * fwd[1],
              right[2] * fwd[0] - right[0] * fwd[2],
              right[0] * fwd[1] - right[1] * fwd[0]]
        safe_focal = focal if focal > 0 else 1.0
        tan_v = CAMDIRECTOR_SENSOR_MM[1] / 2 / safe_focal
        tan_h = tan_v * frame_aspect
        centre = [actor["position"][0],
                  actor["position"][1]
                  + actor["height"] / 2,
                  actor["position"][2]]
        rel = [centre[j] - pos[j] for j in range(3)]
        dist = math.sqrt(sum(v * v for v in rel))
        depth = sum(rel[j] * fwd[j] for j in range(3))
        x_cam = sum(rel[j] * right[j] for j in range(3))
        y_cam = sum(rel[j] * up[j] for j in range(3))
        if depth > 0:
            x_norm = 0.5 + x_cam / (depth * tan_h) / 2
            y_norm = 0.5 - y_cam / (depth * tan_v) / 2
            half_w = actor["radius"] / (depth * tan_h) / 2
            half_h = (actor["height"] / 2) \
                / (depth * tan_v) / 2
        else:
            x_norm, y_norm = -1.0, -1.0
            half_w = half_h = 1.0
        extent = [x_norm - half_w, y_norm - half_h,
                  x_norm + half_w, y_norm + half_h]
        in_frame = (depth > 0 and extent[0] >= 0.0
                    and extent[1] >= 0.0
                    and extent[2] <= 1.0
                    and extent[3] <= 1.0)
        mask_hits = {}
        for mask_id in shot_masks:
            mask = masks_by_id.get(mask_id)
            if mask is None:
                continue
            rect = mask["rect"]
            margin = min(extent[0] - rect[0],
                         extent[1] - rect[1],
                         rect[2] - extent[2],
                         rect[3] - extent[3])
            mask_hits[mask_id] = {
                "inside": margin >= 0,
                "margin": round(margin, 6)}
            if issues["min_margin"] is None \
                    or margin < issues["min_margin"]:
                issues["min_margin"] = margin
        vfov = 2 * math.degrees(math.atan(tan_v))
        size = (2 * math.degrees(math.atan(
            actor["height"] / 2 / dist)) / vfov
            if dist and vfov else 0.0)
        samples.append({
            "t": round(start + when, 6),
            "camera": pos, "look_at": look,
            "focal_mm": round(focal, 6),
            "x": round(x_norm, 6),
            "y": round(y_norm, 6),
            "extent": [round(v, 6) for v in extent],
            "distance": round(dist, 6),
            "frame_fraction": round(size, 6),
            "in_frame": in_frame, "masks": mask_hits})
    entry = {
        "subject": subject, "samples": samples,
        "in_frame": all(s["in_frame"] for s in samples),
        "masks": {
            mask_id: all(
                s["masks"][mask_id]["inside"]
                for s in samples
                if mask_id in s["masks"])
            for mask_id in shot_masks
            if mask_id in masks_by_id},
        "min_mask_margin": min(
            (hit["margin"] for s in samples
             for hit in s["masks"].values()),
            default=None),
        "frame_fraction": round(
            sum(s["frame_fraction"] for s in samples)
            / len(samples), 6)}
    if not entry["in_frame"]:
        issues["out_of_frame"].append(
            "%s:%s" % (sid, subject))
    for mask_id, inside in entry["masks"].items():
        if not inside:
            issues["out_of_mask"].append(
                "%s:%s:%s" % (sid, subject, mask_id))
    if entry["min_mask_margin"] is not None \
            and 0 <= entry["min_mask_margin"] \
            < CAMDIRECTOR_MARGIN_WARN:
        issues["tight_mask"].append(
            "%s:%s" % (sid, subject))
    if entry["frame_fraction"] < CAMDIRECTOR_SMALL_WARN:
        issues["small_subjects"].append(
            "%s:%s" % (sid, subject))
    return entry


def _shot_rows(shots, stage_by_id, masks_by_id,
               duration, fps, frame_aspect, issues):
    rows, cursor = [], 0.0
    for item in shots or []:
        if not isinstance(item, dict):
            raise ValueError("shot must be a dict")
        sid = str(item.get("id") or "").strip()
        subjects = [str(s).strip() for s in
                    (item.get("subjects") or [])]
        shot_masks = [str(s).strip() for s in
                      (item.get("masks") or [])]
        span = _num(item.get("duration_s"),
                    "shot duration_s")
        start, end = cursor, cursor + span
        if item.get("start_s") is not None:
            declared = _num(item.get("start_s"),
                            "shot start_s")
            if declared > start + 1e-6:
                issues["queue_issues"].append(
                    "%s:gap %.3fs" % (sid,
                                      declared - start))
            elif declared < start - 1e-6:
                issues["queue_issues"].append(
                    "%s:overlap %.3fs"
                    % (sid, start - declared))
        if not sid or span <= 0 or not subjects \
                or not shot_masks:
            issues["invalid_shots"].append(sid or "?")
        for subject in subjects:
            if subject not in stage_by_id:
                issues["unknown_subjects"].append(
                    "%s:%s" % (sid, subject))
        for mask_id in shot_masks:
            if mask_id not in masks_by_id:
                issues["unknown_masks"].append(
                    "%s:%s" % (sid, mask_id))
        if end > duration + 1e-9:
            issues["timeline_outside"].append(sid)
        keys = _key_rows(item, sid, span, issues)
        path, max_speed, max_pan, zoom, frame_count = \
            _move_metrics(keys, span, fps)
        if max_speed > CAMDIRECTOR_FAST_WARN:
            issues["fast_camera"].append(sid)
        if max_pan > CAMDIRECTOR_PAN_WARN:
            issues["fast_pan"].append(sid)
        if zoom > CAMDIRECTOR_ZOOM_WARN:
            issues["big_zoom"].append(sid)
        issues["max_speed"] = max(issues["max_speed"],
                                  max_speed)
        issues["max_pan"] = max(issues["max_pan"],
                                max_pan)
        issues["max_zoom"] = max(issues["max_zoom"],
                                 zoom)
        framing = []
        if keys and span > 0:
            for subject in subjects:
                actor = stage_by_id.get(subject)
                if actor is None:
                    continue
                framing.append(_framing(
                    subject, actor, keys, span, start,
                    shot_masks, masks_by_id,
                    frame_aspect, issues, sid))
        rows.append({
            "id": sid,
            "label": str(item.get("label") or "").strip(),
            "subjects": subjects, "masks": shot_masks,
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "duration_s": round(span, 6),
            "start_frame": int(round(start * fps)),
            "end_frame": int(round(end * fps)),
            "frames": frame_count,
            "camera_keyframes": keys,
            "camera_path": round(path, 6),
            "max_camera_speed": round(max_speed, 6),
            "max_pan_deg_s": round(max_pan, 6),
            "zoom_ratio": round(zoom, 6),
            "framing": framing})
        cursor = end
    if rows and abs(cursor - duration) > 1e-6:
        issues["queue_issues"].append(
            "queue %s %.3fs of %.3fs" % (
                "gap" if cursor < duration else "overlap",
                abs(duration - cursor), duration))
    return rows, cursor


def _caption_rows(captions, duration):
    rows, spans, fast = [], [], []
    for item in captions or []:
        if not isinstance(item, dict):
            raise ValueError("caption must be a dict")
        start = _num(item.get("start_s"),
                     "caption start_s")
        end = _num(item.get("end_s"), "caption end_s")
        if end <= start or start < 0:
            raise ValueError(
                "caption needs 0 <= start < end")
        text = str(item.get("text") or "").strip()
        wps = len(text.split()) / (end - start)
        rows.append({"start_s": round(start, 6),
                     "end_s": round(end, 6),
                     "text": text,
                     "words_per_s": round(wps, 6)})
        spans.append((max(0.0, start),
                      min(duration, end)))
        if wps > 4.0:
            fast.append(text[:24])
    covered, current = 0.0, None
    for start, end in sorted(spans):
        if end <= start:
            continue
        if current is None or start > current[1]:
            if current is not None:
                covered += current[1] - current[0]
            current = [start, end]
        else:
            current[1] = max(current[1], end)
    if current is not None:
        covered += current[1] - current[0]
    return rows, covered, fast


def camdirector_compile(title, stage, masks, shots,
                        duration_s, fps=24,
                        frame_aspect=16.0 / 9.0,
                        captions=None):
    """Compile a declared camera-director contract:
    stage coordinates, multi-aspect framing masks
    and per-shot eased camera keyframes (focal_mm)
    into subject containment per mask plus an
    exportable per-frame camera track, measured
    deterministically. Structural problems raise;
    contract violations are measured in stats."""
    if not isinstance(title, str) or not title.strip():
        raise ValueError("camdirector title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s must be positive")
    fps_value = _num(fps, "fps")
    if fps_value != int(fps_value) \
            or not (1 <= fps_value <= 120):
        raise ValueError("fps must be an integer 1..120")
    fps_value = int(fps_value)
    aspect = _num(frame_aspect, "frame_aspect")
    if aspect <= 0:
        raise ValueError("frame_aspect must be positive")
    for name, value in (("stage", stage),
                        ("masks", masks),
                        ("shots", shots),
                        ("captions", captions)):
        _check_list(name, value)
    stage_rows, bad_stage = _stage_rows(stage)
    mask_rows, bad_masks = _mask_rows(masks, aspect)
    issues = {
        "unknown_subjects": [], "unknown_masks": [],
        "invalid_shots": [], "queue_issues": [],
        "out_of_frame": [], "out_of_mask": [],
        "bad_keyframes": [], "bad_focal": [],
        "timeline_outside": [], "tight_mask": [],
        "small_subjects": [], "fast_camera": [],
        "fast_pan": [], "big_zoom": [],
        "min_margin": None, "max_speed": 0.0,
        "max_pan": 0.0, "max_zoom": 1.0}
    shot_rows, cursor = _shot_rows(
        shots, _by_id(stage_rows), _by_id(mask_rows),
        duration, fps_value, aspect, issues)
    caption_rows, cap_covered, fast_captions = \
        _caption_rows(captions, duration)
    used_subjects = {s for row in shot_rows
                     for s in row["subjects"]}
    used_masks = {s for row in shot_rows
                  for s in row["masks"]}
    labels = {}
    for row in stage_rows + mask_rows + shot_rows:
        if row["label"]:
            labels.setdefault(
                row["label"].lower(), []).append(row["id"])
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "fps": fps_value,
        "frame_aspect": round(aspect, 6),
        "sensor_mm": list(CAMDIRECTOR_SENSOR_MM),
        "stage": stage_rows, "masks": mask_rows,
        "shots": shot_rows, "captions": caption_rows,
        "stats": {
            "stage": len(stage_rows),
            "masks": len(mask_rows),
            "shots": len(shot_rows),
            "keyframes": sum(
                len(r["camera_keyframes"])
                for r in shot_rows),
            "total_frames": int(round(
                duration * fps_value)),
            "shot_frames": sum(r["frames"]
                               for r in shot_rows),
            "queue_s": round(cursor, 6),
            "min_mask_margin": (
                round(issues["min_margin"], 6)
                if issues["min_margin"] is not None
                else None),
            "max_camera_speed": round(
                issues["max_speed"], 6),
            "max_pan_deg_s": round(issues["max_pan"], 6),
            "max_zoom_ratio": round(
                issues["max_zoom"], 6),
            "bad_stage": sorted(set(bad_stage)),
            "bad_masks": sorted(set(bad_masks)),
            "bad_keyframes": sorted(
                set(issues["bad_keyframes"])),
            "bad_focal": sorted(set(issues["bad_focal"])),
            "duplicate_stage": _duplicates(stage_rows),
            "duplicate_masks": _duplicates(mask_rows),
            "duplicate_shots": _duplicates(shot_rows),
            "unknown_subjects": sorted(
                set(issues["unknown_subjects"])),
            "unknown_masks": sorted(
                set(issues["unknown_masks"])),
            "invalid_shots": sorted(
                set(issues["invalid_shots"])),
            "queue_issues": issues["queue_issues"],
            "out_of_frame": sorted(
                set(issues["out_of_frame"])),
            "out_of_mask": sorted(
                set(issues["out_of_mask"])),
            "timeline_outside": sorted(
                set(issues["timeline_outside"])),
            "fast_camera": sorted(
                set(issues["fast_camera"])),
            "fast_pan": sorted(set(issues["fast_pan"])),
            "big_zoom": sorted(set(issues["big_zoom"])),
            "tight_mask": sorted(
                set(issues["tight_mask"])),
            "small_subjects": sorted(
                set(issues["small_subjects"])),
            "unused": (sorted(
                r["id"] for r in stage_rows
                if r["id"] not in used_subjects)
                + sorted(r["id"] for r in mask_rows
                         if r["id"] not in used_masks)),
            "unlabelled": [r["id"] for r in
                           stage_rows + mask_rows
                           + shot_rows if not r["label"]],
            "duplicate_labels": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "caption_coverage": round(
                cap_covered / duration, 6),
            "fast_captions": fast_captions,
            "no_stage": not stage_rows,
            "no_masks": not mask_rows,
            "no_shots": not shot_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def camdirector_at(title, stage, masks, shots,
                   duration_s, time_s, **kwargs):
    """Active shot, interpolated camera and subject
    frame positions at one time; out-of-range
    refused."""
    req = camdirector_compile(title, stage, masks,
                              shots, duration_s, **kwargs)
    when = _num(time_s, "time")
    if when < 0 or when > req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (when, req["duration_s"]))
    for row in req["shots"]:
        if row["start_s"] <= when < row["end_s"] or (
                when == req["duration_s"]
                and row["end_s"] == req["duration_s"]):
            local = min(when - row["start_s"],
                        row["duration_s"])
            keys = row["camera_keyframes"]
            pos = look = focal = None
            if keys:
                pos, look, focal = _camera_at(keys, local)
            span = row["duration_s"]
            return {"t": round(when, 6),
                    "shot": row["id"],
                    "subjects": list(row["subjects"]),
                    "masks": list(row["masks"]),
                    "camera": list(pos) if pos else None,
                    "look_at": list(look) if look else None,
                    "focal_mm": focal,
                    "progress": round(local / span, 6)
                    if span else 0.0,
                    "frame": min(
                        req["stats"]["total_frames"] - 1,
                        int(when * req["fps"]))}
    raise ValueError("time %ss in a shot-queue gap" % when)


def camdirector_track_json_text(
        title, stage, masks, shots, duration_s,
        **kwargs):
    """Per-frame camera track as JSON text."""
    req = camdirector_compile(title, stage, masks,
                              shots, duration_s, **kwargs)
    frames = []
    for row in req["shots"]:
        keys = row["camera_keyframes"]
        for index in range(row["frames"]):
            when = row["start_s"] + index / req["fps"]
            if keys:
                pos, look, focal = _camera_at(
                    keys, index / req["fps"])
            else:
                pos = look = focal = None
            frames.append({
                "frame": row["start_frame"] + index,
                "t": round(when, 6), "shot": row["id"],
                "camera": pos, "look_at": look,
                "focal_mm": focal})
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "fps": req["fps"],
               "total_frames": req["stats"]["total_frames"],
               "sha256": req["sha256"],
               "frames": frames}
    return json.dumps(payload, indent=2,
                      ensure_ascii=False) + "\n"


def camdirector_track_csv_text(
        title, stage, masks, shots, duration_s,
        **kwargs):
    """Per-frame camera track as CSV text."""
    payload = json.loads(camdirector_track_json_text(
        title, stage, masks, shots, duration_s, **kwargs))
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["frame", "t", "shot", "cam_x",
                     "cam_y", "cam_z", "look_x",
                     "look_y", "look_z", "focal_mm"])
    for row in payload["frames"]:
        cam = row["camera"] or [0, 0, 0]
        look = row["look_at"] or [0, 0, 0]
        writer.writerow([
            row["frame"], "%.3f" % row["t"], row["shot"],
            cam[0], cam[1], cam[2],
            look[0], look[1], look[2], row["focal_mm"]])
    return buffer.getvalue()


def camdirector_chapters_text(title, stage, masks, shots,
                              duration_s, **kwargs):
    """One chapter line per shot + mask rows."""
    req = camdirector_compile(title, stage, masks,
                              shots, duration_s, **kwargs)
    rows = []
    for row in req["shots"]:
        focals = [k["focal_mm"]
                  for k in row["camera_keyframes"]]
        rows.append(
            "shot %s %.3f..%.3fs subjects %s masks %s "
            "focal %.0f..%.0fmm path %.3fm frames %d %s"
            % (row["id"], row["start_s"], row["end_s"],
               "+".join(row["subjects"]),
               "+".join(row["masks"]),
               min(focals) if focals else 0,
               max(focals) if focals else 0,
               row["camera_path"], row["frames"],
               row["label"]))
    for row in req["masks"]:
        rows.append(
            "mask %s aspect %.3f inset %.3f rect %s "
            "area %.3f" % (row["id"], row["aspect"],
                           row["inset"], row["rect"],
                           row["area_fraction"]))
    return "\n".join(rows) + "\n"


def camdirector_manifest_text(title, stage, masks, shots,
                              duration_s, **kwargs):
    """Director manifest with mask/track counts."""
    req = camdirector_compile(title, stage, masks,
                              shots, duration_s, **kwargs)
    st = req["stats"]
    rows = ["# camdirector %s %.3fs %dfps %d frames "
            "%d stage %d masks %d shots captions "
            "%.0f%% sha %s"
            % (req["title"], req["duration_s"],
               req["fps"], st["total_frames"],
               st["stage"], st["masks"], st["shots"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for row in req["masks"]:
        rows.append(
            "mask %s aspect %.3f rect %s %s"
            % (row["id"], row["aspect"], row["rect"],
               row["label"]))
    for row in req["shots"]:
        rows.append(
            "shot %s %.3f..%.3fs subjects %s masks %s "
            "path %.3fm zoom %.2f frames %d %s"
            % (row["id"], row["start_s"], row["end_s"],
               "+".join(row["subjects"]),
               "+".join(row["masks"]),
               row["camera_path"], row["zoom_ratio"],
               row["frames"], row["label"]))
    rows.append(
        "min-mask-margin %s out-of-mask %s "
        "out-of-frame %s queue %s"
        % (st["min_mask_margin"],
           st["out_of_mask"] or "none",
           st["out_of_frame"] or "none",
           st["queue_issues"] or "tiles"))
    return "\n".join(rows) + "\n"


def _stage_map(req, top, height):
    points = ([r["position"] for r in req["stage"]]
              + [k["position"] for s in req["shots"]
                 for k in s["camera_keyframes"]]
              + [k["look_at"] for s in req["shots"]
                 for k in s["camera_keyframes"]])
    xs = [p[0] for p in points] or [0.0]
    zs = [p[2] for p in points] or [0.0]
    lo_x, hi_x = min(xs) - 1, max(xs) + 1
    lo_z, hi_z = min(zs) - 1, max(zs) + 1

    def _xy(pos):
        return (60 + (pos[0] - lo_x)
                / max(hi_x - lo_x, 0.001) * 600,
                top + (pos[2] - lo_z)
                / max(hi_z - lo_z, 0.001) * height)
    return _xy


def camdirector_png_bytes(title, stage, masks, shots,
                          duration_s, **kwargs):
    """Top-down stage/camera paths + mask frame sheet."""
    from PIL import Image, ImageDraw
    req = camdirector_compile(title, stage, masks,
                              shots, duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 760), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "camdirector %s: %d stage %d masks "
              "%d shots %d frames @%dfps"
              % (req["title"], st["stage"],
                 st["masks"], st["shots"],
                 st["total_frames"], req["fps"]),
              fill=(240, 240, 245))
    _xy = _stage_map(req, 70, 420)
    draw.rectangle([50, 60, 670, 500],
                   outline=(200, 200, 215), width=2)
    for index, row in enumerate(req["stage"]):
        colour = _PALETTE_RGB[index % len(_PALETTE_RGB)]
        px, py = _xy(row["position"])
        draw.ellipse([px - 8, py - 8, px + 8, py + 8],
                     fill=colour)
        draw.text((px + 12, py - 8),
                  "%s h%.2f" % (row["id"], row["height"]),
                  fill=colour)
    for index, shot in enumerate(req["shots"]):
        colour = _PALETTE_RGB[(index + 1)
                              % len(_PALETTE_RGB)]
        pts = [_xy(k["position"])
               for k in shot["camera_keyframes"]]
        if len(pts) > 1:
            draw.line(pts, fill=colour, width=4)
        for key in shot["camera_keyframes"]:
            cx, cy = _xy(key["position"])
            lx, ly = _xy(key["look_at"])
            draw.line([cx, cy, lx, ly],
                      fill=(150, 170, 255), width=2)
            draw.rectangle([cx - 8, cy - 8, cx + 8, cy + 8],
                           fill=colour)
            draw.text((cx + 12, cy - 8),
                      "%s %.0fmm" % (shot["id"],
                                     key["focal_mm"]),
                      fill=(180, 200, 255))
    fx0, fy0, fx1, fy1 = 710, 70, 1060, 267
    draw.rectangle([fx0, fy0, fx1, fy1],
                   outline=(240, 240, 245), width=2)
    draw.text((fx0, fy0 - 24), "delivery frame + masks",
              fill=(240, 240, 245))
    for index, mask in enumerate(req["masks"]):
        colour = _PALETTE_RGB[index % len(_PALETTE_RGB)]
        rect = mask["rect"]
        draw.rectangle(
            [fx0 + rect[0] * (fx1 - fx0),
             fy0 + rect[1] * (fy1 - fy0),
             fx0 + rect[2] * (fx1 - fx0),
             fy0 + rect[3] * (fy1 - fy0)],
            outline=colour, width=3)
        draw.text((fx0 + 8, fy1 + 10 + index * 22),
                  "%s aspect %.2f area %.2f"
                  % (mask["id"], mask["aspect"],
                     mask["area_fraction"]),
                  fill=colour)
    for shot in req["shots"]:
        for entry in shot["framing"]:
            for sample in entry["samples"][:1]:
                px = fx0 + sample["x"] * (fx1 - fx0)
                py = fy0 + sample["y"] * (fy1 - fy0)
                draw.ellipse([px - 5, py - 5,
                              px + 5, py + 5],
                             fill=(255, 255, 255))
                draw.text((px + 8, py - 6),
                          entry["subject"],
                          fill=(255, 255, 255))
    total = max(req["duration_s"], 0.001)
    for index, row in enumerate(req["shots"]):
        x0 = 30 + row["start_s"] / total * 1040
        x1 = 30 + row["end_s"] / total * 1040
        y = 530 + index * 34
        draw.rectangle([x0, y, x1, y + 24],
                       fill=(52, 72, 110),
                       outline=(200, 200, 215))
        draw.text((x0 + 8, y + 5),
                  "%s masks %s path %.2fm %d frames"
                  % (row["id"], "+".join(row["masks"]),
                     row["camera_path"], row["frames"]),
                  fill=(240, 240, 245))
    notes = [
        "min mask margin %s out-of-mask %s "
        "out-of-frame %s"
        % (st["min_mask_margin"],
           st["out_of_mask"] or "none",
           st["out_of_frame"] or "none"),
        "queue %.3fs captions %.0f%% max speed "
        "%.2fm/s pan %.1fdeg/s zoom %.2f"
        % (st["queue_s"], 100 * st["caption_coverage"],
           st["max_camera_speed"], st["max_pan_deg_s"],
           st["max_zoom_ratio"]),
        "camdirector sha %s" % req["sha256"][:16]]
    y = 530 + len(req["shots"]) * 34 + 16
    for note in notes:
        draw.text((30, y), note[:82],
                  fill=(180, 240, 200))
        y += 24
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def camdirector_svg_text(title, stage, masks, shots,
                         duration_s, **kwargs):
    """Stage/camera paths + mask rects as SVG."""
    req = camdirector_compile(title, stage, masks,
                              shots, duration_s, **kwargs)
    points = ([r["position"] for r in req["stage"]]
              + [k["position"] for s in req["shots"]
                 for k in s["camera_keyframes"]])
    xs = [p[0] for p in points] or [0.0]
    zs = [p[2] for p in points] or [0.0]
    lo_x, hi_x = min(xs) - 1, max(xs) + 1
    lo_z, hi_z = min(zs) - 1, max(zs) + 1

    def _xy(pos):
        return (60 + (pos[0] - lo_x)
                / max(hi_x - lo_x, 0.001) * 600,
                60 + (pos[2] - lo_z)
                / max(hi_z - lo_z, 0.001) * 400)

    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="640">',
           '<rect width="1100" height="640" '
           'fill="#181820"/>']
    for index, row in enumerate(req["stage"]):
        px, py = _xy(row["position"])
        out.append(
            '<circle id="stage-%s" cx="%.1f" cy="%.1f" '
            'r="8" fill="%s"/>' % (
                row["id"], px, py,
                _PALETTE_HEX[index % len(_PALETTE_HEX)]))
    for index, shot in enumerate(req["shots"]):
        pts = " ".join(
            "%.1f,%.1f" % _xy(k["position"])
            for k in shot["camera_keyframes"])
        out.append(
            '<polyline id="camera-%s" points="%s" '
            'fill="none" stroke="%s" stroke-width="4"/>'
            % (shot["id"], pts,
               _PALETTE_HEX[(index + 1)
                            % len(_PALETTE_HEX)]))
        for key in shot["camera_keyframes"]:
            cx, cy = _xy(key["position"])
            out.append(
                '<text x="%.1f" y="%.1f" fill="#b4c8ff" '
                'font-size="12">%s %.0fmm</text>'
                % (cx + 10, cy, shot["id"],
                   key["focal_mm"]))
    fx0, fy0, fw, fh = 710, 60, 350, 197
    out.append(
        '<rect id="frame" x="%d" y="%d" width="%d" '
        'height="%d" fill="none" stroke="#f0f0f5" '
        'stroke-width="2"/>' % (fx0, fy0, fw, fh))
    for index, mask in enumerate(req["masks"]):
        rect = mask["rect"]
        out.append(
            '<rect id="mask-%s" x="%.1f" y="%.1f" '
            'width="%.1f" height="%.1f" fill="none" '
            'stroke="%s" stroke-width="3"/>'
            % (mask["id"], fx0 + rect[0] * fw,
               fy0 + rect[1] * fh,
               (rect[2] - rect[0]) * fw,
               (rect[3] - rect[1]) * fh,
               _PALETTE_HEX[index % len(_PALETTE_HEX)]))
    total = max(req["duration_s"], 0.001)
    for index, row in enumerate(req["shots"]):
        x0 = 30 + row["start_s"] / total * 1040
        width = (row["end_s"] - row["start_s"]) \
            / total * 1040
        y = 490 + index * 34
        out.append(
            '<rect id="shot-%s" x="%.1f" y="%d" '
            'width="%.1f" height="24" fill="#34486e"/>'
            % (row["id"], x0, y, width))
        out.append(
            '<text x="%.1f" y="%d" fill="#f0f0f5" '
            'font-size="12">%s masks %s %d frames</text>'
            % (x0 + 8, y + 16, row["id"],
               "+".join(row["masks"]), row["frames"]))
    out.append(
        '<text x="30" y="620" fill="#b4f0c8" '
        'font-size="13">camdirector %s: %d stage, '
        '%d masks, %d shots, %d frames</text>'
        % (req["title"], req["stats"]["stage"],
           req["stats"]["masks"],
           req["stats"]["shots"],
           req["stats"]["total_frames"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 24),
            "frame_aspect": d.get(
                "frame_aspect", 16.0 / 9.0),
            "captions": d.get("captions")}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("camdirector-board-undeclared", "error",
            "board name not declared", "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("camdirector-licence", "error",
            "licence %r is not contract-only "
            "(ideasglow/ideasglow-studio licence "
            "unverified; host outside, no code copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = camdirector_compile(
            d.get("title"), d.get("stage"),
            d.get("masks"), d.get("shots"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("camdirector-invalid-input", "error", str(exc),
            "declare direction the compiler can hold",
            "stage")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"stage": st["stage"],
                 "masks": st["masks"],
                 "shots": st["shots"],
                 "total_frames": st["total_frames"],
                 "sha256": proof["sha256"]}
        if st["no_stage"] or st["no_masks"] \
                or st["no_shots"]:
            add("camdirector-empty-stage", "error",
                "stage %d masks %d shots %d declared"
                % (st["stage"], st["masks"],
                   st["shots"]),
                "declare stage, masks and shots",
                "stage")
        if st["duplicate_stage"] \
                or st["duplicate_masks"] \
                or st["duplicate_shots"]:
            add("camdirector-duplicate-id", "error",
                "duplicate stage %s mask(s) %s "
                "shot(s) %s"
                % (st["duplicate_stage"],
                   st["duplicate_masks"],
                   st["duplicate_shots"]),
                "one id per item", "stage")
        if st["bad_stage"] or st["bad_masks"]:
            add("camdirector-bad-stage", "error",
                "bad stage item(s) %s bad mask(s) %s"
                % (st["bad_stage"], st["bad_masks"]),
                "positive height, aspect and inset "
                "under half", "stage")
        if st["bad_keyframes"]:
            add("camdirector-bad-keyframe", "error",
                "bad camera keyframe(s) %s"
                % (st["bad_keyframes"][:8],),
                "increasing timed keyframes with a "
                "known easing and a look-at point",
                "camera")
        if st["bad_focal"]:
            add("camdirector-bad-focal", "error",
                "focal length outside %.0f..%.0fmm: %s"
                % (CAMDIRECTOR_FOCAL_RANGE[0],
                   CAMDIRECTOR_FOCAL_RANGE[1],
                   st["bad_focal"]),
                "declare a real focal length in mm",
                "camera")
        if st["unknown_subjects"]:
            add("camdirector-unknown-subject", "error",
                "shot subject(s) undeclared: %s"
                % (st["unknown_subjects"],),
                "direct only declared stage items",
                "shots")
        if st["unknown_masks"]:
            add("camdirector-unknown-mask", "error",
                "shot mask(s) undeclared: %s"
                % (st["unknown_masks"],),
                "declare every framing mask", "masks")
        if st["out_of_frame"]:
            add("camdirector-out-of-frame", "error",
                "subject(s) outside the delivery "
                "frame: %s" % (st["out_of_frame"],),
                "widen the lens, move the camera or "
                "re-stage", "masks")
        if st["out_of_mask"]:
            add("camdirector-out-of-mask", "error",
                "subject(s) outside a declared "
                "framing mask: %s"
                % (st["out_of_mask"],),
                "keep subjects inside every declared "
                "mask or drop that mask", "masks")
        if st["queue_issues"] or st["invalid_shots"]:
            add("camdirector-shot-queue", "error",
                "queue issue(s) %s invalid shot(s) %s"
                % (st["queue_issues"],
                   st["invalid_shots"]),
                "shots tile the timeline sequentially "
                "with subjects, masks and positive "
                "durations", "shots")
        if st["timeline_outside"]:
            add("camdirector-timeline-outside", "error",
                "keyframe/shot outside the %.3fs "
                "piece: %s"
                % (proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep direction inside the duration",
                "shots")
        if st["caption_coverage"] < 0.5:
            add("camdirector-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled"]:
            add("camdirector-unlabelled", "warning",
                "unlabelled id(s) %s" % (st["unlabelled"],),
                "label every stage item, mask and shot",
                "stage")
        if st["fast_camera"]:
            add("camdirector-fast-camera", "warning",
                "camera over %.1fm/s in shot(s): %s"
                % (CAMDIRECTOR_FAST_WARN,
                   st["fast_camera"]),
                "slow the move or accept the rush",
                "camera")
        if st["fast_pan"]:
            add("camdirector-fast-pan", "warning",
                "pan over %.0fdeg/s in shot(s): %s"
                % (CAMDIRECTOR_PAN_WARN, st["fast_pan"]),
                "slow the pan or accept the whip",
                "camera")
        if st["big_zoom"]:
            add("camdirector-big-zoom", "warning",
                "zoom ratio over %.1f in shot(s): %s"
                % (CAMDIRECTOR_ZOOM_WARN, st["big_zoom"]),
                "split the zoom or accept it", "camera")
        if st["tight_mask"]:
            add("camdirector-tight-mask", "warning",
                "subject within %.2f of a mask edge: %s"
                % (CAMDIRECTOR_MARGIN_WARN,
                   st["tight_mask"]),
                "give the subject mask headroom",
                "masks")
        if st["small_subjects"]:
            add("camdirector-small-subject", "warning",
                "subject under %.0f%% of frame "
                "height: %s"
                % (100 * CAMDIRECTOR_SMALL_WARN,
                   st["small_subjects"]),
                "tighten the lens or move closer",
                "masks")
        if st["unused"]:
            add("camdirector-unused", "warning",
                "declared but never shot: %s"
                % (st["unused"],),
                "use or drop declared items", "shots")
        if st["duplicate_labels"]:
            add("camdirector-duplicate-label", "warning",
                "label(s) shared: %s"
                % (st["duplicate_labels"],),
                "one label per item", "stage")
        if st["fast_captions"]:
            add("camdirector-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if complete:
            if rendered != proof:
                add("camdirector-rendered-mismatch",
                    "error",
                    "rendered camdirector compile "
                    "differs from camdirector_compile "
                    "output",
                    "ship camdirector_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in CAMDIRECTOR_STATUSES:
        add("camdirector-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("camdirector-output-failed", "error",
            "camdirector marked failed",
            "recompile the direction; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "camdirector", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "camdirector",
        ("board", "licence", "title", "stage",
         "masks", "shots", "duration_s"),
        _compile_kwargs)


def camdirector_plan(d):
    """Plan the camdirector gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "stage", "masks", "shots", "duration_s", "fps",
    "frame_aspect", "captions", "rendered":
    <camdirector_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("camdirector", _normalise,
                      _evaluate, d)


def camdirector_check(plan):
    """Validate a :func:`camdirector_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("camdirector", "a",
                       _evaluate,
                       camdirector_coverage, plan)


def camdirector_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(camdirector_check,
                        camdirector_text, plan)


def camdirector_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("camdirector",
                      camdirector_check, plan)


def camdirector_coverage():
    """The seven camdirector guarantees, all enforced,
    plus honest pipeline coverage: this module
    compiles the declared direction itself (stage
    coordinates, eased camera keyframe interpolation
    with focal_mm, path/speed/pan/zoom measurement,
    multi-aspect framing-mask rectangles with subject
    containment, sequential shot queue, per-frame
    camera-track JSON/CSV export, caption coverage);
    the previs host (ideasglow/ideasglow-studio
    licence unverified, contract only), 3d viewport,
    rendering and host file write stay outside."""
    return _gate_coverage(
        CAMDIRECTOR_GUARANTEES, [
            ("declared", "covered",
             "board, contract-only licence"),
            ("stage", "covered",
             "stage coordinates, subject projection"),
            ("camera", "covered",
             "eased keyframes, focal, path, pan, zoom"),
            ("masks", "covered",
             "mask rectangles, containment, margin"),
            ("shots", "covered",
             "sequential queue, reference frames"),
            ("track", "covered",
             "per-frame JSON and CSV camera track"),
            ("captioned", "covered",
             "coverage, reading speed, renders")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    stage, masks, shots, duration_s} فيُجمَّع
    الإخراج هنا (mode: "measure")؛ بلا مخرج تُحكم
    الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "camdirector needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("stage") is None \
                or bundle.get("masks") is None \
                or bundle.get("shots") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "camdirector needs rendered, or "
                "title+stage+masks+shots+duration_s")
        bundle["rendered"] = camdirector_compile(
            bundle["title"], bundle["stage"],
            bundle["masks"], bundle["shots"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = camdirector_report(
        camdirector_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة مخرج الكاميرا والأقنعة: عناصر مسرح "
        "معلنة بموضع وارتفاع وأقنعة تأطير متعددة "
        "النسب تُجمَّع إلى مستطيلات آمنة داخل إطار "
        "التسليم ولقطات متسلسلة بإطارات كاميرا "
        "مخففة ببعد بؤري بالمليمتر تُستكمل وتُقاس "
        "مسارًا وسرعة وبان وزومًا، وإسقاط كل موضوع "
        "داخل الإطار وكل قناع معلن بهامش مقيس، "
        "ومسار كاميرا لكل إطار JSON وCSV، وخارج "
        "القناع وخارج الإطار وفجوة الطابور والمجهول "
        "وخارج الخط يحظرون، وورقة مسرح وأقنعة PNG "
        "ومخطط SVG وفصول وبيان قبل الشحن "
        "(camdirector camera director stage masks "
        "framing focal keyframes easing track "
        "previs containment)",
        "board{name}, licence, title, stage, "
        "masks, shots, duration_s, fps?, "
        "frame_aspect?, captions?, rendered? | "
        "title+stage+masks+shots+duration_s, "
        "accepted?"),
}
